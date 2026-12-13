"""Outward check on all bus phases of the IEEE European LV radial feeder.

Uses only NumPy and eu_case.py. A real interval is a pair of scaled int64 arrays.
A complex rectangle is a pair of real intervals. See EU_PROOF.md for the proof.
"""
from fractions import Fraction as F
from itertools import product
from math import isqrt
from pathlib import Path
import sys

import numpy as np

from eu_case import EPS, SLOPES, loads, network, require, source

S = 10**9
CAP = F("2.20")
MIXED_CAP = F("1.527")
V = F("1.05")
SCALE = 3000 / (416 * V)**2   # kW, phase-neutral voltage and ohms
MAX = 1100000000
ZERO = (0, 0)
ONE = ((S, S), ZERO)


def up(n, d=S):
    return -((-n)//d)


def outer(x):
    return x.numerator // x.denominator, up(x.numerator, x.denominator)


def bound(x):
    return max(abs(int(np.min(x[0]))), abs(int(np.max(x[1]))))


def add(x, y):
    require(bound(x) + bound(y) < 2**62, "sum overflow")
    return x[0] + y[0], x[1] + y[1]


def neg(x):
    return -x[1], -x[0]


def mul(x, y):
    require(bound(x)*bound(y) < 2**62, "product overflow")
    p = [a*b for a, b in product(x, y)]
    return np.minimum.reduce(p)//S, up(np.maximum.reduce(p))


def apply(a, y):
    # Exact integer matrix times interval vector/matrix. Bound coefficient uncertainty separately.
    require(bound(a) < 2*S and a[0].shape[1] == 55, "matrix shape or range")
    c = (a[0] + a[1])//2
    rad = a[1] - c
    size = int(np.max(np.sum(abs(c) + rad, axis=1)))
    require(size * bound(y) < 2**62, "dot product overflow")
    pos, minus = np.maximum(c, 0), np.minimum(c, 0)
    error = rad @ np.maximum(abs(y[0]), abs(y[1]))
    return ((pos @ y[0] + minus @ y[1] - error)//S,
            up(pos @ y[1] + minus @ y[0] + error))


def plus(x, y):
    return add(x[0], y[0]), add(x[1], y[1])


def negative(x):
    return neg(x[0]), neg(x[1])


def times(x, y, op=mul):
    return (add(op(x[0], y[0]), neg(op(x[1], y[1]))),
            add(op(x[0], y[1]), op(x[1], y[0])))


def scale(x, a):
    return mul(x[0], a), mul(x[1], a)


def take(x, idx):
    return tuple(tuple(t[idx] for t in pair) for pair in x)


def reciprocal(x):
    # 1/conj(x). The real part decreases in a for a > |Im x|.
    (a, b), (c, d) = x
    require(np.all((a >= 7*S//10) & (a <= b) & (b <= 13*S//10)
                   & (c <= d) & (c >= -3*S//10) & (d <= 3*S//10)), "state box")
    den_lo = (a*a)//S
    den_hi = up(b*b + np.maximum(-c, d)**2)
    return ((b*S//den_hi, up(S*S, a)),
            (c*S//np.where(c < 0, den_lo, den_hi), up(d*S, np.where(d > 0, den_lo, den_hi))))


def supplies():
    # Power in VA. The source contribution on the LV side is rho*(1+4i)*(I-J/3).
    root = isqrt(51 * 10**36)
    rho = tuple(F(416**2 * 10**18, 11000*3000*v) for v in (root, root+1))
    tr = tuple(F(416**2, 800000)*p for p in (F("0.004"), F("0.04")))
    return rho, tr


def coefficient(z, diff, slopes, supply):
    # Multi-affine in the independent enclosures of sqrt(3), Q/P and source resistance.
    rho, tr = supply
    root = isqrt(3 * 10**36)
    sin = (F(0),) if diff == 0 else tuple(F(v if diff == 1 else -v, 2*10**18)
                                          for v in (root, root+1))
    cos = F(1) if diff == 0 else F(-1, 2)
    values = []
    for res in rho:
        extra = res * (F(2, 3) if diff == 0 else F(-1, 3))
        r = z[0] + extra + (tr[0] if diff == 0 else 0)
        x = z[1] + 4*extra + (tr[1] if diff == 0 else 0)
        for q, t in product(slopes, sin):
            a, b = r + x*q, x - r*q
            values.append((a*cos - b*t, a*t + b*cos))
    return [[outer(S*SCALE*min(v))[0], outer(S*SCALE*max(v))[1]] for v in zip(*values)]


def build(edges, customers, mixed=False):
    supply = supplies()
    # Cache by last common bus, phase difference and reactive scale.
    n = len(customers)
    buses, phases, profiles = zip(*customers.values())
    ph = np.array(phases)
    ports = 3*(np.array(buses)-1) + ph
    downstream = np.zeros((907, n), dtype=bool)
    downstream[buses, np.arange(n)] = True
    for j in reversed(edges):
        downstream[edges[j][0]] |= downstream[j]
    common = np.ones((907, n), dtype=int)
    paths = {1: (ZERO, ZERO)}
    table = np.zeros((907, 3, 2, 2, 2), dtype=np.int64)
    for j in range(1, 907):
        parent, pos, mutual = edges.get(j, (1, ZERO, ZERO))
        common[j] = np.where(downstream[j], j, common[parent])
        p, m = paths[parent]
        p = tuple(a+b for a, b in zip(p, pos))
        m = tuple(a+b for a, b in zip(m, mutual))
        paths[j] = p, m
        for delta in range(3):
            z = tuple(a+b for a, b in zip(p, m)) if delta == 0 else m
            table[j, delta, 0] = coefficient(z, delta, SLOPES, supply)
            slopes = (F(3, 4),) if mixed else tuple(q/1000 for q in SLOPES)
            table[j, delta, 1] = coefficient(z, delta, slopes, supply)
    delta = (np.arange(906*3)[:, None] - ph) % 3
    cap = MIXED_CAP if mixed else CAP
    caps = np.array([(outer(S*cap*r[566]*(1-EPS))[0], outer(S*cap*r[566]*(1+EPS))[1])
                     for r in profiles], dtype=np.int64)
    for packaged in ([False] if mixed else [False, True]):
        alternate = (ph != 0).astype(int) if packaged else np.zeros(n, dtype=int)
        if mixed:
            require(list(customers)[28] == "LOAD29" and ph[28] == 0, "expected LOAD29 on A")
            alternate[28] = 1
        raw = table[np.repeat(common[1:], 3, axis=0), delta, alternate]
        k = tuple((raw[:, :, i, 0], raw[:, :, i, 1]) for i in range(2))
        a = scale(k, (caps[:, 0], caps[:, 1]))
        yield packaged, k, a, ports, ph, caps[:, 1]


def norm_bound(x):
    return np.maximum(abs(x[0][0]), abs(x[0][1])) + np.maximum(abs(x[1][0]), abs(x[1][1]))


def derivatives(k, a, ports, fractions, outputs):
    # Rows of G index outputs. Columns index a derivative per active kW.
    frac_col = tuple(f[:, None] for f in fractions)
    ka, aa = take(k, ports), take(a, ports)
    k, a = take(k, outputs), take(a, outputs)
    x = (((7*S)//10, (13*S)//10), (-3*S//10, 3*S//10))
    x = tuple(tuple(np.full(55, t, dtype=np.int64) for t in p) for p in x)
    for _ in range(9):
        c = reciprocal(x)
        x = plus(ONE, negative(times(aa, scale(c, fractions), apply)))
    c = reciprocal(x)
    full = plus(ONE, negative(times(a, scale(c, fractions), apply)))
    factor = take(times(c, c), (slice(None), None))
    direct = negative(times(ka, c))
    g = tuple(tuple(np.full((55, 55), t, dtype=np.int64) for t in (-S//50, S//50))
              for _ in range(2))
    for _ in range(9):
        y = scale(times(factor, (g[0], neg(g[1]))), frac_col)
        g = plus(direct, times(aa, y, apply))
    y = scale(times(factor, (g[0], neg(g[1]))), frac_col)
    g = plus(negative(times(k, c)), times(a, y, apply))
    r, i = take(full, (slice(None), None))
    return add(mul(r, g[0]), mul(i, g[1])), full


def global_bounds(k, a, ports):
    # In max complex modulus, radius 0.3, q <= 3/7, |dx/d(kW)| <= 0.02.
    require(max(bound(t) for t in (*k, *a)) < S, "coefficient overflow")
    row = int(norm_bound(a).sum(axis=1).max())
    require(row <= S//5 and norm_bound(k).max() <= 6*S//1000, "contraction bounds")
    free = (np.zeros(55, dtype=np.int64), np.full(55, S, dtype=np.int64))
    slopes, full = derivatives(k, a, ports, free, slice(None))
    print("row sum <=", row/S)
    return slopes, full


def signs(k, a, ports, ph, caps):
    (lo, hi), _ = global_bounds(k, a, ports)
    same = (np.arange(len(lo))[:, None] % 3 == ph)
    margin = np.where(same, -hi, lo)
    # Bound any improvement over the nominal phase corner by integrating only
    # the adverse part of each signed derivative along a coordinate path.
    deficit = np.maximum(-margin, 0)
    require(int(deficit.max()) * sum(map(int, caps)) < 2**62, "deficit overflow")
    error = up(deficit @ caps)
    print("unresolved signs", np.count_nonzero(margin <= 0),
          "of", margin.size, "on", np.count_nonzero(np.min(margin, axis=1) <= 0), "rows")
    # Include the 2*1.05^2 factor and express the squared voltage error in units of S^-2.
    require(int(error.max()) < S, "squared margin overflow")
    return margin, up(441*error, 200)*S


def trial(aa, fractions):
    # Floating point only proposes a center. No tolerance-based acceptance.
    b = ((aa[0][0]+aa[0][1]) + 1j*(aa[1][0]+aa[1][1]))/(2*S)
    f = sum(fractions)/(2*S)
    x = np.ones(55, complex)
    for _ in range(15):
        x = 1 - b @ (f/x.conj())
    require(np.all(np.abs(x-1) < 1), "invalid trial")
    re = np.rint(S*x.real).astype(np.int64)
    im = np.rint(S*x.imag).astype(np.int64)
    require(np.all(abs(re-S)+abs(im) <= 3*S//10), "center outside contraction ball")
    return re, im


def enclosure(a, ports, fraction):
    re, im = trial(take(a, ports), fraction)
    # Exact point reciprocals using unbounded Python integers.
    ri = [(int(r), int(i)) for r, i in zip(re, im)]
    c = tuple(tuple(np.array(end, dtype=np.int64) for end in zip(*[
              outer(F(S*S*z[k], z[0]**2 + z[1]**2)) for z in ri])) for k in (0, 1))
    fx = plus(ONE, negative(times(a, scale(c, fraction), apply)))
    residual = plus(take(fx, ports), ((-re, -re), (-im, -im)))
    # q/(1-q) = 3/4 propagates the loaded-port residual to every output.
    error = up(3*int(norm_bound(residual).max()), 4)
    mids = [(l+h)//2 for l, h in fx]
    radius = sum(h-m for (_, h), m in zip(fx, mids)) + error
    mag = np.array([isqrt(int(r)**2 + int(i)**2) for r, i in zip(*mids)], dtype=np.int64)
    require(np.all(mag > radius) and np.all(mag+radius <= 2*S), "voltage enclosure too wide")
    return ((mag-radius)*V.numerator//V.denominator, up((mag+radius+1)*V.numerator, V.denominator))


def label(j):
    return str(j//3+1) + "ABC"[j%3]


def voltage(a, ports, ph, error, multiple, floor, full=False):
    m = outer(F(multiple)*S/CAP)
    require(0 <= m[0] <= m[1] <= S, "outside proof")

    def evaluate(mask):
        return enclosure(a, ports, tuple(v*mask for v in m))

    if full:
        l, h = evaluate(np.ones(55, dtype=bool))
        low, high = (int(l.min()), int(h.min())), (int(l.max()), int(h.max()))
        imin, imax = l.argmin(), h.argmax()
    else:
        # For each row, start the lower bound at the own-phase corner and the
        # upper bound at its complementary corner. All these corners are feasible inputs.
        vmin = np.empty((2, 2718), dtype=np.int64)
        vmax = np.empty_like(vmin)
        for p in range(3):
            vmin[:, p::3] = np.stack(evaluate(ph == p))[:, p::3]
            vmax[:, p::3] = np.stack(evaluate(ph != p))[:, p::3]
        lower = [isqrt(int(x)**2 - int(e)) for x, e in zip(vmin[0], error)]
        upper = [isqrt(int(x)**2 + int(e)) + 1 for x, e in zip(vmax[1], error)]
        low, high = (min(lower), int(vmin[1].min())), (int(vmax[0].max()), max(upper))
        imin, imax = vmin[1].argmin(), vmax[0].argmax()
    print(multiple, "full" if full else "independent",
          "min", [v/S for v in low], "witness", label(imin),
          "max", [v/S for v in high], "witness", label(imax))
    if full:
        require(low[0] >= floor and high[1] <= MAX, "full dispatch should pass")
        return
    failures = [(i, False) for i, v in enumerate(lower) if v < floor]
    failures += [(i, True) for i, v in enumerate(upper) if v > MAX]
    witnesses = [(int(i), False) for i in np.flatnonzero(vmin[1] < floor)]
    witnesses += [(int(i), True) for i in np.flatnonzero(vmax[0] > MAX)]
    return failures, witnesses


def boundary(k, a, ports, ph, margin, left, right, critical):
    # The sign test has already fixed some coordinates at their minimizing
    # or maximizing endpoints. Rebound the rest on the resulting face only.
    for i, upper in critical:
        active = (ph != i%3) if upper else (ph == i%3)
        uncertain = margin[i] <= 0
        require(np.all(margin[i, active] > 0), "need monotonicity along the adverse ray")
        if np.any(uncertain):
            lo = outer(F(left)*S/CAP)[0] * (active & ~uncertain)
            hi = outer(F(right)*S/CAP)[1] * (active | uncertain)
            (d, e), _ = derivatives(k, a, ports, (lo, hi), [i])
            # All unresolved coordinates in these cases should be idle at the extremum.
            final = (-e if upper else d)[0, uncertain]
            require(np.all(final > 0), f"unresolved face at {label(i)}: {final}")
            print("restricted face", label(i), "customer IDs", np.flatnonzero(uncertain)+1,
                  "signed lower", final.min()/S)
    print("Possible binding rows at upper endpoint", [label(i) for i, _ in critical])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 eu_box.py European_LV_Test_Feeder_v2.zip")
    with source(Path(sys.argv[1])) as z:
        edges, customers = network(z), loads(z)
    for packaged, k, a, ports, ph, caps in build(edges, customers):
        print("Packaged B/C scaling" if packaged else "IEEE power factor")
        margin, error = signs(k, a, ports, ph, caps)
        for floor, test, left, right in (
                (950000000, "1.60", "1.6277" if packaged else "1.5266", "1.6281" if packaged else "1.5269"),
                (900000000, "2.00", "1.9564" if packaged else "2.1800", "1.9568" if packaged else "2.1810")):
            def evaluate(multiple):
                return voltage(a, ports, ph, error, multiple, floor)
            require(not evaluate(left)[0], "lower endpoint not certified")
            critical, witnesses = evaluate(right)
            require(critical and critical == witnesses, "uncertain upper endpoint")
            boundary(k, a, ports, ph, margin, left, right, critical)
            voltage(a, ports, ph, error, test, floor, True)
            failures, witnesses = evaluate(test)
            expect_pass = packaged == (floor == 950000000)
            require(not failures if expect_pass else bool(witnesses), "stress result changed")
