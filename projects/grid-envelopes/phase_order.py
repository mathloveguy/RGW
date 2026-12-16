#!/usr/bin/env python3
"""Checker for PHASE_ORDER.md (grid-envelopes): which vertex sets the limit, one active
phase or two, for a symmetric line V = s u + a I + b sum(I) with |b| <= |a|.

Part A (exact rationals): Taylor series of the one-minus-two-phase gap to order t^11,
the exact linear part in beta, Cauchy tail bounds, the export theorem, the uniform
import corollary and the monotonicity lemma.
Part B (floating point): the series against direct solves; orderings on random lines;
the import flip table of RETURN_PATH.md against the certified brackets.
Part C (rational interval arithmetic): certified vertex orderings on both sides of
each tabulated import flip.
Standard library only. Runs in about one minute (the exact series take most of it).
"""
import sys, math, cmath, random
from fractions import Fraction as F

checks = []
def check(name, ok, detail=""):
    checks.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))

# ----------------------------------------------------------------------------------
# Part A. Exact series.  Variables: t (real power, hat units), zeta = a/|a| (|zeta| = 1),
# beta = b/a and its conjugate treated as an independent symbol (complexified model).
# A series is a dict {(e_t, e_z, e_zb, e_b, e_bb): (p, r)} meaning p + r*omega, with
# omega^2 = -1 - omega and z*zb = 1.
# ----------------------------------------------------------------------------------
NMAX = 11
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

def vertex_w2(pattern):
    """|w|^2 (complexified: w * w*) for powers t*pattern, offset form y_i = conj(u_i) z_i:
    y_i = 1 + c conj(u_i) + zeta t_i / y*_i,  c = zeta beta sum_j t_j u_j / y*_j,  w = sum u_i^2 y_i."""
    t = [T_ * p for p in pattern]; y = [S.c(1)] * 3
    for _ in range(NMAX + 1):
        p = [yi.conj().inv1() for yi in y]
        c = Z * B_ * (t[0] * U[0] * p[0] + t[1] * U[1] * p[1] + t[2] * U[2] * p[2])
        y = [1 + c * U[i].conj() + Z * t[i] * p[i] for i in range(3)]
    w = U[0] * U[0] * y[0] + U[1] * U[1] * y[1] + U[2] * U[2] * y[2]
    return w * w.conj()

print("Part A: exact series to order t^11 and rational bounds")
W1 = vertex_w2((1, 0, 0)); W2 = vertex_w2((1, 1, 0)); Ed = W1 - W2
y0 = S.c(1)
for _ in range(NMAX + 1):
    y0 = 1 + Z * T_ * y0.conj().inv1()
P0 = y0.conj().inv1() * y0.inv1()                     # P = 1/|y0|^2, decoupled one-phase vertex
ReG = (Z * B_ + ZB * BB) * F(1, 2); ReB = (B_ + BB) * F(1, 2)
Lin = 2 * T_ * T_ * T_ * P0 * P0 * (ReG + 2 * T_ * P0 * ReB) * (1 - T_ * T_ * P0 * P0).inv1()
Nn = Ed - Lin

def rational(s): return all(v[1] == 0 for v in s.d.values())
check("gap and both vertices have rational coefficients (no omega part)", rational(Ed) and rational(W2))
check("gap vanishes through t^2 and its t^3 term is 2 Re(zeta beta)",
      all(not Ed.coeff(n) for n in range(3)) and Ed.coeff(3) == {(1, 0, 1, 0): (F(1), F(0)), (0, 1, 0, 1): (F(1), F(0))})
mindeg = min(k[3] + k[4] for k in Nn.d)
check("N = gap - Lin has no term of degree < 2 in (beta, conj beta) through t^11", mindeg >= 2, f"lowest degree {mindeg}")
check("N starts with 3 |beta|^2 t^4", all(not Nn.coeff(n) for n in range(4)) and Nn.coeff(4) == {(0, 0, 1, 1): (F(3), F(0))})
N5 = Nn.coeff(5)
N5_expected = {(0, 1, 0, 2): -3, (0, 1, 1, 1): -9, (0, 1, 1, 2): -12, (0, 3, 0, 3): -2,
               (1, 0, 1, 1): -9, (1, 0, 2, 0): -3, (1, 0, 2, 1): -12, (3, 0, 3, 0): -2}
check("t^5 term of N: -6Re(zeta b^2) - 18|b|^2 Re zeta - 24|b|^2 Re(zeta b) - 4Re(zeta^3 b^3)",
      N5 == {k: (F(v), F(0)) for k, v in N5_expected.items()})
