#!/usr/bin/env python3
"""Checks for REACTANCE.md (grid-envelopes): R1 with line reactance.

Standard library only.  Run:  python3 reactance.py   (a few seconds)

Model (THEOREM.md with every series resistance r replaced by Z = r(1 + i kappa),
kappa = X/R, theta = arctan kappa, and the shared return rho Z):
    z = u + gamma A h,  h_i = t_i/conj(z_i),  t_i = r P_i/s^2,  gamma = 1 + i kappa,
    A = I + rho 11^T,   w = u^T z,   N = s|w|/3 <= B.
With hat units t^ = |Z| P/s^2 = c t (c = |gamma|) and h^ = c h this is
    z = u + e^{i theta} A h^,  h^_i = t^_i/conj(z_i),  |w| = |u^T h^|.

Part A  exact rational arithmetic (fractions) for every numerical inequality of the
        proof in REACTANCE.md (hat units, |t^_i| <= q = 0.0141, 0 <= rho <= 1).
Part B  floating-point solves of the full three-phase model (illustration and
        cross-checks; not proofs).
Part C  interval-arithmetic certificates (rational endpoints, outward rounding):
        import limits at the reference point and the large-X/R counterexample.
"""
from fractions import Fraction as Fr
from math import isqrt, floor, ceil
import cmath, math, random

# ------------------------------------------------------------------ helpers
def sqrt_hi(x, n=1 << 64):
    x = Fr(x); v = x * n * n
    return Fr(isqrt(ceil(v)) + 1, n)

def sqrt_lo(x, n=1 << 64):
    x = Fr(x); v = x * n * n
    return Fr(isqrt(floor(v)), n)

checks = []
def check(name, ok, detail=""):
    checks.append(ok)
    print(f"  [{'ok' if ok else 'FAIL'}] {name}" + (f": {detail}" if detail else ""))

# ================================================================== Part A
print("Part A: exact rational checks (hat units, |t^_i| <= q = 0.0141, rho <= 1)")
q = Fr(141, 10000); rho = Fr(1); s3 = sqrt_hi(3)
# Sec 2 (identical to THEOREM.md because |e^{i theta}| = 1).
d = Fr(7, 100)
check("polydisc 0.07 maps into itself", 4 * q / (1 - d) <= d, f"4q/0.93 = {float(4*q/(1-d)):.6f}")
check("contraction constant below 0.066", 4 * q / (1 - d) ** 2 < Fr(66, 1000))
check("every root with |V| >= 200 V lies in the polydisc", 4 * q * Fr(6, 5) < d)
d1 = q * (1 / (1 - d) + rho * (2 + 3 * d / (1 - d)))
check("refined location radius <= 0.04655", d1 <= Fr(4655, 100000), f"{float(d1):.6f}")
mu, M = 1 - Fr(4655, 100000), 1 + Fr(4655, 100000)
check("phase voltages stay in [200, 260] V", 220 * mu >= 200 and 240 * M <= 260,
      f"[{float(220*mu):.2f}, {float(240*M):.2f}] V")
# Sec 3 corner reduction, every X/R.
a3 = 4 * q / mu ** 2
H1 = 1 / (mu * (1 - a3)); W1 = 1 / M - a3 * H1; Z1 = 2 * H1
H2 = (2 * Z1 / mu ** 2 + 6 * q * Z1 ** 2 / mu ** 3) / (1 - a3)
marg = W1 ** 2 - (3 * q / mu) * H2
check("coordinatewise convexity margin |w'|^2 - |w||w''| > 0", marg > 0,
      f"{float(W1**2):.4f} - {float(3*q/mu*H2):.4f} = {float(marg):.4f}")
# One-phase roots stay below m_max = 0.0152 for beta <= 3, any theta.
mmax = Fr(152, 10000)
root = sqrt_lo(1 - 9 * mmax ** 2)
check("export branch root below 0.0152", mmax * root > q)
check("import branch root below 0.0152", mmax * root - 3 * mmax ** 2 > q,
      f"nu(0.0152) >= {float(mmax*root - 3*mmax**2):.6f}")
