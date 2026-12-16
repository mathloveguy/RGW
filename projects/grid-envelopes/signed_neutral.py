#!/usr/bin/env python3
"""Checker for SIGNED_NEUTRAL.md (grid-envelopes): which mixed corner of the symmetric signed
box binds on a symmetric line V = s u + a I + b sum(I) with |b| <= 2|a|, and the sign inside
the band left open by SIGNED_RETURN.md.

Part A1 (exact rationals): the Taylor series in tau of the signed gap
D2 = |w(tau v)|^2 - |w(-tau v)|^2, v = (1, -1, -1), through tau^15 in the complexified model,
its first two coefficients in closed form, and coefficient sums weighted for |b/a| <= rho.
Part A2 (exact rationals): the complex polydisc, the Cauchy-Schwarz tail, the thresholds
for rho = 1, 3/2, 2 on the whole range and at the cap, and the cap location bound.
Part B (floating point): direct solves against every bound, the sign rules, the true band
and reference caps.
Standard library only. Runs in about one minute.
"""
import sys, math, cmath, random
from fractions import Fraction as F

checks = []
def check(name, ok, detail=""):
    checks.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))

q = F(145, 10000)          # range of normalized power, as in REDUCED_NEUTRAL.md
RHOS = (F(1), F(3, 2), F(2))

# ----------------------------------------------------------------------------------
# Part A1. Exact series (series class of phase_order.py / reduced_neutral.py).  Variables:
# t, zeta = a/|a| (with zeta * conj(zeta) = 1), beta = b/a and conj(beta) as an independent
# symbol.  A series is a dict {(e_t, e_z, e_zb, e_b, e_bb): (p, r)} meaning p + r*omega.
# The truncation order NMAX is read at call time, so the fixed-point iteration below raises
# it by one per step (each step fixes one more order).
# ----------------------------------------------------------------------------------
NMAX = 15
ZERO = (F(0), F(0))
def qmul(x, y):
    (p1, r1), (p2, r2) = x, y
    return (p1 * p2 - r1 * r2, p1 * r2 + r1 * p2 - r1 * r2)
def qconj(x): return (x[0] - x[1], -x[1])
def norm(k):
    m = min(k[1], k[2])
    return (k[0], k[1] - m, k[2] - m, k[3], k[4])
class S:
    def __init__(self, d=None):
        self.d = {k: v for k, v in (d or {}).items() if v != ZERO and k[0] <= NMAX}
    @staticmethod
    def c(v, k=(0, 0, 0, 0, 0)):
        if not isinstance(v, tuple): v = (F(v), F(0))
        return S({norm(k): v})
    def __add__(s, o):
        o = o if isinstance(o, S) else S.c(o); d = dict(s.d)
        for k, v in o.d.items():
            w = d.get(k, ZERO); d[k] = (w[0] + v[0], w[1] + v[1])
        return S(d)
    __radd__ = __add__
    def __neg__(s): return S({k: (-v[0], -v[1]) for k, v in s.d.items()})
    def __sub__(s, o): return s + (-(o if isinstance(o, S) else S.c(o)))
    def __rsub__(s, o): return (-s) + o
    def __mul__(s, o):
        o = o if isinstance(o, S) else S.c(o); d = {}
        for k1, v1 in s.d.items():
            for k2, v2 in o.d.items():
                if k1[0] + k2[0] > NMAX: continue
                k = norm(tuple(x + y for x, y in zip(k1, k2)))
                w = d.get(k, ZERO); m = qmul(v1, v2); d[k] = (w[0] + m[0], w[1] + m[1])
        return S(d)
    __rmul__ = __mul__
    def conj(s):  # complexified conjugation: z <-> zb, b <-> bb, omega -> omega^2, t fixed
        return S({norm((k[0], k[2], k[1], k[4], k[3])): qconj(v) for k, v in s.d.items()})
    def inv1(s):  # 1/s for s = 1 + O(t)
        e = s - 1
        assert all(k[0] >= 1 for k in e.d)
        r = S.c(1); p = S.c(1)
        for _ in range(NMAX):
            p = p * (-e); r = r + p
        return r
    def coeff(s, n): return {k[1:]: v for k, v in s.d.items() if k[0] == n}

T_ = S.c(1, (1, 0, 0, 0, 0)); Z = S.c(1, (0, 1, 0, 0, 0)); ZB = S.c(1, (0, 0, 1, 0, 0))
B_ = S.c(1, (0, 0, 0, 1, 0)); BB = S.c(1, (0, 0, 0, 0, 1))
OM = S.c((F(0), F(1))); OM2 = S.c((F(-1), F(-1)))
U = [S.c(1), OM2, OM]


