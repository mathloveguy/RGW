#!/usr/bin/env python3
"""CORNER_THRESHOLD checker: R16's corner reduction on the export and import boxes of symmetric (transposed) lines
up to the voltage threshold of BAND_THRESHOLD.

Standard library only. Uses band_threshold.py (enclosures, parameter discs, Part A conditions) and, through it,
heavy_phase_order.py's outward-rounded disc arithmetic. Part A: the location and uniqueness conditions at 220 V
(exact rationals). Part B: branch and bound over the phase angle, the return angle, the coupling ratio and the
powers, enclosing the second derivative of |w|^2 in each power with midpoint-radius complex discs and outward
rounding. Part C: floating-point checks of the derivative formulas,
the grid minima at g = 5.294 and convexity on BAND_THRESHOLD's line at g = 5.295. See CORNER_THRESHOLD.md.
"""
import math
import os
import sys
import time
from fractions import Fraction as F
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import band_threshold as BT   # noqa: E402
import heavy_phase_order as HPO   # noqa: E402

T0 = time.time()
RESULTS = []
INF = math.inf
up, dn, dadd, dmul, dconj, mag = HPO.up, HPO.dn, HPO.dadd, HPO.dmul, HPO.dconj, HPO.mag
UD = HPO.UD
S1 = '220'
CMIN = 0.25


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print("%s %s%s" % ("PASS" if ok else "FAIL", name, (": " + detail) if detail else ""), flush=True)


def dsq_lo(x):
    m = BT.maglo(x)
    return dn(m * m) if m > 0 else 0.0


def first_second(ze, gam, td, z, dz0, g1, qmax, j, it=40):
    """discs for a = dh/dt_j and b = d^2h/dt_j^2, h_l = t_l p_l, p_l = 1/conj(z_l), and for dw, d^2w.
    z = u + zeta h + gamma (sum h) 1, so dz_l = zeta a_l + gamma sum(a) and w = zeta sum u_l h_l (sum u = 0).
    a_l = delta_lj p_l - t_l p_l^2 conj(dz_l);
    b_l = 2 delta_lj dp_l + t_l (2 p_l^3 conj(dz_l)^2 - p_l^2 conj(d2z_l)), dp_l = -p_l^2 conj(dz_l),
    d2z_l = zeta b_l + gamma sum(b). The true derivatives are fixed points of these maps, so every iterate of an
    enclosure encloses them. Working with a and b keeps the return term gamma, which cancels in w, out of the
    leading terms: it enters only multiplied by t."""
    p = [BT.dinvc(z[l]) for l in range(3)]
    p2 = [dmul(p[l], p[l]) for l in range(3)]
    tp2 = [dmul(td[l], p2[l]) for l in range(3)]

    def a_of(dz):
        out = []
        for l in range(3):
            v = HPO.dneg(dmul(tp2[l], dconj(dz[l])))
            out.append(dadd(p[l], v) if l == j else v)
        return out

    def z_of(a):
        S = dadd(dadd(a[0], a[1]), a[2])
        gS = dmul(gam, S)
        return [dadd(dmul(ze, a[l]), gS) for l in range(3)]

    a = a_of(dz0)
    for _ in range(it):
        na = a_of(z_of(a))
        new = [na[i] if na[i][1] < a[i][1] else a[i] for i in range(3)]
        shrink = max(a[i][1] - new[i][1] for i in range(3))
        a = new
        if shrink <= 1e-3 * max(x[1] for x in a):
            break
    dz = z_of(a)
    dz = [dz[i] if dz[i][1] < dz0[i][1] else dz0[i] for i in range(3)]
    # second derivatives: a priori |d2z|_inf <= M (2 d^2 D1 + 2 q d^3 D1^2) / (1 - M q d^2)
    lows = [BT.maglo(z[l]) for l in range(3)]
    d = max(up(1 / x) for x in lows)
    D1 = max(up(mag(dz[l][0]) + dz[l][1]) for l in range(3))
    M = up(1 + up(3 * g1))
    den = dn(1 - up(up(M * qmax) * up(d * d)))
    if den <= 0:
        return None
    num = up(up(2 * up(d * d) * D1) + up(up(2 * qmax * up(up(d * d) * d)) * up(D1 * D1)))
    R2 = up(up(M * num) / den)
    dp = [HPO.dneg(dmul(p2[l], dconj(dz[l]))) for l in range(3)]
    fixed = []
    for l in range(3):
        cz = dconj(dz[l])
        c = dmul(td[l], dmul((2.0, 0.0), dmul(dmul(p2[l], p[l]), dmul(cz, cz))))
        fixed.append(dadd(c, dmul((2.0, 0.0), dp[l])) if l == j else c)

    def b_of(d2z):
        return [dadd(fixed[l], HPO.dneg(dmul(tp2[l], dconj(d2z[l])))) for l in range(3)]

    b = b_of([(0j, R2)] * 3)
    for _ in range(it):
        nb = b_of(z_of(b))
        new = [nb[i] if nb[i][1] < b[i][1] else b[i] for i in range(3)]
        shrink = max(b[i][1] - new[i][1] for i in range(3))
        b = new
        if shrink <= 1e-3 * max(x[1] for x in b):
            break
    # w = zeta W with W = sum u_l h_l; |dw| = |dW| and Re(conj(w) d2w) = Re(conj(W) d2W) since |zeta| = 1
    return wsum([dmul(td[l], p[l]) for l in range(3)]), wsum(a), wsum(b)


