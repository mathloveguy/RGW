#!/usr/bin/env python3
"""return_path.py: checker for RETURN_PATH.md (grid-envelopes, general symmetric line).

Model (THEOREM.md section 1 with a general symmetric line):
    V_i = s u_i + a I_i + b * sum_j I_j,   I_i = P_i / conj(V_i),
with complex a (phase loop) and b (return/coupling), Re a > 0, Re b >= 0, |b| <= |a|.
Hat units: t_i = |a| P_i / s^2, zeta = a/|a|, beta = b/a, gamma = zeta*beta = b/|a|.
Then z = V/s = u + zeta*(h + beta*sum(h)), h_i = t_i/conj(z_i), w = u^T z, N = s|w|/3.

Part A  exact rational arithmetic for every numerical inequality used in the proofs.
Part B  floating-point solves of the full three-phase model (illustration, not proof).
Part C  an interval-arithmetic certificate (rational endpoints, outward rounding).
Standard library only. Runs in well under a minute.
"""
import cmath
import math
import random
from fractions import Fraction as Fr
from math import isqrt, floor, ceil

def sqrt_hi(x, n=1 << 64):
    x = Fr(x)
    return Fr(isqrt(ceil(x * n * n)) + 1, n)

def sqrt_lo(x, n=1 << 64):
    x = Fr(x)
    return Fr(isqrt(floor(x * n * n)), n)

checks = []
def check(name, ok, detail=""):
    checks.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f"   ({detail})" if detail else ""))

# ================================================================== Part A
print("Part A: exact rational checks (hat units, |t_i| <= q = 0.0141, |b| <= |a|)")
q = Fr(141, 10000); bb = Fr(1); s3 = sqrt_hi(3)      # bb = |beta|, worst case 1
# THEOREM.md sections 2-3 only use |zeta| = 1, |1+beta| <= 2, |beta| <= 1, row sums <= 4.
d = Fr(7, 100)
check("polydisc 0.07 maps into itself", (1 + 3 * bb) * q / (1 - d) <= d)
check("contraction constant below 0.066", (1 + 3 * bb) * q / (1 - d) ** 2 < Fr(66, 1000))
check("every root with |V| >= 200 V lies in the polydisc", (1 + 3 * bb) * q * Fr(6, 5) < d)
d1 = q * (1 / (1 - d) + bb * (2 + 3 * d / (1 - d)))
check("refined location radius <= 0.04655", d1 <= Fr(4655, 100000), f"{float(d1):.6f}")
mu, M = 1 - Fr(4655, 100000), 1 + Fr(4655, 100000)
a3 = 4 * q / mu ** 2
H1 = 1 / (mu * (1 - a3)); W1 = 1 / M - a3 * H1; Z1 = 2 * H1
H2 = (2 * Z1 / mu ** 2 + 6 * q * Z1 ** 2 / mu ** 3) / (1 - a3)
marg = W1 ** 2 - (3 * q / mu) * H2
check("coordinatewise convexity margin |w'|^2 - |w||w''| > 0", marg > 0, f"{float(marg):.4f}")
# One-phase branches for any loop factor |Gamma| <= 3 (Re, |Im| <= 3).
mmax = Fr(152, 10000)
root = sqrt_lo(1 - 9 * mmax ** 2)
check("export branch: unique root below 0.0152", mmax * root > q)
check("import branch: unique root below 0.0152", mmax * root - 3 * mmax ** 2 > q)
check("import branch increasing on [0, 0.0152]", 1 - 18 * mmax ** 2 - 6 * mmax > 0)
# Two-phase comparison with complex beta: only the cross term of E changes.
rq = q / mu
db = 1 - Fr(1, 2) * (4 + 6 * bb + s3 * bb) * rq
Kb = (s3 / 2) / db                                    # |b_| <= |beta| Kb |a_|^2
Cx = sqrt_hi((1 + 3 * bb) ** 2 + (1 + bb) ** 2)       # Cauchy-Schwarz for the cross term
KE = Kb * ((2 + 6 * bb) * bb * Kb * rq + 2 * s3 * Cx) / mu ** 3
R0 = Fr(158, 10000)
check("W and the comparison root lie in the disc 0.0158",
      rq * (1 + s3 * Kb * bb * rq) <= R0 and mmax <= R0)
