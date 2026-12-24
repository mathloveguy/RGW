#!/usr/bin/env python3
"""Certified range of the R5 worst-case pattern (UNEQUAL.md) by branch and bound.

Dependencies: Python 3.9 or later, standard library only.  Deterministic,
single-threaded, a few MB of memory.

    python3 projects/grid-envelopes/unequal_bnb.py

Model (UNEQUAL.md): u = (1, w^2, w), w = exp(2 pi i/3), relative phase
resistances d, neutral 1, powers t (positive = export), and
    h_i = t_i / conj(z_i),   z_i = u_i + d_i h_i + sum(h),   W = sum(u_i d_i h_i),
negative sequence N = 230 |W| / 3 volts.  |t_i| <= p <= q = 0.0141.

Arithmetic: every real quantity is an interval [lo, hi] / 2^64 with Python
integers; each multiplication, division and square root rounds outward.  No
floating point enters a check (floats only choose which side to bisect, print
numbers and run the final sanity test).

Checks, all for resistances inside [0.7, 1.3], that is spread eps <= 0.30:
  S0 the ball |z - u| <= 0.07 contains exactly one solution, and every
     solution above the 200 V floor.
  S1 |W|^2 is strictly convex in each single power.  So the powers may be
     taken at +-p.  Cyclic symmetry reduces this to the first phase.
  S2 at powers +-p with mixed signs, |W|^2 is strictly convex along every
     transfer of resistance between two phases.  So with a fixed mean the
     resistances may be taken as a permutation of (1-eps, 1, 1+eps).
  S3 equal signs always give a smaller |W| than mixed signs.
  S4 independent resistances: with mixed signs |W|^2 increases in every d_i.
  S5 fixed mean: with a single export, |W| is largest when that export sits
     on the largest resistance.  Both competitors tie at eps = 0, so the
     difference is shown to increase in eps.
  S6 sign of G = Re(conj(E0) E1), where |W|^2 (one export, two imports) minus
     |W|^2 (all signs flipped) equals 4 p^3 G.
"""
import cmath
import random
import sys
import time
from fractions import Fraction as F
from math import isqrt

S = 64
ONE = 1 << S
Q = F(141, 10000)
P850 = F(2, 5) * 850 / F(230) ** 2       # 850 W, 0.40 ohm, 230 V
LO, HI = F(7, 10), F(13, 10)
RAD = F(7, 100)


# ---- real intervals: pairs of integers scaled by 2^S -----------------------
def fl(x):
    return (x.numerator << S) // x.denominator


def iv(a, b=None):
    a = F(a)
    b = a if b is None else F(b)
    return (fl(a), -fl(-b))


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def sub(a, b):
    return (a[0] - b[1], a[1] - b[0])


def neg(a):
    return (-a[1], -a[0])


def mul(a, b):
    c = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
    return (min(c) >> S, -((-max(c)) >> S))


def sqr(a):
    lo, hi = a
    m = max(-lo, hi)
    n = 0 if lo <= 0 <= hi else min(abs(lo), abs(hi))
    return ((n * n) >> S, -((-m * m) >> S))


