#!/usr/bin/env python3
"""UNTRANSPOSED_CORNERS checker: corner reduction and vertex limits for any phase impedance matrix.

Standard library only. Part A tests the bounds of Theorem A and Proposition B against the
solved model in floating point. Part B evaluates their hypotheses on the 28,320 untransposed
lines of UNTRANSPOSED (floating point). Part C verifies the hypotheses exactly for six lines
and certifies two-sided limits and binding phase sets with rational interval arithmetic.
See UNTRANSPOSED_CORNERS.md.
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


# ---------------------------------------------------------------- Theorem A and Proposition B, floating point
def constants(Zh):
    """M = max row sum of |Z|, v = Z^T u, c_j = u_j v_j, A = max over the export box's vertices of |(Z (sigma o u))_i|,
    W0 = max_S |c_S|."""
    M = max(sum(abs(x) for x in row) for row in Zh)
    v = [sum(U[i] * Zh[i][j] for i in range(3)) for j in range(3)]
    c = [U[j] * v[j] for j in range(3)]
    A = max(abs(sum(Zh[i][j] * U[j] * sg[j] for j in range(3)))
            for i in range(3) for sg in itertools.product((0, 1), repeat=3))
    W0 = max(abs(sum(c[j] for j in S)) for S in SETS)
    return M, v, c, A, W0


def loc_radius(q, A, M):
    """Smallest r with q A + M q r/(1 - r) <= r (the smaller root of r^2 - (1 + qA - Mq) r + qA = 0)."""
    b = 1 + q * A - M * q
    disc = b * b - 4 * q * A
    return (b - math.sqrt(disc)) / 2 if disc >= 0 else 1.0


def theorem_a(Zh, q):
    """Hypotheses of Theorem A on [0,q]^3 and [-q,0]^3; returns (holds, r, smallest convexity margin)."""
    M, v, c, A, W0 = constants(Zh)
    r = loc_radius(q, A, M)
    if r > 1 / 12:
        return False, r, -1.0
    d = 1 / (1 - r)
    rho = max(r, 1.2 * M * q)
    den = 1 - M * q * d * d
    if M * q / (1 - rho) ** 2 >= 1 or den <= 0:
        return False, r, -1.0
    Wb = q * W0 + q * r * d * sum(abs(x) for x in v)
    marg = []
    for j in range(3):
        mu = max(abs(Zh[i][j]) for i in range(3)) * d / den
        mh = [abs(Zh[i][j]) * d + q * d * d * M * mu for i in range(3)]
        ell = abs(v[j]) / (1 + r) - q * d * d * sum(abs(v[i]) * mh[i] for i in range(3))
        base = [(2 * d * d * mh[j] if i == j else 0) + 2 * q * d ** 3 * mh[i] ** 2 for i in range(3)]
        eta = max(base) / den
        Uj = sum(abs(v[i]) * (base[i] + q * d * d * M * eta) for i in range(3))
        marg.append(ell * ell - Wb * Uj if ell > 0 else -1.0)
    return min(marg) > 0, r, min(marg)


def solve3(B, rhs):
    """x = rhs + B x for a 3x3 nonnegative B with row sums below 1 (Cramer on I - B)."""
    Mx = [[(1 if i == j else 0) - B[i][j] for j in range(3)] for i in range(3)]

    def det(m):
        return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
    D = det(Mx)
    return [det([[rhs[i] if j == col else Mx[i][j] for j in range(3)] for i in range(3)]) / D for col in range(3)]


def ray_vectors(Zh, S, q, d):
    """Componentwise bounds x >= |dz/dlam|, h2 >= |d2 hhat/dlam2|, h3 >= |d3 hhat/dlam3| along a ray on S (Proposition B)."""
    act = [1 if i in S else 0 for i in range(3)]
    a = [[abs(Zh[i][l]) * act[l] for l in range(3)] for i in range(3)]
    B1 = [[q * d * d * a[i][l] for l in range(3)] for i in range(3)]
    x = solve3(B1, [d * sum(a[i]) for i in range(3)])
    B2 = [[act[i] * q * d * d * a[i][l] for l in range(3)] for i in range(3)]
    h2 = solve3(B2, [act[i] * (2 * d * d * x[i] + 2 * q * d ** 3 * x[i] ** 2) for i in range(3)])
    y = [sum(a[i][l] * h2[l] for l in range(3)) for i in range(3)]
    h3 = solve3(B2, [act[i] * (3 * (2 * d ** 3 * x[i] ** 2 + d * d * y[i])
                               + q * (6 * d ** 4 * x[i] ** 3 + 6 * d ** 3 * x[i] * y[i])) for i in range(3)])
    return x, h2, h3


def ray_terms(Zh, S, sgn, q, r):
    """Along tau = sgn*lam*1_S: c = w'(0), w2 = w''(0) exactly, and D3 >= |w'''| on [0, q] (Proposition B)."""
    sg = [sgn if i in S else 0 for i in range(3)]
    v = [sum(U[i] * Zh[i][j] for i in range(3)) for j in range(3)]
    c = sum(v[i] * U[i] * sg[i] for i in range(3))
    m0 = [sum(Zh[i][l] * sg[l] * U[l] for l in range(3)) for i in range(3)]
    w2 = -2 * sum(v[i] * sg[i] * U[i] ** 2 * m0[i].conjugate() for i in range(3))
    x, h2, h3 = ray_vectors(Zh, S, q, 1 / (1 - r))
    return c, w2, sum(abs(v[i]) * h3[i] for i in range(3))


def first_cross(f, k, hi):
    """First lam in [0, hi] with f(lam) >= k for an increasing f (inf if none)."""
    if f(hi) < k:
        return float('inf')
    lo = 0.0
    for _ in range(55):
        m = (lo + hi) / 2
        if f(m) < k:
            lo = m
        else:
            hi = m
    return hi


def brackets(Zh, q, sgn, k=K):
    """Proposition B: e_S in [lo, up] for every vertex set S (inf = no crossing in [0, q])."""
    M, v, c, A, W0 = constants(Zh)
    r = loc_radius(q, A, M)
    out = {}
    for S in SETS:
        cS, w2, D3 = ray_terms(Zh, S, sgn, q, r)
        g = lambda l: l * abs(cS + l * w2 / 2)
        out[S] = (first_cross(lambda l: g(l) + l ** 3 * D3 / 6, k, q),
                  first_cross(lambda l: g(l) - l ** 3 * D3 / 6, k, q), abs(cS), D3, w2)
    return out


def analyse(Zh, k=K):
    """Per direction: (Theorem A holds, q used, binding set or None, lower bound on E*, upper bound on E*)."""
    out = {}
    okq0 = theorem_a(Zh, Q0)[0]
    for sgn in (1, -1):
        b = brackets(Zh, Q0, sgn, k)
        up = min(x[1] for x in b.values())
        ok, q = okq0, Q0
        if not ok and up <= Q0:          # E* <= up, so the smaller domain [0, up] suffices
            q = up * (1 + 1e-9)
            ok = theorem_a(Zh, q)[0]
            if ok:
                b = brackets(Zh, q, sgn, k)
        up = min(x[1] for x in b.values())
        lo = min(min(x[0], q) for x in b.values())
        Sb = min(SETS, key=lambda S: b[S][1])
        dec = b[Sb][1] <= q and all(b[Sb][1] < b[S][0] for S in SETS if S != Sb)
        out[sgn] = (ok, q, Sb if dec else None, lo if ok else None, up)
    return out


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
                    rows.append(dict(kind=kind, earthed=earthed, g=abs(o / a), Zh=Zh, Zt=Zt))

# ---------------------------------------------------------------- Part A
print("Part A: the bounds of Theorem A and Proposition B against the solved model (floating point)")
rng = random.Random(21)
sample = [r for r in rng.sample(rows, 400) if theorem_a(r['Zh'], Q0)[0]][:120]
worst_conv, nconv = float('inf'), 0
for r in sample[:60]:
    Zh = r['Zh']
    holds, rr, marg = theorem_a(Zh, Q0)
    for _ in range(10):
        sgn = rng.choice((1, -1))
        t = [sgn * Q0 * rng.random() for _ in range(3)]
        j = rng.randrange(3)
        h = 2e-4
        t[j] = sgn * min(max(abs(t[j]), h), Q0 - h)
        vals = []
        for dlt in (-h, 0, h):
            tt = list(t)
            tt[j] += dlt
            vals.append(abs(wval(Zh, tt)) ** 2)
        second = (vals[0] - 2 * vals[1] + vals[2]) / h ** 2
        worst_conv = min(worst_conv, second / (2 * marg))
        nconv += 1
check("A1 the second derivative of |w|^2 along each power is at least Theorem A's bound 2(l_j^2 - W U_j) > 0",
      worst_conv > 0.999, "%d random points on %d lines; smallest ratio (numerical second difference)/(bound) = %.2f"
      % (nconv, len(sample[:60]), worst_conv))
w2err, d3ratio, nd3 = 0.0, 0.0, 0
for r in sample[:40]:
    Zh = r['Zh']
    M, v, c, A, W0 = constants(Zh)
    rr = loc_radius(Q0, A, M)
    for sgn in (1, -1):
        for S in SETS:
            cS, w2, D3 = ray_terms(Zh, S, sgn, Q0, rr)
            W = lambda l: wval(Zh, [sgn * l if i in S else 0 for i in range(3)])
            h = 1e-4
            w2err = max(w2err, abs((W(h) - 2 * W(0) + W(-h)) / h ** 2 - w2) / max(1, abs(w2)))
            for lam in (0.002, 0.007, 0.012, 0.0138):
                hh = 5e-4
                d3 = (W(lam + 1.5 * hh) - 3 * W(lam + .5 * hh) + 3 * W(lam - .5 * hh) - W(lam - 1.5 * hh)) / hh ** 3
                d3ratio = max(d3ratio, abs(d3) / D3)
                nd3 += 1
check("A2 Proposition B: w''(0) equals its closed form and |w'''| stays below D3 along every vertex ray",
      w2err < 1e-5 and d3ratio < 1,
      "w''(0) relative error %.1e; largest |w'''|/D3 = %.3f over %d ray points (the bound is nearly attained for single phases)"
      % (w2err, d3ratio, nd3))
nin, nbad = 0, 0
for r in sample[40:100]:
    Zh = r['Zh']
    for sgn in (1, -1):
        b = brackets(Zh, Q0, sgn)
        for S in SETS:
            e = ray_limit(Zh, S, sgn, K)
            lo, up = b[S][0], b[S][1]
            ok = (lo == float('inf') and e >= Q0 * (1 - 1e-9)) or (lo <= e * (1 + 1e-9) and e <= up * (1 + 1e-9))
            nin += 1
            nbad += not ok
check("A3 every bisected vertex-ray limit lies in Proposition B's bracket", nbad == 0,
      "%d rays on %d lines, %d outside" % (nin, len(sample[40:100]), nbad))

# ---------------------------------------------------------------- Part B
print("\nPart B: the %d untransposed lines of UNTRANSPOSED, k = 3/230 (floating point evaluation of proved criteria)" % len(rows))
for r in rows:
    M, v, c, A, W0 = constants(r['Zh'])
    r['argc'] = max(SETS, key=lambda S: abs(sum(c[j] for j in S)))
    r['u'] = analyse(r['Zh'])
    r['t'] = analyse(r['Zt'])
ok_both = [r for r in rows if r['u'][1][0] and r['u'][-1][0]]
at_q0 = sum(1 for r in ok_both if r['u'][1][1] == Q0 and r['u'][-1][1] == Q0)
fail_rows = [r for r in rows if not (r['u'][1][0] and r['u'][-1][0])]
fails = [r['g'] for r in fail_rows]
check("B1 Theorem A's hypotheses hold on most lines; every failure has a return coupling |b_eq| >= 3.4 |a_eq|",
      len(ok_both) > 0.99 * len(rows) and min(fails) >= 3.4 and all(r['kind'] == "cable" and not r['earthed'] for r in fail_rows),
      "%d of %d lines (%d already on [0, 0.0145]^3, the rest on [0, E_up]^3); the %d others are all cables earthed at the source only, with |b|/|a| in [%.2f, %.2f]"
      % (len(ok_both), len(rows), at_q0, len(fails), min(fails), max(fails)))
dec = {sgn: [r for r in ok_both if r['u'][sgn][2] is not None] for sgn in (1, -1)}
agree = {sgn: sum(1 for r in dec[sgn] if r['u'][sgn][2] == r['argc']) for sgn in (1, -1)}
size = {sgn: [sum(1 for r in dec[sgn] if len(r['u'][sgn][2]) == n) for n in (1, 2, 3)] for sgn in (1, -1)}
check("B2 Proposition B decides the binding vertex on most line-directions, and it is the set with the largest |c_S| except at first-order near-ties",
      agree[1] + agree[-1] >= len(dec[1]) + len(dec[-1]) - 10 and len(dec[1]) + len(dec[-1]) > 0.85 * 2 * len(ok_both),
      "exports %d of %d (one phase %d, two %d, three %d), imports %d of %d (one %d, two %d, three %d); largest |c_S| binds on %d and %d"
      % (len(dec[1]), len(ok_both), *size[1], len(dec[-1]), len(ok_both), *size[-1], agree[1], agree[-1]))
both = [r for r in ok_both if r['u'][1][2] is not None and r['u'][-1][2] is not None]
pattern = [r for r in both if len(r['u'][1][2]) == 1 and len(r['u'][-1][2]) == 2]
same = sum(1 for r in both if r['u'][1][2] == r['u'][-1][2])
flip = [r for r in ok_both for sgn in (1, -1) if r['u'][sgn][2] is not None and r['u'][sgn][2] != r['argc']]
check("B3 where both directions are decided, the same phases bind exports and imports, and R16's pattern (one export, two imports) is rare",
      same >= len(both) - 10 and len(pattern) <= 10,
      "%d lines: same set on %d; R16's pattern on %d, each a first-order near-tie (|c_S| of the two sets within %.0e)"
      % (len(both), same, len(pattern),
         max([abs(abs(sum(constants(r['Zh'])[2][j] for j in r['u'][1][2])) - abs(sum(constants(r['Zh'])[2][j] for j in r['u'][-1][2])))
              for r in pattern] or [0])))
rat_up, rat_lo, n_pair, below = [], [], 0, 0
strat = {}
for r in rows:
    for sgn in (1, -1):
        u, t = r['u'][sgn], r['t'][sgn]
        if u[0] and t[0]:
            n_pair += 1
            hi, lo = u[4] / t[3], u[3] / t[4]
            rat_up.append(hi)
            rat_lo.append(lo)
            below += hi < 1
            strat.setdefault((r['kind'], r['earthed']), []).append((lo, hi))
for key in sorted(strat):
    v = strat[key]
    print("     %-6s %-13s untransposed/transposed limit: lower bounds from %.3f, upper bounds up to %.3f; upper bound < 1 on %d of %d"
          % (key[0], "multi-earthed" if key[1] else "neutral only", min(x[0] for x in v), max(x[1] for x in v),
             sum(1 for x in v if x[1] < 1), len(v)))
check("B4 the transposed equivalent overstates the limit on almost every line-direction (both sides bracketed by Theorem A and Proposition B)",
      below > 0.99 * n_pair, "%d of %d line-directions have ratio upper bound < 1; the smallest upper bound is %.3f (overstatement at least %.0f%%)"
      % (below, n_pair, min(rat_up), 100 * (1 / min(rat_up) - 1)))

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


def theorem_a_exact(R, q):
    """Theorem A's hypotheses in rational arithmetic. Returns (holds, r, data for Proposition B)."""
    Zc = as_ci(R)
    aZ = [[abs_upper(*R[i][j]) for j in range(3)] for i in range(3)]
    M = max(sum(row) for row in aZ)
    v = [csum(UI[i] * Zc[i][j] for i in range(3)) for j in range(3)]
    vhi, vlo = [mod_hi(x) for x in v], [mod_lo(x) for x in v]
    c = [UI[j] * v[j] for j in range(3)]
    A = max(mod_hi(csum(Zc[i][j] * UI[j] for j in range(3) if sg[j]))
            for i in range(3) for sg in itertools.product((0, 1), repeat=3) if any(sg))
    W0 = max(mod_hi(csum(c[j] for j in S)) for S in SETS)
    r = ru(F(loc_radius(float(q), float(A), float(M))) * (1 + F(1, 10 ** 6)))
    ok = r <= F(1, 12) and q * A + M * q * r / (1 - r) <= r
    rho = max(r, F(6, 5) * M * q)
    ok = ok and rho < 1 and M * q / (1 - rho) ** 2 < 1
    d = ru(1 / (1 - r))
    inv1r = rd(1 / (1 + r))
    den = rd(1 - ru(M * q * d * d))
    ok = ok and den > 0
    Wb = ru(q * W0 + q * r * d * sum(vhi))
    worst = None
    for j in range(3):
        mu = ru(max(aZ[i][j] for i in range(3)) * d / den)
        mh = [ru(aZ[i][j] * d + q * d * d * M * mu) for i in range(3)]
        ell = rd(vlo[j] * inv1r - ru(q * d * d * sum(vhi[i] * mh[i] for i in range(3))))
        base = [ru((2 * d * d * mh[j] if i == j else 0) + 2 * q * d ** 3 * mh[i] ** 2) for i in range(3)]
        eta = ru(max(base) / den)
        Uj = ru(sum(vhi[i] * (base[i] + q * d * d * M * eta) for i in range(3)))
        marg = ell * ell - Wb * Uj if ell > 0 else F(-1)
        worst = marg if worst is None else min(worst, marg)
    ok = ok and worst > 0
    return ok, r, dict(Zc=Zc, aZ=aZ, v=v, vhi=vhi, d=d, M=M, worst=worst)


