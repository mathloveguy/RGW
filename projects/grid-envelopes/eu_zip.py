"""R15 with voltage-dependent loads (EUROPEAN.md).

R12 and R15 treat every customer as a constant-power load. Here customer j
draws S_j (|V_j| / V_base)^alpha, where S_j is its R15 choice of real and
reactive power rated at 1.0 pu (V_base = 416/sqrt(3) V) and the same exponent
applies to both: alpha = 0 is constant power (the published case), 1 constant
current and 2 constant impedance. The multiplier scales the ratings. With
--pairs real power uses alpha and reactive power a separate beta. With --mix each
follows a polynomial (w_P + w_I m + w_Z m^2) in m = |V| / V_base, with shares of 0,
1/2 or 1 summing to one, chosen separately for real and reactive power. With
--nonconvex four mixes with a negative share (P/I/Z 1.5/-1/0.5, 0.5/-1/1.5,
-0.5/1/0.5 and -1/1/1) apply to both powers.

For each exponent and band (0.95-1.10 and 0.90-1.10 pu) it reports
  * the multiplier at which R12's seven fixed-ratio patterns first fail;
  * the same for R15's 26 phase patterns, with each active phase's ratio at
    an endpoint, for ratios from 0.95 lagging to unity and to 0.95 leading;
  * the smallest margin found by eu_reactive.py's search over individual
    choices at that multiplier (negative would be a counterexample);
  * a 40-digit fixed-point re-solve of the deciding pattern 1e-6 below and
    1e-6 above the reported multiplier.
This is a floating-point study with a search. A search that finds nothing
is evidence, not proof.

Run from the repository root with the original ZIP (about 80 seconds; needs mpmath):
    python3 projects/grid-envelopes/eu_zip.py European_LV_Test_Feeder_v2.zip
Add --pairs, --mix or --nonconvex for the separate-exponent, polynomial or non-convex grids
(roughly 10, 25 and 3 minutes).
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eu_replay import PATTERNS, VBASE, Grid, feeder  # noqa: E402
import eu_reactive as Q  # noqa: E402


class LoadGrid(Grid):
    """The replay solver with real power proportional to |V|^alpha and reactive to |V|^beta."""

    def __init__(self, f, alpha, beta=None, mix=None):
        super().__init__(f)
        self.alpha, self.beta = alpha, alpha if beta is None else beta
        self.mix = mix  # optional ((P, I, Z) weights in halves for real power, same for reactive)

    def factors(self, m):
        if self.mix is None:
            return m ** self.alpha, m ** self.beta
        return tuple((w[0] + w[1] * m + w[2] * m * m) / 2 for w in self.mix)

    def power(self, lam, frac, v):
        p = lam * self.p * np.asarray(frac, float)
        fp, fq = self.factors(np.abs(v) / VBASE)
        return p * fp + 1j * p * self.t * fq

    def solve(self, lam, frac):
        v = self.v0[self.bus].copy()
        for _ in range(400):
            nv = self.v0[self.bus] - self.Zl @ np.conj(self.power(lam, frac, v) / v)
            if np.max(np.abs(nv - v)) < 1e-11:
                v = nv
                break
            v = nv
        else:
            raise RuntimeError("no convergence")
        i = np.conj(self.power(lam, frac, v) / v)
        return np.abs(self.v0 - self.f["Z"] @ i) / VBASE


def mp_margin(fd, g, lam, f, r, lo, hi=1.10):
    """40-digit fixed-point re-solve; returns (min pu, max pu, margin, residual in volts)."""
    import mpmath as mp
    mp.mp.dps = 40
    Z = fd["Z"]
    vb = mp.mpf(416) / mp.sqrt(3)
    u = [mp.mpc(1), mp.expjpi(mp.mpf(-2) / 3), mp.expjpi(mp.mpf(2) / 3)]
    tan = mp.sqrt(39) / 19
    act = [j for j in range(55) if f[j] > 0]
    pj = {j: mp.mpf(lam) * mp.mpf(g.p[j]) * mp.mpf(f[j]) for j in act}
    v0 = lambda row: mp.mpf("1.05") * vb * u[row % 3]
    z = {(row, k): mp.mpc(Z[row, k].real, Z[row, k].imag) for row in set(g.bus[act]) for k in act}
    if g.mix is None:
        a, b = mp.mpf(g.alpha), mp.mpf(g.beta)
        fp, fq = (lambda m: m ** a), (lambda m: m ** b)
    else:
        (p0, p1, p2), (q0, q1, q2) = g.mix
        fp = lambda m: (p0 + p1 * m + p2 * m * m) / mp.mpf(2)
        fq = lambda m: (q0 + q1 * m + q2 * m * m) / mp.mpf(2)
    cur = lambda v: {j: mp.conj(pj[j] * (fp(abs(v[j]) / vb) + 1j * tan * mp.mpf(r[j]) * fq(abs(v[j]) / vb))
                                / v[j]) for j in act}
    v = {j: v0(g.bus[j]) for j in act}
    for _ in range(80):
        c = cur(v)
        v = {j: v0(g.bus[j]) - sum(z[(g.bus[j], k)] * c[k] for k in act) for j in act}
    c = cur(v)
    resid = max(abs(v0(g.bus[j]) - sum(z[(g.bus[j], k)] * c[k] for k in act) - v[j]) for j in act)
    mags = [abs(v0(row) - sum(mp.mpc(Z[row, k].real, Z[row, k].imag) * c[k] for k in act)) / vb
            for row in range(2718)]
    vmin, vmax = min(mags), max(mags)
    return vmin, vmax, min(vmin - lo, hi - vmax), resid


def describe(g, f, r):
    """Phase pattern in words, e.g. 'A 0.95 lagging, B unity, C off'."""
    def one(p):
        if f[g.ph == p].max() == 0:
            return f"{'ABC'[p]} off"
        x = r[g.ph == p][0]
        return f"{'ABC'[p]} " + ("unity" if x == 0 else "0.95 lagging" if x > 0 else "0.95 leading")
    return ", ".join(one(p) for p in range(3))


def threshold(fd, g, lo, rrange, rng, n):
    """26-pattern threshold, deciding pattern, search margin and 40-digit bracket."""
    import mpmath as mp
    pats = Q.patterns(g, sorted(set(rrange)))
    lamp = Q.bisect(lambda x: Q.margin_patterns(g, x, pats, lo) >= 0, 1.0, 3.5)[0]
    f, r = min(pats, key=lambda fr: Q.extreme(g, lamp, *fr, lo)[0])
    m = Q.search(g, lamp, lo, rrange, rng, n)[0]
    below = round(lamp - 5e-7, 6)
    lo_chk, hi_chk = (mp_margin(fd, g, x, f, r, lo) for x in (below, below + 1e-6))
    if m < 0 or not lo_chk[2] > 0 > hi_chk[2]:
        raise SystemExit("a choice beat the patterns or the 40-digit bracket failed")
    return (lamp, f"{describe(g, f, r)}, {Q.binding(g, Q.solve(g, lamp, f, r), lo)}", m,
            f"40 digits at {below:.6f} / {below + 1e-6:.6f}: {mp.nstr(lo_chk[2], 4)} / {mp.nstr(hi_chk[2], 4)} pu "
            f"(residual {mp.nstr(max(lo_chk[3], hi_chk[3]), 2)} V)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("zip")
    ap.add_argument("--n", type=int, default=20000, help="random on/off starts per search")
    ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--pairs", action="store_true",
                    help="instead, separate real and reactive exponents: 0-2 for real, 0-4 for reactive")
    ap.add_argument("--mix", action="store_true",
                    help="instead, polynomial loads: constant power, current and impedance shares of 0, 1/2 or 1")
    ap.add_argument("--nonconvex", action="store_true",
                    help="instead, four polynomial mixes with a negative share, the same for both powers")
    a = ap.parse_args()
    fd = feeder(a.zip)
    rng = np.random.default_rng(a.seed)
    if a.nonconvex:
        print("P/I/Z shares (both powers), slope w_I + 2 w_Z at 1 pu | thresholds: 0.95 to unity; 0.95 to leading; "
              "0.90 to unity; 0.90 to leading | smallest search margin")
        for w in ((3, -2, 1), (1, -2, 3), (-1, 2, 1), (-2, 2, 2)):
            g = LoadGrid(fd, 0, mix=(w, w))
            m = np.linspace(0.85, 1.15, 61)
            f = (w[0] + w[1] * m + w[2] * m * m) / 2
            out = [threshold(fd, g, lo, rr, rng, a.n) for lo in (0.95, 0.90) for rr in ((0, 1), (-1, 1))]
            print(f"{'/'.join(f'{x / 2:g}' for x in w)}, slope {(w[1] + 2 * w[2]) / 2:g}, factor range "
                  f"{f.min():.3f}-{f.max():.3f} on 0.85-1.15 pu | " + "; ".join(f"{x[0]:.6f} ({x[1]})" for x in out)
                  + f" | {min(x[2] for x in out):+.1e}", flush=True)
            for x in out:
                print("   ", x[3], flush=True)
        return
    if a.mix:
        shares = ((2, 0, 0), (0, 2, 0), (0, 0, 2), (1, 1, 0), (1, 0, 1), (0, 1, 1))
        name = lambda w: "/".join(f"{x / 2:g}" for x in w)
        print("real P/I/Z shares, reactive P/I/Z shares | 26-pattern thresholds and deciding patterns: 0.95 band "
              "to unity; 0.95 band to 0.95 leading; 0.90 band to unity; 0.90 band to 0.95 leading | smallest search margin")
        for wp in shares:
            for wq in shares:
                g = LoadGrid(fd, 0, mix=(wp, wq))
                out = [threshold(fd, g, lo, rr, rng, a.n) for lo in (0.95, 0.90) for rr in ((0, 1), (-1, 1))]
                rows = "; ".join(f"{x[0]:.6f} ({x[1]})" for x in out)
                print(f"{name(wp)}, {name(wq)} | {rows} | {min(x[2] for x in out):+.1e}", flush=True)
        return
    if a.pairs:
        print("real, reactive exponent | 26-pattern thresholds and deciding patterns: 0.95 band to unity; "
              "0.95 band to 0.95 leading; 0.90 band to unity; 0.90 band to 0.95 leading | smallest search margin")
        for alpha in (0, 1, 2):
            for beta in (0, 1, 2, 3, 4):
                g = LoadGrid(fd, alpha, beta)
                out = [threshold(fd, g, lo, rr, rng, a.n) for lo in (0.95, 0.90) for rr in ((0, 1), (-1, 1))]
                rows = "; ".join(f"{x[0]:.6f} ({x[1]})" for x in out)
                print(f"{alpha}, {beta} | {rows} | {min(x[2] for x in out):+.1e}", flush=True)
        return
    for alpha in (0, 1, 2):
        g = LoadGrid(fd, alpha)
        name = ("constant power", "constant current", "constant impedance")[alpha]
        fixed = [(np.array([1.0 if on[p] else 0.0 for p in g.ph]), np.ones(55)) for on in PATTERNS]
        for lo in (0.95, 0.90):
            lam7 = Q.bisect(lambda x: Q.margin_patterns(g, x, fixed, lo) >= 0, 1.0, 3.5)[0]
            print(f"{name}, band {lo:.2f}-1.10 pu: seven fixed-ratio patterns pass up to {lam7:.6f}")
            for rrange in ((0, 1), (-1, 1)):
                lamp, pattern, m, check = threshold(fd, g, lo, rrange, rng, a.n)
                print(f"  ratios {'to unity' if rrange == (0, 1) else 'to 0.95 leading'}: 26 patterns pass up to "
                      f"{lamp:.6f}, decided by {pattern}; search margin {m:+.1e}; {check}", flush=True)


if __name__ == "__main__":
    main()
