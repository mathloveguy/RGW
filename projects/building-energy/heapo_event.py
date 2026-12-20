"""Event study around HEAPO heat pump optimization visits: a break at the visit, or a continuing trend?

For each single-visit non-PV treated household with visit day v, a weather model y = a + b * HDD_SIA is fitted
on the reference year [v-720, v-360) (>= 300 valid days). Deviations r_k = sum(y) / sum(yhat) - 1 are
computed in 30-day bins k = -12 .. 11 ([v + 30k, v + 30k + 30), the visit day itself excluded). Every
non-PV control is evaluated on the same reference year and bins; the treated value is netted against the
median control. A segmented regression on the net bins,
    r_net(k) = alpha + beta * k + gamma * [k >= 0] + delta * k * [k >= 0],
gives the pre-visit trend beta (per 30 days), the level shift at the visit gamma and the slope change delta,
with 2,000-draw household-cluster bootstrap CIs. Bins need >= 20 valid days.
Run: python3 -P projects/building-energy/heapo_event.py --heapo-dir PATH/heapo_data
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # the repository folder, not the data
import heapo_mv as H  # noqa: E402

K = np.arange(-12, 12)
REF0, REF1 = 720, 360


def deviations(y, hdd, v):
    """Net-able deviations for bins K, or None if the reference year or the series is too short."""
    a0, a1 = v - REF0, v - REF1
    if a0 < 0:
        return None
    y0, h0 = y[a0:a1], hdd[a0:a1]
    m0 = np.isfinite(y0) & np.isfinite(h0)
    if m0.sum() < 300 or y0[m0].mean() <= 0:
        return None
    a, b = H.fit(y0[m0], h0[m0])
    out = np.full(len(K), np.nan)
    for j, k in enumerate(K):
        lo = v + 30 * k if k < 0 else v + 1 + 30 * k
        hi = lo + 30
        if lo < 0 or hi > len(y):
            continue
        yy, hh = y[lo:hi], hdd[lo:hi]
        m = np.isfinite(yy) & np.isfinite(hh)
        if m.sum() >= 20:
            p = (a + b * hh[m]).sum()
            if p > 0:
                out[j] = yy[m].sum() / p - 1.0
    return out


def segfit(R):
    """Pooled OLS of stacked household rows R (n_hh x len(K), NaN allowed) on [1, k, post, k*post]."""
    kk = np.tile(K, (R.shape[0], 1))
    m = np.isfinite(R)
    k = kk[m].astype(float)
    post = (k >= 0).astype(float)
    X = np.column_stack([np.ones(m.sum()), k, post, k * post])
    return np.linalg.lstsq(X, R[m], rcond=None)[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--heapo-dir", required=True)
    D = H.build(ap.parse_args().heapo_dir)
    rng = np.random.default_rng(H.SEED)
    ctrl = np.flatnonzero((D["group"] == "control") & ~D["pv"])
    rows, labs = [], []
    cache = {}
    for i, hid in enumerate(D["ids"]):
        if D["group"][i] != "treatment" or D["pv"][i]:
            continue
        vs = D["visits"].get(hid, [])
        if len(vs) != 1 or not vs[0]["Visit_Date"]:
            continue
        v = H.dnum(vs[0]["Visit_Date"]) - D["d0"]
        r = deviations(D["Y"][i], D["HDD"][D["st_of"][i]], v)
        if r is None or np.isfinite(r[K < 0]).sum() < 6 or np.isfinite(r[K >= 0]).sum() < 6:
            continue
        if v not in cache:
            C = np.array([deviations(D["Y"][c], D["HDD"][D["st_of"][c]], v) if np.isfinite(D["Y"][c]).sum() > 400 else None
                          for c in ctrl], dtype=object)
            C = np.array([c for c in C if c is not None])
            with np.errstate(all="ignore"):
                cm_ = np.array([np.median(col[np.isfinite(col)]) if np.isfinite(col).sum() >= 30 else np.nan for col in C.T]) \
                    if len(C) else np.full(len(K), np.nan)
            cache[v] = (cm_, len(C))
        cm, nc = cache[v]
        if nc < 30:
            continue
        rows.append(r - cm)
        labs.append(vs[0].get("HeatPump_HeatingCurveSetting_Changed", ""))
    R = np.array(rows)
    labs = np.array(labs)
    print(f"treated households {len(R)} (reference year [v-720, v-360), >= 6 valid pre and post bins);"
          f" controls per visit date: median {int(np.median([c[1] for c in cache.values()]))}")
    print("\nmedian net deviation by 30-day bin (negative = less electricity than the reference-year model, net of controls)")
    for j, k in enumerate(K):
        col = R[:, j][np.isfinite(R[:, j])]
        print(f"  bin {k:+3d}: n={len(col):3d}  median {H.fmt(np.median(col))}  mean {H.fmt(col.mean())}")

    def report(lab, RR):
        beta = segfit(RR)
        boots = np.array([segfit(RR[rng.integers(0, len(RR), len(RR))]) for _ in range(2000)])
        lo, hi = np.percentile(boots, [2.5, 97.5], axis=0)
        names = ("pre-visit level alpha", "pre-visit trend beta / 30 d", "level shift at visit gamma", "slope change delta / 30 d")
        print(f"\n{lab}: n = {len(RR)} households")
        for nm, b, l_, h_ in zip(names, beta, lo, hi):
            print(f"  {nm:30s} {H.fmt(b)}  [{H.fmt(l_)}, {H.fmt(h_)}]")
        pre = np.nanmean(RR[:, K < 0], axis=1)
        post = np.nanmean(RR[:, K >= 0], axis=1)
        d = post - pre
        print(f"  mean(post bins) - mean(pre bins): median {H.fmt(np.median(d))}; implied by pre-trend alone {H.fmt(beta[1] * 12)}")
        # robust: per-household line through the pre bins, extrapolated over the post bins
        dev, slope = [], []
        for r in RR:
            mp = np.isfinite(r) & (K < 0)
            mq = np.isfinite(r) & (K >= 0)
            if mp.sum() >= 6 and mq.sum() >= 6:
                b1, b0 = np.polyfit(K[mp], r[mp], 1)
                slope.append(b1)
                dev.append(np.mean(r[mq] - (b0 + b1 * K[mq])))
        dev, slope = np.array(dev), np.array(slope)
        cd = H.boot_ci(lambda b: np.median(dev[b]), len(dev), rng)
        cs = H.boot_ci(lambda b: np.median(slope[b]), len(slope), rng)
        cdd = H.boot_ci(lambda b: np.median(d[b]), len(d), rng)
        print(f"  robust: median post - pre bin mean {H.fmt(np.median(d))} [{H.fmt(cdd[0])}, {H.fmt(cdd[1])}];"
              f" median pre-trend {H.fmt(np.median(slope))}/30 d [{H.fmt(cs[0])}, {H.fmt(cs[1])}];"
              f" median deviation from the household's extrapolated pre-trend {H.fmt(np.median(dev))} [{H.fmt(cd[0])}, {H.fmt(cd[1])}]")

    Rw = np.clip(R, -0.25, 0.25)
    report("segmented regression, all (net deviations winsorized at +/-25%)", Rw)
    report("segmented regression, heating curve changed = True (winsorized)", Rw[labs == "True"])
    report("segmented regression, heating curve changed = False (winsorized)", Rw[labs == "False"])
    print(f"\nunwinsorized pooled OLS for reference (outlier-sensitive): all n = {len(R)}")
    report("segmented regression, all (raw)", R)


if __name__ == "__main__":
    main()