check("import branch increasing", 1 - 18 * mmax ** 2 - 6 * mmax > 0)
# Sec 5 two-phase comparison constants (theta-free except the gap's cos theta).
rq = q / mu
db = 1 - Fr(1, 2) * (4 + 6 * rho + s3 * rho) * rq
Kb = (s3 / 2) / db                                   # |b| <= rho Kb |a|^2
KE = (1 + 3 * rho) * Kb * (2 * Kb * rho * rq + 2 * s3) / mu ** 3   # |E| <= rho KE |t^|^3
R0 = Fr(158, 10000)
check("W and the comparison root lie in the disc 0.0158",
      rq * (1 + s3 * Kb * rho * rq) <= R0 and mmax <= R0)
inj = 2 * (1 + 2 * rho) * R0
check("comparison map injective on that disc", inj < 1, f"2 beta' R0 = {float(inj):.4f}")
Ke = KE / (1 - inj)                                  # | |W| - m_{1+2rho} | <= rho Ke |t^|^3
b1, b2 = 1 + rho, 1 + 2 * rho
sig = (b1 + b2) * mmax / (2 * sqrt_lo(1 - b2 ** 2 * mmax ** 2))
den = (1 + 2 * b1 * mmax) * (1 + b2 * mmax) ** 2
cos3 = sqrt_lo(Fr(1, 10)); sin3sq = Fr(9, 10)        # X/R = 3
check("export ordering for X/R <= 3: Ke q den < cos - sig sin^2",
      Ke * q * den < cos3 - sig * sin3sq,
      f"{float(Ke*q*den):.4f} < {float(cos3 - sig*sin3sq):.4f}  (Ke = {float(Ke):.3f})")
check("import ordering for X/R <= 3: Ke q < cos", Ke * q < cos3,
      f"{float(Ke*q):.4f} < {float(cos3):.4f}")
print(f"  Part A: {sum(checks)}/{len(checks)} checks pass\n")
KE_float = float(Ke)

# ================================================================== Part B
w3 = cmath.exp(2j * math.pi / 3)
U = (1, w3 ** 2, w3)

def solve(t, rho, kappa, it=3000):
    """Fixed-point solve in ORIGINAL units t = rP/s^2 (contraction, so it converges)."""
    g = 1 + 1j * kappa
    z = list(U)
    for _ in range(it):
        h = [t[i] / z[i].conjugate() for i in range(3)]
        S = sum(h)
        zn = [U[i] + g * (h[i] + rho * S) for i in range(3)]
        dz = max(abs(zn[i] - z[i]) for i in range(3))
        z = zn
        if dz < 1e-18:
            break
    return z

def wabs(t, rho, kappa):
    z = solve(t, rho, kappa)
    return abs(sum(U[i] * z[i] for i in range(3)))

def m_one(th, beta, kappa):
    """|w| of the one-phase vertex (hat units) from the closed-form branches."""
    cth, sth = 1 / math.hypot(1, kappa), kappa / math.hypot(1, kappa)
    def f(m):
        r = math.sqrt(1 - beta * beta * m * m * sth * sth)
        return beta * m * m * cth + m * r - th if th >= 0 else m * r - beta * m * m * cth + th
    lo, hi = 0.0, 0.0152
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    return (lo + hi) / 2

qf = 0.0141
print("Part B: floating-point solves of the full model (hat units |t^| <= 0.0141)")
viol = 0; dev1 = 0.0; ratio = 0.0
for kappa in (0, 0.25, 0.5, 1, 2, 3):
    c = math.hypot(1, kappa)
    for rho_ in (0, 0.1, 0.5, 1.0):
        for j in range(1, 41):
            for sg in (1, -1):
                th = sg * qf * j / 40; t = th / c
                one = wabs((t, 0, 0), rho_, kappa); two = wabs((t, t, 0), rho_, kappa)
                dev1 = max(dev1, abs(one - m_one(th, 1 + rho_, kappa)))
                if rho_ > 0 and ((one <= two) if th > 0 else (one >= two)):
                    viol += 1
                if rho_ == 0 and abs(one - two) > 1e-15:
                    viol += 1
                if rho_ > 0:
                    ratio = max(ratio, abs(two - m_one(th, 1 + 2 * rho_, kappa)) / (rho_ * abs(th) ** 3))
print(f"  one-phase vertex vs closed form: max |difference| in |w| = {dev1:.1e}")
print(f"  ordering violations for X/R <= 3 (export: one phase worst; import: two phases"
      f" worst; tie at rho = 0): {viol}")