def inv(a):
    assert a[0] > 0
    return ((ONE * ONE) // a[1], -((-ONE * ONE) // a[0]))


def dbl(a):
    return (2 * a[0], 2 * a[1])


ZERO = (0, 0)
_r3 = isqrt(3 * ONE * ONE)
HALF3 = (_r3 // 2, _r3 // 2 + 1)          # sqrt(3)/2


# ---- complex intervals: (real part, imaginary part) ------------------------
def cadd(a, b):
    return (add(a[0], b[0]), add(a[1], b[1]))


def csub(a, b):
    return (sub(a[0], b[0]), sub(a[1], b[1]))


def cmul(a, b):
    return (sub(mul(a[0], b[0]), mul(a[1], b[1])),
            add(mul(a[0], b[1]), mul(a[1], b[0])))


def cscale(r, a):
    return (mul(r, a[0]), mul(r, a[1]))


def conj(a):
    return (a[0], neg(a[1]))


def cneg(a):
    return (neg(a[0]), neg(a[1]))


def csq(a):
    return (sub(sqr(a[0]), sqr(a[1])), dbl(mul(a[0], a[1])))


def norm2(a):
    return add(sqr(a[0]), sqr(a[1]))


def redot(a, b):
    """Re(conj(a) b)."""
    return add(mul(a[0], b[0]), mul(a[1], b[1]))


def csum(v):
    return (( sum(x[0][0] for x in v), sum(x[0][1] for x in v)),
            ( sum(x[1][0] for x in v), sum(x[1][1] for x in v)))


def absup(a):
    """Upper bound of |a|, scaled integer."""
    return isqrt(sum(max(-c[0], c[1]) ** 2 for c in a)) + 1


def meet(a, b):
    r = tuple((max(x[0], y[0]), min(x[1], y[1])) for x, y in zip(a, b))
    assert r[0][0] <= r[0][1] and r[1][0] <= r[1][1]
    return r


CZERO = (ZERO, ZERO)
HALFI = iv(F(1, 2))
U = ((iv(1), ZERO), (neg(HALFI), neg(HALF3)), (neg(HALFI), HALF3))
R3 = range(3)


# ---- fixed point and linear sensitivities ----------------------------------
def solve(t, d):
    """Enclose z, 1/conj(z) for every t, d in the box (solution in the ball)."""
    r = iv(-RAD, RAD)
    ball = [(add(u[0], r), add(u[1], r)) for u in U]
    z = ball
    for _ in range(40):
        g = []
        for i in R3:
            n = inv(norm2(z[i]))
            g.append((mul(z[i][0], n), mul(z[i][1], n)))      # 1/conj(z)
        h = [cscale(t[i], g[i]) for i in R3]
        tot = csum(h)
        new = [meet(z[i], cadd(cadd(U[i], cscale(d[i], h[i])), tot)) for i in R3]
        shrink = max((z[i][k][1] - z[i][k][0]) - (new[i][k][1] - new[i][k][0])
                     for i in R3 for k in (0, 1))
        width = max(z[i][k][1] - z[i][k][0] for i in R3 for k in (0, 1))
        z = new
        if shrink * 50 <= width:
            break
    g = []
    for i in R3:
        n = inv(norm2(z[i]))
        g.append((mul(z[i][0], n), mul(z[i][1], n)))
    return z, g


def applyA(d, x):
    tot = csum(x)
    return [cadd(cscale(d[i], x[i]), tot) for i in R3]


def linear(r, T, d):
    """Enclose the solution of x = r - T conj(A x)."""
    tau = max(absup(T[i]) for i in R3)
    row = max(d[i][1] for i in R3) + 3 * ONE
    den = ONE - (-((-tau * row) >> S))
    assert den > 0
    bound = max(absup(r[i]) for i in R3) * ONE // den + 1
    x = [((-bound, bound), (-bound, bound)) for _ in R3]
    for _ in range(12):
        y = applyA(d, x)
        x = [meet(x[i], csub(r[i], cmul(T[i], conj(y[i])))) for i in R3]
    return x


def udot(d, x):
    return csum([cmul(U[i], cscale(d[i], x[i])) for i in R3])


# ---- S1: curvature in the first power --------------------------------------
def power_curvature(box):
    t, d = box[:3], box[3:]
    z, g = solve(t, d)
    g2 = [csq(x) for x in g]
    T = [cscale(t[i], g2[i]) for i in R3]
    h1 = linear([g[0], CZERO, CZERO], T, d)
    y = [conj(x) for x in applyA(d, h1)]                     # conj(z')
    r = [cscale(dbl(t[i]), cmul(csq(y[i]), cmul(g2[i], g[i]))) for i in R3]
    r[0] = csub(r[0], cscale(iv(2), cmul(y[0], g2[0])))
    h2 = linear(r, T, d)
    w = udot(d, [cscale(t[i], g[i]) for i in R3])
    return add(norm2(udot(d, h1)), redot(w, udot(d, h2)))


# ---- S2-S5: powers p sigma, H = W/p, derivatives along d' = e --------------
def path(p, d, sig, e, second=False):
    """H, H' and (optionally) H'' along the resistance direction e."""
    z, g = solve([p if s > 0 else neg(p) for s in sig], d)
    f = [x if s > 0 else cneg(x) for s, x in zip(sig, g)]
    if e is None:
        return udot(d, f)
    g2 = [csq(x) for x in g]
    T = [cscale(p if s > 0 else neg(p), x) for s, x in zip(sig, g2)]
    ef = [cscale(iv(k), x) for k, x in zip(e, f)]
    f1 = linear([cneg(cmul(T[i], conj(ef[i]))) for i in R3], T, d)
    H = udot(d, f)
    H1 = cadd(csum([cmul(U[i], ef[i]) for i in R3]), udot(d, f1))
    if not second:
        return H, H1
    yz = [conj(cadd(a, b)) for a, b in zip(ef, applyA(d, f1))]   # conj(z')/p
    ef1 = [cscale(iv(2 * k), x) for k, x in zip(e, f1)]
    p2 = sqr(p)
    r = []
    for i in R3:
        a = cscale(dbl(p2), cmul(csq(yz[i]), cmul(g2[i], g[i])))
        r.append(csub(a if sig[i] > 0 else cneg(a), cmul(T[i], conj(ef1[i]))))
    f2 = linear(r, T, d)
    return H, H1, cadd(csum([cmul(U[i], ef1[i]) for i in R3]), udot(d, f2))


def transfer_curvature(sig, e):
    def f(box):
        H, H1, H2 = path(box[0], box[1:], sig, e, True)
        return add(norm2(H1), redot(H, H2))
    return f


def slope(sig, e):
    def f(box):
        return redot(*path(box[0], box[1:], sig, e))
    return f


def levels(v, eps):
    return [add(iv(1), mul(iv(k), eps)) for k in v]


# ---- S6: export pattern against its mirror image ---------------------------
def mirror(p, d):
    """G = Re(conj(E0) E1), single opposite sign on the first phase."""
    sig = (1, -1, -1)
    _, gp = solve([p, neg(p), neg(p)], d)
    _, gm = solve([neg(p), p, p], d)
    fp = [x if s > 0 else cneg(x) for s, x in zip(sig, gp)]
    fm = [x if s > 0 else cneg(x) for s, x in zip(sig, gm)]
    M = [cscale(HALFI, cadd(a, b)) for a, b in zip(fp, fm)]
    AM = applyA(d, M)
    K = []
    for i in R3:
        k = cmul(conj(AM[i]), cmul(gp[i], gm[i]))
        K.append(cneg(k) if sig[i] > 0 else k)
    return redot(udot(d, M), udot(d, K))


# ---- branch and bound ------------------------------------------------------
def cover(f, box, sign=1, weights=None, limit=400000):
    """Prove sign*f > 0 on a box of Fractions; return number of boxes used."""
    weights = weights or [1] * len(box)
    stack, count = [box], 0
    while stack:
        b = stack.pop()
        count += 1
        if count > limit:
            return None
        v = f([iv(*c) for c in b])
        if (v[0] > 0) if sign > 0 else (v[1] < 0):
            continue
        if (v[1] <= 0) if sign > 0 else (v[0] >= 0):
            return None                                       # disproved
        k = max(range(len(b)), key=lambda i: float(b[i][1] - b[i][0]) * weights[i])
        a, c = b[k]
        mid = (a + c) / 2
        stack.append(b[:k] + [(mid, c)] + b[k + 1:])
        stack.append(b[:k] + [(a, mid)] + b[k + 1:])
    return count


FAILED = []


def report(name, ok, note=""):
    print(f"  {'PASS' if ok else 'FAIL'}  {name}{'  [' + note + ']' if note else ''}", flush=True)
    if not ok:
        FAILED.append(name)


def cert(name, *args, **kw):
    t0 = time.time()
    n = cover(*args, **kw)
    report(name, n is not None, f"{n} boxes, {time.time() - t0:.1f} s")


def float_solution(t, d):
    om = cmath.exp(2j * cmath.pi / 3)
    u = (1, om**2, om)
    z = list(u)
    for _ in range(100):
        h = [t[i] / z[i].conjugate() for i in R3]
        z = [u[i] + d[i] * h[i] + sum(h) for i in R3]
    return sum(u[i] * d[i] * t[i] / z[i].conjugate() for i in R3)


def main():
    start = time.time()
    P = (F(0), Q)
    D = (LO, HI)
    EPS = (F(0), F(3, 10))
    X = (1, -1, -1)                       # one export (first phase), two imports
    IM = (-1, 1, 1)                       # one import, two exports
    W4 = [20, 1, 1, 1]

    print("S0 branch (exact fractions)")
    c = 3 + HI
    m = 1 - RAD
    report("self-map: c q/(1-rad) < rad", c * Q / m < RAD)
    report("contraction: c q/(1-rad)^2 < 1", c * Q / m**2 < 1)
    report("all roots above 200 V are inside: 1.15 c q < rad", F(230, 200) * c * Q < RAD)

    print("S1 convex in each power: t in [-q,q]^3, d in [0.7,1.3]^3")
    cert("|W'|^2 + Re(conj(W) W'') > 0", power_curvature,
         [(-Q, Q)] * 3 + [D] * 3, weights=[20] * 3 + [1] * 3)

    print("S2 convex along resistance transfers: p in [0,q], d in [0.7,1.3]^3")
    for sig in (X, IM):
        for e in ((1, -1, 0), (1, 0, -1), (0, 1, -1)):
            cert(f"signs {sig}, direction {e}", transfer_curvature(sig, e),
                 [P] + [D] * 3, weights=W4)

    print("S3 equal signs lose: |H| < 1.5 for equal signs, > 1.5 for the export pattern")
    c94 = iv(F(9, 4))
    for sig in ((1, 1, 1), (-1, -1, -1)):
        cert(f"signs {sig}, any d", lambda b, s=sig: sub(c94, norm2(path(b[0], b[1:], s, None))),
             [P] + [D] * 3, weights=W4)
    cert("export on 1+eps, others 1-eps and 1",
         lambda b: sub(norm2(path(b[0], levels((1, -1, 0), b[1]), X, None)), c94),
         [P, EPS], weights=[20, 1])
    cert("export pattern, all at 1+eps",
         lambda b: sub(norm2(path(b[0], levels((1, 1, 1), b[1]), X, None)), c94),
         [P, EPS], weights=[20, 1])

    print("S4 independent resistances: |H|^2 increases in every d_i")
    for sig in (X, IM):
        for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
            cert(f"signs {sig}, direction {e}", slope(sig, e), [P] + [D] * 3, weights=W4)

    print("S5 fixed mean, one export: largest resistance beats middle and smallest")
    for v in ((0, 1, -1), (-1, 1, 0)):
        def diff(b, v=v):
            top = redot(*path(b[0], levels((1, -1, 0), b[1]), X, (1, -1, 0)))
            alt = redot(*path(b[0], levels(v, b[1]), X, v))
            return sub(top, alt)
        cert(f"d/d eps of the lead over single phase at 1{v[0]:+d}*eps", diff,
             [P, EPS], weights=[20, 1])

    print("S6 export pattern against its mirror image, G > 0 means export wins")
    def G(v):
        return lambda b: mirror(b[0], levels(v, b[1]))
    cert("independent, all at 1+eps, eps in [0,0.30], p in [0,q]", G((1, 1, 1)),
         [P, EPS], weights=[20, 1])
    cert("single phase on the middle resistance, same range", G((0, 1, -1)),
         [P, EPS], weights=[20, 1])
    cert("single phase on the smallest resistance, same range", G((-1, 1, 0)),
         [P, EPS], weights=[20, 1])
    top = G((1, -1, 0))
    cert("largest resistance, eps in [0,0.2825], p in [0,q]: export wins", top,
         [P, (F(0), F(2825, 10000))], weights=[1, 1])
    cert("largest resistance, eps in [0.287,0.30], p in [0,q]: import wins", top,
         [P, (F(287, 1000), F(3, 10))], sign=-1, weights=[1, 1])
    for name, p in (("p = q", Q), ("850 W, 0.40 ohm, 230 V", P850)):
        lo, hi = F(28, 100), F(29, 100)
        while hi - lo > F(1, 10**9):      # locate the crossing on a 1e-9 grid
            mid = F(round((lo + hi) / 2 * 10**10), 10**10)
            v = top([iv(p), iv(mid)])
            if v[0] > 0:
                lo = mid
            elif v[1] < 0:
                hi = mid
            else:
                break
        a, b = F(int(lo * 10**7), 10**7), F(int(hi * 10**7) + 1, 10**7)
        cert(f"{name}: export wins for eps in [0,{float(a):.7f}]", top, [(p, p), (F(0), a)])
        cert(f"{name}: import wins for eps in [{float(b):.7f},0.30]", top,
             [(p, p), (b, F(3, 10))], sign=-1)

    print("Sanity test in floating point (not part of the certificate)")
    rng = random.Random(1)
    bad = 0
    for _ in range(300):
        t = [F(rng.randint(-141, 141), 10000) for _ in R3]
        d = [F(rng.randint(700, 1300), 1000) for _ in R3]
        _, g = solve([iv(x) for x in t], [iv(x) for x in d])
        w = udot([iv(x) for x in d], [cscale(iv(x), y) for x, y in zip(t, g)])
        v = float_solution([float(x) for x in t], [float(x) for x in d])
        for part, x in zip(w, (v.real, v.imag)):
            bad += not (part[0] / ONE - 1e-13 <= x <= part[1] / ONE + 1e-13)
    report("300 random fixed points lie in their enclosures", bad == 0)

    print(f"\n{'ALL CHECKS PASS' if not FAILED else 'FAILED: ' + '; '.join(FAILED)}"
          f"  ({time.time() - start:.0f} s)")
    if not FAILED:
        print("Independent resistances, eps <= 0.30, every p <= q: the worst case is one export\n"
              "and two imports with all three resistances at 1+eps.\n"
              "Fixed mean, every p <= q: one export on the largest resistance and two imports\n"
              "for eps <= 0.2825; one import on the largest and two exports for\n"
              "0.287 <= eps <= 0.30.  The switch is bracketed above at two powers.")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
