"""EU ETS2 (2027) & ETD/surcharge reform policy stress test on the 6-EUR industrial-heat portfolio.

Tests non-double-counted EU ETS2 carbon pricing (EUR 0 / 45 / 65 / 90 / 120 / 150 per tCO2)
x stylized power-sector EUA pass-through (EUR 73.43 base vs EUR 100 / 130 per tCO2)
x electricity excise/surcharge reform (legacy vs EUR 0.50/MWh minimum) across the exact
SECTOR_DECARB_MACC.md 271.80 TWh/yr 6-country Eurozone portfolio (DE-LU, FR, ES, NL, IT-N, BE;
strictly EUR ex-VAT, zero FX pooling, zero new downloads, zero PJM data).

Non-double-counting baseline decomposition (EUR/MWh_th, eta_HHV = 0.81 == eta_LHV = 0.90):
  - DE-LU: ex-CO2 55.95 + max(55.00 BEHG, ETS2) * 0.224  (p_c=0 -> 68.27)
  - FR   : ex-CO2 49.33 + max(90.49 TICGN, ETS2) * 0.224 (p_c=0 -> 69.60)
  - ES   : ex-CO2 51.78 + ETS2 * 0.224                   (p_c=0 -> 51.78)
  - NL   : ex-CO2 75.48 + ETS2 * 0.224                   (p_c=0 -> 75.48; EB_S4 = energy tax)
  - IT-N : ex-CO2 55.27 + ETS2 * 0.224                   (p_c=0 -> 55.27)
  - BE   : ex-CO2 51.87 + ETS2 * 0.224                   (p_c=0 -> 51.87; statutory non-ETS)

NOTE: Power-sector EUA pass-through p_adj[t] = p[t] + (dEUA/1000) * mef_phys[t] (for p[t] > 0;
unchanged on <=0 hrs) is a PARAMETRIC pass-through, NOT a full LMP dispatch equilibrium.

Epistemic status: AI-check modeled LP/MILP simulation only; no adopted policy effect, realized
emissions reduction, site bill, utility filing, vendor quote, or human expert review claimed.
"""
from __future__ import annotations

import argparse
import os
import sys
from collections import defaultdict
from math import fsum
from pathlib import Path

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

import cascade_hp_eb as chb  # noqa: E402
import de_dispatch as ded  # noqa: E402
import eboiler_steam as ebs  # noqa: E402
import fr_dispatch as frd  # noqa: E402
import real_load_vfd as rlv  # noqa: E402
import sector_decarb_macc as sm  # noqa: E402
from storage import Model, Plant, certify, check  # noqa: E402

EUR_GRIDS = ("DE-LU", "FR", "ES", "NL", "IT-N", "BE")
EUA_BASE = 73.43
ETS2_SWEEP = (0.0, 45.0, 65.0, 90.0, 120.0, 150.0)
ETS2_PORT = (0.0, 65.0, 120.0)
EUA_SWEEP = (73.43, 100.0, 130.0)

# Exact ex-CO2 non-ETS gas base (EUR/MWh_th) and existing implicit CO2 price (EUR/tCO2)
GAS_SPEC = {
    "DE-LU": dict(ex_co2=68.27 - ded.GAS_BEHG_HS / 0.81, existing_c=55.00, note="BEHG €55/t"),
    "FR":    dict(ex_co2=frd.GAS_PRICE_TH - frd.GAS_TICGN_PCS / (0.90 / 1.11),
                  existing_c=(frd.GAS_TICGN_PCS / (0.90 / 1.11)) / (sm.GAS_EF_TH / 1000.0), note="TICGN €90.49/t eq"),
    "ES":    dict(ex_co2=51.78, existing_c=0.0, note="€0/t"),
    "NL":    dict(ex_co2=75.48, existing_c=0.0, note="€0/t (EB_S4 energy tax)"),
    "IT-N":  dict(ex_co2=55.27, existing_c=0.0, note="€0/t"),
    "BE":    dict(ex_co2=51.87, existing_c=0.0, note="€0/t (non-ETS; W7=ETS €67.50)"),
}


