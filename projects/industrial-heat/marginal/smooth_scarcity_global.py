"""Global & real-load stress test of Basis A Fix50 + pwl_90 scarcity tariff.

Tests whether Basis A Fix50 + pwl_90 (winning formula from SMOOTH_SCARCITY_2022_2025.md)
generalizes OUTSIDE flat European loads (100% read-only local caches, zero new network
fetches, strictly native currencies USD/AUD/JPY/CAD/EUR, zero FX pooling, zero PJM data):
  1a. Non-EU causal t-1 -> t transitions: JP Kyushu (JPY, FY24->FY25), ERCOT HB_WEST (USD,
      2024->2025), AU SA1 & AU VIC1 (AUD, 2024->2025).
  1b. Non-EU within-year diagnostics (no prior-year load cache): ON IESO 2024 (CAD, 5CP),
      NYISO N.Y.C. 2025 (USD, ConEd LT / 1CP), MISO MEC.ALTW 2025 (USD, 12CP / Xcel A14).
  2.  Real metered VEA 2016 industrial loads (VEA_62 1-shift LF=0.233, VEA_33 2-shift
      LF=0.410 vs Flat LF=1.000) across FR, DE-LU, ES, NL (EUR, 2024->2025).
  3.  Closed-loop annual bounded true-up (k_t = k_{t-1} * clamp(R_var / rev_{t-1}, 0.7, 1.4))
      and rolling 365-day q_90 threshold (pwl_90_roll365) on EU 2022->2025 under actual,
      -10% cumulative (-3.45%/yr), and +10% cumulative (+3.23%/yr) net-load drift.
  4.  Exact HiGHS MILP spot-checks on pwl_90 across all 4 non-EU currencies (JPY/USD/AUD/CAD).

Run from repository root:
  python3 projects/industrial-heat/marginal/smooth_scarcity_global.py
"""
import csv
import os
import sys
from datetime import datetime, timedelta, timezone
from math import fsum
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import au_dispatch as aud  # noqa: E402
import ca_isone_dispatch as cid  # noqa: E402
import causal_dispatch as cd  # noqa: E402
import ercot_dispatch as erd  # noqa: E402
import jp_dispatch as jpd  # noqa: E402
import multi_year_2022_2025 as my  # noqa: E402
import real_load_vfd as rlv  # noqa: E402
import smooth_scarcity_2022_2025 as ss  # noqa: E402
import us_spp_nyiso as usn  # noqa: E402
from storage import Model, Plant, certify, check  # noqa: E402

CT = ZoneInfo("America/Chicago")
EST = timezone(timedelta(hours=-5))
BASE_MW_E = 0.40


