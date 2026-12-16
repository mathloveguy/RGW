#!/usr/bin/env python3
"""FIRST_ORDER_WINDOW checker: below a certified neutral bound the largest-|c_S| phase set alone binds.

Standard library only. Uses return_split.py (Theorem A', rational interval arithmetic) and binding_sets.py
(Lemma 1 certificates of the binding set at B = 1 V) from the same folder.

Part A tests Proposition 2's Taylor bounds and Theorem 3's conclusion against the solved model (floating point).
Part B certifies the window and the binding set at B = 1 V on showcase line-directions, including lines whose
binding set changes with the neutral bound and lines whose binding set differs between 220 and 240 V.
Part C certifies the window at 230 V on a sample of the grid.
With --grid [checkpoint] [--shard i n] it certifies, at 220, 230 and 240 V, the window on all 56,640 untransposed
line-directions of UNTRANSPOSED's grid, and the binding set at B = 1 V (BINDING_SETS Lemma 1) wherever the window
stops below 1 V (about 2 h on one core; shards run in parallel and --summary merges their checkpoints).
See FIRST_ORDER_WINDOW.md.
"""
import math
import os
import pickle
import random
import sys
import time
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import return_split as R  # noqa: E402
import binding_sets as BS  # noqa: E402

SETS, U = R.SETS, R.U
I, UI, ru, rd = R.I, R.UI, R.ru, R.rd
VOLTS = (220, 230, 240)
T0 = time.time()
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print("%s %s%s" % ("PASS" if ok else "FAIL", name, (": " + detail) if detail else ""), flush=True)


# ---------------------------------------------------------------- Proposition 2: Taylor bounds along a vertex ray
def solve3(B, rhs):
    """Floating x = rhs + B x (Cramer on I - B)."""
    Mx = [[(1 if i == j else 0) - B[i][j] for j in range(3)] for i in range(3)]

    def det(m):
        return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
    Dt = det(Mx)
    return [det([[rhs[i] if j == col else Mx[i][j] for j in range(3)] for i in range(3)]) / Dt for col in range(3)]


def d3_bound(aZ, vhi, S, q, d):
    """UNTRANSPOSED_CORNERS Proposition B(b) with d = 1/(1 - r) from Theorem A' (L): a rational D3 >= |w'''| on the
    vertex ray of S up to q.  Floating supersolutions X, H2, H3 are inflated and then verified exactly."""
    act = [1 if i in S else 0 for i in range(3)]
    af = [[float(aZ[i][l]) * act[l] for l in range(3)] for i in range(3)]
    qf, df = float(q), float(d)
    B1 = [[qf * df * df * af[i][l] for l in range(3)] for i in range(3)]
    x = solve3(B1, [df * sum(af[i]) for i in range(3)])
    B2 = [[act[i] * qf * df * df * af[i][l] for l in range(3)] for i in range(3)]
    h2 = solve3(B2, [act[i] * (2 * df * df * x[i] + 2 * qf * df ** 3 * x[i] ** 2) for i in range(3)])
    y = [sum(af[i][l] * h2[l] for l in range(3)) for i in range(3)]
    h3 = solve3(B2, [act[i] * (3 * (2 * df ** 3 * x[i] ** 2 + df * df * y[i])
                               + qf * (6 * df ** 4 * x[i] ** 3 + 6 * df ** 3 * x[i] * y[i])) for i in range(3)])
    if min(x) <= 0 or min(h2[i] for i in S) <= 0 or min(h3[i] for i in S) <= 0:
        return None
    X = [ru(F(t) * (1 + F(1, 10 ** 6))) for t in x]
    ok = all(X[i] >= d * sum(aZ[i][l] for l in S) + q * d * d * sum(aZ[i][l] * X[l] for l in S) for i in range(3))
    H2 = [ru(F(h2[i]) * (1 + F(1, 10 ** 5))) if act[i] else F(0) for i in range(3)]
    ok = ok and all(H2[i] >= act[i] * (2 * d * d * X[i] + 2 * q * d ** 3 * X[i] ** 2
                                       + q * d * d * sum(aZ[i][l] * H2[l] for l in S)) for i in range(3))
    Y = [ru(sum(aZ[i][l] * H2[l] for l in S)) for i in range(3)]
    H3 = [ru(F(h3[i]) * (1 + F(1, 10 ** 4))) if act[i] else F(0) for i in range(3)]
    ok = ok and all(H3[i] >= act[i] * (3 * (2 * d ** 3 * X[i] ** 2 + d * d * Y[i])
                                       + q * (6 * d ** 4 * X[i] ** 3 + 6 * d ** 3 * X[i] * Y[i])
                                       + q * d * d * sum(aZ[i][l] * H3[l] for l in S)) for i in range(3))
    return ru(sum(vhi[l] * H3[l] for l in S)) if ok else None


