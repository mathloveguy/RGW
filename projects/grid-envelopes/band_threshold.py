#!/usr/bin/env python3
"""BAND_THRESHOLD checker: where the voltage band first binds on R16's boxes for symmetric (transposed) lines.

Standard library only. Uses heavy_phase_order.py (its condition (L) location bound and its outward-rounded disc
arithmetic) from the same folder. Part A: the parameter-free location and uniqueness conditions (exact rational
arithmetic). Part B: branch and bound over the phase angle, the return angle and the coupling ratio with
midpoint-radius complex discs and outward rounding, proving that the phase voltages stay inside [200, 260] V on
the export and import boxes. Part C: a line just above the threshold where a box whose vertices pass the neutral
test has a vertex outside the band (rigorous discs at one parameter point). Part D: floating point. See
BAND_THRESHOLD.md.
"""
import math
import os
import sys
import time
from fractions import Fraction as F
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import heavy_phase_order as HPO   # noqa: E402

T0 = time.time()
RESULTS = []
INF = math.inf
EPS = HPO.EPS
up, dn, dadd, dmul, dconj, mag = HPO.up, HPO.dn, HPO.dadd, HPO.dmul, HPO.dconj, HPO.mag
UD = HPO.UD


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print("%s %s%s" % ("PASS" if ok else "FAIL", name, (": " + detail) if detail else ""), flush=True)


# ============================================================================ disc arithmetic and parameters
def maglo(x):
    return dn(dn(abs(x[0]) * (1 - EPS)) - x[1])


def dinvc(x):
    """disc containing 1/conj(z) for every z in x = (c, r), |c| > r: the exact image has centre c/(|c|^2 - r^2)
    and radius r/(|c|^2 - r^2), and |c/(|c|^2 - r^2) - 1/conj(c)| = r^2/(|c| (|c|^2 - r^2))."""
    c, r = x
    m = dn(abs(c) * (1 - EPS))
    den = dn(dn(m * m) - up(r * r))
    if den <= 0:
        raise ValueError("disc contains 0")
    cf = 1 / c.conjugate()
    rad = up(up(r / den) + up(up(r * r) / dn(m * den)))
    return (cf, up(rad + 4 * EPS * abs(cf)))


def resum(x):
    """interval [lo, hi] containing Re z for z in the disc x"""
    return dn(x[0].real - x[1] - EPS * abs(x[0])), up(x[0].real + x[1] + EPS * abs(x[0]))


def dreal(lo, hi):
    return HPO.disc_interval(lo, hi)


def angle_disc(x0, x1):
    """disc containing e^{ia} for tan(a/2) in [x0, x1] (0 <= x0 <= x1 <= 1): |a'| = 2/(1+x^2) <= 2/(1+x0^2)"""
    xc = (x0 + x1) / 2
    c, r0 = HPO.unit(xc)
    return (c, up(up(r0 + 4 * EPS) + up(up(x1 - x0) / dn(1 + x0 * x0))))


def cs(x):
    """exact (cos, sin) of the angle a with tan(a/2) = x"""
    x = F(x)
    return (1 - x * x) / (1 + x * x), 2 * x / (1 + x * x)


def fup(x):
    """float upper bound of a Fraction"""
    f = float(x)
    return f if F(f) >= x else up(f)


def fdn(x):
    f = float(x)
    return f if F(f) <= x else dn(f)


def ebar(P, k, sgn):
    """upper bound over the parameter box P of the one-phase limit (HEAVY_PHASE_ORDER Lemma 1):
    exports Re(mu) k^2 + k sqrt(1 - k^2 Im(mu)^2), imports k sqrt(1 - k^2 Im(mu)^2) - Re(mu) k^2, with
    mu = e^{i theta} + g e^{i phi}; cos falls and sin rises with tan(a/2) on [0, 1]"""
    x0, x1, y0, y1, g0, g1 = [F(v) for v in P]
    c0, s0 = cs(x0)
    c1, _ = cs(x1)
    cy0, sy0 = cs(y0)
    cy1, _ = cs(y1)
    im_lo = s0 + g0 * sy0
    rt = HPO.sqrt_up(1 - k * k * im_lo * im_lo, 10 ** 15)
    if sgn > 0:
        return fup(k * k * (c0 + g1 * cy0) + k * rt)
    return fup(k * rt - k * k * (c1 + g0 * cy1))


