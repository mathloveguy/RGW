"""P4 placebo comparisons on real buildings: BDG2 electricity meters, 2016-2017.

The Building Data Genome 2 project (Miller et al. 2020, CC BY-SA 4.0) publishes
hourly electricity for 1,578 meters at 19 sites with site weather. No project
dates are known, so every before/after comparison here is a placebo: whatever
it shows comes from weather, operations, occupancy, metering or other changes
that a single-building savings claim would have to rule out.

For each meter, compare windows of 56 days before and after a 10-day exclusion
starting every 28 days, and one pair of 360-day windows around 27 December
2016. A day is valid when all 24 hourly readings are present and nonnegative
with a positive total, and at least 22 hourly temperatures are present. A window
needs at least 90% valid days on each side. Estimators, as in placebo.py:
  simple      1 - mean post kWh / mean pre kWh;
  matched     weekday x 5 degF band of mean temperature, each group weighted by
              the smaller of its two day counts;
  regression  daily kWh on intercept, degree-hours above 65 degF and below
              60 degF from the pre window (a constant term is dropped),
              1 - actual / predicted post use, only when every prediction > 0;
  screen      gas.py's coverage rule for both degree-hour terms: at least 90% of
              post days, and of post degree-hours, inside the pre window's
              daily ranges.
A peer check divides each meter's regression ratio by the median ratio of the
other meters at its site over the same windows. A last table scores 56-day
reports against 56- or 360-day baselines, with or without a weekend term,
alone and against the ten meters whose baseline daily kWh correlates best. Positive values mean less
electricity. Lamb's meters fall to near zero for
most of 2017, an apparent data fault, so that site is reported separately.

The regression's own 90% prediction interval for each 56-day report total is
then scored, with independent errors and with a lag-1 autocorrelation inflation,
and checked on data simulated from each window's fitted model.
Portfolios of N random meters, kWh-weighted with 360-day baselines, are scored
alone and minus a random comparison portfolio of N other meters.
Screens that look only at the baseline, for a level shift between its halves, a
shifted last four weeks or near-zero days, are scored last.
With --hourly, an hourly model with 168 hour-of-week terms and a piecewise-linear
temperature response is scored the same way (about five minutes more).

Run from the repository root with the three files listed in DIGESTS:
    python3 projects/building-energy/bdg2.py DIR [--hourly]
"""
import csv
import hashlib
import sys
import warnings
from datetime import date, timedelta
from pathlib import Path

import numpy as np

DIGESTS = {
    "electricity_cleaned.csv": "b6ffc9b4dfcefe5c753594730a08ae822b0d50fec6815abb8f185591e6c630a3",
    "weather.csv": "a8189f1c6acdf3b9933a9e6354b8e7c1278cd56a7075929623a17565d44f04bd",
    "metadata.csv": "992d0b29f24f96ad4332bc4dbb534b7bdd7dd2689aad093f94e93068ecddca02",
}
COOL, HEAT, GAP, MIN_VALID = 65.0, 60.0, 10, 0.9
FAULTY = {"Lamb"}


def load(d):
    for name, digest in DIGESTS.items():
        if hashlib.sha256((d / name).read_bytes()).hexdigest() != digest:
            sys.exit(f"{name}: expected the BDG2 file with SHA-256 {digest}")
    with open(d / "electricity_cleaned.csv", newline="") as f:
        r = csv.reader(f)
        names = next(r)[1:]
        stamps, rows = [], []
        for row in r:
            stamps.append(row[0])
            rows.append([float(x) if x else np.nan for x in row[1:]])
    E = np.array(rows)
    assert E.shape == (17544, len(names)) and stamps[0] == "2016-01-01 00:00:00"
    with open(d / "metadata.csv", newline="") as f:
        site = {m["building_id"]: m["site_id"] for m in csv.DictReader(f)}
    sites = sorted({site[n] for n in names})
    index = {s: i for i, s in enumerate(stamps)}
    T = np.full((17544, len(sites)), np.nan)
    with open(d / "weather.csv", newline="") as f:
        for w in csv.DictReader(f):
            i = index.get(w["timestamp"])
            if i is not None and w["site_id"] in sites and w["airTemperature"]:
                T[i, sites.index(w["site_id"])] = float(w["airTemperature"]) * 9 / 5 + 32
    return E, T, np.array([sites.index(site[n]) for n in names]), sites