def solve_var_demand_lp(demand, cop, cap_e, tes_cap, lin_price, dem_terms=None,
                        floor_mask=None, charge_mw=None, discharge_mw=None):
    """Exact certified HiGHS LP supporting time-varying demand (e.g., VEA shapes) & demand charges."""
    T = len(lin_price)
    chg = float(max(np.max(demand), 1.0)) if charge_mw is None else charge_mw
    dis = float(max(np.max(demand), 1.0)) if discharge_mw is None else discharge_mw
    pl = Plant(demand=demand, cop=cop, import_cap=cap_e, charge=chg, discharge=dis,
               store=tes_cap, eta_c=my.ETA_C, eta_d=my.ETA_D, retention=my.RETENTION)
    m = Model(pl, T)
    bl = m.blocks
    n_base = 5 * T
    dem_terms = dem_terms or []
    n_d = len(dem_terms)
    n_var = n_base + n_d
    lb = np.r_[m.lb, np.zeros(n_d)]
    ub = np.r_[m.ub, np.full(n_d, max(cap_e * 1.1, 1.0))]
    if floor_mask is not None:
        ub[bl["d"][floor_mask]] = 0.0
    cvec = np.zeros(n_var)
    cvec[bl["e"]] = lin_price
    for k, (_, rt) in enumerate(dem_terms):
        cvec[n_base + k] = rt
    A_eq = coo_matrix((m.A.data, m.A.nonzero()), shape=(2 * T, n_var)).tocsr()
    rr, cc, vv = [], [], []
    row = 0
    for k, (msk, _) in enumerate(dem_terms):
        for t in np.where(msk)[0]:
            rr.extend([row, row]); cc.extend([int(bl["e"][t]), n_base + k]); vv.extend([1.0, -1.0]); row += 1
    A_ub = coo_matrix((vv, (rr, cc)), shape=(row, n_var)).tocsr() if row > 0 else None
    b_ub = np.zeros(row) if row > 0 else None

    for opts in ({}, dict(primal_feasibility_tolerance=1e-10, dual_feasibility_tolerance=1e-10)):
        res = linprog(cvec, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=m.b,
                      bounds=np.c_[lb, ub], method="highs", options=opts)
        if res.status != 0:
            raise RuntimeError(f"HiGHS failed: {res.message}")
        z = None if A_ub is None else res.ineqlin.marginals
        cert = certify(cvec, A_eq, m.b, lb, ub, res.x, res.eqlin.marginals, A_ub, b_ub, z)
        if cert["resid_eq"] < 1e-7 and cert["resid_box"] < 1e-7:
            break
    check(cert, abs(cert["primal"]), tol=1e-5)
    x = res.x
    e, c_arr, d_arr = x[bl["e"]], x[bl["c"]], x[bl["d"]]
    max_sim = float(np.max(np.minimum(c_arr, d_arr)))
    n_cuts = 0
    if max_sim >= 1e-6:
        # Exact lazy-cut MILP: prohibit simultaneous TES charge/discharge (c_t * d_t = 0)
        # on violated positive-price hours (eliminates dissipative cycling when low factory
        # demand sits between negative-price troughs). Adding cuts lazily is a relaxation
        # of the full 8,760-binary MILP, so achieving max_sim < 1e-5 proves global optimality.
        cut_set = set(int(t) for t in np.where(np.minimum(c_arr, d_arr) >= 1e-6)[0])
        for _ in range(25):
            cuts = sorted(cut_set)
            nb = len(cuts)
            nv = n_var + nb
            c_m = np.r_[cvec, np.zeros(nb)]
            lb_m = np.r_[lb, np.zeros(nb)]
            ub_m = np.r_[ub, np.ones(nb)]
            integ = np.r_[np.zeros(n_var), np.ones(nb)]
            Ae_m = coo_matrix((A_eq.data, A_eq.nonzero()), shape=(2 * T, nv)).tocsc()
            cons = [LinearConstraint(Ae_m, m.b, m.b)]
            if A_ub is not None:
                Au_m = coo_matrix((A_ub.data, A_ub.nonzero()), shape=(A_ub.shape[0], nv)).tocsc()
                cons.append(LinearConstraint(Au_m, -np.inf, b_ub))
            rr2, cc2, vv2, bup2 = [], [], [], []
            r2 = 0
            for k, t in enumerate(cuts):
                rr2.extend([r2, r2]); cc2.extend([int(bl["c"][t]), n_var + k]); vv2.extend([1.0, -chg]); bup2.append(0.0); r2 += 1
                rr2.extend([r2, r2]); cc2.extend([int(bl["d"][t]), n_var + k]); vv2.extend([1.0, dis]); bup2.append(dis); r2 += 1
            cons.append(LinearConstraint(coo_matrix((vv2, (rr2, cc2)), shape=(r2, nv)).tocsc(), -np.inf, np.array(bup2)))
            mres = milp(c=c_m, integrality=integ, bounds=Bounds(lb_m, ub_m), constraints=cons,
                        options={"mip_rel_gap": 1e-6, "mip_feasibility_tolerance": 1e-9})
            if not mres.success:
                raise RuntimeError(f"Lazy-cut MILP failed: {mres.message}")
            x = mres.x[:n_var]
            e, c_arr, d_arr = x[bl["e"]], x[bl["c"]], x[bl["d"]]
            new_bad = [int(t) for t in np.where(np.minimum(c_arr, d_arr) >= 1e-5)[0] if int(t) not in cut_set]
            max_sim = float(np.max(np.minimum(c_arr, d_arr)))
            n_cuts = nb
            if not new_bad:
                cost = float(mres.fun)
                break
            cut_set.update(new_bad)
        else:
            raise RuntimeError(f"Lazy-cut MILP did not converge (max_sim={max_sim}, n_cuts={n_cuts})")
    else:
        cost = float(cert["primal"])
    assert max_sim < 1e-5, f"Simultaneous TES cycling: {max_sim}"
    rebill = fsum(lin_price * e)
    for msk, rt in dem_terms:
        rebill += rt * (float(e[msk].max()) if np.any(msk) else 0.0)
    abs_err = abs(rebill - cost)
    assert abs_err < 1.0, f"Re-bill err {abs_err:.4f}"
    return dict(cost=cost, e=e, max_sim=max_sim, abs_err=abs_err, n_cuts=n_cuts)


def milp_check(demand, cop, cap_e, tes_cap, lin_price, floor_val=0.0):
    T = len(lin_price)
    chg = float(max(np.max(demand), 1.0))
    pl = Plant(demand=demand, cop=cop, import_cap=cap_e, charge=chg, discharge=chg,
               store=tes_cap, eta_c=my.ETA_C, eta_d=my.ETA_D, retention=my.RETENTION)
    m = Model(pl, T)
    bl = m.blocks
    neg = np.where(lin_price <= floor_val)[0]
    nb = len(neg)
    n_var = 5 * T + nb
    cvec = np.zeros(n_var)
    cvec[bl["e"]] = lin_price
    lb = np.r_[m.lb, np.zeros(nb)]
    ub = np.r_[m.ub, np.ones(nb)]
    integ = np.r_[np.zeros(5 * T), np.ones(nb)]
    A_eq = coo_matrix((m.A.data, m.A.nonzero()), shape=(2 * T, n_var)).tocsc()
    rr, cc, vv, bup = [], [], [], []
    row = 0
    for k, t in enumerate(neg):
        rr.extend([row, row]); cc.extend([int(bl["c"][t]), 5 * T + k]); vv.extend([1.0, -chg]); bup.append(0.0); row += 1
        rr.extend([row, row]); cc.extend([int(bl["d"][t]), 5 * T + k]); vv.extend([1.0, chg]); bup.append(chg); row += 1
    cons = [LinearConstraint(A_eq, m.b, m.b)]
    if nb > 0:
        cons.append(LinearConstraint(coo_matrix((vv, (rr, cc)), shape=(row, n_var)).tocsc(), -np.inf, np.array(bup)))
    res = milp(c=cvec, integrality=integ, bounds=Bounds(lb, ub), constraints=cons, options={"mip_rel_gap": 1e-6})
    if not res.success:
        raise RuntimeError(res.message)
    return float(res.fun), float(np.max(np.minimum(res.x[bl["c"]], res.x[bl["d"]]))), nb, float(res.x[bl["d"]][neg].sum())