def wsum(z):
    return dadd(dadd(dmul(UD[0], z[0]), dmul(UD[1], z[1])), dmul(UD[2], z[2]))


def leaf(job, P, T, cmin=CMIN, e=None):
    """('ok', min lower bound) if d^2|w|^2/dt_j^2 > cmin for j = 0, 1, 2 at every point of the node (parameter box
    P, power box e*T), else ('T', None) when an enclosure could not be formed, or ('split', None). e defaults to
    the one-phase bound ebar (SIGNED_THRESHOLD passes a cap bound and T inside [-1, 1]^3)."""
    x0, x1, y0, y1, g0, g1 = P
    ze = BT.angle_disc(x0, x1)
    gam = dmul(BT.dreal(g0, g1), BT.angle_disc(y0, y1))
    if e is None:
        e = BT.ebar(P, job.k, job.sgn)
    if e > job.qmax:
        raise ValueError("box exceeds the location bound q")
    td = BT.tdiscs(job, e, T)
    z = BT.enclose(ze, gam, td, job.r0)
    if min(BT.maglo(z[l]) for l in range(3)) <= 0:
        return ('T', None)
    dz = BT.derivs(ze, gam, td, z, g1, job.qmax)
    if dz is None:
        return ('T', None)
    worst = INF
    for j in range(3):
        res = first_second(ze, gam, td, z, dz[j], g1, job.qmax, j)
        if res is None:
            return ('T', None)
        w, dw, d2w = res
        lo = dn(2 * dsq_lo(dw) + 2 * BT.resum(dmul(dconj(w), d2w))[0])
        worst = min(worst, lo)
        if lo <= cmin:
            return ('split', None)
    return ('ok', worst)


def pwidth(P):
    x0, x1, y0, y1, g0, g1 = P
    return 2 * (x1 - x0) + 2 * g1 * (y1 - y0) + (g1 - g0)


def run_bb(args):
    """branch and bound from one parameter box over the whole power box; returns (ok, leaves, worst, info)"""
    kind, r0, qmax, P = args[:4]
    cmin = args[4] if len(args) > 4 else CMIN
    job = BT.Job(S1, '240', kind, r0, qmax)
    stack = [(P, ((0.0, 1.0),) * 3)]
    leaves, worst = 0, INF
    while stack:
        P, T = stack.pop()
        res = leaf(job, P, T, cmin)
        if res[0] == 'ok':
            leaves += 1
            worst = min(worst, res[1])
            continue
        e = BT.ebar(P, job.k, job.sgn)
        twid = max(T[j][1] - T[j][0] for j in range(3))
        if twid * e * 40 > pwidth(P) or min(P[1] - P[0], P[3] - P[2], P[5] - P[4]) < 1e-6:
            if twid < 1e-6:
                return (False, leaves, worst, (P, T))
            j = max(range(3), key=lambda i: T[i][1] - T[i][0])
            a, b = T[j]
            m = (a + b) / 2
            stack.append((P, tuple((a, m) if i == j else T[i] for i in range(3))))
            stack.append((P, tuple((m, b) if i == j else T[i] for i in range(3))))
        else:
            for Q in BT.split_P(P, e):
                stack.append((Q, T))
    return (True, leaves, worst, None)


