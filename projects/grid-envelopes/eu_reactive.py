"""Do phase patterns still decide R12 when customers also choose reactive power?

R12 fixes each customer's ratio Q/P at 0.95 lagging. Here each customer j
chooses real power P in [0, lam P_j] and, independently, Q = r P tan(acos 0.95)
with r in [0, 1] (lagging only, power factor 0.95 to 1) or r in [-1, 1]
(0.95 lagging to 0.95 leading). This is a numerical search on the IEEE loads
with the floating-point solver of eu_replay.py, which follows EU_PROOF.md 1.

For each band and reactive range it reports
  * the multiplier at which R12's seven fixed-ratio patterns first fail;
  * the same for phase patterns that also set each active phase's r to an
    endpoint (26 patterns);
  * the smallest multiplier at which the search finds an individual choice
    with a voltage outside the band, and that choice.
A violation found is a definite counterexample, re-solved at 40 digits by
mpmath fixed-point iteration. No violation found proves nothing.

Run from the repository root (add --signs for the derivative survey):
    python3 projects/grid-envelopes/eu_reactive.py European_LV_Test_Feeder_v2.zip
"""
import argparse
import itertools
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eu_replay import PATTERNS, Grid, feeder  # noqa: E402

TAN = math.sqrt(39) / 19


def solve(g, lam, f, r):
    """Voltages (pu) with per-customer reactive fraction r of the 0.95 ratio."""
    saved = g.t
    g.t = TAN * np.asarray(r, float)
    try:
        return g.solve(lam, f)
    finally:
        g.t = saved


def extreme(g, lam, f, r, lo, hi=1.10):
    v = solve(g, lam, f, r)
    return min(v.min() - lo, hi - v.max()), v


def binding(g, v, lo, hi=1.10):
    """Row name and side of the tighter limit."""
    if v.min() - lo <= hi - v.max():
        return f"low at {g.name(int(v.argmin()))}"
    return f"high at {g.name(int(v.argmax()))}"


def patterns(g, rs):
    """Phase on/off with each active phase's r at one of rs."""
    out = []
    for choice in itertools.product([None] + list(rs), repeat=3):
        if all(c is None for c in choice):
            continue
        f = np.array([0.0 if choice[p] is None else 1.0 for p in g.ph])
        r = np.array([0.0 if choice[p] is None else choice[p] for p in g.ph])
        out.append((f, r))
    return out


def margin_patterns(g, lam, pats, lo):
    return min(extreme(g, lam, f, r, lo)[0] for f, r in pats)