def ray_coeffs(D, S, sgn):
    """w'(0) = sgn c_S and w''(0) = w_2 along the ray sgn lam 1_S, enclosed exactly (Proposition B(a))."""
    c = R.csum(D.v[l] * UI[l] * sgn for l in S)
    m0 = [R.csum(D.Zc[i][l] * UI[l] * sgn for l in S) for i in range(3)]
    w2 = R.csum(D.v[l] * UI[l] * UI[l] * m0[l].conj() * (-2 * sgn) for l in S)
    return c, w2


def cfloat(z):
    return complex(float((z.re.lo + z.re.hi) / 2), float((z.im.lo + z.im.hi) / 2))


def gap_ok(cs, ws, Ds, ct, wt, Dt, lam, maxdepth=40):
    """Theorem 3's gap condition |cs + l ws/2| - |ct + l wt/2| - l^2 (Ds + Dt)/6 > 0 for every l in (0, lam]:
    interval evaluation on pieces, bisected until each piece passes."""
    DD = Ds + Dt
    stack, pieces = [(F(0), lam, 0)], 0
    while stack:
        a, b, dep = stack.pop()
        L = I(a, b) * F(1, 2)
        if R.mod_lo(cs + ws * L) - R.mod_hi(ct + wt * L) - b * b * DD / 6 > 0:
            pieces += 1
            continue
        if dep >= maxdepth:
            return False, pieces
        m = rd((a + b) / 2)
        stack += [(a, m, dep + 1), (m, b, dep + 1)]
    return True, pieces


def window_cert(RR, sgn, s=230, facs=(F(102, 100), F(1005, 1000), F(10001, 10000))):
    """Theorem 3 on one line-direction, exactly.  Theorem A' on T_sgn(Lam) with Lam = fac * (floating E* at B = 1 V),
    D3 for all seven rays, the gap condition on (0, lam_k] for every other set, and k0 <= F-_{S*}(lam_k).
    Returns a dict: ok, S (the largest-|c_S| set), B0 (rational, volts: S alone binds for every B < B0), ..."""
    D = R.Data(RR)
    Zf = R.as_float(D.R)
    coef = {S: ray_coeffs(D, S, sgn) for S in SETS}
    cab = {S: (R.mod_lo(coef[S][0]), R.mod_hi(coef[S][0])) for S in SETS}
    Sst = max(SETS, key=lambda S: cab[S][0])
    out = dict(ok=False, S=Sst, B0=None, why=None)
    if not all(cab[Sst][0] > cab[T][1] for T in SETS if T != Sst):
        out['why'] = 'first-order tie'
        return out
    Est = min(R.ray_limit(Zf, S, sgn, 3 / s, hi=0.06) for S in SETS)
    aZ = [[R.abs_upper(*D.R[i][j]) for j in range(3)] for i in range(3)]
    for fac in facs:
        Lam = F(math.ceil(Est * fac * 1e8), 10 ** 8)
        th = R.theorem_split(D, Lam, sgn, s)
        if th is None:
            out['why'] = "Theorem A'"
            continue
        d = ru(1 / (1 - th['r']))
        D3 = {S: d3_bound(aZ, D.vhi, S, Lam, d) for S in SETS}
        if any(x is None for x in D3.values()):
            out['why'] = 'D3'
            continue
        cf = {S: (cfloat(coef[S][0]), cfloat(coef[S][1]), float(D3[S])) for S in SETS}
        cs, ws, Ds = cf[Sst]

        def gmin(l):
            return min(abs(cs + l * ws / 2) - abs(ct + l * wt / 2) - l * l * (Ds + Dt) / 6
                       for T, (ct, wt, Dt) in cf.items() if T != Sst)

        Lf, lmax = float(Lam), float(Lam)
        for i in range(1, 401):              # floating search for the end of the gap window
            if gmin(Lf * i / 400) <= 0:
                lo_, hi_ = Lf * (i - 1) / 400, Lf * i / 400
                for _ in range(50):
                    m = (lo_ + hi_) / 2
                    lo_, hi_ = (m, hi_) if gmin(m) > 0 else (lo_, m)
                lmax = lo_
                break
        lk = max((lmax * i / 400 for i in range(1, 401)), key=lambda l: l * abs(cs + l * ws / 2) - l ** 3 * Ds / 6)
        for shrink in (F(1), F(9999, 10000), F(999, 1000), F(99, 100), F(9, 10)):
            lam_k = rd(F(lk) * shrink * (1 - F(1, 10 ** 9)))
            tot, good = 0, lam_k > 0
            for T in SETS:
                if not good or T == Sst:
                    continue
                g, p = gap_ok(coef[Sst][0], coef[Sst][1], D3[Sst], coef[T][0], coef[T][1], D3[T], lam_k)
                tot, good = tot + p, g
            if good:
                k0 = rd(lam_k * R.mod_lo(coef[Sst][0] + coef[Sst][1] * (lam_k / 2)) - lam_k ** 3 * D3[Sst] / 6)
                out.update(ok=k0 > 0, B0=rd(k0 * s / 3), Lam=Lam, lam_k=lam_k, pieces=tot, n=th['n'], r=th['r'],
                           D3=D3, Est=Est, why=None if k0 > 0 else 'k0')
                return out
        out['why'] = 'gap'
    return out


