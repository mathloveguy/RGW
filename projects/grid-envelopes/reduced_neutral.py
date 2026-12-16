#!/usr/bin/env python3
"""Checker for REDUCED_NEUTRAL.md (grid-envelopes): R1's corner reduction and the
one-or-two-phase ordering of PHASE_ORDER.md for a symmetric line V = s u + a I + b sum(I)
whose return coupling is up to twice the phase impedance, |b| <= 2|a| (reduced neutrals).

Part A1 (exact rationals): existence, uniqueness, voltage band and coordinatewise
convexity of |w|^2 on the hat-unit box |t_i| <= q = 0.0145, and the domain bounds.
Part A2 (exact rationals): the series of PHASE_ORDER to order t^11 with coefficient sums
weighted for |beta| <= 2, the polydisc and Cauchy tail, the export theorem, the two-phase
monotonicity lemma and the uniform import corollary for |b| <= 1.5|a| and |b| <= 2|a|.
Part B (floating point): convexity, voltages, series, orderings and the import flip table.
Part C (rational interval arithmetic): certified orderings on both sides of each flip.
Standard library only. Runs in about one minute.
"""
import sys, math, cmath, random
from fractions import Fraction as F

checks = []
def check(name, ok, detail=""):
    checks.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))

RHO = F(2)                # |beta| = |b/a| <= RHO
q = F(145, 10000)         # hat-unit domain |t_i| <= q
KMAX = F(3, 220)          # k = 3B/s with B <= 1 V and s >= 220 V

# ----------------------------------------------------------------------------------
# Part A1. Corner reduction for |beta| <= 2 (exact rationals).
# z = u + zeta (h + beta 1 1^T h), h_i = t_i / conj(z_i), w = u^T z = zeta sum u_i h_i.
# ----------------------------------------------------------------------------------
print("Part A1: existence, uniqueness, voltages and convexity for |beta| <= 2, q = 0.0145")
# Lemma: for real t in [-q, q]^3, |sum t_i u_i|^2 = sum t_i^2 - sum_{i<l} t_i t_l is a convex
# quadratic form (eigenvalues 0, 3/2, 3/2), so its maximum over the box is at a vertex.
verts = [(a, b, c) for a in (1, -1) for b in (1, -1) for c in (1, -1)]
qf = [sum(x * x for x in v) - (v[0] * v[1] + v[0] * v[2] + v[1] * v[2]) for v in verts]
check("max over the box of |sum t_i u_i| (and of |sum t_i u_i^2|) is 2q", max(qf) == 4, f"vertex values {sorted(set(qf))} times q^2")

def phi(r, rho=RHO):      # radius of the image of the ball ||z - u|| <= r under the fixed-point map
    return q / (1 - r) + rho * (2 * q + 3 * q * r / (1 - r))
def lipz(r, rho=RHO):     # sup-norm Lipschitz constant of the map on that ball
    return (1 + 3 * rho) * q / (1 - r) ** 2
r = F(816, 10000)
check("the map sends the ball ||z - u|| <= 0.0816 into itself and contracts",
      phi(r) <= r and lipz(r) < 1, f"image radius {float(phi(r)):.5f}, Lipschitz {float(lipz(r)):.4f}")
check("phase voltages of that root lie in [200, 260] V for 220 <= s <= 240", 220 * (1 - r) >= 200 and 240 * (1 + r) <= 260,
      f"[{float(220 * (1 - r)):.2f}, {float(240 * (1 + r)):.2f}] V")
Ra = F(6, 5) * q * (1 + 3 * RHO)   # a voltage-acceptable root has |z_i| >= 200/240, so ||z - u|| <= 1.2 q (1 + 3 rho)
check("uniqueness: every voltage-acceptable root lies in a ball where the map also contracts",
      phi(Ra) <= Ra and lipz(Ra) < 1, f"a priori radius {float(Ra):.4f}, image {float(phi(Ra)):.4f}, Lipschitz {float(lipz(Ra)):.4f}")

