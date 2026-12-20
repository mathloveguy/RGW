"""P4 Portfolio M&V Specification on real dated interventions: HEAPO heat pump optimization visits.

Data: HEAPO (Brudermueller, Fleisch, Gonzalez Vaya, Staake 2025; Zenodo 10.5281/zenodo.15056919, v1,
CC BY 4.0; heapo_data.zip md5 2b92b0d52487e1a733c35ee59860450d,
sha256 9979e1e30be84d249fabd81b3b64e20d1704e96bbe53d6ef22103cad458c4419).
1,408 Zurich-canton households with heat pumps (EKZ smart meters, 2018-11-03 .. 2024-03-21):
214 'treatment' households with dated on-site optimization visits (protocols) and 1,194 'control'
households without a visit. Daily kWh come from the daily files (counter differences); missing
treated days are filled from complete (96/96) 15-minute UTC days.

Tests, in the order of PORTFOLIO_MV_SPEC.md section 2:
  1. Shifted 360-day baseline [s-360-B, s-B) and 360-day report [s+1, s+361) on each visit date s.
  2. Pre-period stability screen (|half shift| <= 5%, |last28| <= 5%, no day < 0.1 x median).
  3. Leave-one-weather-station-out exact split conformal calibration on control placebo windows,
     raw and normalized by within-baseline leave-block-out (LBO) error.
  4. Contemporaneous same-utility controls evaluated on the identical dates (macro-shock check).
  5. Robust portfolio median of date-matched net savings; QA 3x screen + 5% trimmed mean.
  6. Portfolio MDS for N = 10, 30, 100 and the observed N.
  7. Two-sided and one-sided p-values, 95% household-cluster bootstrap CIs, sensitivity checks.
Also replicates Weigert et al. (2022, Energy Policy 169, 113156) model 1a (two-way FE on monthly
kWh with HDD, cluster-robust SE) and tests its two in-sample pre-selection rules (above-median
baseline consumption; ground-source heat pump) out of sample, with a regression-to-the-mean
control for the consumption rule.

Observational AI check: not a causal evaluation, human review or a measured emissions change.
Run: python3 -P projects/building-energy/heapo_mv.py --heapo-dir PATH/heapo_data  (see HEAPO.md for the download)
"""
import argparse
import collections
import csv
import datetime as dt
import math
import os
import sys
import time

import numpy as np
from scipy import stats

SEED = 20261220
EPOCH = dt.date(1970, 1, 1)
L0 = 360      # baseline length (days)
L1 = 360      # report length (days)
MIN0 = 300    # minimum valid baseline days
MIN1 = 300    # minimum valid report days
GRID = 28     # control placebo grid (days)


def dnum(s):
    return (dt.date(int(s[0:4]), int(s[5:7]), int(s[8:10])) - EPOCH).days


def dstr(d):
    return (EPOCH + dt.timedelta(days=int(d))).isoformat()


def fl(x):
    return float(x) if x not in ("", None) else np.nan


def conformal_q(x, alpha):
    """k-th smallest calibration score, k = ceil((1 - alpha)(n + 1)); +inf if k > n."""
    xs = np.sort(np.asarray(x, dtype=float))
    n = len(xs)
    k = math.ceil((1.0 - alpha) * (n + 1))
    return float(xs[k - 1]) if 1 <= k <= n else float("inf")