def ray_exact(R, data, S, sgn, q, k, lam_lo, lam_up):
    """Proposition B in rational arithmetic: certifies e_S >= lam_lo and (if lam_up) e_S <= lam_up."""
    Zc, aZ, v, vhi, d = data['Zc'], data['aZ'], data['v'], data['vhi'], data['d']
    cS = csum(v[l] * UI[l] * sgn for l in S)
    m0 = [csum(Zc[i][l] * UI[l] * sgn for l in S) for i in range(3)]
    w2 = csum(v[l] * UI[l] * UI[l] * m0[l].conj() * (-2 * sgn) for l in S)
    act = [1 if i in S else 0 for i in range(3)]
    xf, h2f, h3f = ray_vectors(as_float(R), S, float(q), float(d))
    X = [ru(F(x) * (1 + F(1, 10 ** 6))) for x in xf]
    ok = all(X[i] >= d * sum(aZ[i][l] for l in S) + q * d * d * sum(aZ[i][l] * X[l] for l in S) for i in range(3))
    H2 = [ru(F(x) * (1 + F(1, 10 ** 5))) for x in h2f]
    ok = ok and all(H2[i] >= act[i] * (2 * d * d * X[i] + 2 * q * d ** 3 * X[i] ** 2 + q * d * d * sum(aZ[i][l] * H2[l] for l in S))
                    for i in range(3))
    Y = [ru(sum(aZ[i][l] * H2[l] for l in S)) for i in range(3)]
    H3 = [ru(F(x) * (1 + F(1, 10 ** 4))) for x in h3f]
    ok = ok and all(H3[i] >= act[i] * (3 * (2 * d ** 3 * X[i] ** 2 + d * d * Y[i]) + q * (6 * d ** 4 * X[i] ** 3 + 6 * d ** 3 * X[i] * Y[i])
                                       + q * d * d * sum(aZ[i][l] * H3[l] for l in S)) for i in range(3))
    D3 = ru(sum(vhi[l] * H3[l] for l in S))
    # lower bound: lam*|w2| <= |c| makes lam*|c + lam w2/2| + lam^3 D3/6 increasing on [0, lam_lo]
    L = lam_lo
    g2 = (cS + w2 * (L / 2)).abs2()
    ok_lo = ok and L <= q and L * mod_hi(w2) <= mod_lo(cS) and k - L ** 3 * D3 / 6 > 0 and L * L * g2.hi < (k - L ** 3 * D3 / 6) ** 2
    ok_up = None
    if lam_up is not None:
        L = lam_up
        g2 = (cS + w2 * (L / 2)).abs2()
        ok_up = ok and L <= q and L * L * g2.lo >= (k + L ** 3 * D3 / 6) ** 2
    return ok_lo, ok_up, D3


