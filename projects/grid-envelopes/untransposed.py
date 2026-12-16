#!/usr/bin/env python3
"""UNTRANSPOSED checker: R16's corner patterns and limits on untransposed four-wire lines.

Standard library only. Part A checks the first-order lemma (any untransposed line has a
first-order sensitivity at least as large as its transposed equivalent), Part B solves the
full model in floating point on a stratified sample of real line geometries, and Part C
certifies three cables with rational interval arithmetic. See UNTRANSPOSED.md.
"""
import cmath
import itertools
import math
import random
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


# ---------------------------------------------------------------- the model in hat units
om = cmath.exp(2j * math.pi / 3)
U = [1, om ** 2, om]
SETS = [S for n in (1, 2, 3) for S in itertools.combinations(range(3), n)]


def normalise(Zp):
    """Zhat = Z'/|a_eq| and its transposed equivalent, a_eq = mean diagonal - mean off-diagonal."""
    d, o, a = transposed(Zp)
    Zh = [[Zp[i][j] / abs(a) for j in range(3)] for i in range(3)]
    Zt = [[(d if i == j else o) / abs(a) for j in range(3)] for i in range(3)]
    return Zh, Zt, a, o


def solve(Zh, tau):
    """z = u + Zhat (tau / conj z): the root near u (damped fixed point)."""
    z = list(U)
    for _ in range(20000):
        p = [1 / v.conjugate() for v in z]
        zn = [U[i] + sum(Zh[i][j] * tau[j] * p[j] for j in range(3)) for i in range(3)]
        if max(abs(zn[i] - z[i]) for i in range(3)) < 1e-15:
            return zn
        z = [0.5 * (z[i] + zn[i]) for i in range(3)]
    raise RuntimeError("no convergence")


def wabs(Zh, tau):
    z = solve(Zh, tau)
    return abs(sum(U[i] * z[i] for i in range(3)))


def ray_limit(Zh, S, sgn, k, hi=0.05):
    lo = 0.0
    for _ in range(42):
        m = (lo + hi) / 2
        if wabs(Zh, [sgn * m if i in S else 0 for i in range(3)]) < k:
            lo = m
        else:
            hi = m
    return lo


def c_first_order(Zh):
    return [U[j] * sum(U[i] * Zh[i][j] for i in range(3)) for j in range(3)]


# ---------------------------------------------------------------- Part A
print("Part A: first-order sensitivities")
rows = []
for (kind, metal, Ap, An, s, ins) in configs:
    for pos, perm in placements(kind, Ap, An, s, ins):
        gm = [gmr(Ap)] * 3 + [gmr(An)]
        r = [IEC[metal][Ap]] * 3 + [IEC[metal][An]]
        for f in (50, 60):
            for earthed in (False, True):
                for rho_e in ((10, 100, 1000, 10000) if earthed else (100,)):
                    Zp = phase_matrix(primitive4(pos, gm, r, f, rho_e), earthed)
                    Zh, Zt, a, o = normalise(Zp)
                    c = c_first_order(Zh)
                    cS = {S: abs(sum(c[j] for j in S)) for S in SETS}
                    rows.append(dict(kind=kind, metal=metal, Ap=Ap, An=An, earthed=earthed, perm=perm, f=f, rho=rho_e,
                                     c=c, cS=cS, zeta=a / abs(a), g=abs(o / a), Zh=Zh, Zt=Zt))
print("     %d untransposed lines (%d line types x phase placements x 50/60 Hz x earthing x earth resistivity)"
      % (len(rows), len(configs)))

# A1: the averaging identity, on the grid and on random symmetric matrices
err = 0.0
for r in rows:
    zeta, c = r['zeta'], r['c']
    err = max(err, abs(sum((zeta * U[j] ** 2).conjugate() * c[j] for j in range(3)) / 3 - 1),
              abs(sum((-zeta * U[m] ** 2).conjugate() * (sum(c) - c[m]) for m in range(3)) / 3 - 1))