def convexity(r, rho=RHO):
    """Lower bound on d^2|w|^2/dt_j^2 for real t_j, with |z_i - u_i| <= r on the box."""
    d = 1 / (1 - r); qd2 = q * d * d; K = 1 + 3 * rho
    Sm = K * d / (1 - K * qd2)                    # sum_i |dz_i/dt_j|
    wp = 1 / (1 + r) - qd2 * Sm                   # |w'| from below
    H = d + qd2 * Sm                              # sum_i |dh_i/dt_j|
    mj = (d + rho * H) / (1 - qd2); mk = rho * H / (1 - qd2)
    Sm2 = mj * mj + 2 * mk * mk
    wabs = 2 * q + 3 * q * r * d                  # |w| from above
    X = (2 * d * d * mj + 2 * q * d ** 3 * Sm2) / (1 - K * qd2)   # |w''| from above
    return 2 * wp * wp - 2 * wabs * X, wp, wabs, X
conv, wp, wabs, X = convexity(r)
check("|w|^2 is strictly convex in each t_j separately on the whole box (corner reduction)", conv > 0,
      f"d2|w|^2/dt_j^2 >= {float(conv):.4f}; |w'| >= {float(wp):.4f}, |w| <= {float(wabs):.5f}, |w''| <= {float(X):.3f}")

# Domain: the vertex limits lie inside |t| <= q, and the one-phase equations have one small root.
mmax = F(152, 10000)
check("one-phase export limit <= k + 3k^2 < q (|1 + beta| <= 3)", KMAX + 3 * KMAX ** 2 < q,
      f"{float(KMAX + 3 * KMAX ** 2):.6f} < {float(q)}")
# mu(m), nu(m) = m sqrt(1 - Im^2 m^2) +/- Re m^2 >= m - (Im^2 m + |Re|) m^2 >= m - 3m^2, since Re^2 + Im^2 <= 9.
check("one-phase export and import functions mu, nu >= m - 3m^2 exceed q at m = 0.0152", mmax - 3 * mmax ** 2 > q,
      f"{float(mmax - 3 * mmax ** 2):.6f}")
check("mu and nu increase on [0, 0.0152]: derivatives >= 1 - 18m^2 - 6m > 0", 1 - 18 * mmax ** 2 - 6 * mmax > 0,
      f"{float(1 - 18 * mmax ** 2 - 6 * mmax):.4f}")

# ----------------------------------------------------------------------------------
# Part A2. Exact series (same construction as phase_order.py).  Variables: t, zeta = a/|a|,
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
    """|w|^2 (complexified: w * w*) for powers t*pattern, offset form y_i = conj(u_i) z_i."""
    t = [T_ * p for p in pattern]; y = [S.c(1)] * 3
    for _ in range(NMAX + 1):
        p = [yi.conj().inv1() for yi in y]
        c = Z * B_ * (t[0] * U[0] * p[0] + t[1] * U[1] * p[1] + t[2] * U[2] * p[2])
        y = [1 + c * U[i].conj() + Z * t[i] * p[i] for i in range(3)]
    w = U[0] * U[0] * y[0] + U[1] * U[1] * y[1] + U[2] * U[2] * y[2]
    return w * w.conj()

print("\nPart A2: exact series to order t^11, weighted for |beta| <= 2")
W1 = vertex_w2((1, 0, 0)); W2 = vertex_w2((1, 1, 0)); Ed = W1 - W2
y0 = S.c(1)
for _ in range(NMAX + 1):
    y0 = 1 + Z * T_ * y0.conj().inv1()
P0 = y0.conj().inv1() * y0.inv1()                     # P = 1/|y0|^2, decoupled one-phase vertex
ReG = (Z * B_ + ZB * BB) * F(1, 2); ReB = (B_ + BB) * F(1, 2)
Lin = 2 * T_ * T_ * T_ * P0 * P0 * (ReG + 2 * T_ * P0 * ReB) * (1 - T_ * T_ * P0 * P0).inv1()
Nn = Ed - Lin

def rational(s): return all(v[1] == 0 for v in s.d.values())
check("gap and the two-phase vertex have rational coefficients", rational(Ed) and rational(W2))
mindeg = min(k[3] + k[4] for k in Nn.d)
check("N = gap - L has no term of degree < 2 in (beta, conj beta) through t^11", mindeg >= 2, f"lowest degree {mindeg}")
check("N starts with 3 |beta|^2 t^4", all(not Nn.coeff(n) for n in range(4)) and Nn.coeff(4) == {(0, 0, 1, 1): (F(3), F(0))})
check("two-phase |w|^2 = t^2 + O(t^3)", not W2.coeff(0) and not W2.coeff(1) and W2.coeff(2) == {(0, 0, 0, 0): (F(1), F(0))})
# |N_n(beta)| <= A_n |beta|^2 and |c_n(beta)| <= B_n for |beta| <= 2: weight each monomial by 2^(degree - 2), resp. 2^degree.
def wsum(d, n, sub):
    return sum((abs(v[0]) + abs(v[1])) * RHO ** (k[3] + k[4] - sub) for k, v in d.items() if k[0] == n)