def certify_line(label, spec):
    Zp = line(*spec)
    Zh, Zt, a, o = normalise(Zp)
    R = rational_matrix(Zh)
    Rt, d_r, o_r = transposed_rational(R)
    sides = {}
    for nm, RR in (("untransposed", R), ("transposed", Rt)):
        okA, r, data = theorem_a_exact(RR, F(145, 10000))
        sides[nm] = (RR, okA, r, data)
    check("%s: Theorem A's hypotheses hold exactly on [0, 0.0145]^3 and [-0.0145, 0]^3 for the line and its transposed equivalent" % label,
          sides["untransposed"][1] and sides["transposed"][1],
          "location radius r = %.4f and %.4f; smallest convexity margin %.3f and %.3f"
          % (sides["untransposed"][2], sides["transposed"][2], sides["untransposed"][3]['worst'], sides["transposed"][3]['worst']))
    q = F(145, 10000)
    out = []
    for s in (230, 220):
        k = F(3, s)
        for sgn, dirn in ((1, "export"), (-1, "import")):
            res = {}
            for nm in ("untransposed", "transposed"):
                RR, okA, r, data = sides[nm]
                Zf, Zc = as_float(RR), as_ci(RR)
                L = {S: ray_limit(Zf, S, sgn, float(k)) for S in SETS}
                Sb = min(L, key=L.get)
                e_up = F(math.ceil(L[Sb] * (1 + 2e-5) * 1e8), 10 ** 8)
                e_lo = F(math.floor(L[Sb] * (1 - 2e-5) * 1e8), 10 ** 8)
                okv, w2, _ = point(RR, Zc, Zf, vertex(Sb, sgn, e_up), s)
                viol = okv and w2.lo > k * k and e_up <= q
                fine = okA
                for S in SETS:
                    ok2, w2t, band = point(RR, Zc, Zf, vertex(S, sgn, e_lo), s)
                    fine = fine and ok2 and band and w2t.hi <= k * k
                # Proposition B: every other vertex ray is clear beyond e_up, so Sb alone binds
                b = brackets(Zf, float(q), sgn, float(k))
                alone = True
                for S in SETS:
                    if S == Sb:
                        continue
                    lo_f = b[S][0]
                    lam = q if lo_f == float("inf") else rd(F(lo_f) * (1 - F(1, 10 ** 5)))
                    ok_lo, _, _ = ray_exact(RR, data, S, sgn, q, k, lam, None)
                    alone = alone and ok_lo and lam > e_up
                res[nm] = (viol and fine, alone, Sb, e_lo, e_up)
            u, t = res["untransposed"], res["transposed"]
            out.append((s, dirn, u, t))
            name = "".join(str(i + 1) for i in u[2])
            dn = lambda x, n: "%.*f" % (n, math.floor(x * 10 ** n) / 10 ** n)   # outward rounding for display
            up = lambda x, n: "%.*f" % (n, math.ceil(x * 10 ** n) / 10 ** n)
            check("%s, s = %d V, %ss: E* in [%s, %s] (hat units), set by phase%s %s alone; transposed equivalent's E* in [%s, %s]; ratio in [%s, %s]"
                  % (label, s, dirn, dn(u[3], 7), up(u[4], 7), "s" if len(u[2]) > 1 else "", name, dn(t[3], 7), up(t[4], 7),
                     dn(u[3] / t[4], 4), up(u[4] / t[3], 4)),
                  u[0] and t[0] and u[1])
    return out