# ============================================================================ enclosures
def zhat_apply(ze, gam, v):
    """Zhat v = zeta v + gamma (sum v) 1"""
    S = dadd(dadd(v[0], v[1]), v[2])
    gS = dmul(gam, S)
    return [dadd(dmul(ze, v[i]), gS) for i in range(3)]


def enclose(ze, gam, td, r0, it=60):
    """discs containing the root z = u + Zhat (t / conj z) that lies in prod D(u_l, r0), for every zeta in ze,
    gamma in gam and t_l in td[l]: the root is a fixed point, so it lies in the image of any disc product that
    contains it; keep the smaller disc componentwise"""
    z = [(UD[l][0], up(r0 + UD[l][1])) for l in range(3)]
    for _ in range(it):
        p = [dinvc(z[l]) for l in range(3)]
        zn = zhat_apply(ze, gam, [dmul(td[l], p[l]) for l in range(3)])
        zn = [dadd(UD[i], zn[i]) for i in range(3)]
        new = [zn[i] if zn[i][1] < z[i][1] else z[i] for i in range(3)]
        shrink = max(z[i][1] - new[i][1] for i in range(3))
        z = new
        if shrink <= 1e-4 * max(x[1] for x in z):
            break
    return z


def derivs(ze, gam, td, z, g1, qmax, it=60):
    """discs for dz/dt_j (j = 0, 1, 2): dz = Zhat(e_j p_j - t o p^2 o conj(dz)); a priori
    |dz|_inf <= M d / (1 - M q d^2) with M = 1 + 3 g1, d >= |p_l|"""
    p = [dinvc(z[l]) for l in range(3)]
    p2 = [dmul(p[l], p[l]) for l in range(3)]
    tp2 = [dmul(td[l], p2[l]) for l in range(3)]
    lows = [maglo(z[l]) for l in range(3)]
    if min(lows) <= 0:
        return None
    d = max(up(1 / x) for x in lows)
    M = up(1 + up(3 * g1))
    den = dn(1 - up(up(M * qmax) * up(d * d)))
    if den <= 0:
        return None
    R0 = up(up(M * d) / den)
    out = []
    for j in range(3):
        dz = [(0j, R0)] * 3
        for _ in range(it):
            v = [dadd(p[l] if l == j else HPO.DZERO, HPO.dneg(dmul(tp2[l], dconj(dz[l])))) for l in range(3)]
            nz = zhat_apply(ze, gam, v)
            new = [nz[i] if nz[i][1] < dz[i][1] else dz[i] for i in range(3)]
            shrink = max(dz[i][1] - new[i][1] for i in range(3))
            dz = new
            if shrink <= 1e-3 * max(x[1] for x in dz):
                break
        out.append(dz)
    return out


# ============================================================================ branch and bound (Part B)
class Job:
    """one s-interval [s1, s2] and one box kind: 'exp' t = e(P) tau with tau in [0,1]^3, 'imp' t = -e(P) tau"""

    def __init__(self, s1, s2, kind, r0, qmax):
        self.k = F(3) / F(s1)
        self.UB = fdn(F(260) / F(s2))
        self.LB = fup(F(200) / F(s1))
        self.sgn = 1 if kind == 'exp' else -1
        self.r0, self.qmax = r0, qmax


def tdiscs(job, e, T):
    if job.sgn > 0:
        return [dreal(dn(e * a), up(e * b)) for a, b in T]
    return [dreal(dn(-e * b), up(-e * a)) for a, b in T]


def pwidth(P, e):
    """rough size of the voltage spread caused by the parameter box"""
    x0, x1, y0, y1, g0, g1 = P
    return e * (2 * (x1 - x0) + 2 * g1 * (y1 - y0) + (g1 - g0))


