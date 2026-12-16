#!/usr/bin/env python3
"""HEAVY_PHASE_ORDER checker: corners and binding phases on symmetric (transposed) lines whose return
coupling is up to 4.57 times the phase impedance, for every phase and return angle and every s in [220, 240] V.

Standard library only. Part A is exact rational arithmetic (Theorem A' of RETURN_SPLIT with parameter-free
bounds). Part B checks the polydisc constants exactly. Part C is the rigorous interval Taylor certificate for
which phases bind (midpoint-radius complex arithmetic with outward rounding, centered forms in the angle and
coupling parameters, Cauchy tail); it uses all cores (about 3 min on 4 cores, roughly four times as long on one). Part D is
floating point: consistency of the series, the third- and fourth-order coefficients, the critical return X/R,
and checks that the certificate fails just past the critical value. See HEAVY_PHASE_ORDER.md.
"""
import cmath
import itertools
import math
import os
import random
import sys
import time
from fractions import Fraction as F
from multiprocessing import Pool

T0 = time.time()
RESULTS = []
GMAX = F(457, 100)          # |b| <= 4.57 |a|
KMAX = F(3, 220)            # k = 3B/s <= 3/220 (B <= 1 V, s >= 220 V)


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print("%s %s%s" % ("PASS" if ok else "FAIL", name, (": " + detail) if detail else ""), flush=True)


# ================================================================================== Part A
DEN = 10 ** 15