T_ = S.c(1, (1, 0, 0, 0, 0)); Z = S.c(1, (0, 1, 0, 0, 0)); ZB = S.c(1, (0, 0, 1, 0, 0))
B_ = S.c(1, (0, 0, 0, 1, 0)); BB = S.c(1, (0, 0, 0, 0, 1))
OM = S.c((F(0), F(1))); OM2 = S.c((F(-1), F(-1)))
U = [S.c(1), OM2, OM]

print("Part A1: exact series of the signed gap through tau^15")
NFIN = NMAX
tv = [T_ * p for p in (1, -1, -1)]; y = [S.c(1)] * 3
for j in range(1, NFIN + 1):
    NMAX = j
    p = [yi.conj().inv1() for yi in y]
    c = Z * B_ * (tv[0] * U[0] * p[0] + tv[1] * U[1] * p[1] + tv[2] * U[2] * p[2])
    y = [1 + c * U[i].conj() + Z * tv[i] * p[i] for i in range(3)]
NMAX = NFIN
w = U[0] * U[0] * y[0] + U[1] * U[1] * y[1] + U[2] * U[2] * y[2]
Phi = w * w.conj()                                     # complexified |w(tau v)|^2
D2 = S({k: (2 * v[0], 2 * v[1]) for k, v in Phi.d.items() if k[0] % 2 == 1})   # Phi(tau) - Phi(-tau)

def rational(s): return all(v[1] == 0 for v in s.d.values())
def same(coeffdict, expr):
    e = {k[1:]: v for k, v in expr.d.items()}
    return e == coeffdict
check("Phi and D2 have rational coefficients", rational(Phi) and rational(D2))
check("every coefficient of D2 through tau^15 vanishes at b = 0 (degree >= 1 in beta, conj beta)",
      min(k[3] + k[4] for k in D2.d) >= 1)
check("Phi = 4 tau^2 + O(tau^3)", not Phi.coeff(0) and not Phi.coeff(1) and Phi.coeff(2) == {(0, 0, 0, 0): (F(4), F(0))})
G_ = Z * B_; GB = ZB * BB                              # gamma = zeta beta = b/|a| and its conjugate
check("tau^3 coefficient of D2 is 8(gamma + conj gamma) = 16 Re(b)/|a|", same(D2.coeff(3), 8 * (G_ + GB)))
# tau^5 coefficient: 16|gamma| (cos(phi_b) A + B) with
#   A = 1 + cos 2theta + 12|gamma|^2 - 6|gamma| cos(phi_b - theta) - 32|gamma|^2 cos^2 phi_b,
#   B = -3|gamma| cos theta - 5 sin(phi_b) sin 2theta,  zeta = e^{i theta}, gamma = |gamma| e^{i phi_b}.
Apoly = 1 + (Z * Z + ZB * ZB) * F(1, 2) + 12 * B_ * BB - 3 * (G_ * ZB + GB * Z) - 8 * (G_ + GB) * (G_ + GB)
E5 = 8 * (G_ + GB) * Apoly - 24 * B_ * BB * (Z + ZB) + 20 * (G_ - GB) * (Z * Z - ZB * ZB)
check("tau^5 coefficient of D2 equals 16|gamma|(cos(phi_b) A + B) exactly", same(D2.coeff(5), E5))
C5poly = (8 * (G_ + GB) - 24 * (ZB * G_ * G_ + Z * GB * GB) - 16 * (ZB * ZB * G_ + Z * Z * GB) + 24 * (Z * Z * G_ + ZB * ZB * GB)
          - 48 * B_ * BB * (Z + ZB) - 96 * B_ * BB * (G_ + GB) - 64 * (G_ * G_ * G_ + GB * GB * GB))
check("... and equals the seven-term form written in the note", same(D2.coeff(5), C5poly))

def wsum(s, n, rho, sub):
    return sum((abs(v[0]) + abs(v[1])) * rho ** (k[3] + k[4] - sub) for k, v in s.d.items() if k[0] == n)
Cn = {rho: {n: wsum(D2, n, rho, 1) for n in range(3, NFIN + 1, 2)} for rho in RHOS}   # |c_n| <= C_n |beta|
Pn = {rho: {n: wsum(Phi, n, rho, 0) for n in range(2, NFIN + 1)} for rho in RHOS}    # |a_n| <= P_n
for rho in RHOS:
    print(f"  rho = {float(rho):g}: C_n (n = 3..15 odd) = {[math.ceil(Cn[rho][n]) for n in range(3, 16, 2)]}")