def leaf(job, P, T, e=None):
    """returns ('ok', margin_up, margin_lo) or ('P', None, None) or ('T', j, None).
    If d|z_i|/dt_j has one sign on the whole box, the extreme of |z_i| over T is on the face where t_j is at the
    corresponding end, so that coordinate is fixed (faces are evaluated with the other coordinates free).
    e is the scale of the power box (default: the one-phase bound ebar; SIGNED_THRESHOLD passes a cap bound and
    tau in [-1, 1]^3)."""
    x0, x1, y0, y1, g0, g1 = P
    ze = angle_disc(x0, x1)
    gam = dmul(dreal(g0, g1), angle_disc(y0, y1))
    if e is None:
        e = ebar(P, job.k, job.sgn)
    if e > job.qmax:
        raise ValueError("box exceeds the location bound q")
    td = tdiscs(job, e, T)
    z = enclose(ze, gam, td, job.r0)
    need = []
    mu, ml = INF, INF
    for i in range(3):
        hi, lo = up(mag(z[i][0]) + z[i][1]), maglo(z[i])
        if hi >= job.UB:
            need.append((i, 1))
        else:
            mu = min(mu, job.UB - hi)
        if lo <= job.LB:
            need.append((i, -1))
        else:
            ml = min(ml, lo - job.LB)
    if not need:
        return ('ok', mu, ml)
    free = [j for j in range(3) if T[j][1] > T[j][0]]
    if not free:
        return ('P', None, None)
    dz = derivs(ze, gam, td, z, g1, job.qmax)
    if dz is None:
        return ('T', max(free, key=lambda j: T[j][1] - T[j][0]), None)
    pw = pwidth(P, e)
    for i, side in need:
        face = list(T)
        undecided = []
        for j in free:
            lo, hi = resum(dmul(dconj(z[i]), dz[j][i]))   # (1/2) d|z_i|^2 / dt_j
            dsg = job.sgn * side
            if lo > 0:
                end = 1 if dsg > 0 else 0
            elif hi < 0:
                end = 0 if dsg > 0 else 1
            else:
                undecided.append(j)
                continue
            face[j] = (T[j][end], T[j][end])
        zc = enclose(ze, gam, tdiscs(job, e, face), job.r0)
        if side > 0:
            hi = up(mag(zc[i][0]) + zc[i][1])
            ok = hi < job.UB
            if ok:
                mu = min(mu, job.UB - hi)
        else:
            lo = maglo(zc[i])
            ok = lo > job.LB
            if ok:
                ml = min(ml, lo - job.LB)
        if ok:
            continue
        if undecided:
            wide = max(undecided, key=lambda j: T[j][1] - T[j][0])
            tw = (T[wide][1] - T[wide][0]) * e * (1 + 3 * g1)
            if tw > pw:
                return ('T', wide, None)
        return ('P', None, None)
    return ('ok', mu, ml)


def split_P(P, e):
    x0, x1, y0, y1, g0, g1 = P
    w = [(x1 - x0) * 2 * e, (y1 - y0) * 2 * g1 * e, (g1 - g0) * e]
    d = max(range(3), key=lambda i: w[i])
    lo, hi = P[2 * d], P[2 * d + 1]
    m = (lo + hi) / 2
    a, b = list(P), list(P)
    a[2 * d + 1] = m
    b[2 * d] = m
    return [tuple(a), tuple(b)]


def run_bb(args):
    """branch and bound from one parameter box; returns (ok, leaves, min upper margin, min lower margin, info)"""
    s1, s2, kind, r0, qmax, P = args
    job = Job(s1, s2, kind, r0, qmax)
    stack = [(P, ((0.0, 1.0),) * 3)]
    leaves, mu, ml = 0, INF, INF
    while stack:
        P, T = stack.pop()
        res = leaf(job, P, T)
        if res[0] == 'ok':
            leaves += 1
            mu, ml = min(mu, res[1]), min(ml, res[2])
        elif res[0] == 'T':
            j = res[1]
            a, b = T[j]
            m = (a + b) / 2
            stack.append((P, tuple((a, m) if i == j else T[i] for i in range(3))))
            stack.append((P, tuple((m, b) if i == j else T[i] for i in range(3))))
        else:
            if min(P[1] - P[0], P[3] - P[2], P[5] - P[4]) < 1e-7:
                return (False, leaves, mu, ml, (P, T))
            e = ebar(P, job.k, job.sgn)
            for Q in split_P(P, e):
                stack.append((Q, T))
    return (True, leaves, mu, ml, None)