A = {n: wsum(Nn.d, n, 2) for n in range(4, NMAX + 1)}
Bc = {n: wsum(W2.d, n, 0) for n in range(0, NMAX + 1)}
print("  A_n (N, weighted):", {n: int(A[n]) for n in A})
print("  B_n (two-phase |w|^2, weighted):", {n: int(Bc[n]) for n in range(2, NMAX + 1)})
check("weighted sums are integers as tabulated in the note",
      [A[n] for n in range(4, 12)] == [3, 80, 819, 7512, 75276, 776924, 7970347, 82462232]
      and [Bc[n] for n in range(2, 12)] == [1, 10, 41, 294, 1822, 13908, 108805, 964166, 8403186, 73360092])

# Complex polydisc: |t| <= T, |beta|, |beta*| <= RS, |y - 1|, |y* - 1| <= R (sup norm), <= 2 active phases.
T = F(488, 10000); RS = F(202, 100); R = F(44, 100)
selfmap = (1 + 2 * RS) * T / (1 - R); lip = (1 + 2 * RS) * T / (1 - R) ** 2
check("complexified fixed-point map sends the polydisc into itself and contracts",
      selfmap <= R and lip < 1, f"image radius {float(selfmap):.4f} <= 0.44, Lipschitz {float(lip):.4f}")
check("the physical root (within 0.0816 of u) lies in that polydisc and |t| <= q < T", r < R and q < T)
MF = 5 * T ** 2 / (1 - R) ** 2
Pb = 1 / (1 - R) ** 2
ML = 2 * T ** 3 * Pb ** 2 * RS * (1 + 2 * T * Pb) / (1 - T ** 2 * Pb ** 2)
MN = MF + ML; M2 = 4 * T ** 2 / (1 - R) ** 2
print(f"  sup bounds on the polydisc: |N| <= {float(MN):.5f}, |w_two|^2 <= {float(M2):.5f}")
def tail(t, n0, M):        # sum_{n >= n0} M (t/T)^n
    x = t / T; return M * x ** n0 / (1 - x)
def eta(t, nfrom):         # |N/(|beta|^2 t^4) - (exact terms below nfrom)| <= eta for 0 < |t| <= T, |beta| <= 2
    return sum(A[n] * t ** (n - 4) for n in range(nfrom, NMAX + 1)) + tail(t, NMAX + 1, MN / RS ** 2) / t ** 4
eta5, eta6 = eta(q, 5), eta(q, 6)
check("export theorem: N >= c_N |beta|^2 t^4 with c_N = 3 - eta5(q) > 1.47", 3 - eta5 > F(147, 100),
      f"eta5(q) = {float(eta5):.4f}, c_N = {float(3 - eta5):.4f}; tail part {float(tail(q, 12, MN / RS ** 2) / q ** 4):.5f}")
print(f"  eta6(q) = {float(eta6):.4f}")
for kk, lab in ((F(3, 230), "3/230"), (F(3, 220), "3/220")):
    print(f"    at t = {lab}: eta5 = {float(eta(kk, 5)):.4f}, eta6 = {float(eta(kk, 6)):.4f}")
x = q / T; n0 = NMAX + 1
dtail = (M2 / T) * x ** (n0 - 1) * (n0 - (n0 - 1) * x) / (1 - x) ** 2 / q
mono = 2 - sum(n * Bc[n] * q ** (n - 2) for n in range(3, NMAX + 1)) - dtail
check("two-phase |w|^2 strictly increases in |t| on 0 < |t| <= q", mono > 0, f"margin {float(mono):.4f} of 2")