# ============================================================================ Part B driver
GSLABS = ['0', '2', '3', '4', '4.5', '5', '5.1', '5.2', '5.25', '5.28', '5.29', '5.293', '5.294']
QUICK_GMAX = '5.2'


def tasks(gmax):
    out = []
    gs = [g for g in GSLABS if F(g) <= F(gmax)]
    for kind in ('exp', 'imp'):
        for g0, g1 in zip(gs, gs[1:]):
            lu = BT.theorem_LU(S1, g1)
            r0, qmax = BT.fup(lu['r']), BT.fup(lu['q'])
            pieces = 4 if F(g0) >= F('4.5') else 1
            for m in range(pieces):
                # slab ends rounded outward: 5.294 is not a float
                P = (0.0, 1.0, m / pieces, (m + 1) / pieces, BT.fdn(F(g0)), BT.fup(F(g1)))
                out.append(((kind, r0, qmax, P), (kind, g0, g1, m)))
    return out


def run_task(t):
    args, tag = t
    t0 = time.time()
    res = run_bb(args)
    return tag, res, time.time() - t0


# ============================================================================ Part C: floating point
W3 = complex(-0.5, math.sqrt(3) / 2)
U = [1 + 0j, W3 * W3, W3]


def f_zhat(th, g, ph):
    ze, ga = complex(math.cos(th), math.sin(th)), g * complex(math.cos(ph), math.sin(ph))
    return [[(ze if i == l else 0) + ga for l in range(3)] for i in range(3)]


def f_lin(Z, rhs, n=5000):
    x = [0j] * 3
    for _ in range(n):
        r = rhs(x)
        xn = [sum(Z[i][l] * r[l] for l in range(3)) for i in range(3)]
        d = max(abs(xn[i] - x[i]) for i in range(3))
        x = xn
        if d < 1e-16:
            break
    return x


def f_solve(Z, t):
    """operating point z = u + Zhat (t / conj z) by fixed-point iteration from u"""
    return [U[i] + v for i, v in enumerate(f_lin(Z, lambda e: [t[l] / (U[l] + e[l]).conjugate() for l in range(3)]))]


def f_d2(Z, t, j):
    """d^2|w|^2/dt_j^2 with w = sum u_l z_l, from the linear systems for dz and d^2z"""
    z = f_solve(Z, t)
    p = [1 / z[l].conjugate() for l in range(3)]
    dz = f_lin(Z, lambda x: [(p[l] if l == j else 0) - t[l] * p[l] ** 2 * x[l].conjugate() for l in range(3)])
    dp = [-p[l] ** 2 * dz[l].conjugate() for l in range(3)]
    d2z = f_lin(Z, lambda x: [(2 * dp[l] if l == j else 0)
                              + t[l] * (2 * p[l] ** 3 * dz[l].conjugate() ** 2 - p[l] ** 2 * x[l].conjugate())
                              for l in range(3)])
    w = sum(U[l] * z[l] for l in range(3))
    dw = sum(U[l] * dz[l] for l in range(3))
    d2w = sum(U[l] * d2z[l] for l in range(3))
    return 2 * abs(dw) ** 2 + 2 * (w.conjugate() * d2w).real


def f_w2(Z, t):
    z = f_solve(Z, t)
    return abs(sum(U[l] * z[l] for l in range(3))) ** 2


def f_eone(th, g, ph, k, sgn):
    mu = complex(math.cos(th), math.sin(th)) + g * complex(math.cos(ph), math.sin(ph))
    r = k * math.sqrt(1 - k * k * mu.imag ** 2)
    return mu.real * k * k + r if sgn > 0 else r - mu.real * k * k