def daily(E, T):
    n = E.shape[0] // 24
    Eh, Th = E.reshape(n, 24, -1), T.reshape(n, 24, -1)
    ok = np.all(np.isfinite(Eh), axis=1) & np.all(Eh >= 0, axis=1)
    kwh = np.where(ok, Eh.sum(axis=1), np.nan)
    kwh[~(kwh > 0)] = np.nan
    cnt = np.isfinite(Th).sum(axis=1)
    tvalid = cnt >= 22
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        tmean = np.where(tvalid, np.nanmean(Th, axis=1), np.nan)
    scale = 24 / np.maximum(cnt, 1)
    cdh = np.where(tvalid, np.nansum(np.maximum(0, Th - COOL), axis=1) * scale, np.nan)
    hdh = np.where(tvalid, np.nansum(np.maximum(0, HEAT - Th), axis=1) * scale, np.nan)
    weekday = np.array([(date(2016, 1, 1) + timedelta(days=i)).weekday() for i in range(n)])
    return kwh, tvalid, tmean, cdh, hdh, weekday


def estimate(D, m, st, s, days):
    kwh, tvalid, tmean, cdh, hdh, weekday = D
    pre, post = np.arange(s - days, s), np.arange(s + GAP, s + GAP + days)
    v0 = np.isfinite(kwh[pre, m]) & tvalid[pre, st]
    v1 = np.isfinite(kwh[post, m]) & tvalid[post, st]
    if v0.mean() < MIN_VALID or v1.mean() < MIN_VALID:
        return None
    pre, post = pre[v0], post[v1]
    y0, y1 = kwh[pre, m], kwh[post, m]
    simple = 1 - y1.mean() / y0.mean()
    k0 = weekday[pre] * 1000 + np.floor(tmean[pre, st] / 5)
    k1 = weekday[post] * 1000 + np.floor(tmean[post, st] / 5)
    num = den = 0.0
    for key in np.intersect1d(k0, k1):
        a, b = y0[k0 == key], y1[k1 == key]
        w = min(len(a), len(b))
        num, den = num + w * b.mean(), den + w * a.mean()
    matched = 1 - num / den if den else np.nan
    X0 = np.column_stack([np.ones(len(pre)), cdh[pre, st], hdh[pre, st]])
    X1 = np.column_stack([np.ones(len(post)), cdh[post, st], hdh[post, st]])
    keep = [0] + [j for j in (1, 2) if np.ptp(X0[:, j]) > 0]
    beta = np.linalg.lstsq(X0[:, keep], y0, rcond=None)[0]
    pred = X1[:, keep] @ beta
    fitted = 1 - y1.sum() / pred.sum() if np.all(pred > 0) else np.nan
    c1, h1 = cdh[post, st], hdh[post, st]
    inside = ((c1 >= cdh[pre, st].min()) & (c1 <= cdh[pre, st].max())
              & (h1 >= hdh[pre, st].min()) & (h1 <= hdh[pre, st].max()))
    total = (c1 + h1).sum()
    screened = inside.mean() >= 0.9 and ((c1 + h1)[inside].sum() / total if total else 1.0) >= 0.9
    return simple, matched, fitted, screened


def report(label, rows):
    R = np.array([r[:3] for r in rows], float)
    passed = np.array([r[3] for r in rows])
    print(f"{label}: {len(rows):,} windows on {len({r[4] for r in rows}):,} meters; "
          f"the coverage screen passes {passed.mean():.0%}")
    print("  estimator             n   median |change|  saving >= 10%  |change| >= 10%  >= 20%")
    for j, name in enumerate(("simple", "matched", "regression")):
        for sel, tag in ((np.ones(len(rows), bool), ""), (passed, ", screened")):
            x = R[sel, j]
            x = x[np.isfinite(x)]
            print(f"  {name + tag:20s} {len(x):6,d} {np.median(np.abs(x)):10.1%} {np.mean(x >= 0.10):14.1%}"
                  f" {np.mean(np.abs(x) >= 0.10):15.1%} {np.mean(np.abs(x) >= 0.20):8.1%}")