# Uniform import corollary for |beta| <= rho (rho <= 2): two phases are the worse import vertex
# for every phase angle when cos(arg b) >= c0, at every 0 < tau <= k.
def suff(tau, c, rho):
    Pm = 1 / (1 - 2 * tau - 3 * tau ** 2)
    lhs = c * (1 - 2 * tau * Pm)
    rhs = (2 * tau * (1 + F(9, 2) * rho ** 2 * tau ** 2) + 2 * tau ** 2 * (1 + 3 * tau) / (1 - 2 * tau - 3 * tau ** 2)
           + rho * tau * (3 + eta(tau, 6)) / 2 + rho * tau ** 2 * (6 * c ** 2 + 6 * c + rho * (6 * c + 8 * c ** 3)))
    return lhs - rhs
cor = {}
for rho in (F(3, 2), F(2)):
    for kk, lab in ((F(3, 230), "230 V"), (F(3, 220), "220 V")):
        lo, hi = F(0), F(1, 2)
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (lo, mid) if suff(kk, mid, rho) > 0 else (mid, hi)
        c0 = F(math.ceil(hi * 10 ** 5), 10 ** 5)
        Pm = 1 / (1 - 2 * kk - 3 * kk ** 2)
        dmin = (1 - 2 * kk * Pm) - rho * kk ** 2 * (18 + 30 * rho)   # c-derivative of suff on [0, 1], from below
        ok = suff(kk, c0, rho) > 0 and dmin > 0
        xr = math.sqrt(1 - float(c0) ** 2) / float(c0); cor[(rho, lab)] = (c0, xr)
        check(f"uniform import ordering for |b| <= {float(rho):g}|a| at {lab}: cos(arg b) >= {float(c0):.5f}", ok,
              f"return X/R <= {xr:.2f}")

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
def w2y(y): return abs(sum(UF[i] ** 2 * y[i] for i in range(3))) ** 2
def w2f(t, zeta, beta): return w2y(solve(t, zeta, beta))
def Pf(t, zeta):
    cz = zeta.real; rr = ((1 + 2 * t * cz) + math.sqrt((1 + 2 * t * cz) ** 2 - 4 * t * t)) / 2
    return 1 / rr
def linf(t, zeta, beta):
    P = Pf(t, zeta); return 2 * t ** 3 * P * P * ((zeta * beta).real + 2 * t * P * beta.real) / (1 - t * t * P * P)
def polyf(d, z, b):
    return sum((float(v[0]) + float(v[1]) * om) * z ** k[0] * z.conjugate() ** k[1] * b ** k[2] * b.conjugate() ** k[3]
               for k, v in d.items()).real
qf_ = float(q); rng = random.Random(20261217)

minsec = 1e9; vlo, vhi = 9.0, 0.0
for _ in range(4000):
    zeta = cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    beta = rng.uniform(0, 2) * cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    t = [rng.choice((-qf_, qf_, rng.uniform(-qf_, qf_))) for _ in range(3)]
    j = rng.randrange(3); h = 1e-4; t[j] = max(-qf_ + h, min(qf_ - h, t[j]))
    tp = list(t); tm = list(t); tp[j] += h; tm[j] -= h
    y = solve(t, zeta, beta)
    sec = (w2f(tp, zeta, beta) - 2 * w2y(y) + w2f(tm, zeta, beta)) / h ** 2
    minsec = min(minsec, sec); vlo = min(vlo, min(abs(v) for v in y)); vhi = max(vhi, max(abs(v) for v in y))
check("second differences of |w|^2 on 4,000 random lines and boxes (|b| <= 2|a|, any angles)",
      minsec > float(conv), f"min {minsec:.3f} >= proved {float(conv):.3f}")
check("observed |z_i| inside the proved band [1 - 0.0816, 1 + 0.0816]", 1 - float(r) <= vlo and vhi <= 1 + float(r),
      f"[{vlo:.4f}, {vhi:.4f}]")

NF = {n: Nn.coeff(n) for n in range(4, NMAX + 1)}
e11 = 0
for _ in range(300):
    zeta = cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    beta = rng.uniform(1, 2) * cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    t = rng.choice((1, -1)) * rng.uniform(0.008, qf_)
    N = w2f((t, 0, 0), zeta, beta) - w2f((t, t, 0), zeta, beta) - linf(t, zeta, beta)
    ser = sum(polyf(NF[n], zeta, beta) * t ** n for n in range(4, NMAX + 1))
    e11 = max(e11, abs(N - ser) / (abs(beta) ** 2 * t ** 4))