A = {n: sum(abs(v[0]) + abs(v[1]) for v in Nn.coeff(n).values()) for n in range(4, NMAX + 1)}
Bc = {n: sum(abs(v[0]) + abs(v[1]) for v in W2.coeff(n).values()) for n in range(0, NMAX + 1)}
print("  A_n = sum of |coefficients| of N at t^n:", {n: int(A[n]) for n in A})
check("two-phase |w|^2 = t^2 + O(t^3) for every zeta, beta",
      not W2.coeff(0) and not W2.coeff(1) and W2.coeff(2) == {(0, 0, 0, 0): (F(1), F(0))})

# Complex polydisc: |t| <= T, |beta|, |beta*| <= RHO, |y - 1|, |y* - 1| <= R (sup norm).
T = F(69, 1000); RHO = F(101, 100); R = F(3, 10); q = F(141, 10000)
selfmap = (1 + 2 * RHO) * T / (1 - R); lip = (1 + 2 * RHO) * T / (1 - R) ** 2
check("complexified fixed-point map sends the polydisc into itself and contracts",
      selfmap <= R and lip < 1, f"image radius {float(selfmap):.4f} <= 0.3, Lipschitz {float(lip):.4f}")
MF = 5 * T ** 2 / (1 - R) ** 2                         # |w1 w1*| + |w2 w2*| <= (1 + 4) T^2/(1-R)^2
Pb = 1 / (1 - R) ** 2
ML = 2 * T ** 3 * Pb ** 2 * RHO * (1 + 2 * T * Pb) / (1 - T ** 2 * Pb ** 2)
MN = MF + ML; M2 = 4 * T ** 2 / (1 - R) ** 2
print(f"  sup bounds on the polydisc: |N| <= {float(MN):.5f}, |w_two|^2 <= {float(M2):.5f}")
def tail(t, n0, M):        # sum_{n >= n0} M (t/T)^n
    x = t / T; return M * x ** n0 / (1 - x)
def eta(t, nfrom):         # |N/(|beta|^2 t^4) - (exact terms below nfrom)| <= eta, for 0 < |t| <= T
    return sum(A[n] * t ** (n - 4) for n in range(nfrom, NMAX + 1)) + tail(t, NMAX + 1, MN) / t ** 4
eta5, eta6 = eta(q, 5), eta(q, 6)
check("export theorem: N >= c_N |beta|^2 t^4 with c_N = 3 - eta5(q) > 2", 3 - eta5 > 2,
      f"eta5(q) = {float(eta5):.4f}, c_N = {float(3 - eta5):.4f}; tail part {float(tail(q, 12, MN) / q ** 4):.5f}")
print(f"  eta6(q) = {float(eta6):.4f} (remainder after the exact t^5 term)")
for kk, lab in ((F(3, 230), "3/230"), (F(3, 220), "3/220")):
    print(f"    at t = {lab}: eta5 = {float(eta(kk, 5)):.4f}, eta6 = {float(eta(kk, 6)):.4f}")
# Monotonicity of the two-phase vertex: d/d|t| |w_two|^2 >= |t| (2 - sum n B_n |t|^{n-2} - tail) > 0.
x = q / T; n0 = NMAX + 1
dtail = (M2 / T) * x ** (n0 - 1) * (n0 - (n0 - 1) * x) / (1 - x) ** 2 / q
mono = 2 - sum(n * Bc[n] * q ** (n - 2) for n in range(3, NMAX + 1)) - dtail
check("two-phase |w|^2 strictly increases in |t| on 0 < |t| <= q", mono > 0, f"margin {float(mono):.4f} of 2")

# Uniform import corollary: two phases are the worse import vertex for every phase angle
# when cos(arg b) >= c0, for every 0 < tau <= k.
def suff(tau, c):
    Pm = 1 / (1 - 2 * tau - 3 * tau ** 2)
    lhs = c * (1 - 2 * tau * Pm)
    rhs = (2 * tau * (1 + F(9, 2) * tau ** 2) + 2 * tau ** 2 * (1 + 3 * tau) / (1 - 2 * tau - 3 * tau ** 2)
           + tau * (3 + eta(tau, 6)) / 2 + tau ** 2 * (6 * c ** 2 + 24 * c))
    return lhs - rhs