def search(g, lam, lo, rrange, rng, n=4000):
    """Smallest margin found over individual (f, r) choices; negative = violation."""
    grid_f = (0.0, 0.25, 0.5, 0.75, 1.0)
    grid_r = (0.0, 0.5, 1.0) if rrange == (0, 1) else (-1.0, -0.5, 0.0, 0.5, 1.0)
    best = (np.inf, None, None)

    def score(f, r):
        nonlocal best
        m = extreme(g, lam, f, r, lo)[0]
        if m < best[0]:
            best = (m, f.copy(), r.copy())
        return m

    seeds = []
    for f, r in patterns(g, (rrange[0], rrange[1])):
        seeds.append((f, r))
    for _ in range(n):
        seeds.append((rng.integers(0, 2, 55).astype(float), rng.choice(grid_r, 55)))
    for _ in range(n // 4):
        seeds.append((rng.random(55), rng.uniform(*rrange, 55)))
    for f, r in seeds:
        score(f, r)
    starts = [best[1:]] + [p for p in patterns(g, (rrange[0], rrange[1]))]
    for f, r in starts[:12]:
        f, r = f.copy(), r.copy()
        cur = score(f, r)
        improved = True
        while improved:
            improved = False
            for j in range(55):
                keep = (f[j], r[j])
                for fv in grid_f:
                    for rv in grid_r:
                        if (fv, rv) == keep:
                            continue
                        f[j], r[j] = fv, rv
                        m = score(f, r)
                        if m < cur - 1e-13:
                            cur, keep, improved = m, (fv, rv), True
                f[j], r[j] = keep
    return best


def bisect(pred, a, b, steps=30):
    assert pred(a) and not pred(b)
    for _ in range(steps):
        m = (a + b) / 2
        a, b = (m, b) if pred(m) else (a, m)
    return a, b


def mp_check(f_data, g, lam, f, r):
    """Re-solve one dispatch with mpmath at 40 digits; return min and max pu."""
    import mpmath as mp
    mp.mp.dps = 40
    Z = f_data["Z"]
    vb = mp.mpf(416) / mp.sqrt(3)
    u = [mp.mpc(1), mp.expjpi(mp.mpf(-2) / 3), mp.expjpi(mp.mpf(2) / 3)]
    tan = mp.sqrt(39) / 19
    act = [j for j in range(55) if f[j] > 0]
    s = {j: mp.mpf(lam) * mp.mpf(g.p[j]) * mp.mpf(f[j]) * (1 + 1j * tan * mp.mpf(r[j])) for j in act}
    v0 = lambda row: mp.mpf("1.05") * vb * u[row % 3]
    zrow = lambda row, j: mp.mpc(Z[row, j].real, Z[row, j].imag)
    v = {j: v0(g.bus[j]) for j in act}
    for _ in range(60):
        cur = {j: mp.conj(s[j] / v[j]) for j in act}
        v = {j: v0(g.bus[j]) - sum(zrow(g.bus[j], k) * cur[k] for k in act) for j in act}
    cur = {j: mp.conj(s[j] / v[j]) for j in act}
    resid = max(abs(v0(g.bus[j]) - sum(zrow(g.bus[j], k) * cur[k] for k in act) - v[j]) for j in act)
    mags = [abs(v0(row) - sum(zrow(row, k) * cur[k] for k in act)) / vb for row in range(2718)]
    return min(mags), max(mags), resid


def signs(g, rng, samples=300, eps=1e-6):
    """Finite-difference signs of each customer's power and ratio on the binding rows."""
    row = {g.name(k): k for k in range(2718)}
    for lam, rr, target in ((1.956064, (0, 1), "604C"), (1.547579, (-1, 1), "604C"),
                            (2.18, (0, 1), "639B")):
        k = row[target]
        sp, sq = np.zeros((samples, 55)), np.zeros((samples, 55))
        for n in range(samples):
            f, r = rng.random(55), rng.uniform(*rr, 55)
            base = solve(g, lam, f, r)[k]
            for j in range(55):
                f2, r2 = f.copy(), r.copy()
                f2[j] += eps
                r2[j] += eps
                sp[n, j] = (solve(g, lam, f2, r)[k] - base) / eps
                sq[n, j] = (solve(g, lam, f, r2)[k] - base) / eps
        mixed = [j + 1 for j in range(55)
                 if sp[:, j].min() < 0 < sp[:, j].max() or sq[:, j].min() < 0 < sq[:, j].max()]
        print(f"signs on {target} at {lam}, r in {rr}: customers with mixed signs {mixed or 'none'}")
        for p in range(3):
            m = g.ph == p
            print(f"   {'ABC'[p]}: dv/df {sp[:, m].min():+.1e}..{sp[:, m].max():+.1e}, "
                  f"dv/dr {sq[:, m].min():+.1e}..{sq[:, m].max():+.1e}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("zip")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--n", type=int, default=20000)
    ap.add_argument("--signs", action="store_true", help="also survey derivative signs (slow)")
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    fd = feeder(a.zip)
    g = Grid(fd)
    fixed = [(np.array([1.0 if on[p] else 0.0 for p in g.ph]), np.ones(55)) for on in PATTERNS]
    for lo in (0.95, 0.90):
        lam7 = bisect(lambda x: margin_patterns(g, x, fixed, lo) >= 0, 1.0, 2.6)[0]
        print(f"band {lo}-1.10: seven fixed-ratio patterns pass up to {lam7:.6f}")
        for rrange in ((0, 1), (-1, 1)):
            pats = patterns(g, sorted(set(rrange)))
            lamp = bisect(lambda x: margin_patterns(g, x, pats, lo) >= 0, 1.0, 2.6)[0]
            # Search at the extended-pattern threshold, then bisect on the search.
            m, f, r = search(g, lamp, lo, rrange, rng, a.n)
            line = (f"  r in [{rrange[0]}, {rrange[1]}]: {len(pats)} patterns pass up to {lamp:.6f}; "
                    f"search at that multiplier: margin {m:+.3e}")
            if m < 0:
                lo_l, _ = bisect(lambda x: extreme(g, x, f, r, lo)[0] >= 0, 1.0, lamp)
                vmin, vmax, res = mp_check(fd, g, lamp, f, r)
                on = {p: int((f[g.ph == p] > 0).sum()) for p in range(3)}
                line += (f"; VIOLATION, this choice fails from {lo_l:.6f}. 40-digit check at "
                         f"{lamp:.6f}: {mp.nstr(vmin, 10)}-{mp.nstr(vmax, 10)} pu, residual "
                         f"{mp.nstr(res, 3)} V; active per phase {on}")
            else:
                line += f" ({binding(g, solve(g, lamp, f, r), lo)}); nothing beyond the patterns"
            print(line, flush=True)
            best = min(pats, key=lambda fr: extreme(g, lamp, *fr, lo)[0])
            tag = " ".join("off" if best[0][g.ph == p].max() == 0 else
                           f"{'ABC'[p]} r={best[1][g.ph == p][0]:+.0f}" for p in range(3))
            print(f"    binding pattern: {tag}, {binding(g, solve(g, lamp, *best), lo)}")
            if lamp < lam7 - 1e-3:       # a fixed-ratio pass that a reactive choice breaks
                lam = round((lamp + lam7) / 2, 2)
                vmin, vmax, res = mp_check(fd, g, lam, *best)
                print(f"    at {lam}, where the seven fixed-ratio patterns pass, this pattern gives "
                      f"{mp.nstr(vmin, 10)}-{mp.nstr(vmax, 10)} pu at 40 digits "
                      f"(fixed-point residual {mp.nstr(res, 2)} V)")
    if a.signs:
        signs(g, np.random.default_rng(7))


if __name__ == "__main__":
    import mpmath as mp  # noqa: F401  (used in the report)
    main()