def f_grid_min(g, sgn, k, step=15, n=5):
    """smallest d^2|w|^2/dt_1^2 over an angle grid and an n^3 grid of the box (the cyclic relabeling covers t_2, t_3)"""
    best = (INF, None)
    for thd in range(0, 91, step):
        for phd in range(0, 91, step):
            th, ph = math.radians(thd), math.radians(phd)
            Z = f_zhat(th, g, ph)
            e = f_eone(th, g, ph, k, sgn)
            pts = [sgn * e * i / (n - 1) for i in range(n)]
            for a in pts:
                for b in pts:
                    for c in pts:
                        v = f_d2(Z, [a, b, c], 0)
                        if v < best[0]:
                            best = (v, (thd, phd, round(a / e * sgn, 2), round(b / e * sgn, 2), round(c / e * sgn, 2)))
    return best


def part_c():
    out = {}
    # C1 finite differences
    worst = 0.0
    for (th, g, ph, t) in ((0.3, 5.294, 0.8, [0.005, 0.003, 0.009]), (1.2, 5.0, 0.1, [-0.004, -0.008, -0.002]),
                           (0.0, 5.294, 0.0, [0.0148, 0.0148, 0.0148])):
        Z = f_zhat(th, g, ph)
        h = 1e-5
        for j in range(3):
            tp, tm = list(t), list(t)
            tp[j] += h
            tm[j] -= h
            fd = (f_w2(Z, tp) - 2 * f_w2(Z, t) + f_w2(Z, tm)) / h / h
            an = f_d2(Z, t, j)
            worst = max(worst, abs(fd - an) / abs(an))
    out['fd'] = worst
    # C2 the interval code on a point box contains the floating value
    x, y, g, T = 0.3, 0.6, 5.0, (0.3, 0.7, 0.9)
    lu = BT.theorem_LU(S1, '5')
    job = BT.Job(S1, '240', 'exp', BT.fup(lu['r']), BT.fup(lu['q']))
    P = (x, x, y, y, g, g)
    e = BT.ebar(P, job.k, job.sgn)
    ze = BT.angle_disc(x, x)
    gam = dmul(BT.dreal(g, g), BT.angle_disc(y, y))
    td = BT.tdiscs(job, e, tuple((c, c) for c in T))
    z = BT.enclose(ze, gam, td, job.r0)
    dz = BT.derivs(ze, gam, td, z, g, job.qmax)
    Z = f_zhat(2 * math.atan(x), g, 2 * math.atan(y))
    tf = [e * c for c in T]
    ok, rad = True, 0.0
    for j in range(3):
        w, dw, d2w = first_second(ze, gam, td, z, dz[j], g, job.qmax, j)
        lo = 2 * dsq_lo(dw) + 2 * BT.resum(dmul(dconj(w), d2w))[0]
        hi = 2 * up(mag(dw[0]) + dw[1]) ** 2 + 2 * BT.resum(dmul(dconj(w), d2w))[1]
        v = f_d2(Z, tf, j)
        ok = ok and lo <= v <= hi
        rad = max(rad, hi - lo)
    out['pt'] = (ok, rad)
    # C3 grid minima at g = 5.294 on the 220 V and 240 V boxes
    out['grid'] = {(sgn, s): f_grid_min(5.294, sgn, 3 / s) for sgn in (1, -1) for s in (220, 240)}
    # C4 the line of BAND_THRESHOLD Part C at g = 5.295 (240 V): still convex on its export box
    th, ph = 2 * math.atan(0.0065), 2 * math.atan(0.5317)
    Z = f_zhat(th, 5.295, ph)
    e = f_eone(th, 5.295, ph, 3 / 240, 1)
    pts = [e * i / 6 for i in range(7)]
    out['c4'] = min(f_d2(Z, [a, b, c], 0) for a in pts for b in pts for c in pts)
    return out


