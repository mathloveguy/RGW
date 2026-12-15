"""Synthetic controls, honest conformal M&V intervals, retrofit power, and portfolio MDS on BDG2.

Extends projects/building-energy/bdg2.py on the same 1,432 non-Lamb Building Data Genome 2
electricity meters (Miller et al. 2020, CC BY-SA 4.0) to answer five open P4 questions:

  1. Structural drift floor vs peer weighting: compare weather regression alone and bdg2.py's
     10-peer median ratio against nonnegative Simplex Synthetic Control (25 peers) and
     4-fold blocked-time CV Ridge Synthetic Control (any site, stable-only donors, and
     same-site peers) on both 360d -> 56d (10,913 windows) and 360d -> 360d (883 meters).
  2. Honest 90% prediction intervals: decompose the textbook AR(1)-inflated 90% undercoverage
     (64.4% unscreened, 65.7% screened; ~50% on CV(RMSE) < 5%) into within-baseline
     non-stationarity (within-building leave-56d-block-out, LBO) vs cross-year structural
     breaks, then evaluate Leave-One-Site-Out (LOSO) split conformal calibration (raw,
     AR(1)-normalized, LBO-normalized, and hybrid) across the 18 held-out non-Lamb sites.
  3. Realistic retrofit shapes, honest power, and the stability-screen catch-22:
     - True detection power under honest one-sided 95% LOSO conformal thresholds (~5.4%
       placebo false-saving rate) for 5%-30% uniform cuts.
     - Seasonal bias of 56-day reports for a cooling-only 30% chiller efficiency cut on
       cooling-sensitive stable meters (winter vs summer).
     - Rejection rate of real projects by bdg2.py's baseline stability screen when
       commissioning / ramp-in starts 14 or 28 days before the formal project date.
  4. Honest 90% portfolio Minimum Detectable Saving (p90 |err| over 500 draws x 11 dates)
     for N = 1..300 meters, comparing unscreened vs stability-screened portfolios.
  5. Optional (--mmv PATH): sanity check on a real CC-0 documented cooling intervention
     (Singapore office Mixed-Mode Ventilation field study, Lei, Zhan & Chong 2025,
     dailyEnergy.csv, 92 weekdays, SHA-256 verified).

Run from the repository root:
    python3 projects/building-energy/controls.py BDG2_DIR [--mmv PATH_TO_DAILY_ENERGY_CSV]
"""
import csv
import hashlib
import sys
import time
import warnings
from datetime import date, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bdg2

MMV_SHA256 = "d4c85a6a30da298fbea4297fb92600e536107cfeb9da7ccca397f0c943cc3790"
INT_BLOCKS = ((0, 56), (60, 116), (120, 176), (180, 236), (240, 296), (304, 360))
RIDGE_ALPHAS = (0.1, 1.0, 10.0, 50.0, 200.0, 1000.0)


def fit_ols_resid(X0, y0):
    beta = np.linalg.lstsq(X0, y0, rcond=None)[0]
    return beta, y0 - X0 @ beta


def stability_flags(y0, e):
    half = len(e) // 2
    shift = abs((e[half:].mean() - e[:half].mean()) / y0.mean()) > 0.05
    last28 = abs(e[-min(28, half):].mean() / y0.mean()) > 0.05
    low = np.mean(y0 < 0.1 * np.median(y0)) > 0
    return shift or last28 or low


def simplex_proj(v):
    """Exact Euclidean projection onto the probability simplex {w >= 0, sum(w) = 1}."""
    u = np.sort(v)[::-1]
    cssv = np.cumsum(u) - 1.0
    ind = np.arange(1, len(v) + 1)
    cond = u - cssv / ind > 0
    rho = ind[cond][-1]
    theta = cssv[cond][-1] / rho
    return np.maximum(v - theta, 0.0)


def fit_simplex_sc(X, y, n_iter=200):
    """FISTA solver for min_{w in simplex} 0.5 * ||X w - y||_2^2."""
    p = X.shape[1]
    XtX = X.T @ X
    Xty = X.T @ y
    L = float(np.linalg.norm(XtX, ord=2)) + 1e-12
    w = np.full(p, 1.0 / p)
    z = w.copy()
    t = 1.0
    for _ in range(n_iter):
        grad = XtX @ z - Xty
        w_new = simplex_proj(z - grad / L)
        t_new = 0.5 * (1.0 + np.sqrt(1.0 + 4.0 * t * t))
        z = w_new + ((t - 1.0) / t_new) * (w_new - w)
        if np.max(np.abs(w_new - w)) < 1e-7:
            w = w_new
            break
        w, t = w_new, t_new
    return w


