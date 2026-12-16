#!/usr/bin/env python3
"""SIGNED_HEAVY checker: which signed corner sets the symmetric signed cap on symmetric (transposed) lines whose
return coupling is between 2 and 4.57 times the phase impedance, for every phase angle and every return X/R up
to 1000, at every s in [220, 240] V.

Standard library only. Reuses the exact-rational and disc-arithmetic machinery of heavy_phase_order.py.
Part A is exact rational arithmetic (Theorem A' of RETURN_SPLIT on the signed cube, and a lower bound for |w| at
the one-export-two-imports vertex). Part B checks the polydisc constants exactly. Part C is the rigorous interval
Taylor certificate (midpoint-radius complex arithmetic with outward rounding, centered forms in the angle and
coupling parameters, Cauchy tail); it uses all cores (about 3 min on 4 cores). Part D is floating point. See
SIGNED_HEAVY.md.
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import heavy_phase_order as HP  # noqa: E402

T0 = time.time()
RESULTS = []
GMAX = F(457, 100)       # |b| <= 4.57 |a|
QA = F(3, 400)           # cube half-width for 220 <= s <= 230 V, and the certificate range of tau
QB = F(9, 1250)          # cube half-width for 230 <= s <= 240 V
XR = 1000.0              # certified return X/R
upq, dnq, sqrt_up, lam_u2 = HP.upq, HP.dnq, HP.sqrt_up, HP.lam_u2
up, dn, EPS, mag = HP.up, HP.dn, HP.EPS, HP.mag
dmul, const, unit, box_params, cos_lo = HP.dmul, HP.const, HP.unit, HP.box_params, HP.cos_lo
aadd, amul, aconj, aneg, asum, AZERO, AU = HP.aadd, HP.amul, HP.aconj, HP.aneg, HP.asum, HP.AZERO, HP.AU
INF = math.inf
V = [1, -1, -1]          # t = tau v: tau > 0 is EII (one export, two imports), tau < 0 is EEI


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print("%s %s%s" % ("PASS" if ok else "FAIL", name, (": " + detail) if detail else ""), flush=True)


# ================================================================================== Part A
def box_check(lo, hi, b, r, s1, s2):
    """Condition (P) of Theorem A' on one box of the signed cube, for Zhat = zeta I + gamma 11^T with beta = gamma,
    A = zeta I, |gamma| <= b, Re zeta >= 0: alpha = I, |v_j| = 1, c = zeta u^2, v o u^2 = zeta 1.
    Every box lies in one orthant. Lambda^i <= |1 + zeta t_i| + b lambda_B(u) with |1 + zeta t_i| <= 1 + q_i if the
    box allows t_i > 0 and <= 1 + q_i^2/2 otherwise; the lower voltage bound (HEAVY_PHASE_ORDER Lemma 2) uses
    |1 + zeta t_i| >= 1 if t_i >= 0 on the box and >= 1 - q_i otherwise."""
    vals = [(lo[l], hi[l]) for l in range(3)]
    ql = [max(abs(lo[l]), abs(hi[l])) for l in range(3)]
    Q = sum(ql)
    lu = sqrt_up(lam_u2(vals))                                   # lambda_B(u) = lambda_B(u^2) = lambda_B(c)
    l1 = max(abs(sum(t)) for t in itertools.product(*vals))     # lambda_B(v o u^2) = max |t_1 + t_2 + t_3|

    def consts(rho):
        d = upq(1 / (1 - rho))
        tau = upq(lu + d * rho * Q)
        kap = upq(d * d * sum(x * x for x in ql))
        if b * tau >= 1:
            return None
        H = upq((lu + kap) / (1 - b * tau))
        G = upq(kap + b * tau * H)
        R = upq(max(ql[i] + b * lu + d * rho * ql[i] for i in range(3)) + b * G)
        Lam = [(1 + ql[i] * ql[i] / 2 if hi[i] <= 0 else 1 + ql[i]) + b * lu for i in range(3)]
        Zi = [upq(Lam[i] + d * rho * ql[i] + b * G) for i in range(3)]
        low = [(1 if lo[i] >= 0 else 1 - ql[i]) - b * lu - d * rho * ql[i] - b * G for i in range(3)]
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
    return True, (worst, max(Zi), min(low))


def location(b, q):
    """(L) on the cube [-q, q]^3: lambda_T(u) = lambda_T(u^2) = 2q (vertex (q, -q, -q)), so
    q + d q r <= r_a and 2q + b H tau + 3 d q r_a <= H with r = r_a + b H < 1, tau = 2q + 3 d q r."""
    ra, H = q, 2 * q
    for _ in range(200):
        r = ra + b * H
        if r >= 1:
            return None
        d = 1 / (1 - r)
        tau = 2 * q + 3 * d * q * r
        ra2, H2 = q + d * q * r, 2 * q + b * H * tau + 3 * d * q * ra
        ra, H = F(round(float(ra2) * 1e12) + 1, 10 ** 12), F(round(float(H2) * 1e12) + 1, 10 ** 12)
    ra *= F(1000001, 1000000)
    H *= F(1000001, 1000000)
    r = ra + b * H
    if r >= 1:
        return None
    d = 1 / (1 - r)
    tau = 2 * q + 3 * d * q * r
    if q + d * q * r <= ra and 2 * q + b * H * tau + 3 * d * q * ra <= H:
        return ra, H, r
    return None


def theorem(b, q, s1, s2, ns=(2, 4)):
    """(L), (U) and (P) of Theorem A' on the cube [-q, q]^3, partitioned into n^3 equal boxes (n even)."""
    loc = location(b, q)
    if loc is None:
        return dict(ok=False, why='location')
    ra, H, r = loc
    M = 1 + 3 * b
    rho_u = max(r, F(12, 10) * M * q)
    if not (rho_u < 1 and M * q / (1 - rho_u) ** 2 < 1):
        return dict(ok=False, why='U')
    for n in ns:
        okall, worst, why, zmax, lmin = True, None, '', F(0), F(9)
        pts = [-q + 2 * q * F(i, n) for i in range(n + 1)]
        for idx in itertools.product(range(n), repeat=3):
            ok, info = box_check([pts[i] for i in idx], [pts[i + 1] for i in idx], b, r, s1, s2)
            if not ok:
                okall, why = False, info
                break
            worst = info[0] if worst is None else min(worst, info[0])
            zmax, lmin = max(zmax, info[1]), min(lmin, info[2])
        if okall:
            return dict(ok=True, n=n, r=r, worst=worst, zmax=zmax, lmin=lmin)
    return dict(ok=False, why='P ' + why)


