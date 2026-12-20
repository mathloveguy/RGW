"""EU-wide benchmark of Slovenia's enacted 2025 5-block tariff (AGEN_5blk) vs Fix50+pwl_90.

Tests how closely a 100% deterministic, zero-forecasting clock-schedule tariff — Agencija za
energijo Skupina 2 SN relative block-power weights (1.87985 : 1.05262 : 0.12837 : 0 : 0 across
Blocks 1..5, Oct 2024-Dec 2026 schedule) scaled revenue-neutrally to each grid's flat 0.40 MW_e
R_ref — matches Basis A Fix50 + pwl_90 across:
  [1] 8 European grids (2025, zero FX pooling, zero new downloads, zero PJM data):
      FR, DE-LU, ES, NL, IT-N, BE (EUR), PL (PLN), DK1 (DKK)
  [2] 2022-2025 multi-year stability (FR, DE-LU, ES, NL; 3 rolling t-1 -> t transitions)
  [3] Real metered VEA 2016 loads (VEA_62 1-shift LF=0.233, VEA_33 2-shift LF=0.410)
      with exact lazy-cut HiGHS MILP prohibiting simultaneous TES cycling on ALL hours.

Tariffs compared: Legacy, NCP_mo, top200_cliff_c (t-1->t), Fix50+pwl90_c (t-1->t),
                  AGEN_5blk (alpha=0), and Fix50+AGEN (alpha=0.50).

Epistemic status: AI-check modeled LP/MILP simulations on public 2022-2025 caches; omits
Slovenian public holidays (weekdays vs weekends only) and excess-power penalties; no site
bills, vendor quotes, human expert review, adoption, or realized emissions reductions.

Run from repository root:
  python3 -u projects/industrial-heat/marginal/agen_5blk_eu_test.py
"""

from __future__ import annotations

import os
import sys
from datetime import datetime, timezone
from math import fsum
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import fr_dispatch as frd  # noqa: E402
import multi_year_2022_2025 as my  # noqa: E402
import real_load_vfd as rlv  # noqa: E402
import sector_decarb_macc as sdm  # noqa: E402

BASE_MW_E = 0.40
EBOILER_ETA = 0.99
GAS_EFF = 0.90
TES_RTE = 0.95
TES_RET = 0.999
CET = ZoneInfo("Europe/Ljubljana")  # Identical CET/CEST transitions to FR/DE/ES/NL/IT/BE/PL/DK
SI_POW_W = np.array([1.87985, 1.05262, 0.12837, 0.0, 0.0])  # Exact Skupina 2 SN ratios


def si_block(dt: datetime) -> int:
    hi_season = dt.month in (11, 12, 1, 2)
    is_wd = dt.weekday() < 5
    h = dt.hour
    if (7 <= h < 14) or (16 <= h < 20):
        slot = 0
    elif (6 <= h < 7) or (14 <= h < 16) or (20 <= h < 22):
        slot = 1
    else:
        slot = 2
    return slot + (0 if hi_season else 1) + (0 if is_wd else 1)


def build_cet_dts(year: int) -> tuple[np.ndarray, np.ndarray]:
    t0 = int(datetime(year, 1, 1, 0, 0, tzinfo=CET).timestamp())
    t1 = int(datetime(year + 1, 1, 1, 0, 0, tzinfo=CET).timestamp())
    T = (t1 - t0) // 3600
    dts = [datetime.fromtimestamp(t0 + 3600 * i, timezone.utc).astimezone(CET) for i in range(T)]
    return np.array([d.month for d in dts], int), np.array([si_block(d) for d in dts], int)


