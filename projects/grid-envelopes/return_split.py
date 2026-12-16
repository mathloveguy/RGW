#!/usr/bin/env python3
"""RETURN_SPLIT checker: corner reduction for any phase impedance matrix with the return coupling split off.

Standard library only. Part A tests the bounds of Theorem A' against the solved model in floating point.
Part B certifies Theorem A' and two-sided limits with rational interval arithmetic for three heavy-return
lines and their transposed equivalents at 220, 230 and 240 V, with the binding phase sets; Part B2 certifies
two lines where a single phase binds although a pair has the larger first-order sensitivity.
Part C repeats the exact Theorem A' check and the two-sided limits on every heavy-return line of the grid.
With --grid [checkpoint] it runs the same exact check on all 28,320 lines (about 45 min, resumable).
See RETURN_SPLIT.md.
"""
import cmath
import itertools
import math
import random
import sys
import time
from fractions import Fraction as F

T0 = time.time()
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ((": " + detail) if detail else ""))


# ---------------------------------------------------------------- lines (as in return_xr.py)
IEC = {
    'Cu': {16: 1.15, 25: 0.727, 35: 0.524, 50: 0.387, 70: 0.268, 95: 0.193, 120: 0.153,
           150: 0.124, 185: 0.0991, 240: 0.0754, 300: 0.0601, 400: 0.047},
    'Al': {16: 1.91, 25: 1.20, 35: 0.868, 50: 0.641, 70: 0.443, 95: 0.320, 120: 0.253,
           150: 0.206, 185: 0.164, 240: 0.125, 300: 0.100, 400: 0.0778},
}


def carson_consts(f, rho_e):
    return 4 * math.pi * f * 1e-4, math.pi ** 2 * f * 1e-4, 658.5 * math.sqrt(rho_e / f)


def radius(A):
    return math.sqrt(A / (0.9 * math.pi)) * 1e-3


def gmr(A):
    return 0.7788 * radius(A)


def primitive4(pos, gm, r, f, rho_e):
    """4x4 primitive impedance matrix (ohm/km), modified Carson equations, untransposed."""
    X0, Re, De = carson_consts(f, rho_e)
    return [[(r[i] + Re + 1j * X0 * math.log(De / gm[i])) if i == j
             else (Re + 1j * X0 * math.log(De / math.dist(pos[i], pos[j]))) for j in range(4)] for i in range(4)]


def phase_matrix(Z, earthed):
    """3x3 phase-to-neutral matrix Z' with V_i = s u_i + sum_j Z'_ij I_j (I export positive)."""
    if earthed:   # neutral at earth potential along the line (Kron reduction)
        return [[Z[i][j] - Z[i][3] * Z[3][j] / Z[3][3] for j in range(3)] for i in range(3)]
    # neutral earthed at the source only: I_n = -sum I, voltage measured phase to neutral
    return [[Z[i][j] - Z[i][3] - Z[3][j] + Z[3][3] for j in range(3)] for i in range(3)]


def transposed(Zp):
    d = sum(Zp[i][i] for i in range(3)) / 3
    o = sum(Zp[i][j] for i in range(3) for j in range(3) if i != j) / 6
    return d, o, d - o


configs = []
for metal in ("Al", "Cu"):
    for Ap in (35, 50, 70, 95, 120, 150, 185, 240, 300):
        for frac in (1.0, 0.5, 0.25):
            An = min(IEC[metal], key=lambda A: abs(A - frac * Ap))
            for ins in (0.001, 0.002):
                configs.append(("cable", metal, Ap, An, None, ins))
for Ap in (25, 35, 50, 70, 95, 120, 150):
    for An in sorted({Ap, min(IEC['Al'], key=lambda A: abs(A - Ap / 2))}):
        for ins in (0.0013, 0.0018):
            configs.append(("abc", "Al", Ap, An, None, ins))
for metal in ("Al", "Cu"):
    for Ap in (25, 35, 50, 70, 95, 120, 150):
        for frac in (1.0, 0.5):
            An = min(IEC[metal], key=lambda A: abs(A - frac * Ap))
            for s in (0.2, 0.3, 0.4, 0.6):
                configs.append(("rack", metal, Ap, An, s, None))
                configs.append(("square", metal, Ap, An, s, None))


def placements(kind, Ap, An, s, ins):
    """Conductor positions (three phases then neutral), every assignment of the phases."""
    if kind in ("cable", "abc"):     # four touching round cores at the corners of a square
        rp, rn = radius(Ap) + ins, radius(An) + ins
        d = rp + max(rp, rn)
        pts = [(0, 0), (d, 0), (d, d), (0, d)]
        bases = [(pts[:3], pts[3])]
    elif kind == "rack":             # four conductors in a line, neutral at an end or second
        pts = [(0, i * s) for i in range(4)]
        bases = [([pts[i] for i in range(4) if i != npos], pts[npos]) for npos in (0, 1)]
    else:                            # square open-wire layout
        pts = [(0, 0), (s, 0), (s, s), (0, s)]
        bases = [(pts[:3], pts[3])]
    for ph, nn in bases:
        for perm in itertools.permutations(range(3)):
            yield [ph[i] for i in perm] + [nn], perm


def line(kind, metal, Ap, An, s, ins, perm, f, earthed, rho_e, npos_index=0):
    pl = list(placements(kind, Ap, An, s, ins))
    pos = [p for p, pr in pl if pr == perm][npos_index]
    gm = [gmr(Ap)] * 3 + [gmr(An)]
    r = [IEC[metal][Ap]] * 3 + [IEC[metal][An]]
    return phase_matrix(primitive4(pos, gm, r, f, rho_e), earthed)