def grid_line(idx):
    """Per voltage and direction: the window, and the binding set at B = 1 V (BINDING_SETS Lemma 1) when B0 <= 1 V."""
    Rm = R.rational_matrix(R.rows[idx]['Zh'])
    out = {}
    for s in VOLTS:
        for sgn in (1, -1):
            w = window_cert(Rm, sgn, s)
            o = dict(ok=w['ok'], S=w['S'], B0=w['B0'], n=w.get('n'), pieces=w.get('pieces'), why=w['why'])
            if not (w['ok'] and w['B0'] > 1):
                b = BS.bind_cert(Rm, sgn, s)
                o.update(bok=b['ok'], Sb=b['Sb'], lo=b['lo'], up=b['up'])
            out[(s, sgn)] = o
    return out


def set1(o):
    """The certified binding set at B = 1 V, or None."""
    if o['ok'] and o['B0'] > 1:
        return o['S']
    return o['Sb'] if o.get('bok') else None


def qtl(xs, ps):
    xs = sorted(xs)
    return [xs[min(len(xs) - 1, int(p * (len(xs) - 1)))] for p in ps]


def summarise(res, idxs, label):
    idxs = list(idxs)
    nd = 2 * len(idxs)
    sets1 = {}
    for s in VOLTS:
        okw = [(i, g) for i in idxs for g in (1, -1) if res[i][(s, g)]['ok']]
        full = [(i, g) for (i, g) in okw if res[i][(s, g)]['B0'] > 1]
        sets1[s] = {(i, g): set1(res[i][(s, g)]) for i in idxs for g in (1, -1)}
        cert1 = sum(1 for x in sets1[s].values() if x is not None)
        B0s = [float(res[i][(s, g)]['B0']) for (i, g) in okw]
        switch = [(i, g) for (i, g) in okw if sets1[s][(i, g)] is not None and sets1[s][(i, g)] != res[i][(s, g)]['S']]
        check("%s at %d V: the window is certified on %d of %d line-directions, the largest-|c_S| set alone binds for "
              "every B <= 1 V on %d, and the binding set at B = 1 V is certified on %d" % (label, s, len(okw), nd, len(full), cert1),
              len(okw) == nd and cert1 == nd,
              "smallest certified B0 %.4f V; quantiles 1%%, 5%%, 10%%: %s V; the binding set at 1 V differs from the "
              "window's set on %d line-directions (it changes with B there)" % (
                  min(B0s) if B0s else float('nan'), ", ".join("%.3f" % x for x in qtl(B0s, (0.01, 0.05, 0.1))) if B0s else "-",
                  len(switch)))
        sw_dirs = {}
        for (i, g) in switch:
            sw_dirs[g] = sw_dirs.get(g, 0) + 1
        print("     at %d V the binding set changes below 1 V on %d exports and %d imports; exports and imports bind the same "
              "set at 1 V on %d of %d lines" % (s, sw_dirs.get(1, 0), sw_dirs.get(-1, 0),
                                                 sum(1 for i in idxs if sets1[s][(i, 1)] == sets1[s][(i, -1)] is not None),
                                                 len(idxs)), flush=True)
    for a, b in ((220, 230), (230, 240), (220, 240)):
        both = [x for x in sets1[a] if sets1[a][x] is not None and sets1[b][x] is not None]
        diff = [x for x in both if sets1[a][x] != sets1[b][x]]
        print("     binding set at B = 1 V certified at %d and %d V on %d line-directions; it differs on %d" % (
            a, b, len(both), len(diff)), flush=True)
    return sets1