inj = 2 * (1 + 2 * bb) * R0
check("comparison map injective on that disc", inj < 1, f"2|1+2beta| R0 <= {float(inj):.4f}")
Ke = KE / (1 - inj)                                   # | |w_two| - m_G2 | <= |beta| Ke |t|^3
print(f"  constants: Kb = {float(Kb):.4f}, KE = {float(KE):.4f}, Ke = {float(Ke):.3f}, Ke*q = {float(Ke*q):.4f}")
cI = Fr(27, 100)
check("import ordering threshold: Ke q < 0.27 <= cos(arg b)", Ke * q < cI,
      f"{float(Ke*q):.4f} < 0.27; return X/R <= {float(sqrt_lo(1/cI**2 - 1)):.3f}")
sig5 = 5 * mmax / (2 * root)
den = (1 + 4 * mmax) * (1 + 3 * mmax) ** 2
cE = Fr(35, 100)
check("export ordering threshold: Ke q den < c - sig5 sqrt(1-c^2) at c = 0.35",
      Ke * q * den < cE - sig5 * sqrt_hi(1 - cE ** 2),
      f"{float(Ke*q*den):.4f} < {float(cE - sig5*sqrt_hi(1-cE**2)):.4f}; return X/R <= {float(sqrt_lo(1/cE**2-1)):.3f}")
print(f"  Part A: {sum(checks)}/{len(checks)} checks pass\n")
KEf, cIf, cEf = float(Ke), float(cI), float(cE)

# ================================================================== Part B
w3 = cmath.exp(2j * math.pi / 3)
U = (1, w3 ** 2, w3)
qf = 0.0141

def solve(t, zeta, beta, it=400):
    z = list(U)
    for _ in range(it):
        h = [t[i] / z[i].conjugate() for i in range(3)]
        S = sum(h)
        zn = [U[i] + zeta * (h[i] + beta * S) for i in range(3)]
        dz = max(abs(zn[i] - z[i]) for i in range(3))
        z = zn
        if dz < 1e-18:
            break
    return z

def wval(t, zeta, beta):
    z = solve(t, zeta, beta)
    return sum(U[i] * z[i] for i in range(3))

def wabs(t, zeta, beta):
    return abs(wval(t, zeta, beta))

def m_one(t, G):
    """Modulus root of x + conj(G)|x|^2 = t on [0, 0.0152] (one active phase, loop factor G)."""
    def f(m):
        r = math.sqrt(1 - (G.imag * m) ** 2)
        return G.real * m * m + m * r - t if t >= 0 else m * r - G.real * m * m + t
    lo, hi = 0.0, 0.0152
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    return (lo + hi) / 2

def line(pa, pb, mb):
    """Unit-|a| line: phase angle pa, return angle pb, |b|/|a| = mb."""
    zeta = cmath.exp(1j * pa); gam = mb * cmath.exp(1j * pb)
    return zeta, gam / zeta, gam

print("Part B: floating-point solves of the full model")
rng = random.Random(20261216)

# B1 reversal symmetry: (a, b, t) -> (-conj a, -conj b, -sigma t) keeps |w|.
mx = 0.0
for _ in range(300):
    zeta = cmath.exp(1j * rng.uniform(-1.5, 1.5)); gam = rng.uniform(0, 1) * cmath.exp(1j * rng.uniform(-3, 3))
    beta = gam / zeta
    z2 = -zeta.conjugate(); g2 = -gam.conjugate()
    T = [rng.uniform(-qf, qf) for _ in range(3)]
    mx = max(mx, abs(wabs(T, zeta, beta) - wabs([-T[0], -T[2], -T[1]], z2, g2 / z2)))