bound11 = float(tail(q, 12, MN / RS ** 2) / q ** 4)
check("series through t^11 matches direct solves for 1 <= |b|/|a| <= 2", e11 < bound11,
      f"max |N - series|/(|b|^2 t^4) = {e11:.2e} <= proved tail {bound11:.2e}")

bad = 0; minratio = 1e9
for _ in range(3000):
    th = rng.uniform(0, math.pi / 2); ph = rng.uniform(0, math.pi / 2); mb = rng.uniform(1, 2)
    zeta = cmath.exp(1j * th); beta = mb * cmath.exp(1j * (ph - th)); t = rng.uniform(1e-3, qf_)
    gap = w2f((t, 0, 0), zeta, beta) - w2f((t, t, 0), zeta, beta)
    bad += gap <= 0; minratio = min(minratio, (gap - linf(t, zeta, beta)) / (mb * mb * t ** 4))
check("exports on 3,000 random physical lines with 1 <= |b|/|a| <= 2: one phase always worse", bad == 0,
      f"min N/(|b|^2 t^4) = {minratio:.3f} >= c_N = {float(3 - eta5):.3f}")
zeta = 1 + 0j; beta = 2j
wc = [(t, (w2f((t, 0, 0), zeta, beta) - w2f((t, t, 0), zeta, beta)) / t ** 4) for t in (0.002, 0.005, 0.01, qf_)]
print("  resistive phases, purely reactive return, |b| = 2|a| (linear part exactly 0): gap/(|b/a|^2 t^4) =",
      ", ".join(f"{g / 4:.4f} at t={t:g}" for t, g in wc))
mono_bad = 0
for _ in range(200):
    zeta = cmath.exp(1j * rng.uniform(-math.pi, math.pi)); beta = rng.uniform(0, 2) * cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    ts = [i * qf_ / 40 for i in range(1, 41)]
    for sg in (1, -1):
        vals = [w2f((sg * t, sg * t, 0), zeta, beta) for t in ts]
        mono_bad += any(vals[i + 1] <= vals[i] for i in range(len(vals) - 1))
check("two-phase |w| increases with |t| on 200 random lines with |b| <= 2|a| (both signs)", mono_bad == 0)

# Import flips: full-model critical return X/R against the bracket from the eta6 band.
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
    zeta, beta = line(pa, pb, mb); t1 = tau_one(k, zeta + zeta * beta)
    e6 = float(eta(F(t1), 6)); K5 = polyf(NF[5], zeta, beta) / mb ** 2
    return linf(-t1, zeta, beta) + mb * mb * t1 ** 4 * (3 - K5 * t1 + sgn * e6)
def bracket(pa, mb):
    out = []
    for sgn in (-1, 1):
        lo, hi = 1.0, math.pi / 2 - 1e-12
        for _ in range(50):
            mid = (lo + hi) / 2
            lo, hi = (lo, mid) if crit_value(pa, mid, mb, sgn) > 0 else (mid, hi)
        out.append(math.tan(lo))
    return out[1], out[0]
print("  critical return X/R at k = 3/230: full model vs the eta6 bracket")
print("    phase X/R  |b|/|a|   numeric   bracket")
rows = []; inside = True
for pxr in (0, 1, 3, 10, 30, None):
    pa = math.pi / 2 if pxr is None else math.atan(pxr)
    for mb in (1.5, 2.0):
        xn = flip_numeric(pa, mb); lo_, hi_ = bracket(pa, mb)
        inside &= lo_ <= xn <= hi_; rows.append((pxr, mb, xn, lo_, hi_))
        print(f"    {('inf' if pxr is None else str(pxr)):>9s} {mb:7.2f} {xn:9.3f}   [{lo_:.3f}, {hi_:.3f}]")
check("every full-model critical value lies inside its bracket", inside)
for rho in (F(3, 2), F(2)):
    xmin = min(rw[2] for rw in rows if rw[1] == float(rho))
    check(f"uniform corollary below every critical value at |b| = {float(rho):g}|a|", cor[(rho, '230 V')][1] < xmin,
          f"{cor[(rho, '230 V')][1]:.2f} < {xmin:.3f}")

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
check(f"certified orderings on both sides of all {total} tabulated flips (k = 3/230)", certified == total, f"{certified}/{total}")
print(f"\n{sum(checks)}/{len(checks)} checks pass")
sys.exit(0 if all(checks) else 1)