def peers(rows, msite):
    """Divide each regression ratio (actual / predicted) by the median ratio of the
    other meters at the same site over the same windows, with at least five of them."""
    group = {}
    for r in rows:
        if np.isfinite(r[2]):
            group.setdefault((msite[r[4]], r[5]), []).append((r[4], 1 - r[2]))
    out = []
    for members in group.values():
        if len(members) < 6:
            continue
        ratios = np.array([x for _, x in members])
        for k, (_, x) in enumerate(members):
            out.append(1 - x / np.median(np.delete(ratios, k)))
    x = np.array(out)
    print(f"  regression against the same site's other meters ({len(x):,} windows): median |change| "
          f"{np.median(np.abs(x)):.1%}, saving >= 10% {np.mean(x >= 0.10):.1%}, "
          f"|change| >= 10% {np.mean(np.abs(x) >= 0.10):.1%}, >= 20% {np.mean(np.abs(x) >= 0.20):.1%}")


def baselines(D, msite, sites):
    """Regression on a 56- or 360-day baseline, optionally with a weekend term, scored on
    56-day reports; then relative to the ten meters (any site) whose baseline daily kWh
    correlates best with the meter's own."""
    kwh, tvalid, tmean, cdh, hdh, weekday = D
    n = kwh.shape[0]
    ms = np.array([m for m in range(len(msite)) if sites[msite[m]] not in FAULTY])
    weekend = (weekday >= 5).astype(float)

    def ratio(m, pre_days, s, wk):
        st = msite[m]
        pre, post = np.arange(s - pre_days, s), np.arange(s + GAP, s + GAP + 56)
        v0, v1 = (np.isfinite(kwh[d, m]) & tvalid[d, st] for d in (pre, post))
        if v0.mean() < MIN_VALID or v1.mean() < MIN_VALID:
            return np.nan
        pre, post = pre[v0], post[v1]
        cols = lambda d: [np.ones(len(d)), cdh[d, st], hdh[d, st]] + ([weekend[d]] if wk else [])
        X0, X1 = np.column_stack(cols(pre)), np.column_stack(cols(post))
        keep = [0] + [j for j in range(1, X0.shape[1]) if np.ptp(X0[:, j]) > 0]
        pred = X1[:, keep] @ np.linalg.lstsq(X0[:, keep], kwh[pre, m], rcond=None)[0]
        return kwh[post, m].sum() / pred.sum() if np.all(pred > 0) else np.nan

    def line(label, x):
        x = np.asarray(x)
        x = x[np.isfinite(x)]
        print(f"  {label:52s} {len(x):6,d} {np.median(np.abs(x)):10.1%} {np.mean(x >= 0.10):14.1%}"
              f" {np.mean(np.abs(x) >= 0.10):15.1%} {np.mean(np.abs(x) >= 0.20):8.1%}")

    print("\nRegression scored on 56-day reports, all sites except Lamb")
    print("  baseline                                                  n   median |change|  saving >= 10%  |change| >= 10%  >= 20%")
    for pre_days in (56, 360):
        starts = range(pre_days, n - GAP - 56 + 1, 28)
        for wk in (False, True):
            R = np.array([[ratio(m, pre_days, s, wk) for s in starts] for m in ms])
            tag = f"{pre_days} days" + (", weekend term" if wk else "")
            line(tag, 1 - R.ravel())
            rel = []
            for k, s in enumerate(starts):
                Y = kwh[s - pre_days:s][:, ms]
                ok = np.isfinite(R[:, k]) & (np.isfinite(Y).mean(axis=0) >= 0.9)
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", RuntimeWarning)
                    Z = np.nan_to_num((Y - np.nanmean(Y, axis=0)) / np.nanstd(Y, axis=0))
                C = Z.T @ Z
                for i in np.where(ok)[0]:
                    c = np.where(ok, C[i], -np.inf)
                    c[i] = -np.inf
                    rel.append(1 - R[i, k] / np.median(R[np.argsort(c)[-10:], k]))
            line(tag + ", against 10 correlated meters", rel)


Z90 = 1.6448536269514722  # two-sided 90% normal quantile