cor = {}
for kk, lab in ((F(3, 230), "230 V"), (F(3, 220), "220 V")):
    lo, hi = F(0), F(1, 2)
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if suff(kk, mid) > 0 else (mid, hi)
    c0 = F(math.ceil(hi * 10 ** 5), 10 ** 5)
    # suff(kk, c) increases in c on [0, 1] (its c-derivative is >= (1 - 2k Pm) - 36 k^2 > 0), and it
    # increases as tau decreases, so suff(kk, c0) > 0 covers every c in [c0, 1] and every 0 < tau <= k.
    Pm = 1 / (1 - 2 * kk - 3 * kk ** 2)
    ok = suff(kk, c0) > 0 and (1 - 2 * kk * Pm) - 36 * kk ** 2 > 0 and 3 - 52 * q - eta(q, 6) > 0
    xr = math.sqrt(1 - float(c0) ** 2) / float(c0); cor[lab] = (c0, xr)
    check(f"uniform import ordering at {lab} (k = {kk}): cos(arg b) >= {float(c0):.5f}", ok, f"return X/R <= {xr:.2f}")

# ----------------------------------------------------------------------------------
# Part B. Floating point.
# ----------------------------------------------------------------------------------
print("\nPart B: floating-point solves of the full model")
om = cmath.exp(2j * math.pi / 3); UF = [1, om ** 2, om]
def solve(t, zeta, beta):
    y = [1 + 0j] * 3
    for _ in range(400):
        p = [1 / v.conjugate() for v in y]
        c = zeta * beta * sum(t[i] * UF[i] * p[i] for i in range(3))
        yn = [1 + c * UF[i].conjugate() + zeta * t[i] * p[i] for i in range(3)]
        if max(abs(yn[i] - y[i]) for i in range(3)) < 1e-17: return yn
        y = yn
    return y
def w2f(t, zeta, beta):
    y = solve(t, zeta, beta); return abs(sum(UF[i] ** 2 * y[i] for i in range(3))) ** 2
def Pf(t, zeta):
    cz = zeta.real; r = ((1 + 2 * t * cz) + math.sqrt((1 + 2 * t * cz) ** 2 - 4 * t * t)) / 2
    return 1 / r
def linf(t, zeta, beta):
    P = Pf(t, zeta); return 2 * t ** 3 * P * P * ((zeta * beta).real + 2 * t * P * beta.real) / (1 - t * t * P * P)
def polyf(d, z, b):
    return sum((float(v[0]) + float(v[1]) * om) * z ** k[0] * z.conjugate() ** k[1] * b ** k[2] * b.conjugate() ** k[3]
               for k, v in d.items()).real
NF = {n: Nn.coeff(n) for n in range(4, NMAX + 1)}
rng = random.Random(20261216)
e11 = 0; r5 = 0; r6 = 0; pclosed = 0
for _ in range(400):
    zeta = cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    beta = rng.uniform(0.4, 1) * cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    t = rng.choice((1, -1)) * rng.uniform(0.008, float(q))
    gap = w2f((t, 0, 0), zeta, beta) - w2f((t, t, 0), zeta, beta)
    N = gap - linf(t, zeta, beta); b2 = abs(beta) ** 2
    ser = sum(polyf(NF[n], zeta, beta) * t ** n for n in range(4, NMAX + 1))
    e11 = max(e11, abs(N - ser) / (b2 * t ** 4))
    r5 = max(r5, abs(N / (b2 * t ** 4) - 3) / abs(t))
    r6 = max(r6, abs(N - 3 * b2 * t ** 4 - polyf(NF[5], zeta, beta) * t ** 5) / (b2 * t ** 6))
    y0f = solve((t, 0, 0), zeta, 0)[0]; pclosed = max(pclosed, abs(Pf(t, zeta) * abs(y0f) ** 2 - 1))
check("series through t^11 matches direct solves (any zeta, complex beta, both signs)", e11 < 1e-6,
      f"max |N - series|/(|b|^2 t^4) = {e11:.2e}")
check("closed form of P = 1/|y0|^2", pclosed < 1e-14, f"{pclosed:.1e}")
print(f"  observed |N/(|b|^2 t^4) - 3|/|t| <= {r5:.2f} (proved bound eta5(t)/t <= {float(eta5 / q):.2f});"
      f" after the t^5 term, /t^2 <= {r6:.1f} (proved {float(eta6 / q ** 2):.1f})")