def make_pwl_cal(nl0, qp, r_var):
    qval = float(np.quantile(nl0, qp))
    s0 = np.maximum(0.0, nl0 - qval)
    return dict(kind="pwl", qp=qp, qval=qval, k=r_var / (BASE_MW_E * float(s0.sum())))


def make_roll_pwl_adder(nl_hist, nl1, qp, k, win=8760):
    """Daily-updated strictly causal rolling trailing-W q_p threshold on pwl ramp."""
    hist = np.concatenate([nl_hist, nl1])
    off = len(nl_hist)
    T = len(nl1)
    add = np.zeros(T)
    for d0 in range(0, T, 24):
        idx_end = off + d0
        idx_start = max(0, idx_end - win)
        qval = float(np.quantile(hist[idx_start:idx_end], qp))
        d1 = min(T, d0 + 24)
        add[d0:d1] = k * np.maximum(0.0, nl1[d0:d1] - qval)
    return add


def run_tariff_row(nm, cur, p, tax, nl_cal, nl_eval, r_ref, mo_idx, mef, floor_val,
                   cp_terms=None, cp_lbl=None, causal=True, nl_hist=None):
    """Compare Fix50 + {top200_cliff, roll365_q200, pwl_90, pwl_80, NCP, optional CP}."""
    T = len(p)
    alpha = 0.50
    fix_fee = alpha * r_ref
    r_var = (1.0 - alpha) * r_ref
    base_e = np.full(T, BASE_MW_E)
    h_pk = int(np.argmax(nl_eval))

    # Oracle top200 reference for SavRet% & CNL_ret
    orc_m = np.zeros(T, dtype=bool)
    orc_m[np.argsort(nl_eval)[-200:]] = True
    orc_rate = r_var / BASE_MW_E
    lp0 = p + tax
    s_orc = solve_var_demand_lp(np.ones(T), 2.5, 0.8, 8.0, lp0, [(orc_m, orc_rate)], floor_mask=(p <= floor_val))
    b0_orc = float(fsum(lp0 * base_e)) + fix_fee + orc_rate * BASE_MW_E
    orc_sav = b0_orc - (s_orc["cost"] + fix_fee)
    orc_cnl = 100.0 * float((s_orc["e"] - base_e) @ mef) / float(base_e.sum() * np.mean(mef[p > floor_val]))

    print(f"\n  --- {nm} ({cur}, R_ref={r_ref:,.0f}/yr, tax={tax:.2f}, {'causal t-1->t' if causal else 'within-year diag'}) ---")
    print(f"  {'Tariff':15s} | {'Stat%':>6s} | {'AllEl%':>6s} | {'SavRet%':>7s} | {'Saved':>12s} | {'CNL%':>7s} | {'<=flr%':>6s} | {'1hSpk':>10s}")
    variants = ["top200_cliff", "pwl_90", "pwl_80", "NCP_mo"]
    if causal and nl_hist is not None:
        variants.insert(1, "roll365_q200")
    if cp_terms is not None:
        variants.append(cp_lbl)

    max_err = 0.0
    for v in variants:
        if v == "top200_cliff":
            thr = float(np.sort(nl_cal)[-200])
            al_m = nl_eval >= thr
            add = np.zeros(T)
            dem_t = [(al_m, orc_rate)]
            stat_rev = fix_fee + orc_rate * BASE_MW_E * (1.0 if np.any(al_m) else 0.0)
            flr_sh = 100.0 * int((al_m & (p <= floor_val)).sum()) / int(al_m.sum()) if np.any(al_m) else 0.0
            spk = 0.80 * orc_rate if al_m[h_pk] else 0.0
        elif v == "roll365_q200":
            hist = np.concatenate([nl_hist, nl_eval])
            off = len(nl_hist)
            al_m = np.zeros(T, dtype=bool)
            for d0 in range(0, T, 24):
                ie = off + d0
                thr = float(np.quantile(hist[max(0, ie - 8760):ie], 1.0 - 200.0 / 8760.0))
                d1 = min(T, d0 + 24)
                al_m[d0:d1] = nl_eval[d0:d1] >= thr
            add = np.zeros(T)
            dem_t = [(al_m, orc_rate)]
            stat_rev = fix_fee + orc_rate * BASE_MW_E * (1.0 if np.any(al_m) else 0.0)
            flr_sh = 100.0 * int((al_m & (p <= floor_val)).sum()) / int(al_m.sum()) if np.any(al_m) else 0.0
            spk = 0.80 * orc_rate if al_m[h_pk] else 0.0
        elif v in ("pwl_90", "pwl_80"):
            qp = 0.90 if v == "pwl_90" else 0.80
            cal = make_pwl_cal(nl_cal, qp, r_var)
            add = cal["k"] * np.maximum(0.0, nl_eval - cal["qval"])
            dem_t = []
            stat_rev = fix_fee + float(fsum(add * base_e))
            flr_sh = 100.0 * float(add[p <= floor_val].sum()) / float(add.sum()) if add.sum() > 0 else 0.0
            spk = 0.80 * float(add[h_pk])
        elif v == "NCP_mo":
            add = np.zeros(T)
            rm = r_var / (12.0 * BASE_MW_E)
            dem_t = [(mo_idx == m, rm) for m in range(12)]
            stat_rev = r_ref
            flr_sh = 0.0
            spk = 0.80 * rm
        else:
            # Explicit CP terms (4CP / 5CP / 1CP / 12CP) under Fix50
            add = np.zeros(T)
            dem_t = cp_terms
            stat_rev = fix_fee + sum(rt * BASE_MW_E for _, rt in cp_terms)
            cp_any = np.logical_or.reduce([m for m, _ in cp_terms])
            flr_sh = 100.0 * int((cp_any & (p <= floor_val)).sum()) / max(1, int(cp_any.sum()))
            spk = 0.80 * float(cp_terms[0][1])

        lin_p = p + tax + add
        sol = solve_var_demand_lp(np.ones(T), 2.5, 0.8, 8.0, lin_p, dem_t, floor_mask=(lin_p <= floor_val))
        max_err = max(max_err, sol["abs_err"])
        ae_rev = fix_fee + float(fsum(add * sol["e"])) + sum(rt * (float(sol["e"][m].max()) if np.any(m) else 0.0) for m, rt in dem_t)
        if v == "top200_cliff" and causal:
            # Bill causally-dispatched operator ex-post on actual oracle top-200 cliff
            b_cau = float(fsum(lp0 * sol["e"])) + fix_fee + orc_rate * float(sol["e"][orc_m].max())
            sav = b0_orc - b_cau
        else:
            b0 = float(fsum(lin_p * base_e)) + fix_fee + sum(rt * BASE_MW_E for _, rt in dem_t)
            sav = b0 - (sol["cost"] + fix_fee)
        sav_ret = 100.0 * sav / orc_sav if orc_sav > 0 else 0.0
        cnl = 100.0 * float((sol["e"] - base_e) @ mef) / float(base_e.sum() * np.mean(mef[p > floor_val]))
        print(f"  {v:15s} | {100*stat_rev/r_ref:5.1f}% | {100*ae_rev/r_ref:5.1f}% | {sav_ret:6.1f}% | "
              f"{sav:12,.0f} | {cnl:+6.2f}% | {flr_sh:5.2f}% | {spk:10,.0f}")
    print(f"    [check] oracle Sav={cur} {orc_sav:,.0f}, CNL={orc_cnl:+.2f}%, max|rebill-LP|={cur} {max_err:.4f}"
          + (f" | NL q90 cal={np.quantile(nl_cal,0.9):,.0f} eval={np.quantile(nl_eval,0.9):,.0f} mean={nl_cal.mean():,.0f}->{nl_eval.mean():,.0f} max={nl_cal.max():,.0f}->{nl_eval.max():,.0f}" if causal else ""))
    return max_err