check("reversal symmetry |w(t;a,b)| = |w(-sigma t;-conj a,-conj b)| (300 random cases)", mx < 1e-13, f"max diff {mx:.1e}")

# B2 one-phase closed form and B3 two-phase identity with complex beta.
e1 = e2 = 0.0; ratio = 0.0
for _ in range(300):
    zeta, beta, gam = line(rng.uniform(0, math.pi / 2), rng.uniform(0, math.pi / 2), rng.uniform(0.01, 1))
    t = rng.choice((-1, 1)) * rng.uniform(1e-4, qf)
    e1 = max(e1, abs(wabs((t, 0, 0), zeta, beta) - m_one(t, zeta + gam)))
    z = solve((0, t, t), zeta, beta)                  # active phases u2, u3; rotate so they are e^{+-i pi/3}
    # rotate: multiply source by -1 maps (1, w^2, w) to (-1, e^{i pi/3}, e^{-i pi/3})
    h = [(0, t, t)[i] / z[i].conjugate() for i in range(3)]
    eps = cmath.exp(1j * math.pi / 3)
    x1 = -h[1] / eps; x2 = -h[2] / eps.conjugate()     # h = (-u) * x in the rotated frame
    A_, B_ = (x1 + x2) / 2, (x1 - x2) / 2
    Wv = A_ - 1j * math.sqrt(3) * B_
    cb = beta.conjugate()
    E = -(2 + 6 * cb) * abs(B_) ** 2 + 2 * math.sqrt(3) * (1 + 3 * cb) * (A_ * B_.conjugate()).imag \
        - 2j * math.sqrt(3) * (1 + cb) * (A_ * B_.conjugate()).real
    G2 = zeta * (1 + 2 * beta)
    e2 = max(e2, abs(Wv + G2.conjugate() * abs(Wv) ** 2 - t + zeta.conjugate() * E),
             abs(abs(Wv) - wabs((0, t, t), zeta, beta)))
    ratio = max(ratio, abs(wabs((t, t, 0), zeta, beta) - m_one(t, G2)) / (abs(beta) * abs(t) ** 3))
check("one-phase vertex equals the closed form (300 random lines)", e1 < 1e-13, f"max diff {e1:.1e}")
check("two-phase identity with complex beta, and |W| = |w| (300 random lines)", e2 < 1e-15, f"max residual {e2:.1e}")
check("two-phase bound | |w_two| - m_G2 | <= |beta| Ke |t|^3", ratio <= KEf,
      f"largest observed ratio {ratio:.2f} vs proved {KEf:.2f}")

# B4 ordering inside the proved region: random lines and powers.
viol = 0
for _ in range(400):
    pa = rng.uniform(0, math.pi / 2); mb = rng.uniform(0.01, 1)
    zeta, beta, _ = line(pa, rng.uniform(0, math.acos(cIf)), mb)
    t = -rng.uniform(1e-4, qf)
    viol += wabs((t, t, 0), zeta, beta) <= wabs((t, 0, 0), zeta, beta)
    zeta, beta, _ = line(pa, rng.uniform(0, math.acos(cEf)), mb)
    t = rng.uniform(1e-4, qf)
    viol += wabs((t, 0, 0), zeta, beta) <= wabs((t, t, 0), zeta, beta)
check("ordering theorem region: 800 random cases, no violation", viol == 0, f"{viol} violations")