TAB_C = {F(1): [16, 560, 35744, 2560016, 193144640, 15207519488, 1237820834432],
         F(3, 2): [16, 1032, 95312, 11448480, 1441232322, 192673390340, 26614397817469],
         F(2): [16, 1664, 205664, 38402912, 7209001376, 1470480830816, 307982551515680]}
check("weighted coefficient sums C_n are at most the integers tabulated in the note (exact for rho = 1, 2)",
      all(all(0 <= TAB_C[rho][i] - Cn[rho][n] < 1 for i, n in enumerate(range(3, 16, 2))) for rho in RHOS)
      and all([Cn[rho][n] for n in range(3, 16, 2)] == TAB_C[rho] for rho in (F(1), F(2))))

# ----------------------------------------------------------------------------------
# Part A2. Polydisc, tail and thresholds.
# Complexified system: y_i = 1 + c conj(u_i) + zeta t_i / y~_i, y~_i = 1 + c~ u_i + zeta~ t_i / y_i,
# c = zeta beta sum t_j u_j / y~_j, c~ = zeta~ beta~ sum t_j conj(u_j) / y_j, t = tau v,
# |tau| <= T, |zeta| = |zeta~| = 1, |beta|, |beta~| <= rho, |y_i - 1|, |y~_i - 1| <= R.
# ----------------------------------------------------------------------------------
print("\nPart A2: polydisc, Cauchy-Schwarz tail and thresholds (q = 0.0145)")
R = F(23, 50)
def setup(rho):
    T = F(math.floor(R * (1 - R) / (1 + 3 * rho) * 10000) - 1, 10000)   # image radius strictly below R
    selfmap = (1 + 3 * rho) * T / (1 - R); lip = (1 + 3 * rho) * T / (1 - R) ** 2
    Mw = T * (2 + 3 * R / (1 - R))         # |w|, |w~| on the polydisc: w = zeta tau sum u_i^2 v_i / y~_i
    return T, selfmap, lip, Mw
def eps7(tau, rho):        # |D2/(16|beta|tau^3) - cos(phi)(1 + tau^2 A) - tau^2 B| <= eps7
    T, _, _, Mw = setup(rho); x = tau / T
    tail = (2 * Mw ** 2 / rho) * x ** (NFIN + 2) / (1 - x * x)
    return (sum(Cn[rho][n] * tau ** n for n in range(7, NFIN + 1, 2)) + tail) / (16 * tau ** 3)
def tailpart(tau, rho):
    T, _, _, Mw = setup(rho); x = tau / T
    return (2 * Mw ** 2 / rho) * x ** (NFIN + 2) / (1 - x * x) / (16 * tau ** 3)
def Bstar(rho):            # max over theta of |cos theta| (3 rho + 10 |sin theta|), rounded up
    # h(s) = (1 - s^2)(3 rho + 10 s)^2 on [0, 1] increases up to the root s* of 20 s^2 + 3 rho s - 10 and then decreases
    f = lambda s: 20 * s * s + 3 * rho * s - 10
    lo, hi = F(0), F(1)
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    hmax = (1 - lo * lo) * (3 * rho + 10 * hi) ** 2
    b = F(math.ceil(math.sqrt(float(hmax)) * 10000) + 1, 10000)
    assert b * b >= hmax
    return b
def Astar(rho): return 2 + 6 * rho + 20 * rho ** 2
def cstar(tau, rho): return (tau ** 2 * Bstar(rho) + eps7(tau, rho)) / (1 - tau ** 2 * Astar(rho))
def gq(rho):               # G(+-tau) >= 2 g tau for 0 < tau <= q
    T, _, _, Mw = setup(rho); x = q / T
    low = 4 * q ** 2 - sum(Pn[rho][n] * q ** n for n in range(3, NFIN + 1)) - Mw ** 2 * x ** (NFIN + 1) / (1 - x)
    g = F(math.floor(math.sqrt(float(low / (4 * q ** 2))) * 10 ** 5) - 1, 10 ** 5)
    assert g * g * 4 * q ** 2 <= low
    return g
def xr(c): c = float(c); return math.sqrt(1 - c * c) / c

