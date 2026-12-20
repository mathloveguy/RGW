"""Zero-lookahead causal dispatch & forecast-error stress test across P5 grids.

Tests how much of P5's oracle (perfect annual foresight) value and CO2 reduction
survives real-world operational uncertainty across 9 diverse grids (11 price zones,
4 native currencies — zero FX pooling, ZERO PJM data):

  EUR: FR (TURPE 7 LU), DE-LU (Westnetz MS), ES (CNMC 6.1TD), NL (Liander MS)
  AUD: AU SA1 (SAPN LBAD)
  USD: ERCOT HB_WEST & HB_HOUSTON (Oncor Trans 4CP),
       NYISO N.Y.C. & NORTH (ConEd SC-9 LT),
       MISO MEC.ALTW & MINN.HUB (Ameren DS-3 12CP / NCP)
  JPY: JP Kyushu (Kyuden HV 12-mo contract-demand ratchet)

Four information regimes (all 1.0 MW_th flat, 0.8 MW_e / 8 MWh_th, 95% RTE,
0.1%/h standing loss, Const COP = 2.5, HiGHS LP prohibiting simultaneous cycling
and discharging during p <= 0 when no peak alert is active):
  1. Horizon loss (energy-only): Oracle 8,760h vs Rolling 168h / 48h (commit 24h)
     vs Isolated 24h intraday-only (cyclic s_0 = s_24 = 4 MWh_th).
  2. DA -> RT mismatch:
     - Observed 2025 DA commit -> RT settle on NYISO (N.Y.C., NORTH),
       MISO (MINN.HUB, ILLINOIS.HUB), and ERCOT (HB_HOUSTON).
     - Calibrated synthetic AR(1) forecast error (rho=0.7, sigma=0/10/25/50% of
       2024 price std — zero 2025 scale leakage!) on grids without cached RT.
  3. Zero-lookahead top200_nl (2024 -> 2025 ex-ante static threshold tau_2024 &
     rate r_2024, plus trailing 365-day causal quantile, plus sigma_nl=0/3/6%
     net-load forecast error) on all 7 grids with cached 2024+2025 residual load.
  4. Peak-tariff fragility showdown: top200_nl vs ERCOT 4CP (ex-ante 2024->2025
     Jun-Sep trigger) vs Ameren DS-3 12CP (monthly peak-alert error) vs NCP /
     12-month ratchet (JP Kyushu, NYISO ConEd, NL Liander) under rolling MPC and
     a single unpredicted 1-hour 0.80 MW outage/spike event.

Re-uses verified read-only caches from prior P5 sessions; zero network calls.
Run from repository root:
    python3 projects/industrial-heat/marginal/causal_dispatch.py
"""
import csv
import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from math import fsum
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import de_dispatch as ded  # noqa: E402
import ercot_dispatch as erd  # noqa: E402
import es_dispatch as esd  # noqa: E402
import fr_dispatch as frd  # noqa: E402
import jp_dispatch as jpd  # noqa: E402
import nl_it_dispatch as nld  # noqa: E402
import us_spp_nyiso as usn  # noqa: E402
from storage import certify, check  # noqa: E402

ETA_RT = 0.95
ETA_C = ETA_D = float(np.sqrt(ETA_RT))
RETENTION = 0.999
CAP_E = 0.8
TES_CAP = 8.0
COP_C = 2.5
CHG_CAP = CAP_E * COP_C - 1.0  # 1.0 MW_th

CT = ZoneInfo("America/Chicago")
AMS = ZoneInfo("Europe/Amsterdam")
EST = timezone(timedelta(hours=-5))
JST = timezone(timedelta(hours=9))


def sha12(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:12]


def interp_nans(arr):
    """Linearly interpolate occasional missing hours (returns filled copy + count)."""
    a = np.asarray(arr, float).copy()
    bad = ~np.isfinite(a)
    n_bad = int(bad.sum())
    if n_bad > 0:
        good = np.flatnonzero(~bad)
        a[bad] = np.interp(np.flatnonzero(bad), good, a[good])
    return a, n_bad


def solve_window_lp(price_e, cop=COP_C, cap_e=CAP_E, tes_cap=TES_CAP,
                    eta_rt=ETA_RT, retention=RETENTION,
                    s_init=None, s_term=None, cyclic=True,
                    forbid_floor_dis=None, floor_val=0.0):
    """Fast certified HiGHS LP for arbitrary horizon T (cyclic or fixed s_init/s_term)."""
    T = len(price_e)
    p = np.asarray(price_e, float)
    if tes_cap <= 0.0:
        e = np.full(T, 1.0 / cop, float)
        return dict(e=e, c=np.zeros(T), d=np.zeros(T), s=np.zeros(T),
                    bill=float(fsum(e * p)), max_sim=0.0, gap=0.0)

    eta_c = eta_d = float(np.sqrt(eta_rt))
    chg_cap = max(0.1, float(cap_e * cop - 1.0))
    nvar = 4 * T  # e, c, d, s
    c_obj = np.zeros(nvar)
    scale = 1e-3 if np.max(np.abs(p)) > 1e3 else 1.0  # kJPY scaling for HiGHS stability
    c_obj[:T] = p * scale
    tie = 1e-7 * scale
    c_obj[T:2 * T] = tie

    idx = np.arange(T)
    if cyclic:
        prev_s = (idx - 1) % T
        eq_rows = np.concatenate([idx, idx, idx, T + idx, T + idx, T + idx, T + idx])
        eq_cols = np.concatenate([idx, T + idx, 2 * T + idx,
                                  3 * T + idx, 3 * T + prev_s, T + idx, 2 * T + idx])
        eq_vals = np.concatenate([np.full(T, cop), np.full(T, -1.0), np.ones(T),
                                  np.ones(T), np.full(T, -retention), np.full(T, -eta_c), np.full(T, 1.0 / eta_d)])
        b_eq = np.concatenate([np.ones(T), np.zeros(T)])
        n_eq = 2 * T
    else:
        # Non-cyclic: s[0] = retention * s_init + eta_c*c[0] - d[0]/eta_d
        # Optional soft/hard terminal constraint s[T-1] >= s_term (equality if s_term given)
        i_pos = np.arange(1, T)
        rows_l = [idx, idx, idx, np.array([T, T, T]),
                  T + i_pos, T + i_pos, T + i_pos, T + i_pos]
        cols_l = [idx, T + idx, 2 * T + idx, np.array([3 * T, T, 2 * T]),
                  3 * T + i_pos, 3 * T + (i_pos - 1), T + i_pos, 2 * T + i_pos]
        vals_l = [np.full(T, cop), np.full(T, -1.0), np.ones(T), np.array([1.0, -eta_c, 1.0 / eta_d]),
                  np.ones(T - 1), np.full(T - 1, -retention), np.full(T - 1, -eta_c), np.full(T - 1, 1.0 / eta_d)]
        b_l = [np.ones(T), np.array([retention * s_init]), np.zeros(T - 1)]
        n_eq = 2 * T
        if s_term is not None:
            rows_l.append(np.array([2 * T]))
            cols_l.append(np.array([3 * T + T - 1]))
            vals_l.append(np.array([1.0]))
            b_l.append(np.array([s_term]))
            n_eq += 1
        eq_rows = np.concatenate(rows_l)
        eq_cols = np.concatenate(cols_l)
        eq_vals = np.concatenate(vals_l)
        b_eq = np.concatenate(b_l)

    A_eq = coo_matrix((eq_vals, (eq_rows, eq_cols)), shape=(n_eq, nvar)).tocsr()
    dis_ub = np.ones(T, float)
    if forbid_floor_dis is None:
        blk = p <= floor_val
    else:
        blk = np.asarray(forbid_floor_dis, bool)
    dis_ub[blk] = 0.0
    lb = np.zeros(nvar)
    ub = np.r_[np.full(T, cap_e), np.full(T, chg_cap), dis_ub, np.full(T, tes_cap)]

    res = linprog(c_obj, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub],
                  method="highs", options={"primal_feasibility_tolerance": 1e-10, "dual_feasibility_tolerance": 1e-10})
    if not res.success:
        res = linprog(c_obj, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub], method="highs-ds")
    assert res.success, f"LP failed: {res.message}"

    cert = certify(c_obj, A_eq, b_eq, lb, ub, res.x, res.eqlin.marginals)
    check(cert, abs(cert["primal"]))
    x = res.x
    e, c, d, s = x[:T], x[T:2 * T], x[2 * T:3 * T], x[3 * T:4 * T]
    max_sim = float(np.max(np.minimum(c, d)))
    assert max_sim < 1e-6, f"Simultaneous cycling: {max_sim}"
    assert float(np.max(np.abs(cop * e + d - c - 1.0))) < 1e-6
    return dict(e=e, c=c, d=d, s=s, bill=float(fsum(e * p)), max_sim=max_sim, gap=cert["gap"])