def upq(x):
    x = F(x)
    return F(-((-x.numerator * DEN) // x.denominator), DEN)


def dnq(x):
    x = F(x)
    return F((x.numerator * DEN) // x.denominator, DEN)


def sqrt_up(x, den=10 ** 12):
    x = F(x)
    if x <= 0:
        return F(0)
    y = F(math.isqrt(int(x * den * den)) + 1, den)
    while y * y < x:
        y += F(1, den)
    return y


def lam_u2(vals):
    """max over the box of |sum_l u_l t_l|^2 = sum t_l^2 - sum_{i<l} t_i t_l (convex, so a vertex maximum)"""
    best = F(0)
    for t in itertools.product(*vals):
        best = max(best, sum(x * x for x in t) - (t[0] * t[1] + t[0] * t[2] + t[1] * t[2]))
    return best


def box_check(lo, hi, b, r, s1, s2, sgn):
    """Condition (P) of Theorem A' on one box, for Zhat = zeta I + gamma 11^T with beta = gamma, A = zeta I,
    |gamma| <= b: alpha = I, |v_j| = 1, c = zeta u^2, v o u^2 = zeta 1. The lower voltage bound uses
    |z_i| >= |1 + zeta t_i| - b lambda_B(u) - d rho q_i - b Gamma_B with |1 + zeta t_i| >= 1 (exports), 1 - q_i (imports)."""
    vals = [(lo[l], hi[l]) for l in range(3)]
    ql = [max(abs(lo[l]), abs(hi[l])) for l in range(3)]
    Q = sum(ql)
    lu = sqrt_up(lam_u2(vals))      # lambda_B(u) = lambda_B(u^2) = lambda_B(c)
    l1 = Q                          # lambda_B(1) = lambda_B(v o u^2) (all t_l of one sign)

    def consts(rho):
        d = upq(1 / (1 - rho))
        tau = upq(lu + d * rho * Q)
        kap = upq(d * d * sum(x * x for x in ql))
        if b * tau >= 1:
            return None
        H = upq((lu + kap) / (1 - b * tau))
        G = upq(kap + b * tau * H)
        R = upq(max(ql[i] + b * lu + d * rho * ql[i] for i in range(3)) + b * G)
        Lam = [1 + ql[i] + b * lu if sgn > 0 else 1 + ql[i] * ql[i] / 2 + b * lu for i in range(3)]
        Zi = [upq(Lam[i] + d * rho * ql[i] + b * G) for i in range(3)]
        low = [(1 if sgn > 0 else 1 - ql[i]) - b * lu - d * rho * ql[i] - b * G for i in range(3)]
        return d, H, G, R, Zi, low

    rho = r
    c = consts(rho)
    if c is None:
        return False, 'b tau'
    for _ in range(60):
        if c[3] < rho * (1 - F(1, 10 ** 6)):
            c2 = consts(c[3])
            if c2 is None:
                break
            rho, c = c[3], c2
        else:
            break
    d, H, G, R, Zi, low = c
    if max(Zi) > F(260) / s2:
        return False, 'Z'
    if min(low) < F(200) / s1:
        return False, 'low'
    eps = [upq(x * d * d) for x in ql]
    s2_ = upq(lu + d * rho * (1 + d) * Q)
    if b * s2_ >= 1:
        return False, 'b s2'
    sig = upq(l1 + d * rho * (1 + d) * Q)
    W = upq(lu + b * H * (l1 + d * rho * Q) + d * d * sum(x * x for x in ql))
    worst = None
    eta = F(1, 10 ** 9)
    den = 1 - b * s2_ - b * sum(eps[i] ** 2 / (1 - eps[i]) for i in range(3))
    if den <= 0:
        return False, 'S1 den'
    for j in range(3):
        # (S1_j) solved exactly with right-hand sides raised by eta > 0, then every inequality verified strict
        S = upq((d + eta + sum(eps[i] * ((d if i == j else 0) + eta) / (1 - eps[i]) for i in range(3))) / den)
        gm = [upq(((d if i == j else 0) + eta + eps[i] * b * S) / (1 - eps[i])) for i in range(3)]
        if not (all(gm[i] > (d if i == j else 0) + eps[i] * (gm[i] + b * S) for i in range(3))
                and S > (d + sum(eps[i] * gm[i] for i in range(3))) / (1 - b * s2_)):
            return False, 'S1'
        m = [gm[i] + b * S for i in range(3)]
        f = [upq((2 * d * d * m[j] if i == j else 0) + 2 * ql[i] * d ** 3 * m[i] ** 2) for i in range(3)]
        S2 = upq((sum(f) + eta + sum(eps[i] * (f[i] + eta) / (1 - eps[i]) for i in range(3))) / den)
        ph = [upq((f[i] + eta + eps[i] * b * S2) / (1 - eps[i])) for i in range(3)]
        if not (all(ph[i] > f[i] + eps[i] * (ph[i] + b * S2) for i in range(3))
                and S2 > (sum(f) + sum(eps[i] * ph[i] for i in range(3))) / (1 - b * s2_)):
            return False, 'S2'
        lj = dnq(1 / Zi[j] - sum(eps[i] * gm[i] for i in range(3)) - b * S * sig)
        Uj = upq(sum(f) + sum(eps[i] * ph[i] for i in range(3)) + b * S2 * sig)
        if lj <= 0 or lj * lj <= W * Uj:
            return False, 'convexity'
        mg = lj * lj - W * Uj
        worst = mg if worst is None else min(worst, mg)
    return True, worst


def location(b, q):
    """(L): q + d q r <= r_a and q + b H tau + 3 d q r_a <= H with r = r_a + b H < 1, tau = q + 3 d q r."""
    ra, H = q, q
    for _ in range(200):
        r = ra + b * H
        if r >= 1:
            return None
        d = 1 / (1 - r)
        tau = q + 3 * d * q * r
        ra2, H2 = q + d * q * r, q + b * H * tau + 3 * d * q * ra
        ra, H = F(round(float(ra2) * 1e12) + 1, 10 ** 12), F(round(float(H2) * 1e12) + 1, 10 ** 12)
    ra *= F(1001, 1000)
    H *= F(1001, 1000)
    r = ra + b * H
    d = 1 / (1 - r)
    tau = q + 3 * d * q * r
    if q + d * q * r <= ra and q + b * H * tau + 3 * d * q * ra <= H and r < 1:
        return ra, H, r
    return None


def theorem(b, s1, s2, sgn, ns=(1, 2, 4, 8)):
    """Theorem A' on T_sgn(q) for s in [s1, s2]. q = k + (1+b)k^2 for exports (the one-phase export limit is at
    most k + Re(mu) k^2), q = k for imports (the one-phase import limit is at most k), k = 3/s1."""
    k = F(3) / s1
    q = k + (1 + b) * k * k if sgn > 0 else k
    q = F(math.floor(q * 10 ** 7) + 1, 10 ** 7)
    loc = location(b, q)
    if loc is None:
        return dict(ok=False, why='location', q=q)
    ra, H, r = loc
    M = 1 + 3 * b
    rho_u = max(r, F(12, 10) * M * q)
    if not (rho_u < 1 and M * q / (1 - rho_u) ** 2 < 1):
        return dict(ok=False, why='U', q=q)
    for n in ns:
        okall, worst, why = True, None, ''
        for idx in itertools.product(range(n), repeat=3):
            lo = [q * i / n if sgn > 0 else -q * (i + 1) / n for i in idx]
            hi = [q * (i + 1) / n if sgn > 0 else -q * i / n for i in idx]
            ok, mg = box_check(lo, hi, b, r, s1, s2, sgn)
            if not ok:
                okall, why = False, mg
                break
            worst = mg if worst is None else min(worst, mg)
        if okall:
            return dict(ok=True, n=n, q=q, r=r, worst=worst)
    return dict(ok=False, why='P ' + why, q=q)


# ================================================================================== Part C machinery
INF = math.inf


def up(x):
    return math.nextafter(x, INF)


def dn(x):
    return math.nextafter(x, -INF)


EPS = 2.0 ** -50


def mag(c):
    return up(abs(c) * (1 + EPS))


def dadd(x, y):
    c = x[0] + y[0]
    return (c, up(up(x[1] + y[1]) + EPS * (abs(c.real) + abs(c.imag))))


def dmul(x, y):
    """discs (center, radius): the product disc contains every product; float rounding of the center is added"""
    c1, r1 = x
    c2, r2 = y
    c = c1 * c2
    err = EPS * up((abs(c1.real) + abs(c1.imag)) * (abs(c2.real) + abs(c2.imag)))
    return (c, up(up(up(r1 * mag(c2)) + up(r2 * mag(c1))) + up(up(r1 * r2) + err)))


def dconj(x):
    return (x[0].conjugate(), x[1])


def dneg(x):
    return (-x[0], x[1])


DZERO = (0j, 0.0)
SQ3 = math.sqrt(3) / 2
UD = [(1 + 0j, 0.0), (complex(-0.5, -SQ3), 1e-16), (complex(-0.5, SQ3), 1e-16)]   # u = (1, w^2, w)
NP = 3   # parameters s = tan(theta/2), r = tan(phi/2), g


def aadd(x, y):
    return (dadd(x[0], y[0]), [dadd(a, b) for a, b in zip(x[1], y[1])])


def amul(x, y):
    return (dmul(x[0], y[0]), [dadd(dmul(da, y[0]), dmul(x[0], db)) for da, db in zip(x[1], y[1])])


def aconj(x):
    return (dconj(x[0]), [dconj(a) for a in x[1]])


def aneg(x):
    return (dneg(x[0]), [dneg(a) for a in x[1]])


def const(d):
    return (d, [DZERO] * NP)


AZERO = const(DZERO)
AU = [const(x) for x in UD]


def asum(xs):
    s = AZERO
    for x in xs:
        s = aadd(s, x)
    return s


def series(zeta, gam, active, N):
    """Taylor coefficients of |w|^2 in t for the active phases at equal power t:
    p_l = 1/conj(z_l), p_{l,0} = u_l, p_{l,n} = -u_l sum_{m=1}^n conj(z_{l,m}) p_{l,n-m},
    z_{i,n} = sum_l Zhat_il p_{l,n-1}, w_n = zeta sum_l u_l p_{l,n-1}."""
    Z = [[aadd(zeta, gam) if i == l else gam for l in range(3)] for i in range(3)]
    p = {l: [AU[l]] for l in active}
    z = {l: [AU[l]] for l in active}
    w = [AZERO]
    for n in range(1, N + 1):
        for i in active:
            z[i].append(asum(amul(Z[i][l], p[l][n - 1]) for l in active))
        for i in active:
            acc = asum(amul(aconj(z[i][m]), p[i][n - m]) for m in range(1, n + 1))
            p[i].append(amul(aneg(AU[i]), acc))
        w.append(amul(zeta, asum(amul(AU[l], p[l][n - 1]) for l in active)))
    return [asum(amul(w[m], aconj(w[n - m])) for m in range(n + 1)) for n in range(N + 1)]


def unit(x):
    """disc containing e^{ia} with tan(a/2) = x (float), from ((1-x^2) + 2ix)/(1+x^2)"""
    d = 1 + x * x
    return (complex((1 - x * x) / d, 2 * x / d), 8 * 2.0 ** -53)


def disc_interval(lo, hi):
    c = (lo + hi) / 2
    return (complex(c, 0), up(up((hi - lo) / 2) + EPS * abs(c)))


def box_params(s, r, g):
    """AD discs for zeta = e^{i theta}, gamma = g e^{i phi} over a box, with derivatives in (s, r, g):
    d zeta/ds = i zeta 2/(1+s^2), d gamma/dr = i gamma 2/(1+r^2), d gamma/dg = e^{i phi};
    |e^{i theta(s)} - e^{i theta(s_c)}| <= 2|s - s_c|."""
    sc, rc = (s[0] + s[1]) / 2, (r[0] + r[1]) / 2
    zc = unit(sc)
    zeta_v = (zc[0], up(zc[1] + 2 * up((s[1] - s[0]) / 2 * (1 + EPS))))
    ec = unit(rc)
    e_v = (ec[0], up(ec[1] + 2 * up((r[1] - r[0]) / 2 * (1 + EPS))))
    gam_v = dmul(disc_interval(g[0], g[1]), e_v)
    Ds = disc_interval(2 / (1 + s[1] * s[1]) * (1 - 1e-15), 2 / (1 + s[0] * s[0]) * (1 + 1e-15))
    Dr = disc_interval(2 / (1 + r[1] * r[1]) * (1 - 1e-15), 2 / (1 + r[0] * r[0]) * (1 + 1e-15))
    I = (1j, 0.0)
    return ((zeta_v, [dmul(I, dmul(zeta_v, Ds)), DZERO, DZERO]),
            (gam_v, [DZERO, dmul(I, dmul(gam_v, Dr)), e_v]))


def Ecoef(zeta, gam, N):
    """E_n = (|w_one|^2)_n - (|w_two|^2)_n as (center, radius) with derivative discs"""
    a = series(zeta, gam, [0], N)
    b = series(zeta, gam, [0, 1], N)

    def re(x, y):
        v = x[0].real - y[0].real
        return (v, up(up(x[1] + y[1]) + EPS * abs(v)))
    return [(re(x[0], y[0]), [re(da, db) for da, db in zip(x[1], y[1])]) for x, y in zip(a, b)]


NS = 20   # series order


def centered(s, r, g):
    """E_n over the box within center value +- (radius + var_n), var_n = sum_k sup|dE_n/dk| * halfwidth_k
    (mean value theorem in the real parameters); also the per-parameter parts of var_n."""
    sc, rc, gc = (s[0] + s[1]) / 2, (r[0] + r[1]) / 2, (g[0] + g[1]) / 2
    Ec = Ecoef(const(unit(sc)), const(dmul((complex(gc, 0), 0.0), unit(rc))), NS)
    Eb = Ecoef(*box_params(s, r, g), NS)
    hw = [up((x[1] - x[0]) / 2 * (1 + EPS)) for x in (s, r, g)]
    cen = [e[0] for e in Ec]
    var, vk = [], [[], [], []]
    for e in Eb:
        v = 0.0
        for k, ((dc, dr), h) in enumerate(zip(e[1], hw)):
            x = up(up(mag(dc) + dr) * h)
            vk[k].append(x)
            v = up(v + x)
        var.append(v)
    return cen, var, vk


RP = F(21, 50)   # polydisc radius in z


def TM(ghi):
    """For complex |t| <= T the fixed point (e, e~) with |e_i|, |e~_i| <= RP exists, is unique and holomorphic,
    and |E(t)| <= M (Part B)."""
    g = F(ghi)
    T = min(RP * (1 - RP) / (1 + g * (1 + RP)), (1 - RP) ** 2 / (1 + 2 * g) * F(999, 1000))
    M = T * T * (1 + (1 + RP) ** 2) / (1 - RP) ** 2
    return T, M


def tailH(ghi, tb):
    """|sum_{n > NS} E_n t^{n-4}| <= (M/T^4) x^(NS-3)/(1-x), x = |t|/T (Cauchy: |E_n| <= M/T^n)"""
    T, M = TM(ghi)
    x = F(tb) / T
    assert x < 1
    return up(float(M / T ** 4 * x ** (NS - 3) / (1 - x)) * (1 + 1e-9))


def cos_lo(r):
    r = F(r)
    return dn(float((1 - r * r) / (1 + r * r)))


def Hrange(cen, var, ta, tb, sign):
    """interval Horner for sum_{n=4}^{NS} E_n (sign t)^{n-4}, t in [ta, tb]"""
    lo_t, hi_t = (ta, tb) if sign > 0 else (-tb, -ta)
    e = up(var[NS] + cen[NS][1])
    v = (dn(cen[NS][0] - e), up(cen[NS][0] + e))
    for n in range(NS - 1, 3, -1):
        p = (v[0] * lo_t, v[0] * hi_t, v[1] * lo_t, v[1] * hi_t)
        e = up(var[n] + cen[n][1])
        v = (dn(dn(min(p)) + dn(cen[n][0] - e)), up(up(max(p)) + up(cen[n][0] + e)))
    return v


def check_box(box, mode, nt=8):
    """exports: E(t)/t^3 = E3 + t H(t) > 0 on (0, k + (1+g)k^2]; imports: E3 - tau H(-tau) > 0 on (0, k],
    with E3 = 2 Re gamma >= 2 g_lo cos(phi_hi) exactly. Returns (True, margin) or (False, split dimension)."""
    s, r, g = box
    cen, var, vk = centered(s, r, g)
    E3lo = max(dn(2 * g[0] * cos_lo(r[1])), 0.0)
    tmax = float(KMAX + (1 + F(g[1])) * KMAX * KMAX if mode == 'exp' else KMAX) * (1 + 1e-12)
    worst = INF
    for i in range(nt):
        ta, tb = tmax * i / nt, tmax * (i + 1) / nt
        tl = tailH(g[1], tb)
        if mode == 'exp':
            Hlo = dn(Hrange(cen, var, ta, tb, 1)[0] - tl)
            m = Hlo if Hlo > 0 else dn(E3lo + dn(tb * Hlo))
        else:
            Hhi = up(Hrange(cen, var, ta, tb, -1)[1] + tl)
            m = dn(E3lo - up(tb * Hhi if Hhi > 0 else ta * Hhi))
        if not m > 0:
            c = [sum(v[n] * tb ** (n - 4) for n in range(4, NS + 1)) for v in vk]
            return False, max(range(3), key=lambda k: c[k])
        worst = min(worst, m)
    return True, worst


def certify(task):
    """adaptive bisection over a slab: theta in [0, pi/2], phi in [0, phi_max], g in [g0, g1]"""
    mode, g0, g1, rmax = task
    todo = [((i / 4, (i + 1) / 4), (rmax * j / 8, rmax * (j + 1) / 8), (g0, g1)) for i in range(4) for j in range(8)]
    npass = nchk = 0
    worst = INF
    while todo:
        b = todo.pop()
        ok, info = check_box(b, mode)
        nchk += 1
        if ok:
            npass += 1
            worst = min(worst, info)
            continue
        lo, hi = b[info]
        if hi - lo < 1e-4:
            return dict(ok=False, box=b, task=task)
        mid = (lo + hi) / 2
        b1, b2 = list(b), list(b)
        b1[info], b2[info] = (lo, mid), (mid, hi)
        todo += [tuple(b1), tuple(b2)]
    return dict(ok=True, boxes=npass, checks=nchk, worst=worst, task=task)


def r_of(X):
    """tan(phi/2) for tan(phi) = X, rounded up"""
    return (math.sqrt(1 + X * X) - 1) / X + 1e-12


EXPORT_SLABS = [(2.0 + 0.25 * i, min(2.25 + 0.25 * i, 4.57)) for i in range(11)]
IMPORT_SLABS = [(2.0, 2.25, 13.3), (2.25, 2.5, 12.4), (2.5, 2.75, 11.6), (2.75, 3.0, 11.0), (3.0, 3.25, 10.4),
                (3.25, 3.5, 9.8), (3.5, 3.75, 9.3), (3.75, 4.0, 8.9), (4.0, 4.25, 8.4), (4.25, 4.5, 8.1),
                (4.5, 4.57, 8.0)]


# ================================================================================== Part D machinery (floating point)
W3 = cmath.exp(2j * math.pi / 3)
UF = [1, W3 ** 2, W3]


def fseries(zeta, gam, active, N):
    Z = [[zeta * (i == l) + gam for l in range(3)] for i in range(3)]
    p = {l: [UF[l]] for l in active}
    z = {l: [UF[l]] for l in active}
    w = [0j]
    for n in range(1, N + 1):
        for i in active:
            z[i].append(sum(Z[i][l] * p[l][n - 1] for l in active))
        for i in active:
            p[i].append(-UF[i] * sum(z[i][m].conjugate() * p[i][n - m] for m in range(1, n + 1)))
        w.append(zeta * sum(UF[l] * p[l][n - 1] for l in active))
    return [sum(w[m] * w[n - m].conjugate() for m in range(n + 1)).real for n in range(N + 1)]


def fE(th, g, ph, N=30):
    zeta, gam = cmath.exp(1j * th), g * cmath.exp(1j * ph)
    return [a - b for a, b in zip(fseries(zeta, gam, [0], N), fseries(zeta, gam, [0, 1], N))]


def fsolve(th, g, ph, t):
    zeta, gam = cmath.exp(1j * th), g * cmath.exp(1j * ph)
    Z = [[zeta * (i == l) + gam for l in range(3)] for i in range(3)]
    z = list(UF)
    for _ in range(5000):
        p = [t[j] / z[j].conjugate() for j in range(3)]
        zn = [UF[i] + sum(Z[i][l] * p[l] for l in range(3)) for i in range(3)]
        d = max(abs(zn[i] - z[i]) for i in range(3))
        z = zn
        if d < 1e-15:
            break
    return z


def fw(th, g, ph, t):
    z = fsolve(th, g, ph, t)
    return sum(UF[i] * z[i] for i in range(3))


def fG(th, g, ph, tau):
    e = fE(th, g, ph)
    return sum(e[n] * (-tau) ** n for n in range(len(e))) / (-tau ** 3)


def eone(th, g, ph, k, sgn):
    mu = cmath.exp(1j * th) + g * cmath.exp(1j * ph)
    return mu.real * k * k + k * math.sqrt(1 - k * k * mu.imag ** 2) if sgn > 0 else \
        k * math.sqrt(1 - k * k * mu.imag ** 2) - mu.real * k * k


def flip(g, th, k):
    """critical return X/R: two phases set the import limit below it (E(-e_one) < 0), one phase above"""
    def two(ph):
        return fG(th, g, ph, eone(th, g, ph, k, -1)) > 0
    a, b = 0.0, math.pi / 2
    if two(b):
        return INF
    for _ in range(40):
        m = (a + b) / 2
        a, b = (m, b) if two(m) else (a, m)
    return math.tan(a)


# ==================================================================================
if __name__ == '__main__':
    print("Part A: corner reduction for every symmetric line with |b| <= 4.57|a| (exact rationals)")
    sgrid = [F(x) for x in (220, 225, 230, 235, 236, 237, 238, 239, 240)]
    for sgn, name in ((1, 'exports'), (-1, 'imports')):
        rows, allok = [], True
        for s1, s2 in zip(sgrid, sgrid[1:]):
            res = theorem(GMAX, s1, s2, sgn)
            allok = allok and res['ok']
            rows.append('%d-%d V: n=%s' % (s1, s2, res.get('n', res.get('why'))))
        check("A1 Theorem A' (L), (U), (P) at b = 4.57 on every s-interval, %s" % name, allok, '; '.join(rows))
    res = theorem(F(5), F(235), F(240), 1)
    check("A2 the same parameter-free bounds fail at b = 5 (exports, 235-240 V), so 4.57 is near the reach of this method",
          not res['ok'], res.get('why', ''))

    print("\nPart B: polydisc constants (exact)")
    T, M = TM(GMAX)
    qx = F(math.floor((KMAX + (1 + GMAX) * KMAX ** 2) * 10 ** 7) + 1, 10 ** 7)
    rloc = location(GMAX, qx)[2]     # every physical root on the export box has |z_i - u_i| <= rloc (Part A, (L))
    okB = (T * (1 + GMAX * (1 + RP)) / (1 - RP) <= RP and T * (1 + 2 * GMAX) / (1 - RP) ** 2 < 1
           and KMAX + (1 + GMAX) * KMAX ** 2 < T and rloc < RP)
    check("B1 self-map and contraction of the (e, e~) ball of radius 21/50 for |t| <= T, g <= 4.57; domain and physical root inside",
          okB, "T = %.5f, M = %.5f, largest |t| = %.5f, ratio %.3f, tail factor M/T^4 = %.0f, physical root radius %.4f"
          % (T, M, float(KMAX + (1 + GMAX) * KMAX ** 2), float((KMAX + (1 + GMAX) * KMAX ** 2) / T), float(M / T ** 4),
             float(rloc)))
    check("B2 Cauchy tail of H beyond order 20 at the largest |t| is below 0.05",
          tailH(4.57, float(KMAX + (1 + GMAX) * KMAX ** 2)) < 0.05, "%.2e" % tailH(4.57, float(KMAX + (1 + GMAX) * KMAX ** 2)))

    print("\nPart C: interval Taylor certificates (all cores)")
    tasks = [('exp', g0, g1, 1.0) for g0, g1 in EXPORT_SLABS] + [('imp', g0, g1, r_of(X)) for g0, g1, X in IMPORT_SLABS]
    t1 = time.time()
    with Pool(os.cpu_count()) as pool:
        out = pool.map(certify, tasks, chunksize=1)
    exp_out = [o for o in out if o['task'][0] == 'exp']
    imp_out = [o for o in out if o['task'][0] == 'imp']
    check("C1 exports: one phase sets the limit for every line with 2 <= |b|/|a| <= 4.57, every phase and return angle",
          all(o['ok'] for o in exp_out), "%d boxes, %d checks, smallest margin %.2e"
          % (sum(o.get('boxes', 0) for o in exp_out), sum(o.get('checks', 0) for o in exp_out),
             min(o.get('worst', -1) for o in exp_out)))
    detail = '; '.join('%.2f-%.2f: X/R <= %.1f' % (g0, g1, X) for g0, g1, X in IMPORT_SLABS)
    check("C2 imports: two phases set the limit for every phase angle when the return X/R is at most",
          all(o['ok'] for o in imp_out), detail + " (%d boxes, %.0f s)" % (sum(o.get('boxes', 0) for o in imp_out), time.time() - t1))
    f1 = certify(('imp', 4.5, 4.57, r_of(8.3)))
    f2 = certify(('imp', 2.0, 2.25, r_of(15.0)))
    check("C3 the same certificate fails past the critical value (g 4.5-4.57 at X/R 8.3; g 2-2.25 at X/R 15)",
          not f1['ok'] and not f2['ok'], "stuck at return X/R %.3f and %.3f"
          % tuple(2 * x / (1 - x * x) for x in (f1['box'][1][0], f2['box'][1][0])))

    print("\nPart D: floating-point consistency")
    random.seed(7)
    errs, e34 = 0.0, 0.0
    for _ in range(40):
        th, ph, g = random.uniform(0, math.pi / 2), random.uniform(0, math.pi / 2), random.uniform(2, 4.57)
        e = fE(th, g, ph)
        e34 = max(e34, abs(e[3] - 2 * g * math.cos(ph)), abs(e[4] - (3 * g * g - 4 * g * math.cos(th + ph))) / (3 * g * g),
                  max(abs(e[n]) for n in range(3)))
        for t in (0.004, 0.0147, -0.0136):
            d = abs(fw(th, g, ph, [t, 0, 0])) ** 2 - abs(fw(th, g, ph, [t, t, 0])) ** 2
            errs = max(errs, abs(sum(e[n] * t ** n for n in range(len(e))) - d) / abs(d))
    check("D1 the order-30 series matches direct solves of the operating point", errs < 1e-8, "largest relative error %.1e" % errs)
    check("D2 E_0 = E_1 = E_2 = 0, E_3 = 2 Re gamma, E_4 = 3g^2 - 4g cos(theta + phi) at 40 random lines", e34 < 1e-9, "%.1e" % e34)
    bad = 0
    for _ in range(40):
        th, ph, g = random.uniform(0, math.pi / 2), random.uniform(0, math.pi / 2), random.uniform(2, 4.57)
        for sgn in (1, -1):
            k = 3 / random.uniform(220, 240)
            lo, hi = 0.0, 0.03
            for _ in range(50):
                m = (lo + hi) / 2
                lo, hi = (m, hi) if abs(fw(th, g, ph, [sgn * m, 0, 0])) < k else (lo, m)
            bad += abs(lo - eone(th, g, ph, k, sgn)) > 1e-12
    check("D3 one-phase limits match the closed form Re(mu) k^2 +- k sqrt(1 - k^2 Im(mu)^2)", bad == 0, "%d mismatches" % bad)
    random.seed(11)
    bad, used = 0, 0.0
    for _ in range(60):
        w = random.choice([0.02, 0.05, 0.1])
        s0, r0, g0 = random.uniform(0, 1 - w), random.uniform(0, 1 - w), random.uniform(2, 4.47)
        box = ((s0, s0 + w), (r0, r0 + w), (g0, g0 + 0.1))
        cen, var, _ = centered(*box)
        s, r, g = (random.uniform(*x) for x in box)
        e = fE(2 * math.atan(s), g, 2 * math.atan(r), NS)
        for n in range(4, NS + 1):
            allow = var[n] + cen[n][1]
            used = max(used, abs(e[n] - cen[n][0]) / allow)
            bad += abs(e[n] - cen[n][0]) > allow
    check("D4 centered enclosures contain the floating-point coefficients at random points", bad == 0, "largest used fraction %.3f" % used)
    rows = []
    for s in (220, 230):
        vals = []
        for g in (2.0, 3.0, 4.0, 4.57):
            vals.append(min(flip(g, math.radians(d), 3 / s) for d in range(60, 91)))
        rows.append('%d V: %s' % (s, ', '.join('%.2f' % v for v in vals)))
    certified = [13.3, 11.0, 8.9, 8.0]
    ok = all(c < v for c, v in zip(certified, [min(flip(g, math.radians(d), 3 / 220) for d in range(60, 91)) for g in (2.25, 3.0, 4.0, 4.57)]))
    check("D5 critical return X/R (smallest over phase angles 60-90 deg) at g = 2, 3, 4, 4.57 lies above the certified values",
          ok, '; '.join(rows))
    print("\n%d/%d checks passed in %.0f s" % (sum(RESULTS), len(RESULTS), time.time() - T0))