def gas_price_ets2(nm: str, ets2: float) -> float:
    sp = GAS_SPEC[nm]
    eff_c = max(sp["existing_c"], ets2) if sp["existing_c"] > 0 else ets2
    return sp["ex_co2"] + eff_c * (sm.GAS_EF_TH / 1000.0)


def power_price_eua(g: dict, eua: float) -> np.ndarray:
    deua = eua - EUA_BASE
    if abs(deua) < 1e-9:
        return g["price"]
    add = np.where(g["price"] > 0.0, (deua / 1000.0) * np.maximum(0.0, g["mef_phys"]), 0.0)
    return g["price"] + add


def solve_ets2_exact(demand: np.ndarray, tech_eta: np.ndarray | float, cap_e: float, tes_cap: float,
                     lin_price: np.ndarray, gas_fuel: float, vom_e_th: float, vom_gb_th: float,
                     dem_terms=None, turpe_classes=None, turpe_b_mw=None, fixed_yr: float = 0.0,
                     floor_mask: np.ndarray | None = None) -> dict:
    """Fast exact HiGHS LP + valid causality cuts (c<=eta*e, d<=D) + lazy-cut MILP (c*d=0)."""
    T = len(lin_price)
    eta_arr = np.broadcast_to(np.asarray(tech_eta, float), (T,))
    chg = float(max(np.max(demand), 1.0))
    dis = float(max(np.max(demand), 1.0))
    pl = Plant(demand=demand, cop=eta_arr, import_cap=cap_e, charge=chg, discharge=dis,
               store=tes_cap, eta_c=sm.ETA_C, eta_d=sm.ETA_D, retention=sm.RET,
               gas=True, gas_eff=sm.GAS_EFF, gas_price=gas_fuel + sm.GAS_EFF * vom_gb_th)
    m = Model(pl, T)
    bl = m.blocks
    n_base = 5 * T
    dem_terms = dem_terms or []
    n_d = len(dem_terms)
    n_tu = 5 if turpe_classes is not None else 0
    n_var = n_base + n_d + n_tu

    lb = np.r_[m.lb, np.zeros(n_d + n_tu)]
    ub = np.r_[m.ub, np.full(n_d + n_tu, max(cap_e * 1.1, 1.0))]
    # Valid physical causality bound: TES discharge serves process demand only (never feeds charge pipe)
    ub[bl["d"]] = np.minimum(ub[bl["d"]], demand)
    if floor_mask is not None:
        ub[bl["d"][floor_mask]] = 0.0

    cvec = np.zeros(n_var)
    cvec[bl["e"]] = lin_price + eta_arr * vom_e_th
    cvec[bl["g"]] = gas_fuel + sm.GAS_EFF * vom_gb_th
    for k, (_, rt) in enumerate(dem_terms):
        cvec[n_base + k] = rt
    if n_tu > 0:
        w = frd.marginal_power_weights(turpe_b_mw)
        for j in range(5):
            cvec[n_base + n_d + j] = float(w[j])

    A_eq = coo_matrix((m.A.data, m.A.nonzero()), shape=(2 * T, n_var)).tocsr()
    rr, cc, vv = [], [], []
    row = 0
    # Valid physical causality inequality: TES charge c_t <= eta_t * e_t (electric asset charges TES)
    for t in range(T):
        rr.extend([row, row]); cc.extend([int(bl["c"][t]), int(bl["e"][t])]); vv.extend([1.0, -float(eta_arr[t])]); row += 1
    for k, (msk, _) in enumerate(dem_terms):
        for t in np.where(msk)[0]:
            rr.extend([row, row]); cc.extend([int(bl["e"][t]), n_base + k]); vv.extend([1.0, -1.0]); row += 1
    if n_tu > 0:
        for t in range(T):
            cl = int(turpe_classes[t])
            rr.extend([row, row]); cc.extend([int(bl["e"][t]), n_base + n_d + cl]); vv.extend([1.0, -1.0]); row += 1
        for j in range(1, 5):
            rr.extend([row, row]); cc.extend([n_base + n_d + j - 1, n_base + n_d + j]); vv.extend([1.0, -1.0]); row += 1
    A_ub = coo_matrix((vv, (rr, cc)), shape=(row, n_var)).tocsr()
    b_ub = np.zeros(row)

    for opts in ({}, dict(primal_feasibility_tolerance=1e-10, dual_feasibility_tolerance=1e-10)):
        res = linprog(cvec, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=m.b,
                      bounds=np.c_[lb, ub], method="highs", options=opts)
        if res.status != 0:
            raise RuntimeError(f"HiGHS LP failed: {res.message}")
        cert = certify(cvec, A_eq, m.b, lb, ub, res.x, res.eqlin.marginals, A_ub, b_ub, res.ineqlin.marginals)
        if cert["resid_eq"] < 1e-7 and cert["resid_box"] < 1e-7:
            break
    check(cert, abs(cert["primal"]), tol=1e-5)

    x = res.x
    e, g, c_arr, d_arr = x[bl["e"]], x[bl["g"]], x[bl["c"]], x[bl["d"]]
    max_sim = float(np.max(np.minimum(c_arr, d_arr)))
    n_cuts = 0
    if max_sim >= 1e-6:
        cut_set = set(int(t) for t in np.where(np.minimum(c_arr, d_arr) >= 1e-6)[0])
        for _ in range(30):
            cuts = sorted(cut_set)
            nb = len(cuts)
            nv = n_var + nb
            c_m = np.r_[cvec, np.zeros(nb)]
            lb_m = np.r_[lb, np.zeros(nb)]
            ub_m = np.r_[ub, np.ones(nb)]
            integ = np.r_[np.zeros(n_var), np.ones(nb)]
            Ae_m = coo_matrix((A_eq.data, A_eq.nonzero()), shape=(2 * T, nv)).tocsc()
            Au_m = coo_matrix((A_ub.data, A_ub.nonzero()), shape=(A_ub.shape[0], nv)).tocsc()
            rr2, cc2, vv2, bup2 = [], [], [], []
            r2 = 0
            for k, t in enumerate(cuts):
                dt_ub = float(ub[bl["d"][t]])
                rr2.extend([r2, r2]); cc2.extend([int(bl["c"][t]), n_var + k]); vv2.extend([1.0, -chg]); bup2.append(0.0); r2 += 1
                rr2.extend([r2, r2]); cc2.extend([int(bl["d"][t]), n_var + k]); vv2.extend([1.0, dt_ub]); bup2.append(dt_ub); r2 += 1
            cons = [
                LinearConstraint(Ae_m, m.b, m.b),
                LinearConstraint(Au_m, -np.inf, b_ub),
                LinearConstraint(coo_matrix((vv2, (rr2, cc2)), shape=(r2, nv)).tocsc(), -np.inf, np.array(bup2)),
            ]
            mres = milp(c=c_m, integrality=integ, bounds=Bounds(lb_m, ub_m), constraints=cons,
                        options={"mip_rel_gap": 1e-6})
            if not mres.success:
                raise RuntimeError(f"Lazy-cut MILP failed: {mres.message}")
            x = mres.x[:n_var]
            e, g, c_arr, d_arr = x[bl["e"]], x[bl["g"]], x[bl["c"]], x[bl["d"]]
            max_sim = float(np.max(np.minimum(c_arr, d_arr)))
            n_cuts = nb
            new_bad = [int(t) for t in np.where(np.minimum(c_arr, d_arr) >= 1e-5)[0] if int(t) not in cut_set]
            if not new_bad:
                op_cost = float(mres.fun)
                break
            cut_set.update(new_bad)
        else:
            raise RuntimeError(f"Lazy-cut MILP non-converged: max_sim={max_sim}, n_cuts={n_cuts}")
    else:
        op_cost = float(cert["primal"])

    assert max_sim < 1e-5, f"Simultaneous TES cycling: {max_sim}"
    rebill = float(fsum((lin_price + eta_arr * vom_e_th) * e) + fsum((gas_fuel + sm.GAS_EFF * vom_gb_th) * g))
    for msk, rt in dem_terms:
        rebill += rt * (float(e[msk].max()) if np.any(msk) else 0.0)
    if n_tu > 0:
        t_fee, _ = frd.turpe_net_fee(e, turpe_classes, turpe_b_mw, np.zeros(5))
        rebill += float(t_fee)
    err = abs(rebill - op_cost)
    assert err < 0.01, f"Re-bill err EUR {err:.4f} >= 0.01"
    hb = float(np.max(np.abs(eta_arr * e + sm.GAS_EFF * g - c_arr + d_arr - demand)))
    assert hb < 1e-5, f"Heat balance err: {hb}"
    return dict(op_cost=op_cost + fixed_yr, e=e, g=g, gas_th_mwh=float(g.sum() * sm.GAS_EFF),
                gsh=100.0 * float(g.sum() * sm.GAS_EFF) / float(demand.sum()),
                max_sim=max_sim, err=err, hb=hb, n_cuts=n_cuts)


