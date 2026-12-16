#!/usr/bin/env python3
"""SIGNED_THRESHOLD checker: R16's signed corner rule (the symmetric signed box [-L, L]^3) on symmetric (transposed)
lines with return couplings above SIGNED_HEAVY's 4.57 times the phase impedance, up to the point where the voltage
band first binds on the signed cap cube.

Standard library only. Uses band_threshold.py and corner_threshold.py (enclosures, the band and convexity leaves),
signed_heavy.py (the location condition on a cube) and, through them, heavy_phase_order.py's outward-rounded disc
arithmetic. Part A: location and uniqueness on the cube [-0.0075, 0.0075]^3 (exact rationals). Part B: for every
parameter box, a certified upper bound on the symmetric signed cap, then branch and bound for the voltage band and
for convexity on the cube it defines. Part C: a line just above the threshold where a box that passes the neutral
vertex test, and that R16's upward scan reaches, has a vertex with no operating point in the band. Part D: floating point. See SIGNED_THRESHOLD.md.

Usage: python3 signed_threshold.py [--quick]   (ST_PROCS sets the number of worker processes)
"""
import math
import os
import sys
import time
from fractions import Fraction as F
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import band_threshold as BT   # noqa: E402
import corner_threshold as CT   # noqa: E402
import heavy_phase_order as HPO   # noqa: E402
import signed_heavy as SH   # noqa: E402

T0 = time.time()
RESULTS = []
INF = math.inf
up, dn, dadd, dmul, dconj, mag = HPO.up, HPO.dn, HPO.dadd, HPO.dmul, HPO.dconj, HPO.mag
QCUBE = F(3, 400)       # every cube used lies inside [-0.0075, 0.0075]^3
CMIN = 0.5              # convexity: d^2|w|^2/dt_j^2 > CMIN
SGRID = BT.SGRID        # 220, 230, 236, 238.5, 239.5, 239.9, 239.99, 240 V
GSLABS = ['4.5', '5', '5.3', '5.5', '5.7', '5.8', '5.85', '5.88', '5.9', '5.905', '5.91', '5.911', '5.9115', '5.912']
QUICK_GMAX = '5.5'
XPIECES, YPIECES = 2, 4
FULL = ((-1.0, 1.0),) * 3


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print("%s %s%s" % ("PASS" if ok else "FAIL", name, (": " + detail) if detail else ""), flush=True)


# ============================================================================ Part A: (L) and (U) on the cube
def theorem_LU(g1):
    """RETURN_SPLIT Theorem A' on the cube [-q, q]^3, q = 0.0075, with b = g1 (SIGNED_HEAVY §2: lambda_T(u) = 2q):
    (L) a root with |z_l - u_l| <= r at every point of the cube, (U) any root with every |z_l| >= 200/s (s <= 240)
    is that root. Exact rationals."""
    b, q = F(g1), QCUBE
    loc = SH.location(b, q)
    if loc is None:
        return None
    ra, H, r = loc
    M = 1 + 3 * b
    rho_u = max(r, F(12, 10) * M * q)
    if not (rho_u < 1 and M * q / (1 - rho_u) ** 2 < 1):
        return None
    return dict(q=q, r=r, rho_u=rho_u, ratio=M * q / (1 - rho_u) ** 2)


# ============================================================================ floating point helpers
def f_w(Z, t):
    z = CT.f_solve(Z, t)
    return sum(CT.U[l] * z[l] for l in range(3))


def f_M(Z, L):
    """max(G(L), G(-L)): |w| at EII t = L(1, -1, -1) and at EEI t = -L(1, -1, -1)"""
    return max(abs(f_w(Z, [L, -L, -L])), abs(f_w(Z, [-L, L, L])))


def f_cap(Z, k):
    """the symmetric signed cap: the L with max(G(L), G(-L)) = k (secant from 0 and k/2)"""
    a, fa = 0.0, -k
    b = k / 2
    fb = f_M(Z, b) - k
    for _ in range(60):
        if fb == 0 or fb == fa:
            break
        c = b - fb * (b - a) / (fb - fa)
        a, fa, b = b, fb, c
        fb = f_M(Z, b) - k
        if abs(b - a) < 1e-17:
            break
    return b