print(f"  max | |w_two| - m_(1+2rho)(t^) | / (rho |t^|^3) = {ratio:.2f}  (proved bound {KE_float:.2f})")
random.seed(1)
worst = math.inf
for _ in range(3000):
    kappa, rho_ = math.tan(random.uniform(0, 1.55)), random.uniform(0, 1)
    c = math.hypot(1, kappa)
    th = [random.uniform(-qf, qf) for _ in range(3)]
    jj = random.randrange(3)
    if abs(th[jj]) > qf - 2e-4:
        continue
    vals = []
    for dd in (-2e-4, 0, 2e-4):
        tt = list(th); tt[jj] += dd
        vals.append(wabs(tuple(x / c for x in tt), rho_, kappa) ** 2)
    worst = min(worst, (vals[0] - 2 * vals[1] + vals[2]) / 4e-8)
print(f"  random lines, X/R up to 48: min second difference of |w|^2 = {worst:.3f}"
      f"  (proved: >= {2*float(marg):.3f})")
# Third-order prediction of the import ordering flip, tested at large X/R.
agree = total = 0
for kappa in (5, 10, 20, 30, 50, 100, 300):
    c = math.hypot(1, kappa); co, si2 = 1 / c, kappa ** 2 / c ** 2
    for rho_ in (0.1, 0.5, 1.0):
        for frac in (0.25, 0.5, 0.75, 1.0):
            th = -qf * frac
            pred = 2 * co + th * ((4 + 3 * rho_) * si2 + (3 * rho_ - 4) * co ** 2)
            if abs(pred) < 0.1 * co:
                continue
            one = wabs((th / c, 0, 0), rho_, kappa); two = wabs((th / c, th / c, 0), rho_, kappa)
            total += 1
            agree += ((one - two) * th ** 3 * pred > 0)
print(f"  third-order sign rule for imports agrees with the full model in {agree}/{total} cases")
# Exports at large X/R: one phase stays worst in every solve.
ev = 0; emin = math.inf
for kappa in (3, 5, 10, 20, 30, 50, 100, 300):
    c = math.hypot(1, kappa)
    for rho_ in (0.1, 0.5, 1.0):
        for j in range(1, 21):
            th = qf * j / 20
            one = wabs((th / c, 0, 0), rho_, kappa); two = wabs((th / c, th / c, 0), rho_, kappa)
            ev += one <= two; emin = min(emin, (one - two) / (rho_ * th ** 3))
print(f"  exports, X/R 3 to 300: {ev} cases where two phases are worse;"
      f" min (|w_one| - |w_two|)/(rho t^3) = {emin:.2f}\n")

# Direct check of the two-phase identity W + e^{-i theta}(1+2rho)|W|^2 = t^ - e^{-i theta} E.
eps_ = cmath.exp(1j * math.pi / 3); ident = 0.0
for kappa in (0, 0.5, 1, 3, 30):
    c = math.hypot(1, kappa); e = (1 - 1j * kappa) / c
    for rho_ in (0.1, 1.0):
        for th in (qf, -qf, qf / 3):
            t = th / c
            # phases 2 and 3 active; multiply by -1 so their source phasors are e^{+-i pi/3}
            z = solve((0, t, t), rho_, kappa)
            hh = [c * t / z[i].conjugate() for i in (1, 2)]           # hat currents
            x1, x2 = -hh[0] / eps_, -hh[1] / eps_.conjugate()
            a, b = (x1 + x2) / 2, (x1 - x2) / 2
            W = a - 1j * math.sqrt(3) * b
            ab = a * b.conjugate()
            E = -(2 + 6 * rho_) * abs(b) ** 2 + 2 * math.sqrt(3) * (1 + 3 * rho_) * ab.imag \
                - 2j * math.sqrt(3) * (1 + rho_) * ab.real
            ident = max(ident, abs(W + e * (1 + 2 * rho_) * abs(W) ** 2 - th + e * E))
            assert abs(abs(W) - wabs((0, t, t), rho_, kappa)) < 1e-15
print(f"  two-phase identity residual over 30 cases: {ident:.1e}")
# Mixed-sign symmetric boxes (SIGNED.md's question) with reactance: floating point only.
import itertools
def signed_cap(rho_, kappa):
    def worst(L):
        return max((wabs(tuple(L * p for p in pat), rho_, kappa), pat)
                   for pat in itertools.product((-1, 0, 1), repeat=3))
    lo, hi = 0.0, qf
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if worst(mid)[0] < 3 / 230 else (lo, mid)
    return 230.0 ** 2 / 0.4 * lo, worst(hi)[1]