def run_unit(g: dict, shp: np.ndarray, tkey: str, tk: str, gas_th: float,
             price_arr: np.ndarray, tax_mwh: float, uc: dict) -> dict:
    cop75 = g["cop75"]
    if tk == "legacy":
        lp = price_arr + tax_mwh + g["leg_vol"]
        dem, tu_c, tu_b, f_yr = g["leg_dem"], g["leg_tu_cls"], g["leg_tu_b"], 0.0
    else:
        lp = price_arr + tax_mwh + g["pwl_add"]
        dem, tu_c, tu_b, f_yr = [], None, None, 0.50 * g["r_ref"]
    nd = lp <= 0.0
    if tkey == "hp75":
        eta, cap_e, tes = cop75, max(0.80, 1.0 / float(cop75.min())), 8.0
        cap_ann, vom_e = 1.0 * uc["hp_ann"] + tes * uc["t_lt_ann"], uc["hp_vom"]
    elif tkey == "wh40":
        eta, cap_e, tes = sm.COP_LT_WH, 0.80, 8.0
        cap_ann, vom_e = 1.0 * uc["hp_ann"] + tes * uc["t_lt_ann"], uc["hp_vom"]
    else:
        eta, cap_e, tes = sm.EB_ETA, 2.00, 8.0
        cap_ann, vom_e = cap_e * uc["eb_ann_e"] + tes * uc["t_ht_ann"], uc["eb_vom"]
    sol = solve_ets2_exact(shp, eta, cap_e, tes, lp, gas_th * sm.GAS_EFF,
                           vom_e, uc["gb_vom"], dem_terms=dem,
                           turpe_classes=tu_c, turpe_b_mw=tu_b,
                           fixed_yr=f_yr, floor_mask=nd)
    assert sol["err"] < 0.01, f"Re-bill err EUR {sol['err']:.4f} >= 0.01"
    base_gas = 8760.0 * (gas_th + uc["gb_vom"])
    tot_ann = sol["op_cost"] + cap_ann
    return dict(
        tot_ann=tot_ann, d_cost=tot_ann - base_gas, lcoh=tot_ann / 8760.0,
        gas_lcoh=gas_th + uc["gb_vom"], gsh=sol["gsh"],
        e_avg_t=float(fsum(g["avg_ci"] * sol["e"])) / 1000.0,
        e_phy_t=float(fsum(g["mef_phys"] * sol["e"])) / 1000.0,
        g_th_mwh=sol["gas_th_mwh"], cuts=sol["n_cuts"],
        err=sol["err"], max_sim=sol["max_sim"], hb=sol["hb"],
    )