def f_params(P):
    x0, x1, y0, y1, g0, g1 = P
    return 2 * math.atan((x0 + x1) / 2), (g0 + g1) / 2, 2 * math.atan((y0 + y1) / 2)


# ============================================================================ Part B: certified cap bound
def pdiscs(P):
    x0, x1, y0, y1, g0, g1 = P
    return BT.angle_disc(x0, x1), dmul(BT.dreal(g0, g1), BT.angle_disc(y0, y1))


def vertex_w(ze, gam, t, r0):
    """discs for z and for W = sum u_l t_l / conj(z_l) (|w| = |W|) at one power point t, for every zeta in ze and
    gamma in gam (the (L) root, BAND_THRESHOLD Lemma 3 (a))"""
    td = [BT.dreal(v, v) for v in t]
    z = BT.enclose(ze, gam, td, r0)
    if min(BT.maglo(z[l]) for l in range(3)) <= 0:
        return z, None
    p = [BT.dinvc(z[l]) for l in range(3)]
    return z, CT.wsum([dmul(td[l], p[l]) for l in range(3)])


def cap_lower(P, L, r0):
    """a lower bound, valid for every line in P, of G(L) or of G(-L) (the better of the two)"""
    ze, gam = pdiscs(P)
    best = -INF
    for sg in (1, -1):
        _, W = vertex_w(ze, gam, [sg * L, -sg * L, -sg * L], r0)
        if W is not None:
            best = max(best, BT.maglo(W))
    return best


def qbar(P, kf, r0, qmax, ep=None):
    """a float L <= qmax with G(L) > k or G(-L) > k for every line in P (k <= kf), so the symmetric signed cap of
    every line in P is below L; ep is a bound already certified on a larger box. None if nothing is certified."""
    c = f_cap(CT.f_zhat(*f_params(P)), kf)
    pw = CT.pwidth(P)
    for a in (1e-4, 3e-4, 1e-3, 3e-3):
        L = up(c + a * pw + 2e-12)
        if (ep is not None and L >= ep) or L > qmax:
            break
        if cap_lower(P, L, r0) > kf:
            return L
    return ep


# ============================================================================ Part B: branch and bound
def inner(job, P, e, mode):
    """the band ('band') or convexity ('conv') on the power box e*[-1, 1]^3 for every line in P. Returns
    (True, leaves, m1, m2) or (False, ...) as soon as a node asks for a smaller parameter box."""
    stack = [FULL]
    leaves, m1, m2 = 0, INF, INF
    while stack:
        T = stack.pop()
        if mode == 'band':
            res = BT.leaf(job, P, T, e)
            if res[0] == 'ok':
                leaves += 1
                m1, m2 = min(m1, res[1]), min(m2, res[2])
                continue
            if res[0] != 'T':
                return (False, leaves, m1, m2)
            j = res[1]
        else:
            res = CT.leaf(job, P, T, CMIN, e)
            if res[0] == 'ok':
                leaves += 1
                m1 = min(m1, res[1])
                continue
            twid = max(T[i][1] - T[i][0] for i in range(3))
            if twid * e * 40 <= CT.pwidth(P) or twid < 1e-6:
                return (False, leaves, m1, m2)
            j = max(range(3), key=lambda i: T[i][1] - T[i][0])
        a, b = T[j]
        m = (a + b) / 2
        stack.append(tuple((a, m) if i == j else T[i] for i in range(3)))
        stack.append(tuple((m, b) if i == j else T[i] for i in range(3)))
    return (True, leaves, m1, m2)


def run_bb(args):
    """outer branch and bound over parameter boxes: each box gets its own cap bound e and the whole power box
    e*[-1, 1]^3 is checked for it (a box whose check asks for refinement is split and both halves start over, so
    every accepted pair (P, e) is checked on its whole cube). Returns (ok, leaves, m1, m2, pboxes, info)."""
    mode, s1, s2, r0, qmax, P0 = args
    job = BT.Job(s1, s2, 'exp', r0, qmax)
    kf = BT.fup(job.k)
    stack = [(P0, None)]
    leaves, m1, m2, nP = 0, INF, INF, 0
    while stack:
        P, ep = stack.pop()
        e = qbar(P, kf, r0, qmax, ep)
        ok = False
        if e is not None:
            ok, lv, a, b = inner(job, P, e, mode)
            leaves += lv
            if ok:
                nP += 1
                m1, m2 = min(m1, a), min(m2, b)
                continue
        if min(P[1] - P[0], P[3] - P[2], P[5] - P[4]) < 1e-7:
            return (False, leaves, m1, m2, nP, (P, e))
        for Q in BT.split_P(P, e if e is not None else float(qmax)):
            stack.append((Q, e))
    return (True, leaves, m1, m2, nP, None)