# B5 expansions: |w1|^2 - |w2|^2 = 2 Re(gamma) t^3 + (3|gamma|^2 - 4 Re(zeta gamma)) t^4 + O(t^5)
#     and signed  |w(t,-t,-t)| - |w(-t,t,t)| = 4 Re(gamma) t^2 + O(t^3).
def fit(ts, ys, n):
    A = [[sum(t ** (i + j) for t in ts) for j in range(n)] for i in range(n)]
    v = [sum(y * t ** i for t, y in zip(ts, ys)) for i in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            f = A[j][i] / A[i][i]
            A[j] = [A[j][k] - f * A[i][k] for k in range(n)]; v[j] -= f * v[i]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (v[i] - sum(A[i][k] * x[k] for k in range(i + 1, n))) / A[i][i]
    return x
e3 = e4 = e5 = 0.0
ts = [s * k * 1e-3 for k in (1, 2, 3, 4) for s in (1, -1)]
for _ in range(10):
    zeta, beta, gam = line(rng.uniform(0, math.pi / 2), rng.uniform(0, math.pi / 2), rng.uniform(0.1, 1))
    ys = [(wabs((t, 0, 0), zeta, beta) ** 2 - wabs((t, t, 0), zeta, beta) ** 2) / t ** 3 for t in ts]
    c = fit(ts, ys, 4)
    e3 = max(e3, abs(c[0] - 2 * gam.real)); e4 = max(e4, abs(c[1] - (3 * abs(gam) ** 2 - 4 * (zeta * gam).real)))
    tp = [k * 1e-3 for k in (1, 2, 3, 4, 5, 6)]
    ys = [(wabs((t, -t, -t), zeta, beta) - wabs((-t, t, t), zeta, beta)) / t ** 2 for t in tp]
    e5 = max(e5, abs(fit(tp, ys, 3)[0] - 4 * gam.real))
check("t^3 and t^4 coefficients of |w_one|^2 - |w_two|^2 (10 random lines)", e3 < 1e-6 and e4 < 1e-3,
      f"max errors {e3:.1e}, {e4:.1e}")
check("leading coefficient 4 Re(gamma) of the signed difference (10 random lines)", e5 < 1e-4, f"max error {e5:.1e}")

# B6 exports for every return angle, and where the import ordering flips.
bad = 0; worst = 1e9
for _ in range(400):
    zeta, beta, gam = line(rng.uniform(0, math.pi / 2), rng.uniform(0, math.pi / 2), rng.uniform(0.01, 1))
    t = rng.uniform(1e-4, qf)
    dlt = wabs((t, 0, 0), zeta, beta) - wabs((t, t, 0), zeta, beta)
    bad += dlt <= 0; worst = min(worst, dlt / t ** 3)
print(f"  exports, any return angle: {bad} of 400 random cases with two phases worse"
      f" (min (|w1|-|w2|)/t^3 = {worst:.3f}); not proved beyond cos(arg b) >= 0.35")

def tau_one(k, G):
    return k * math.sqrt(1 - (G.imag * k) ** 2) - G.real * k * k
def tau_two(k, zeta, beta):
    lo, hi = 0.5 * k, 1.2 * k
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if wabs((-mid, -mid, 0), zeta, beta) < k else (lo, mid)
    return (lo + hi) / 2
def flip_gap(k, pa, pb, mb):
    zeta, beta, gam = line(pa, pb, mb)
    return tau_two(k, zeta, beta) - tau_one(k, zeta + gam)   # > 0: one phase binds the import limit
k = 3 / 230
print(f"  critical return X/R above which one phase binds the import limit (k = 3B/s = 3/230)")
print(f"    phase X/R  |b|/|a|   numeric  leading order")
crit_min = 1e9
for pxr in (0, 1, 3, 10, 30, 1e9):
    pa = math.atan(pxr)
    for mb in (0.25, 0.5, 1.0):
        lo, hi = 1.0, math.pi / 2 - 1e-9
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (lo, mid) if flip_gap(k, pa, mid, mb) > 0 else (mid, hi)
        x = 1.5
        for _ in range(200):
            x = math.acos(min(1.0, (k / 2) * (3 * mb - 4 * math.cos(pa + x))))
        crit_min = min(crit_min, math.tan(lo))
        print(f"    {('inf' if pxr > 1e8 else f'{pxr:g}'):>9s} {mb:7.2f} {math.tan(lo):9.3f} {math.tan(x):9.3f}")
# B7 reference limits in watts (s = 230 V, B = 1 V, |a| = 0.4 ohm, |b| = |a|).
def crossing(pattern, zeta, beta, sign):
    lo, hi = 0.0, 0.0141
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if wabs([sign * mid * p for p in pattern], zeta, beta) < k else (lo, mid)
    return (lo + hi) / 2 * 230 ** 2 / 0.4
print("  reference limits (W per phase), s = 230 V, B = 1 V, |a| = 0.4 ohm, |b| = |a|")
print("    phase X/R  return X/R   export: 1-ph  2-ph | import: 1-ph  2-ph  -> limit")
for pxr, rxr in ((0, 0), (3, 3), (3, 0), (10, 0), (100, 0), (30, 30), (0, 100)):
    zeta, beta, gam = line(math.atan(pxr), math.atan(rxr), 1.0)
    e1_, e2_ = crossing((1, 0, 0), zeta, beta, 1), crossing((1, 1, 0), zeta, beta, 1)
    i1_, i2_ = crossing((1, 0, 0), zeta, beta, -1), crossing((1, 1, 0), zeta, beta, -1)
    print(f"    {pxr:9g} {rxr:11g}   {e1_:11.4f} {e2_:8.4f} | {i1_:11.4f} {i2_:8.4f}  -> {min(e1_,e2_):9.4f} / {min(i1_,i2_):9.4f}")
check("no import flip below return X/R 21 in the table", crit_min > 21, f"smallest critical value {crit_min:.3f}")
print(f"  Part B: {sum(checks)}/{len(checks)} checks pass so far\n")

# ================================================================== Part C
print("Part C: interval certificate, s = 230 V, B = 1 V, a = 0.4 ohm (resistive phase loop),")
print("        b = 0.4 (800 + 79998 i)/80002 ohm (|b| = |a|, return X/R = 99.9975)")
D = 1 << 110
class I:
    __slots__ = ("lo", "hi")
    def __init__(self, lo, hi=None):
        hi = lo if hi is None else hi
        self.lo = Fr(floor(Fr(lo) * D), D); self.hi = Fr(ceil(Fr(hi) * D), D)
    def __add__(a, b): b = b if isinstance(b, I) else I(b); return I(a.lo + b.lo, a.hi + b.hi)
    __radd__ = __add__
    def __sub__(a, b): b = b if isinstance(b, I) else I(b); return I(a.lo - b.hi, a.hi - b.lo)
    def __mul__(a, b):
        b = b if isinstance(b, I) else I(b)
        p = (a.lo * b.lo, a.lo * b.hi, a.hi * b.lo, a.hi * b.hi)
        return I(min(p), max(p))
    __rmul__ = __mul__
    def sq(a):
        lo, hi = sorted((abs(a.lo), abs(a.hi)))
        return I(0 if a.lo <= 0 <= a.hi else lo * lo, hi * hi)
    def inv(a):
        assert a.lo > 0
        return I(1 / a.hi, 1 / a.lo)
S3 = I(sqrt_lo(3), sqrt_hi(3))
UI = ((I(1), I(0)), (I(Fr(-1, 2)), S3 * Fr(-1, 2)), (I(Fr(-1, 2)), S3 * Fr(1, 2)))
def cmul(x, y): return (x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0])
def cadd(x, y): return (x[0] + y[0], x[1] + y[1])
def csub(x, y): return (x[0] - y[0], x[1] - y[1])
def cabs_bounds(x):
    m2 = x[0].sq() + x[1].sq()
    return sqrt_lo(max(m2.lo, Fr(0))), sqrt_hi(m2.hi)