# ============================================================================ Part A: (L) and (U) per job
def qbound(s1, g1):
    """q >= every |t_l| on the export and import boxes for s >= s1 and g <= g1 (HEAVY_PHASE_ORDER Lemma 1:
    e_one^exp <= k + (1+g)k^2, e_one^imp <= k), rounded up to 1e-7"""
    k = F(3) / F(s1)
    q = k + (1 + F(g1)) * k * k
    return F(math.floor(q * 10 ** 7) + 1, 10 ** 7)


def theorem_LU(s1, g1):
    """RETURN_SPLIT Theorem A' (L) and (U) with b = g1, q = qbound(s1, g1): a root with |z_l - u_l| <= r exists
    at every point of both boxes, and any root with every |z_l| >= 200/s is unique (s <= 240). Exact rationals."""
    b, q = F(g1), qbound(s1, g1)
    loc = HPO.location(b, q)
    if loc is None:
        return None
    ra, H, r = loc
    M = 1 + 3 * b
    rho_u = max(r, F(12, 10) * M * q)
    if not (rho_u < 1 and M * q / (1 - rho_u) ** 2 < 1):
        return None
    return dict(q=q, r=r, rho_u=rho_u, ratio=M * q / (1 - rho_u) ** 2)


# ============================================================================ Part B driver
SGRID = ['220', '230', '236', '238.5', '239.5', '239.9', '239.99', '240']
GSLABS = ['0', '2', '3', '4', '4.5', '5', '5.1', '5.2', '5.25', '5.28', '5.29', '5.293', '5.294']
QUICK_GMAX = '5.29'


def tasks(gmax):
    out = []
    gs = [g for g in GSLABS if F(g) <= F(gmax)]
    for kind in ('exp', 'imp'):
        for s1, s2 in zip(SGRID, SGRID[1:]):
            for g0, g1 in zip(gs, gs[1:]):
                lu = theorem_LU(s1, g1)
                r0, qmax = fup(lu['r']), fup(lu['q'])
                pieces = 4 if F(g0) >= 5 else 1
                for m in range(pieces):
                    # slab ends rounded outward: 5.294 is not a float
                    P = (0.0, 1.0, m / pieces, (m + 1) / pieces, fdn(F(g0)), fup(F(g1)))
                    out.append(((s1, s2, kind, r0, qmax, P), (kind, s1, s2, g0, g1)))
    return out


def run_task(t):
    args, tag = t
    t0 = time.time()
    res = run_bb(args)
    return tag, res, time.time() - t0


# ============================================================================ Part C: a line just above
def sqrt_dn(x, den=10 ** 20):
    x = F(x)
    return F(math.isqrt(math.floor(x * den * den)), den)


C_X = F(13, 2000)      # tan(theta/2): theta = 0.7448 degrees
C_Y = F(5317, 10000)   # tan(phi/2): phi = 56.0 degrees
C_G = F(5295, 1000)
C_S = F(240)


