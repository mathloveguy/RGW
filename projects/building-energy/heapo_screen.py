"""Re-calibrate the PORTFOLIO_MV_SPEC step 2 stability screen for residential heat pump daily data (HEAPO).

The spec's thresholds (|half shift| <= 5%, |last28| <= 5%, no day < 0.1 x median) come from commercial
buildings (BDG2, NYC). On HEAPO they keep 19.3% of control windows (HEAPO.md). This script splits the
non-PV control households 50/50 at random (seed 20261220), chooses thresholds on half A only, and reports
them on held-out half B and on the treated households' own pre-visit placebo windows. It also checks
whether any screen removes the treated pre-visit trend that HEAPO.md's step 4b found.

Selection rule (fixed before looking at half B): among thresholds keeping >= 40% of half-A windows, take
the one with the lowest half-A p90 |err|; ties go to the looser screen.
Run: python3 -P projects/building-energy/heapo_screen.py --heapo-dir PATH/heapo_data
"""
import argparse
import os
import sys

import numpy as np
from scipy import stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # the repository folder, not the data
import heapo_mv as H  # noqa: E402

TAUS = (0.05, 0.075, 0.10, 0.15, 0.20, 0.30, np.inf)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--heapo-dir", required=True)
    D = H.build(ap.parse_args().heapo_dir)
    rng = np.random.default_rng(H.SEED)
    ctrl = np.flatnonzero((D["group"] == "control") & ~D["pv"])
    half = rng.permutation(len(ctrl)) < len(ctrl) // 2
    grid = list(range(H.L0, D["T"] - H.L1 - 1, H.GRID))
    rows = []
    for j, c in enumerate(ctrl):
        y, h = D["Y"][c], D["HDD"][D["st_of"][c]]
        for s in grid:
            w = H.window(y, h, s, lbo=False)
            if w is not None:
                rows.append((w["x"], abs(w["shift"]), abs(w["last"]), w["low"], half[j], D["st_of"][c], j))
    R = np.array(rows, float)
    x, sh, la, low, inA = R[:, 0], R[:, 1], R[:, 2], R[:, 3] > 0, R[:, 4] > 0
    print(f"control placebo windows {len(x):,} (half A {inA.sum():,} / half B {(~inA).sum():,}) from {len(ctrl)} non-PV controls")

    def stats_for(m, sel):
        ax = np.abs(x[m & sel])
        return sel[m].mean(), np.percentile(ax, 90), np.mean(ax >= 0.10), np.median(ax)

    for lab, m in (("half A", inA), ("half B", ~inA)):
        k, p90, s10, med = stats_for(m, np.ones(len(x), bool))
        print(f"  {lab} unscreened: p90 |err| {p90:.1%}, share >= 10% {s10:.1%}, median {med:.1%}")
    print("\nThreshold grid on half A (low-day rule kept; tau_shift x tau_last28): keep share / p90 |err|")
    best = None
    hdr = "  shift\\last28 " + "".join(f"{('inf' if not np.isfinite(t) else f'{100 * t:g}%'):>15s}" for t in TAUS)
    print(hdr)
    for t1 in TAUS:
        line = f"  {('inf' if not np.isfinite(t1) else f'{100 * t1:g}%'):>12s} "
        for t2 in TAUS:
            sel = (sh <= t1) & (la <= t2) & ~low
            keep, p90, s10, _ = stats_for(inA, sel)
            line += f"   {keep:5.1%}/{p90:5.1%}"
            if keep >= 0.40 and (best is None or p90 < best[2] - 1e-12 or (abs(p90 - best[2]) < 1e-12 and t1 + t2 > best[0] + best[1])):
                best = (t1, t2, p90, keep)
        print(line)
    t1, t2 = best[0], best[1]
    print(f"\nchosen on half A: |half shift| <= {100 * t1:g}%, |last28| <= {100 * t2:g}%, no low day "
          f"(half A keep {best[3]:.1%}, p90 {best[2]:.1%})")
    for lab, (a1, a2) in (("spec 5%/5%", (0.05, 0.05)), ("chosen", (t1, t2)), ("low-day rule only", (np.inf, np.inf))):
        sel = (sh <= a1) & (la <= a2) & ~low
        keep, p90, s10, med = stats_for(~inA, sel)
        drop = ~sel & ~inA
        print(f"  half B, {lab:18s}: keep {keep:5.1%}  p90 |err| {p90:5.1%}  share >= 10% {s10:5.1%}  median {med:4.1%}"
              f"  | dropped windows p90 {np.percentile(np.abs(x[drop]), 90) if drop.any() else np.nan:5.1%}")
        # conformal coverage of a half-A calibrated band on half B under this screen
        q = H.conformal_q(np.abs(x[inA & sel]), 0.10)
        print(f"     90% band calibrated on screened half A ({q:.1%}) covers {np.mean(np.abs(x[~inA & sel]) <= q):.1%} of screened half B")

    # treated: pass rates, and does the screen remove the pre-visit trend?
    print("\nTreated households under each screen (post = year after visit; pre = year before, as in HEAPO.md 4b)")
    pre = H.collect_shift(D, 361)
    post = H.collect_shift(D, 0)
    for lab, (a1, a2) in (("low-day only", (np.inf, np.inf)), ("spec 5%/5%", (0.05, 0.05)), ("chosen", (t1, t2))):
        out = []
        for nm, Rr in (("PRE", pre), ("POST", post)):
            v = [r["net_x"] for r in Rr.values() if abs(r["w"]["shift"]) <= a1 and abs(r["w"]["last"]) <= a2 and not r["w"]["low"]]
            v = np.array(v)
            if len(v) >= 5:
                out.append(f"{nm} n={len(v):2d} median {H.fmt(np.median(v))} (Wilcoxon p {stats.wilcoxon(v).pvalue:.3f})")
            else:
                out.append(f"{nm} n={len(v)}")
        print(f"  {lab:12s} " + "   ".join(out))
    ok = [k for k, r in post.items() if abs(r["w"]["shift"]) <= t1 and abs(r["w"]["last"]) <= t2 and not r["w"]["low"]]
    pp = [k for k in ok if k in pre]
    print(f"  households whose year-before-visit baseline passes the chosen screen (n = {len(ok)}), PRE and PAIRED unscreened:")
    for nm, v in (("POST", [post[k]["net_x"] for k in ok]), ("their PRE", [pre[k]["net_x"] for k in pp]),
                  ("their PAIRED post - pre", [post[k]["net_x"] - pre[k]["net_x"] for k in pp])):
        v = np.array(v)
        ci = H.boot_ci(lambda b: np.median(v[b]), len(v), rng)
        print(f"    {nm:24s} n={len(v):2d}  median {H.fmt(np.median(v))} [{H.fmt(ci[0])}, {H.fmt(ci[1])}]  Wilcoxon p {stats.wilcoxon(v).pvalue:.3f}")
    nlow_pre = np.mean([r["w"]["low"] for r in pre.values()])
    nlow_post = np.mean([r["w"]["low"] for r in post.values()])
    nlow_c = np.mean(low)
    zeros = int(np.sum(D["Y"][np.isfinite(D["Y"])] == 0))
    print(f"  windows with a day < 0.1 x baseline median: treated PRE {nlow_pre:.0%}, POST {nlow_post:.0%}, controls {nlow_c:.1%};"
          f" exact-zero days in the panel: {zeros}")


if __name__ == "__main__":
    main()