s = Fr(230); B = Fr(1)
a_ohm = (Fr(2, 5), Fr(0))
b_ohm = (Fr(2, 5) * Fr(800, 80002), Fr(2, 5) * Fr(79998, 80002))
abs_a = Fr(2, 5); abs_b = Fr(2, 5)                     # 800^2 + 79998^2 = 80002^2 exactly
assert 800 ** 2 + 79998 ** 2 == 80002 ** 2

def certify(P):
    """Rigorous enclosure [lo, hi] of N = s|w|/3 (volts) for real powers P (watts)."""
    p = [Fr(x) / s ** 2 for x in P]                    # z = u + a h + b sum h, h_i = p_i / conj z_i
    zeta_f = complex(float(a_ohm[0]), float(a_ohm[1])) / float(abs_a)
    beta_f = complex(float(b_ohm[0]), float(b_ohm[1])) / complex(float(a_ohm[0]), float(a_ohm[1]))
    zf = solve(tuple(float(abs_a * x) for x in p), zeta_f, beta_f)
    zh = [(I(Fr(v.real)), I(Fr(v.imag))) for v in zf]
    h = []
    for i in range(3):
        inv = (zh[i][0].sq() + zh[i][1].sq()).inv() * p[i]
        h.append((zh[i][0] * inv, zh[i][1] * inv))
    Sh = cadd(cadd(h[0], h[1]), h[2])
    aI = (I(a_ohm[0]), I(a_ohm[1])); bI = (I(b_ohm[0]), I(b_ohm[1]))
    R = Fr(0)
    for i in range(3):
        F = cadd(UI[i], cadd(cmul(aI, h[i]), cmul(bI, Sh)))
        R = max(R, cabs_bounds(csub(F, zh[i]))[1])
    pmax = max(abs(x) for x in p)
    zmin = min(cabs_bounds(zh[i])[0] for i in range(3))
    eps = 2 * R + Fr(1, 10 ** 30)
    alpha = (abs_a + 3 * abs_b) * pmax / (zmin - eps) ** 2
    assert alpha < 1 and R / (1 - alpha) <= eps, "certificate failed"
    eps = R / (1 - alpha)
    wz = cadd(cadd(cmul(UI[0], zh[0]), cmul(UI[1], zh[1])), cmul(UI[2], zh[2]))
    lo, hi = cabs_bounds(wz)
    return (s * (lo - 3 * eps) / 3, s * (hi + 3 * eps) / 3)