def design(D, m, st, s, pre_days):
    """Daily regression design for a baseline of pre_days and a 56-day report, or None."""
    kwh, tvalid, tmean, cdh, hdh, weekday = D
    pre, post = np.arange(s - pre_days, s), np.arange(s + GAP, s + GAP + 56)
    v0 = np.isfinite(kwh[pre, m]) & tvalid[pre, st]
    v1 = np.isfinite(kwh[post, m]) & tvalid[post, st]
    if v0.mean() < MIN_VALID or v1.mean() < MIN_VALID:
        return None
    X0 = np.column_stack([np.ones(pre_days), cdh[pre, st], hdh[pre, st]])
    X1 = np.column_stack([np.ones(56), cdh[post, st], hdh[post, st]])
    keep = [0] + [j for j in (1, 2) if np.ptp(X0[v0, j]) > 0]
    return X0[v0][:, keep], X1[v1][:, keep], v0, v1, pre, post


def interval(A0, A1, y0, y1, v0):
    """Actual and predicted report totals, whether every daily prediction is positive, and two
    90% half-widths for their difference: least squares with independent errors, and the same
    variance times (1 + rho) / (1 - rho) for the baseline residuals' lag-1 autocorrelation rho,
    clipped to [0, 0.95]. Also returns rho and the baseline CV(RMSE)."""
    beta = np.linalg.lstsq(A0, y0, rcond=None)[0]
    pred = A1 @ beta
    e = np.full(len(v0), np.nan)
    e[v0] = y0 - A0 @ beta
    s2 = np.nansum(e ** 2) / (len(y0) - A0.shape[1])
    pair = np.isfinite(e[:-1]) & np.isfinite(e[1:])
    rho = min(max(np.sum(e[:-1][pair] * e[1:][pair]) / np.sum(e[:-1][pair] ** 2), 0.0), 0.95)
    g = A1.sum(axis=0)
    width = Z90 * np.sqrt(s2 * (len(y1) + g @ np.linalg.solve(A0.T @ A0, g)))
    return (y1.sum(), pred.sum(), bool(np.all(pred > 0)), width, width * np.sqrt((1 + rho) / (1 - rho)),
            rho, np.sqrt(s2) / y0.mean())


def uncertainty(D, msite, sites):
    """Coverage of the daily regression's 90% prediction interval on placebo windows, and the
    same intervals on simulated data from each window's fitted model."""
    kwh = D[0]
    n = kwh.shape[0]
    ms = [m for m in range(len(msite)) if sites[msite[m]] not in FAULTY]
    print("\nDaily regression's own 90% interval for the 56-day report total, all sites except Lamb")
    for pre_days in (56, 360):
        rows = []
        for m in ms:
            for s in range(pre_days, n - GAP - 56 + 1, 28):
                d = design(D, m, msite[m], s, pre_days)
                if d is not None:
                    r = interval(d[0], d[1], kwh[d[4][d[2]], m], kwh[d[5][d[3]], m], d[2])
                    if r[2]:
                        rows.append(r)
        act, pred, _, wn, wa, rho, cv = np.array(rows, float).T
        miss = np.abs(act - pred)
        print(f"  {pre_days}-day baseline: {len(rows):,} windows, median residual autocorrelation {np.median(rho):.2f}, "
              f"median CV(RMSE) {np.median(cv):.1%}")
        for label, w in (("independent errors", wn), ("autocorrelation-inflated", wa)):
            sig = act < pred - w
            narrow = w / pred < 0.10
            print(f"    {label:25s} covers {np.mean(miss <= w):5.1%}; saving outside the interval {sig.mean():5.1%}"
                  f" (nominal 5%); median half-width {np.median(w / pred):5.1%}; half-width under 10% in"
                  f" {narrow.mean():5.1%}, of which saving outside {sig[narrow].mean():5.1%}")
        for lo, hi in ((0, .05), (.05, .10), (.10, .20), (.20, np.inf)):
            sel = (cv >= lo) & (cv < hi)
            band = f"{lo:.0%} to {hi:.0%}" if hi < np.inf else f"{lo:.0%} or more"
            print(f"    CV(RMSE) {band:10s}: {sel.sum():6,d} windows, |change| >= 10% "
                  f"{np.mean(miss[sel] / pred[sel] >= 0.10):5.1%}, inflated interval covers {np.mean(miss[sel] <= wa[sel]):5.1%}")
    rng = np.random.default_rng(7)
    for pre_days in (56, 360):
        out = {0.0: [], 0.5: []}
        for m in ms[::3]:
            for s in range(pre_days, n - GAP - 56 + 1, 56):
                d = design(D, m, msite[m], s, pre_days)
                if d is None:
                    continue
                A0, A1, v0, v1 = d[:4]
                beta = np.linalg.lstsq(A0, kwh[d[4][v0], m], rcond=None)[0]
                sd = np.std(kwh[d[4][v0], m] - A0 @ beta)
                for r in out:
                    z = rng.standard_normal(pre_days + GAP + 56)
                    noise = np.empty_like(z)
                    noise[0] = z[0]
                    for i in range(1, len(z)):
                        noise[i] = r * noise[i - 1] + np.sqrt(1 - r * r) * z[i]
                    noise *= sd
                    res = interval(A0, A1, A0 @ beta + noise[:pre_days][v0],
                                   A1 @ beta + noise[pre_days + GAP:][v1], v0)
                    out[r].append((abs(res[0] - res[1]), res[3], res[4]))
        for r, v in out.items():
            miss, wn, wa = np.array(v).T
            print(f"  simulated, {pre_days}-day baseline, error autocorrelation {r}: {len(v):,} windows; "
                  f"independent covers {np.mean(miss <= wn):.1%}, inflated {np.mean(miss <= wa):.1%}")