def part_c():
    """At g = 5.295, theta = 2 atan(0.0065), phi = 2 atan(0.5317), s = 240 V, B = 1 V: tau just below the
    one-phase limit; every vertex ray of [0, tau]^3 keeps |w| <= k (one phase by Lemma 1, the pair by interval
    subdivision, the triple has w = 0), and at (tau, tau, 0) phase 1 is above 260 V with no in-band root."""
    k = F(3) / C_S
    lu = theorem_LU(C_S, C_G)
    r0, qmax = fup(lu['r']), fup(lu['q'])
    cx, sx = cs(C_X)
    cy, sy = cs(C_Y)
    re_mu, im_mu = cx + C_G * cy, sx + C_G * sy
    e1_lo = re_mu * k * k + k * sqrt_dn(1 - k * k * im_mu * im_mu)
    tau = fdn(e1_lo - F(1, 10 ** 9))
    ze = angle_disc(fdn(C_X), fup(C_X))   # 0.0065 and 0.5317 are not floats: cover them
    gam = dmul(dreal(fdn(C_G), fup(C_G)), angle_disc(fdn(C_Y), fup(C_Y)))
    kf = fdn(k)

    def wdisc(z):
        return dadd(dadd(dmul(UD[0], z[0]), dmul(UD[1], z[1])), dmul(UD[2], z[2]))

    LB = fup(F(200) / C_S)
    # pair ray (tau', tau', 0), tau' in [0, tau]
    pieces, worst_w, worst_lo = 0, 0.0, INF
    stack = [(0.0, tau)]
    while stack:
        a, b = stack.pop()
        td = [dreal(a, b), dreal(a, b), HPO.DZERO]
        z = enclose(ze, gam, td, r0)
        wu = up(mag(wdisc(z)[0]) + wdisc(z)[1])
        lo = min(maglo(z[i]) for i in range(3))
        if wu < kf and lo > LB:
            pieces += 1
            worst_w, worst_lo = max(worst_w, wu), min(worst_lo, lo)
        else:
            if b - a < 1e-9:
                return dict(ok=False, why='pair ray', at=(a, b))
            m = (a + b) / 2
            stack += [(a, m), (m, b)]
    # one-phase endpoint (consistency with Lemma 1)
    z1 = enclose(ze, gam, [dreal(tau, tau), HPO.DZERO, HPO.DZERO], r0)
    w1 = up(mag(wdisc(z1)[0]) + wdisc(z1)[1])
    # the vertex (tau, tau, 0)
    zv = enclose(ze, gam, [dreal(tau, tau), dreal(tau, tau), HPO.DZERO], r0)
    v_lo = [dn(maglo(zv[i]) * 240 * (1 - EPS)) for i in range(3)]
    v_hi = [up(up(mag(zv[i][0]) + zv[i][1]) * 240 * (1 + EPS)) for i in range(3)]
    ok = (w1 < kf and v_lo[0] > 260 and min(v_lo) > 200 and pieces > 0)
    return dict(ok=ok, tau=tau, pieces=pieces, pair_w=worst_w / float(k), one_w=w1 / float(k), v_lo=v_lo, v_hi=v_hi,
                lu=lu, e1_lo=float(e1_lo))


# ============================================================================ Part D: floating point
def f_two(th, g, ph, k):
    """floating two-phase export limit by bisection on |w(tau, tau, 0)| = k"""
    a, b = 0.0, 0.05
    for _ in range(60):
        m = (a + b) / 2
        if abs(HPO.fw(th, g, ph, [m, m, 0.0])) <= k:
            a = m
        else:
            b = m
    return a


def f_vertex_v(th, g, ph, s=240.0):
    k = 3 / s
    e1 = HPO.eone(th, g, ph, k, 1)
    e2 = f_two(th, g, ph, k)
    L = min(e1, e2)
    z = HPO.fsolve(th, g, ph, [L, L, 0.0])
    return abs(z[0]) * s, e1, e2


def part_d():
    th, ph = 2 * math.atan(float(C_X)), 2 * math.atan(float(C_Y))
    lo, hi = 5.25, 5.35
    for _ in range(40):
        m = (lo + hi) / 2
        if f_vertex_v(th, m, ph)[0] < 260:
            lo = m
        else:
            hi = m
    best = (0, None)
    for thd in [0.25 * i for i in range(9)]:
        for phd in [54 + 0.25 * j for j in range(17)]:
            v = f_vertex_v(math.radians(thd), 5.294, math.radians(phd))[0]
            best = max(best, (v, (thd, phd)))
    return lo, hi, best