def rolling_mpc(price_commit, horizon_h=48, commit_h=24, s0=4.0, isolated=False,
                forbid_floor_dis=None, floor_val=0.0):
    """Zero-lookahead daily MPC committing `commit_h` hours from a `horizon_h` window.

    When `isolated=True`, each day enforces terminal s_end = s0 (pure intraday arbitrage).
    """
    T = len(price_commit)
    e_out = np.zeros(T)
    c_out = np.zeros(T)
    d_out = np.zeros(T)
    s_out = np.zeros(T)
    s_cur = float(s0)
    max_sim = 0.0
    max_gap = 0.0
    for t0 in range(0, T, commit_h):
        t1 = min(T, t0 + horizon_h)
        k = min(commit_h, T - t0)
        p_w = price_commit[t0:t1]
        blk_w = None if forbid_floor_dis is None else forbid_floor_dis[t0:t1]
        # Force cyclic closure only on the very last day or isolated 24h windows
        s_term = s0 if (isolated or t1 == T) else None
        if t1 == T and not isolated:
            # Close back to s0 over final window so total annual SOC matches start
            s_term = s0
        sol = solve_window_lp(p_w, s_init=s_cur, s_term=s_term, cyclic=False,
                              forbid_floor_dis=blk_w, floor_val=floor_val)
        e_out[t0:t0 + k] = sol["e"][:k]
        c_out[t0:t0 + k] = sol["c"][:k]
        d_out[t0:t0 + k] = sol["d"][:k]
        s_out[t0:t0 + k] = sol["s"][:k]
        s_cur = float(sol["s"][k - 1])
        max_sim = max(max_sim, sol["max_sim"])
        max_gap = max(max_gap, sol["gap"])
    # Verify full-year heat balance & continuous SOC propagation
    assert float(np.max(np.abs(COP_C * e_out + d_out - c_out - 1.0))) < 1e-6
    s_prev = np.r_[s0, s_out[:-1]]
    assert float(np.max(np.abs(s_out - RETENTION * s_prev - ETA_C * c_out + d_out / ETA_D))) < 1e-6
    assert abs(s_out[-1] - s0) < 1e-6, f"End SOC drift: {s_out[-1]} vs {s0}"
    assert max_sim < 1e-6
    return dict(e=e_out, c=c_out, d=d_out, s=s_out, max_sim=max_sim, gap=max_gap)


def solve_oracle_demand_lp(price_e, month_idx, dem_rates=None, ratchet=0.0,
                           cp_rate_yr=0.0, cp_hours=None, dem_hours=None,
                           cls_idx=None, cls_b_w=None, floor_val=0.0):
    """Oracle 8,760h LP supporting monthly NCP/ratchet, CP, 12CP, and TURPE 5-class telescopic."""
    T = len(price_e)
    p = np.asarray(price_e, float)
    scale = 1e-3 if np.max(np.abs(p)) > 1e3 else 1.0
    n_base = 4 * T
    has_dem = dem_rates is not None and np.any(np.asarray(dem_rates) > 0.0)
    has_cp = cp_rate_yr > 0.0 and cp_hours is not None and len(cp_hours) > 0
    has_cls = cls_idx is not None and cls_b_w is not None
    n_dem = 25 if has_dem else 0
    n_cp = 1 if has_cp else 0
    n_cls = len(cls_b_w) if has_cls else 0
    nvar = n_base + n_dem + n_cp + n_cls

    c_obj = np.zeros(nvar)
    c_obj[:T] = p * scale
    c_obj[T:2 * T] = 1e-7 * scale
    if has_dem:
        c_obj[n_base + 13:n_base + 25] = np.asarray(dem_rates, float) * scale
    if has_cp:
        c_obj[n_base + n_dem] = float(cp_rate_yr) * scale
    if has_cls:
        c_obj[n_base + n_dem + n_cp:] = np.asarray(cls_b_w, float) * scale

    idx = np.arange(T)
    eq_rows = np.concatenate([idx, idx, idx, T + idx, T + idx, T + idx, T + idx])
    eq_cols = np.concatenate([idx, T + idx, 2 * T + idx,
                              3 * T + idx, 3 * T + ((idx - 1) % T), T + idx, 2 * T + idx])
    eq_vals = np.concatenate([np.full(T, COP_C), np.full(T, -1.0), np.ones(T),
                              np.ones(T), np.full(T, -RETENTION), np.full(T, -ETA_C), np.full(T, 1.0 / ETA_D)])
    A_eq = coo_matrix((eq_vals, (eq_rows, eq_cols)), shape=(2 * T, nvar)).tocsr()
    b_eq = np.r_[np.ones(T), np.zeros(T)]

    ur, uc, uv, bu = [], [], [], []
    rc = 0
    if has_dem:
        if dem_hours is not None:
            di = np.concatenate([np.asarray(dem_hours[m], int) for m in range(12)])
            dm = np.concatenate([np.full(len(dem_hours[m]), m, int) for m in range(12)])
            ur += [rc + np.arange(len(di)), rc + np.arange(len(di))]
            uc += [di, n_base + dm]
            uv += [np.ones(len(di)), np.full(len(di), -1.0)]
            bu.append(np.zeros(len(di)))
            rc += len(di)
        else:
            ur += [rc + idx, rc + idx]
            uc += [idx, n_base + month_idx]
            uv += [np.ones(T), np.full(T, -1.0)]
            bu.append(np.zeros(T))
            rc += T
        m12 = np.arange(12)
        ur += [rc + m12, rc + m12, rc + 12 + m12, rc + 12 + m12]
        uc += [n_base + m12, np.full(12, n_base + 12), n_base + m12, n_base + 13 + m12]
        uv += [np.ones(12), np.full(12, -1.0), np.ones(12), np.full(12, -1.0)]
        bu.append(np.zeros(24))
        rc += 24
        if ratchet > 0.0:
            ur += [rc + m12, rc + m12]
            uc += [np.full(12, n_base + 12), n_base + 13 + m12]
            uv += [np.full(12, ratchet), np.full(12, -1.0)]
            bu.append(np.zeros(12))
            rc += 12
    if has_cp:
        ah = np.asarray(cp_hours, int)
        ur += [rc + np.arange(len(ah)), rc + np.arange(len(ah))]
        uc += [ah, np.full(len(ah), n_base + n_dem)]
        uv += [np.ones(len(ah)), np.full(len(ah), -1.0)]
        bu.append(np.zeros(len(ah)))
        rc += len(ah)
    if has_cls:
        off = n_base + n_dem + n_cp
        nc = len(cls_b_w)
        # e[t] <= P_{cls_idx[t]} and P_0 <= P_1 <= ... <= P_{nc-1}
        ur += [rc + idx, rc + idx]
        uc += [idx, off + cls_idx]
        uv += [np.ones(T), np.full(T, -1.0)]
        bu.append(np.zeros(T))
        rc += T
        k = np.arange(nc - 1)
        ur += [rc + k, rc + k]
        uc += [off + k, off + k + 1]
        uv += [np.ones(nc - 1), np.full(nc - 1, -1.0)]
        bu.append(np.zeros(nc - 1))
        rc += nc - 1

    A_ub = coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc))),
                      shape=(rc, nvar)).tocsr() if rc > 0 else None
    b_ub = np.concatenate(bu) if rc > 0 else None

    blk = p <= floor_val
    if has_cp:
        blk[cp_hours] = False
    if has_dem and dem_hours is not None:
        for mh in dem_hours:
            blk[mh] = False
    dis_ub = np.where(blk, 0.0, 1.0)
    lb = np.zeros(nvar)
    ub = np.r_[np.full(T, CAP_E), np.full(T, CHG_CAP), dis_ub, np.full(T, TES_CAP),
               np.full(n_dem + n_cp + n_cls, CAP_E)]
    res = linprog(c_obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub],
                  method="highs", options={"primal_feasibility_tolerance": 1e-10, "dual_feasibility_tolerance": 1e-10})
    if not res.success:
        res = linprog(c_obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub], method="highs-ds")
    assert res.success, res.message
    z = None if A_ub is None else res.ineqlin.marginals
    cert = certify(c_obj, A_eq, b_eq, lb, ub, res.x, res.eqlin.marginals, A_ub, b_ub, z)
    check(cert, abs(cert["primal"]))
    x = res.x
    e, c, d = x[:T], x[T:2 * T], x[2 * T:3 * T]
    assert float(np.max(np.minimum(c, d))) < 1e-6
    bill = direct_bill(e, p, month_idx, dem_rates, ratchet, cp_rate_yr, cp_hours, dem_hours, cls_idx, cls_b_w)
    opt_no_tie = (cert["primal"] - float(1e-7 * scale * np.sum(c))) / scale
    err = abs(bill - opt_no_tie)
    assert err < 1.0, f"Re-billing err {err:.4f}"
    return dict(e=e, c=c, d=d, bill=bill, rebill_err=err, gap=cert["gap"])