def portfolios(D, msite, sites):
    """kWh-weighted placebo change of N random meters reported at the same dates, with a
    360-day baseline, alone and minus a second random portfolio of N other meters."""
    kwh = D[0]
    n = kwh.shape[0]
    ms = [m for m in range(len(msite)) if sites[msite[m]] not in FAULTY]
    starts = list(range(360, n - GAP - 56 + 1, 28))
    A = np.full((len(ms), len(starts)), np.nan)
    P = np.full_like(A, np.nan)
    for i, m in enumerate(ms):
        for k, s in enumerate(starts):
            d = design(D, m, msite[m], s, 360)
            if d is not None:
                r = interval(d[0], d[1], kwh[d[4][d[2]], m], kwh[d[5][d[3]], m], d[2])
                if r[2]:
                    A[i, k], P[i, k] = r[0], r[1]
    valid = np.isfinite(A)
    whole = 1 - np.where(valid, A, 0).sum(0) / np.where(valid, P, 0).sum(0)
    short = []
    for s in range(56, n - GAP - 56 + 1, 28):
        tot_a = tot_p = 0.0
        top = (0.0, 0.0, None)
        for m in ms:
            d = design(D, m, msite[m], s, 56)
            if d is not None:
                r = interval(d[0], d[1], kwh[d[4][d[2]], m], kwh[d[5][d[3]], m], d[2])
                if r[2]:
                    tot_a, tot_p = tot_a + r[0], tot_p + r[1]
                    top = max(top, (r[1], r[0], m), key=lambda z: z[0])
        short.append((1 - tot_a / tot_p, top))
    print("\nPortfolio of all valid meters with 56-day baselines, by report date: "
          + ", ".join(f"{x:+.1%}" for x, _ in short))
    worst = max(short, key=lambda z: z[0])[1]
    print(f"  at the date with the largest apparent saving, the largest prediction is {worst[0]:,.0f} kWh "
          f"against {worst[1]:,.0f} kWh used")
    print(f"Portfolios, 360-day baselines and 56-day reports at {len(starts)} dates, {valid.sum(0).min()}-"
          f"{valid.sum(0).max()} valid meters per date, all sites except Lamb")
    print("  all valid meters by report date: " + ", ".join(f"{v:+.1%}" for v in whole))
    print("  meters   alone: median |change|  >= 2%   >= 5%   minus a random portfolio of as many: median  >= 2%   >= 5%")
    rng = np.random.default_rng(11)
    for N in (1, 10, 30, 100, 300):
        alone, net = [], []
        for k in range(len(starts)):
            ok = np.where(valid[:, k])[0]
            for _ in range(500):
                pick = rng.choice(ok, 2 * N, replace=False)
                xa = 1 - A[pick[:N], k].sum() / P[pick[:N], k].sum()
                alone.append(xa)
                net.append(xa - (1 - A[pick[N:], k].sum() / P[pick[N:], k].sum()))
        x, y = np.abs(alone), np.abs(net)
        print(f"  {N:6d} {np.median(x):21.1%} {np.mean(x >= .02):7.1%} {np.mean(x >= .05):7.1%}"
              f" {np.median(y):41.1%} {np.mean(y >= .02):6.1%} {np.mean(y >= .05):7.1%}")