def make_agen_terms(mo: np.ndarray, blks: np.ndarray, r_var: float) -> tuple[list, float]:
    """Scale Skupina 2 block weights revenue-neutrally onto static 0.40 MW_e baseline."""
    active = [(m, b) for m in range(1, 13) for b in range(3) if np.any((mo == m) & (blks == b))]
    unit_ref = sum(SI_POW_W[b] * BASE_MW_E for _, b in active)
    scale = r_var / unit_ref
    terms = [((mo == m) & (blks == b), float(scale * SI_POW_W[b])) for m, b in active]
    check_rev = sum(rt * BASE_MW_E for _, rt in terms)
    assert abs(check_rev - r_var) < 1e-6, f"AGEN cal err {check_rev} vs {r_var}"
    return terms, float(scale * SI_POW_W[0])


def solve_lp(demand: np.ndarray, cop: float | np.ndarray, cap_e: float, tes_mwh: float,
             lin_price: np.ndarray, gas_fuel: float | None, *,
             dem_terms: list | None = None, turpe_cls=None, turpe_b=None,
             floor_val: float = 0.0) -> dict:
    """Exact certified HiGHS LP with automatic lazy-cut MILP on ALL hours (handles VEA troughs)."""
    T = len(demand)
    dem_arr = np.asarray(demand, dtype=float)
    cop_arr = np.full(T, float(cop), dtype=float) if np.ndim(cop) == 0 else np.asarray(cop, dtype=float)
    eta = float(np.sqrt(TES_RTE))
    has_gas = gas_fuel is not None
    has_tu = (turpe_cls is not None) and (turpe_b is not None)
    ch_cap = float((cap_e * cop_arr).max())
    dis_cap = float(dem_arr.max())
    d_terms = dem_terms or []
    n_dem = len(d_terms)
    n_tu = 5 if has_tu else 0
    n_base = 5 * T
    nv = n_base + n_tu + n_dem
    oe, og, oc, od, os_ = 0, T, 2 * T, 3 * T, 4 * T
    t_idx = np.arange(T)

    lb = np.zeros(nv)
    ub = np.full(nv, np.inf)
    ub[oe:og] = cap_e
    ub[og:oc] = (dem_arr / GAS_EFF) if has_gas else 0.0
    ub[oc:od] = ch_cap
    ub[od:os_] = np.minimum(dis_cap, dem_arr)
    ub[os_:n_base] = tes_mwh
    if n_tu + n_dem > 0:
        ub[n_base:] = cap_e + 1.0

    cvec = np.zeros(nv)
    cvec[oe:og] = lin_price
    if has_gas:
        cvec[og:oc] = gas_fuel
    if has_tu:
        cvec[n_base:n_base + 5] = frd.marginal_power_weights(turpe_b)
    for k, (_, rt) in enumerate(d_terms):
        cvec[n_base + n_tu + k] = rt

    rr, cc, vv = [], [], []
    rr.append(t_idx); cc.append(oe + t_idx); vv.append(cop_arr)
    rr.append(t_idx); cc.append(og + t_idx); vv.append(np.full(T, GAS_EFF))
    rr.append(t_idx); cc.append(oc + t_idx); vv.append(np.full(T, -1.0))
    rr.append(t_idx); cc.append(od + t_idx); vv.append(np.ones(T))
    rr.append(T + t_idx); cc.append(os_ + t_idx); vv.append(np.ones(T))
    rr.append(T + t_idx); cc.append(os_ + np.roll(t_idx, 1)); vv.append(np.full(T, -TES_RET))
    rr.append(T + t_idx); cc.append(oc + t_idx); vv.append(np.full(T, -eta))
    rr.append(T + t_idx); cc.append(od + t_idx); vv.append(np.full(T, 1.0 / eta))
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(2 * T, nv)).tocsc()
    b_eq = np.concatenate([dem_arr, np.zeros(T)])

    ur, uc, uv, bup = [], [], [], []
    r0 = 0
    if has_tu:
        for j in range(4):
            ur.append(np.array([r0, r0])); uc.append(np.array([n_base + j, n_base + j + 1]))
            uv.append(np.array([1.0, -1.0])); bup.append(np.array([0.0])); r0 += 1
        ur.append(r0 + t_idx); uc.append(oe + t_idx); uv.append(np.ones(T))
        ur.append(r0 + t_idx); uc.append(n_base + turpe_cls); uv.append(np.full(T, -1.0))
        bup.append(np.zeros(T)); r0 += T
    for k, (msk, _) in enumerate(d_terms):
        idxs = np.where(msk)[0]
        if len(idxs) == 0:
            continue
        ur.append(r0 + np.arange(len(idxs))); uc.append(oe + idxs); uv.append(np.ones(len(idxs)))
        ur.append(r0 + np.arange(len(idxs))); uc.append(np.full(len(idxs), n_base + n_tu + k)); uv.append(np.full(len(idxs), -1.0))
        bup.append(np.zeros(len(idxs))); r0 += len(idxs)
    A_ub = coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc))), shape=(r0, nv)).tocsc() if r0 > 0 else None
    b_ub = np.concatenate(bup) if r0 > 0 else None

    ub_g = ub.copy()
    ub_g[od + np.where(lin_price <= floor_val)[0]] = 0.0
    res = linprog(cvec, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub_g], method="highs")
    assert res.success, res.message
    x, cost = res.x, float(res.fun)
    max_sim = float(np.max(np.minimum(x[oc:od], x[od:os_])))
    n_cuts = 0
    if max_sim >= 1e-6:
        cut_set = set(int(t) for t in np.where(np.minimum(x[oc:od], x[od:os_]) >= 1e-6)[0])
        ae_c = A_eq.tocoo()
        au_c = A_ub.tocoo() if A_ub is not None else None
        for _ in range(25):
            cuts = sorted(cut_set); nb = len(cuts); nv_m = nv + nb
            cons = [LinearConstraint(coo_matrix((ae_c.data, (ae_c.row, ae_c.col)), shape=(2 * T, nv_m)).tocsc(), b_eq, b_eq)]
            if au_c is not None:
                cons.append(LinearConstraint(coo_matrix((au_c.data, (au_c.row, au_c.col)), shape=(au_c.shape[0], nv_m)).tocsc(), -np.inf, b_ub))
            rr2, cc2, vv2, bb2 = [], [], [], []
            rk = 0
            for k, t in enumerate(cuts):
                rr2.extend([rk, rk]); cc2.extend([oc + t, nv + k]); vv2.extend([1.0, -ch_cap]); bb2.append(0.0); rk += 1
                rr2.extend([rk, rk]); cc2.extend([od + t, nv + k]); vv2.extend([1.0, dis_cap]); bb2.append(dis_cap); rk += 1
            cons.append(LinearConstraint(coo_matrix((vv2, (rr2, cc2)), shape=(rk, nv_m)).tocsc(), -np.inf, np.array(bb2)))
            mr = milp(c=np.r_[cvec, np.zeros(nb)], integrality=np.r_[np.zeros(nv), np.ones(nb)],
                      bounds=Bounds(np.r_[lb, np.zeros(nb)], np.r_[ub, np.ones(nb)]),
                      constraints=cons, options={"mip_rel_gap": 1e-6})
            assert mr.success, mr.message
            x, cost, n_cuts = mr.x[:nv], float(mr.fun), nb
            max_sim = float(np.max(np.minimum(x[oc:od], x[od:os_])))
            bad = [int(t) for t in np.where(np.minimum(x[oc:od], x[od:os_]) >= 1e-5)[0] if int(t) not in cut_set]
            if not bad:
                break
            cut_set.update(bad)

    e, g, c_arr, dis_arr, s_arr = x[oe:og], x[og:oc], x[oc:od], x[od:os_], x[os_:n_base]
    hb = float(np.max(np.abs(cop_arr * e + GAS_EFF * g - c_arr + dis_arr - dem_arr)))
    sb = float(np.max(np.abs(s_arr - TES_RET * np.roll(s_arr, 1) - eta * c_arr + dis_arr / eta)))
    assert hb < 1e-5 and sb < 1e-5 and max_sim < 1e-5, f"hb={hb} sb={sb} sim={max_sim}"
    reb = fsum(lin_price * e) + (fsum(gas_fuel * g) if has_gas else 0.0)
    for msk, rt in d_terms:
        reb += rt * (float(e[msk].max()) if np.any(msk) else 0.0)
    if has_tu:
        t_fee, _ = frd.turpe_net_fee(e, turpe_cls, turpe_b, np.zeros(5))
        reb += float(t_fee)
    err = abs(reb - cost)
    assert err < 1.0, f"rebill err {err}"
    return dict(e=e, g=g, cost=cost, err=err, max_sim=max_sim, n_cuts=n_cuts)