def direct_bill(e, price_e, month_idx, dem_rates=None, ratchet=0.0,
                cp_rate_yr=0.0, cp_hours=None, dem_hours=None,
                cls_idx=None, cls_b_w=None, cp_mode="max"):
    tot = float(fsum(e * price_e))
    if dem_rates is not None:
        dr = np.asarray(dem_rates, float)
        if dem_hours is not None:
            p_mo = np.array([float(e[dem_hours[m]].max()) for m in range(12)])
        else:
            p_mo = np.array([float(e[month_idx == m].max()) for m in range(12)])
        b_mo = np.maximum(p_mo, ratchet * float(p_mo.max()))
        tot += float(fsum(dr * b_mo))
    if cp_rate_yr > 0.0 and cp_hours is not None and len(cp_hours) > 0:
        if cp_mode == "mean":
            tot += float(cp_rate_yr * float(np.mean(e[cp_hours])))
        else:
            tot += float(cp_rate_yr * float(e[cp_hours].max()))
    if cls_idx is not None and cls_b_w is not None:
        nc = len(cls_b_w)
        p_raw = np.array([float(e[cls_idx == i].max()) if np.any(cls_idx == i) else 0.0 for i in range(nc)])
        p_sub = np.maximum.accumulate(p_raw)
        tot += float(fsum(np.asarray(cls_b_w, float) * p_sub))
    return tot


def rolling_demand_mpc(price_e, month_idx, dem_rates=None, ratchet=0.0,
                       cp_rate_yr=0.0, cp_alert=None, dem_hours=None,
                       cls_idx=None, cls_b_w=None, horizon_h=48, commit_h=24, s0=4.0,
                       floor_val=0.0):
    """Causal rolling MPC with NO future-month peeking!

    Tracks realized billing-peak state-to-date within the current month (or year
    for ratchet/CP/class power). Only hours INSIDE the current 48h window can be
    shaved below the peak already incurred.
    """
    T = len(price_e)
    p = np.asarray(price_e, float)
    e_out = np.zeros(T)
    c_out = np.zeros(T)
    d_out = np.zeros(T)
    s_out = np.zeros(T)
    s_cur = float(s0)
    # Track realized peaks to date (100% causal!)
    mo_pk_seen = np.zeros(12)
    ann_pk_seen = 0.0
    cp_pk_seen = 0.0
    cls_pk_seen = np.zeros(len(cls_b_w)) if cls_b_w is not None else None
    dem_h_set = [set(map(int, mh)) for mh in dem_hours] if dem_hours is not None else None
    cp_set = set(map(int, cp_alert)) if cp_alert is not None else set()

    for t0 in range(0, T, commit_h):
        t1 = min(T, t0 + horizon_h)
        k = min(commit_h, T - t0)
        W = t1 - t0
        p_w = p[t0:t1].copy()
        scale = 1e-3 if np.max(np.abs(p)) > 1e3 else 1.0
        n_base = 4 * W
        ur, uc, uv, bu = [], [], [], []
        extra_c = []
        extra_lb = []
        extra_ub = []
        rc = 0
        nv = n_base

        # Monthly NCP / 12CP marginal peak above already-realized monthly peak
        if dem_rates is not None:
            mos_w = sorted(set(int(month_idx[t]) for t in range(t0, t1)))
            for m in mos_w:
                # Which hours in window contribute to month m billing peak?
                hs = [t - t0 for t in range(t0, t1)
                      if month_idx[t] == m and (dem_h_set is None or t in dem_h_set[m])]
                if not hs:
                    continue
                floor_m = max(mo_pk_seen[m], ratchet * ann_pk_seen)
                col_pm = nv
                nv += 1
                extra_c.append(float(dem_rates[m]) * scale)
                extra_lb.append(floor_m)
                extra_ub.append(CAP_E)
                # Penalize exceeding floor_m by marginal dem_rate[m]; if ratchet>0, also approximate
                # marginal cost of lifting annual max only on remaining months (without future peeking!)
                for h in hs:
                    ur += [rc, rc]
                    uc += [h, col_pm]
                    uv += [1.0, -1.0]
                    bu.append(0.0)
                    rc += 1
        # Coincident-peak (e.g., ERCOT 4CP) incremental peak above cp_pk_seen
        if cp_rate_yr > 0.0 and cp_set:
            hs = [t - t0 for t in range(t0, t1) if t in cp_set]
            if hs:
                col_cp = nv
                nv += 1
                extra_c.append(float(cp_rate_yr) * scale)
                extra_lb.append(cp_pk_seen)
                extra_ub.append(CAP_E)
                for h in hs:
                    ur += [rc, rc]
                    uc += [h, col_cp]
                    uv += [1.0, -1.0]
                    bu.append(0.0)
                    rc += 1
        # TURPE 5-class subscribed power above realized class peak-to-date
        if cls_idx is not None and cls_b_w is not None:
            nc = len(cls_b_w)
            off = nv
            nv += nc
            extra_c.extend(list(np.asarray(cls_b_w, float) * scale))
            extra_lb.extend(list(cls_pk_seen))
            extra_ub.extend([CAP_E] * nc)
            for h in range(W):
                ur += [rc, rc]
                uc += [h, off + int(cls_idx[t0 + h])]
                uv += [1.0, -1.0]
                bu.append(0.0)
                rc += 1
            for j in range(nc - 1):
                ur += [rc, rc]
                uc += [off + j, off + j + 1]
                uv += [1.0, -1.0]
                bu.append(0.0)
                rc += 1

        c_obj = np.zeros(nv)
        c_obj[:W] = p_w * scale
        c_obj[W:2 * W] = 1e-7 * scale
        if extra_c:
            c_obj[n_base:] = extra_c

        iw = np.arange(W)
        i_pos = np.arange(1, W)
        rows_l = [iw, iw, iw, np.array([W, W, W]),
                  W + i_pos, W + i_pos, W + i_pos, W + i_pos]
        cols_l = [iw, W + iw, 2 * W + iw, np.array([3 * W, W, 2 * W]),
                  3 * W + i_pos, 3 * W + (i_pos - 1), W + i_pos, 2 * W + i_pos]
        vals_l = [np.full(W, COP_C), np.full(W, -1.0), np.ones(W), np.array([1.0, -ETA_C, 1.0 / ETA_D]),
                  np.ones(W - 1), np.full(W - 1, -RETENTION), np.full(W - 1, -ETA_C), np.full(W - 1, 1.0 / ETA_D)]
        b_l = [np.ones(W), np.array([RETENTION * s_cur]), np.zeros(W - 1)]
        n_eq = 2 * W
        if t1 == T:
            rows_l.append(np.array([2 * W]))
            cols_l.append(np.array([3 * W + W - 1]))
            vals_l.append(np.array([1.0]))
            b_l.append(np.array([s0]))
            n_eq += 1
        A_eq = coo_matrix((np.concatenate(vals_l), (np.concatenate(rows_l), np.concatenate(cols_l))),
                          shape=(n_eq, nv)).tocsr()
        b_eq = np.concatenate(b_l)
        A_ub = coo_matrix((uv, (ur, uc)), shape=(rc, nv)).tocsr() if rc > 0 else None
        b_ub = np.asarray(bu, float) if rc > 0 else None

        blk = p_w <= floor_val
        for h in range(W):
            t = t0 + h
            if t in cp_set or (dem_h_set is not None and t in dem_h_set[int(month_idx[t])]):
                blk[h] = False
        lb = np.r_[np.zeros(n_base), extra_lb] if extra_lb else np.zeros(n_base)
        ub = np.r_[np.full(W, CAP_E), np.full(W, CHG_CAP), np.where(blk, 0.0, 1.0),
                   np.full(W, TES_CAP), extra_ub] if extra_ub else np.r_[
            np.full(W, CAP_E), np.full(W, CHG_CAP), np.where(blk, 0.0, 1.0), np.full(W, TES_CAP)]
        res = linprog(c_obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub], method="highs")
        if not res.success:
            res = linprog(c_obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub], method="highs-ds")
        assert res.success, res.message
        x = res.x
        e_out[t0:t0 + k] = x[:k]
        c_out[t0:t0 + k] = x[W:W + k]
        d_out[t0:t0 + k] = x[2 * W:2 * W + k]
        s_out[t0:t0 + k] = x[3 * W:3 * W + k]
        assert float(np.max(np.minimum(c_out[t0:t0 + k], d_out[t0:t0 + k]))) < 1e-6
        s_cur = float(s_out[t0 + k - 1])
        # Update causal peak memory strictly from realized committed hours
        for t in range(t0, t0 + k):
            m = int(month_idx[t])
            ev = float(e_out[t])
            if dem_h_set is None or t in dem_h_set[m]:
                mo_pk_seen[m] = max(mo_pk_seen[m], ev)
            ann_pk_seen = max(ann_pk_seen, mo_pk_seen[m])
            if t in cp_set:
                cp_pk_seen = max(cp_pk_seen, ev)
            if cls_pk_seen is not None:
                ci = int(cls_idx[t])
                cls_pk_seen[ci] = max(cls_pk_seen[ci], ev)
                cls_pk_seen = np.maximum.accumulate(cls_pk_seen)
    assert float(np.max(np.abs(COP_C * e_out + d_out - c_out - 1.0))) < 1e-6
    assert abs(s_out[-1] - s0) < 1e-6
    return dict(e=e_out, c=c_out, d=d_out, s=s_out)