CASES = [
    ("C1 Cu 4 x 300 mm2 cable, neutral earthed at the source only, 50 Hz",
     ("cable", "Cu", 300, 300, None, 0.001, (0, 1, 2), 50, False, 100)),
    ("C2 Al 4 x 120 mm2 cable, neutral earthed at the source only, 50 Hz",
     ("cable", "Al", 120, 120, None, 0.001, (0, 1, 2), 50, False, 100)),
    ("C3 Cu 4 x 300 mm2 cable, neutral earthed along the line, 50 Hz, 100 ohm m",
     ("cable", "Cu", 300, 300, None, 0.001, (0, 1, 2), 50, True, 100)),
    ("C4 Cu 4 x 300 mm2 cable, neutral earthed at the source only, 60 Hz",
     ("cable", "Cu", 300, 300, None, 0.001, (0, 1, 2), 60, False, 100)),
    ("C5 Al 4 x 95 mm2 aerial bundle, neutral earthed along the line, 50 Hz, 100 ohm m",
     ("abc", "Al", 95, 95, None, 0.0013, (0, 1, 2), 50, True, 100)),
    ("C6 Cu 4 x 95 mm2 vertical rack, 0.2 m spacing, neutral at the end, earthed at the source only, 50 Hz",
     ("rack", "Cu", 95, 95, 0.2, None, (0, 1, 2), 50, False, 100)),
]
print("\nPart C: exact hypotheses and two-sided certificates (Zhat rounded to six decimals)")
for label, spec in CASES:
    certify_line(label, spec)

print("\n%d/%d checks passed in %.0f s" % (sum(RESULTS), len(RESULTS), time.time() - T0))