caps = [(kap, *signed_cap(1.0, kap)) for kap in (0, 0.25, 0.5, 1)]
print("  symmetric signed cap, rho = 1, r = 0.4 (W; worst corner): "
      + ", ".join(f"X/R {k_:g}: {L_:.5f} {p_}" for k_, L_, p_ in caps) + "\n")

# Reference point.
s, r, B = Fr(230), Fr(2, 5), Fr(1)
sf, rf, Bf = 230.0, 0.4, 1.0
k = 3 * Bf / sf
def Lplus(rho_, kappa):
    c = math.hypot(1, kappa); Z = rf * c; si = kappa / c
    return 3 * Bf * sf / Z * math.sqrt(1 - (3 * (1 + rho_) * Bf * si / sf) ** 2) \
        + 9 * (1 + rho_) * Bf ** 2 * rf / Z ** 2
def Lminus_one(rho_, kappa):
    c = math.hypot(1, kappa); Z = rf * c; si, co = kappa / c, 1 / c
    b = 1 + rho_
    return sf * sf / Z * (k * math.sqrt(1 - b * b * k * k * si * si) - b * k * k * co)
def Lminus_approx(rho_, kappa):
    return Lminus_one(2 * rho_, kappa)     # same formula with beta' = 1 + 2 rho
def crossing(pattern, rho_, kappa, sign):
    lo, hi = 0.0, qf
    for _ in range(80):
        mid = (lo + hi) / 2
        if wabs(tuple(sign * mid * p for p in pattern), rho_, kappa) < k:
            lo = mid
        else:
            hi = mid
    return sf * sf / rf * (lo + hi) / 2

# ================================================================== Part C
D = 1 << 110
class I:
    __slots__ = ("lo", "hi")
    def __init__(self, lo, hi=None):
        hi = lo if hi is None else hi
        self.lo = Fr(floor(Fr(lo) * D), D); self.hi = Fr(ceil(Fr(hi) * D), D)
    def __add__(a, b): b = b if isinstance(b, I) else I(b); return I(a.lo + b.lo, a.hi + b.hi)
    __radd__ = __add__
    def __sub__(a, b): b = b if isinstance(b, I) else I(b); return I(a.lo - b.hi, a.hi - b.lo)
    def __neg__(a): return I(-a.hi, -a.lo)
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
    def absmax(a): return max(abs(a.lo), abs(a.hi))
S3 = I(sqrt_lo(3), sqrt_hi(3))
UI = ((I(1), I(0)), (I(Fr(-1, 2)), -S3 * Fr(1, 2)), (I(Fr(-1, 2)), S3 * Fr(1, 2)))
def cmul(a, b): return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])
def cadd(a, b): return (a[0] + b[0], a[1] + b[1])
def csub(a, b): return (a[0] - b[0], a[1] - b[1])
def cabs_bounds(a):
    m2 = a[0].sq() + a[1].sq()
    return sqrt_lo(max(m2.lo, Fr(0))), sqrt_hi(m2.hi)

def certify(P, rho_, kappa):
    """Rigorous enclosure [lo, hi] of N = s|w|/3 (volts) for real powers P (watts)."""
    rho_, kappa = Fr(rho_), Fr(kappa)
    t = [r * Fr(p) / s ** 2 for p in P]
    zf = solve(tuple(float(x) for x in t), float(rho_), float(kappa))
    zh = [(I(Fr(v.real)), I(Fr(v.imag))) for v in zf]
    g = (I(1), I(kappa))
    h = []
    for i in range(3):
        m2 = zh[i][0].sq() + zh[i][1].sq()           # 1/conj(z) = z/|z|^2
        inv = m2.inv() * t[i]
        h.append((zh[i][0] * inv, zh[i][1] * inv))
    Sh = cadd(cadd(h[0], h[1]), h[2])
    R = Fr(0)
    for i in range(3):
        Ah = cadd(h[i], (Sh[0] * rho_, Sh[1] * rho_))
        F = cadd(UI[i], cmul(g, Ah))
        R = max(R, cabs_bounds(csub(F, zh[i]))[1])
    cmax = sqrt_hi(1 + kappa ** 2)
    tmax = max(abs(x) for x in t)
    zmin = min(cabs_bounds(zh[i])[0] for i in range(3))
    eps = 2 * R + Fr(1, 10 ** 30)
    muB = zmin - eps
    alpha = cmax * (1 + 3 * rho_) * tmax / muB ** 2
    assert alpha < 1 and R / (1 - alpha) <= eps, "certificate failed"
    eps = R / (1 - alpha)
    wz = cadd(cadd(cmul(UI[0], zh[0]), cmul(UI[1], zh[1])), cmul(UI[2], zh[2]))
    lo, hi = cabs_bounds(wz)
    return (s * (lo - 3 * eps) / 3, s * (hi + 3 * eps) / 3)