# ---------------------------------------------------------------- the model in hat units (as in untransposed.py)
om = cmath.exp(2j * math.pi / 3)
U = [1, om ** 2, om]
SETS = [S for n in (1, 2, 3) for S in itertools.combinations(range(3), n)]
K = 3 / 230
Q0 = 0.0145


def normalise(Zp):
    """Zhat = Z'/|a_eq| and its transposed equivalent, a_eq = mean diagonal - mean off-diagonal."""
    d, o, a = transposed(Zp)
    Zh = [[Zp[i][j] / abs(a) for j in range(3)] for i in range(3)]
    Zt = [[(d if i == j else o) / abs(a) for j in range(3)] for i in range(3)]
    return Zh, Zt, a, o


def solve(Zh, tau):
    """z = u + Zhat (tau / conj z): the root near u (plain fixed point, a contraction here)."""
    z = list(U)
    for _ in range(2000):
        p = [tau[j] / z[j].conjugate() for j in range(3)]
        zn = [U[i] + Zh[i][0] * p[0] + Zh[i][1] * p[1] + Zh[i][2] * p[2] for i in range(3)]
        if max(abs(zn[i] - z[i]) for i in range(3)) < 1e-15:
            return zn
        z = zn
    raise RuntimeError("no convergence")


def wval(Zh, tau):
    z = solve(Zh, tau)
    return sum(U[i] * z[i] for i in range(3))


def ray_limit(Zh, S, sgn, k, hi=0.03):
    lo = 0.0
    for _ in range(42):
        m = (lo + hi) / 2
        if abs(wval(Zh, [sgn * m if i in S else 0 for i in range(3)])) < k:
            lo = m
        else:
            hi = m
    return lo




# ---------------------------------------------------------------- the grid of UNTRANSPOSED
rows = []
for (kind, metal, Ap, An, s, ins) in configs:
    for pos, perm in placements(kind, Ap, An, s, ins):
        gm = [gmr(Ap)] * 3 + [gmr(An)]
        r = [IEC[metal][Ap]] * 3 + [IEC[metal][An]]
        for f in (50, 60):
            for earthed in (False, True):
                for rho_e in ((10, 100, 1000, 10000) if earthed else (100,)):
                    Zh, Zt, a, o = normalise(phase_matrix(primitive4(pos, gm, r, f, rho_e), earthed))
                    rows.append(dict(kind=kind, metal=metal, Ap=Ap, An=An, f=f, earthed=earthed, rho_e=rho_e,
                                     perm=perm, g=abs(o / a), Zh=Zh, Zt=Zt))


# ---------------------------------------------------------------- rational interval arithmetic (as in untransposed_corners.py)
DI = 10 ** 30