def net_bill_of(e: np.ndarray, vol_net: np.ndarray, dem_terms: list, f_yr: float,
                tu_cls=None, tu_b=None) -> float:
    tot = f_yr + fsum(vol_net * e)
    for msk, rt in dem_terms:
        tot += rt * (float(e[msk].max()) if np.any(msk) else 0.0)
    if tu_cls is not None:
        tf, _ = frd.turpe_net_fee(e, tu_cls, tu_b, np.zeros(5))
        tot += float(tf)
    return float(tot)


def make_pwl_add(nl0: np.ndarray, nl1: np.ndarray, r_var: float) -> np.ndarray:
    q90 = float(np.quantile(nl0, 0.90))
    s0 = np.maximum(0.0, nl0 - q90)
    return (r_var / (BASE_MW_E * float(s0.sum()))) * np.maximum(0.0, nl1 - q90)


def main():
    print("=" * 124)
    print("EU-WIDE BENCHMARK: SLOVENIA'S ENACTED 5-BLOCK TARIFF (AGEN_5blk) vs BASIS A Fix50 + pwl_90 (ZERO NEW FETCHES, ZERO PJM)")
    print("=" * 124)
    args = SimpleNamespace(
        macc_dir="/tmp/rgw_heat/sector_macc", fr="/tmp/rgw_heat/fr", de="/tmp/rgw_de_heat",
        es="workspace/agy/industrial-heat/es", nlit="/tmp/rgw_heat/nl_it",
        nordic="/tmp/rgw_heat/nordic_cl", pldk="/tmp/rgw_heat/pl_dk", real_load="/tmp/rgw_heat/real_load",
    )
    all_g = sdm.build_all_9_grids(args)
    target_names = ["FR", "DE-LU", "ES", "NL", "IT-N", "BE", "PL", "DK1"]
    mo25, blk25 = build_cet_dts(2025)
    base_e = np.full(8760, BASE_MW_E)

    # Check exact block-hour counts & <=0 overlap diagnostic
    print("\n[0] AGEN_5blk clock-schedule geometry (2025 CET/CEST, 8,760 h; SI public holidays omitted):")
    print("    Hours/yr: " + ", ".join(f"B{b+1}={int((blk25==b).sum())}h" for b in range(5)) +
          " | Active power weights: B1=1.87985, B2=1.05262, B3=0.12837, B4/B5=0.0")
    tot_w_hrs = sum(SI_POW_W[blk25[t]] for t in range(8760))
    for nm in target_names:
        g = all_g[nm]
        le0 = g["price"] <= 0.0
        w_le0 = float(SI_POW_W[blk25[le0]].sum()) / tot_w_hrs * 100.0
        print(f"    {nm:5s} ({g['cur']}): <=0 hrs={int(le0.sum()):3d} (B1={int((le0&(blk25==0)).sum()):2d}, "
              f"B2={int((le0&(blk25==1)).sum()):3d}, B3={int((le0&(blk25==2)).sum()):3d}, B4/5={int((le0&(blk25>=3)).sum()):3d}) | "
              f"wt_<=0={w_le0:.2f}%")

    max_err, max_sim, tot_cuts = 0.0, 0.0, 0
    # =========================================================================
    # [1] 2025 8-GRID HEAD-TO-HEAD BENCHMARK (native currencies, zero FX pooling)
    # =========================================================================
    print("\n" + "=" * 124)
    print("[1] 2025 8-GRID BENCHMARK (Flat 1.0 MW_th; AE_HP=Const 2.5 0.8/8, HP90=ERA5 90C 0.8/8, Eb=E-b 2.0/8; SavRet vs oracle Fix50+t200)")
    print("=" * 124)
    for nm in target_names:
        g = all_g[nm]
        cur, p, tax, r_ref, mef = g["cur"], g["price"], g["tax_mwh"], g["r_ref"], g["mef_phys"]
        nl0, nl1 = g["nl24"], g["nl25"]
        gas_f = g["gas_th"] * GAS_EFF
        cop90 = np.clip(0.42 * (90.0 + 278.15) / np.maximum((90.0 + 278.15) - (g["temp"] + 268.15), 15.0), 1.2, 6.0)

        # Oracle Fix50 + top200_nl reference for SavRet (AE_HP 2.5)
        sc_ora = np.zeros(8760, bool); sc_ora[np.argsort(nl1)[-200:]] = True
        r_orc = solve_lp(np.ones(8760), 2.5, 0.8, 8.0, p + tax, None, dem_terms=[(sc_ora, 0.5 * r_ref / BASE_MW_E)])
        orc_sav = (fsum((p + tax) * base_e) + r_ref) - (r_orc["cost"] + 0.5 * r_ref)
        orc_cnl = 100.0 * float((r_orc["e"] - base_e) @ mef) / float(base_e.sum() * np.mean(mef[p > 0.0]))

        # Causal 2024->2025 tariffs
        thr24 = float(np.sort(nl0)[-200]); sc_cau = nl1 >= thr24
        pwl_a50 = make_pwl_add(nl0, nl1, 0.5 * r_ref)
        ag0_d, ag0_spk = make_agen_terms(mo25, blk25, r_ref)
        ag50_d, ag50_spk = make_agen_terms(mo25, blk25, 0.5 * r_ref)
        ncp_d = [(mo25 == m, r_ref / (12.0 * BASE_MW_E)) for m in range(1, 13)]

        print(f"\n  --- {nm} ({cur}, R_ref={cur} {r_ref:,.0f}/yr, Gas={cur} {g['gas_th']:.2f}/MWh_th, oracle Sav={cur} {orc_sav:,.0f}, CNL={orc_cnl:+.2f}%) ---")
        print(f"  {'Tariff':15s} | {'Stat%R':>6s} | {'AE%R':>5s} {'SavRet':>6s} {'CNL%':>6s} | {'HP90%R':>6s} {'Eb%R':>5s} | {'1hSpk/MW':>11s} | {'<=0Rev%':>7s}")
        leg_v = g["leg_vol"]
        if nm == "PL" and "pl_moc" in g:
            import pl_dk_dispatch as pldk
            leg_v = leg_v + np.where(g["pl_moc"][0], pldk.PL_MOC_BASE * pldk.PL_MOC_MULT["K1"], 0.0)
        specs = [
            ("Legacy", leg_v, g["leg_dem"] or [], 0.0, g["leg_tu_cls"], g["leg_tu_b"], None, "legacy"),
            ("NCP_mo", np.zeros(8760), ncp_d, 0.0, None, None, r_ref / (12 * BASE_MW_E), "ncp"),
            ("top200_cliff_c", np.zeros(8760), [(sc_cau, r_ref / BASE_MW_E)], 0.0, None, None, r_ref / BASE_MW_E, "cliff"),
            ("Fix50+pwl90_c", pwl_a50, [], 0.5 * r_ref, None, None, float(pwl_a50.max()), "pwl"),
            ("AGEN_5blk(a=0)", np.zeros(8760), ag0_d, 0.0, None, None, ag0_spk, "agen"),
            ("Fix50+AGEN(.5)", np.zeros(8760), ag50_d, 0.5 * r_ref, None, None, ag50_spk, "agen"),
        ]
        for tnm, vn, dt_t, f_yr, t_cls, t_b, spk, kind in specs:
            stat_rev = net_bill_of(base_e, vn, dt_t, f_yr, t_cls, t_b)
            r_ae = solve_lp(np.ones(8760), 2.5, 0.8, 8.0, p + tax + vn, None, dem_terms=dt_t, turpe_cls=t_cls, turpe_b=t_b)
            ae_rev = net_bill_of(r_ae["e"], vn, dt_t, f_yr, t_cls, t_b)
            # HP90a (exact hourly ERA5 COP90) & E-b 2.0/8 (for dual-fuel %R_ref)
            r_hp = solve_lp(np.ones(8760), cop90, 0.8, 8.0, p + tax + vn, gas_f, dem_terms=dt_t, turpe_cls=t_cls, turpe_b=t_b)
            r_eb = solve_lp(np.ones(8760), EBOILER_ETA, 2.0, 8.0, p + tax + vn, gas_f, dem_terms=dt_t, turpe_cls=t_cls, turpe_b=t_b)
            hp_rev = net_bill_of(r_hp["e"], vn, dt_t, f_yr, t_cls, t_b)
            eb_rev = net_bill_of(r_eb["e"], vn, dt_t, f_yr, t_cls, t_b)
            for rr in (r_ae, r_hp, r_eb):
                max_err = max(max_err, rr["err"]); max_sim = max(max_sim, rr["max_sim"]); tot_cuts += rr["n_cuts"]
            if kind == "cliff":
                # Ex-post bill under oracle top200
                b_cau = fsum((p + tax) * r_ae["e"]) + (r_ref / BASE_MW_E) * float(r_ae["e"][sc_ora].max())
                sav = (fsum((p + tax) * base_e) + r_ref) - b_cau
                le0_rv = 100.0 * int((sc_cau & (p <= 0.0)).sum()) / max(1, int(sc_cau.sum()))
            elif kind == "pwl":
                sav = (fsum((p + tax + vn) * base_e) + f_yr) - (r_ae["cost"] + f_yr)
                le0_rv = 100.0 * float(vn[p <= 0.0].sum()) / max(1e-9, float(vn.sum()))
            elif kind == "agen":
                sav = (fsum((p + tax) * base_e) + stat_rev) - (r_ae["cost"] + f_yr)
                le0_rv = 100.0 * float(SI_POW_W[blk25[p <= 0.0]].sum()) / tot_w_hrs
            else:
                sav = (fsum((p + tax) * base_e) + stat_rev) - (r_ae["cost"] + f_yr)
                le0_rv = 0.0
            cnl = 100.0 * float((r_ae["e"] - base_e) @ mef) / float(base_e.sum() * np.mean(mef[p > 0.0]))
            spk_s = f"{spk:11,.0f}" if spk is not None else "     (host)"
            print(f"  {tnm:15s} | {100*stat_rev/r_ref:5.1f}% | {100*ae_rev/r_ref:4.0f}% {100*sav/orc_sav:5.0f}% {cnl:+5.1f}% | "
                  f"{100*hp_rev/r_ref:5.0f}% {100*eb_rev/r_ref:4.0f}% | {spk_s} | {le0_rv:6.2f}%")

    # =========================================================================
    # [2] 2022 -> 2025 MULTI-YEAR STABILITY (FR, DE-LU, ES, NL, EUR)
    # =========================================================================
    print("\n" + "=" * 124)
    print("[2] 2022 -> 2025 MULTI-YEAR STABILITY (FR, DE-LU, ES, NL; 3 rolling transitions, AE_HP 2.5, zero threshold drift for AGEN)")
    print("=" * 124)
    print(f"  {'Grid':5s} {'Tariff':15s} | {'Stat min/max':>13s} | {'AE%R min/max':>13s} | {'SavRet mean':>11s} | {'max 1hSpk':>10s}")
    for tag, cfg in my.GRIDS.items():
        if tag not in ("FR", "DE-LU", "ES", "NL"):
            continue
        tz = cfg["tz"]
        stats_d = {k: {"st": [], "ae": [], "sr": [], "spk": 0.0} for k in ("Fix50+top200_c", "Fix50+pwl90_c", "AGEN_5blk(a=0)", "Fix50+AGEN(.5)")}
        for y0, y1 in [(2022, 2023), (2023, 2024), (2024, 2025)]:
            hs0, p0, *_ = my.load_prices(tag, y0, tz)
            hs1, p1, *_ = my.load_prices(tag, y1, tz)
            pp0 = my.load_pp(tag, y0, hs0, cfg)
            pp1 = my.load_pp(tag, y1, hs1, cfg)
            nl0 = np.where(np.isfinite(pp0["nl"]), pp0["nl"], np.nanmedian(pp0["nl"]))
            nl1 = np.where(np.isfinite(pp1["nl"]), pp1["nl"], np.nanmedian(pp1["nl"]))
            T1 = len(p1)
            tax = float(all_g[tag]["tax_mwh"])
            r_ref = float(all_g[tag]["r_ref"])
            mo1, blk1 = build_cet_dts(y1)
            be1 = np.full(T1, BASE_MW_E)

            sc_ora = np.zeros(T1, bool); sc_ora[np.argsort(nl1)[-200:]] = True
            r_orc = solve_lp(np.ones(T1), 2.5, 0.8, 8.0, p1 + tax, None, dem_terms=[(sc_ora, 0.5 * r_ref / BASE_MW_E)])
            orc_sav = (fsum((p1 + tax) * be1) + r_ref) - (r_orc["cost"] + 0.5 * r_ref)

            thr0 = float(np.sort(nl0)[-200]); sc_c = nl1 >= thr0
            pwl1 = make_pwl_add(nl0, nl1, 0.5 * r_ref)
            ag0, s0 = make_agen_terms(mo1, blk1, r_ref)
            ag5, s5 = make_agen_terms(mo1, blk1, 0.5 * r_ref)

            for tn, vn, dt_t, fy, spk, is_cl in [
                ("Fix50+top200_c", np.zeros(T1), [(sc_c, 0.5 * r_ref / BASE_MW_E)], 0.5 * r_ref, 0.5 * r_ref / BASE_MW_E, True),
                ("Fix50+pwl90_c", pwl1, [], 0.5 * r_ref, float(pwl1.max()), False),
                ("AGEN_5blk(a=0)", np.zeros(T1), ag0, 0.0, s0, False),
                ("Fix50+AGEN(.5)", np.zeros(T1), ag5, 0.5 * r_ref, s5, False),
            ]:
                st_r = net_bill_of(be1, vn, dt_t, fy)
                r = solve_lp(np.ones(T1), 2.5, 0.8, 8.0, p1 + tax + vn, None, dem_terms=dt_t)
                max_err = max(max_err, r["err"]); max_sim = max(max_sim, r["max_sim"]); tot_cuts += r["n_cuts"]
                ae_r = net_bill_of(r["e"], vn, dt_t, fy)
                if is_cl:
                    bc = fsum((p1 + tax) * r["e"]) + 0.5 * r_ref + (0.5 * r_ref / BASE_MW_E) * float(r["e"][sc_ora].max())
                    sav = (fsum((p1 + tax) * be1) + r_ref) - bc
                else:
                    sav = (fsum((p1 + tax + vn) * be1) + fy) - (r["cost"] + fy)
                d_s = stats_d[tn]
                d_s["st"].append(100 * st_r / r_ref); d_s["ae"].append(100 * ae_r / r_ref)
                d_s["sr"].append(100 * sav / orc_sav); d_s["spk"] = max(d_s["spk"], spk)
        for tn, d_s in stats_d.items():
            print(f"  {tag:5s} {tn:15s} | {min(d_s['st']):5.1f}/{max(d_s['st']):5.1f}%  | {min(d_s['ae']):5.1f}/{max(d_s['ae']):5.1f}%  | "
                  f"{np.mean(d_s['sr']):10.1f}% | €{d_s['spk']:9,.0f}")

    # =========================================================================
    # [3] REAL METERED VEA 2016 LOADS (FR, DE-LU, ES, NL; 2025, lazy-cut MILP)
    # =========================================================================
    print("\n" + "=" * 124)
    print("[3] REAL METERED VEA 2016 LOADS (2025 EUR; Const 2.5 0.8/8; VEA_62 1-shift LF=0.233, VEA_33 2-shift LF=0.410; lazy-cut MILP)")
    print("=" * 124)
    vea_profs, _, tsv_sha, _ = rlv.load_vea_profiles("/tmp/rgw_heat/real_load")
    print(f"  [VEA cache sha12: {tsv_sha}]")
    print(f"  {'Grid':5s} {'Shape':6s} {'Tariff':15s} | {'Base%R':>6s} {'Post%R':>6s} {'€/MWh':>7s} {'PkMW':>5s} {'CNL%':>6s} {'cuts':>4s}")
    for nm in ("FR", "DE-LU", "ES", "NL"):
        g = all_g[nm]
        p, tax, r_ref, mef = g["price"], g["tax_mwh"], g["r_ref"], g["mef_phys"]
        nl0, nl1 = g["nl24"], g["nl25"]
        thr24 = float(np.sort(nl0)[-200]); sc_c = nl1 >= thr24
        pwl_a50 = make_pwl_add(nl0, nl1, 0.5 * r_ref)
        ag0_d, _ = make_agen_terms(mo25, blk25, r_ref)
        ag50_d, _ = make_agen_terms(mo25, blk25, 0.5 * r_ref)
        ncp_d = [(mo25 == m, r_ref / (12.0 * BASE_MW_E)) for m in range(1, 13)]
        for slbl, prof in [("VEA_62", vea_profs["VEA_62 1-shift day"]), ("VEA_33", vea_profs["VEA_33 2-shift wd"])]:
            # Scale profile so annual sum == 8,760 MWh_th -> cap_e scaled to cover peak/2.5
            dem_e_base = prof / 2.5
            cap_v = float(max(0.80, dem_e_base.max() * 1.05))
            for tnm, vn, dt_t, f_yr in [
                ("NCP_mo", np.zeros(8760), ncp_d, 0.0),
                ("Fix50+top200_c", np.zeros(8760), [(sc_c, 0.5 * r_ref / BASE_MW_E)], 0.5 * r_ref),
                ("Fix50+pwl90_c", pwl_a50, [], 0.5 * r_ref),
                ("AGEN_5blk(a=0)", np.zeros(8760), ag0_d, 0.0),
                ("Fix50+AGEN(.5)", np.zeros(8760), ag50_d, 0.5 * r_ref),
            ]:
                b_rev = net_bill_of(dem_e_base, vn, dt_t, f_yr)
                r = solve_lp(prof, 2.5, cap_v, 8.0, p + tax + vn, None, dem_terms=dt_t)
                max_err = max(max_err, r["err"]); max_sim = max(max_sim, r["max_sim"]); tot_cuts += r["n_cuts"]
                p_rev = net_bill_of(r["e"], vn, dt_t, f_yr)
                cnl = 100.0 * float((r["e"] - dem_e_base) @ mef) / float(dem_e_base.sum() * np.mean(mef[p > 0.0]))
                print(f"  {nm:5s} {slbl:6s} {tnm:15s} | {100*b_rev/r_ref:5.1f}% {100*p_rev/r_ref:5.1f}% {p_rev/8760:7.2f} "
                      f"{float(r['e'].max()):5.2f} {cnl:+5.1f}% {r['n_cuts']:4d}")

    print(f"\nGlobal LP/MILP checks: max|rebill-LP| = {max_err:.6f} (native units), max_sim = {max_sim:.2e}, lazy_milp_cuts = {tot_cuts}")
    print("DONE AGEN_5BLK EU TEST")


if __name__ == "__main__":
    main()