def main():
    print("=" * 116)
    print("GLOBAL & REAL-LOAD STRESS TEST: BASIS A Fix50 + pwl_90 (ZERO NEW FETCHES, NATIVE CURRENCIES, ZERO PJM)")
    print("=" * 116)

    # =========================================================================
    # [1a] NON-EU CAUSAL t-1 -> t TRANSITIONS
    # =========================================================================
    print("\n[1a] NON-EU CAUSAL t-1 -> t TRANSITIONS (Basis A alpha=0.50, Const COP=2.5, 0.8/8, 95% RTE)")

    # 1. JP Kyushu (FY24 -> FY25; JEPX floor <= 0.01 JPY/kWh = 10.01 JPY/MWh)
    jp_all, *_ = jpd.load_jepx_all("/tmp/rgw_heat/jp")
    ky_tso, *_ = jpd.load_direct_tso(Path("/tmp/rgw_heat/jp/raw/kyushu"), interval_end=True, flip_interc=True)
    _, ky24 = jpd.build_window(ky_tso, jp_all, "Kyushu", datetime(2024, 4, 1))
    _, ky25 = jpd.build_window(ky_tso, jp_all, "Kyushu", datetime(2025, 4, 1))
    ky_rref = (12.0 * jpd.KYUDEN_TD_HV_BASIC_85 + 8760.0 * jpd.KYUDEN_TD_HV_VOL) * BASE_MW_E
    ky_mef = jpd.fit_empirical_mefs(ky25)["curt100"]
    run_tariff_row("JP Kyushu FY24->25", "JPY", ky25["price"], jpd.RE_LEVY_FY25,
                   ky24["nl_vre"], ky25["nl_vre"], ky_rref, np.asarray(ky25["month"], int),
                   ky_mef, 10.01, causal=True, nl_hist=ky24["nl_vre"])

    # 2. ERCOT HB_WEST (2024 -> 2025; net load from aedessler 2024 + EIA-930 2025)
    er25_rt = erd.load_rtm_15min(Path("/tmp/rgw_ercot/RTMLZHBSPP_2025.csv"), 2025)
    ew_p25 = er25_rt["HB_WEST"].reshape(8760, 4).mean(axis=1)
    _, er_nl24 = cd.load_ercot_2024_nl("/tmp/rgw_ercot/aedessler_ercot_2024.csv")
    eia_er = usn.load_eia_ba(Path("/tmp/rgw_heat/us_spp_nyiso/eia"), "ERCO")
    er_dem25, _ = cd.interp_nans(eia_er["dem"])
    er_wnd25, _ = cd.interp_nans(eia_er["wind"])
    er_sol25, _ = cd.interp_nans(eia_er["sol"])
    er_mo = np.array([(datetime(2025, 1, 1, 0, 0, tzinfo=CT).astimezone(timezone.utc) + timedelta(hours=h)).astimezone(CT).month - 1 for h in range(8760)], int)
    er_t_utc = [int((datetime(2025, 1, 1, 0, 0, tzinfo=CT).astimezone(timezone.utc) + timedelta(hours=h)).timestamp()) for h in range(8760)]
    est_t_utc = [int((datetime(2025, 1, 1, 0, 0, tzinfo=EST) + timedelta(hours=h)).timestamp()) for h in range(8760)]
    er_dem25_ct = np.interp(er_t_utc, est_t_utc, er_dem25)
    er_nl25_ct = np.interp(er_t_utc, est_t_utc, er_dem25 - er_wnd25 - er_sol25)
    er_4cp_hrs = [max([i for i in range(8760) if er_mo[i] == m - 1], key=lambda i: float(er_dem25_ct[i])) for m in (6, 7, 8, 9)]
    er_rref = (12.0 * erd.ONCOR_TRANS_4CP + 12.0 * erd.ONCOR_TRANS_DIST) * BASE_MW_E
    er_4cp_terms = [(np.arange(8760) == h, (0.50 * er_rref / BASE_MW_E) / 4.0) for h in er_4cp_hrs]
    ew_mef = np.where(ew_p25 <= 0.0, 0.0, 450.0)
    run_tariff_row("ERCOT HB_WEST 24->25", "USD", ew_p25, 0.0, er_nl24, er_nl25_ct,
                   er_rref, er_mo, ew_mef, 0.0, cp_terms=er_4cp_terms, cp_lbl="ERCOT_4CP_cal",
                   causal=True, nl_hist=er_nl24)

    # 3 & 4. AU SA1 & VIC1 (2024 -> 2025; 2024 is 8,784h leap year, 2025 is 8,760h)
    au_path = "workspace/agy/industrial-heat/au/nem_cache.npz"
    au_mo = np.array([(datetime(2025, 1, 1, 0, 0) + timedelta(hours=h)).month - 1 for h in range(8760)], int)
    sa1_milp_bundle = None
    with np.load(au_path, allow_pickle=True) as z:
        cats = list(z["cats"])
        regs = list(z["regs"])
        for reg in ("SA1", "VIC1"):
            si = regs.index(reg)
            p25 = z["y25_rrp"][si].reshape(-1, 12).mean(axis=1).astype(float)
            nl24 = (z["y24_dem"][si] - z["y24_ss_wnd_u"][si] - z["y24_ss_sol_u"][si]).reshape(-1, 12).mean(axis=1).astype(float)
            dem25 = z["y25_dem"][si].reshape(-1, 12).mean(axis=1).astype(float)
            ni25 = z["y25_net_int"][si].reshape(-1, 12).mean(axis=1).astype(float)
            curt25 = (z["y25_ss_wnd_c"][si] + z["y25_ss_sol_c"][si]).reshape(-1, 12).mean(axis=1).astype(float)
            nl25 = (z["y25_dem"][si] - z["y25_ss_wnd_u"][si] - z["y25_ss_sol_u"][si]).reshape(-1, 12).mean(axis=1).astype(float)
            fuel25 = z["y25_fuel_h"][si].astype(float)
            mef = aud.build_region_mefs(reg, p25, dem25, ni25, curt25, fuel25, cats)[0]["Curt100"]
            if reg == "SA1":
                dt_a = [datetime(2025, 1, 1) + timedelta(hours=h) for h in range(8760)]
                is_pk = np.array([d.weekday() < 5 and 7 <= d.hour < 21 for d in dt_a], dtype=bool)
                lbad_e = np.where(is_pk, aud.SAPN_PEAK_ENE, aud.SAPN_OFFP_ENE)
                au_rref = float(fsum(lbad_e * BASE_MW_E) + (aud.SAPN_PEAK_DEM_MW + aud.SAPN_ANYTIME_DEM_MW) * BASE_MW_E)
                sa1_milp_bundle = (p25, nl24, nl25, au_rref)
            else:
                au_rref = float((aud.CITI_ROLL_DEM_MW_YR + 4.0 * aud.CITI_SUM_INC_MW_MO) * BASE_MW_E)
            run_tariff_row(f"AU {reg} 24->25", "AUD", p25, 0.0, nl24, nl25, au_rref, au_mo, mef, 0.0, causal=True, nl_hist=nl24)

    # =========================================================================
    # [1b] NON-EU WITHIN-YEAR DIAGNOSTICS (NO PRIOR-YEAR LOAD CACHE)
    # =========================================================================
    print("\n" + "-" * 116)
    print("[1b] NON-EU WITHIN-YEAR DIAGNOSTICS (pwl_90 vs top200_cliff vs 5CP/1CP/12CP/NCP, Basis A alpha=0.50)")
    print("-" * 116)

    # ON IESO 2024 (CAD, 5CP across distinct peak days, exact ON_GA_POOL_2024 * 5 formula)
    on24 = cid.load_ieso_year(2024)
    on_p = np.asarray(on24["hoep"], float)
    on_dem = np.asarray(on24["on_dem"], float)
    on_nl = on_dem - np.asarray(on24["gen"]["WIND"], float) - np.asarray(on24["gen"]["SOLAR"], float)
    on_mo = np.asarray(on24["mo"], int)
    by_day = {}
    for i, (dd, hh) in enumerate(on24["keys"]):
        v = float(on_dem[i])
        if dd not in by_day or v > by_day[dd][0]:
            by_day[dd] = (v, i)
    on_5cp_top = sorted(by_day.values(), reverse=True)[:5]
    on_5cp_idx = np.array([x[1] for x in on_5cp_top], int)
    on_pool_rate = cid.ON_GA_POOL_2024 / float(sum(x[0] for x in on_5cp_top)) * 5.0
    on_rref = (on_pool_rate + 12.0 * (cid.TH_DIST_MW_MO + cid.TH_RTSR_CONN_MW_MO) + len(on_p) * cid.TH_RTSR_NET_MWH) * BASE_MW_E
    on_5cp_terms = [(np.arange(len(on_p)) == h, (0.50 * on_rref / BASE_MW_E) / 5.0) for h in on_5cp_idx]
    on_mef = np.where(on_p <= 0.0, 0.0, 191.9)
    run_tariff_row("ON IESO 2024 (5CP)", "CAD", on_p, 0.0, on_nl, on_nl, on_rref, on_mo, on_mef, 0.0,
                   cp_terms=on_5cp_terms, cp_lbl="IESO_5CP_cal", causal=False)

    # NYISO N.Y.C. 2025 (USD, 1CP)
    ny_da25, _ = usn.load_nyiso_da(Path("/tmp/rgw_heat/us_spp_nyiso/nyiso"), 2025)
    ny_rt25, *_ = usn.load_nyiso_rt_hourly(Path("/tmp/rgw_heat/us_spp_nyiso/nyiso"), da_fallback=ny_da25)
    eia_ny = usn.load_eia_ba(Path("/tmp/rgw_heat/us_spp_nyiso/eia"), "NYIS")
    ny_dem, _ = cd.interp_nans(eia_ny["dem"])
    ny_wnd, _ = cd.interp_nans(eia_ny["wind"])
    ny_sol, _ = cd.interp_nans(eia_ny["sol"])
    ny_nl = ny_dem - ny_wnd - ny_sol
    est_mo = np.array([(datetime(2025, 1, 1, 0, 0, tzinfo=EST) + timedelta(hours=h)).month - 1 for h in range(8760)], int)
    ny_1cp = np.zeros(8760, dtype=bool); ny_1cp[int(np.argmax(ny_dem))] = True
    ce_rates = np.array([usn.CONED_LT_SUM if m in (5, 6, 7, 8) else usn.CONED_LT_WIN for m in range(12)])
    ny_rref = float((ce_rates.sum() + 8760.0 * usn.CONED_VOL_DEL) * BASE_MW_E)
    ny_1cp_terms = [(ny_1cp, 0.50 * ny_rref / BASE_MW_E)]
    cems_ny = usn.load_cems_group([Path("/tmp/rgw_heat/us_spp_nyiso/cems/emissions-hourly-2025-ny.csv")], {})
    ny_mef = np.where(ny_rt25["N.Y.C."] <= 0.0, 0.0, cems_ny["chg"])
    run_tariff_row("NYISO NYC 2025 (1CP)", "USD", ny_rt25["N.Y.C."], 0.0, ny_nl, ny_nl, ny_rref, est_mo, ny_mef, 0.0,
                   cp_terms=ny_1cp_terms, cp_lbl="NYISO_1CP_cal", causal=False)

    # MISO MEC.ALTW 2025 (USD, exact 12CP monthly peaks)
    mi_rt25 = usn.load_miso_csv(Path("/tmp/rgw_heat/us_spp_nyiso/miso_rt_hubs_2025.csv"), "node")
    eia_mi = usn.load_eia_ba(Path("/tmp/rgw_heat/us_spp_nyiso/eia"), "MISO")
    mi_dem, _ = cd.interp_nans(eia_mi["dem"])
    mi_wnd, _ = cd.interp_nans(eia_mi["wind"])
    mi_sol, _ = cd.interp_nans(eia_mi["sol"])
    mi_nl = mi_dem - mi_wnd - mi_sol
    mi_12cp_list = usn.make_monthly_cp_alert(mi_dem, est_mo, top_k=1)
    xc_rates = np.array([usn.XCEL_A14_SUM if m in (5, 6, 7, 8) else usn.XCEL_A14_WIN for m in range(12)])
    mi_rref = float(xc_rates.sum() * BASE_MW_E)
    mi_12cp_terms = [(np.isin(np.arange(8760), hrs), (0.50 * mi_rref / BASE_MW_E) / 12.0) for hrs in mi_12cp_list]
    cems_mnia = usn.load_cems_group([
        Path("/tmp/rgw_heat/us_spp_nyiso/cems/emissions-hourly-2025-mn.csv"),
        Path("/tmp/rgw_heat/us_spp_nyiso/cems/emissions-hourly-2025-ia.csv"),
    ], {"MN": 1, "IA": 1})
    mi_mef = np.where(mi_rt25["MEC.ALTW"] <= 0.0, 0.0, cems_mnia["chg"])
    run_tariff_row("MISO MEC.ALTW 2025", "USD", mi_rt25["MEC.ALTW"], 0.0, mi_nl, mi_nl, mi_rref, est_mo, mi_mef, 0.0,
                   cp_terms=mi_12cp_terms, cp_lbl="MISO_12CP_cal", causal=False)

    # =========================================================================
    # [2] REAL METERED INDUSTRIAL LOADS (VEA_62 1-shift & VEA_33 2-shift vs Flat)
    # =========================================================================
    print("\n" + "-" * 116)
    print("[2] REAL METERED VEA 2016 LOADS ON FR/DE-LU/ES/NL (2024->2025, EUR, Fix50+pwl_90 vs top200_cliff vs NCP)")
    print("-" * 116)
    vea_profs, vea_meta, vea_tsv_sha, vea_m_sha = rlv.load_vea_profiles("/tmp/rgw_heat/real_load")
    vea_lf = {m["id"]: m["lf_25"] for m in vea_meta}
    shapes = [
        ("Flat", np.ones(8760), 1.000),
        ("VEA_33_2sh", vea_profs["VEA_33 2-shift wd"], vea_lf[33]),
        ("VEA_62_1sh", vea_profs["VEA_62 1-shift day"], vea_lf[62]),
    ]
    print(f"  [VEA cache sha12: tsv={vea_tsv_sha}, master={vea_m_sha}]")
    print(f"  {'Grid':5s} {'Shape':10s} {'LF':>5s} {'Tariff':13s} | {'Base%R':>6s} | {'Rev%R':>6s} | {'€/MWh_th':>8s} | {'Sav€':>8s} | {'PkMW':>5s} | {'CNL%':>7s} | {'cuts':>4s}")
    vea_max_err = 0.0
    vea_max_sim = 0.0
    for tag, cfg in my.GRIDS.items():
        hs24, pr24, *_ = my.load_prices(tag, 2024, cfg["tz"])
        pp24 = my.load_pp(tag, 2024, hs24, cfg)
        hs25, pr25, *_ = my.load_prices(tag, 2025, cfg["tz"])
        pp25 = my.load_pp(tag, 2025, hs25, cfg)
        ds25 = dict(hs=hs25, price=pr25, **pp25)
        mf25 = my.build_mefs(ds25)
        nl24 = np.where(np.isfinite(pp24["nl"]), pp24["nl"], np.nanmedian(pp24["nl"]))
        nl25 = np.where(np.isfinite(pp25["nl"]), pp25["nl"], np.nanmedian(pp25["nl"]))
        mo25 = np.array([datetime.fromtimestamp(int(h), timezone.utc).astimezone(cfg["tz"]).month - 1 for h in hs25], int)
        fix_fee = 0.50 * cfg["r_ref"]
        r_var = 0.50 * cfg["r_ref"]
        lp0 = pr25 + cfg["elec_levy"]
        orc_m = np.zeros(8760, dtype=bool); orc_m[np.argsort(nl25)[-200:]] = True
        orc_r = r_var / BASE_MW_E
        cal_p = make_pwl_cal(nl24, 0.90, r_var)
        add_p = cal_p["k"] * np.maximum(0.0, nl25 - cal_p["qval"])
        thr_c = float(np.sort(nl24)[-200])
        al_c = nl25 >= thr_c
        ncp_r = r_var / (12.0 * BASE_MW_E)

        for snm, shp, lf in shapes:
            be_arr = shp / 2.5
            cap_e = max(0.8, float(be_arr.max()) * 1.25)
            for tnm, add, dterms in [
                ("top200_cliff", np.zeros(8760), [(al_c, orc_r)]),
                ("pwl_90", add_p, []),
                ("NCP_mo", np.zeros(8760), [(mo25 == m, ncp_r) for m in range(12)]),
            ]:
                lp = lp0 + add
                sol = solve_var_demand_lp(shp, 2.5, cap_e, 8.0, lp, dterms, floor_mask=(lp <= 0.0))
                rev = fix_fee + float(fsum(add * sol["e"])) + sum(rt * (float(sol["e"][m].max()) if np.any(m) else 0.0) for m, rt in dterms)
                if tnm == "top200_cliff":
                    base_rev = fix_fee + orc_r * float(be_arr[orc_m].max())
                    rev_expost = fix_fee + orc_r * float(sol["e"][orc_m].max())
                    b0 = float(fsum(lp0 * be_arr)) + base_rev
                    b1 = float(fsum(lp0 * sol["e"])) + rev_expost
                    rev_disp = rev_expost
                else:
                    base_rev = fix_fee + float(fsum(add * be_arr)) + sum(rt * float(be_arr[m].max()) for m, rt in dterms)
                    b0 = float(fsum(lp * be_arr)) + fix_fee + sum(rt * float(be_arr[m].max()) for m, rt in dterms)
                    b1 = sol["cost"] + fix_fee
                    rev_disp = rev
                cnl = 100.0 * float((sol["e"] - be_arr) @ mf25["nl_pb"]) / float(be_arr.sum() * mf25["avg_ci"])
                vea_max_err = max(vea_max_err, sol["abs_err"])
                vea_max_sim = max(vea_max_sim, sol["max_sim"])
                print(f"  {tag:5s} {snm:10s} {lf:5.3f} {tnm:13s} | {100*base_rev/cfg['r_ref']:5.1f}% | {100*rev_disp/cfg['r_ref']:5.1f}% | "
                      f"{rev_disp/8760.0:8.2f} | {b0-b1:8,.0f} | {sol['e'].max():5.2f} | {cnl:+6.2f}% | {sol['n_cuts']:4d}")
    print(f"    [check] VEA 36-case max|rebill-opt|=EUR {vea_max_err:.4f}, max_sim={vea_max_sim:.2e}")

    # =========================================================================
    # [3] CLOSED-LOOP BOUNDED ANNUAL TRUE-UP & ROLLING q_90 (2022->2025, +-10% DRIFT)
    # =========================================================================
    print("\n" + "-" * 116)
    print("[3] CLOSED-LOOP BOUNDED TRUE-UP (k_t = k_{t-1}*clamp(R_var/rev_{t-1}, 0.7, 1.4)) & pwl_90_roll365 (alpha=0.50)")
    print("-" * 116)
    print(f"  {'Drift':10s} {'Mode':16s} | {'22->23 Stat%':>14s} | {'23->24 Stat%':>14s} | {'24->25 Stat%':>14s} | {'All 12 min/max':>14s}")
    for dlabel, rate in [("0% (act)", 1.0), ("-10% cum", 0.90 ** (1/3)), ("+10% cum", 1.10 ** (1/3))]:
        for mode in ("pwl_90_fixed", "pwl_90_trueup", "pwl_90_roll365", "pwl_90_tu+r365"):
            by_yr = {2023: [], 2024: [], 2025: []}
            for tag, cfg in my.GRIDS.items():
                nls = {}
                for k, y in enumerate(my.YEARS):
                    hs, _, _, _ = my.load_prices(tag, y, cfg["tz"])
                    pp = my.load_pp(tag, y, hs, cfg)
                    nl = np.where(np.isfinite(pp["nl"]), pp["nl"], np.nanmedian(pp["nl"]))
                    nls[y] = nl * (rate ** k)
                fix_fee = 0.50 * cfg["r_ref"]
                r_var = 0.50 * cfg["r_ref"]
                cal22 = make_pwl_cal(nls[2022], 0.90, r_var)
                k_cur = cal22["k"]
                q_fixed = cal22["qval"]
                hist = nls[2022].copy()
                for y in (2023, 2024, 2025):
                    nl_y = nls[y]
                    if "r365" in mode or "roll365" in mode:
                        add = make_roll_pwl_adder(hist, nl_y, 0.90, k_cur, win=8760)
                    else:
                        add = k_cur * np.maximum(0.0, nl_y - q_fixed)
                    rev_var = float(fsum(add * np.full(len(nl_y), BASE_MW_E)))
                    by_yr[y].append(100.0 * (fix_fee + rev_var) / cfg["r_ref"])
                    if "trueup" in mode or "tu+" in mode:
                        fac = float(np.clip(r_var / max(rev_var, 1.0), 0.7, 1.4))
                        k_cur *= fac
                    hist = np.concatenate([hist, nl_y])
            alls = by_yr[2023] + by_yr[2024] + by_yr[2025]
            fmt = lambda v: f"{min(v):3.0f}/{np.median(v):3.0f}/{max(v):3.0f}"
            print(f"  {dlabel:10s} {mode:16s} | {fmt(by_yr[2023]):>14s} | {fmt(by_yr[2024]):>14s} | {fmt(by_yr[2025]):>14s} | {min(alls):5.1f}/{max(alls):5.1f}%")

    # =========================================================================
    # [4] EXACT HiGHS MILP SPOT-CHECKS ON pwl_90 (4 NON-EU CURRENCIES)
    # =========================================================================
    print("\n" + "-" * 116)
    print("[4] EXACT HiGHS MILP SPOT-CHECKS ON pwl_90 (4 NON-EU CURRENCIES, 0.8/8 CONST 2.5, alpha=0.50)")
    print("-" * 116)
    for nm, cur, p, tax, nl_c, nl_e, r_ref, flr in [
        ("JP Kyushu FY25", "JPY", ky25["price"], jpd.RE_LEVY_FY25, ky24["nl_vre"], ky25["nl_vre"], ky_rref, 10.01),
        ("ERCOT HB_WEST 25", "USD", ew_p25, 0.0, er_nl24, er_nl25_ct, er_rref, 0.0),
        ("AU SA1 25", "AUD", sa1_milp_bundle[0], 0.0, sa1_milp_bundle[1], sa1_milp_bundle[2], sa1_milp_bundle[3], 0.0),
        ("ON IESO 24", "CAD", on_p, 0.0, on_nl, on_nl, on_rref, 0.0),
    ]:
        cal = make_pwl_cal(nl_c, 0.90, 0.50 * r_ref)
        lin_p = p + tax + cal["k"] * np.maximum(0.0, nl_e - cal["qval"])
        g = solve_var_demand_lp(np.ones(len(p)), 2.5, 0.8, 8.0, lin_p, [], floor_mask=(lin_p <= flr))
        mc, ms, nb, nd = milp_check(np.ones(len(p)), 2.5, 0.8, 8.0, lin_p, floor_val=flr)
        print(f"  {nm:16s} ({nb:4d} <=flr bin): guard {cur} {g['cost']:,.2f} | MILP {cur} {mc:,.2f} (sim={ms:.1e}, neg_dis={nd:.1f}) | diff={g['cost']-mc:+.2f}")

    print("\nDONE GLOBAL & REAL-LOAD SMOOTH SCARCITY AUDIT")


if __name__ == "__main__":
    main()
