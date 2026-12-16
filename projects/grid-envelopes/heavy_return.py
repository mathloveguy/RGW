#!/usr/bin/env python3
"""HEAVY_RETURN checker: corners and the voltage band when the return coupling is up to
four times the phase impedance (|b| <= 4|a|), for boxes whose vertices satisfy N <= B.

Standard library only. Part A is exact rational arithmetic (every bound rounded upward),
Part B is floating point, Part C is rational interval arithmetic for the witness at |b| = 5|a|.
See HEAVY_RETURN.md for the statements and proofs.
"""
import cmath
import math
import random
import time
from fractions import Fraction as F

T0 = time.time()
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ((": " + detail) if detail else ""))


RHO = F(4)                 # |beta| = |b|/|a| <= RHO
Q = F(146, 10000)          # hat-unit domain |t_i| <= Q
KMAX = F(3, 220)           # k = 3B/s <= 3/220 (B <= 1 V, s >= 220 V)
DEN = 10 ** 15


def up(x):
    """Round a Fraction upward to the grid 1/DEN."""
    return F(-((-x.numerator * DEN) // x.denominator), DEN)


def fl(x):
    return float(x)


# ----------------------------------------------------------------------------------
print("Part A: exact rational bounds (rho = 4, q = 0.0146, k <= 3/220)")

# A1. Lemma 1: |s| + |l| <= 3q on the cube, where s = sum t_i and l = sum u_i^2 t_i.
# Proof in the note (3 t_i = s + 2 Re(conj(u_i^2) l)). Exact spot check: |l|^2 is rational.
def l2(t):
    return t[0] ** 2 + t[1] ** 2 + t[2] ** 2 - (t[0] * t[1] + t[0] * t[2] + t[1] * t[2])


rng = random.Random(20261218)
okA1 = True
tight = F(10)
for _ in range(4000):
    t = [Q * F(rng.randint(-1000, 1000), 1000) for _ in range(3)]
    if rng.random() < 0.3:
        t[rng.randrange(3)] = Q * rng.choice([-1, 1])
    s = abs(sum(t))
    if s > 3 * Q or (3 * Q - s) ** 2 < l2(t):
        okA1 = False
    if l2(t) > 0:
        tight = min(tight, (3 * Q - s) ** 2 / l2(t))
check("A1 Lemma 1 |s|+|l| <= 3q on 4000 rational points of the cube (equality on (q,q,q-x))",
      okA1 and (3 * Q - abs(Q + Q + (Q - F(1, 100)))) ** 2 == l2([Q, Q, Q - F(1, 100)]),
      "smallest (3q-|s|)^2/|l|^2 = %.4f" % fl(tight))

# A2. A-priori ball (as REDUCED_NEUTRAL Proposition 1 with |beta| <= 4, q = 0.0146).
R0 = F(6, 5) * Q * (1 + 3 * RHO)
phi0 = Q / (1 - R0) + RHO * (2 * Q + 3 * Q * R0 / (1 - R0))
lip0 = (1 + 3 * RHO) * Q / (1 - R0) ** 2
check("A2 a-priori ball: radius 1.2q(1+3rho) maps into itself and contracts",
      phi0 <= R0 and lip0 < 1, "R0 = %.5f, image radius %.5f, Lipschitz %.4f" % (fl(R0), fl(phi0), fl(lip0)))

# A3. Domain: a point with one active phase at |t| = q has |w| > 3/220.
# |w| = q/|z_1| and |z_1|^2 <= |z_1| + |1+beta| q, so |w| >= 2q/(1+sqrt(1+4(1+rho)q)).
x = 2 * Q / KMAX - 1
check("A3 a point with one phase at t = +-q and the others at 0 violates N <= B",
      x > 0 and x * x > 1 + 4 * (1 + RHO) * Q,
      "|w| >= %.6f > 3/220 = %.6f" % (2 * fl(Q) / (1 + math.sqrt(1 + 4 * (1 + fl(RHO)) * fl(Q))), fl(KMAX)))


def stepV(k, r):
    """Upper bound lambda on |l| at a vertex with |w| <= k whose root lies within r of u."""
    d = 1 / (1 - r)
    a = Q * Q * d * d
    Lmax = k + 3 * Q * r * d

    def h(L):
        return (L + a) / (1 - RHO * k)

    def P(L):
        return k + a + RHO * h(L) * (3 * Q - L + 3 * a + RHO * h(L) ** 2) - L
    hM = h(Lmax)
    dP = RHO / (1 - RHO * k) * (3 * Q + 3 * a + RHO * hM * hM) + 2 * RHO * RHO * hM * hM / (1 - RHO * k) - 1
    assert dP < 0 and RHO * k < 1
    if P(Lmax) >= 0:
        return Lmax
    lo, hi = 0.0, fl(Lmax)
    for _ in range(80):
        m = (lo + hi) / 2
        if fl(P(F(m))) > 0:
            lo = m
        else:
            hi = m
    lam = up(F(hi))
    while P(lam) > 0:
        lam += F(1, DEN)
    return min(lam, Lmax)


def stepB(L, r, iters=40):
    """Upper bounds H >= |S_h| and W >= |w| at every box point with |l| <= L, root within r."""
    d = 1 / (1 - r)
    a = Q * Q * d * d
    H = up(L + 3 * Q * r * d)
    W = H
    for _ in range(iters):
        assert RHO * H < 1
        W = min(W, up(L + a + RHO * H * (3 * Q - L + 3 * a + RHO * H * H)))
        assert RHO * W < 1
        H = min(H, up((L + a) / (1 - RHO * W)))
    return H, W


def chain(k):
    """Global a-posteriori bounds for every point of a box whose vertices have |w| <= k."""
    r = R0
    for _ in range(60):
        lam = stepV(k, r)
        H, W = stepB(lam, r)
        rn = up(Q / (1 - r) + RHO * H)
        if rn >= r:
            break
        r = rn
    lam = stepV(k, r)
    H, W = stepB(lam, r)
    return r, lam, H, W


def convex(r, L, H, W, La):
    """Lower bound for |w'|^2 - |w||w''| at box points with La <= |l| <= L (Proposition 3)."""
    d = 1 / (1 - r)
    a = Q * Q * d * d
    qd2 = Q * d * d
    C = RHO * H
    Qb = 3 * Q - La + 3 * a + RHO * H * H
    sig = L + 2 * (a + C * Qb) + 3 * Q * r * r * d * d
    sigu = min(3 * Q * d * d, 3 * Q - La + 6 * a + 2 * RHO * H * H + 3 * Q * r * r * d * d)
    den = 1 - RHO * sig - 3 * RHO * qd2 * qd2 / (1 - qd2)
    assert den > 0 and qd2 < 1
    S = d / ((1 - qd2) * den)
    gj = (d + qd2 * RHO * S) / (1 - qd2)
    gl = qd2 * RHO * S / (1 - qd2)
    wp = 1 / (1 + Q + C) - qd2 * (gj + 2 * gl) - RHO * S * sigu
    assert wp > 0
    mj = gj + RHO * S
    ml = gl + RHO * S
    SF = 2 * d * d * mj + 2 * Q * d ** 3 * (mj * mj + 2 * ml * ml)
    Sp = SF / ((1 - qd2) * den)
    wpp = SF + qd2 * (SF + 3 * qd2 * RHO * Sp) / (1 - qd2) + RHO * Sp * sigu
    return wp * wp - W * wpp, dict(wp=wp, wpp=wpp, sig=sig, sigu=sigu, S=S, W=W)


rS, lamS, HS, WS = chain(KMAX)
d_ = 1 / (1 - rS)
check("A4 a-posteriori location (Proposition 2): every box point has its root within r of u",
      rS < R0 and RHO * WS < 1 and RHO * HS < 1,
      "r = %.6f, lambda = %.6f, |S_h| <= %.6f, |w| <= %.6f" % (fl(rS), fl(lamS), fl(HS), fl(WS)))

M = 4
margins = []
infos = []
for i in range(M):
    La = lamS * i / M
    Lb = lamS * (i + 1) / M
    rr = rS
    for _ in range(60):
        Hb, Wb = stepB(Lb, rr)
        rn = up(Q / (1 - rr) + RHO * Hb)
        if rn >= rr:
            break
        rr = rn
    Hb, Wb = stepB(Lb, rr)
    mg, info = convex(rr, Lb, Hb, Wb, La)
    margins.append(mg)
    infos.append((rr, info))
mmin = min(margins)
for i in range(M):
    rr, inf = infos[i]
    print("     piece %d: |l| in [%.6f, %.6f], r = %.6f, |w| <= %.6f, |S| <= %.4f, |w'| >= %.4f, |w''| <= %.3f, margin %.4f"
          % (i + 1, fl(lamS * i / M), fl(lamS * (i + 1) / M), fl(rr), fl(inf['W']), fl(inf['S']), fl(inf['wp']), fl(inf['wpp']), fl(margins[i])))
check("A5 convexity (Proposition 3): |w'|^2 - |w||w''| > 0 on all four pieces of |l| in [0, lambda]",
      mmin > 0, "margins " + ", ".join("%.4f" % fl(m) for m in margins)
      + "; on the last piece |w'| >= %.4f, |w''| <= %.3f" % (fl(infos[-1][1]['wp']), fl(infos[-1][1]['wpp'])))
CONV = 2 * mmin   # lower bound for the second derivative of |w|^2


def volt(sa, sb):
    k = 3 / F(sa)
    r, lam, H, W = chain(k)
    d = 1 / (1 - r)
    a = Q * Q * d * d
    Hv = up((lam + a) / (1 - RHO * k))
    C = RHO * Hv
    return F(sb) * (1 + Q + C), F(sa) * (1 - Q * d - C)


vt = [volt(220, 239), volt(239, 240)]
check("A6 voltage band (Theorem, part 3): 200 < |V_i| < 260 V at every box point, 220 <= s <= 240",
      all(v[0] < 260 and v[1] > 200 for v in vt),
      "upper %.3f V (s <= 239), %.3f V (239 <= s <= 240); lower %.3f V" % (fl(vt[0][0]), fl(vt[1][0]), fl(min(v[1] for v in vt))))

# A7. Same chain at rho = 2 for comparison with REDUCED_NEUTRAL (informative, must also pass).
RHO_SAVE = RHO
RHO = F(2)
r2, lam2, H2, W2 = chain(KMAX)
m2 = min(convex(r2, lam2, H2, W2, F(0))[0], F(10))
RHO = RHO_SAVE
check("A7 the same chain closes in one piece at |b| <= 2|a| (consistency with REDUCED_NEUTRAL)",
      m2 > 0, "margin %.4f, r = %.5f" % (fl(m2), fl(r2)))

# ----------------------------------------------------------------------------------
print("\nPart B: floating-point solves of the full model")
om = cmath.exp(2j * math.pi / 3)
UF = [1, om ** 2, om]
qf = fl(Q)
kf = fl(KMAX)


def solve(t, zeta, beta):
    y = [1 + 0j] * 3
    for _ in range(4000):
        p = [1 / v.conjugate() for v in y]
        c = zeta * beta * sum(t[i] * UF[i] * p[i] for i in range(3))
        yn = [1 + c * UF[i].conjugate() + zeta * t[i] * p[i] for i in range(3)]
        if max(abs(yn[i] - y[i]) for i in range(3)) < 3e-16:
            return yn
        y = yn
    return y


def wy(y):
    return sum(UF[i] ** 2 * y[i] for i in range(3))


def rline(rng, rho=4.0):
    th = rng.uniform(0, math.pi / 2)
    ph = rng.uniform(0, 2 * math.pi)
    return cmath.exp(1j * th), rng.uniform(0.5 * rho, rho) * cmath.exp(1j * (ph - th))


# B1. identities (I1)-(I3) at random roots
rng = random.Random(7)
res = 0.0
for _ in range(300):
    zeta, beta = rline(rng)
    t = [rng.uniform(-qf, qf) for _ in range(3)]
    y = solve(t, zeta, beta)
    z = [UF[i] * y[i] for i in range(3)]
    p = [1 / v.conjugate() for v in z]
    e = [z[i] - UF[i] for i in range(3)]
    Sh = sum(t[i] * p[i] for i in range(3))
    c = zeta * beta * Sh
    ell = sum(UF[i] ** 2 * t[i] for i in range(3))
    s = sum(t)
    w = zeta * sum(UF[i] * t[i] * p[i] for i in range(3))
    Qq = sum(t[i] * UF[i] ** 2 * p[i] for i in range(3))
    i1 = Sh - (ell.conjugate() - zeta.conjugate() * sum(t[i] ** 2 * UF[i] * abs(p[i]) ** 2 for i in range(3)) - c.conjugate() * w / zeta)
    i2 = w / zeta - (ell - zeta.conjugate() * sum(t[i] ** 2 * UF[i] ** 2 * abs(p[i]) ** 2 for i in range(3)) - c.conjugate() * Qq)
    i3 = Qq - (s - zeta.conjugate() * sum(t[i] ** 2 * abs(p[i]) ** 2 for i in range(3)) - c.conjugate() * Sh)
    i4 = max(abs(e[i] - (zeta * t[i] * p[i] + c)) for i in range(3))
    res = max(res, abs(i1), abs(i2), abs(i3), i4, abs(w - wy(y)))
check("B1 identities (I1)-(I4) at 300 random roots with |b| <= 4|a|", res < 1e-14, "largest residual %.1e" % res)

# B2. boxes whose vertices satisfy |w| <= k: interior maxima, voltages, second differences
rng = random.Random(11)
nbox = 0
worst_excess = -1.0
d2min = 9.0
vmax = 0.0
vmin = 9.0
lam_seen = 0.0
while nbox < 400:
    zeta, beta = rline(rng)
    lo = [rng.uniform(-qf, qf) for _ in range(3)]
    hi = [min(qf, lo[i] + rng.uniform(0, 2 * qf)) for i in range(3)]
    verts = [[(lo, hi)[(m >> i) & 1][i] for i in range(3)] for m in range(8)]
    wv = []
    for v in verts:
        wv.append(abs(wy(solve(v, zeta, beta))))
    if max(wv) > kf:
        continue
    nbox += 1
    lam_seen = max(lam_seen, max(abs(sum(UF[i] ** 2 * v[i] for i in range(3))) for v in verts))
    for _ in range(6):
        t = [rng.uniform(lo[i], hi[i]) for i in range(3)]
        y = solve(t, zeta, beta)
        worst_excess = max(worst_excess, abs(wy(y)) - max(wv))
        vmax = max(vmax, max(abs(v) for v in y))
        vmin = min(vmin, min(abs(v) for v in y))
        j = rng.randrange(3)
        h = 2e-4
        tp = list(t)
        tm = list(t)
        tp[j] += h
        tm[j] -= h
        f0 = abs(wy(y)) ** 2
        fp = abs(wy(solve(tp, zeta, beta))) ** 2
        fm = abs(wy(solve(tm, zeta, beta))) ** 2
        d2min = min(d2min, (fp - 2 * f0 + fm) / h / h)
check("B2 400 boxes with feasible vertices: no interior point above the vertices",
      worst_excess <= 1e-15 and d2min > fl(CONV),
      "max excess %.1e; smallest second difference %.3f (proved %.3f); |V| in [%.2f, %.2f] V at s = 220 / 240; largest vertex |l| %.5f (proved %.5f)"
      % (worst_excess, d2min, fl(CONV), 220 * vmin, 240 * vmax, lam_seen, fl(lamS)))

# B3. derivative bounds: actual |w'| and |w''| on points with |l| <= lambda
rng = random.Random(13)
wpmin = 9.0
wppmax = 0.0
cnt = 0
while cnt < 600:
    zeta, beta = rline(rng)
    t = [rng.choice([-qf, qf, rng.uniform(-qf, qf)]) for _ in range(3)]
    if abs(sum(UF[i] ** 2 * t[i] for i in range(3))) > fl(lamS):
        continue
    cnt += 1
    j = rng.randrange(3)
    h = 1e-4
    vals = []
    for m in (-1, 0, 1):
        tt = list(t)
        tt[j] += m * h
        vals.append(wy(solve(tt, zeta, beta)))
    wpmin = min(wpmin, abs((vals[2] - vals[0]) / (2 * h)))
    wppmax = max(wppmax, abs((vals[2] - 2 * vals[1] + vals[0]) / h / h))
pwp = min(inf['wp'] for _, inf in infos)
pwpp = max(inf['wpp'] for _, inf in infos)
check("B3 derivative bounds hold with room on 600 points with |l| <= lambda",
      wpmin > fl(pwp) and wppmax < fl(pwpp),
      "|w'| >= %.4f (proved %.4f), |w''| <= %.3f (proved %.3f)" % (wpmin, fl(pwp), wppmax, fl(pwpp)))

# B4. observation: coordinatewise convexity on the whole cube at |b| = 4|a| (not proved)
rng = random.Random(17)
d2all = 9.0
for _ in range(500):
    zeta, beta = rline(rng)
    beta = 4 * beta / abs(beta)
    t = [rng.choice([-qf, qf, rng.uniform(-qf, qf)]) for _ in range(3)]
    j = rng.randrange(3)
    h = 2e-4
    vals = []
    for m in (-1, 0, 1):
        tt = list(t)
        tt[j] += m * h
        vals.append(abs(wy(solve(tt, zeta, beta))) ** 2)
    d2all = min(d2all, (vals[2] - 2 * vals[1] + vals[0]) / h / h)
check("B4 (observation) second differences stay positive on the whole cube at |b| = 4|a|",
      d2all > 0, "smallest %.3f over 500 points, infeasible ones included" % d2all)

# ----------------------------------------------------------------------------------
print("\nPart C: rational interval arithmetic for the witness at |b| = 5|a|")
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


S3 = I(F(1732050807568877293527446341505, 10 ** 30), F(1732050807568877293527446341506, 10 ** 30))
assert S3.lo ** 2 < 3 < S3.hi ** 2
OM = CI(I(F(-1, 2)), S3 * F(1, 2))
OM2 = OM.conj()
UI = [CI(I(F(1)), I(F(0))), OM2, OM]
BETA = CI(I(F(3)), I(F(4)))                      # zeta = 1, b = (3 + 4i)|a|, |b| = 5|a|
TW = [F(148, 10000), F(9, 10000), F(148, 10000)]  # domain q = 0.0148 for |b| <= 5|a|
y0 = solve([fl(x) for x in TW], 1, 3 + 4j)
z0 = [UF[i] * y0[i] for i in range(3)]
RAD = F(1, 10 ** 11)
X = [CI(I(F(z.real) - RAD, F(z.real) + RAD), I(F(z.imag) - RAD, F(z.imag) + RAD)) for z in z0]


def PhiI(X):
    p = [x.conj().inv() for x in X]
    Sh = CI(I(F(0)), I(F(0)))
    for i in range(3):
        Sh = Sh + p[i] * I(TW[i])
    c = BETA * Sh
    return [UI[i] + p[i] * I(TW[i]) + c for i in range(3)]


Y = PhiI(X)
inside = all(Y[i].re.within(X[i].re) and Y[i].im.within(X[i].im) for i in range(3))
wI = CI(I(F(0)), I(F(0)))
for i in range(3):
    wI = wI + UI[i] * X[i]
w2hi = wI.abs2().hi
z3lo = X[2].abs2().lo
q5 = F(148, 10000)
R5 = F(6, 5) * q5 * 16
ok5 = q5 / (1 - R5) + 5 * (2 * q5 + 3 * q5 * R5 / (1 - R5)) <= R5 and 16 * q5 / (1 - R5) ** 2 < 1
for i in range(3):   # the enclosure lies inside the ball of radius R5 around u, where the root is unique
    dv = X[i] - UI[i]
    ok5 = ok5 and dv.abs2().hi < R5 * R5
check("C1 witness at |b| = 5|a| (b = (3+4i)|a|, resistive phases, s = 240 V): N <= B but the unique root has |V_3| > 260 V",
      inside and ok5 and w2hi < F(1, 6400) and z3lo > F(169, 144),
      "N <= %.4f V, |V_3| >= %.3f V" % (80 * math.sqrt(fl(w2hi)), 240 * math.sqrt(fl(z3lo))))

print("\n%d/%d checks passed in %.0f s" % (sum(RESULTS), len(RESULTS), time.time() - T0))