def fit_cv_ridge_sc(X, y, alphas=RIDGE_ALPHAS, folds=4):
    """4-fold blocked-time CV ridge regression with intercept (precomputed fold Gram matrices)."""
    n, p = X.shape
    edges = np.linspace(0, n, folds + 1, dtype=int)
    I_p = np.eye(p)
    fold_cache = []
    for f in range(folds):
        lo, hi = edges[f], edges[f + 1]
        tr = np.ones(n, bool)
        tr[lo:hi] = False
        Xtr, ytr = X[tr], y[tr]
        Xva, yva = X[lo:hi], y[lo:hi]
        mx, my = Xtr.mean(axis=0), ytr.mean()
        Xc = Xtr - mx
        yc = ytr - my
        fold_cache.append((Xc.T @ Xc, Xc.T @ yc, Xva - mx, yva - my))

    best_a, best_sse = alphas[0], np.inf
    for a in alphas:
        sse = 0.0
        for G, b, Xv, yv in fold_cache:
            w = np.linalg.solve(G + a * I_p, b)
            diff = yv - Xv @ w
            sse += float(diff @ diff)
        if sse < best_sse:
            best_sse = sse
            best_a = a

    mx, my = X.mean(axis=0), y.mean()
    Xc = X - mx
    yc = y - my
    w = np.linalg.solve(Xc.T @ Xc + best_a * I_p, Xc.T @ yc)
    return my, mx, w, best_a


def stats_line(label, err):
    x = np.asarray(err, float)
    x = x[np.isfinite(x)]
    ax = np.abs(x)
    print(f"  {label:46s} {len(x):6,d}  med={np.median(ax):5.1%}  p90={np.quantile(ax, 0.90):5.1%}  "
          f"save>=10%={np.mean(x >= 0.10):5.1%}  |err|>=10%={np.mean(ax >= 0.10):5.1%}  >=20%={np.mean(ax >= 0.20):5.1%}")