def rd(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


# ----------------------------------------------------------------------------- data

def load(root):
    hh = rd(os.path.join(root, "meta_data/households.csv"))
    meta = {r["Household_ID"]: r for r in rd(os.path.join(root, "meta_data/meta_data.csv"))}
    prot = [r for r in rd(os.path.join(root, "reports/protocols.csv")) if r["Household_ID"]]
    wx = {}
    for fn in sorted(os.listdir(os.path.join(root, "weather_data/daily"))):
        if not fn.endswith(".csv"):
            continue
        for r in rd(os.path.join(root, "weather_data/daily", fn)):
            wx.setdefault(r["Weather_ID"], {})[dnum(r["Timestamp"])] = (fl(r["HeatingDegree_SIA_daily"]), fl(r["Temperature_avg_daily"]))
    series = {}
    n15 = 0
    for h in hh:
        hid = h["Household_ID"]
        src = {}
        ret = 0.0
        p = os.path.join(root, "smart_meter_data/daily", hid + ".csv")
        if os.path.exists(p):
            for r in rd(p):
                t = fl(r["kWh_received_Total"])
                if np.isfinite(t):
                    src[dnum(r["Timestamp"])] = (t, fl(r["kWh_received_HeatPump"]))
                rt = fl(r["kWh_returned_Total"])
                if np.isfinite(rt):
                    ret += rt
        p15 = os.path.join(root, "smart_meter_data/15min", hid + ".csv")
        if h["Group"] == "treatment" and os.path.exists(p15):  # fill treated days only, whatever is extracted
            acc = collections.defaultdict(lambda: [0.0, 0.0, 0, 0])
            for r in rd(p15):
                a = acc[dnum(r["Timestamp"])]
                t = fl(r["kWh_received_Total"])
                if np.isfinite(t):
                    a[0] += t
                    a[2] += 1
                hp = fl(r["kWh_received_HeatPump"])
                if np.isfinite(hp):
                    a[1] += hp
                    a[3] += 1
            for d, a in acc.items():
                hp15 = a[1] if a[3] == 96 else np.nan
                if a[2] == 96 and d not in src:
                    src[d] = (a[0], hp15)
                    n15 += 1
                elif d in src and not np.isfinite(src[d][1]) and np.isfinite(hp15):
                    src[d] = (src[d][0], hp15)
        if src:
            series[hid] = (src, ret)
    return hh, meta, prot, wx, series, n15


def build(root):
    hh, meta, prot, wx, series, n15 = load(root)
    d0 = min(min(s[0]) for s in series.values())
    d1 = max(max(s[0]) for s in series.values())
    T = d1 - d0 + 1
    ids = sorted(series)
    Y = np.full((len(ids), T), np.nan)
    HP = np.full((len(ids), T), np.nan)
    for i, hid in enumerate(ids):
        for d, (t, h) in series[hid][0].items():
            Y[i, d - d0] = t
            HP[i, d - d0] = h
    hinfo = {h["Household_ID"]: h for h in hh}
    st_ids = sorted(wx)
    HDD = np.full((len(st_ids), T), np.nan)
    TAVG = np.full((len(st_ids), T), np.nan)
    for k, s in enumerate(st_ids):
        for d, (hd, ta) in wx[s].items():
            if d0 <= d <= d1:
                HDD[k, d - d0] = hd
                TAVG[k, d - d0] = ta
    st_of = np.array([st_ids.index(hinfo[h]["Weather_ID"]) for h in ids])
    group = np.array([hinfo[h]["Group"] for h in ids])
    visits = collections.defaultdict(list)
    for r in prot:
        visits[r["Household_ID"]].append(r)
    pv = np.zeros(len(ids), bool)
    for i, h in enumerate(ids):
        flag = hinfo[h]["Installation_HasPVSystem"] == "True"
        ret = series[h][1] > 0
        pprot = any(r.get("Building_PVSystem_Available") == "True" for r in visits.get(h, []))
        pv[i] = flag or ret or pprot
    return dict(ids=ids, Y=Y, HP=HP, HDD=HDD, TAVG=TAVG, st_of=st_of, st_ids=st_ids, group=group,
                visits=visits, meta=meta, pv=pv, d0=d0, T=T, n15=n15, n_hh=len(hh), n_prot=len(prot))


# ----------------------------------------------------------------------------- window estimator

def fit(y, x):
    """OLS y = a + b x; returns (a, b)."""
    xm, ym = x.mean(), y.mean()
    sxx = ((x - xm) ** 2).sum()
    b = ((x - xm) * (y - ym)).sum() / sxx if sxx > 0 else 0.0
    return ym - b * xm, b


def window(y, hdd, s, B=0, L1_=L1, min1=MIN1, lbo=True):
    """Weather-normalized saving x = 1 - sum(y_post)/sum(yhat_post) for a visit on day index s.
    Baseline [s-L0-B, s-B), report [s+1, s+1+L1_). Returns None if coverage fails."""
    a0, a1 = s - L0 - B, s - B
    b0, b1 = s + 1, s + 1 + L1_
    if a0 < 0 or b1 > len(y):
        return None
    y0, h0 = y[a0:a1], hdd[a0:a1]
    v0 = np.isfinite(y0) & np.isfinite(h0)
    y1, h1 = y[b0:b1], hdd[b0:b1]
    v1 = np.isfinite(y1) & np.isfinite(h1)
    if v0.sum() < MIN0 or v1.sum() < min1:
        return None
    ya, ha = y0[v0], h0[v0]
    if ya.mean() <= 0:
        return None
    a, b = fit(ya, ha)
    pred = a + b * h1[v1]
    if pred.sum() <= 0:
        return None
    x = 1.0 - y1[v1].sum() / pred.sum()
    heat = h1[v1] > 0
    xh = 1.0 - y1[v1][heat].sum() / pred[heat].sum() if heat.sum() >= 30 and pred[heat].sum() > 0 else np.nan
    xs = 1.0 - y1[v1][~heat].sum() / pred[~heat].sum() if (~heat).sum() >= 30 and pred[~heat].sum() > 0 else np.nan
    e = ya - (a + b * ha)
    half = len(e) // 2
    shift = (e[half:].mean() - e[:half].mean()) / ya.mean()
    last = e[-min(28, half):].mean() / ya.mean()
    low = np.mean(ya < 0.1 * np.median(ya)) > 0
    stable = abs(shift) <= 0.05 and abs(last) <= 0.05 and not low
    lbo_med = np.nan
    if lbo:
        idx = np.flatnonzero(v0)
        errs = []
        for k in range(6):
            blk = (idx >= k * 60) & (idx < (k + 1) * 60)
            if blk.sum() < 40 or (~blk).sum() < 200:
                continue
            aa, bb = fit(ya[~blk], ha[~blk])
            pb = (aa + bb * ha[blk]).sum()
            if pb > 0:
                errs.append(1.0 - ya[blk].sum() / pb)
        if len(errs) >= 4:
            lbo_med = float(np.median(np.abs(errs)))
    return dict(x=x, xh=xh, xs=xs, stable=stable, shift=shift, last=last, low=low, lbo=lbo_med,
                base=ya.mean(), slope=b, hfrac=b * ha.mean() / ya.mean(), n0=int(v0.sum()), n1=int(v1.sum()))


# ----------------------------------------------------------------------------- helpers

def boot_ci(f, n, rng, B=2000):
    vals = np.array([f(rng.integers(0, n, n)) for _ in range(B)])
    return np.nanpercentile(vals, [2.5, 97.5])


def trimmed_qa(v):
    """Pre-registered 3x unit-flip QA (drop |ratio| implying y1/yhat > 3 or < 1/3) + 5% trimmed mean."""
    v = np.asarray(v, float)
    ratio = 1.0 - v
    keep = (ratio <= 3.0) & (ratio >= 1.0 / 3.0)
    return float(stats.trim_mean(v[keep], 0.05)), int((~keep).sum())


def fmt(p):
    return f"{100 * p:+.1f}%"


def section(t):
    print("\n" + "=" * 100 + "\n" + t + "\n" + "=" * 100)


# ----------------------------------------------------------------------------- main analyses

def treated_windows(D, B=0, L1_=L1, min1=MIN1, outcome="Y"):
    Y = D[outcome]
    out = []
    drops = collections.Counter()
    for i, hid in enumerate(D["ids"]):
        if D["group"][i] != "treatment":
            continue
        vs = D["visits"].get(hid, [])
        if not vs:
            drops["no protocol"] += 1
            continue
        if len(vs) > 1:
            drops["multiple visits"] += 1
            continue
        r = vs[0]
        if not r["Visit_Date"]:
            drops["no visit date"] += 1
            continue
        s = dnum(r["Visit_Date"]) - D["d0"]
        if D["pv"][i]:
            drops["PV"] += 1
            continue
        w = window(Y[i], D["HDD"][D["st_of"][i]], s, B=B, L1_=L1_, min1=min1)
        if w is None:
            drops["coverage"] += 1
            continue
        w.update(i=i, hid=hid, s=s, prot=r)
        out.append(w)
    return out, drops


def control_matrix(D, dates, B=0, L1_=L1, min1=MIN1, outcome="Y", lbo=False):
    """Placebo saving estimates for every non-PV control on each date index in `dates`."""
    Y = D[outcome]
    ctrl = np.flatnonzero((D["group"] == "control") & ~D["pv"])
    X = np.full((len(dates), len(ctrl)), np.nan)
    ST = np.zeros((len(dates), len(ctrl)), bool)
    LB = np.full((len(dates), len(ctrl)), np.nan)
    BASE = np.full((len(dates), len(ctrl)), np.nan)
    for j, c in enumerate(ctrl):
        y = Y[c]
        h = D["HDD"][D["st_of"][c]]
        if np.isfinite(y).sum() < MIN0 + min1:
            continue
        for k, s in enumerate(dates):
            w = window(y, h, s, B=B, L1_=L1_, min1=min1, lbo=lbo)
            if w is None:
                continue
            X[k, j] = w["x"]
            ST[k, j] = w["stable"]
            LB[k, j] = w["lbo"]
            BASE[k, j] = w["base"]
    return ctrl, X, ST, LB, BASE


def effect_table(label, tw, D, ctrl, X, ST, date_index, rng, screen=False):
    """Date-matched net savings: treated x minus median control x on the same date."""
    xt, net, u, cmeds = [], [], [], []
    for w in tw:
        if screen and not w["stable"]:
            continue
        k = date_index[w["s"]]
        col = X[k]
        m = np.isfinite(col) & (ST[k] if screen else True)
        if m.sum() < 30:
            continue
        cv = col[m]
        xt.append(w["x"])
        cmeds.append(np.median(cv))
        net.append(w["x"] - np.median(cv))
        u.append((np.sum(cv < w["x"]) + 0.5 * np.sum(cv == w["x"])) / len(cv))
    xt, net, u = map(np.array, (xt, net, u))
    n = len(net)
    if n < 5:
        print(f"  {label:58s} n={n} (too few)")
        return None
    med = np.median(net)
    ci = boot_ci(lambda b: np.median(net[b]), n, rng)
    z = (u.mean() - 0.5) / math.sqrt(1 / 12 / n)
    p1 = 1 - stats.norm.cdf(z)
    p2 = 2 * (1 - stats.norm.cdf(abs(z)))
    wil = stats.wilcoxon(net)
    qa, nq = trimmed_qa(net)
    print(f"  {label:58s} n={n:4d}  raw med {fmt(np.median(xt))}  same-date control med {fmt(np.median(cmeds))}"
          f"  net med {fmt(med)} [{fmt(ci[0])}, {fmt(ci[1])}]"
          f"  QA3x-trim {fmt(qa)} (drop {nq})  mean rank {u.mean():.3f}  p(>0) {p1:.4f}  p(2s) {p2:.4f}"
          f"  Wilcoxon p(2s) {wil.pvalue:.4f}")
    return dict(n=n, med=med, ci=ci, p1=p1, p2=p2, u=u, net=net, xt=xt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--heapo-dir", required=True)
    args = ap.parse_args()
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    D = build(args.heapo_dir)
    section("Data")
    print(f"  households in metadata {D['n_hh']}, with daily data {len(D['ids'])}"
          f" (treatment {np.sum(D['group'] == 'treatment')}, control {np.sum(D['group'] == 'control')});"
          f" protocols with household id {D['n_prot']}; treated days filled from 15-min {D['n15']:,}")
    print(f"  PV (flag, returned energy or protocol): treatment {np.sum(D['pv'] & (D['group'] == 'treatment'))},"
          f" control {np.sum(D['pv'] & (D['group'] == 'control'))}; day range {dstr(D['d0'])} .. {dstr(D['d0'] + D['T'] - 1)};"
          f" weather stations {len(D['st_ids'])}")

    # ---------------------------------------------------------------- 1. treated windows, B = 0
    tw, drops = treated_windows(D, B=0)
    dates = sorted({w["s"] for w in tw})
    date_index = {s: k for k, s in enumerate(dates)}
    section("1. Treated visits: 360-day baseline [s-360, s) -> 360-day report [s+1, s+361), non-PV, single visit")
    print(f"  usable treated windows {len(tw)}; drops {dict(drops)}")
    yrs = collections.Counter(dstr(w['s'] + D['d0'])[:4] for w in tw)
    print(f"  visit years {dict(sorted(yrs.items()))}; stable baseline {sum(w['stable'] for w in tw)}/{len(tw)}")
    ctrl, X, ST, LB, BASE = control_matrix(D, dates, B=0)
    nvalid = np.isfinite(X).sum(1)
    print(f"  non-PV controls {len(ctrl)}; controls with a valid window per treated date: median {int(np.median(nvalid))},"
          f" min {nvalid.min()}")

    section("2-5. Date-matched portfolio effect (treated x minus median same-date control x)")
    res_main = effect_table("ALL single-visit non-PV, unscreened", tw, D, ctrl, X, ST, date_index, rng)
    effect_table("ALL, stability-screened (treated and controls)", tw, D, ctrl, X, ST, date_index, rng, screen=True)
    # heating vs non-heating days of the report year
    xh = np.array([w["xh"] for w in tw])
    xs = np.array([w["xs"] for w in tw])
    # control heating/non-heating split on the same dates
    Yc = D["Y"]
    ctrl_h = np.full(X.shape, np.nan)
    ctrl_s = np.full(X.shape, np.nan)
    for j, c in enumerate(ctrl):
        for k, s in enumerate(dates):
            if not np.isfinite(X[k, j]):
                continue
            w = window(Yc[c], D["HDD"][D["st_of"][c]], s, lbo=False)
            ctrl_h[k, j], ctrl_s[k, j] = w["xh"], w["xs"]
    for lab, xv, CM in (("heating days (HDD_SIA > 0) of report year", xh, ctrl_h),
                        ("non-heating days of report year", xs, ctrl_s)):
        net = []
        for w, v in zip(tw, xv):
            col = CM[date_index[w["s"]]]
            col = col[np.isfinite(col)]
            if np.isfinite(v) and len(col) >= 30:
                net.append(v - np.median(col))
        net = np.array(net)
        ci = boot_ci(lambda b: np.median(net[b]), len(net), rng)
        print(f"  {lab:58s} n={len(net):4d}  net med {fmt(np.median(net))} [{fmt(ci[0])}, {fmt(ci[1])}]"
              f"  Wilcoxon p(2s) {stats.wilcoxon(net).pvalue:.4f}")

    # weather-station-matched controls
    net_st = []
    for w in tw:
        k = date_index[w["s"]]
        m = np.isfinite(X[k]) & (D["st_of"][ctrl] == D["st_of"][w["i"]])
        if m.sum() >= 15:
            net_st.append(w["x"] - np.median(X[k][m]))
    net_st = np.array(net_st)
    ci = boot_ci(lambda b: np.median(net_st[b]), len(net_st), rng)
    print(f"  {'same-weather-station controls (>= 15)':58s} n={len(net_st):4d}  net med {fmt(np.median(net_st))}"
          f" [{fmt(ci[0])}, {fmt(ci[1])}]  Wilcoxon p(2s) {stats.wilcoxon(net_st).pvalue:.4f}")

    # household-cluster bootstrap over controls as well
    rows = np.array([date_index[w["s"]] for w in tw])
    xtv = np.array([w["x"] for w in tw])
    vals = []
    for _ in range(2000):
        cb = rng.integers(0, len(ctrl), len(ctrl))
        cm = np.nanmedian(X[:, cb], axis=1)
        tb = rng.integers(0, len(tw), len(tw))
        vals.append(np.median(xtv[tb] - cm[rows[tb]]))
    print(f"  two-level (treated x control households) bootstrap 95% CI of net median: "
          f"[{fmt(np.percentile(vals, 2.5))}, {fmt(np.percentile(vals, 97.5))}]")

    # B = 28 and shorter report horizons
    for B, L1_, min1, lab in ((28, L1, MIN1, "B = 28 d shifted baseline [s-388, s-28), 360-d report"),
                              (0, 180, 150, "360-d baseline -> 180-d report (adds late visits; season mix)")):
        tw2, _ = treated_windows(D, B=B, L1_=L1_, min1=min1)
        d2 = sorted({w["s"] for w in tw2})
        di2 = {s: k for k, s in enumerate(d2)}
        c2, X2, ST2, _, _ = control_matrix(D, d2, B=B, L1_=L1_, min1=min1)
        effect_table(lab, tw2, D, c2, X2, ST2, di2, rng)

    # heat-pump submeter outcome
    twh, _ = treated_windows(D, B=0, outcome="HP")
    print(f"  heat-pump submeter outcome: {len(twh)} treated windows with a separate heat pump meter"
          f" ({int(np.sum(np.isfinite(D['HP']).any(1) & (D['group'] == 'control') & ~D['pv']))} non-PV controls have one)")
    if len(twh) >= 5:
        dh = sorted({w["s"] for w in twh})
        dih = {s: k for k, s in enumerate(dh)}
        ch_, XH, STH, _, _ = control_matrix(D, dh, outcome="HP")
        effect_table("heat-pump submeter only (separate HP meter)", twh, D, ch_, XH, STH, dih, rng)

    # ---------------------------------------------------------------- 3. placebo drift floor + conformal
    section("Placebo drift floor and LOSO (leave-one-weather-station-out) split conformal on controls")
    grid = list(range(L0 + 0, D["T"] - L1 - 1, GRID))
    cg, XG, STG, LBG, _ = control_matrix(D, grid, lbo=True)
    st_c = np.repeat(D["st_of"][cg][None, :], len(grid), 0)
    hh_c = np.repeat(np.arange(len(cg))[None, :], len(grid), 0)
    m = np.isfinite(XG)
    x, stab, lb, stn, hhn = XG[m], STG[m], LBG[m], st_c[m], hh_c[m]
    print(f"  placebo windows {len(x):,} from {len(np.unique(hhn))} controls on {len(grid)} dates "
          f"({dstr(D['d0'] + grid[0])} .. {dstr(D['d0'] + grid[-1])}); stable share {stab.mean():.1%}")
    for lab, mm in (("unscreened", np.ones(len(x), bool)), ("stability-screened", stab)):
        ax = np.abs(x[mm])
        print(f"  {lab:20s} n={mm.sum():6,d}  median |err| {np.median(ax):.1%}  p90 {np.percentile(ax, 90):.1%}"
              f"  share |err| >= 10% {np.mean(ax >= 0.10):.1%}  mean err {fmt(x[mm].mean())}")
    shf, lst, lowf = [], [], []
    for j, c in enumerate(cg):
        for k, s in enumerate(grid):
            if np.isfinite(XG[k, j]):
                w = window(D["Y"][c], D["HDD"][D["st_of"][c]], s, lbo=False)
                shf.append(abs(w["shift"]) > 0.05)
                lst.append(abs(w["last"]) > 0.05)
                lowf.append(bool(w["low"]))
    shf, lst, lowf = map(np.array, (shf, lst, lowf))
    print(f"  screen criteria failed (control windows): |half shift| > 5% {shf.mean():.1%}, |last28| > 5% {lst.mean():.1%},"
          f" a day < 0.1 x median {lowf.mean():.1%}; dropping only the low-day rule would keep {np.mean(~shf & ~lst):.1%}")
    norm = np.maximum(np.nan_to_num(lb, nan=np.nanmedian(lb)), 0.015)
    for lab, mm in (("unscreened", np.ones(len(x), bool)), ("stability-screened", stab)):
        for nm, score in (("raw", np.abs(x)), ("LBO-norm", np.abs(x) / norm)):
            cov, per = [], []
            for k in np.unique(stn[mm]):
                cal = score[mm & (stn != k)]
                q = conformal_q(cal, 0.10)
                te = mm & (stn == k)
                cv = score[te] <= q
                cov.append(cv)
                per.append(cv.mean())
            cov = np.concatenate(cov)
            print(f"  LOSO 90% two-sided {lab:18s} {nm:8s}: coverage {cov.mean():.1%} (stations {min(per):.0%}-{max(per):.0%})")
    # treated pre-visit placebo windows: out-of-group exchangeability check
    q90_raw = conformal_q(np.abs(x), 0.10)
    q95_1s_raw = conformal_q(x, 0.05)
    q95_1s_lbo = conformal_q(x / norm, 0.05)
    pre = []
    for i in np.flatnonzero((D["group"] == "treatment") & ~D["pv"]):
        vs = D["visits"].get(D["ids"][i], [])
        if len(vs) != 1 or not vs[0]["Visit_Date"]:
            continue
        sv = dnum(vs[0]["Visit_Date"]) - D["d0"]
        for s in range(L0, sv - L1 - 1, GRID):
            w = window(D["Y"][i], D["HDD"][D["st_of"][i]], s)
            if w is not None:
                pre.append((w["x"], i))
    if pre:
        px = np.array([p[0] for p in pre])
        print(f"  treated PRE-visit placebo windows {len(px)} from {len(set(p[1] for p in pre))} households: "
              f"median |err| {np.median(np.abs(px)):.1%}, covered by control 90% raw band {np.mean(np.abs(px) <= q90_raw):.1%},"
              f" false-saving rate at 1-sided 95% raw threshold {np.mean(px > q95_1s_raw):.1%}, mean err {fmt(px.mean())}")
    # single-household detection among treated
    det_raw = np.mean([w["x"] > q95_1s_raw for w in tw])
    nt = np.array([max(w["lbo"] if np.isfinite(w["lbo"]) else np.nanmedian(lb), 0.015) for w in tw])
    det_lbo = np.mean(np.array([w["x"] for w in tw]) / nt > q95_1s_lbo)
    print(f"  single-household 1-sided 95% saving threshold: raw {q95_1s_raw:.1%}; LBO-norm median "
          f"{np.median(q95_1s_lbo * nt):.1%}. Treated windows above it: raw {det_raw:.1%}, LBO-norm {det_lbo:.1%} (5% expected under null)")

    # ---------------------------------------------------------------- 6. portfolio MDS
    section("Portfolio MDS: p90 |median net placebo| for control portfolios on the treated visit dates")
    cols = [(k, j) for k in range(X.shape[0]) for j in range(X.shape[1]) if np.isfinite(X[k, j])]
    cols = np.array(cols)
    cmed = np.nanmedian(X, axis=1)
    netc = X[cols[:, 0], cols[:, 1]] - cmed[cols[:, 0]]
    for N in (1, 10, 30, 100, len(tw)):
        draws = np.array([np.median(netc[rng.integers(0, len(netc), N)]) for _ in range(4000)])
        print(f"  N = {N:4d}: p90 |median| {np.percentile(np.abs(draws), 90):.2%}; one-sided 95% threshold {np.percentile(draws, 95):.2%}")

    pretrend(D, rng)

    # ---------------------------------------------------------------- Weigert pre-selection rules out of sample
    section("Weigert et al. (2022) pre-selection rules, out of sample on HEAPO (date-matched, RTM-controlled)")
    base_t = np.array([w["base"] for w in tw])
    for lab, sel in (("visit year >= 2021 (after Weigert's 2015-2020 bookings)", lambda w: w["s"] + D["d0"] >= dnum("2021-01-01")),
                     ("visit year <= 2020", lambda w: w["s"] + D["d0"] < dnum("2021-01-01"))):
        sub = [w for w in tw if sel(w)]
        effect_table(lab, sub, D, ctrl, X, ST, date_index, rng)
    # heat pump type (protocol, else survey)
    def hptype(w):
        t = w["prot"].get("HeatPump_Installation_Type", "")
        return t or D["meta"].get(w["hid"], {}).get("Survey_HeatPump_Installation_Type", "")
    for t in ("ground-source", "air-source"):
        effect_table(f"heat pump type = {t}", [w for w in tw if hptype(w) == t], D, ctrl, X, ST, date_index, rng)
    # above/below median baseline consumption, compared with controls of the same class on the same date (RTM control)
    for cls in ("HC", "LC"):
        nets, us = [], []
        for w in tw:
            k = date_index[w["s"]]
            bc = BASE[k]
            mm = np.isfinite(X[k]) & np.isfinite(bc)
            thr = np.median(np.concatenate([bc[mm], base_t]))
            hc_t = w["base"] > thr
            if (cls == "HC") != hc_t:
                continue
            cm = mm & ((bc > thr) if cls == "HC" else (bc <= thr))
            if cm.sum() < 30:
                continue
            nets.append(w["x"] - np.median(X[k][cm]))
            us.append(np.mean(X[k][cm] < w["x"]))
        nets, us = np.array(nets), np.array(us)
        ci = boot_ci(lambda b: np.median(nets[b]), len(nets), rng)
        z = (us.mean() - 0.5) / math.sqrt(1 / 12 / len(us))
        print(f"  {'baseline use ' + ('above' if cls == 'HC' else 'at/below') + ' pooled median, vs same-class controls':58s}"
              f" n={len(nets):4d}  net med {fmt(np.median(nets))} [{fmt(ci[0])}, {fmt(ci[1])}]  mean rank {us.mean():.3f}"
              f"  p(>0) {1 - stats.norm.cdf(z):.4f}  p(2s) {2 * (1 - stats.norm.cdf(abs(z))):.4f}")
    # control-only RTM: how much do high-baseline controls 'save' with no visit?
    hc_c = []
    for k in range(X.shape[0]):
        mm = np.isfinite(X[k]) & np.isfinite(BASE[k])
        thr = np.median(BASE[k][mm])
        hc_c.append((np.median(X[k][mm & (BASE[k] > thr)]), np.median(X[k][mm & (BASE[k] <= thr)])))
    hc_c = np.array(hc_c)
    print(f"  controls alone (no visit), median over dates of class medians: above-median {fmt(np.median(hc_c[:, 0]))},"
          f" at/below {fmt(np.median(hc_c[:, 1]))}")

    # ---------------------------------------------------------------- protocol mechanisms
    section("Heterogeneity by what the consultant recorded (net of same-date controls)")
    flags = [("HeatPump_HeatingCurveSetting_Changed", "True"), ("HeatPump_HeatingCurveSetting_Changed", "False"),
             ("HeatPump_HeatingCurveSetting_TooHigh_BeforeVisit", "True"), ("HeatPump_HeatingCurveSetting_TooHigh_BeforeVisit", "False"),
             ("HeatPump_HeatingLimitSetting_Changed", "True"), ("HeatPump_NightSetbackSetting_Activated_BeforeVisit", "True"),
             ("DHW_TemperatureSetting_Changed", "True")]
    for c, v in flags:
        effect_table(f"{c.replace('HeatPump_', '').replace('Setting', '')} = {v}",
                     [w for w in tw if w["prot"].get(c) == v], D, ctrl, X, ST, date_index, rng)
    anyc = lambda w: any(w["prot"].get(c) == "True" for c in ("HeatPump_HeatingCurveSetting_Changed", "HeatPump_HeatingLimitSetting_Changed",
                                                              "DHW_TemperatureSetting_Changed", "HeatDistribution_Circulation_PumpStagePosition_Changed")) \
        or (w["prot"].get("HeatPump_NightSetbackSetting_Activated_BeforeVisit") == "True" and w["prot"].get("HeatPump_NightSetbackSetting_Activated_AfterVisit") == "False")
    effect_table("any recorded setting change", [w for w in tw if anyc(w)], D, ctrl, X, ST, date_index, rng)
    effect_table("no recorded setting change", [w for w in tw if not anyc(w)], D, ctrl, X, ST, date_index, rng)

    weigert_fe(D, rng)
    print(f"\nelapsed {time.time() - t0:.0f} s")


# ----------------------------------------------------------------------------- pre-trend placebo on the treated group

def collect_shift(D, shift, B=0):
    """Treated single-visit non-PV windows on pseudo-date v - shift, with every non-PV control on the same dates."""
    rows = []
    for i, hid in enumerate(D["ids"]):
        if D["group"][i] != "treatment" or D["pv"][i]:
            continue
        vs = D["visits"].get(hid, [])
        if len(vs) != 1 or not vs[0]["Visit_Date"]:
            continue
        v = dnum(vs[0]["Visit_Date"]) - D["d0"]
        w = window(D["Y"][i], D["HDD"][D["st_of"][i]], v - shift, B=B, lbo=False)
        if w is not None:
            rows.append(dict(i=i, v=v, s=v - shift, w=w, prot=vs[0]))
    dates = sorted({r["s"] for r in rows})
    di = {s: k for k, s in enumerate(dates)}
    ctrl = np.flatnonzero((D["group"] == "control") & ~D["pv"])
    XC = {k: np.full((len(dates), len(ctrl)), np.nan) for k in ("x", "xh", "xs", "hfrac", "base")}
    for j, c in enumerate(ctrl):
        for k, s in enumerate(dates):
            w = window(D["Y"][c], D["HDD"][D["st_of"][c]], s, B=B, lbo=False)
            if w is not None:
                for key in XC:
                    XC[key][k, j] = w[key]
    for r in rows:
        k = di[r["s"]]
        m = np.flatnonzero(np.isfinite(XC["x"][k]))
        dist = np.abs(XC["hfrac"][k][m] - r["w"]["hfrac"]) / 0.1 + np.abs(np.log(XC["base"][k][m] / r["w"]["base"])) / 0.3
        nn = m[np.argsort(dist)[:40]]
        for key in ("x", "xh", "xs"):
            r["net_" + key] = r["w"][key] - np.nanmedian(XC[key][k][m])
            r["mnet_" + key] = r["w"][key] - np.nanmedian(XC[key][k][nn])
    return {r["i"]: r for r in rows}


def summ(lab, v, rng):
    v = np.array([x for x in v if np.isfinite(x)])
    if len(v) < 5:
        print(f"  {lab:62s} n={len(v)} (too few)")
        return
    ci = boot_ci(lambda b: np.median(v[b]), len(v), rng)
    print(f"  {lab:62s} n={len(v):3d}  median {fmt(np.median(v))} [{fmt(ci[0])}, {fmt(ci[1])}]  mean {fmt(v.mean())}"
          f"  Wilcoxon p(2s) {stats.wilcoxon(v).pvalue:.4f}")


def pretrend(D, rng):
    section("Pre-trend placebo on the treated group: the same estimator on the year BEFORE the visit")
    print("  pre = baseline [v-721, v-361) -> report [v-360, v); post = baseline [v-360, v) -> report [v+1, v+361);")
    print("  net = minus median same-date non-PV control; matched = minus median of 40 same-date controls nearest in")
    print("  baseline heating share (slope x mean HDD / mean use) and log baseline use")
    pre = collect_shift(D, 361)
    post = collect_shift(D, 0)
    skip = collect_shift(D, 0, B=361)
    ht = np.median([r["w"]["hfrac"] for r in post.values()])
    print(f"  treated median baseline heating share {ht:.3f}")
    for lab, R in (("PRE (year before visit)", pre), ("POST (year after visit)", post),
                   ("SKIP-YEAR baseline [v-721, v-361) -> report [v+1, v+361)", skip)):
        for key, nm in (("net_x", "all days, all controls"), ("mnet_x", "all days, matched controls"),
                        ("net_xh", "heating days, all controls"), ("net_xs", "non-heating days, all controls")):
            summ(f"{lab}: {nm}", [r[key] for r in R.values()], rng)
    common = sorted(set(pre) & set(post))
    for key, nm in (("net_x", "all controls"), ("mnet_x", "matched controls"), ("net_xh", "heating days")):
        summ(f"PAIRED post - pre ({nm})", [post[k][key] - pre[k][key] for k in common], rng)
    a = np.array([pre[k]["net_x"] for k in common])
    b = np.array([post[k]["net_x"] for k in common])
    print(f"  correlation of pre and post net change across the {len(common)} paired households: Pearson {np.corrcoef(a, b)[0, 1]:+.2f},"
          f" Spearman {stats.spearmanr(a, b)[0]:+.2f} (a transient pre-visit anomaly would make it negative)")
    print(f"  paired households whose pre and post net changes have the same sign: {np.mean(np.sign(a) == np.sign(b)):.0%}")
    for v_ in ("True", "False"):
        sel = [k for k in post if post[k]["prot"].get("HeatPump_HeatingCurveSetting_Changed") == v_]
        summ(f"heating curve changed = {v_}: PRE", [pre[k]["net_x"] for k in pre if pre[k]["prot"].get("HeatPump_HeatingCurveSetting_Changed") == v_], rng)
        summ(f"heating curve changed = {v_}: POST", [post[k]["net_x"] for k in sel], rng)
        summ(f"heating curve changed = {v_}: PAIRED post - pre", [post[k]["net_x"] - pre[k]["net_x"] for k in sel if k in pre], rng)
    # control households: is the year-over-year change persistent? (serial correlation of placebo changes)
    ctrl = np.flatnonzero((D["group"] == "control") & ~D["pv"])
    pairs = []
    for c in ctrl:
        y, h = D["Y"][c], D["HDD"][D["st_of"][c]]
        for s in range(L0 + 361, D["T"] - L1 - 1, 91):
            w1 = window(y, h, s - 361, lbo=False)
            w2 = window(y, h, s, lbo=False)
            if w1 is not None and w2 is not None:
                pairs.append((w1["x"], w2["x"]))
    pairs = np.array(pairs)
    print(f"  controls: correlation of consecutive-year placebo changes Pearson {np.corrcoef(pairs.T)[0, 1]:+.2f}, Spearman"
          f" {stats.spearmanr(pairs[:, 0], pairs[:, 1])[0]:+.2f} over {len(pairs):,} pairs (i.i.d. years: -0.5; random walk: 0)")
    dd = pairs[:, 1] - pairs[:, 0]
    print(f"  controls: median paired post - pre difference {fmt(np.median(dd))} (macro trend; treated values are netted against it)")
    dd = dd - np.median(dd)
    one = pairs[:, 1]
    for N in (len(common), 100, 300):
        m2 = np.array([np.median(dd[rng.integers(0, len(dd), N)]) for _ in range(4000)])
        m1 = np.array([np.median(one[rng.integers(0, len(one), N)] - np.median(one)) for _ in range(4000)])
        print(f"  control portfolios N = {N:3d}: p90 |median| of the paired post - pre difference {np.percentile(np.abs(m2), 90):.2%}"
              f" vs {np.percentile(np.abs(m1), 90):.2%} for a single-year change")


# ----------------------------------------------------------------------------- Weigert model 1a replication

def weigert_fe(D, rng):
    section("Weigert et al. (2022) model 1a on HEAPO monthly data: kWh_it = b1 Inspected_it + b2 HDD_it + c_i + l_t")
    d0, T = D["d0"], D["T"]
    days = np.array([EPOCH + dt.timedelta(days=int(d0 + t)) for t in range(T)])
    mon = np.array([(d.year - 2018) * 12 + d.month - 1 for d in days])
    months = np.unique(mon)
    rows = []  # household, month, kWh, HDD, inspected, ground
    for i, hid in enumerate(D["ids"]):
        if D["pv"][i]:
            continue
        treat = D["group"][i] == "treatment"
        vs = D["visits"].get(hid, [])
        if treat and (len(vs) != 1 or not vs[0]["Visit_Date"]):
            continue
        vm = None
        g = 0
        if treat:
            vd = dt.date.fromisoformat(vs[0]["Visit_Date"])
            vm = (vd.year - 2018) * 12 + vd.month - 1
            t = vs[0].get("HeatPump_Installation_Type") or D["meta"].get(hid, {}).get("Survey_HeatPump_Installation_Type", "")
            g = 1 if t == "ground-source" else 0
        y = D["Y"][i]
        h = D["HDD"][D["st_of"][i]]
        for mth in months:
            sel = mon == mth
            yy, hh_ = y[sel], h[sel]
            if np.isfinite(yy).all() and np.isfinite(hh_).all():
                if treat and mth == vm:
                    continue
                insp = 1 if (treat and mth > vm) else 0
                lead = 1 if (treat and vm - 12 <= mth < vm) else 0
                rows.append((i, mth, yy.sum(), hh_.sum(), insp, g if insp else 0, 1 if treat else 0, lead))
    R = np.array(rows, float)
    hid_, mth_ = R[:, 0].astype(int), R[:, 1].astype(int)
    print(f"  household-months {len(R):,}; households {len(np.unique(hid_))} (treated {len(np.unique(hid_[R[:, 6] == 1]))})")

    def demean(M):
        M = M.copy()
        _, hi = np.unique(hid_, return_inverse=True)
        _, ti = np.unique(mth_, return_inverse=True)
        ch, ct = np.bincount(hi), np.bincount(ti)
        for _ in range(500):
            prev = M.copy()
            M -= np.stack([np.bincount(hi, weights=M[:, c]) / ch for c in range(M.shape[1])], 1)[hi]
            M -= np.stack([np.bincount(ti, weights=M[:, c]) / ct for c in range(M.shape[1])], 1)[ti]
            if np.abs(M - prev).max() < 1e-8:
                break
        return M, hi

    def fe(cols, names):
        Z, hi = demean(np.column_stack([R[:, 2]] + [R[:, c] for c in cols]))
        y, Xm = Z[:, 0], Z[:, 1:]
        beta = np.linalg.lstsq(Xm, y, rcond=None)[0]
        e = y - Xm @ beta
        XtXi = np.linalg.inv(Xm.T @ Xm)
        G = hi.max() + 1
        S = np.zeros((Xm.shape[1], Xm.shape[1]))
        for gi in range(G):
            sel = hi == gi
            sg = Xm[sel].T @ e[sel]
            S += np.outer(sg, sg)
        n, k = len(y), Xm.shape[1] + G + len(np.unique(mth_)) - 1
        V = XtXi @ S @ XtXi * (G / (G - 1)) * ((n - 1) / (n - k))
        se = np.sqrt(np.diag(V))
        for nm, b, s_ in zip(names, beta, se):
            p = 2 * (1 - stats.t.cdf(abs(b / s_), G - 1))
            print(f"    {nm:28s} {b:9.2f} kWh/month  90% CI [{b - 1.645 * s_:8.2f}, {b + 1.645 * s_:8.2f}]  SE {s_:7.2f}  p {p:.4f}")
        return beta

    pre = R[(R[:, 6] == 1) & (R[:, 4] == 0)]
    mean_pre = pre[:, 2].mean()
    print(f"  treated pre-visit mean monthly kWh {mean_pre:.1f} (Weigert treated baseline mean 959.8)")
    print("  model 1a:")
    b = fe([4, 3], ["Inspected", "HDD"])
    print(f"    -> {12 * b[0]:+.0f} kWh/yr, {b[0] / mean_pre:+.1%} of treated pre-visit mean (Weigert: -53.53 [-130.83; 23.78], 642 kWh/yr, 5.3%)")
    print("  model 1a + lead (Pre12 = 1 in the 12 months before the visit month; tests for an effect before the visit):")
    fe([4, 7, 3], ["Inspected", "Pre12", "HDD"])
    print("  model 3 (ground-source interaction):")
    fe([4, 5, 3], ["Inspected", "Inspected x ground-source", "HDD"])
    print("    (Weigert: Inspected x HeatPump_ground -239.02 [-401.07; -76.98], p = 0.015)")


if __name__ == "__main__":
    main()