rng = random.Random(5)
for _ in range(2000):
    Zp = [[0j] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(i, 3):
            Zp[i][j] = Zp[j][i] = complex(rng.uniform(-1, 2), rng.uniform(-1, 2))
    Zh, Zt, a, o = normalise(Zp)
    if abs(a) < 1e-3:
        continue
    zeta, c = a / abs(a), c_first_order(Zh)
    err = max(err, abs(sum((zeta * U[j] ** 2).conjugate() * c[j] for j in range(3)) / 3 - 1),
              abs(sum((-zeta * U[m] ** 2).conjugate() * (sum(c) - c[m]) for m in range(3)) / 3 - 1))
check("A1 identity (1/3) sum_j conj(zeta u_j^2) c_j = 1 and the same for the pairs with -zeta u_m^2, for every symmetric Z'",
      err < 1e-12, "largest error %.1e over the grid and 2000 random symmetric matrices" % err)

# A2: consequence on the grid: max single and max pair are both >= 1; the transposed equivalent ties at 1
m1 = min(max(r['cS'][S] for S in SETS if len(S) == 1) for r in rows)
m2 = min(max(r['cS'][S] for S in SETS if len(S) == 2) for r in rows)
tie = 0.0
for r in rows:
    ct = c_first_order(r['Zt'])
    tie = max(tie, max(abs(ct[j] - r['zeta'] * U[j] ** 2) for j in range(3)))
cmax = [max(r['cS'].values()) for r in rows]
check("A2 on every line max over one-phase sets of |c_S| >= 1 and max over two-phase sets >= 1; the transposed equivalent has c_j = zeta u_j^2 (all six tie at 1)",
      m1 >= 1 and m2 >= 1 and tie < 1e-12,
      "smallest maxima %.4f (one phase), %.4f (two phases); max |c_S| over all sets in [%.3f, %.3f]; tie error %.1e"
      % (m1, m2, min(cmax), max(cmax), tie))
for kind in ("cable", "abc", "rack", "square"):
    sub = [r for r in rows if r['kind'] == kind]
    arg = [max(r['cS'], key=r['cS'].get) for r in sub]
    print("     %-6s max |c_S| in [%.3f, %.3f]; largest set has one phase in %d, two in %d, three in %d of %d; |sum c| <= %.3f"
          % (kind, min(max(r['cS'].values()) for r in sub), max(max(r['cS'].values()) for r in sub),
             sum(1 for S in arg if len(S) == 1), sum(1 for S in arg if len(S) == 2), sum(1 for S in arg if len(S) == 3),
             len(sub), max(r['cS'][(0, 1, 2)] for r in sub)))

# A3: c_j is the derivative of w at t = 0
rng = random.Random(9)
derr = 0.0
for r in rng.sample(rows, 40):
    Zh, c = r['Zh'], r['c']
    for j in range(3):
        h = 1e-6
        tp = [h if i == j else 0 for i in range(3)]
        tm = [-h if i == j else 0 for i in range(3)]
        wp = sum(U[i] * x for i, x in enumerate(solve(Zh, tp)))
        wm = sum(U[i] * x for i, x in enumerate(solve(Zh, tm)))
        derr = max(derr, abs((wp - wm) / (2 * h) - c[j]))
check("A3 c_j = u_j (u^T Zhat)_j is dw/dt_j at t = 0 (central differences, 40 lines)", derr < 1e-6, "largest error %.1e" % derr)

# ---------------------------------------------------------------- Part B
print("\nPart B: full model in floating point, stratified sample, k = 3/230 (B = 1 V, s = 230 V)")
K = 3 / 230


def limits(Zh, Zt, sgn, k):
    L = {S: ray_limit(Zh, S, sgn, k) for S in SETS}
    Lt = {S: ray_limit(Zt, S, sgn, k) for S in SETS}
    return L, Lt


rng = random.Random(11)
strata = {}
for r in rows:
    strata.setdefault((r['kind'], r['earthed']), []).append(r)
sample = []
for key in sorted(strata):
    sample += [(key, r) for r in rng.sample(strata[key], 25)]
ratios, pattern_u, pattern_t, fo_err, same_set, n_t2 = [], 0, 0, 0.0, 0, 0
by_kind = {}
for key, r in sample:
    Le, Lte = limits(r['Zh'], r['Zt'], 1, K)
    Li, Lti = limits(r['Zh'], r['Zt'], -1, K)
    Se, Si = min(Le, key=Le.get), min(Li, key=Li.get)
    Ste, Sti = min(Lte, key=Lte.get), min(Lti, key=Lti.get)
    re_, ri_ = Le[Se] / Lte[Ste], Li[Si] / Lti[Sti]
    ratios += [re_, ri_]
    by_kind.setdefault(key, []).append((re_, ri_, len(Se) == 1 and len(Si) == 2))
    pattern_u += (len(Se) == 1 and len(Si) == 2)
    if r['g'] <= 2:
        n_t2 += 1
        pattern_t += (len(Ste) == 1 and len(Sti) == 2)
    same_set += (Se == Si)
    fo_err = max(fo_err, abs(min(re_, ri_) - 1 / max(r['cS'].values())))
for key in sorted(by_kind):
    v = by_kind[key]
    print("     %-6s %-13s export ratio [%.3f, %.3f], import ratio [%.3f, %.3f]; one export and two imports bind on %d of %d"
          % (key[0], "multi-earthed" if key[1] else "neutral only", min(x[0] for x in v), max(x[0] for x in v),
             min(x[1] for x in v), max(x[1] for x in v), sum(x[2] for x in v), len(v)))
check("B1 on every sampled line the untransposed limit is below its transposed equivalent's (ratio = untransposed/transposed)",
      max(ratios) < 1, "%d lines; ratios in [%.3f, %.3f]" % (len(sample), min(ratios), max(ratios)))
check("B2 the transposed equivalents follow R16 (one export, two imports) wherever |b| <= 2|a|; the untransposed lines mostly do not",
      pattern_t == n_t2 and pattern_u < len(sample) // 4,
      "transposed %d of %d; untransposed %d of %d; same set binds both directions on %d of %d"
      % (pattern_t, n_t2, pattern_u, len(sample), same_set, len(sample)))
# B3: corner reduction is not proved for untransposed lines; test it on random points of the box at the limit
rng = random.Random(13)
worst_gap, npts = -1.0, 0
for key, r in sample[::8]:
    for sgn in (1, -1):
        L = {S: ray_limit(r['Zh'], S, sgn, K) for S in SETS}
        E = min(L.values())
        vmax = max(wabs(r['Zh'], [sgn * E if i in S else 0 for i in range(3)]) for S in SETS)
        for _ in range(300):
            t = [sgn * E * rng.random() ** 0.5 for _ in range(3)]
            worst_gap = max(worst_gap, wabs(r['Zh'], t) - vmax)
            npts += 1
check("B3 inside the box at the vertex limit no random point beats the worst vertex (corner reduction holds numerically; not proved here)",
      worst_gap < 1e-12, "%d points on %d lines, largest excess %.1e" % (npts, len(sample[::8]), worst_gap))
check("B4 first order predicts the ratio: min(export, import ratio) = 1/max|c_S| within 0.02", fo_err < 0.02, "largest gap %.4f" % fo_err)

# ---------------------------------------------------------------- Part C
print("\nPart C: rational interval certificates")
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


def ball(R, q):
    """Every voltage-acceptable root (|z_j| >= 5/6) lies within rad of u, and Phi is a contraction there."""
    M = max(sum(abs_upper(*R[i][j]) for j in range(3)) for i in range(3))
    rad = F(6, 5) * M * q
    ok = M * q / (1 - rad) <= rad and M * q / (1 - rad) ** 2 < 1
    return ok, rad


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


def enclose(R, Zc, Zf, T_lo, T_hi, s, rad0):
    """Enclose the unique acceptable root for every tau in the interval box [T_lo, T_hi].
    Returns (ok, |w|^2 interval, band ok) or (False, None, None)."""
    T = [I(T_lo[j], T_hi[j]) for j in range(3)]
    q = max(max(abs(T_lo[j]), abs(T_hi[j])) for j in range(3))
    okb, rad = ball(R, q)
    pts = [solve(Zf, [float(x) for x in T_lo]), solve(Zf, [float(x) for x in T_hi]),
           solve(Zf, [float(T_lo[j] + T_hi[j]) / 2 for j in range(3)])]
    spread = max(abs(pts[a][i] - pts[b][i]) for a in range(3) for b in range(3) for i in range(3))
    for widen in (F(1, 2), F(1), F(2)):   # widen the hull of the three float roots until Phi maps it into itself
        X = box_around(pts, F(spread) * widen + rad0)
        Y = PhiI(X, Zc, T)
        if all(Y[i].within(X[i]) for i in range(3)):
            break
    else:
        return False, None, None
    inball = all((X[i] - UI[i]).abs2().hi < rad * rad for i in range(3))
    if not (okb and inball):
        return False, None, None
    W = ZERO
    for i in range(3):
        W = W + UI[i] * X[i]
    band = all(X[i].abs2().lo >= F(200, s) ** 2 and X[i].abs2().hi <= F(260, s) ** 2 for i in range(3))
    return True, W.abs2(), band


def point(R, Zc, Zf, tau, s):
    return enclose(R, Zc, Zf, tau, tau, s, F(1, 10 ** 12))


def vertex(S, sgn, e):
    return [sgn * e if i in S else F(0) for i in range(3)]


def ray_clear(R, Zc, Zf, S, sgn, e, s, k):
    """Certify that along lambda in [0, e] the acceptable root exists, is unique, keeps the band and has |w| < k."""
    stack, pieces = [(F(0), e, 0)], 0
    while stack:
        a, b, depth = stack.pop()
        lo, hi = vertex(S, sgn, a), vertex(S, sgn, b)
        T_lo = [min(lo[j], hi[j]) for j in range(3)]
        T_hi = [max(lo[j], hi[j]) for j in range(3)]
        ok, w2, band = enclose(R, Zc, Zf, T_lo, T_hi, s, F(1, 10 ** 12))
        if ok and band and w2.hi < F(k) ** 2:
            pieces += 1
            continue
        if depth > 24:
            return False, pieces
        m = rd((a + b) / 2)
        stack += [(a, m, depth + 1), (m, b, depth + 1)]
    return True, pieces


def certify(label, spec, s, rays):
    """Upper bound on the untransposed limit, lower bound on the transposed one, optional ray checks."""
    Zp = line(*spec)
    Zh, Zt, a, o = normalise(Zp)
    R = rational_matrix(Zh)
    Rt, d_r, o_r = transposed_rational(R)
    Zf, Ztf = as_float(R), as_float(Rt)
    Zc, Ztc = as_ci(R), as_ci(Rt)
    k = F(3, s)
    # R16's hypotheses for the transposed equivalent: |beta| <= 2 and the domain |t| <= 0.0145 in its own units
    ahat2 = (d_r[0] - o_r[0]) ** 2 + (d_r[1] - o_r[1]) ** 2
    beta_ok = o_r[0] ** 2 + o_r[1] ** 2 <= 4 * ahat2
    out = []
    for sgn, nm in ((1, "export"), (-1, "import")):
        L = {S: ray_limit(Zf, S, sgn, float(k)) for S in SETS}
        Lt = {S: ray_limit(Ztf, S, sgn, float(k)) for S in SETS}
        Sb = min(L, key=L.get)
        e_up = F(math.ceil(L[Sb] * (1 + 2e-4) * 1e7), 10 ** 7)        # untransposed: a violating vertex here
        e_lo = F(math.floor(min(Lt.values()) * (1 - 2e-4) * 1e7), 10 ** 7)  # transposed: every vertex fine here
        ok1, w2, _ = point(R, Zc, Zf, vertex(Sb, sgn, e_up), s)
        viol = ok1 and w2.lo > k * k
        fine = beta_ok and ahat2 * e_lo ** 2 <= F(145, 10000) ** 2
        for S in SETS:
            ok2, w2t, band = point(Rt, Ztc, Ztf, vertex(S, sgn, e_lo), s)
            fine = fine and ok2 and band and w2t.hi <= k * k
        ray_txt = ""
        if (sgn, True) in rays or (sgn, False) in rays:
            want = [S for S in SETS if len(S) == (1 if (sgn, True) in rays else 2)]
            clear, npieces = True, 0
            for S in want:
                c_, n_ = ray_clear(R, Zc, Zf, S, sgn, e_up, s, k)
                clear, npieces = clear and c_, npieces + n_
            ray_txt = "; every %s-phase %s stays below k up to that level (%d interval pieces)" % (
                "one" if (sgn, True) in rays else "two", nm, npieces)
            viol = viol and clear
        out.append((nm, viol and fine, Sb, e_up, e_lo, ray_txt))
    for nm, ok, Sb, e_up, e_lo, ray_txt in out:
        check("%s, s = %d V, %ss: the untransposed limit is at most %.7f (vertex %s violates N <= 1 V), the transposed equivalent's at least %.7f (R16 corner reduction, all 7 vertices certified); ratio <= %.4f%s"
              % (label, s, nm, e_up, "".join(str(i + 1) for i in Sb), e_lo, e_up / e_lo, ray_txt), ok)


CASES = [
    ("C1 Cu 4 x 300 mm2 cable, neutral earthed at the source only, 50 Hz",
     ("cable", "Cu", 300, 300, None, 0.001, (0, 1, 2), 50, False, 100), {(1, True)}),
    ("C2 Al 4 x 120 mm2 cable, neutral earthed at the source only, 50 Hz",
     ("cable", "Al", 120, 120, None, 0.001, (0, 1, 2), 50, False, 100), {(-1, False)}),
    ("C3 Cu 4 x 300 mm2 cable, neutral earthed along the line, 50 Hz, 100 ohm m",
     ("cable", "Cu", 300, 300, None, 0.001, (0, 1, 2), 50, True, 100), {(1, True)}),
]
for label, spec, rays in CASES:
    for s in (230, 220):
        certify(label, spec, s, rays if s == 230 else set())

print("\n%d/%d checks passed in %.0f s" % (sum(RESULTS), len(RESULTS), time.time() - T0))