def rd(x):
    return F((x.numerator * DI) // x.denominator, DI)


def ru(x):
    return F(-((-x.numerator * DI) // x.denominator), DI)


class I:
    def __init__(s, lo, hi=None):
        s.lo = lo
        s.hi = lo if hi is None else hi

    def __add__(a, b):
        b = b if isinstance(b, I) else I(F(b))
        return I(rd(a.lo + b.lo), ru(a.hi + b.hi))

    __radd__ = __add__

    def __neg__(a):
        return I(-a.hi, -a.lo)

    def __sub__(a, b):
        b = b if isinstance(b, I) else I(F(b))
        return a + (-b)

    def __mul__(a, b):
        b = b if isinstance(b, I) else I(F(b))
        ps = [a.lo * b.lo, a.lo * b.hi, a.hi * b.lo, a.hi * b.hi]
        return I(rd(min(ps)), ru(max(ps)))

    __rmul__ = __mul__

    def inv(a):
        assert a.lo > 0 or a.hi < 0
        return I(rd(1 / a.hi), ru(1 / a.lo))

    def sq(a):
        if a.lo >= 0:
            return I(rd(a.lo * a.lo), ru(a.hi * a.hi))
        if a.hi <= 0:
            return I(rd(a.hi * a.hi), ru(a.lo * a.lo))
        return I(F(0), ru(max(a.lo * a.lo, a.hi * a.hi)))

    def within(a, b):
        return b.lo <= a.lo and a.hi <= b.hi

    def hull(a, b):
        return I(min(a.lo, b.lo), max(a.hi, b.hi))


class CI:
    def __init__(s, re, im):
        s.re = re
        s.im = im

    def __add__(a, b):
        return CI(a.re + b.re, a.im + b.im)

    def __sub__(a, b):
        return CI(a.re - b.re, a.im - b.im)

    def __mul__(a, b):
        if not isinstance(b, CI):
            return CI(a.re * b, a.im * b)
        return CI(a.re * b.re - a.im * b.im, a.re * b.im + a.im * b.re)

    def conj(a):
        return CI(a.re, -a.im)

    def abs2(a):
        return a.re.sq() + a.im.sq()

    def inv(a):
        n = a.abs2().inv()
        return CI(a.re * n, (-a.im) * n)

    def within(a, b):
        return a.re.within(b.re) and a.im.within(b.im)


S3 = I(F(1732050807568877293527446341505, DI), F(1732050807568877293527446341506, DI))
assert S3.lo ** 2 < 3 < S3.hi ** 2
OM = CI(I(F(-1, 2)), S3 * F(1, 2))
UI = [CI(I(F(1)), I(F(0))), OM.conj(), OM]
ZERO = CI(I(F(0)), I(F(0)))


def rat(x):
    return F(round(x * 10 ** 6), 10 ** 6)


def rational_matrix(Zh):
    """Zhat rounded to six decimals, kept exactly symmetric."""
    R = [[None] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(i, 3):
            R[i][j] = R[j][i] = (rat(Zh[i][j].real), rat(Zh[i][j].imag))
    return R


def as_float(R):
    return [[complex(float(x), float(y)) for (x, y) in row] for row in R]


def as_ci(R):
    return [[CI(I(x), I(y)) for (x, y) in row] for row in R]


def transposed_rational(R):
    d = (sum(R[i][i][0] for i in range(3)) / 3, sum(R[i][i][1] for i in range(3)) / 3)
    o = (sum(R[i][j][0] for i in range(3) for j in range(3) if i != j) / 6,
         sum(R[i][j][1] for i in range(3) for j in range(3) if i != j) / 6)
    return [[d if i == j else o for j in range(3)] for i in range(3)], d, o


def abs_upper(x, y):
    """Rational upper bound on |x + iy|."""
    v = F(math.sqrt(float(x * x + y * y))) * (1 + F(1, 10 ** 9)) + F(1, 10 ** 15)
    assert v * v >= x * x + y * y
    return v


def PhiI(X, Z, T):
    p = [x.conj().inv() for x in X]
    out = []
    for i in range(3):
        acc = UI[i]
        for j in range(3):
            acc = acc + (Z[i][j] * p[j]) * T[j]
        out.append(acc)
    return out


def box_around(zs, rad):
    """Rectangular complex box containing the float points zs (one list per phase), widened by rad."""
    out = []
    for i in range(3):
        re = [F(z[i].real) for z in zs]
        im = [F(z[i].imag) for z in zs]
        out.append(CI(I(min(re) - rad, max(re) + rad), I(min(im) - rad, max(im) + rad)))
    return out


def vertex(S, sgn, e):
    return [sgn * e if i in S else F(0) for i in range(3)]


# ---------------------------------------------------------------- exact versions (rational, outward rounding)
def sqrt_up(x):
    v = ru(F(math.sqrt(float(x))) * (1 + F(1, 10 ** 9)) + F(1, 10 ** 18))
    assert v * v >= x
    return v


def sqrt_dn(x):
    if x <= 0:
        return F(0)
    v = rd(F(math.sqrt(float(x))) * (1 - F(1, 10 ** 9)))
    assert v * v <= x
    return v


def mod_hi(z):
    return sqrt_up(z.abs2().hi)


def mod_lo(z):
    return sqrt_dn(z.abs2().lo)


def csum(terms):
    acc = ZERO
    for t in terms:
        acc = acc + t
    return acc




# ---------------------------------------------------------------- Theorem A' in rational arithmetic
def solve_sys(G, b, it=400):
    """Least nonnegative solution of x = b + G x (G >= 0) by iteration, floating point; None if it diverges."""
    x = list(b)
    for _ in range(it):
        xn = [b[i] + sum(G[i][l] * x[l] for l in range(len(b))) for i in range(len(b))]
        if max(xn) > 1e6:
            return None
        if max(abs(xn[i] - x[i]) for i in range(len(b))) < 1e-14 * max(1, max(xn)):
            return xn
        x = xn
    return x


class Data:
    """Exact data of one matrix: beta = mean off-diagonal entry, A = Zhat - beta 11^T, v = Zhat^T u."""

    def __init__(s, R):
        s.R = R
        s.Zc = as_ci(R)
        br = sum(R[i][j][0] for i in range(3) for j in range(3) if i != j) / 6
        bi = sum(R[i][j][1] for i in range(3) for j in range(3) if i != j) / 6
        s.beta = (br, bi)
        s.bu = abs_upper(br, bi)
        Aex = [[(R[i][j][0] - br, R[i][j][1] - bi) for j in range(3)] for i in range(3)]
        s.aA = [[abs_upper(*Aex[i][j]) if Aex[i][j] != (0, 0) else F(0) for j in range(3)] for i in range(3)]
        s.M = max(sum(abs_upper(*R[i][j]) for j in range(3)) for i in range(3))
        s.v = [csum(UI[i] * s.Zc[i][j] for i in range(3)) for j in range(3)]
        s.vhi = [mod_hi(x) for x in s.v]
        s.vlo = [mod_lo(x) for x in s.v]
        s.c = [UI[j] * s.v[j] for j in range(3)]
        s.u2 = [UI[i] * UI[i] for i in range(3)]
        s.vu2 = [s.v[i] * s.u2[i] for i in range(3)]
        s.Zu = [[s.Zc[i][l] * UI[l] for l in range(3)] for i in range(3)]
        s.Au = [[CI(I(Aex[i][l][0]), I(Aex[i][l][1])) * UI[l] for l in range(3)] for i in range(3)]
        s.cache = {}

    def form(s, key, coef, t, const=None):
        """Upper bound on |const + sum_l coef_l t_l| at the rational point t (cached)."""
        kk = (key, tuple(t))
        if kk not in s.cache:
            acc = const if const is not None else ZERO
            for i in range(3):
                if t[i] != 0:
                    acc = acc + coef[i] * t[i]
            s.cache[kk] = mod_hi(acc) if (const is not None or any(t)) else F(0)
        return s.cache[kk]

    def lam(s, key, coef, V):
        """lambda_B(coef): the modulus of a linear form is convex, so its maximum on a box is at a vertex."""
        return max(s.form(key, coef, t) for t in V)


def verts(lo, hi):
    return [list(x) for x in itertools.product(*[(lo[i], hi[i]) for i in range(3)])]


def box_q(lo, hi):
    return [max(abs(lo[i]), abs(hi[i])) for i in range(3)]


def global_location(D, q, sgn):
    """(L1)-(L2) of Theorem A' on T_sgn(q): Brouwer on {|a_i| <= r_a, |n| <= H}.  Returns (r, r_a, H) or None."""
    lo = [F(0)] * 3 if sgn > 0 else [-q] * 3
    hi = [q] * 3 if sgn > 0 else [F(0)] * 3
    V = verts(lo, hi)
    LA = [D.lam(('Au', i), D.Au[i], V) for i in range(3)]
    Lu, Lu2 = D.lam('u', UI, V), D.lam('u2', D.u2, V)
    Sq = 3 * q
    rowA = [sum(D.aA[i][l] for l in range(3)) * q for i in range(3)]
    b = float(D.bu)
    ra, H = 0.0, 0.0
    for _ in range(400):            # least fixed point of the (monotone) bound map, floating point
        r = ra + b * H
        if r >= 0.5:
            return None
        d = 1 / (1 - r)
        tau1 = float(Lu2) + d * r * float(Sq)
        ran = max(float(LA[i]) + d * r * float(rowA[i]) for i in range(3))
        Hn = float(Lu) + b * H * tau1 + d * ra * float(Sq)
        if abs(ran - ra) < 1e-15 and abs(Hn - H) < 1e-15:
            break
        ra, H = ran, Hn
    rax = ru(F(ra) * (1 + F(1, 10 ** 6)) + F(1, 10 ** 15))
    Hx = ru(F(H) * (1 + F(1, 10 ** 6)) + F(1, 10 ** 15))
    rx = ru(rax + D.bu * Hx)
    if rx >= 1:
        return None
    d = ru(1 / (1 - rx))
    tau1 = ru(Lu2 + d * rx * Sq)
    ok1 = all(ru(LA[i] + d * rx * rowA[i]) <= rax for i in range(3))
    ok2 = ru(Lu + D.bu * Hx * tau1 + d * rax * Sq) <= Hx
    return (rx, rax, Hx) if ok1 and ok2 else None


def refine(D, lo, hi, rho0):
    """Refinement lemma on the box [lo, hi], started from a valid radius rho0.  Returns rho, d, H, Gam, Zmax."""
    V = verts(lo, hi)
    qv = box_q(lo, hi)
    Sq = sum(qv)
    LZ = [D.lam(('Zu', i), D.Zu[i], V) for i in range(3)]
    Lu, Lu2 = D.lam('u', UI, V), D.lam('u2', D.u2, V)
    K2 = sum(qv[l] * sum(D.aA[l][m] * qv[m] for m in range(3)) for l in range(3))
    rowA = [sum(D.aA[i][l] * qv[l] for l in range(3)) for i in range(3)]
    rho, best = rho0, None
    for _ in range(30):
        d = ru(1 / (1 - rho))
        tau1 = ru(Lu2 + d * rho * Sq)
        if D.bu * tau1 >= 1:
            break
        k2 = ru(d * d * K2)
        H = ru((Lu + k2) / rd(1 - ru(D.bu * tau1)))
        Gam = ru(k2 + D.bu * tau1 * H)
        best = (rho, d, H, Gam)
        rn = ru(max(LZ[i] + d * rho * rowA[i] for i in range(3)) + D.bu * Gam)
        if rn >= rho * (1 - F(1, 10 ** 6)):
            break
        rho = rn
    if best is None:
        return None
    rho, d, H, Gam = best
    zmax = [ru(max(D.form(('z', i), D.Zu[i], t, UI[i]) for t in V) + d * rho * rowA[i] + D.bu * Gam) for i in range(3)]
    return rho, d, H, Gam, zmax


def supersol(G, b):
    """A strict supersolution X > b + G X (rational, checked exactly), from the floating point solution
    of x = b + eta + G x; None if there is none."""
    Gf = [[float(x) for x in row] for row in G]
    eta = 1e-7 * max(float(y) for y in b)
    x = solve_sys(Gf, [float(y) + eta for y in b])
    if x is None:
        return None
    X = [ru(F(xi) * (1 + F(1, 10 ** 9))) for xi in x]
    n = len(b)
    ok = all(X[k] > b[k] + sum(G[k][l] * X[l] for l in range(n)) for k in range(n))
    return X if ok else None


def local_box(D, lo, hi, rho0):
    """The local hypotheses of Theorem A' on one box of the partition.  Returns a dict of exact bounds or None."""
    ref = refine(D, lo, hi, rho0)
    if ref is None:
        return None
    rho, d, H, Gam, zmax = ref
    V = verts(lo, hi)
    qv = box_q(lo, hi)
    Sq = sum(qv)
    aA, bu, vhi, vlo = D.aA, D.bu, D.vhi, D.vlo
    Lu2, Lvu2, Lc = D.lam('u2', D.u2, V), D.lam('vu2', D.vu2, V), D.lam('c', D.c, V)
    LA = [D.lam(('Au', i), D.Au[i], V) for i in range(3)]
    rowA = [sum(aA[i][l] * qv[l] for l in range(3)) for i in range(3)]
    Ah = [min(ru(d * rowA[i]), ru(LA[i] + d * rho * rowA[i])) for i in range(3)]     # >= |(A h)_i|
    eps = [ru(qv[i] * d * d) for i in range(3)]
    s2 = ru(Lu2 + d * rho * (1 + d) * Sq)
    bs2 = ru(bu * s2)
    if bs2 >= 1:
        return None
    den = rd(1 - bs2)
    sv2 = ru(Lvu2 + d * rho * (1 + d) * sum(vhi[i] * qv[i] for i in range(3)))
    W = ru(Lc + bu * H * (Lvu2 + d * rho * sum(vhi[i] * qv[i] for i in range(3)))
           + d * sum(vhi[i] * qv[i] * Ah[i] for i in range(3)))
    G = [[ru(eps[i] * aA[i][l]) for l in range(3)] + [ru(eps[i] * bu)] for i in range(3)]
    G.append([ru(sum(eps[i] * aA[i][l] for i in range(3)) / den) for l in range(3)] + [F(0)])
    out = dict(rho=rho, d=d, H=H, Gam=Gam, zmax=zmax, W=W, ell=[], U=[], gam=[], m=[])
    worst = None
    for j in range(3):
        X = supersol(G, [d if i == j else F(0) for i in range(3)] + [ru(d / den)])
        if X is None:
            return None
        gam, S = X[:3], X[3]
        Ag = [ru(sum(aA[i][l] * gam[l] for l in range(3))) for i in range(3)]
        m = [ru(Ag[i] + bu * S) for i in range(3)]
        ell = rd(rd(vlo[j] / zmax[j]) - ru(sum(vhi[i] * eps[i] * Ag[i] for i in range(3)) + bu * S * sv2))
        f = [ru((2 * d * d * m[j] if i == j else 0) + 2 * qv[i] * d ** 3 * m[i] ** 2) for i in range(3)]
        Y = supersol(G, f + [ru(sum(f) / den)])
        if Y is None:
            return None
        phi, S2 = Y[:3], Y[3]
        Uj = ru(sum(vhi[i] * f[i] for i in range(3))
                + sum(vhi[i] * eps[i] * sum(aA[i][l] * phi[l] for l in range(3)) for i in range(3)) + bu * S2 * sv2)
        marg = rd(ell * ell - W * Uj) if ell > 0 else F(-1)
        worst = marg if worst is None else min(worst, marg)
        out['ell'].append(ell); out['U'].append(Uj); out['gam'].append(gam + [S]); out['m'].append(m)
    out['worst'] = worst
    return out


def partition(q, sgn, n):
    h = q / n
    for g in itertools.product(range(n), repeat=3):
        lo = [h * g[i] if sgn > 0 else -h * (g[i] + 1) for i in range(3)]
        hi = [h * (g[i] + 1) if sgn > 0 else -h * g[i] for i in range(3)]
        yield lo, hi


def theorem_split(D, q, sgn, s, ns=(1, 2, 4, 8)):
    """All hypotheses of Theorem A' on T_sgn(q) at the source voltage s, exactly.  Returns a dict or None."""
    gl = global_location(D, q, sgn)
    if gl is None:
        return None
    r, ra, H = gl
    rho_u = max(r, F(6, 5) * D.M * q)
    if not (rho_u < 1 and D.M * q / (1 - rho_u) ** 2 < 1):
        return None
    zcap, rcap = F(260, s), 1 - F(200, s)
    for n in ns:
        worst, zm, rm, ok = None, F(0), F(0), True
        for lo, hi in partition(q, sgn, n):
            res = local_box(D, lo, hi, r)
            if res is None or res['worst'] <= 0 or max(res['zmax']) > zcap or res['rho'] > rcap:
                ok = False
                break
            worst = res['worst'] if worst is None else min(worst, res['worst'])
            zm, rm = max(zm, max(res['zmax'])), max(rm, res['rho'])
        if ok:
            return dict(n=n, r=r, ra=ra, H=H, rho_u=rho_u, worst=worst, zmax=zm, rmax=rm)
    return None


# ---------------------------------------------------------------- root enclosures inside the uniqueness ball
def enclose_split(Zc, Zf, T_lo, T_hi, rho_u, rad0=F(1, 10 ** 12)):
    """A rational box X with Phi(X) inside X for every t in [T_lo, T_hi] and X inside |z - u| < rho_u, so that
    X holds the unique acceptable root.  Returns the interval of |w|^2, or None."""
    T = [I(T_lo[j], T_hi[j]) for j in range(3)]
    pts = [solve(Zf, [float(x) for x in T_lo]), solve(Zf, [float(x) for x in T_hi]),
           solve(Zf, [float(T_lo[j] + T_hi[j]) / 2 for j in range(3)])]
    spread = max(abs(pts[a][i] - pts[b][i]) for a in range(3) for b in range(3) for i in range(3))
    X = box_around(pts, F(spread) / 2 + rad0)
    for _ in range(12):            # epsilon-inflation: interval evaluation over T loses the return sum's cancellation
        Y = PhiI(X, Zc, T)
        if all(Y[i].within(X[i]) for i in range(3)):
            break
        H = [CI(Y[i].re.hull(X[i].re), Y[i].im.hull(X[i].im)) for i in range(3)]
        X = [CI(I(rd(h.re.lo - (h.re.hi - h.re.lo) / 10 - rad0), ru(h.re.hi + (h.re.hi - h.re.lo) / 10 + rad0)),
                I(rd(h.im.lo - (h.im.hi - h.im.lo) / 10 - rad0), ru(h.im.hi + (h.im.hi - h.im.lo) / 10 + rad0))) for h in H]
    else:
        return None
    if not all((X[i] - UI[i]).abs2().hi < rho_u * rho_u for i in range(3)):
        return None
    return csum(UI[i] * X[i] for i in range(3)).abs2()


def ray_clear_split(Zc, Zf, S, sgn, e, k, rho_u):
    """|w| < k along the whole segment [0, e] of the ray sgn*lambda*1_S (bisection of interval enclosures)."""
    stack, pieces = [(F(0), e, 0)], 0
    while stack:
        a, b, depth = stack.pop()
        lo, hi = vertex(S, sgn, a), vertex(S, sgn, b)
        T_lo = [min(lo[j], hi[j]) for j in range(3)]
        T_hi = [max(lo[j], hi[j]) for j in range(3)]
        w2 = enclose_split(Zc, Zf, T_lo, T_hi, rho_u)
        if w2 is not None and w2.hi < k * k:
            pieces += 1
            continue
        if depth > 30:
            return False, pieces
        m = rd((a + b) / 2)
        stack += [(a, m, depth + 1), (m, b, depth + 1)]
    return True, pieces


def limit_cert(D, sgn, s, binding=False):
    """E* at source voltage s in [e_lo, e_up] (hat units, B = 1 V): Theorem A' on T_sgn(e_up), the binding vertex
    violates at e_up, all seven vertices are feasible at e_lo.  With binding=True, every other vertex ray is
    certified clear on [0, e_up], so the listed phase set alone binds."""
    k = F(3, s)
    Zf, Zc = as_float(D.R), D.Zc
    L = {S: ray_limit(Zf, S, sgn, float(k)) for S in SETS}
    Sb = min(L, key=L.get)
    e_up = F(math.ceil(L[Sb] * (1 + 2e-5) * 1e8), 10 ** 8)
    e_lo = F(math.floor(L[Sb] * (1 - 2e-5) * 1e8), 10 ** 8)
    out = dict(ok=False, Sb=Sb, lo=e_lo, up=e_up, L=L, th=None, alone=None)
    th = theorem_split(D, e_up, sgn, s)
    if th is None:
        return out
    out['th'] = th
    rho_u = th['rho_u']
    w2 = enclose_split(Zc, Zf, vertex(Sb, sgn, e_up), vertex(Sb, sgn, e_up), rho_u)
    viol = w2 is not None and w2.lo > k * k
    fine = True
    for S in SETS:
        w2t = enclose_split(Zc, Zf, vertex(S, sgn, e_lo), vertex(S, sgn, e_lo), rho_u)
        fine = fine and w2t is not None and w2t.hi <= k * k
    out['ok'] = bool(viol and fine)
    if binding:
        out['alone'] = all(ray_clear_split(Zc, Zf, S, sgn, e_up, k, rho_u)[0] for S in SETS if S != Sb)
    return out


# ---------------------------------------------------------------- helpers for the reports
def cS_float(Zf):
    v = [sum(U[i] * Zf[i][j] for i in range(3)) for j in range(3)]
    return {S: abs(sum(U[j] * v[j] for j in S)) for S in SETS}


def name(S):
    if len(S) == 1:
        return "phase %d" % (S[0] + 1)
    return "phases " + ", ".join(str(i + 1) for i in S[:-1]) + " and %d" % (S[-1] + 1)


def dn(x, n):
    return "%.*f" % (n, math.floor(x * 10 ** n) / 10 ** n)


def up(x, n):
    return "%.*f" % (n, math.ceil(x * 10 ** n) / 10 ** n)


def grid_case(R, Rt):
    """Exact Theorem A' and two-sided E* at 230 V for a line and its transposed equivalent, both directions."""
    out = {}
    for m, RR in (('h', R), ('t', Rt)):
        D = Data(RR)
        for sgn in (1, -1):
            c = limit_cert(D, sgn, 230)
            th = c['th']
            out[(m, sgn)] = dict(ok=c['ok'], Sb=c['Sb'], lo=c['lo'], up=c['up'], L=c['L'],
                                 th=None if th is None else (th['n'], float(th['worst']), float(th['zmax']),
                                                             float(th['rmax']), float(th['rho_u'])))
    return out


def summarise(res, idxs, label):
    """Counts over the exact grid results res[idx][(matrix, sgn)]."""
    tot = ok = 0
    ns = {}
    worst, zmax, rmax = 9.0, 0.0, 0.0
    for idx in idxs:
        for key, o in res[idx].items():
            tot += 1
            if o['ok']:
                ok += 1
                n = o['th'][0]
                ns[n] = ns.get(n, 0) + 1
                worst, zmax, rmax = min(worst, o['th'][1]), max(zmax, o['th'][2]), max(rmax, o['th'][3])
    check("%s: Theorem A' holds exactly and E* is certified two-sided at 230 V on %d of %d line-directions "
          "(line and transposed equivalent, exports and imports)" % (label, ok, tot), ok == tot,
          "partition sizes %s; smallest convexity margin %.4f; largest Zmax %.4f (cap 260/230 = 1.1304); "
          "largest refined radius %.4f (cap 3/23 = 0.1304)" % (", ".join("n = %d: %d" % (n, ns[n]) for n in sorted(ns)),
                                                                worst, zmax, rmax))
    below = above = 0
    rmin, rmaxr = 9.0, 0.0
    agree = dis = 0
    for idx in idxs:
        Zf = rows[idx]['Zh']
        cs = cS_float(Zf)
        for sgn in (1, -1):
            u, t = res[idx][('h', sgn)], res[idx][('t', sgn)]
            if u['ok'] and t['ok']:
                if u['up'] < t['lo']:
                    below += 1
                if u['lo'] > t['up']:
                    above += 1
                rmin = min(rmin, float(u['lo'] / t['up']))
                rmaxr = max(rmaxr, float(u['up'] / t['lo']))
            top = max(SETS, key=lambda S: cs[S])
            if u['Sb'] == top:
                agree += 1
            else:
                dis += 1
    pairs = 2 * len(idxs)
    check("%s: the untransposed E* is certified below the transposed one on %d of %d line-directions and above it on %d"
          % (label, below, pairs, above), above == 0,
          "ratio of the certified limits between %s and %s" % (dn(rmin, 4), up(rmaxr, 4)))
    print("     (floating point) the smallest vertex-ray limit is on the set with the largest |c_S| on %d of %d "
          "line-directions" % (agree, agree + dis))
    return ok == tot


# ---------------------------------------------------------------- Part A
def wpt(Zf, t):
    z = solve(Zf, t)
    return z, sum(U[i] * z[i] for i in range(3))


def main():
    """Parts A-C (and the grid with --grid)."""
    print("Part A: the bounds of Theorem A' against the solved model (floating point)")
    rng = random.Random(11)
    heavy = [i for i, R in enumerate(rows) if R['g'] >= 3.4]
    ratios = dict(e=0.0, S=0.0, z=0.0, w=0.0, d1=0.0, d2=0.0)
    conv = 9.0
    npts = 0
    for idx in rng.sample(heavy, 12):
        R = rational_matrix(rows[idx]['Zh'])
        for RR in (R, transposed_rational(R)[0]):
            D = Data(RR)
            Zf = as_float(RR)
            for sgn in (1, -1):
                L = {S: ray_limit(Zf, S, sgn, 3 / 230) for S in SETS}
                q = F(math.ceil(min(L.values()) * (1 + 2e-5) * 1e8), 10 ** 8)
                th = theorem_split(D, q, sgn, 230)
                boxes = list(partition(q, sgn, th['n']))
                for lo, hi in rng.sample(boxes, min(2, len(boxes))):
                    b = local_box(D, lo, hi, th['r'])
                    for _ in range(3):
                        t = [float(lo[i]) + rng.random() * float(hi[i] - lo[i]) for i in range(3)]
                        z, w = wpt(Zf, t)
                        Sh = sum(t[l] / z[l].conjugate() for l in range(3))
                        ratios['e'] = max(ratios['e'], max(abs(z[i] - U[i]) for i in range(3)) / float(b['rho']))
                        ratios['S'] = max(ratios['S'], abs(Sh) / float(b['H']))
                        ratios['z'] = max(ratios['z'], max(abs(z[i]) / float(b['zmax'][i]) for i in range(3)))
                        ratios['w'] = max(ratios['w'], abs(w) / float(b['W']))
                        for j in range(3):
                            h1, h2 = 1e-7, float(q) * 1e-3
                            tp = list(t); tm = list(t); tp[j] += h1; tm[j] -= h1
                            w1 = (wpt(Zf, tp)[1] - wpt(Zf, tm)[1]) / (2 * h1)
                            tp = list(t); tm = list(t); tp[j] += h2; tm[j] -= h2
                            wp, wm = wpt(Zf, tp)[1], wpt(Zf, tm)[1]
                            w2 = (wp - 2 * w + wm) / h2 ** 2
                            a2 = (abs(wp) ** 2 - 2 * abs(w) ** 2 + abs(wm) ** 2) / h2 ** 2
                            ratios['d1'] = max(ratios['d1'], float(b['ell'][j]) / abs(w1))
                            ratios['d2'] = max(ratios['d2'], abs(w2) / float(b['U'][j]))
                            bound = 2 * (float(b['ell'][j]) ** 2 - float(b['W']) * float(b['U'][j]))
                            conv = min(conv, a2 / bound)
                        npts += 1
    check("A1: at %d random points in boxes of the partitions (12 heavy-return lines, line and transposed equivalent, "
          "exports and imports), every bound of Theorem A' holds against the solved model" % npts,
          max(ratios.values()) < 1 and conv > 1,
          "largest ratios: |e|/rho_B %.3f, |S_h|/H_B %.3f, |z_i|/Zmax_i %.4f, |w|/W_B %.3f, ell_j/|w'| %.3f, |w''|/U_j %.3f; "
          "smallest (|w|^2)'' over its bound %.2f" % (ratios['e'], ratios['S'], ratios['z'], ratios['w'], ratios['d1'],
                                                       ratios['d2'], conv))

    # ---------------------------------------------------------------- Part B
    print("Part B: three heavy-return lines and their transposed equivalents, certified (rational interval arithmetic)")
    CASES = [
        ("H1 Al 4-core 120/25 mm2 cable, phases in order 3-2-1, 50 Hz",
         ("cable", "Al", 120, 25, None, 0.001, (2, 1, 0), 50, False, 100)),
        ("H2 Al 4-core 240/50 mm2 cable, phases in order 1-3-2, 60 Hz",
         ("cable", "Al", 240, 50, None, 0.001, (0, 2, 1), 60, False, 100)),
        ("H3 Cu 4-core 150/35 mm2 cable, thicker insulation, 60 Hz",
         ("cable", "Cu", 150, 35, None, 0.002, (0, 1, 2), 60, False, 100)),
    ]
    for label, spec in CASES:
        Zh, Zt, a, o = normalise(line(*spec))
        R = rational_matrix(Zh)
        Rt = transposed_rational(R)[0]
        Dh, Dt = Data(R), Data(Rt)
        short = label.split()[0]
        for s in (230, 220, 240):
            for sgn, dirn in ((1, "export"), (-1, "import")):
                u = limit_cert(Dh, sgn, s, binding=True)
                t = limit_cert(Dt, sgn, s)
                thu, tht = u['th'], t['th']
                detail = ""
                if thu and tht:
                    detail = ("|b/a| = %.2f; Theorem A' with n = %d and %d, convexity margin %.3f and %.3f, Zmax %.4f and %.4f"
                              % (abs(o / a), thu['n'], tht['n'], thu['worst'], tht['worst'], thu['zmax'], tht['zmax']))
                check("%s, s = %d V, %ss: E* in [%s, %s] (hat units), set by %s alone; transposed equivalent's E* in [%s, %s]; "
                      "ratio in [%s, %s]" % (label if (s, sgn) == (230, 1) else short, s, dirn, dn(u['lo'], 7), up(u['up'], 7),
                                             name(u['Sb']), dn(t['lo'], 7), up(t['up'], 7), dn(u['lo'] / t['up'], 4),
                                             up(u['up'] / t['lo'], 4)),
                      u['ok'] and t['ok'] and u['alone'], detail)

    print("Part B2: the first-order rule reversed on heavy-return lines, certified")
    REVERSALS = [
        ("H4 Cu 4-core 120/25 mm2 cable, 50 Hz", ("cable", "Cu", 120, 25, None, 0.001, (0, 1, 2), 50, False, 100)),
        ("H5 Al 4-core 185/50 mm2 cable, 60 Hz", ("cable", "Al", 185, 50, None, 0.001, (0, 1, 2), 60, False, 100)),
    ]
    for label, spec in REVERSALS:
        Zh, Zt, a, o = normalise(line(*spec))
        D = Data(rational_matrix(Zh))
        cI = {S: csum(D.c[j] for j in S) for S in SETS}
        top = max(SETS, key=lambda S: float(mod_hi(cI[S])))
        for s in (230, 220, 240):
            u = limit_cert(D, 1, s, binding=True)
            gap_lo = mod_lo(cI[top]) / mod_hi(cI[u['Sb']]) - 1
            gap_hi = mod_hi(cI[top]) / mod_lo(cI[u['Sb']]) - 1
            check("%s, s = %d V, exports: %s alone binds, E* in [%s, %s], although %s %s the larger first-order "
                  "sensitivity |c_S| (by %s to %s)" % (label if s == 230 else label.split()[0], s, name(u['Sb']), dn(u['lo'], 7),
                                                       up(u['up'], 7), name(top), "has" if len(top) == 1 else "have", "%.2f%%" % (100 * math.floor(gap_lo * 1e5) / 1e5),
                                                       "%.2f%%" % (100 * math.ceil(gap_hi * 1e5) / 1e5)),
                  u['ok'] and u['alone'] and top != u['Sb'] and gap_lo > 0,
                  "|b/a| = %.2f; the vertex-ray limit of %s is %.1f%% larger (floating point)"
                  % (abs(o / a), name(top), 100 * (u['L'][top] / u['L'][u['Sb']] - 1)))

    # ---------------------------------------------------------------- Part C
    print("Part C: every grid line with return coupling |b/a| >= 3.4 (exact)")
    resC = {}
    for idx in heavy:
        R = rational_matrix(rows[idx]['Zh'])
        resC[idx] = grid_case(R, transposed_rational(R)[0])
    summarise(resC, heavy, "C1 the %d lines with |b/a| >= 3.4 (they contain the 264 where Theorem A fails)" % len(heavy))

    # ---------------------------------------------------------------- the whole grid (optional, resumable)
    if "--grid" in sys.argv:
        import os
        import pickle
        k = sys.argv.index("--grid")
        ck = sys.argv[k + 1] if len(sys.argv) > k + 1 else "return_split_grid.pkl"
        print("Grid: all %d lines (exact, checkpoint %s)" % (len(rows), ck))
        res = pickle.load(open(ck, 'rb')) if os.path.exists(ck) else {}
        for idx in range(len(rows)):
            if idx in res:
                continue
            R = rational_matrix(rows[idx]['Zh'])
            res[idx] = grid_case(R, transposed_rational(R)[0])
            if idx % 200 == 0:
                pickle.dump(res, open(ck + '.tmp', 'wb'))
                os.replace(ck + '.tmp', ck)
                print("  %d lines, %.0f s" % (idx + 1, time.time() - T0), flush=True)
        pickle.dump(res, open(ck + '.tmp', 'wb'))
        os.replace(ck + '.tmp', ck)
        summarise(res, range(len(rows)), "G1 all %d lines" % len(rows))

    print("%d/%d checks pass, %.0f s" % (sum(RESULTS), len(RESULTS), time.time() - T0))
    sys.exit(0 if all(RESULTS) else 1)


if __name__ == "__main__":
    main()