def vertex_lower(b, q, r):
    """Lower bound for G(q) = |w| at t = q(1, -1, -1) from Theorem A''s refinement on the one-point box:
    w = zeta sum u_i^2 t_i - sum_i v_i t_i u_i p_i conj(e_i), |zeta sum u_i^2 t_i| = 2q, so
    G(q) >= 2q - b H (|t_1 + t_2 + t_3| + d rho Q) - d^2 sum q_i^2."""
    t = [q, -q, -q]
    ql = [q] * 3
    Q = 3 * q
    lu = sqrt_up(lam_u2([(x, x) for x in t]))
    l1 = abs(sum(t))

    def consts(rho):
        d = upq(1 / (1 - rho))
        tau = upq(lu + d * rho * Q)
        kap = upq(d * d * sum(x * x for x in ql))
        H = upq((lu + kap) / (1 - b * tau))
        G = upq(kap + b * tau * H)
        R = upq(max(ql[i] + b * lu + d * rho * ql[i] for i in range(3)) + b * G)
        return d, H, R
    rho = r
    c = consts(rho)
    for _ in range(60):
        if c[2] < rho * (1 - F(1, 10 ** 6)):
            rho, c = c[2], consts(c[2])
        else:
            break
    d, H, _ = c
    return dnq(2 * q - b * H * (l1 + d * rho * Q) - d * d * sum(x * x for x in ql))