bad = 0; minratio = 1e9
for _ in range(3000):
    th = rng.uniform(0, math.pi / 2); ph = rng.uniform(0, math.pi / 2); mb = rng.uniform(1e-3, 1)
    zeta = cmath.exp(1j * th); beta = mb * cmath.exp(1j * (ph - th)); t = rng.uniform(1e-3, float(q))
    gap = w2f((t, 0, 0), zeta, beta) - w2f((t, t, 0), zeta, beta)
    bad += gap <= 0; minratio = min(minratio, (gap - linf(t, zeta, beta)) / (mb * mb * t ** 4))
check("exports on 3,000 random physical lines: one phase always worse", bad == 0,
      f"min N/(|b|^2 t^4) = {minratio:.3f} >= c_N = {float(3 - eta5):.3f}")
zeta = 1 + 0j; beta = 1j
worst_case = [(t, (w2f((t, 0, 0), zeta, beta) - w2f((t, t, 0), zeta, beta)) / t ** 4) for t in (0.002, 0.005, 0.01, float(q))]
print("  resistive phases, purely reactive return, |b| = |a|: gap/t^4 =",
      ", ".join(f"{g:.4f} at t={t:g}" for t, g in worst_case), "(linear part is exactly 0 there)")
mono_bad = 0
for _ in range(200):
    zeta = cmath.exp(1j * rng.uniform(-math.pi, math.pi)); beta = rng.uniform(0, 1) * cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    ts = [i * float(q) / 40 for i in range(1, 41)]
    for sg in (1, -1):
        vals = [w2f((sg * t, sg * t, 0), zeta, beta) for t in ts]
        mono_bad += any(vals[i + 1] <= vals[i] for i in range(len(vals) - 1))
check("two-phase |w| increases with |t| on 200 random lines (both signs)", mono_bad == 0)

# Import flips: full-model critical return X/R (as in RETURN_PATH.md section 8) against the
# criterion of Theorem 2 evaluated at tau1, the power where the one-phase vertex reaches k.
k = 3 / 230
def tau_one(k, G): return k * math.sqrt(1 - (G.imag * k) ** 2) - G.real * k * k
def line(pa, pb, mb):
    zeta = cmath.exp(1j * pa); gam = mb * cmath.exp(1j * pb); return zeta, gam / zeta
def flip_numeric(pa, mb):
    def gap_at(pb):
        zeta, beta = line(pa, pb, mb); t1 = tau_one(k, zeta + zeta * beta)
        return w2f((-t1, 0, 0), zeta, beta) - w2f((-t1, -t1, 0), zeta, beta)  # > 0: one phase binds
    lo, hi = 1.0, math.pi / 2 - 1e-12
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if gap_at(mid) > 0 else (mid, hi)
    return math.tan(lo)
def crit_value(pa, pb, mb, sgn):
    """Theorem 2's bracket: E(-tau1) >= Lin + |b|^2 tau^4 (3 - K5 tau - eta6) (sgn=-1, lower) or <= (+1)."""
    zeta, beta = line(pa, pb, mb); t1 = tau_one(k, zeta + zeta * beta)
    e6 = float(eta(F(t1), 6)); K5 = polyf(NF[5], zeta, beta) / mb ** 2
    return linf(-t1, zeta, beta) + mb * mb * t1 ** 4 * (3 - K5 * t1 + sgn * e6)
def bracket(pa, mb):
    out = []
    for sgn in (-1, 1):   # smallest return angle at which the lower (sgn=-1) or upper (+1) bound on E is positive
        lo, hi = 1.0, math.pi / 2 - 1e-12
        for _ in range(50):
            mid = (lo + hi) / 2
            lo, hi = (lo, mid) if crit_value(pa, mid, mb, sgn) > 0 else (mid, hi)
        out.append(math.tan(lo))
    return out[1], out[0]    # below out[1] E < 0 surely (two phases bind); above out[0] E > 0 surely
print("  critical return X/R at k = 3/230: full model vs the Theorem 2 bracket")
print("    phase X/R  |b|/|a|   numeric   bracket")
rows = []; inside = True
for pxr in (0, 1, 3, 10, 30, None):
    pa = math.pi / 2 if pxr is None else math.atan(pxr)
    for mb in (0.25, 0.5, 1.0):
        xn = flip_numeric(pa, mb); lo_, hi_ = bracket(pa, mb)
        inside &= lo_ <= xn <= hi_; rows.append((pxr, mb, xn, lo_, hi_))
        print(f"    {('inf' if pxr is None else str(pxr)):>9s} {mb:7.2f} {xn:9.3f}   [{lo_:.3f}, {hi_:.3f}]")
check("every full-model critical value lies inside its Theorem 2 bracket", inside)
check("uniform corollary below every critical value", cor["230 V"][1] < min(r[2] for r in rows),
      f"{cor['230 V'][1]:.2f} < {min(r[2] for r in rows):.3f}")