def run_synthetic_and_conformal(D, msite, sites):
    kwh, tvalid, _, cdh, hdh, _ = D
    n_days = kwh.shape[0]
    ms = np.array([m for m in range(len(msite)) if sites[msite[m]] not in bdg2.FAULTY])
    ms_site = msite[ms]
    M = len(ms)

    # -------------------------------------------------------------------------
    # Part 1A & 1B: 360d -> 56d synthetic controls + internal LBO + ramp-in
    # -------------------------------------------------------------------------
    starts = list(range(360, n_days - bdg2.GAP - 56 + 1, 28))
    K = len(starts)

    R = np.full((M, K), np.nan)
    ACT = np.full((M, K), np.nan)
    PRED = np.full((M, K), np.nan)
    WA = np.full((M, K), np.nan)
    CV = np.full((M, K), np.nan)
    STABLE = np.zeros((M, K), bool)
    INT_P90 = np.full((M, K), np.nan)
    INT_MED = np.full((M, K), np.nan)
    COOL_YR = np.full((M, K), np.nan)
    COOL_POST = np.full((M, K), np.nan)
    REP_MON = np.zeros((M, K), int)

    err_reg = np.full((M, K), np.nan)
    err_med10 = np.full((M, K), np.nan)
    err_med10_st = np.full((M, K), np.nan)
    err_simp25 = np.full((M, K), np.nan)
    err_ridge25 = np.full((M, K), np.nan)
    err_ridge25_st = np.full((M, K), np.nan)
    err_ridge_site = np.full((M, K), np.nan)

    ramp_records = {(cut, rdays): [] for cut in (0.10, 0.15) for rdays in (14, 28)}

    for k, s in enumerate(starts):
        pre_idx = np.arange(s - 360, s)
        post_idx = np.arange(s + bdg2.GAP, s + bdg2.GAP + 56)
        rep_mon = (date(2016, 1, 1) + timedelta(days=int(s + bdg2.GAP + 28))).month

        U_pre = np.full((360, M), np.nan)
        U_post = np.full((56, M), np.nan)
        Y_raw_pre = kwh[pre_idx][:, ms]
        ok = np.zeros(M, bool)

        for i, m in enumerate(ms):
            st = ms_site[i]
            v0 = np.isfinite(kwh[pre_idx, m]) & tvalid[pre_idx, st]
            v1 = np.isfinite(kwh[post_idx, m]) & tvalid[post_idx, st]
            if v0.mean() < bdg2.MIN_VALID or v1.mean() < bdg2.MIN_VALID:
                continue
            X0_full = np.column_stack([np.ones(360), cdh[pre_idx, st], hdh[pre_idx, st]])
            X1_full = np.column_stack([np.ones(56), cdh[post_idx, st], hdh[post_idx, st]])
            keep = [0] + [j for j in (1, 2) if np.ptp(X0_full[v0, j]) > 0]
            A0, A1 = X0_full[v0][:, keep], X1_full[v1][:, keep]
            y0, y1 = kwh[pre_idx[v0], m], kwh[post_idx[v1], m]
            res = bdg2.interval(A0, A1, y0, y1, v0)
            if not res[2]:
                continue
            act, pred, _, _, wa, _, cv = res
            beta, e = fit_ols_resid(A0, y0)
            p0, p1 = A0 @ beta, A1 @ beta
            stable = not stability_flags(y0, e)

            ok[i] = True
            ACT[i, k], PRED[i, k], WA[i, k], CV[i, k] = act, pred, wa, cv
            R[i, k] = act / pred
            err_reg[i, k] = 1.0 - R[i, k]
            STABLE[i, k] = stable
            REP_MON[i, k] = rep_mon

            if 1 in keep:
                cpos = keep.index(1)
                c_pre = max(0.0, beta[cpos]) * A0[:, cpos]
                c_post = max(0.0, beta[cpos]) * A1[:, cpos]
                COOL_YR[i, k] = float(c_pre.sum() / y0.sum())
                COOL_POST[i, k] = float(c_post.sum() / pred)
            else:
                COOL_YR[i, k] = 0.0
                COOL_POST[i, k] = 0.0

            ym = y0.mean()
            U_pre[v0, i] = (y0 - p0) / ym
            U_post[v1, i] = (y1 - p1) / ym

            # Within-building leave-56d-block-out (LBO) internal errors
            ies = []
            for b0, b1 in INT_BLOCKS:
                bv = v0[b0:b1]
                if bv.mean() < bdg2.MIN_VALID:
                    continue
                tr = v0.copy()
                tr[max(0, b0 - bdg2.GAP):min(360, b1 + bdg2.GAP)] = False
                if tr.sum() < 150:
                    continue
                bt = np.linalg.lstsq(X0_full[tr][:, keep], kwh[pre_idx[tr], m], rcond=None)[0]
                pb = X0_full[b0:b1][bv][:, keep] @ bt
                if np.all(pb > 0):
                    ies.append(abs(1.0 - kwh[pre_idx[b0:b1][bv], m].sum() / pb.sum()))
            if len(ies) >= 4:
                INT_P90[i, k] = float(np.quantile(ies, 0.90))
                INT_MED[i, k] = float(np.median(ies))

            # Early commissioning ramp-in test on initially-stable windows
            if stable and len(ies) >= 4:
                clean_est_base = 1.0 - R[i, k]
                for cut in (0.10, 0.15):
                    clean_est = cut + (1.0 - cut) * clean_est_base
                    for rdays in (14, 28):
                        y0_c = y0.copy()
                        y0_c[pre_idx[v0] >= (s - rdays)] *= (1.0 - cut)
                        b_c, e_c = fit_ols_resid(A0, y0_c)
                        p1_c = A1 @ b_c
                        rej = stability_flags(y0_c, e_c) or (not np.all(p1_c > 0))
                        est = 1.0 - (act * (1.0 - cut)) / p1_c.sum() if np.all(p1_c > 0) else np.nan
                        ramp_records[(cut, rdays)].append((rej, est, clean_est))

        ok_corr = ok & (np.isfinite(Y_raw_pre).mean(axis=0) >= 0.9)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            Z = np.nan_to_num((Y_raw_pre - np.nanmean(Y_raw_pre, axis=0)) / np.nanstd(Y_raw_pre, axis=0))
        C = Z.T @ Z
        U0 = np.nan_to_num(U_pre, nan=0.0)
        U1 = np.nan_to_num(U_post, nan=0.0)
        st_mask = ok_corr & STABLE[:, k]

        for i in np.where(ok_corr)[0]:
            c = np.where(ok_corr, C[i], -np.inf)
            c[i] = -np.inf
            err_med10[i, k] = 1.0 - R[i, k] / np.median(R[np.argsort(c)[-10:], k])

            cs = np.where(st_mask, C[i], -np.inf)
            cs[i] = -np.inf
            if st_mask.sum() > 11:
                err_med10_st[i, k] = 1.0 - R[i, k] / np.median(R[np.argsort(cs)[-10:], k])

            top25 = np.argsort(c)[-25:]
            v_i = np.isfinite(U_pre[:, i])
            v1_i = np.isfinite(U_post[:, i])
            ym_i = np.nanmean(Y_raw_pre[:, i])
            X_tr, y_tr, X_te = U0[v_i][:, top25], U0[v_i, i], U1[v1_i][:, top25]

            w_s = fit_simplex_sc(X_tr, y_tr)
            ap_s = PRED[i, k] + ym_i * float(np.sum(X_te @ w_s))
            if ap_s > 0:
                err_simp25[i, k] = 1.0 - ACT[i, k] / ap_s

            my, mx, w_r, _ = fit_cv_ridge_sc(X_tr, y_tr)
            ap_r = PRED[i, k] + ym_i * float(np.sum(my + (X_te - mx) @ w_r))
            if ap_r > 0:
                err_ridge25[i, k] = 1.0 - ACT[i, k] / ap_r

            if st_mask.sum() > 26:
                top25_st = np.argsort(cs)[-25:]
                my_s, mx_s, w_rs, _ = fit_cv_ridge_sc(U0[v_i][:, top25_st], y_tr)
                ap_rs = PRED[i, k] + ym_i * float(np.sum(my_s + (U1[v1_i][:, top25_st] - mx_s) @ w_rs))
                if ap_rs > 0:
                    err_ridge25_st[i, k] = 1.0 - ACT[i, k] / ap_rs

            same = ok_corr & (ms_site == ms_site[i])
            same[i] = False
            if same.sum() >= 5:
                csite = np.where(same, C[i], -np.inf)
                top_site = np.argsort(csite)[-min(25, int(same.sum())):]
                myl, mxl, wl, _ = fit_cv_ridge_sc(U0[v_i][:, top_site], y_tr)
                ap_l = PRED[i, k] + ym_i * float(np.sum(myl + (U1[v1_i][:, top_site] - mxl) @ wl))
                if ap_l > 0:
                    err_ridge_site[i, k] = 1.0 - ACT[i, k] / ap_l

    assert int(np.isfinite(err_reg).sum()) == 10913
    assert int((np.isfinite(err_reg) & STABLE).sum()) == 3970

    print("\n=== PART 1A: 360d -> 56d SYNTHETIC CONTROLS (ALL 10,913 WINDOWS) ===")
    for name, arr in [
        ("Weather regression alone", err_reg),
        ("bdg2 10-peer median ratio (any site)", err_med10),
        ("10-peer median ratio (STABLE donors only)", err_med10_st),
        ("Simplex SC on residuals (25 peers)", err_simp25),
        ("CV-Ridge SC on residuals (25 peers, any site)", err_ridge25),
        ("CV-Ridge SC on residuals (25 STABLE peers)", err_ridge25_st),
        ("CV-Ridge SC on residuals (<=25 SAME-SITE)", err_ridge_site),
    ]:
        stats_line(name, arr.ravel())

    print("\n=== PART 1B: 360d -> 56d STABILITY-SCREENED WINDOWS (3,970 = 36.4%) ===")
    for name, arr in [
        ("Weather regression alone (screened)", err_reg[STABLE]),
        ("bdg2 10-peer median ratio (screened)", err_med10[STABLE]),
        ("10-peer median (STABLE donors, screened)", err_med10_st[STABLE]),
        ("Simplex SC (25 peers, screened)", err_simp25[STABLE]),
        ("CV-Ridge SC (25 peers, screened)", err_ridge25[STABLE]),
        ("CV-Ridge SC (25 STABLE peers, screened)", err_ridge25_st[STABLE]),
        ("CV-Ridge SC (SAME-SITE, screened)", err_ridge_site[STABLE]),
    ]:
        stats_line(name, arr)

    # -------------------------------------------------------------------------
    # Part 1C: 360d -> 360d full-year (2016 -> 2017) screens & synthetic controls
    # -------------------------------------------------------------------------
    print("\n=== PART 1C: 360d -> 360d FULL-YEAR (2016 -> 2017) SCREENS & SYNTHETIC CONTROLS ===")
    s_yr = 360
    pre_yr = np.arange(s_yr - 360, s_yr)
    post_yr = np.arange(s_yr + bdg2.GAP, s_yr + bdg2.GAP + 360)
    U0_yr = np.full((360, M), np.nan)
    U1_yr = np.full((360, M), np.nan)
    R_yr = np.full(M, np.nan)
    ACT_yr = np.full(M, np.nan)
    PRED_yr = np.full(M, np.nan)
    ST_yr = np.zeros(M, bool)
    ok_yr = np.zeros(M, bool)
    Y_yr = kwh[pre_yr][:, ms]
    for i, m in enumerate(ms):
        st = ms_site[i]
        v0 = np.isfinite(kwh[pre_yr, m]) & tvalid[pre_yr, st]
        v1 = np.isfinite(kwh[post_yr, m]) & tvalid[post_yr, st]
        if v0.mean() < bdg2.MIN_VALID or v1.mean() < bdg2.MIN_VALID:
            continue
        X0 = np.column_stack([np.ones(360), cdh[pre_yr, st], hdh[pre_yr, st]])
        X1 = np.column_stack([np.ones(360), cdh[post_yr, st], hdh[post_yr, st]])
        keep = [0] + [j for j in (1, 2) if np.ptp(X0[v0, j]) > 0]
        A0, A1 = X0[v0][:, keep], X1[v1][:, keep]
        y0, y1 = kwh[pre_yr[v0], m], kwh[post_yr[v1], m]
        beta, e = fit_ols_resid(A0, y0)
        p0, p1 = A0 @ beta, A1 @ beta
        if not np.all(p1 > 0):
            continue
        ok_yr[i] = True
        ACT_yr[i], PRED_yr[i] = y1.sum(), p1.sum()
        R_yr[i] = ACT_yr[i] / PRED_yr[i]
        ST_yr[i] = not stability_flags(y0, e)
        ym = y0.mean()
        U0_yr[v0, i] = (y0 - p0) / ym
        U1_yr[v1, i] = (y1 - p1) / ym

    assert int(ok_yr.sum()) == 883
    ok_yr_corr = ok_yr & (np.isfinite(Y_yr).mean(axis=0) >= 0.9)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        Z_yr = np.nan_to_num((Y_yr - np.nanmean(Y_yr, axis=0)) / np.nanstd(Y_yr, axis=0))
    C_yr = Z_yr.T @ Z_yr
    U0_f, U1_f = np.nan_to_num(U0_yr, nan=0.0), np.nan_to_num(U1_yr, nan=0.0)
    err_yr_reg = 1.0 - R_yr
    err_yr_med10 = np.full(M, np.nan)
    err_yr_simp25 = np.full(M, np.nan)
    err_yr_ridge25 = np.full(M, np.nan)
    err_yr_site = np.full(M, np.nan)
    for i in np.where(ok_yr_corr)[0]:
        c = np.where(ok_yr_corr, C_yr[i], -np.inf)
        c[i] = -np.inf
        err_yr_med10[i] = 1.0 - R_yr[i] / np.median(R_yr[np.argsort(c)[-10:]])
        top25 = np.argsort(c)[-25:]
        v_i, v1_i = np.isfinite(U0_yr[:, i]), np.isfinite(U1_yr[:, i])
        ym_i = np.nanmean(Y_yr[:, i])
        w_s = fit_simplex_sc(U0_f[v_i][:, top25], U0_f[v_i, i])
        ap_s = PRED_yr[i] + ym_i * float(np.sum(U1_f[v1_i][:, top25] @ w_s))
        if ap_s > 0:
            err_yr_simp25[i] = 1.0 - ACT_yr[i] / ap_s
        my, mx, w_r, _ = fit_cv_ridge_sc(U0_f[v_i][:, top25], U0_f[v_i, i])
        ap_r = PRED_yr[i] + ym_i * float(np.sum(my + (U1_f[v1_i][:, top25] - mx) @ w_r))
        if ap_r > 0:
            err_yr_ridge25[i] = 1.0 - ACT_yr[i] / ap_r
        same = ok_yr_corr & (ms_site == ms_site[i])
        same[i] = False
        if same.sum() >= 5:
            cs = np.where(same, C_yr[i], -np.inf)
            ts = np.argsort(cs)[-min(25, int(same.sum())):]
            myl, mxl, wl, _ = fit_cv_ridge_sc(U0_f[v_i][:, ts], U0_f[v_i, i])
            ap_l = PRED_yr[i] + ym_i * float(np.sum(myl + (U1_f[v1_i][:, ts] - mxl) @ wl))
            if ap_l > 0:
                err_yr_site[i] = 1.0 - ACT_yr[i] / ap_l

    print(f"  Valid finite 360d->360d meters: {ok_yr.sum()} (of 893 windows), stability-screened: "
          f"{(ok_yr & ST_yr).sum()} ({(ok_yr & ST_yr).sum() / ok_yr.sum():.1%})")
    for tag, sel in [("Unscreened", ok_yr), ("Stability-screened", ok_yr & ST_yr)]:
        print(f"  [{tag}]")
        stats_line("Weather regression alone", err_yr_reg[sel])
        stats_line("10 correlated peers median", err_yr_med10[sel])
        stats_line("Simplex SC (25 peers)", err_yr_simp25[sel])
        stats_line("CV-Ridge SC (25 peers)", err_yr_ridge25[sel])
        stats_line("CV-Ridge SC (same-site)", err_yr_site[sel])

    # -------------------------------------------------------------------------
    # Part 2: Honest 90% Interval Calibration (AR(1) vs Within-Bldg LBO vs LOSO Conformal)
    # -------------------------------------------------------------------------
    print("\n=== PART 2: HONEST 90% INTERVAL CALIBRATION (360d -> 56d, LEAVE-ONE-SITE-OUT) ===")
    valid = np.isfinite(err_reg) & np.isfinite(INT_P90)
    site_mat = np.broadcast_to(ms_site[:, None], (M, K))
    for label_set, mask_set in [("All valid windows", valid), ("Stability-screened", valid & STABLE)]:
        e_abs = np.abs(err_reg[mask_set])
        hw_ar1 = WA[mask_set] / PRED[mask_set]
        hw_int = INT_P90[mask_set]
        cv_v = CV[mask_set]
        st_v = site_mat[mask_set]
        uniq_sites = np.unique(st_v)
        print(f"\n  [{label_set}, n={len(e_abs):,}, sites={len(uniq_sites)}]")
        print(f"    AR(1) textbook 90%       : cov={np.mean(e_abs <= hw_ar1):5.1%}  med_hw={np.median(hw_ar1):5.1%}  "
              f"CV<5% cov={np.mean((e_abs <= hw_ar1)[cv_v < 0.05]):5.1%}")
        print(f"    Within-bldg LBO p90      : cov={np.mean(e_abs <= hw_int):5.1%}  med_hw={np.median(hw_int):5.1%}  "
              f"CV<5% cov={np.mean((e_abs <= hw_int)[cv_v < 0.05]):5.1%}")
        for cname, scale in [
            ("LOSO raw conformal", np.ones_like(e_abs)),
            ("LOSO AR(1)-normalized", np.maximum(hw_ar1, 0.01)),
            ("LOSO LBO-normalized", np.maximum(INT_MED[mask_set], 0.015)),
            ("LOSO hybrid(LBO+AR1)", np.maximum(0.5 * hw_ar1 + 0.5 * hw_int, 0.015)),
        ]:
            covs = np.zeros(len(e_abs), bool)
            hws = np.zeros(len(e_abs))
            site_covs = []
            all_site_covs = []
            for us in uniq_sites:
                te = st_v == us
                q90 = np.quantile(e_abs[~te] / scale[~te], 0.90)
                hw = q90 * scale[te]
                hws[te] = hw
                covs[te] = e_abs[te] <= hw
                all_site_covs.append(float(np.mean(covs[te])))
                if te.sum() >= 20:
                    site_covs.append(float(np.mean(covs[te])))
            print(f"    {cname:25s}: cov={np.mean(covs):5.1%}  med_hw={np.median(hws):5.1%}  p90_hw={np.quantile(hws, 0.90):5.1%}  "
                  f"CV<5% cov={np.mean(covs[cv_v < 0.05]):5.1%}  site>=20({len(site_covs)}/{len(uniq_sites)})={min(site_covs):.0%}-{max(site_covs):.0%}  all={min(all_site_covs):.0%}-{max(all_site_covs):.0%}")

    # Screened CV-Ridge SC raw LOSO conformal
    mask_sc = valid & STABLE & np.isfinite(err_ridge25)
    e_sc = np.abs(err_ridge25[mask_sc])
    st_sc = site_mat[mask_sc]
    cov_sc = np.zeros(len(e_sc), bool)
    hw_sc = np.zeros(len(e_sc))
    for us in np.unique(st_sc):
        te = st_sc == us
        q90 = np.quantile(e_sc[~te], 0.90)
        hw_sc[te] = q90
        cov_sc[te] = e_sc[te] <= q90
    print(f"\n  [Screened CV-Ridge SC raw LOSO conformal, n={len(e_sc):,}]: cov={cov_sc.mean():5.1%}, med_hw={np.median(hw_sc):5.1%}")

    # -------------------------------------------------------------------------
    # Part 3: Realistic Retrofit Shapes, Honest Power & Early Commissioning Ramp-In
    # -------------------------------------------------------------------------
    print("\n=== PART 3: HONEST POWER (1-SIDED 95%), SEASONAL COOLING BIAS & RAMP-IN CATCH-22 ===")
    for tag, mask in [("Unscreened weather reg", valid), ("Stability-screened weather reg", valid & STABLE)]:
        e = err_reg[mask]
        ar1_m = WA[mask] / PRED[mask]
        scale = np.maximum(INT_MED[mask], 0.015)
        st_m = site_mat[mask]
        thr_lbo = np.zeros(len(e))
        thr_raw = np.zeros(len(e))
        for us in np.unique(st_m):
            te = st_m == us
            thr_lbo[te] = np.quantile(e[~te] / scale[~te], 0.95) * scale[te]
            thr_raw[te] = np.quantile(e[~te], 0.95)
        print(f"\n  [{tag}, n={mask.sum():,}] 1-sided 95% threshold: "
              f"LBO-norm med={np.median(thr_lbo):5.1%} (false-save={np.mean(e > thr_lbo):4.1%}), "
              f"raw med={np.median(thr_raw):5.1%} (false-save={np.mean(e > thr_raw):4.1%})")
        print("    Uniform cut | AR(1) power (broken) | LBO-norm honest power | Raw conformal honest power")
        for s_cut in (0.0, 0.05, 0.10, 0.15, 0.20, 0.30):
            y_obs = s_cut + (1.0 - s_cut) * e
            print(f"    {s_cut:9.0%}   | {np.mean(y_obs > ar1_m):20.1%} | {np.mean(y_obs > thr_lbo):21.1%} | {np.mean(y_obs > thr_raw):26.1%}")

    # Cooling-only 30% chiller cut on stable cooling-sensitive windows
    cmask = valid & STABLE & (COOL_YR >= 0.10)
    y_cool = 1.0 - (ACT[cmask] - 0.30 * COOL_POST[cmask] * PRED[cmask]) / PRED[cmask]
    true_ann = 0.30 * COOL_YR[cmask]
    mon_c = REP_MON[cmask]
    print(f"\n  [Cooling-only 30% chiller cut on stable cooling-sensitive meters (cool_share>=10%, n={cmask.sum():,})]")
    for sname, months in [
        ("Winter (Dec-Feb)", [12, 1, 2]),
        ("Spring (Mar-May)", [3, 4, 5]),
        ("Summer (Jun-Aug)", [6, 7, 8]),
        ("Autumn (Sep-Nov)", [9, 10, 11]),
    ]:
        msel = np.isin(mon_c, months)
        print(f"    {sname:18s} (n={msel.sum():3d}): true annual={np.median(true_ann[msel]):5.1%}, "
              f"56d est med={np.median(y_cool[msel]):+5.1%}, bias(est-ann)={np.median(y_cool[msel] - true_ann[msel]):+5.1%}, "
              f"reads<=0% in {np.mean(y_cool[msel] <= 0):5.1%}")

    # Early step-cut commissioning contamination (full step cut starting 14d or 28d before project date)
    print(f"\n  [Early step-cut commissioning on stable windows (n={len(ramp_records[(0.10, 14)]):,})]")
    for cut in (0.10, 0.15):
        for rdays in (14, 28):
            arr = ramp_records[(cut, rdays)]
            rejs = np.array([r[0] for r in arr], bool)
            ests = np.array([r[1] for r in arr], float)
            clean = np.array([r[2] for r in arr], float)
            kept = ~rejs
            med_est = float(np.nanmedian(ests[kept]))
            med_cln_kept = float(np.nanmedian(clean[kept]))
            med_paired = float(np.nanmedian(ests[kept] - clean[kept]))
            print(f"    {cut:4.0%} step-cut starting {rdays:2d}d early: screen REJECTS {rejs.mean():5.1%} "
                  f"(kept n={kept.sum():4d}); kept med={med_est:5.1%} vs matched clean={med_cln_kept:5.1%} "
                  f"(paired atten={med_paired:+4.1%})")

    # -------------------------------------------------------------------------
    # Part 4: Honest 90% Portfolio MDS (Unscreened vs Stability-Screened)
    # -------------------------------------------------------------------------
    print("\n=== PART 4: HONEST 90% PORTFOLIO MDS (p90 |err|, 360d->56d, 500 draws x 11 dates) ===")
    rng = np.random.default_rng(11)
    for tag, use_st in [("All valid meters", False), ("Stability-screened meters only", True)]:
        counts = [int((np.isfinite(ACT[:, k]) & (STABLE[:, k] if use_st else True)).sum()) for k in range(K)]
        print(f"  [{tag}: {min(counts)}-{max(counts)} valid meters per date]")
        for N in (1, 10, 30, 100, 300):
            alone, net = [], []
            for k in range(K):
                idx = np.where(np.isfinite(ACT[:, k]) & (STABLE[:, k] if use_st else True))[0]
                if len(idx) < 2 * N:
                    continue
                for _ in range(500):
                    pick = rng.choice(idx, 2 * N, replace=False)
                    xa = 1.0 - ACT[pick[:N], k].sum() / PRED[pick[:N], k].sum()
                    xc = 1.0 - ACT[pick[N:], k].sum() / PRED[pick[N:], k].sum()
                    alone.append(xa)
                    net.append(xa - xc)
            if not alone:
                print(f"    N={N:3d}: too few meters for two disjoint portfolios (min valid {min(counts)} < {2 * N})")
                continue
            xa, xn = np.abs(alone), np.abs(net)
            print(f"    N={N:3d}: alone med={np.median(xa):4.1%} p90={np.quantile(xa, 0.90):4.1%} (>=5% {np.mean(xa >= 0.05):4.1%}) | "
                  f"net-of-ctrl med={np.median(xn):4.1%} p90={np.quantile(xn, 0.90):4.1%} (>=5% {np.mean(xn >= 0.05):4.1%})")