kf = 3.0 / 230
G1 = complex(1 + 800 / 80002, 79998 / 80002)
L1 = tau_one(kf, G1) * 230 ** 2 / 0.4                 # one-phase import limit, watts
Lc = Fr(floor(L1 * 10 ** 6) - 1, 10 ** 6); Ld = Fr(ceil(L1 * 10 ** 6) + 1, 10 ** 6)
check("hat-unit domain: |a| P / s^2 <= q at the bracket", abs_a * Ld / s ** 2 <= q,
      f"{float(abs_a*Ld/s**2):.5f}")
one_c = certify((-Lc, 0, 0)); two_c = certify((-Lc, -Lc, 0)); one_d = certify((-Ld, 0, 0))
print(f"  at {float(Lc):.6f} W: one-phase N in [{float(one_c[0]):.9f}, {float(one_c[1]):.9f}] V,"
      f" two-phase N in [{float(two_c[0]):.9f}, {float(two_c[1]):.9f}] V")
print(f"  at {float(Ld):.6f} W: one-phase N in [{float(one_d[0]):.9f}, {float(one_d[1]):.9f}] V")
check("import limit set by one phase although the phase conductor is purely resistive",
      two_c[1] < one_c[0] and one_c[1] <= B and one_d[0] > B)
zeta_c = 1 + 0j; beta_c = complex(800, 79998) / 80002
L2 = tau_two(kf, zeta_c, beta_c) * 230 ** 2 / 0.4
print(f"  import limit in [{float(Lc):.6f}, {float(Ld):.6f}] W; the two-phase corner alone would allow {L2:.4f} W")
print(f"\nAll checks: {sum(checks)}/{len(checks)} pass")