# ---------------------------------------------------------------- parts
def wf(Zf, t):
    z = R.solve(Zf, t)
    return sum(U[i] * z[i] for i in range(3))


def bind_float(Zf, sgn, k):
    L = {S: R.ray_limit(Zf, S, sgn, k, hi=0.06) for S in SETS}
    return min(L, key=L.get)


def parts():
    rng = random.Random(5)
    print("Part A: Proposition 2 and Theorem 3 against the solved model (floating point)", flush=True)
    sample = rng.sample(range(len(R.rows)), 24)
    worst_lo, worst_up, n_pts = 0.0, 0.0, 0
    agree, tried = 0, 0
    for idx in sample:
        Rm = R.rational_matrix(R.rows[idx]['Zh'])
        Zf = R.as_float(Rm)
        for sgn in (1, -1):
            w = window_cert(Rm, sgn)
            if not w['ok']:
                continue
            D = R.Data(Rm)
            for S in SETS:
                c, w2 = (cfloat(x) for x in ray_coeffs(D, S, sgn))
                D3 = float(w['D3'][S])
                for fr in (0.25, 0.5, 0.75, 1.0):
                    lam = fr * float(w['Lam'])
                    val = abs(wf(Zf, [sgn * lam if j in S else 0.0 for j in range(3)]))
                    g = lam * abs(c + lam * w2 / 2)
                    worst_lo = max(worst_lo, (g - lam ** 3 * D3 / 6) / val)
                    worst_up = max(worst_up, val / (g + lam ** 3 * D3 / 6))
                    n_pts += 1
            for fr in (0.3, 0.7, 0.99):
                tried += 1
                agree += bind_float(Zf, sgn, 3 * fr * float(w['B0']) / 230) == w['S']
    check("A1 Proposition 2: F- <= |w| <= F+ along all seven vertex rays of 24 random lines, both directions, "
          "at %d points up to Lam" % n_pts, worst_lo <= 1 and worst_up <= 1,
          "largest F-/|w| = %.6f, largest |w|/F+ = %.6f" % (worst_lo, worst_up))
    check("A2 Theorem 3: at B = 0.3, 0.7 and 0.99 times the certified B0, the smallest of the seven solved vertex-ray "
          "limits is the largest-|c_S| set's", agree == tried, "%d of %d line-direction-bounds" % (agree, tried))

    print("Part B: showcase line-directions (rational interval arithmetic)", flush=True)
    show = [("B1", 9540, -1), ("B2", 9380, -1), ("B3", 9540, 1), ("B4", 1730, 1)]
    for label, idx, sgn in show:
        label = "%s %s" % (label, describe(idx))
        Rm = R.rational_matrix(R.rows[idx]['Zh'])
        w = window_cert(Rm, sgn)
        b = BS.bind_cert(Rm, sgn, 230)
        dirn = "exports" if sgn == 1 else "imports"
        if w['ok'] and w['B0'] > 1:
            what = "%s alone binds for every B <= 1 V" % R.name(w['S'])
            ok = w['S'] == b['Sb'] and b['ok']
        else:
            what = "%s alone binds for B < %s V, %s alone at B = 1 V" % (R.name(w['S']), R.dn(float(w['B0']), 4), R.name(b['Sb']))
            ok = w['ok'] and b['ok']
        check("%s, %s, 230 V" % (label, dirn), ok,
              "%s; window up to lambda = %.6f, gap certified on %d pieces; E*(1 V) in [%s, %s]" % (
                  what, float(w['lam_k']), w['pieces'], R.dn(float(b['lo']), 9), R.up(float(b['up']), 9)))
    vs = [("B5", 4860, 1), ("B6", 9005, -1)]
    for label, idx, sgn in vs:
        Rm = R.rational_matrix(R.rows[idx]['Zh'])
        cs = {s: BS.bind_cert(Rm, sgn, s) for s in VOLTS}
        check("%s %s, %s: the binding set at B = 1 V differs between 220 and 240 V" % (label, describe(idx), "exports" if sgn == 1 else "imports"),
              all(c['ok'] for c in cs.values()) and cs[220]['Sb'] != cs[240]['Sb'],
              "; ".join("%d V: %s" % (s, R.name(cs[s]['Sb'])) for s in VOLTS))

    print("Part C: the window on 400 random grid lines at 230 V (exact)", flush=True)
    idxs = rng.sample(range(len(R.rows)), 400)
    ok, full, B0s = 0, 0, []
    for idx in idxs:
        Rm = R.rational_matrix(R.rows[idx]['Zh'])
        for sgn in (1, -1):
            w = window_cert(Rm, sgn)
            ok += w['ok']
            if w['ok']:
                full += w['B0'] > 1
                B0s.append(float(w['B0']))
    check("C1 the window is certified on every one of %d random line-directions at 230 V" % (2 * len(idxs)), ok == 2 * len(idxs),
          "the largest-|c_S| set alone binds for every B <= 1 V on %d; smallest B0 %.4f V" % (full, min(B0s)))
    print("%d/%d checks pass, %.0f s" % (sum(RESULTS), len(RESULTS), time.time() - T0))
    sys.exit(0 if all(RESULTS) else 1)