# ================================================================================== Part C machinery
def series3(zeta, gam, N):
    """Taylor coefficients of |w|^2 in tau at t = tau (1, -1, -1):
    z_{i,n} = sum_l Zhat_il v_l p_{l,n-1}, p_{l,0} = u_l, p_{l,n} = -u_l sum_{m=1}^n conj(z_{l,m}) p_{l,n-m},
    w_n = zeta sum_l u_l v_l p_{l,n-1}."""
    Z = [[aadd(zeta, gam) if i == l else gam for l in range(3)] for i in range(3)]
    p = [[AU[l]] for l in range(3)]
    z = [[AU[l]] for l in range(3)]
    w = [AZERO]
    for n in range(1, N + 1):
        pv = [p[l][n - 1] if V[l] > 0 else aneg(p[l][n - 1]) for l in range(3)]
        for i in range(3):
            z[i].append(asum(amul(Z[i][l], pv[l]) for l in range(3)))
        for i in range(3):
            acc = asum(amul(aconj(z[i][m]), p[i][n - m]) for m in range(1, n + 1))
            p[i].append(amul(aneg(AU[i]), acc))
        w.append(amul(zeta, asum(amul(AU[l], pv[l]) for l in range(3))))
    return [asum(amul(w[m], aconj(w[n - m])) for m in range(n + 1)) for n in range(N + 1)]


def Dcoef(zeta, gam, N):
    """D(tau) = G(tau)^2 - G(-tau)^2 = sum D_n tau^n: D_n = 2 Re Phi_n for odd n, 0 for even n"""
    out = []
    for n, x in enumerate(series3(zeta, gam, N)):
        if n % 2 == 0:
            out.append(((0.0, 0.0), [(0.0, 0.0)] * 3))
            continue

        def re2(dd):
            v = 2 * dd[0].real
            return (v, up(2 * dd[1] + EPS * abs(v)))
        out.append((re2(x[0]), [re2(dd) for dd in x[1]]))
    return out


NS = 21   # series order


def centered(s, r, g):
    """D_n over the box within center value +- (radius + var_n), var_n = sum_k sup|dD_n/dk| * halfwidth_k"""
    sc, rc, gc = (s[0] + s[1]) / 2, (r[0] + r[1]) / 2, (g[0] + g[1]) / 2
    Dc = Dcoef(const(unit(sc)), const(dmul((complex(gc, 0), 0.0), unit(rc))), NS)
    Db = Dcoef(*box_params(s, r, g), NS)
    hw = [up((x[1] - x[0]) / 2 * (1 + EPS)) for x in (s, r, g)]
    cen = [e[0] for e in Dc]
    var, vk = [], [[], [], []]
    for e in Db:
        v = 0.0
        for k, ((dc, dr), hh) in enumerate(zip(e[1], hw)):
            x = up(up(mag(dc) + dr) * hh)
            vk[k].append(x)
            v = up(v + x)
        var.append(v)
    return cen, var, vk


RP = F(21, 50)   # polydisc radius


def TM3(ghi):
    """For complex |tau| <= T the fixed point (e, e~) with |e_i|, |e~_i| <= RP exists, is unique and holomorphic,
    and |D(tau)| <= M (Part B, Lemma 3 of the note)."""
    g = F(ghi)
    T = min(RP * (1 - RP) / (1 + g * (2 + RP)), (1 - RP) ** 2 / (1 + 3 * g) * F(999, 1000))
    M = 2 * T * T * (2 + RP) ** 2 / (1 - RP) ** 2
    return T, M


def tailH(ghi, tb):
    """|sum_{n > NS} D_n tau^{n-5}| <= (M/T^5) x^(NS-4)/(1-x), x = |tau|/T (Cauchy: |D_n| <= M/T^n)"""
    T, M = TM3(ghi)
    x = F(tb) / T
    assert x < 1
    return up(float(M / T ** 5 * x ** (NS - 4) / (1 - x)) * (1 + 1e-9))


def Hrange(cen, var, ya, yb):
    """interval Horner in y = tau^2 >= 0 for H = sum_j D_{5+2j} y^j, y in [ya, yb]"""
    top = NS if NS % 2 else NS - 1
    e = up(var[top] + cen[top][1])
    v = (dn(cen[top][0] - e), up(cen[top][0] + e))
    for n in range(top - 2, 4, -2):
        p = (v[0] * ya, v[0] * yb, v[1] * ya, v[1] * yb)
        e = up(var[n] + cen[n][1])
        v = (dn(dn(min(p)) + dn(cen[n][0] - e)), up(up(max(p)) + up(cen[n][0] + e)))
    return v