# ----------------------------------------------------------------------------------
# Part C. Rational interval arithmetic: certified orderings at X/R just outside each bracket.
# ----------------------------------------------------------------------------------
print("\nPart C: certified orderings with rational interval arithmetic")
DEN = 1 << 96
def rd(x): return F(math.floor(x * DEN), DEN)
def ru(x): return F(math.ceil(x * DEN), DEN)
class I:
    def __init__(s, lo, hi=None):
        s.lo = F(lo); s.hi = F(lo if hi is None else hi)
    def __add__(a, b): b = b if isinstance(b, I) else I(b); return I(rd(a.lo + b.lo), ru(a.hi + b.hi))
    __radd__ = __add__
    def __sub__(a, b): b = b if isinstance(b, I) else I(b); return I(rd(a.lo - b.hi), ru(a.hi - b.lo))
    def __rsub__(a, b): return I(b) - a
    def __neg__(a): return I(-a.hi, -a.lo)
    def __mul__(a, b):
        b = b if isinstance(b, I) else I(b); p = [a.lo * b.lo, a.lo * b.hi, a.hi * b.lo, a.hi * b.hi]
        return I(rd(min(p)), ru(max(p)))
    __rmul__ = __mul__
    def inv(a):
        assert a.lo > 0 or a.hi < 0; return I(rd(1 / a.hi), ru(1 / a.lo))
    def __truediv__(a, b): b = b if isinstance(b, I) else I(b); return a * b.inv()
    def sqrt(a):
        assert a.lo >= 0
        def sl(x): return F(math.isqrt(x.numerator * x.denominator * DEN * DEN), x.denominator * DEN)
        def sh(x):
            v = sl(x); return v if v * v >= x else v + F(1, x.denominator * DEN)
        return I(sl(a.lo), sh(a.hi))
def E_interval(pxr, xr, mb, kk):
    """Interval for E(-tau1) = |w_one|^2 - |w_two|^2 at the one-phase import limit power."""
    if pxr is None: ct, st = I(0), I(1)
    else:
        nrm = (1 + I(F(pxr)) * F(pxr)).sqrt(); ct, st = I(1) / nrm, I(F(pxr)) / nrm
    nb = (1 + I(xr) * xr).sqrt(); cp, sp = I(1) / nb, I(xr) / nb
    reG1 = ct + cp * mb; imG1 = st + sp * mb
    t1 = (1 - imG1 * imG1 * kk * kk).sqrt() * kk - reG1 * kk * kk
    Aq = 1 - t1 * ct * 2
    r0 = (Aq + (Aq * Aq - t1 * t1 * 4).sqrt()) / 2; P = r0.inv()
    cdiff = cp * ct + sp * st
    lin = -(t1 * t1 * t1 * P * P * mb * 2) * (cp - t1 * P * cdiff * 2) / (1 - t1 * t1 * P * P)
    c2pt = (cp * cp * 2 - 1) * ct + cp * sp * st * 2; c3p = cp * cp * cp * 4 - cp * 3
    K5 = -(c2pt * 6) - ct * 18 - cp * mb * 24 - c3p * mb * 4
    e6 = eta(t1.hi, 6)
    core = t1 * t1 * t1 * t1 * mb * mb
    return lin + core * (3 - K5 * t1) + core * I(-e6, e6)
kk = F(3, 230); certified = 0; total = 0
for pxr, mb, xn, lo_, hi_ in rows:
    mbF = F(mb).limit_denominator(100)
    xlo = F(math.floor(lo_ * 1000 - 1), 1000); xhi = F(math.ceil(hi_ * 1000 + 1), 1000)
    elo = E_interval(pxr, xlo, mbF, kk); ehi = E_interval(pxr, xhi, mbF, kk)
    ok = elo.hi < 0 and ehi.lo > 0; total += 1; certified += ok
    print(f"    phase X/R {('inf' if pxr is None else pxr)!s:>4}, |b|/|a| {float(mbF):.2f}: two phases bind at return X/R {float(xlo):.3f}"
          f" (E <= {float(elo.hi):.2e}), one phase binds at {float(xhi):.3f} (E >= {float(ehi.lo):.2e})")
check("certified orderings on both sides of all 18 tabulated flips (k = 3/230)", certified == total, f"{certified}/{total}")
print(f"\n{sum(checks)}/{len(checks)} checks pass")
sys.exit(0 if all(checks) else 1)