def run_mmv_check(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != MMV_SHA256:
        sys.exit(f"{path}: expected dailyEnergy.csv SHA-256 {MMV_SHA256}, got {digest}")
    rows = list(csv.DictReader(open(path, newline="")))
    mmv = np.array([r["is_MMV"] == "Yes" for r in rows])
    y = np.array([float(r["ClgRelatedPower_kWh"]) for r in rows])
    tout = np.array([float(r["P53 OutdoorTempAve"]) for r in rows])
    sol = np.array([float(r["P58 SolarRadiation"]) for r in rows])
    pre9 = (~mmv) & (np.arange(len(rows)) < 15)
    all14 = ~mmv
    post = mmv
    print("\n=== PART 5: REAL FIELD INTERVENTION (NUS 2024 MMV, CC-0, 92 WEEKDAYS) ===")
    print(f"  AC baseline days: {pre9.sum()} pre-MMV (Apr 8-19) + {(all14 & ~pre9).sum()} reversal (Aug 12-16) = {all14.sum()}; "
          f"MMV intervention days: {post.sum()}")
    for label, tr in [("9 pre-MMV AC days -> 78 MMV", pre9), ("14 AC days (incl Aug reversal) -> 78 MMV", all14)]:
        X_t = np.column_stack([np.ones(len(rows)), np.maximum(0.0, tout * 9 / 5 + 32 - 65.0)])
        X_ts = np.column_stack([np.ones(len(rows)), tout, sol])
        for mname, X in [("CDH65 daily reg", X_t), ("Temp+Solar reg", X_ts)]:
            b = np.linalg.lstsq(X[tr], y[tr], rcond=None)[0]
            pred = X[post] @ b
            save = 1.0 - y[post].sum() / pred.sum()
            in_t = (tout[post] >= tout[tr].min()) & (tout[post] <= tout[tr].max())
            e_tr = y[tr] - X[tr] @ b
            cv = np.sqrt(np.sum(e_tr ** 2) / (tr.sum() - X.shape[1])) / y[tr].mean()
            print(f"  {label:42s} | {mname:15s}: saving={save:+5.1%}, temp_cov={in_t.mean():5.1%}, pre_CV={cv:5.1%}")


def main():
    args = sys.argv[1:]
    if not args or len(args) not in (1, 3) or (len(args) == 3 and args[1] != "--mmv"):
        sys.exit("Usage: python3 projects/building-energy/controls.py BDG2_DIR [--mmv DAILY_ENERGY_CSV]")
    t0 = time.time()
    E, T, msite, sites = bdg2.load(Path(args[0]))
    D = bdg2.daily(E, T)
    print(f"Loaded {sum(sites[s] not in bdg2.FAULTY for s in msite)} non-Lamb BDG2 meters across "
          f"{len({sites[s] for s in msite if sites[s] not in bdg2.FAULTY})} sites in {time.time() - t0:.1f}s")
    run_synthetic_and_conformal(D, msite, sites)
    if len(args) == 3:
        run_mmv_check(Path(args[2]))
    print(f"\nTotal runtime: {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