def stability(D, msite, sites):
    """Baseline-only screens: the shift in mean residual between the baseline's two halves,
    the mean residual of its last 28 valid days, and any baseline day below 10% of the
    baseline median, each relative to mean baseline use."""
    kwh = D[0]
    n = kwh.shape[0]
    ms = [m for m in range(len(msite)) if sites[msite[m]] not in FAULTY]
    print("\nBaseline-only screens on the daily regression, 56-day reports, all sites except Lamb")
    for pre_days in (56, 360):
        rows = []
        for m in ms:
            for s in range(pre_days, n - GAP - 56 + 1, 28):
                d = design(D, m, msite[m], s, pre_days)
                if d is None:
                    continue
                A0, A1, v0, v1, pre, post = d
                y0 = kwh[pre[v0], m]
                r = interval(A0, A1, y0, kwh[post[v1], m], v0)
                if not r[2]:
                    continue
                e = y0 - A0 @ np.linalg.lstsq(A0, y0, rcond=None)[0]
                half = len(e) // 2
                level = e[-min(28, half):].mean()
                shifted = r[1] + level * v1.sum()
                rows.append((1 - r[0] / r[1], (e[half:].mean() - e[:half].mean()) / y0.mean(), level / y0.mean(),
                             np.mean(y0 < 0.1 * np.median(y0)), 1 - r[0] / shifted if shifted > 0 else np.nan))
        x, shift, last, low, corrected = np.array(rows).T
        big, save = np.abs(x) >= 0.10, x >= 0.10
        print(f"  {pre_days}-day baseline: {len(x):,} windows, |change| >= 10% {big.mean():.1%}, saving >= 10% {save.mean():.1%}")
        c = corrected[np.isfinite(corrected)]
        print(f"    instead shift the prediction by the last 28 days' mean residual: {len(c):,} windows, "
              f"|change| >= 10% {np.mean(np.abs(c) >= 0.10):.1%}")
        for label, flag in (("half-to-half shift above 5%", np.abs(shift) > 0.05),
                            ("half-to-half shift above 2%", np.abs(shift) > 0.02),
                            ("last 28 days' residual above 5%", np.abs(last) > 0.05),
                            ("a day below 10% of the median", low > 0),
                            ("first, third or fourth", (np.abs(shift) > 0.05) | (np.abs(last) > 0.05) | (low > 0))):
            keep = ~flag
            print(f"    drop {label:32s}: drops {flag.mean():5.1%}; kept |change| >= 10% {big[keep].mean():5.1%},"
                  f" saving >= 10% {save[keep].mean():5.1%}; dropped |change| >= 10% {big[flag].mean():5.1%}")