def tasks(gmax, modes=('band', 'conv')):
    out = []
    gs = [g for g in GSLABS if F(g) <= F(gmax)]
    for mode in modes:
        sgrid = SGRID if mode == 'band' else ['220', '240']
        for s1, s2 in zip(sgrid, sgrid[1:]):
            for g0, g1 in zip(gs, gs[1:]):
                lu = theorem_LU(g1)
                r0, qmax = BT.fup(lu['r']), BT.fdn(lu['q'])
                for mx in range(XPIECES):
                    for my in range(YPIECES):
                        P = (mx / XPIECES, (mx + 1) / XPIECES, my / YPIECES, (my + 1) / YPIECES,
                             BT.fdn(F(g0)), BT.fup(F(g1)))
                        out.append(((mode, s1, s2, r0, qmax, P), (mode, s1, s2, g0, g1, mx, my)))
    return out


def run_task(t):
    args, tag = t
    t0 = time.time()
    res = run_bb(args)
    return tag, res, time.time() - t0


# ============================================================================ Part C: a line just above
C_G = F(59122, 10000)


def part_c():
    """theta = phi = 0 (resistive phases and return), g = 5.9122, s = 220 V, B = 1 V"""
    out = {}
    lu = theorem_LU(C_G)
    out['lu'] = lu
    r0 = BT.fup(lu['r'])
    ze = BT.angle_disc(0.0, 0.0)
    gam = dmul(BT.dreal(BT.fdn(C_G), BT.fup(C_G)), BT.angle_disc(0.0, 0.0))
    k = F(3, 220)
    Lc = f_cap(CT.f_zhat(0.0, float(C_G), 0.0), float(k))
    L = dn(Lc - 1e-10)
    out['L'], out['Lc'] = L, Lc
    Gs = []
    for sg in (1, -1):
        _, W = vertex_w(ze, gam, [sg * L, -sg * L, -sg * L], r0)
        Gs.append(up(mag(W[0]) + W[1]))
    out['G'] = Gs
    out['neutral'] = max(Gs) < BT.fdn(k)
    z, _ = vertex_w(ze, gam, [L, -L, L], r0)
    out['V'] = [(dn(220 * BT.maglo(z[i])), up(220 * up(mag(z[i][0]) + z[i][1]))) for i in range(3)]
    out['low'] = up(mag(z[1][0]) + z[1][1]) < BT.fdn(F(200, 220))
    out['scan'] = scan_reaches(ze, gam, L, BT.fdn(k), r0)
    return out


def scan_reaches(ze, gam, L, kf, r0, wmin=1e-14):
    """G(s) <= kf and G(-s) <= kf for every s in [0, L], so R16's scan reaches L (tau* >= L). On a piece
    [s0, s1] of the segment t = s c (c = +-v), W = s S with S = sum u_l c_l / conj(z_l), so |W| <= s1 max|S|
    over the disc enclosure of z on the box spanned by the piece; pieces are halved until this is <= kf.
    Returns (ok, number of pieces, smallest margin kf - s1 max|S|)."""
    v = (1.0, -1.0, -1.0)
    npieces, margin = 0, INF
    for sg in (1.0, -1.0):
        c = [sg * x for x in v]
        stack = [(0.0, L)]
        while stack:
            s0, s1 = stack.pop()
            td = [BT.dreal(min(c[l] * s0, c[l] * s1), max(c[l] * s0, c[l] * s1)) for l in range(3)]
            z = BT.enclose(ze, gam, td, r0)
            bound = INF
            if min(BT.maglo(z[l]) for l in range(3)) > 0:
                S = CT.wsum([dmul(BT.dreal(c[l], c[l]), BT.dinvc(z[l])) for l in range(3)])
                bound = up(s1 * up(mag(S[0]) + S[1]))
            if bound <= kf:
                npieces += 1
                margin = min(margin, kf - bound)
                continue
            if s1 - s0 < wmin:
                return False, npieces, margin
            m = (s0 + s1) / 2
            stack += [(s0, m), (m, s1)]
    return True, npieces, margin