def check_box(box, nt=6):
    """D(tau)/tau^3 = D_3 + tau^2 H(tau) > 0 on (0, QA], with D_3 = 16 g cos(phi) >= 16 g_lo cos(phi_hi) exactly.
    Returns (True, margin) or (False, split dimension)."""
    s, r, g = box
    cen, var, vk = centered(s, r, g)
    D3lo = max(dn(16 * g[0] * cos_lo(r[1])), 0.0)
    tmax = float(QA) * (1 + 1e-12)
    worst = INF
    for i in range(nt):
        ta, tb = tmax * i / nt, tmax * (i + 1) / nt
        ya, yb = dn(ta * ta), up(tb * tb)
        Hlo = dn(Hrange(cen, var, ya, yb)[0] - tailH(g[1], tb))
        m = dn(D3lo + dn(ya * Hlo if Hlo > 0 else yb * Hlo))
        if not m > 0:
            c = [sum(v[n] * tb ** (n - 5) for n in range(5, NS + 1)) for v in vk]
            return False, max(range(3), key=lambda k: c[k])
        worst = min(worst, m)
    return True, worst


def certify(task):
    """adaptive bisection over a slab: theta in [0, pi/2], phi in [0, phi_max], g in [g0, g1]"""
    g0, g1, rmax = task
    todo = [((i / 4, (i + 1) / 4), (rmax * j / 8, rmax * (j + 1) / 8), (g0, g1)) for i in range(4) for j in range(8)]
    npass = nchk = 0
    worst = INF
    while todo:
        b = todo.pop()
        ok, info = check_box(b)
        nchk += 1
        if ok:
            npass += 1
            worst = min(worst, info)
            continue
        lo, hi = b[info]
        if hi - lo < 1e-5:
            return dict(ok=False, box=b, task=task, checks=nchk)
        mid = (lo + hi) / 2
        b1, b2 = list(b), list(b)
        b1[info], b2[info] = (lo, mid), (mid, hi)
        todo += [tuple(b1), tuple(b2)]
    return dict(ok=True, boxes=npass, checks=nchk, worst=worst, task=task)


SLABS = [(2.0 + 0.25 * i, min(2.25 + 0.25 * i, 4.57)) for i in range(11)]


# ================================================================================== Part D machinery (floating point)
W3 = cmath.exp(2j * math.pi / 3)
UF = [1, W3 ** 2, W3]


def fD(th, g, ph, N=27):
    zeta, gam = cmath.exp(1j * th), g * cmath.exp(1j * ph)
    Z = [[zeta * (i == l) + gam for l in range(3)] for i in range(3)]
    p = [[UF[l]] for l in range(3)]
    z = [[UF[l]] for l in range(3)]
    w = [0j]
    for n in range(1, N + 1):
        pv = [V[l] * p[l][n - 1] for l in range(3)]
        for i in range(3):
            z[i].append(sum(Z[i][l] * pv[l] for l in range(3)))
        for i in range(3):
            p[i].append(-UF[i] * sum(z[i][m].conjugate() * p[i][n - m] for m in range(1, n + 1)))
        w.append(zeta * sum(UF[l] * pv[l] for l in range(3)))
    phi = [sum(w[m] * w[n - m].conjugate() for m in range(n + 1)).real for n in range(N + 1)]
    return [2 * x if n % 2 else 0.0 for n, x in enumerate(phi)]


def fG(th, g, ph, tau):
    return abs(HP.fw(th, g, ph, [tau, -tau, -tau]))


def fcap(th, g, ph, k):
    """signed cap by bisection on max(G(tau), G(-tau)) = k (nondecreasing in tau by the corner reduction)"""
    lo, hi = 0.0, 0.01
    for _ in range(40):
        m = (lo + hi) / 2
        if max(fG(th, g, ph, m), fG(th, g, ph, -m)) < k:
            lo = m
        else:
            hi = m
    return lo