# ============================================================================ main
def main():
    full = '--quick' not in sys.argv
    gmax = GSLABS[-1] if full else QUICK_GMAX
    nproc = int(os.environ.get('BT_PROCS', os.cpu_count() or 1))
    print("BAND_THRESHOLD checker (%s run up to g = %s, %d processes)" % ('full' if full else 'quick', gmax, nproc))

    print("Part A: Theorem A' (L) and (U) for every s-interval and coupling slab (exact rationals)")
    gs = [g for g in GSLABS if F(g) <= F(gmax)]
    rows, okA = [], True
    for s1 in SGRID[:-1]:
        for g1 in gs[1:]:
            lu = theorem_LU(s1, g1)
            okA = okA and lu is not None
    worst = theorem_LU(SGRID[0], gmax)
    check("A1 (L) and (U) hold for every s1 in %s and every slab top up to g = %s" % (SGRID[:-1], gmax), okA,
          "worst at s1 = 220, g = %s: r = %.4f, rho_u = %.4f, Mq/(1-rho_u)^2 = %.4f"
          % (gmax, worst['r'], worst['rho_u'], worst['ratio']))

    print("Part B: the voltage band on the export box [0, e_one]^3 and the import box [-e_one, 0]^3")
    tl = tasks(gmax)
    done = {}
    t0 = time.time()
    with Pool(nproc) as pool:
        for tag, res, dt in pool.imap_unordered(run_task, tl):
            key = tag[0]
            d = done.setdefault(key, dict(ok=True, leaves=0, mu=INF, ml=INF, slow=(0, None), fail=None))
            d['ok'] = d['ok'] and res[0]
            d['leaves'] += res[1]
            d['mu'], d['ml'] = min(d['mu'], res[2]), min(d['ml'], res[3])
            d['slow'] = max(d['slow'], (dt, tag[1:]))
            if not res[0]:
                d['fail'] = (tag, res[4])
    for kind, name in (('exp', 'exports'), ('imp', 'imports')):
        d = done[kind]
        check("B%d every point of the %s box keeps 200 < |V_i| < 260 V for g <= %s, all angles, 220-240 V"
              % (1 if kind == 'exp' else 2, name, gmax), d['ok'],
              "%d leaves, slowest task %.0f s at %s%s" % (d['leaves'], d['slow'][0], d['slow'][1],
                                                         '' if d['fail'] is None else '; FAIL ' + str(d['fail'])))
    print("  (Part B wall time %.0f s)" % (time.time() - t0))
    lu = theorem_LU('239.99', '5.296')
    res = run_bb(('239.99', '240', 'exp', fup(lu['r']), fup(lu['q']), (0.006, 0.007, 0.53, 0.535, 5.2955, 5.296)))
    check("B3 the same certificate gets stuck on a small box around Part C's angles at g in [5.2955, 5.296], "
          "239.99-240 V", not res[0], "stuck at a parameter box of width below 1e-7")

    print("Part C: a line at g = 5.295 where R16's export box breaks the band (discs at one parameter point)")
    c = part_c()
    check("C1 (L) and (U) at g = 5.295, s = 240 V", c['lu'] is not None,
          "r = %.4f, rho_u = %.4f" % (c['lu']['r'], c['lu']['rho_u']))
    check("C2 every vertex ray of [0, tau]^3 keeps N <= B (tau = %.12f, just below e_one >= %.12f)"
          % (c['tau'], c['e1_lo']), c['ok'] and c['pair_w'] < 1,
          "pair ray |w|/k <= %.4f over %d intervals; one-phase endpoint |w|/k <= %.10f; triple w = 0"
          % (c['pair_w'], c['pieces'], c['one_w']))
    check("C3 at the vertex (tau, tau, 0) phase 1 is above 260 V and no operating point is in the band",
          c['ok'], "V in [%.5f, %.5f], [%.4f, %.4f], [%.4f, %.4f] V" % (c['v_lo'][0], c['v_hi'][0], c['v_lo'][1],
                                                                       c['v_hi'][1], c['v_lo'][2], c['v_hi'][2]))

    print("Part D: floating point")
    lo, hi, best = part_d()
    check("D1 at Part C's angles the vertex voltage reaches 260 V at g = %.6f (240 V, B = 1 V)" % hi,
          5.294 < lo < 5.295, "bisection [%.7f, %.7f]" % (lo, hi))
    check("D2 at g = 5.294 the largest (tau, tau, 0) voltage over a fine angle grid near the worst case is below "
          "260 V", best[0] < 260, "%.5f V at theta = %.2f deg, phi = %.2f deg" % (best[0], best[1][0], best[1][1]))

    print("%d/%d checks passed (%.0f s)" % (sum(RESULTS), len(RESULTS), time.time() - T0))
    return all(RESULTS)


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