def screened_peers(D, msite, sites):
    """One-year baselines that pass all three stability screens, scored against the ten
    meters (any site, screened or not) whose baseline daily kWh correlates best."""
    kwh = D[0]
    n = kwh.shape[0]
    ms = np.array([m for m in range(len(msite)) if sites[msite[m]] not in FAULTY])
    starts = list(range(360, n - GAP - 56 + 1, 28))
    R = np.full((len(ms), len(starts)), np.nan)
    flag = np.zeros_like(R, bool)
    for i, m in enumerate(ms):
        for k, s in enumerate(starts):
            d = design(D, m, msite[m], s, 360)
            if d is None:
                continue
            A0, A1, v0, v1, pre, post = d
            y0 = kwh[pre[v0], m]
            r = interval(A0, A1, y0, kwh[post[v1], m], v0)
            if not r[2]:
                continue
            R[i, k] = r[0] / r[1]
            e = y0 - A0 @ np.linalg.lstsq(A0, y0, rcond=None)[0]
            half = len(e) // 2
            flag[i, k] = (abs((e[half:].mean() - e[:half].mean()) / y0.mean()) > 0.05
                          or abs(e[-min(28, half):].mean() / y0.mean()) > 0.05 or np.mean(y0 < 0.1 * np.median(y0)) > 0)
    rel = []
    for k, s in enumerate(starts):
        Y = kwh[s - 360:s][:, ms]
        ok = np.isfinite(R[:, k]) & (np.isfinite(Y).mean(axis=0) >= 0.9)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            Z = np.nan_to_num((Y - np.nanmean(Y, axis=0)) / np.nanstd(Y, axis=0))
        C = Z.T @ Z
        for i in np.where(ok & ~flag[:, k])[0]:
            c = np.where(ok, C[i], -np.inf)
            c[i] = -np.inf
            rel.append(1 - R[i, k] / np.median(R[np.argsort(c)[-10:], k]))
    x = np.array(rel)
    print(f"  360-day baseline, screened and against 10 correlated meters: {len(x):,} windows, |change| >= 10% "
          f"{np.mean(np.abs(x) >= .1):.1%}, saving >= 10% {np.mean(x >= .1):.1%}, |change| >= 20% {np.mean(np.abs(x) >= .2):.1%}")
    y = 0.10 + 0.90 * x          # a real 10% cut in report-period use: 1 - 0.9 * actual / predicted, relative to peers
    print(f"    a real 10% saving that scaled report use uniformly would read below 5% in {np.mean(y < .05):.1%} "
          f"and above 15% in {np.mean(y > .15):.1%} of these windows")


KNOTS = (30.0, 45.0, 55.0, 65.0, 75.0, 90.0)