# ============================================================================ Part D: floating point
def f_vext(Z, L, n=3):
    pts = [-L + 2 * L * i / (n - 1) for i in range(n)]
    lo, hi = INF, 0.0
    for a in pts:
        for b in pts:
            for c in pts:
                z = CT.f_solve(Z, [a, b, c])
                m = [abs(x) for x in z]
                lo, hi = min(lo, min(m)), max(hi, max(m))
    return lo, hi


def f_low(g, th=0.0, ph=0.0, s=220.0, n=3):
    Z = CT.f_zhat(th, g, ph)
    return f_vext(Z, f_cap(Z, 3 / s), n)[0] * s


def part_d():
    out = {}
    lo, hi = 5.8, 6.0
    for _ in range(45):
        m = (lo + hi) / 2
        if f_low(m) > 200:
            lo = m
        else:
            hi = m
    out['cross'] = lo
    out['interior'] = (f_low(lo, n=3), f_low(lo, n=7))
    ang = [0.0, 0.5, 2.0]
    out['corner'] = min((f_low(lo, math.radians(a), math.radians(b)), a, b) for a in ang for b in ang)
    lo2, hi2, d2 = (INF, None), (0.0, None), (INF, None)
    for thd in range(0, 91, 15):
        for phd in range(0, 91, 15):
            th, ph = math.radians(thd), math.radians(phd)
            Z = CT.f_zhat(th, 5.91, ph)
            v = f_vext(Z, f_cap(Z, 3 / 220))[0] * 220
            if v < lo2[0]:
                lo2 = (v, (thd, phd))
            v = f_vext(Z, f_cap(Z, 3 / 240))[1] * 240
            if v > hi2[0]:
                hi2 = (v, (thd, phd))
            L = f_cap(Z, 3 / 220)
            pts = [-L + L * i / 2 for i in range(5)]
            for a in pts:
                for b in pts:
                    for c in pts:
                        v = CT.f_d2(Z, [a, b, c], 0)
                        if v < d2[0]:
                            d2 = (v, (thd, phd, round(a / L, 2), round(b / L, 2), round(c / L, 2)))
    out['grid'] = (lo2, hi2, d2)
    return out