def eval_portfolio(unit_map: dict, heat_eu: dict, fos_mix: dict, lt_key: str) -> dict:
    tot_q = tot_b = tot_ca = tot_cp = tot_trap = tot_neg = tot_dc = 0.0
    by_g = {}
    for nm in EUR_GRIDS:
        cc = sm.CC_FOR_GRID[nm]
        gq = gb = ga = gp = gt = gdc = 0.0
        for snm, bal, sh in sm.SECTORS:
            fm = fos_mix[cc][bal]
            for bnd, q_twh, tk in (
                ("LT", heat_eu[cc][snm]["lt_twh"] * fm["f_fos"], lt_key),
                ("St", heat_eu[cc][snm]["steam_twh"] * fm["f_fos"], "eb20"),
            ):
                if q_twh < 1e-4:
                    continue
                r = unit_map[(nm, sh, tk)]
                mw = q_twh * 1e6 / 8760.0
                base_mt = mw * 8760.0 * fm["ef_fos_th"] / 1e9
                cut_a = base_mt - (mw * r["e_avg_t"] / 1e6 + mw * r["g_th_mwh"] * fm["ef_fos_th"] / 1e9)
                cut_p = base_mt - (mw * r["e_phy_t"] / 1e6 + mw * r["g_th_mwh"] * fm["ef_fos_th"] / 1e9)
                dc_m = mw * r["d_cost"] / 1e6
                gq += q_twh; gb += base_mt; ga += cut_a; gp += cut_p; gdc += dc_m
                if cut_p < 0:
                    gt += -cut_p
                elif dc_m < 0:
                    tot_neg += cut_p
        by_g[nm] = dict(q=gq, base=gb, ca=ga, cp=gp, trap=gt, dc=gdc)
        tot_q += gq; tot_b += gb; tot_ca += ga; tot_cp += gp; tot_trap += gt; tot_dc += gdc
    return dict(q=tot_q, base=tot_b, ca=tot_ca, cp=tot_cp, trap=tot_trap, neg=tot_neg, dc=tot_dc, by_g=by_g)