print("Reference point s = 230 V, r = 0.4 ohm, B = 1 V; limits in W per phase")
print("  X/R  rho   L+ exact  |Z|-subst  L- two-phase [certified bracket]   approx    one-phase")
for kappa in (0, Fr(1, 4), Fr(1, 2), 1, 3):
    for rho_ in (0, 1):
        kf = float(kappa); c = math.hypot(1, kf)
        lp = Lplus(rho_, kf)
        naive = 3 * Bf / (rf * c) * (sf + 3 * Bf * (1 + rho_))
        assert abs(crossing((1, 0, 0), rho_, kf, 1) - lp) < 1e-6
        if rho_ == 0:
            lm = Lminus_one(0, kf); br = "(rho = 0: closed form, tie)"
            assert abs(crossing((1, 1, 0), 0, kf, -1) - lm) < 1e-6
        else:
            lm = crossing((1, 1, 0), rho_, kf, -1)
            Llo, Lhi = Fr(floor(lm * 10 ** 6) - 1, 10 ** 6), Fr(ceil(lm * 10 ** 6) + 1, 10 ** 6)
            ok_lo = certify((-Llo, -Llo, 0), rho_, kappa)[1] < B and \
                certify((-Llo, 0, 0), rho_, kappa)[1] < B
            ok_hi = certify((-Lhi, -Lhi, 0), rho_, kappa)[0] > B
            check(f"import limit bracket X/R={kf:g}, rho={rho_}", ok_lo and ok_hi)
            br = f"[{float(Llo):.6f}, {float(Lhi):.6f}]"
        print(f"  {kf:4.2f} {rho_:4d} {lp:10.4f} {naive:10.4f}  {lm:10.4f} {br:28s}"
              f" {Lminus_approx(rho_, kf):9.4f} {Lminus_one(rho_, kf):10.4f}")

# Large X/R: the binding import corner changes.
print("\nCritical X/R at which the one- and two-phase import limits coincide (floating point)")
for rho_ in (0.1, 0.5, 1.0):
    lo, hi = 3.0, 200.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if crossing((1, 1, 0), rho_, mid, -1) < Lminus_one(rho_, mid):
            lo = mid
        else:
            hi = mid
    co = 1 / math.hypot(1, lo); pred = None
    print(f"  rho = {rho_}: X/R = {lo:.3f}")

print("\nCertified counterexample to 'two imports are worst' at X/R = 30, rho = 1")
kappa = 30
L1 = Lminus_one(1, 30.0)
Lc = Fr(floor(L1 * 10 ** 6) - 1, 10 ** 6); Ld = Fr(ceil(L1 * 10 ** 6) + 1, 10 ** 6)
one_c = certify((-Lc, 0, 0), 1, kappa); two_c = certify((-Lc, -Lc, 0), 1, kappa)
one_d = certify((-Ld, 0, 0), 1, kappa)
print(f"  at {float(Lc):.6f} W: one-phase N in [{float(one_c[0]):.9f}, {float(one_c[1]):.9f}] V,"
      f" two-phase N in [{float(two_c[0]):.9f}, {float(two_c[1]):.9f}] V")
print(f"  at {float(Ld):.6f} W: one-phase N in [{float(one_d[0]):.9f}, {float(one_d[1]):.9f}] V")
check("two-phase import corner strictly inside the limit while one phase reaches it",
      two_c[1] < one_c[0] and one_c[1] <= B and one_d[0] > B)
print(f"  so the import limit is the one-phase value, in [{float(Lc):.6f}, {float(Ld):.6f}] W;"
      f" the two-phase corner alone would allow {crossing((1,1,0),1,30.0,-1):.4f} W")
print(f"\nAll checks: {sum(checks)}/{len(checks)} pass")