def inject_spike(e_arr, c_arr, d_arr, idx, target_e=CAP_E):
    """Force 1-hour unplanned 0.80 MW draw (conservative upper-bound billing hit check)."""
    e2 = e_arr.copy()
    e2[idx] = target_e
    return e2


def make_ar1_noise(n, sigma_abs, rho=0.7, seed=0):
    rng = np.random.default_rng(seed)
    eps = np.zeros(n)
    innov = sigma_abs * np.sqrt(1.0 - rho * rho)
    for t in range(1, n):
        eps[t] = rho * eps[t - 1] + rng.normal(0.0, innov)
    return eps


def load_ec_nl24(path_p, path_pp):
    """Load Energy-Charts 2024 NL hourly price & residual load (CC BY 4.0 checked)."""
    pj = json.loads(Path(path_p).read_text())
    pp = json.loads(Path(path_pp).read_text())
    assert "CC BY 4.0" in pj.get("license_info", ""), f"Unexpected license: {pj.get('license_info')}"
    t0 = datetime(2024, 1, 1, 0, 0, tzinfo=AMS).astimezone(timezone.utc)
    t1 = datetime(2025, 1, 1, 0, 0, tzinfo=AMS).astimezone(timezone.utc)
    n = int((t1 - t0).total_seconds() // 3600)
    assert n == 8784
    pm = {int(ts): (np.nan if v is None else float(v)) for ts, v in zip(pj["unix_seconds"], pj["price"])}
    ts_pp = np.array(pp["unix_seconds"], np.int64)
    h_pp = (ts_pp // 3600) * 3600
    pt = {x["name"]: np.array([np.nan if v is None else float(v) for v in x["data"]]) for x in pp["production_types"]}
    by_h = {}
    for i, h in enumerate(h_pp):
        by_h.setdefault(int(h), []).append(i)
    price = np.empty(n)
    nl = np.empty(n)
    for j in range(n):
        hk = int((t0 + timedelta(hours=j)).timestamp())
        price[j] = pm.get(hk, np.nan)
        idxs = by_h.get(hk)
        if idxs:
            vals = pt["Residual load"][idxs]
            nl[j] = float(np.nanmean(vals)) if np.any(np.isfinite(vals)) else np.nan
        else:
            nl[j] = np.nan
    price, np_bad = interp_nans(price)
    nl, nn_bad = interp_nans(nl)
    return price, nl, np_bad, nn_bad


def load_ercot_dam_hou(path):
    """Deduplicate ERCOT 2025 DAM HB_HOUSTON (DST fallback fix -> exact 8,760 CT hrs)."""
    rows = [r for r in csv.DictReader(open(path)) if r["Region"] == "HB_HOUSTON"]
    dedup = []
    seen = set()
    for r in rows:
        key = (r["Date"], r["Hour"], r["SPP"])
        if key not in seen:
            seen.add(key)
            dedup.append(float(r["SPP"]))
    arr = np.array(dedup, float)
    assert len(arr) == 8760 and np.all(np.isfinite(arr)), f"Expected 8760 DAM hrs, got {len(arr)}"
    return arr


def load_ercot_2024_nl(path):
    rows = list(csv.DictReader(open(path)))
    assert len(rows) == 8760
    load = np.array([float(r["load"]) for r in rows], float)
    nl = np.array([float(r["net_load"]) for r in rows], float)
    return load, nl


def load_ercot_4cp_hours(eia_dem_2025):
    """Identify the 4 monthly Jun-Sep 2025 ERCOT peak-demand hours (CT)."""
    t0 = datetime(2025, 1, 1, 0, 0, tzinfo=CT)
    # EIA-930 array passed here is aligned to EST; map each EST hour to CT
    hrs = []
    for m in (6, 7, 8, 9):
        cands = [i for i in range(8760) if (datetime(2025, 1, 1, 0, 0, tzinfo=EST) + timedelta(hours=i)).astimezone(CT).month == m]
        pk = max(cands, key=lambda i: float(eia_dem_2025[i]))
        hrs.append(pk)
    return np.array(hrs, int)


def co2_pct(e1, e0, r):
    r0 = float(fsum(e0 * r))
    r1 = float(fsum(e1 * r))
    return 100.0 * (r1 - r0) / r0 if r0 > 0 else 0.0


def main():
    print("=== 1. DATA PROVENANCE & ZERO-LOOKAHEAD CACHE CHECK ===")
    # --- FR ---
    fr24 = frd.load_year("/tmp/rgw_heat/fr", 2024)
    fr25 = frd.load_year("/tmp/rgw_heat/fr", 2025)
    fr_nl24, _ = interp_nans(fr24["nl"])
    fr_nl25, fr_nb = interp_nans(fr25["nl"])
    fr_mef = frd.build_mefs(fr25)[0]["CurtNL"]
    fr_mo = np.array([d.month - 1 for d in fr25["dt_loc"]], int)
    fr_cls = np.array([frd.turpe_class(d, mode="trad") for d in fr25["dt_loc"]], int)
    fr_t7_w = frd.marginal_power_weights(frd.T7_LU_B)
    fr_t7_ene = frd.T7_LU_C[fr_cls] + np.array([frd.accise_elec_2025(d) for d in fr25["dt_loc"]])
    print(f"  FR     : sha25={sha12('/tmp/rgw_heat/fr/ec_price_fr_2025.json')} n24={len(fr24['price'])} n25={len(fr25['price'])} nl_interp={fr_nb}")

    # --- DE-LU ---
    sm_path = "/tmp/rgw_de_heat/smard_delu_2024_2025.json"
    sm = json.loads(Path(sm_path).read_text())
    _, de_db24, de24 = ded.load_smard_berlin(sm, 2024)
    _, de_db25, de25 = ded.load_smard_berlin(sm, 2025)
    de_mef = ded.build_mefs(de_db25, de25)["curt_nl_pb"]
    de_mo = np.array([d.month - 1 for d in de_db25], int)
    print(f"  DE-LU  : sha25={sha12(sm_path)} n24={len(de24['price_delu'])} n25={len(de25['price_delu'])}")

    # --- ES ---
    es24 = esd.load_year("workspace/agy/industrial-heat/es", 2024)
    es25 = esd.load_year("workspace/agy/industrial-heat/es", 2025)
    es_nl24, _ = interp_nans(es24["nl"])
    es_nl25, es_nb = interp_nans(es25["nl"])
    es_mef = esd.build_mefs(es25)[0]["CurtFoss"]
    es_mo = np.array([d.month - 1 for d in es25["dt_loc"]], int)
    print(f"  ES     : sha25={sha12('workspace/agy/industrial-heat/es/ree_spot_2025.json')} n24={len(es24['price'])} n25={len(es25['price'])} nl_interp={es_nb}")

    # --- NL ---
    nl24_p, nl24_nl, _, _ = load_ec_nl24("/tmp/rgw_heat/nl_it/ec_nl_price_2024.json", "/tmp/rgw_heat/nl_it/ec_nl_power_2024.json")
    nl25 = nld.load_country("/tmp/rgw_heat/nl_it", "NL", "ec_nl_price_2025.json", "ec_nl_power_2025.json",
                            "ec_nl_cbpf_2025.json", "ec_nl_price_2024.json", AMS, nld.EF_NL)
    nl_bins = [("<= 0", lambda x: x <= 0), ("(0, 50]", lambda x: (x > 0) & (x <= 50)),
               ("(50, 100]", lambda x: (x > 50) & (x <= 100)), ("(100, 150]", lambda x: (x > 100) & (x <= 150)),
               ("> 150", lambda x: x > 150)]
    nl_mef = nld.build_mefs(nl25, nl_bins)[0]["CurtNL"]
    nl_mo = np.array([d.month - 1 for d in nl25["dt_loc"]], int)
    print(f"  NL     : sha25={sha12('/tmp/rgw_heat/nl_it/ec_nl_price_2025.json')} n24={len(nl24_p)} n25={len(nl25['price'])} (CC BY 4.0 checked)")

    # --- AU SA1 ---
    au_path = "workspace/agy/industrial-heat/au/nem_cache.npz"
    with np.load(au_path, allow_pickle=True) as z:
        si = list(z["regs"]).index("SA1")
        cats = list(z["cats"])
        sa_p24 = z["y24_rrp"][si].reshape(-1, 12).mean(axis=1).astype(float)
        sa_nl24 = (z["y24_dem"][si] - z["y24_ss_wnd_u"][si] - z["y24_ss_sol_u"][si]).reshape(-1, 12).mean(axis=1).astype(float)
        sa_p25 = z["y25_rrp"][si].reshape(-1, 12).mean(axis=1).astype(float)
        sa_dem25 = z["y25_dem"][si].reshape(-1, 12).mean(axis=1).astype(float)
        sa_ni25 = z["y25_net_int"][si].reshape(-1, 12).mean(axis=1).astype(float)
        sa_ss_curt = (z["y25_ss_wnd_c"][si] + z["y25_ss_sol_c"][si]).reshape(-1, 12).mean(axis=1).astype(float)
        sa_nl25 = (z["y25_dem"][si] - z["y25_ss_wnd_u"][si] - z["y25_ss_sol_u"][si]).reshape(-1, 12).mean(axis=1).astype(float)
        sa_fuel = z["y25_fuel_h"][si].astype(float)
    import au_dispatch as aud
    sa_mef = aud.build_region_mefs("SA1", sa_p25, sa_dem25, sa_ni25, sa_ss_curt, sa_fuel, cats)[0]["Curt100"]
    sa_mo = np.array([(datetime(2025, 1, 1, 0, 0) + timedelta(hours=h)).month - 1 for h in range(8760)], int)
    print(f"  AU SA1 : sha25={sha12(au_path)} n24={len(sa_p24)} n25={len(sa_p25)}")

    # --- ERCOT HB_WEST & HB_HOUSTON (aligned to EST for EIA-930 2025 / CT for RTMLZHBSPP) ---
    er24_rt = erd.load_rtm_15min(Path("/tmp/rgw_ercot/RTMLZHBSPP_2024.csv"), 2024)
    er25_rt = erd.load_rtm_15min(Path("/tmp/rgw_ercot/RTMLZHBSPP_2025.csv"), 2025)
    ew_p24 = er24_rt["HB_WEST"].reshape(8784, 4).mean(axis=1)
    ew_p25 = er25_rt["HB_WEST"].reshape(8760, 4).mean(axis=1)
    eh_p25 = er25_rt["HB_HOUSTON"].reshape(8760, 4).mean(axis=1)
    eh_da25 = load_ercot_dam_hou("/tmp/rgw_ercot/dam_2025_hou_pan.csv")
    er_load24, er_nl24 = load_ercot_2024_nl("/tmp/rgw_ercot/aedessler_ercot_2024.csv")
    eia_er = usn.load_eia_ba(Path("/tmp/rgw_heat/us_spp_nyiso/eia"), "ERCO")
    er_dem25, er_nb = interp_nans(eia_er["dem"])
    er_wnd25, _ = interp_nans(eia_er["wind"])
    er_sol25, _ = interp_nans(eia_er["sol"])
    er_nl25 = er_dem25 - er_wnd25 - er_sol25
    # Map EIA-930 EST 2025 load to CT 2025 hours (shift 1h backward: EST=UTC-5, CST=UTC-6)
    er_mo = np.array([(datetime(2025, 1, 1, 0, 0, tzinfo=CT).astimezone(timezone.utc) + timedelta(hours=h)).astimezone(CT).month - 1 for h in range(8760)], int)
    er_t_utc = [int((datetime(2025, 1, 1, 0, 0, tzinfo=CT).astimezone(timezone.utc) + timedelta(hours=h)).timestamp()) for h in range(8760)]
    est_t_utc = [int((datetime(2025, 1, 1, 0, 0, tzinfo=EST) + timedelta(hours=h)).timestamp()) for h in range(8760)]
    er_dem25_ct = np.interp(er_t_utc, est_t_utc, er_dem25)
    er_nl25_ct = np.interp(er_t_utc, est_t_utc, er_nl25)
    er_4cp_hrs = np.array([max([i for i in range(8760) if er_mo[i] == m - 1], key=lambda i: float(er_dem25_ct[i])) for m in (6, 7, 8, 9)], int)
    # 2024 aedessler load timestamps: match to CT 2024 load months Jun-Sep for ex-ante 4CP threshold
    er_rows24 = list(csv.DictReader(open("/tmp/rgw_ercot/aedessler_ercot_2024.csv")))
    er_mo24 = np.array([datetime.fromisoformat(r["timestamp"]).astimezone(CT).month - 1 for r in er_rows24], int)
    # Price-gated TX CCGT/CEMS-scale proxy (450 kg/MWh for p>0, 0 for p<=0) for CO2-cut retention %
    ew_mef = np.where(ew_p25 <= 0.0, 0.0, 450.0)
    eh_mef = np.where(eh_p25 <= 0.0, 0.0, 450.0)
    print(f"  ERCOT  : sha25={sha12('/tmp/rgw_ercot/RTMLZHBSPP_2025.csv')} n24={len(ew_p24)} n25={len(ew_p25)} "
          f"dam_hou={len(eh_da25)} nl_interp={er_nb} 4CP_hrs={er_4cp_hrs.tolist()}")

    # --- NYISO N.Y.C. & NORTH ---
    ny_da25, _ = usn.load_nyiso_da(Path("/tmp/rgw_heat/us_spp_nyiso/nyiso"), 2025)
    ny_da24, _ = usn.load_nyiso_da(Path("/tmp/rgw_heat/us_spp_nyiso/nyiso"), 2024)
    ny_rt25, *_ = usn.load_nyiso_rt_hourly(Path("/tmp/rgw_heat/us_spp_nyiso/nyiso"), da_fallback=ny_da25)
    cems_ny = usn.load_cems_group([Path("/tmp/rgw_heat/us_spp_nyiso/cems/emissions-hourly-2025-ny.csv")], {})
    est_mo = np.array([(datetime(2025, 1, 1, 0, 0, tzinfo=EST) + timedelta(hours=h)).month - 1 for h in range(8760)], int)
    ny_nyc_mef = np.where(ny_rt25["N.Y.C."] <= 0.0, 0.0, cems_ny["chg"])
    ny_nth_mef = np.where(ny_rt25["NORTH"] <= 0.0, 0.0, cems_ny["chg"])
    print(f"  NYISO  : da25/rt25 verified, 2024 DA={len(ny_da24['NORTH'])}, NY CEMS chg={cems_ny['chg'].mean():.1f}")

    # --- MISO MEC.ALTW, MINN.HUB & ILLINOIS.HUB ---
    mi_da25 = usn.load_miso_csv(Path("/tmp/rgw_heat/us_spp_nyiso/miso_hubs_2025.csv"), "hub")
    mi_rt25 = usn.load_miso_csv(Path("/tmp/rgw_heat/us_spp_nyiso/miso_rt_hubs_2025.csv"), "node")
    cems_mnia = usn.load_cems_group([
        Path("/tmp/rgw_heat/us_spp_nyiso/cems/emissions-hourly-2025-mn.csv"),
        Path("/tmp/rgw_heat/us_spp_nyiso/cems/emissions-hourly-2025-ia.csv"),
    ], {"MN": 1, "IA": 1})
    cems_in = usn.load_cems_group([Path("/tmp/rgw_heat/us_spp_nyiso/cems/emissions-hourly-2025-in.csv")], {})
    eia_mi = usn.load_eia_ba(Path("/tmp/rgw_heat/us_spp_nyiso/eia"), "MISO")
    mi_12cp4h = usn.make_monthly_cp_alert(eia_mi["dem"], est_mo, top_k=4)
    mi_mec_mef = np.where(mi_rt25["MEC.ALTW"] <= 0.0, 0.0, cems_mnia["chg"])
    mi_min_mef = np.where(mi_rt25["MINN.HUB"] <= 0.0, 0.0, cems_mnia["chg"])
    print(f"  MISO   : sha_rt={sha12('/tmp/rgw_heat/us_spp_nyiso/miso_rt_hubs_2025.csv')} MNIA CEMS chg={cems_mnia['chg'].mean():.1f}")

    # --- JP Kyushu (FY2024 & FY2025) ---
    jp_all, *_ = jpd.load_jepx_all("/tmp/rgw_heat/jp")
    ky_tso, *_ = jpd.load_direct_tso(Path("/tmp/rgw_heat/jp/raw/kyushu"), interval_end=True, flip_interc=True)
    _, ky24 = jpd.build_window(ky_tso, jp_all, "Kyushu", datetime(2024, 4, 1))
    _, ky25 = jpd.build_window(ky_tso, jp_all, "Kyushu", datetime(2025, 4, 1))
    ky_mef = jpd.fit_empirical_mefs(ky25)["curt100"]
    ky_mo = np.asarray(ky25["month"], int)
    print(f"  JP Kyu : sha_sp25={sha12('/tmp/rgw_heat/jp/spot_summary_2025.csv')} n24={len(ky24['price'])} n25={len(ky25['price'])}")

    # === 0. ZERO-LOOKAHEAD LEAKAGE UNIT TEST ===
    # Mutating day >= 3 prices must NOT alter days 0..0 committed schedule under rolling 48h MPC!
    p_orig = nl25["price"].copy()
    p_mut = p_orig.copy()
    p_mut[48:] += 500.0
    m_a = rolling_mpc(p_orig[:168], horizon_h=48, commit_h=24)
    m_b = rolling_mpc(p_mut[:168], horizon_h=48, commit_h=24)
    assert np.array_equal(m_a["e"][:24], m_b["e"][:24]), "LEAKAGE DETECTED in rolling_mpc!"
    print("  ZERO-LEAKAGE CHECK: PASSED (day-0 commit bit-identical under +500 perturbation at t>=48h)")

    # === 2. EXP 1: PURE HORIZON LOSS (WHOLESALE ENERGY-ONLY) ===
    print("\n=== 2. EXP 1 — PURE HORIZON LOSS (ENERGY-ONLY, 0.8 MW / 8 MWh, 95% RTE, Const 2.5) ===")
    zones = [
        ("FR", "EUR", fr25["price"], fr24["price"], fr_mef, "CurtNL", 0.0, fr_nl25, fr_nl24, fr_mo),
        ("DE-LU", "EUR", de25["price_delu"], de24["price_delu"], de_mef, "CurtNL", 0.0, de25["load_resid"], de24["load_resid"], de_mo),
        ("ES", "EUR", es25["price"], es24["price"], es_mef, "CurtF", 0.0, es_nl25, es_nl24, es_mo),
        ("NL", "EUR", nl25["price"], nl24_p, nl_mef, "CurtNL", 0.0, nl25["nl"], nl24_nl, nl_mo),
        ("AU SA1", "AUD", sa_p25, sa_p24, sa_mef, "C100", 0.0, sa_nl25, sa_nl24, sa_mo),
        ("ERCOT HB_WEST", "USD", ew_p25, ew_p24, ew_mef, "CP0_450", 0.0, er_nl25_ct, er_nl24, er_mo),
        ("ERCOT HB_HOU", "USD", eh_p25, er24_rt["HB_HOUSTON"].reshape(8784, 4).mean(axis=1), eh_mef, "CP0_450", 0.0, er_nl25_ct, er_nl24, er_mo),
        ("NYISO N.Y.C.", "USD", ny_rt25["N.Y.C."], ny_da24["N.Y.C."], ny_nyc_mef, "CP0_chg", 0.0, None, None, est_mo),
        ("NYISO NORTH", "USD", ny_rt25["NORTH"], ny_da24["NORTH"], ny_nth_mef, "CP0_chg", 0.0, None, None, est_mo),
        ("MISO MEC.ALTW", "USD", mi_rt25["MEC.ALTW"], mi_rt25["MEC.ALTW"], mi_mec_mef, "CP0_chg", 0.0, None, None, est_mo),
        ("JP Kyushu", "JPY", ky25["price"], ky24["price"], ky_mef, "C100", 10.01, ky25["nl_vre"], ky24["nl_vre"], ky_mo),
    ]
    e0_flat = np.full(8760, 1.0 / COP_C)
    exp1_or = {}
    for nm, cur, p25, _, mef, mlbl, fval, *_ in zones:
        b0 = float(fsum(e0_flat * p25))
        s_or = solve_window_lp(p25, cyclic=True, floor_val=fval)
        s_168 = rolling_mpc(p25, horizon_h=168, commit_h=24, floor_val=fval)
        s_48 = rolling_mpc(p25, horizon_h=48, commit_h=24, floor_val=fval)
        s_24 = rolling_mpc(p25, horizon_h=24, commit_h=24, isolated=True, floor_val=fval)
        sv_or = b0 - s_or["bill"]
        c_or = co2_pct(s_or["e"], e0_flat, mef)
        def ret(sol):
            sv = b0 - float(fsum(sol["e"] * p25))
            cp = co2_pct(sol["e"], e0_flat, mef)
            return sv, 100.0 * sv / sv_or, cp
        v168, r168, c168 = ret(s_168)
        v48, r48, c48 = ret(s_48)
        v24, r24, c24 = ret(s_24)
        exp1_or[nm] = (b0, sv_or, c_or, s_or, s_48)
        print(f"  {nm:14s} ({cur}): Orc={sv_or:10,.0f} ({c_or:+6.2f}% {mlbl:7s}) | "
              f"168h={r168:5.1f}% ({c168:+6.2f}%) | 48h={r48:5.1f}% ({c48:+6.2f}%) | 24h={r24:5.1f}% ({c24:+6.2f}%)")

    # === 3. EXP 2 — REAL OBSERVED 2025 DA -> RT MISMATCH ===
    print("\n=== 3. EXP 2a — OBSERVED 2025 DA -> RT MISMATCH (0.8/8, 95% RTE, Const 2.5) ===")
    da_rt_cases = [
        ("NYISO N.Y.C.", ny_da25["N.Y.C."], ny_rt25["N.Y.C."], ny_nyc_mef),
        ("NYISO NORTH", ny_da25["NORTH"], ny_rt25["NORTH"], ny_nth_mef),
        ("MISO MINN.HUB", mi_da25["MINN.HUB"], mi_rt25["MINN.HUB"], mi_min_mef),
        ("MISO ILL.HUB", mi_da25["ILLINOIS.HUB"], mi_rt25["ILLINOIS.HUB"], np.where(mi_rt25["ILLINOIS.HUB"] <= 0.0, 0.0, cems_in["chg"])),
        ("ERCOT HB_HOU", eh_da25, eh_p25, eh_mef),
    ]
    for nm, p_da, p_rt, mef in da_rt_cases:
        b0_rt = float(fsum(e0_flat * p_rt))
        o_rt = solve_window_lp(p_rt, cyclic=True)
        o_da_exec = solve_window_lp(p_da, cyclic=True)
        m48_rt = rolling_mpc(p_rt, horizon_h=48, commit_h=24)
        m48_da = rolling_mpc(p_da, horizon_h=48, commit_h=24)
        sv_ort = b0_rt - o_rt["bill"]
        sv_oda = b0_rt - float(fsum(o_da_exec["e"] * p_rt))
        sv_m48rt = b0_rt - float(fsum(m48_rt["e"] * p_rt))
        sv_m48da = b0_rt - float(fsum(m48_da["e"] * p_rt))
        c_ort = co2_pct(o_rt["e"], e0_flat, mef)
        c_m48da = co2_pct(m48_da["e"], e0_flat, mef)
        corr = float(np.corrcoef(p_da, p_rt)[0, 1])
        mae = float(np.mean(np.abs(p_da - p_rt)))
        print(f"  {nm:14s}: r(DA,RT)={corr:.3f} MAE=${mae:5.2f} | OrcRT=${sv_ort:7,.0f} ({c_ort:+5.2f}%) | "
              f"OrcDA@RT=${sv_oda:7,.0f} ({100*sv_oda/sv_ort:5.1f}%) | "
              f"48hRT=${sv_m48rt:7,.0f} ({100*sv_m48rt/sv_ort:5.1f}%) | "
              f"48hDA@RT=${sv_m48da:7,.0f} ({100*sv_m48da/sv_ort:5.1f}%, CO2 {c_m48da:+5.2f}%)")

    # === 3b. SYNTHETIC AR(1) FORECAST-ERROR SWEEP (ZERO 2025 SCALE LEAKAGE: std from 2024!) ===
    print("\n=== 3b. EXP 2b — SYNTHETIC AR(1) PRICE ERROR SWEEP (rho=0.7, 5 seeds, sigma * std_2024; 48h MPC) ===")
    for nm, cur, p25, p24, mef, _, fval, *_ in [zones[0], zones[1], zones[2], zones[3], zones[4], zones[5], zones[10]]:
        b0, sv_or, _, _, _ = exp1_or[nm]
        sig_ref = float(np.std(p24))
        parts = []
        for frac in (0.0, 0.10, 0.25, 0.50):
            rets, co2s = [], []
            for sd in range(1 if frac == 0.0 else 5):
                p_hat = p25 + (make_ar1_noise(8760, frac * sig_ref, rho=0.7, seed=100 + sd) if frac > 0 else 0.0)
                sol = rolling_mpc(p_hat, horizon_h=48, commit_h=24, floor_val=fval)
                rets.append(100.0 * (b0 - float(fsum(sol["e"] * p25))) / sv_or)
                co2s.append(co2_pct(sol["e"], e0_flat, mef))
            parts.append(f"{int(frac*100)}%: {np.mean(rets):5.1f}% ({np.mean(co2s):+5.2f}%)")
        print(f"  {nm:14s} (std24={sig_ref:7.1f} {cur}): " + " | ".join(parts))

    # === 4. EXP 3 — ZERO-LOOKAHEAD top200_nl (2024 -> 2025 EX-ANTE THRESHOLD vs EXPANDING 365d) ===
    print("\n=== 4. EXP 3 — ZERO-LOOKAHEAD top200_nl (2024->2025 EX-ANTE vs ORACLE & TRAILING 365d, 48h MPC) ===")
    t200_cases = [
        ("FR", "EUR", fr25["price"], fr_nl25, fr_nl24, fr_mef, 0.0,
         float(direct_bill(e0_flat, np.zeros(8760), fr_mo, cls_idx=fr_cls, cls_b_w=fr_t7_w)), fr_t7_ene),
        ("DE-LU", "EUR", de25["price_delu"] + ded.IND_LEVIES_2025, de25["load_resid"], de24["load_resid"], de_mef, 0.0,
         float(ded.WN_MS_HI[0] * (1.0 / COP_C)), np.full(8760, ded.WN_MS_HI[1])),
        ("ES", "EUR", es25["price"], es_nl25, es_nl24, es_mef, 0.0,
         float(np.sum(esd.TOT_61TD_POW_MW) * (1.0 / COP_C)), np.zeros(8760)),  # 6.1TD flat 0.4 MW ref power
        ("NL", "EUR", nl25["price"] + nld.NL_MS_VAR_MWH + nld.NL_EB_ELEC_S4, nl25["nl"], nl24_nl, nl_mef, 0.0,
         float((nld.NL_MS_KW_CONT_MW_YR + 12.0 * nld.NL_MS_KW_MAX_MW_MO) * (1.0 / COP_C)), np.zeros(8760)),
        ("AU SA1", "AUD", sa_p25, sa_nl25, sa_nl24, sa_mef, 0.0,
         float((111288.50 + 22995.00) * (1.0 / COP_C)), np.zeros(8760)),  # SAPN LBAD peak+anytime
        ("ERCOT HB_WEST", "USD", ew_p25, er_nl25_ct, er_nl24, ew_mef, 0.0,
         float(12.0 * erd.ONCOR_TRANS_4CP * (1.0 / COP_C)), np.zeros(8760)),  # Oncor Trans 4CP
        ("JP Kyushu", "JPY", ky25["price"] + jpd.KYUDEN_TD_HV_VOL + jpd.RE_LEVY_FY25, ky25["nl_vre"], ky24["nl_vre"], ky_mef, 10.01,
         float(12.0 * jpd.KYUDEN_HV_BASIC_85 * jpd.PF_100_MULT * (1.0 / COP_C)), np.zeros(8760)),
    ]
    for nm, cur, p_base, nl25_a, nl24_a, mef, fval, rev_25, add_e in t200_cases:
        p_tot = p_base + add_e
        # True 2025 Oracle top200_nl
        top_or = np.argsort(nl25_a)[-200:]
        m_or = np.zeros(8760, bool)
        m_or[top_or] = True
        r_or = rev_25 / float(fsum(e0_flat[m_or]))
        p_or = p_tot + r_or * m_or
        b0_or = float(fsum(e0_flat * p_or))
        s_or = solve_window_lp(p_or, cyclic=True, floor_val=fval)
        sv_or = b0_or - s_or["bill"]
        c_or = co2_pct(s_or["e"], e0_flat, mef)

        # Ex-ante static 2024 threshold & rate (STRICT ZERO 2025 LEAKAGE!)
        tau_24 = float(np.quantile(nl24_a, 1.0 - 200.0 / len(nl24_a)))
        m_24 = nl25_a >= tau_24
        n_trig = int(m_24.sum())
        tp = int((m_24 & m_or).sum())
        prec = 100.0 * tp / max(1, n_trig)
        rec = 100.0 * tp / 200.0
        # Calibrate r_24 using same target network revenue / (200 * 0.4 MW) — revenue-neutral under 2024 count!
        r_24 = rev_25 / float(200.0 * (1.0 / COP_C))
        p_ex = p_tot + r_24 * m_24
        b0_ex = float(fsum(e0_flat * p_ex))
        s_ex48 = rolling_mpc(p_ex, horizon_h=48, commit_h=24, floor_val=fval)
        sv_ex = b0_ex - float(fsum(s_ex48["e"] * p_ex))
        c_ex = co2_pct(s_ex48["e"], e0_flat, mef)
        recov_e0 = 100.0 * float(fsum(e0_flat[m_24] * r_24)) / rev_25
        recov_e1 = 100.0 * float(fsum(s_ex48["e"][m_24] * r_24)) / rev_25

        # Net-load forecast error stress test (sigma_nl = 3%, 6% of nl_24 std, 3 seeds)
        nl_std24 = float(np.std(nl24_a))
        ex_errs = []
        for s_nl in (0.03, 0.06):
            rr = []
            for sd in range(3):
                nl_hat = nl25_a + make_ar1_noise(8760, s_nl * nl_std24, rho=0.7, seed=200 + sd)
                p_hat = p_tot + r_24 * (nl_hat >= tau_24)
                sh = rolling_mpc(p_hat, horizon_h=48, commit_h=24, floor_val=fval)
                rr.append(100.0 * (b0_ex - float(fsum(sh["e"] * p_ex))) / sv_or)
            ex_errs.append(f"err{int(s_nl*100)}%={np.mean(rr):5.1f}%")

        # Trailing causal 365-day adaptive quantile (updated daily at t0!)
        nl_cat = np.concatenate([nl24_a[-8760:], nl25_a])
        m_tr = np.zeros(8760, bool)
        for d in range(365):
            t0 = 24 * d
            win = nl_cat[t0:t0 + 8760]  # strictly prior 365 days!
            tq = float(np.quantile(win, 1.0 - 200.0 / 8760.0))
            m_tr[t0:t0 + 24] = nl25_a[t0:t0 + 24] >= tq
        tp_tr = int((m_tr & m_or).sum())
        p_tr = p_tot + r_24 * m_tr
        s_tr = rolling_mpc(p_tr, horizon_h=48, commit_h=24, floor_val=fval)
        sv_tr = float(fsum(e0_flat * p_tr)) - float(fsum(s_tr["e"] * p_tr))
        print(f"  {nm:14s} ({cur}): n_trig={n_trig:3d} P/R={prec:4.1f}%/{rec:4.1f}% revE0={recov_e0:5.1f}% revE1={recov_e1:4.1f}% | "
              f"Orc={sv_or:10,.0f} ({c_or:+6.2f}%) | Ex24={100*sv_ex/sv_or:5.1f}% ({c_ex:+6.2f}%) | "
              f"{' '.join(ex_errs)} | Trail365={int(m_tr.sum()):3d}h P/R={100*tp_tr/max(1,m_tr.sum()):4.1f}%/{100*tp_tr/200:4.1f}% {100*sv_tr/sv_or:5.1f}%")

    # === 5. EXP 4 — FRAGILITY SHOWDOWN: top200_nl vs 4CP vs 12CP vs NCP / 12-mo RATCHET ===
    print("\n=== 5. EXP 4 — PEAK-TARIFF FRAGILITY: ROLLING 48h MPC & SINGLE 1-HOUR MISS CLIFF ===")
    # 5a. ERCOT HB_WEST 4CP — exact PUCT MEAN of 4 monthly Jun-Sep coincident peaks!
    er_4cp_rate = 12.0 * erd.ONCOR_TRANS_4CP  # $75,130/MW-yr (applied to avg of 4 CP intervals = $18,782.5/MW each!)
    p_er_4cp = ew_p25.copy()
    p_er_4cp[er_4cp_hrs] += er_4cp_rate / 4.0
    o_4cp = solve_window_lp(p_er_4cp, cyclic=True, forbid_floor_dis=np.where(np.isin(np.arange(8760), er_4cp_hrs), False, ew_p25 <= 0.0))
    b0_4cp = direct_bill(e0_flat, ew_p25, er_mo, cp_rate_yr=er_4cp_rate, cp_hours=er_4cp_hrs, cp_mode="mean")
    b1_4cp_chk = direct_bill(o_4cp["e"], ew_p25, er_mo, cp_rate_yr=er_4cp_rate, cp_hours=er_4cp_hrs, cp_mode="mean")
    assert abs(b1_4cp_chk - o_4cp["bill"]) < 1e-6
    sv_4cp_or = b0_4cp - b1_4cp_chk
    print(f"  [ERCOT HB_WEST Oncor 4CP mean ($75,130/MW-yr = $18,783/MW/CP)] Oracle saved=${sv_4cp_or:,.0f} (err=${abs(b1_4cp_chk-o_4cp['bill']):.3f})")
    for k_alert in (5, 15, 30, 60):
        # Ex-ante 2024 threshold for top `k_alert` hours per Jun-Sep month
        alert = []
        for m in (6, 7, 8, 9):
            l24_m = er_load24[er_mo24 == m - 1]
            tq = float(np.quantile(l24_m, 1.0 - k_alert / len(l24_m)))
            cands = [i for i in range(8760) if er_mo[i] == m - 1 and er_dem25_ct[i] >= tq]
            alert.extend(cands)
        alert = np.array(sorted(alert), int)
        hits = int(sum(1 for h in er_4cp_hrs if h in set(alert)))
        # Realistic monthly 4CP commitment: plant avoids EVERY flagged alert hour inside its 48h window
        p_al = ew_p25.copy()
        p_al[alert] += er_4cp_rate / 4.0
        s_m = rolling_mpc(p_al, horizon_h=48, commit_h=24,
                          forbid_floor_dis=np.where(np.isin(np.arange(8760), alert), False, ew_p25 <= 0.0))
        b_m = direct_bill(s_m["e"], ew_p25, er_mo, cp_rate_yr=er_4cp_rate, cp_hours=er_4cp_hrs, cp_mode="mean")
        sv_m = b0_4cp - b_m
        print(f"    Ex-ante 2024 top-{k_alert:2d}h/mo: n_alert={len(alert):3d}h hits={hits}/4 | saved=${sv_m:7,.0f} ({100*sv_m/sv_4cp_or:5.1f}% of Orc)")
    e_miss1 = inject_spike(o_4cp["e"], None, None, int(er_4cp_hrs[0]), CAP_E)
    sv_miss1 = b0_4cp - direct_bill(e_miss1, ew_p25, er_mo, cp_rate_yr=er_4cp_rate, cp_hours=er_4cp_hrs, cp_mode="mean")
    print(f"    1 single unpredicted 4CP hr (0.80 MW): saved=${sv_miss1:7,.0f} ({100*sv_miss1/sv_4cp_or:5.1f}% of Orc, drop=${sv_4cp_or-sv_miss1:,.0f})")

    # 5b. MISO MEC.ALTW Ameren DS-3 12CP ($110.33/kW-yr) vs NCP vs single-month miss
    days_mo = np.array([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])
    am_mo = np.where(np.arange(12) < 5, usn.AMEREN_DS3_KW_DAY_1 * days_mo, usn.AMEREN_DS3_KW_DAY_2 * days_mo)
    p_mec = mi_rt25["MEC.ALTW"]
    o_12cp = solve_oracle_demand_lp(p_mec, est_mo, dem_rates=am_mo, dem_hours=mi_12cp4h)
    b0_12cp = direct_bill(e0_flat, p_mec, est_mo, dem_rates=am_mo, dem_hours=mi_12cp4h)
    sv_12cp_or = b0_12cp - o_12cp["bill"]
    m_12cp = rolling_demand_mpc(p_mec, est_mo, dem_rates=am_mo, dem_hours=mi_12cp4h)
    sv_12cp_m = b0_12cp - direct_bill(m_12cp["e"], p_mec, est_mo, dem_rates=am_mo, dem_hours=mi_12cp4h)
    # 1 missed peak hour in July (worst-case 1 month of 12 lost = $3,729!)
    jul_pk = int(mi_12cp4h[6][-1])
    e_12miss1 = inject_spike(o_12cp["e"], None, None, jul_pk, CAP_E)
    sv_12m1 = b0_12cp - direct_bill(e_12miss1, p_mec, est_mo, dem_rates=am_mo, dem_hours=mi_12cp4h)
    # Realistic 3 missed peak hours (e.g., shoulder cold-snap Feb/Oct/Dec)
    e_12miss3 = o_12cp["e"].copy()
    for mm in (1, 9, 11):
        e_12miss3[int(mi_12cp4h[mm][-1])] = CAP_E
    sv_12m3 = b0_12cp - direct_bill(e_12miss3, p_mec, est_mo, dem_rates=am_mo, dem_hours=mi_12cp4h)
    print(f"  [MISO MEC.ALTW Ameren DS-3 12CP ($110.33/kW-yr)] Oracle=${sv_12cp_or:,.0f} | 48hMPC=${sv_12cp_m:,.0f} ({100*sv_12cp_m/sv_12cp_or:.1f}%) | "
          f"1-mo miss=${sv_12m1:,.0f} ({100*sv_12m1/sv_12cp_or:.1f}%) | 3-mo miss=${sv_12m3:,.0f} ({100*sv_12m3/sv_12cp_or:.1f}%)")

    # 5c. NCP & 12-mo Ratchet fragility under rolling 48h MPC & single 1-hour 0.80 MW spike
    ncp_cases = [
        ("NYISO NYC ConEd LT", "USD", ny_rt25["N.Y.C."] + usn.CONED_VOL_DEL, est_mo,
         np.array([usn.CONED_LT_SUM if m in (5, 6, 7, 8) else usn.CONED_LT_WIN for m in range(12)]), 0.0, None, None),
        ("NL Liander MS NCP", "EUR", nl25["price"] + nld.NL_MS_VAR_MWH + nld.NL_EB_ELEC_S4, nl_mo,
         np.full(12, nld.NL_MS_KW_MAX_MW_MO), 0.0, None, None),
        ("JP Kyushu HV r100", "JPY", ky25["price"] + jpd.KYUDEN_TD_HV_VOL + jpd.RE_LEVY_FY25, ky_mo,
         np.full(12, jpd.KYUDEN_HV_BASIC_85 * jpd.PF_100_MULT), 1.0, None, None),
        ("FR TURPE 7 LU 5-cls", "EUR", fr_t7_ene + fr25["price"], fr_mo, None, 0.0, fr_cls, fr_t7_w),
    ]
    for nm, cur, pr, mo, dr, rat, ci, cw in ncp_cases:
        fval = 10.01 if cur == "JPY" else 0.0
        o = solve_oracle_demand_lp(pr, mo, dem_rates=dr, ratchet=rat, cls_idx=ci, cls_b_w=cw, floor_val=fval)
        b0 = direct_bill(e0_flat, pr, mo, dem_rates=dr, ratchet=rat, cls_idx=ci, cls_b_w=cw)
        sv_or = b0 - o["bill"]
        m = rolling_demand_mpc(pr, mo, dem_rates=dr, ratchet=rat, cls_idx=ci, cls_b_w=cw, floor_val=fval)
        sv_m = b0 - direct_bill(m["e"], pr, mo, dem_rates=dr, ratchet=rat, cls_idx=ci, cls_b_w=cw)
        # Single 1-hour unplanned 0.80 MW draw in July (or Pointe hour for FR)
        idx_sp = int(np.flatnonzero(ci == 0)[0]) if ci is not None else int(np.flatnonzero(mo == 6)[10])
        e_sp = inject_spike(o["e"], None, None, idx_sp, CAP_E)
        sv_sp = b0 - direct_bill(e_sp, pr, mo, dem_rates=dr, ratchet=rat, cls_idx=ci, cls_b_w=cw)
        print(f"  [{nm:20s}] Oracle={sv_or:10,.0f} {cur} (err={o['rebill_err']:.3f}) | "
              f"48hMPC={sv_m:10,.0f} ({100*sv_m/sv_or:5.1f}%) | "
              f"1-hr 0.80MW spike={sv_sp:10,.0f} ({100*sv_sp/sv_or:5.1f}%)")

    # Also compare single 1-hr 0.80 MW spike on ERCOT top200_nl (exact apples-to-apples vs 4CP!)
    er_rev25 = float(12.0 * erd.ONCOR_TRANS_4CP * (1.0 / COP_C))
    top_er = np.argsort(er_nl25_ct)[-200:]
    m_er = np.zeros(8760, bool)
    m_er[top_er] = True
    r_er = er_rev25 / float(fsum(e0_flat[m_er]))
    p_er200 = ew_p25 + r_er * m_er
    b0_er200 = float(fsum(e0_flat * p_er200))
    o_er200 = solve_window_lp(p_er200, cyclic=True)
    sv_er200 = b0_er200 - o_er200["bill"]
    e_er_sp = inject_spike(o_er200["e"], None, None, int(top_er[-1]), CAP_E)
    sv_er_sp = b0_er200 - float(fsum(e_er_sp * p_er200))
    print(f"  [ERCOT HB_WEST top200_nl] Oracle=${sv_er200:,.0f} | 1-hr 0.80MW spike=${sv_er_sp:,.0f} ({100*sv_er_sp/sv_er200:5.1f}%, drop=${sv_er200-sv_er_sp:,.0f})")

    print("\nALL CAUSAL DISPATCH SELF-CHECKS PASSED.")


if __name__ == "__main__":
    main()