# ============================================================================ main
def main():
    full = '--quick' not in sys.argv
    gmax = GSLABS[-1] if full else QUICK_GMAX
    nproc = int(os.environ.get('CT_PROCS', os.cpu_count() or 1))
    print("CORNER_THRESHOLD checker (%s run up to g = %s, %d processes)" % ('full' if full else 'quick', gmax, nproc))

    print("Part A: Theorem A' (L) and (U) at 220 V for every coupling slab (exact rationals)")
    gs = [g for g in GSLABS if F(g) <= F(gmax)]
    okA = all(BT.theorem_LU(S1, g1) is not None for g1 in gs[1:])
    worst = BT.theorem_LU(S1, gmax)
    check("A1 (L) and (U) hold at s1 = 220 V for every slab top up to g = %s" % gmax, okA,
          "at g = %s: q = %.7f, r = %.4f, rho_u = %.4f" % (gmax, worst['q'], worst['r'], worst['rho_u']))

    print("Part B: d^2|w|^2/dt_j^2 > %s on the export box [0, e_one]^3 and the import box [-e_one, 0]^3 (k = 3/220)"
          % CMIN)
    tl = tasks(gmax)
    done = {}
    t0 = time.time()
    with Pool(nproc) as pool:
        for tag, res, dt in pool.imap_unordered(run_task, tl):
            d = done.setdefault(tag[0], dict(ok=True, leaves=0, worst=INF, slow=(0, None), fail=None))
            d['ok'] = d['ok'] and res[0]
            d['leaves'] += res[1]
            d['worst'] = min(d['worst'], res[2])
            d['slow'] = max(d['slow'], (dt, tag[1:]))
            if not res[0]:
                d['fail'] = (tag, res[3])
    for kind, name in (('exp', 'exports'), ('imp', 'imports')):
        d = done[kind]
        check("B%d |w|^2 is convex in each power on the %s box for g <= %s and all angles"
              % (1 if kind == 'exp' else 2, name, gmax), d['ok'],
              "%d leaves, smallest certified lower bound %.4f, slowest task %.0f s at %s%s"
              % (d['leaves'], d['worst'], d['slow'][0], d['slow'][1],
                 '' if d['fail'] is None else '; FAIL ' + str(d['fail'])))
    print("  (Part B wall time %.0f s)" % (time.time() - t0))
    lu = BT.theorem_LU(S1, '5.294')
    small = (0.0, 0.01, 0.0, 0.01, 5.29, 5.294)
    res = run_bb(('exp', BT.fup(lu['r']), BT.fup(lu['q']), small, 1.0))
    check("B3 near theta = phi = 0 at g in [5.29, 5.294] (exports) the same certificate proves a lower bound of 1.0",
          res[0], "%d leaves, smallest certified lower bound %.4f" % (res[1], res[2]))
    res = run_bb(('exp', BT.fup(lu['r']), BT.fup(lu['q']), small, 1.15))
    check("B4 asked for 1.15 on the same box it gets stuck (the floating minimum there is about 1.12, check C3)",
          not res[0], "stuck after %d leaves at a power box of width below 1e-6" % res[1])

    print("Part C: floating point")
    c = part_c()
    check("C1 the second-derivative formula matches central differences of |w|^2 at three points",
          c['fd'] < 1e-3, "largest relative difference %.1e" % c['fd'])
    check("C2 on a point box the certified enclosure contains the floating value for j = 1, 2, 3", c['pt'][0],
          "enclosure widths at most %.1e" % c['pt'][1])
    g = c['grid']
    check("C3 at g = 5.294 the smallest second derivative over a 15-degree angle grid and a 5^3 power grid is well "
          "above 0", min(v[0] for v in g.values()) > 1,
          "exports %.4f (220 V box) and %.4f (240 V), imports %.4f and %.4f; exports worst at %s"
          % (g[(1, 220)][0], g[(1, 240)][0], g[(-1, 220)][0], g[(-1, 240)][0], g[(1, 220)][1]))
    check("C4 at g = 5.295 on BAND_THRESHOLD's Part C line (240 V) |w|^2 is still convex on the export box",
          c['c4'] > 1, "smallest second derivative over a 7^3 grid %.4f" % c['c4'])

    print("%d/%d checks passed (%.0f s)" % (sum(RESULTS), len(RESULTS), time.time() - T0))
    return all(RESULTS)


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