def fcrit(th, g, tmax, nt=30):
    """largest return angle with D(tau) > 0 on (0, tmax], by bisection on a tau grid"""
    def ok(ph):
        c = fD(th, g, ph)
        return min(sum(c[n] * t ** (n - 3) for n in range(3, len(c))) for t in [tmax * (i + 1) / nt for i in range(nt)]) > 0
    lo, hi = 0.0, math.pi / 2
    if ok(hi):
        return hi
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if ok(mid) else (lo, mid)
    return lo


def crit_row(g):
    best = min((fcrit(math.radians(k), g, float(QA)), k) for k in range(0, 91, 3))
    return g, best[1], math.tan(best[0])


def cap_row(g):
    best = 0.0
    for th in range(0, 91, 10):
        for ph in range(0, 91, 10):
            best = max(best, fcap(math.radians(th), g, math.radians(ph), 3 / 220))
    return g, best


# ==================================================================================
if __name__ == '__main__':
    print("Part A: corner reduction on the signed cube and the cap bound (exact rationals)")
    rows, allok = [], True
    for q, s1, s2 in ((QA, F(220), F(230)), (QB, F(230), F(240))):
        res = theorem(GMAX, q, s1, s2)
        allok = allok and res['ok']
        rows.append('%d-%d V, half-width %s: n=%s, r=%.4f, max|z| <= %.4f (limit %.4f), min|z| >= %.4f, margin %.3f'
                    % (s1, s2, q, res.get('n', res.get('why')), float(res.get('r', 0)), float(res.get('zmax', 0)),
                       260 / float(s2), float(res.get('lmin', 0)), float(res.get('worst', 0))))
    check("A1 Theorem A' (L), (U), (P) on the signed cube at b = 4.57", allok, '; '.join(rows))
    rows, allok = [], True
    for q, s1 in ((QA, F(220)), (QB, F(230))):
        lb = vertex_lower(GMAX, q, location(GMAX, q)[2])
        allok = allok and lb > 3 / s1
        rows.append('G(%s) >= %.6f > 3/%d = %.6f' % (q, float(lb), s1, 3 / float(s1)))
    check("A2 the cap lies inside the cube: one-export-two-imports |w| at the cube vertex exceeds k", allok, '; '.join(rows))
    res = theorem(GMAX, QA, F(230), F(240))
    check("A3 the half-width 0.0075 fails the upper voltage bound at 240 V (why two half-widths)", not res['ok'],
          res.get('why', ''))

    print("\nPart B: polydisc constants (exact)")
    T, M = TM3(GMAX)
    rloc = location(GMAX, QA)[2]
    okB = (T * (1 + GMAX * (2 + RP)) / (1 - RP) <= RP and T * (1 + 3 * GMAX) / (1 - RP) ** 2 < 1
           and QA < T and rloc < RP)
    check("B1 self-map and contraction of the (e, e~) polydisc of radius 21/50 for |tau| <= T, g <= 4.57; range and physical root inside",
          okB, "T = %.5f, M = %.5f, ratio %.3f, M/T^5 = %.3g, physical root radius %.4f"
          % (T, M, float(QA / T), float(M / T ** 5), float(rloc)))
    tl = tailH(4.57, float(QA))
    d3 = 16 * 2 * math.cos(math.atan(XR))
    check("B2 the Cauchy tail beyond order 21 adds at most tau^2 x tail to D/tau^3 at tau = 0.0075, below 0.1% of the smallest D_3",
          float(QA) ** 2 * tl < 1e-3 * d3, "tail of H %.3f, tau^2 x tail = %.1e, smallest D_3 = 16 x 2 x cos(arctan 1000) = %.4f"
          % (tl, float(QA) ** 2 * tl, d3))

    print("\nPart C: interval Taylor certificate (all cores)")
    t1 = time.time()
    rmax = HP.r_of(XR)
    with Pool(os.cpu_count()) as pool:
        out = pool.map(certify, [(g0, g1, rmax) for g0, g1 in SLABS], chunksize=1)
        fail = pool.map(certify, [(4.5, 4.57, HP.r_of(1100.0)), (2.0, 2.25, HP.r_of(2000.0))], chunksize=1)
    check("C1 G(tau) > G(-tau) on 0 < tau <= 0.0075 for 2 <= |b|/|a| <= 4.57, every phase angle, return X/R <= 1000",
          all(o['ok'] for o in out), "%d boxes, %d checks, smallest margin %.2e, %.0f s"
          % (sum(o.get('boxes', 0) for o in out), sum(o.get('checks', 0) for o in out),
             min(o.get('worst', -1) for o in out), time.time() - t1))
    check("C2 the same certificate fails past the floating-point critical value (g 4.5-4.57 at X/R 1100; g 2-2.25 at 2000)",
          not fail[0]['ok'] and not fail[1]['ok'], "stuck at return X/R %.0f and %.0f"
          % tuple(2 * x / (1 - x * x) for x in (fail[0]['box'][1][0], fail[1]['box'][1][0])))

    print("\nPart D: floating-point consistency")
    random.seed(11)
    err = 0.0
    for _ in range(20):
        th, ph, g = random.uniform(0, math.pi / 2), random.uniform(0, math.pi / 2), random.uniform(2, 4.57)
        c = fD(th, g, ph)
        for tau in (0.003, float(QA)):
            D = fG(th, g, ph, tau) ** 2 - fG(th, g, ph, -tau) ** 2
            err = max(err, abs(D - sum(c[n] * tau ** n for n in range(len(c)))) / (16 * g * tau ** 3))
    check("D1 the order-27 series of D against direct solves at 20 random lines", err < 1e-8,
          "largest error %.1e of 16 g tau^3" % err)
    e3 = e5 = 0.0
    for _ in range(40):
        th, ph, g = random.uniform(-math.pi, math.pi), random.uniform(-math.pi, math.pi), random.uniform(0, 4.57)
        c = fD(th, g, ph)
        A = 1 + math.cos(2 * th) + 12 * g * g - 6 * g * math.cos(ph - th) - 32 * g * g * math.cos(ph) ** 2
        B = -3 * g * math.cos(th) - 5 * math.sin(ph) * math.sin(2 * th)
        e3 = max(e3, abs(c[1]), abs(c[3] - 16 * g * math.cos(ph)))
        e5 = max(e5, abs(c[5] - 16 * g * (A * math.cos(ph) + B)) / (1 + 16 * g * (abs(A) + abs(B))))
    check("D2 D_1 = 0, D_3 = 16 g cos(phi) and SIGNED_NEUTRAL's fifth-order law hold at 40 random lines up to 4.57",
          e3 < 1e-10 and e5 < 1e-10, "%.1e, %.1e" % (e3, e5))
    used = 0.0
    for _ in range(30):
        s0, r0, g0 = random.uniform(0, 0.95), random.uniform(0, 0.95), random.uniform(2, 4.5)
        box = ((s0, s0 + 0.03), (r0, r0 + 0.03), (g0, g0 + 0.05))
        cen, var, _ = centered(*box)
        s, r, g = random.uniform(*box[0]), random.uniform(*box[1]), random.uniform(*box[2])
        c = fD(2 * math.atan(s), g, 2 * math.atan(r))
        for n in range(5, NS + 1, 2):
            used = max(used, abs(c[n] - cen[n][0]) / (var[n] + cen[n][1]))
    check("D3 the centered enclosures contain the floating-point coefficients at random points", used <= 1,
          "at most %.3f of the allowed width used" % used)
    with Pool(os.cpu_count()) as pool:
        crit = pool.map(crit_row, [2.0, 2.5, 3.0, 3.5, 4.0, 4.57])
        caps = pool.map(cap_row, [2.0, 3.0, 4.0, 4.57])
    check("D4 floating-point critical return X/R on 0 < tau <= 0.0075 (worst phase angle) is above 1000",
          all(x > XR for _, _, x in crit), '; '.join('g=%.2f: %.0f at %d deg' % (g, x, k) for g, k, x in crit))
    check("D5 floating-point signed caps at 220 V on a 10-degree grid of both angles stay below 0.0075",
          all(c < float(QA) for _, c in caps), '; '.join('g=%.2f: %.6f' % (g, c) for g, c in caps))

    print("\n%d/%d checks passed in %.0f s" % (sum(RESULTS), len(RESULTS), time.time() - T0))
    sys.exit(0 if all(RESULTS) else 1)