res = {}
for rho in RHOS:
    T, selfmap, lip, Mw = setup(rho)
    check(f"rho = {float(rho):g}: the complexified map sends the polydisc (R = 0.46, |tau| <= {float(T)}) into itself and contracts",
          selfmap < R and lip < 1 and q < T, f"image {float(selfmap):.4f}, Lipschitz {float(lip):.4f}")
    e7 = eps7(q, rho); cs = cstar(q, rho); g = gq(rho)
    res[rho] = {"T": T, "e7": e7, "cs": cs, "g": g, "B": Bstar(rho)}
    print(f"    B* = {float(Bstar(rho)):.4f}, A* = {float(Astar(rho)):g}, eps7(q) = {float(e7):.3e} (tail {float(tailpart(q, rho)):.1e}),"
          f" eps7(q)/q^2 = {float(e7 / q ** 2):.4f}")
    print(f"    whole range: c*(q) = {float(cs):.7f} (return X/R < {xr(cs):.0f}); g(q) = {float(g)}")
    for s in (220, 230):
        k = F(3, s); tm = k / (2 * g)
        assert tm <= q
        ct = cstar(tm, rho); res[rho][s] = (tm, ct, eps7(tm, rho) / tm ** 2)
        print(f"    cap at s = {s} V, B = 1 V: tau* <= {float(tm):.6f}, c* = {float(ct):.7f} (return X/R < {xr(ct):.0f}),"
              f" eps7/tau^2 = {float(eps7(tm, rho) / tm ** 2):.4f}")
check("thresholds on the whole range: c*(q) < 0.00163 (rho = 1), < 0.00207 (rho = 3/2), < 0.00285 (rho = 2)",
      res[F(1)]["cs"] < F(163, 100000) and res[F(3, 2)]["cs"] < F(207, 100000) and res[F(2)]["cs"] < F(285, 100000))
check("cap location: g(q) > 0.982 (rho = 1), > 0.972 (rho = 3/2), > 0.961 (rho = 2); tau* <= k/(2g) < q",
      res[F(1)]["g"] > F(982, 1000) and res[F(3, 2)]["g"] > F(972, 1000) and res[F(2)]["g"] > F(961, 1000))
CAPTAB = {(F(1), 220): 354, (F(3, 2), 220): 429, (F(2), 220): 519, (F(1), 230): 324, (F(3, 2), 230): 391, (F(2), 230): 472}
check("thresholds at the cap (B = 1 V): c* < 0.000354, 0.000429, 0.000519 at 220 V and 0.000324, 0.000391, 0.000472 at 230 V",
      all(res[rho][sv][1] < F(v, 10 ** 6) for (rho, sv), v in CAPTAB.items()))
check("old SIGNED_RETURN band 0.0315 (q = 0.0141, |b| <= |a|) is now below 0.00154",
      cstar(F(141, 10000), F(1)) < F(154, 100000), f"c*(0.0141) = {float(cstar(F(141, 10000), F(1))):.6f}")

# Band corollary at the cap: purely reactive return (cos phi_b = 0) with a phase angle in [0, pi/2):
# D2/(16|beta| tau^3) = -tau^2 cos(theta)(3|beta| + 10 sin theta) + R7, so EEI binds when
# cos(theta)(3|beta| + 10 sin theta) > eps7(tau)/tau^2 (increasing in tau, so tau* <= k/(2g) suffices).
e1 = res[F(1)][220][2]; e2 = res[F(2)][220][2]
check("cap, purely reactive return, resistive phase loop: EEI binds for 0.037 <= |b|/|a| <= 2",
      3 * F(37, 1000) > e1 and 3 * 1 > e2, f"needs 3|b/a| > {float(e1):.4f} (|b| <= |a|) and > {float(e2):.4f} (|a| < |b| <= 2|a|)")

# ----------------------------------------------------------------------------------
# Part B. Floating point.
# ----------------------------------------------------------------------------------
print("\nPart B: floating-point solves of the full model")
om = cmath.exp(2j * math.pi / 3); UF = [1, om ** 2, om]
def solve(t, zeta, beta):
    y = [1 + 0j] * 3
    for _ in range(500):
        p = [1 / v.conjugate() for v in y]
        c = zeta * beta * sum(t[i] * UF[i] * p[i] for i in range(3))
        yn = [1 + c * UF[i].conjugate() + zeta * t[i] * p[i] for i in range(3)]
        if max(abs(yn[i] - y[i]) for i in range(3)) < 1e-18: return yn
        y = yn
    return y
def wabs(t, zeta, beta):
    y = solve(t, zeta, beta); return abs(sum(UF[i] ** 2 * y[i] for i in range(3)))