def hourly(E, T, msite, sites):
    """A time-of-week-and-temperature model on hourly data: 168 hour-of-week terms and a
    piecewise-linear temperature response with knots at KNOTS degF, fitted on a 56- or
    360-day baseline and scored on 56-day reports. An hour needs a nonnegative reading and
    a temperature, each side needs 90% of its hours, and the report is scored on hours of
    the week seen in the baseline, which must be 90% of its valid hours. The three
    baseline stability screens are then applied to daily sums of the hourly residuals on
    baseline days with all 24 hours valid."""
    how = ((np.arange(E.shape[0]) // 24 + 4) % 7) * 24 + np.arange(E.shape[0]) % 24  # 1 Jan 2016: Friday
    n = E.shape[0] // 24

    def segments(t):
        cols = [np.minimum(t, KNOTS[0])]
        cols += [np.clip(t, lo, hi) - lo for lo, hi in zip(KNOTS[:-1], KNOTS[1:])]
        return np.column_stack(cols + [np.maximum(t, KNOTS[-1]) - KNOTS[-1]])

    def change(m, pre_days, s):
        y, t = E[:, m], T[:, msite[m]]
        h0 = np.arange((s - pre_days) * 24, s * 24)
        h1 = np.arange((s + GAP) * 24, (s + GAP + 56) * 24)
        v0, v1 = (np.isfinite(y[h]) & np.isfinite(t[h]) & (y[h] >= 0) for h in (h0, h1))
        if v0.mean() < MIN_VALID or v1.mean() < MIN_VALID:
            return np.nan, np.nan
        full = v0.reshape(-1, 24).all(1)
        base = h0[0]
        h0, h1 = h0[v0], h1[v1]
        seen = np.unique(how[h0])
        ok = np.isin(how[h1], seen)
        if ok.mean() < MIN_VALID:
            return np.nan, np.nan
        h1 = h1[ok]
        S0, S1 = segments(t[h0]), segments(t[h1])
        live = np.ptp(S0, axis=0) > 0
        X0 = np.hstack([how[h0][:, None] == seen, S0[:, live]])
        X1 = np.hstack([how[h1][:, None] == seen, S1[:, live]])
        beta = np.linalg.lstsq(X0.astype(float), y[h0], rcond=None)[0]
        pred = X1 @ beta
        if pred.sum() <= 0:
            return np.nan, np.nan
        e, u = np.full(pre_days * 24, np.nan), np.full(pre_days * 24, np.nan)
        e[h0 - base], u[h0 - base] = y[h0] - X0 @ beta, y[h0]
        de, du = e.reshape(-1, 24)[full].sum(1), u.reshape(-1, 24)[full].sum(1)
        flagged = np.nan
        if len(de) >= 20:
            half = len(de) // 2
            flagged = float(abs(de[half:].mean() - de[:half].mean()) > 0.05 * du.mean()
                            or abs(de[-min(28, half):].mean()) > 0.05 * du.mean() or np.any(du < 0.1 * np.median(du)))
        return 1 - y[h1].sum() / pred.sum(), flagged

    ms = [m for m in range(E.shape[1]) if sites[msite[m]] not in FAULTY]
    print("\nHourly time-of-week-and-temperature model scored on 56-day reports, all sites except Lamb")
    print("  baseline        n   median |change|  saving >= 10%  |change| >= 10%  >= 20%")
    kept = []
    for pre_days in (56, 360):
        r = np.array([change(m, pre_days, s) for m in ms for s in range(pre_days, n - GAP - 56 + 1, 28)])
        x, flagged = r[np.isfinite(r[:, 0])].T
        print(f"  {pre_days:3d} days {len(x):9,d} {np.median(np.abs(x)):10.1%} {np.mean(x >= 0.10):14.1%}"
              f" {np.mean(np.abs(x) >= 0.10):15.1%} {np.mean(np.abs(x) >= 0.20):8.1%}")
        kept.append((pre_days, x[flagged == 0], np.mean(flagged == 1), np.mean(np.isnan(flagged))))
    for pre_days, k, dropped, short in kept:
        print(f"  {pre_days}-day baseline, passing the three stability screens: {len(k):,} windows (drops {dropped:.1%}, "
              f"{short:.1%} too few full days), |change| >= 10% {np.mean(np.abs(k) >= .1):.1%}, saving >= 10% "
              f"{np.mean(k >= .1):.1%}, |change| >= 20% {np.mean(np.abs(k) >= .2):.1%}")


def main():
    args = sys.argv[1:]
    if len(args) not in (1, 2) or args[1:] not in ([], ["--hourly"]):
        sys.exit("Usage: python3 bdg2.py DIRECTORY_WITH_BDG2_FILES [--hourly]")
    E, T, msite, sites = load(Path(args[0]))
    D = daily(E, T)
    n = D[0].shape[0]
    for days, starts in ((56, range(56, n - GAP - 56 + 1, 28)), (360, [360])):
        rows = {False: [], True: []}
        skipped = 0
        for m in range(E.shape[1]):
            for s in starts:
                r = estimate(D, m, msite[m], s, days)
                if r is None:
                    skipped += 1
                else:
                    rows[sites[msite[m]] in FAULTY].append(r + (m, s))
        print(f"\n{days}-day windows, {len(starts)} start date(s), {skipped:,} meter-windows with too few valid days")
        report("All sites except Lamb", rows[False])
        if days == 360:
            reg = np.array([r[2] for r in rows[False]])
            reg = reg[np.isfinite(reg)]
            print(f"  regression: {np.mean(reg >= 0.10):.1%} at +10% or more, {np.mean(reg <= -0.10):.1%} "
                  f"at -10% or less, median {np.median(reg):+.1%}")
        per = {}
        for r in rows[False]:
            if np.isfinite(r[2]):
                per.setdefault(sites[msite[r[4]]], []).append(abs(r[2]) >= 0.10)
        shares = sorted(np.mean(v) for v in per.values() if len(v) >= 20)
        print(f"  regression |change| >= 10% by site, {len(shares)} sites with 20+ windows: "
              f"median {np.median(shares):.0%}, range {shares[0]:.0%}-{shares[-1]:.0%}")
        peers(rows[False], msite)
        report("Lamb only", rows[True])
    baselines(D, msite, sites)
    uncertainty(D, msite, sites)
    portfolios(D, msite, sites)
    stability(D, msite, sites)
    screened_peers(D, msite, sites)
    if args[1:] == ["--hourly"]:
        hourly(E, T, msite, sites)


if __name__ == "__main__":
    main()