# ============================================================================ main
def main():
    full = '--quick' not in sys.argv
    gmax = GSLABS[-1] if full else QUICK_GMAX
    nproc = int(os.environ.get('ST_PROCS', os.cpu_count() or 1))
    print("SIGNED_THRESHOLD checker (%s run up to g = %s, %d processes)" % ('full' if full else 'quick', gmax, nproc))

    print("Part A: Theorem A' (L) and (U) on the cube [-0.0075, 0.0075]^3 for every coupling slab (exact rationals)")
    gs = [g for g in GSLABS if F(g) <= F(gmax)]
    okA = all(theorem_LU(g1) is not None for g1 in gs[1:])
    w = theorem_LU(gmax)
    check("A1 (L) and (U) hold on the cube for every slab top up to g = %s" % gmax, okA,
          "at g = %s: r = %.4f, rho_u = %.4f, contraction ratio %.4f" % (gmax, w['r'], w['rho_u'], w['ratio']))

    print("Part B: a certified cap bound per parameter box, then the band (every s-interval) and convexity (k = 3/220)")
    tl = tasks(gmax)
    done = {}
    t0 = time.time()
    with Pool(nproc) as pool:
        for tag, res, dt in pool.imap_unordered(run_task, tl):
            key = tag[0]
            d = done.setdefault(key, dict(ok=True, leaves=0, pboxes=0, m1=INF, m2=INF, slow=(0, None), fail=None))
            d['ok'] = d['ok'] and res[0]
            d['leaves'] += res[1]
            d['pboxes'] += res[4]
            d['m1'], d['m2'] = min(d['m1'], res[2]), min(d['m2'], res[3])
            d['slow'] = max(d['slow'], (dt, tag[1:]))
            if not res[0]:
                d['fail'] = (tag, res[5])
    d = done['band']
    check("B1 on the cube of every parameter box, all phase voltages lie strictly inside the band, for "
          "4.5 <= g <= %s, all angles and 220 <= s <= 240 V" % gmax, d['ok'],
          "%d parameter boxes, %d leaves, smallest margins %.2e (upper) and %.2e (lower) in hat units, slowest "
          "task %.0f s at %s%s" % (d['pboxes'], d['leaves'], d['m1'], d['m2'], d['slow'][0], d['slow'][1],
                                   '' if d['fail'] is None else '; FAIL ' + str(d['fail'])))
    d = done['conv']
    check("B2 on the cube of every parameter box at k = 3/220, d^2|w|^2/dt_j^2 > %s" % CMIN, d['ok'],
          "%d parameter boxes, %d leaves, smallest certified lower bound %.4f, slowest task %.0f s%s"
          % (d['pboxes'], d['leaves'], d['m1'], d['slow'][0],
             '' if d['fail'] is None else '; FAIL ' + str(d['fail'])))
    print("  (Part B wall time %.0f s)" % (time.time() - t0))
    if full:
        lu = theorem_LU('5.9125')
        small = (0.0, 0.002, 0.0, 0.002, 5.9123, 5.9125)
        res = run_bb(('band', '220', '230', BT.fup(lu['r']), BT.fdn(lu['q']), small))
        check("B3 the same certificate gets stuck near theta = phi = 0 at g in [5.9123, 5.9125], 220-230 V",
              not res[0], "stuck after %d leaves at a parameter box narrower than 1e-7" % res[1])

    print("Part C: theta = phi = 0, g = 5.9122, s = 220 V, B = 1 V (interval arithmetic on one line)")
    c = part_c()
    check("C1 (L) and (U) hold on the cube at g = 5.9122", c['lu'] is not None,
          "r = %.4f, rho_u = %.4f" % (c['lu']['r'], c['lu']['rho_u']))
    check("C2 at L = %.12f (floating cap %.12f) both mixed vertex classes pass the neutral test" % (c['L'], c['Lc']),
          c['neutral'], "G(L) <= %.12f and G(-L) <= %.12f against k = 3/220 = %.12f"
          % (c['G'][0], c['G'][1], 3 / 220))
    v = c['V']
    check("C3 at the vertex L(1, -1, 1) the importing phase is below 200 V", c['low'],
          "|V_2| in [%.12f, %.12f] V; the exporting phases are at %.4f and %.4f V" % (v[1][0], v[1][1], v[0][0], v[2][0]))

    sc = c['scan']
    check("C4 R16's scan reaches L: G(sigma) <= k and G(-sigma) <= k for every sigma in [0, L], so tau* >= L and the "
          "reported cap cube contains the vertex of C3", sc[0],
          "%d pieces of [0, L] for the two classes, smallest margin %.2e" % (sc[1], sc[2]))

    print("Part D: floating point")
    d = part_d()
    check("D1 at theta = phi = 0 and 220 V the band first binds on the signed cap cube at g = %.6f" % d['cross'],
          5.912 < d['cross'] < 5.9122, "lowest voltage over 3^3 and 7^3 grids of the cube: %.9f and %.9f V"
          % d['interior'])
    check("D2 near the corner the lowest voltage is smallest at theta = phi = 0", d['corner'][1:] == (0.0, 0.0),
          "%.6f V at (%.1f, %.1f) degrees" % d['corner'])
    lo2, hi2, d2 = d['grid']
    check("D3 at g = 5.91 over a 15-degree angle grid: lowest voltage at 220 V, highest at 240 V, and the smallest "
          "second derivative", lo2[0] > 200 and hi2[0] < 260 and d2[0] > 1,
          "%.4f V at %s, %.4f V at %s, %.4f at %s" % (lo2[0], lo2[1], hi2[0], hi2[1], d2[0], d2[1]))

    print("%d/%d checks passed (%.0f s)" % (sum(RESULTS), len(RESULTS), time.time() - T0))
    return all(RESULTS)


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