def D2f(tau, zeta, beta): return wabs((tau, -tau, -tau), zeta, beta) ** 2 - wabs((-tau, tau, tau), zeta, beta) ** 2
def line(th, ph, g): return cmath.exp(1j * th), g * cmath.exp(1j * (ph - th))
def Af(th, ph, g): return 1 + math.cos(2 * th) + 12 * g * g - 6 * g * math.cos(ph - th) - 32 * g * g * math.cos(ph) ** 2
def Bf(th, ph, g): return -3 * g * math.cos(th) - 5 * math.sin(ph) * math.sin(2 * th)
def polyf(n, z, b):
    return sum((float(v[0]) + float(v[1]) * om) * z ** k[1] * z.conjugate() ** k[2] * b ** k[3] * b.conjugate() ** k[4]
               for k, v in D2.d.items() if k[0] == n).real
rng = random.Random(20261218)
qf = float(q)

mx = 0
for _ in range(300):
    th, ph, g = rng.uniform(-math.pi, math.pi), rng.uniform(-math.pi, math.pi), rng.uniform(0.01, 2)
    zeta, beta = line(th, ph, g)
    k5 = (math.cos(ph) - 3 * g * math.cos(2 * ph - th) - 2 * math.cos(ph - 2 * th) + 3 * math.cos(ph + 2 * th)
          - 6 * g * math.cos(th) - 12 * g * g * math.cos(ph) - 8 * g * g * math.cos(3 * ph))
    mx = max(mx, abs(polyf(5, zeta, beta) / (16 * g) - (math.cos(ph) * Af(th, ph, g) + Bf(th, ph, g))), abs(k5 - (math.cos(ph) * Af(th, ph, g) + Bf(th, ph, g))))
check("trigonometric forms of the tau^5 coefficient agree with the series at 300 random lines", mx < 1e-11, f"max difference {mx:.1e}")

mxe = 0
for _ in range(300):
    th, ph, g = rng.uniform(-math.pi, math.pi), rng.uniform(-math.pi, math.pi), rng.uniform(1, 2)
    zeta, beta = line(th, ph, g); tau = rng.uniform(0.006, qf)
    ser = sum(polyf(n, zeta, beta) * tau ** n for n in range(3, NFIN + 1, 2))
    mxe = max(mxe, abs(D2f(tau, zeta, beta) - ser) / (16 * g * tau ** 3))
check("series through tau^15 matches direct solves for 1 <= |b|/|a| <= 2", mxe < float(tailpart(q, F(2))),
      f"max |D2 - series|/(16|b/a| tau^3) = {mxe:.1e} <= proved tail {float(tailpart(q, F(2))):.1e}")

for rho in RHOS:
    worst = 0; worst5 = 0
    for _ in range(2500):
        th, ph, g = rng.uniform(-math.pi, math.pi), rng.uniform(-math.pi, math.pi), rng.uniform(0.1, float(rho))
        zeta, beta = line(th, ph, g); tau = qf * rng.choice((1, rng.uniform(0.4, 1)))
        r = D2f(tau, zeta, beta) / (16 * g * tau ** 3)
        r7 = r - math.cos(ph) * (1 + tau * tau * Af(th, ph, g)) - tau * tau * Bf(th, ph, g)
        worst = max(worst, abs(r7) / float(eps7(F(tau), rho)))
    check(f"remainder bound eps7 on 2,500 random lines with |b| <= {float(rho):g}|a| (tau in [0.4q, q])", worst <= 1,
          f"largest actual/bound {worst:.3f}")

bad = 0; n_out = 0; bad_in = 0; n_in = 0
for _ in range(3000):
    rho = rng.choice(RHOS); g = rng.uniform(0.1, float(rho)); th = rng.uniform(-math.pi, math.pi); tau = rng.uniform(0.3 * qf, qf)
    cs = float(cstar(F(tau), rho))
    if rng.random() < 0.5:
        cphi = rng.choice((1, -1)) * rng.uniform(cs * 1.0001, 3 * cs); out = True
    else:
        cphi = rng.uniform(-cs, cs); out = False
    ph = rng.choice((1, -1)) * math.acos(cphi); zeta, beta = line(th, ph, g)
    d = D2f(tau, zeta, beta); two = cphi * (1 + tau * tau * Af(th, ph, g)) + tau * tau * Bf(th, ph, g)
    if out:
        n_out += 1; bad += (d > 0) != (cphi > 0)
    elif abs(two) > float(eps7(F(tau), rho)):
        n_in += 1; bad_in += (d > 0) != (two > 0)