def describe(idx):
    r = R.rows[idx]
    kind = {'cable': 'four-core cable', 'abc': 'aerial bundle', 'rack': 'vertical rack', 'square': 'square open wire'}[r['kind']]
    earth = ("neutral earthed along the line (%d Ohm m)" % r['rho_e']) if r['earthed'] else "neutral earthed at the source"
    return "%s %s/%s mm2 %s, %s, %d Hz (grid line %d)" % (r['metal'], r['Ap'], r['An'], kind, earth, r['f'], idx)


def main():
    if "--summary" in sys.argv:
        res = {}
        for p in sys.argv[sys.argv.index("--summary") + 1:]:
            res.update(pickle.load(open(p, 'rb')))
        summarise(res, sorted(res), "G1 all %d lines" % len(res))
        print("%d/%d checks pass, %.0f s" % (sum(RESULTS), len(RESULTS), time.time() - T0))
        sys.exit(0 if all(RESULTS) else 1)
    if "--grid" in sys.argv:
        k = sys.argv.index("--grid")
        ck = sys.argv[k + 1] if len(sys.argv) > k + 1 and not sys.argv[k + 1].startswith("--") else "first_order_window_grid.pkl"
        sh, ns = 0, 1
        if "--shard" in sys.argv:
            j = sys.argv.index("--shard")
            sh, ns = int(sys.argv[j + 1]), int(sys.argv[j + 2])
        res = pickle.load(open(ck, 'rb')) if os.path.exists(ck) else {}
        todo = [i for i in range(len(R.rows)) if i % ns == sh]
        print("Grid: %d lines in this shard (exact, checkpoint %s)" % (len(todo), ck), flush=True)
        for cnt, idx in enumerate(todo):
            if idx in res:
                continue
            res[idx] = grid_line(idx)
            if cnt % 200 == 0:
                pickle.dump(res, open(ck + '.tmp', 'wb'))
                os.replace(ck + '.tmp', ck)
                print("  %d lines, %.0f s" % (cnt + 1, time.time() - T0), flush=True)
        pickle.dump(res, open(ck + '.tmp', 'wb'))
        os.replace(ck + '.tmp', ck)
        if ns == 1:
            summarise(res, range(len(R.rows)), "G1 all %d lines" % len(R.rows))
        print("%d/%d checks pass, %.0f s" % (sum(RESULTS), len(RESULTS), time.time() - T0))
        sys.exit(0 if all(RESULTS) else 1)
    parts()


if __name__ == "__main__":
    main()