def bisect_flip_ets2(g: dict, tkey: str, tk: str, eua: float, tax_mwh: float, uc: dict,
                     shp: np.ndarray, lo: float = 0.0, hi: float = 400.0) -> str:
    """Find ETS2 EUR/tCO2 where d_cost == 0 (electric LCOH <= Gas base LCOH)."""
    pr = power_price_eua(g, eua)
    r_lo = run_unit(g, shp, tkey, tk, gas_price_ets2(g["nm"], lo), pr, tax_mwh, uc)
    if r_lo["d_cost"] <= 0.0:
        return "already<=0"
    r_hi = run_unit(g, shp, tkey, tk, gas_price_ets2(g["nm"], hi), pr, tax_mwh, uc)
    if r_hi["d_cost"] > 0.0:
        return f">{hi:.0f}"
    a, b = lo, hi
    for _ in range(10):
        mid = 0.5 * (a + b)
        rm = run_unit(g, shp, tkey, tk, gas_price_ets2(g["nm"], mid), pr, tax_mwh, uc)
        if rm["d_cost"] <= 0.0:
            b = mid
        else:
            a = mid
    return f"EUR {0.5*(a+b):.0f}/t"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--macc-dir", default="/tmp/rgw_heat/sector_macc")
    ap.add_argument("--fr", default="/tmp/rgw_heat/fr")
    ap.add_argument("--de", default="/tmp/rgw_de_heat")
    ap.add_argument("--es", default="workspace/agy/industrial-heat/es")
    ap.add_argument("--nlit", default="/tmp/rgw_heat/nl_it")
    ap.add_argument("--nordic", default="/tmp/rgw_heat/nordic_cl")
    ap.add_argument("--pldk", default="/tmp/rgw_heat/pl_dk")
    ap.add_argument("--real-load", default="/tmp/rgw_heat/real_load")
    args = ap.parse_args()

    md = Path(args.macc_dir)
    heat_eu, _, _ = sm.load_industry_heat_eu(md)
    fos_mix = sm.load_eurostat_fossil_mix(md / "eurostat_nrg_bal_2021.json")
    cat = ebs.load_dea_catalog(args.real_load)
    uc = chb.unit_ann_costs(cat, "p5_25")
    vea_profs, _, tsv_sha, _ = rlv.load_vea_profiles(args.real_load)
    shapes = {"Flat": np.ones(8760), "VEA_33": vea_profs["VEA_33 2-shift wd"], "VEA_62": vea_profs["VEA_62 1-shift day"]}

    grids_all = sm.build_all_9_grids(args)
    grids = {}
    for nm in EUR_GRIDS:
        g = grids_all[nm]
        g["nm"] = nm
        g["nl24"] = np.where(np.isfinite(g["nl24"]), g["nl24"], np.nanmedian(g["nl24"]))
        g["nl25"] = np.where(np.isfinite(g["nl25"]), g["nl25"], np.nanmedian(g["nl25"]))
        g["cop75"] = frd.lorenz_cop(g["temp"], 75.0, 0.42)
        q90, k_p = sm.make_pwl90_cal(g["nl24"], 0.50 * g["r_ref"])
        g["pwl_add"] = k_p * np.maximum(0.0, g["nl25"] - q90)
        grids[nm] = g

    print("=" * 124)
    print("EU ETS2 (2027) & ETD/SURCHARGE REFORM POLICY STRESS TEST (6-EUR 271.80 TWh/yr, EUR EX-VAT, ZERO PJM)")
    print("=" * 124)
    print(f"[0] PROVENANCE (VEA tsv={tsv_sha}, IndustryHeat-EU=7b3bc99f8178, Eurostat=ba85eec411f3)")
    for nm in EUR_GRIDS:
        sp = GAS_SPEC[nm]
        print(f"  {nm:5s}: ex-CO2=EUR {sp['ex_co2']:5.2f}/MWh_th | existing={sp['note']:26s} | "
              f"ETS2=0/65/120 -> {gas_price_ets2(nm,0):5.2f}/{gas_price_ets2(nm,65):5.2f}/{gas_price_ets2(nm,120):5.2f} | "
              f"elec_tax=EUR {grids[nm]['tax_mwh']:.2f}/MWh")

    max_err = 0.0
    max_sim = 0.0
    max_hb = 0.0
    tot_cuts = 0

    def track(r):
        nonlocal max_err, max_sim, max_hb, tot_cuts
        max_err = max(max_err, r["err"]); max_sim = max(max_sim, r["max_sim"])
        max_hb = max(max_hb, r["hb"]); tot_cuts += r["cuts"]
        return r

    # =========================================================================
    # [1] 6-EUR PORTFOLIO: ETS2 0/65/120 (FIXED 2025 POWER PRICE EUA=73.43)
    #     Legacy vs Fix50+pwl90, air75 vs WH40, all 3 shift shapes (lazy-cut MILP)
    # =========================================================================
    print("\n" + "=" * 124)
    print("[1] 6-EUR 271.80 TWh/yr PORTFOLIO vs ETS2 (FIXED 2025 POWER, EUA=EUR 73.43/t, ALL 3 VEA SHAPES, LAZY-CUT MILP)")
    print("=" * 124)
    print(f"  {'Tariff':11s} {'LT':5s} {'ETS2':>4s} | {'dAvgMt':>7s} {'dPhyMt':>7s} {'<0€Mt':>6s} {'TRAPMt':>6s} {'dCostM€':>8s} | "
          f"{'DE_Phy':>7s} {'DE_G%':>5s} {'ES_Phy':>7s} {'FR_Phy':>7s} {'NL_Phy':>7s} {'BE_Phy':>7s} {'IT_Phy':>7s}")
    port_cache = {}
    for tk in ("legacy", "pwl90"):
        for ets2 in ETS2_PORT:
            umap = {}
            for nm in EUR_GRIDS:
                g = grids[nm]
                gt = gas_price_ets2(nm, ets2)
                for sh_nm, shp in shapes.items():
                    for tkey in ("hp75", "wh40", "eb20"):
                        umap[(nm, sh_nm, tkey)] = track(run_unit(g, shp, tkey, tk, gt, g["price"], g["tax_mwh"], uc))
            port_cache[(tk, ets2)] = umap
            for ltk, llbl in (("hp75", "air75"), ("wh40", "WH40")):
                if tk == "legacy" and ltk == "wh40":
                    continue
                pf = eval_portfolio(umap, heat_eu, fos_mix, ltk)
                bg = pf["by_g"]
                # Flat Steam gas share in DE-LU as key indicator
                de_gs = umap[("DE-LU", "Flat", "eb20")]["gsh"]
                print(f"  {tk:11s} {llbl:5s} €{ets2:3.0f} | {pf['ca']:+7.2f} {pf['cp']:+7.2f} {pf['neg']:6.2f} {pf['trap']:6.2f} {pf['dc']:+8.1f} | "
                      f"{bg['DE-LU']['cp']:+7.2f} {de_gs:4.0f}% {bg['ES']['cp']:+7.2f} {bg['FR']['cp']:+7.2f} "
                      f"{bg['NL']['cp']:+7.2f} {bg['BE']['cp']:+7.2f} {bg['IT-N']['cp']:+7.2f}", flush=True)

    # =========================================================================
    # [2] FINE ETS2 x STYLIZED EUA PASS-THROUGH (Fix50+pwl90, Flat 1.0 MW_th)
    # =========================================================================
    print("\n" + "=" * 124)
    print("[2] FINE ETS2 (0..150) x PARAMETRIC EUA PASS-THROUGH (73.43/100/130) — Fix50+pwl90, FLAT 1.0 MW_th")
    print("=" * 124)
    g0_co2 = 8760.0 * sm.GAS_EF_TH / 1000.0
    print(f"  {'Grid':5s} {'EUA':>5s} {'ETS2':>4s} | {'Gas_th':>6s} {'p_avg':>5s} | "
          f"{'HP75(G%/LCOH/dP%)':>20s} | {'WH40(G%/LCOH/dP%)':>20s} | {'EB20(G%/LCOH/dP%)':>20s}")
    for nm in EUR_GRIDS:
        g = grids[nm]
        for eua in EUA_SWEEP:
            pr = power_price_eua(g, eua)
            for ets2 in (ETS2_SWEEP if eua == EUA_BASE else (0.0, 65.0, 120.0)):
                gt = gas_price_ets2(nm, ets2)
                cells = []
                for tkey in ("hp75", "wh40", "eb20"):
                    r = track(run_unit(g, shapes["Flat"], tkey, "pwl90", gt, pr, g["tax_mwh"], uc))
                    dp = 100.0 * (r["e_phy_t"] + r["g_th_mwh"] * sm.GAS_EF_TH / 1000.0 - g0_co2) / g0_co2
                    cells.append(f"{r['gsh']:4.0f}%/€{r['lcoh']:5.1f}/{dp:+5.0f}%")
                print(f"  {nm:5s} €{eua:4.0f} €{ets2:3.0f} | €{gt:5.2f} €{pr.mean():4.1f} | {cells[0]:>20s} | {cells[1]:>20s} | {cells[2]:>20s}")

    # =========================================================================
    # [3] ELECTRICITY EXCISE / SURCHARGE REFORM -> EUR 0.50/MWh (DE-LU, NL, BE)
    # =========================================================================
    print("\n" + "=" * 124)
    print("[3] ELECTRICITY TAX/SURCHARGE REFORM -> EUR 0.50/MWh (DE-LU 13.03*, NL 3.21, BE 2.73; Fix50+pwl90, EUA=73.43)")
    print("    (*NOTE: DE-LU EUR 12.53 of 13.03 is KWKG/Offshore/§19/KA surcharges, NOT ETD Stromsteuer which is already €0.50!)")
    print("=" * 124)
    print(f"  {'Grid':5s} {'Tax':>6s} {'ETS2':>4s} | {'HP75_Flat (G%/LCOH/dP%)':>24s} | {'EB20_Flat (G%/LCOH/dP%)':>24s} | {'ChemSt_M€':>10s}")
    for nm in ("DE-LU", "NL", "BE"):
        g = grids[nm]
        for tx_new in (g["tax_mwh"], 0.50):
            for ets2 in ETS2_PORT:
                gt = gas_price_ets2(nm, ets2)
                rh = track(run_unit(g, shapes["Flat"], "hp75", "pwl90", gt, g["price"], tx_new, uc))
                re_ = track(run_unit(g, shapes["Flat"], "eb20", "pwl90", gt, g["price"], tx_new, uc))
                dh = 100.0 * (rh["e_phy_t"] + rh["g_th_mwh"] * sm.GAS_EF_TH / 1000.0 - g0_co2) / g0_co2
                de_ = 100.0 * (re_["e_phy_t"] + re_["g_th_mwh"] * sm.GAS_EF_TH / 1000.0 - g0_co2) / g0_co2
                # Sector cost delta on Steam Chemicals for context
                q_chem = heat_eu[sm.CC_FOR_GRID[nm]]["Chemicals"]["steam_twh"] * fos_mix[sm.CC_FOR_GRID[nm]]["FC_IND_CPC_E"]["f_fos"]
                dc_chem = (q_chem * 1e6 / 8760.0) * re_["d_cost"] / 1e6
                print(f"  {nm:5s} €{tx_new:5.2f} €{ets2:3.0f} | {rh['gsh']:5.1f}%/€{rh['lcoh']:5.1f}/{dh:+6.1f}%     | "
                      f"{re_['gsh']:5.1f}%/€{re_['lcoh']:5.1f}/{de_:+6.1f}%     | {dc_chem:+10.1f}")

    # =========================================================================
    # [4] EXACT ETS2 BREAK-EVEN FLIP PRICES (d_cost == 0, LCOH_elec <= Gas Base)
    # =========================================================================
    print("\n" + "=" * 124)
    print("[4] EXACT ETS2 BREAK-EVEN FLIP PRICES (LCOH <= Gas Base, Fix50+pwl90 Flat, EUA=73.43 vs EUA=130)")
    print("=" * 124)
    print(f"  {'Grid':5s} {'EUA':>5s} | {'LT_HP75':>12s} | {'LT_WH40':>12s} | {'Steam_EB20':>12s} | {'IT/DE Tax=0.50 EB20':>19s}")
    for nm in EUR_GRIDS:
        for eua in (EUA_BASE, 130.0):
            g = grids[nm]
            f_hp = bisect_flip_ets2(g, "hp75", "pwl90", eua, g["tax_mwh"], uc, shapes["Flat"])
            f_wh = bisect_flip_ets2(g, "wh40", "pwl90", eua, g["tax_mwh"], uc, shapes["Flat"])
            f_eb = bisect_flip_ets2(g, "eb20", "pwl90", eua, g["tax_mwh"], uc, shapes["Flat"])
            f_05 = bisect_flip_ets2(g, "eb20", "pwl90", eua, 0.50 if g["tax_mwh"] > 0.50 else g["tax_mwh"], uc, shapes["Flat"])
            print(f"  {nm:5s} €{eua:4.0f} | {f_hp:>12s} | {f_wh:>12s} | {f_eb:>12s} | {f_05:>19s}")

    # =========================================================================
    # [5] VERIFICATION FOOTER
    # =========================================================================
    print("\n[5] VERIFICATION FOOTER")
    print(f"  max|rebill-opt|=EUR {max_err:.4f} (threshold <0.01) | max_sim={max_sim:.2e} | max_hb_err={max_hb:.2e} | total_MILP_cuts={tot_cuts}")
    print("\nDONE EU ETS2 2027 STRESS TEST")


if __name__ == "__main__":
    main()