check(f"sign rule outside the band on {n_out} random lines: EII iff cos(arg b) > 0", bad == 0)
check(f"two-term rule inside the band on {n_in} random lines where it applies", bad_in == 0)

# Ties and the reversal antisymmetry for |b| = 2|a|
tz = max(abs(D2f(tau, 1j, 2.0)) for tau in (0.004, qf))
th, ph = 0.7, 1.9; zeta, beta = line(th, ph, 2.0)
anti = abs(D2f(qf, zeta, beta) + D2f(qf, -zeta.conjugate(), beta.conjugate()))
check("lossless line with |b| = 2|a| ties; reversal map flips the sign of D2", tz < 1e-15 and anti < 1e-15, f"{tz:.1e}, {anti:.1e}")

# True band: the largest |cos(arg b)| at which D2 changes sign, over a grid of phase angles and |b/a|.
def crossing(th, g, tau):
    f = lambda ph: D2f(tau, *line(th, ph, g))
    lo, hi = math.pi / 2 - 0.01, math.pi / 2 + 0.01
    if f(lo) * f(hi) > 0: return None
    for _ in range(45):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) * f(lo) > 0 else (lo, mid)
    return abs(math.cos(lo))
for rho in (F(1), F(2)):
    tb = max(crossing(th, g, qf) or 0 for th in [i * math.pi / 24 for i in range(-12, 13)] for g in (0.25 * float(rho), 0.5 * float(rho), float(rho)))
    check(f"true band at tau = q for |b| <= {float(rho):g}|a| lies inside the proved one", tb <= float(cstar(q, rho)),
          f"largest crossing |cos(arg b)| = {tb:.6f} on a 25 x 3 grid, proved {float(cstar(q, rho)):.6f}")

# Reference caps (s = 230 V, B = 1 V), W per phase, floating point.
def cap(za, zb, s=230.0, Bv=1.0):
    a, b = za, zb; zeta = a / abs(a); beta = b / a; k = 3 * Bv / s
    G = lambda tau: max(wabs((tau, -tau, -tau), zeta, beta), wabs((-tau, tau, tau), zeta, beta))
    lo, hi = 0.0, qf
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if G(mid) < k else (lo, mid)
    tau = lo; L = tau * s * s / abs(a)
    gE = wabs((tau, -tau, -tau), zeta, beta); gI = wabs((-tau, tau, tau), zeta, beta)
    return L, ("EII" if gE > gI else "EEI"), tau, zeta, beta
def zz(mag, xr_):
    return mag * (1 + 0j) if xr_ == 0 else (mag * 1j if xr_ is None else mag * complex(1, xr_) / math.hypot(1, xr_))
print("  reference signed caps, s = 230 V, B = 1 V (floating point):")
print("    |a|  phase X/R  |b|/|a|  return X/R    cap W   binds  proved")
for pa, pxr, rb, rxr in ((0.4, 0.25, 2, 0.25), (0.4, 1, 2, 1), (0.4, 3, 2, 3), (0.4, 3, 2, 30), (0.4, 0, 2, 100), (0.4, 0, 2, None), (0.4, 0, 1, None), (0.4, 1, 2, 1000)):
    za = zz(pa, pxr); zb = zz(pa * rb, rxr)
    L, who, tau, zeta, beta = cap(za, zb)
    th = cmath.phase(zeta); g = abs(beta); ph = cmath.phase(zeta * beta)
    rho = F(1) if g <= 1 + 1e-12 else F(2)
    tm, ctm, e7tm = res[rho][230]          # cap-level quantities at tau* <= k/(2 g0), s = 230 V
    if abs(math.cos(ph)) > float(ctm): pr = "yes (angle)" if (math.cos(ph) > 0) == (who == "EII") else "CONTRADICTION"
    elif abs(math.cos(ph)) < 1e-12:        # purely reactive return: sign of B decides when |B| > eps7/tau^2
        Bv = Bf(th, ph, g)
        pr = "yes (band rule)" if abs(Bv) > float(e7tm) and ((Bv > 0) == (who == "EII")) else "no"
    else: pr = "no"
    print(f"    {pa:.1f}  {('inf' if pxr is None else pxr)!s:>8}  {rb:7g}  {('inf' if rxr is None else rxr)!s:>10}  {L:9.3f}   {who}   {pr}")

print(f"\n{sum(checks)}/{len(checks)} checks pass")
sys.exit(0 if all(checks) else 1)
