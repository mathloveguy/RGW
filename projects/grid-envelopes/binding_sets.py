#!/usr/bin/env python3
"""BINDING_SETS checker: which phases bind, certified on every line of UNTRANSPOSED's grid at 230 V.

Standard library only. Uses return_split.py (same folder) for the line models, Theorem A' and the rational
root enclosures. Part A checks Lemma 2 (cyclic symmetry of transposed lines) and the second-order coefficient
in floating point. Part B certifies the binding phase set for four showcase line-directions, Part C for every
grid line with |b/a| >= 3.4. With --grid [checkpoint] [--shard i n] it certifies the binding set (or, on
transposed equivalents, the binding cyclic class) on all 28,320 lines, exports and imports (about 1 h on one
core; shards can run in parallel and their checkpoints are merged by passing them all after --summary).
See BINDING_SETS.md.
"""
import math
import os
import pickle
import sys
import time
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import return_split as R  # noqa: E402

SETS, U = R.SETS, R.U
S0 = 230
T0 = time.time()
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print("%s %s%s" % ("PASS" if ok else "FAIL", name, (": " + detail) if detail else ""), flush=True)


def orbit(S):
    """The cyclic relabelings of a phase set; Lemma 2 gives them equal limits on transposed lines."""
    return frozenset(tuple(sorted((i + r) % 3 for i in S)) for r in range(3))


def segment(S, sgn, a, b):
    lo, hi = R.vertex(S, sgn, a), R.vertex(S, sgn, b)
    return [min(lo[j], hi[j]) for j in range(3)], [max(lo[j], hi[j]) for j in range(3)]


def bind_cert(RR, sgn, s=S0, sym=False, rel=(2e-5, 2e-7, 2e-9)):
    """Lemma 1. Theorem A' on T_sgn(q); then, for brackets of decreasing width around the smallest floating-point
    vertex-ray limit: the binding vertex violates at e_up, all seven vertices are feasible at e_lo, and every other
    vertex (outside the binding cyclic class if sym) has |w| < k on the whole segment [e_lo, e_up]."""
    D = R.Data(RR)
    k = F(3, s)
    Zf, Zc = R.as_float(D.R), D.Zc
    L = {S: R.ray_limit(Zf, S, sgn, float(k)) for S in SETS}
    Sb = min(L, key=L.get)
    q = F(math.ceil(L[Sb] * (1 + rel[0]) * 1e8), 10 ** 8)
    out = dict(ok=False, Sb=Sb, L=L, n=None, level=None, lo=None, up=None)
    th = R.theorem_split(D, q, sgn, s)
    if th is None:
        return out
    out['n'] = th['n']
    rho_u = th['rho_u']
    others = [S for S in SETS if (S not in orbit(Sb) if sym else S != Sb)]

    def below(x, strict):
        return x is not None and (x.hi < k * k if strict else x.hi <= k * k)

    for lev, r in enumerate(rel):
        den = 10 ** (8 + 2 * lev)
        e_up = min(q, F(math.ceil(L[Sb] * (1 + r) * den), den))
        e_lo = F(math.floor(L[Sb] * (1 - r) * den), den)
        w2 = R.enclose_split(Zc, Zf, R.vertex(Sb, sgn, e_up), R.vertex(Sb, sgn, e_up), rho_u)
        if not (w2 is not None and w2.lo > k * k):
            continue
        if not all(below(R.enclose_split(Zc, Zf, R.vertex(S, sgn, e_lo), R.vertex(S, sgn, e_lo), rho_u), False)
                   for S in SETS):
            continue
        if all(below(R.enclose_split(Zc, Zf, *segment(S, sgn, e_lo, e_up), rho_u), True) for S in others):
            out.update(ok=True, lo=e_lo, up=e_up, level=lev)
            return out
    return out


def rules(Zf, sgn, s=S0):
    """|c_S| and the second-order vertex-ray limit k/|c_S| - sgn k^2 Re(conj(c_S) w_2)/(2|c_S|^4) (floating point)."""
    k = 3 / s
    v = [sum(U[i] * Zf[i][j] for i in range(3)) for j in range(3)]
    c = [U[j] * v[j] for j in range(3)]
    cS, lam2 = {}, {}
    for S in SETS:
        cs = sum(c[j] for j in S)
        m = [sum(Zf[i][l] * U[l] for l in S) for i in range(3)]
        w2 = -2 * sum(v[l] * U[l] ** 2 * m[l].conjugate() for l in S)
        cS[S] = abs(cs)
        lam2[S] = k / abs(cs) - sgn * k * k * (cs.conjugate() * w2).real / (2 * abs(cs) ** 4)
    return cS, lam2


def grid_line(idx, s=S0):
    Rm = R.rational_matrix(R.rows[idx]['Zh'])
    out = {}
    for m, RR in (('h', Rm), ('t', R.transposed_rational(Rm)[0])):
        for sgn in (1, -1):
            c = bind_cert(RR, sgn, s, sym=(m == 't'))
            out[(m, sgn)] = dict(ok=c['ok'], Sb=c['Sb'], L=c['L'], n=c['n'], level=c['level'], lo=c['lo'], up=c['up'])
    return out


def name(S):
    return R.name(S)


def summarise(res, idxs, label):
    """Counts over certified binding sets; floating-point rules compared with the certificates."""
    idxs = list(idxs)
    nh = sum(1 for i in idxs for sgn in (1, -1) if res[i][('h', sgn)]['ok'])
    nt = sum(1 for i in idxs for sgn in (1, -1) if res[i][('t', sgn)]['ok'])
    lev = {}
    for i in idxs:
        for o in res[i].values():
            if o['ok']:
                lev[o['level']] = lev.get(o['level'], 0) + 1
    check("%s: the binding phase set is certified at 230 V on %d of %d untransposed line-directions and the binding "
          "cyclic class on %d of %d transposed equivalents" % (label, nh, 2 * len(idxs), nt, 2 * len(idxs)),
          nh == nt == 2 * len(idxs),
          "bracket widths used: %s" % ", ".join("%.0e: %d" % ((2e-5, 2e-7, 2e-9)[l], lev[l]) for l in sorted(lev)))
    size = {}
    fo, so, dd = [], [], []
    for i in idxs:
        Zf, g = R.rows[i]['Zh'], R.rows[i]['g']
        b = {}
        for sgn in (1, -1):
            o = res[i][('h', sgn)]
            b[sgn] = o['Sb']
            size[(sgn, len(o['Sb']))] = size.get((sgn, len(o['Sb'])), 0) + 1
            cS, lam2 = rules(Zf, sgn)
            top = max(SETS, key=lambda S: cS[S])
            if top != o['Sb']:
                fo.append((cS[top] / cS[o['Sb']] - 1, o['L'][top] / o['L'][o['Sb']] - 1, g, i, sgn))
            if min(SETS, key=lambda S: lam2[S]) != o['Sb']:
                so.append((i, sgn, g))
        if b[1] != b[-1]:
            dd.append((i, b[1], b[-1], g))
    print("     untransposed binding sets: exports one phase %d, two phases %d; imports one phase %d, two phases %d" % (
        size.get((1, 1), 0), size.get((1, 2), 0), size.get((-1, 1), 0), size.get((-1, 2), 0)))
    print("     exports and imports bind different sets on %d lines (one export with two imports on %d)" % (
        len(dd), sum(1 for d in dd if len(d[1]) == 1 and len(d[2]) == 2)))
    if fo:
        print("     (floating point) the largest |c_S| is not the binding set on %d line-directions (%d with |b/a| >= 3.4): "
              "|c_S| gap up to %.2f%%, its vertex-ray limit up to %.2f%% above E*" % (
                  len(fo), sum(1 for f in fo if f[2] >= 3.4), 100 * max(f[0] for f in fo), 100 * max(f[1] for f in fo)))
    print("     (floating point) the second-order rule misses the binding set on %d line-directions" % len(so))
    same_top = one_dir = 0
    for i in idxs:
        cS, _ = rules(R.rows[i]['Zh'], 1)
        top = max(SETS, key=lambda S: cS[S])
        e, im = res[i][('h', 1)]['Sb'], res[i][('h', -1)]['Sb']
        same_top += (e == im == top)
        one_dir += (e != im and top in (e, im))
    print("     (floating point) where exports and imports bind the same set it has the largest |c_S| on %d of %d lines; "
          "where they differ, the largest |c_S| binds in one of the two directions on %d of %d" % (
              same_top, len(idxs) - len(dd), one_dir, len(dd)))
    cls = {}
    for i in idxs:
        g = R.rows[i]['g']
        band = 0 if g <= 1 + 1e-9 else (1 if g <= 2 + 1e-9 else 2)
        pat = tuple(len(res[i][('t', sgn)]['Sb']) for sgn in (1, -1))
        cls[(band, pat)] = cls.get((band, pat), 0) + 1
    for band, lab in ((0, "|b/a| <= 1"), (1, "1 < |b/a| <= 2"), (2, "|b/a| > 2")):
        if not any(b2 == band for (b2, p) in cls):
            continue
        print("     transposed equivalents with %s: %s" % (lab, ", ".join(
            "export %s / import %s on %d" % ("one phase" if p[0] == 1 else "two phases", "one phase" if p[1] == 1 else "two phases", n)
            for (b2, p), n in sorted(cls.items()) if b2 == band)))
    return fo, so, dd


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
        ck = sys.argv[k + 1] if len(sys.argv) > k + 1 and not sys.argv[k + 1].startswith("--") else "binding_sets_grid.pkl"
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


def wf(Zf, t):
    z = R.solve(Zf, t)
    return sum(U[i] * z[i] for i in range(3))


def parts():
    import random
    rng = random.Random(3)
    print("Part A: Lemma 2 and the second-order coefficient (floating point)")
    worst = 0.0
    for idx in rng.sample(range(len(R.rows)), 20):
        Zt = R.as_float(R.transposed_rational(R.rational_matrix(R.rows[idx]['Zh']))[0])
        for _ in range(10):
            sg = rng.choice((1, -1))
            t = [sg * rng.uniform(0, 0.012) for _ in range(3)]
            a, b = abs(wf(Zt, t)), abs(wf(Zt, [t[1], t[2], t[0]]))
            worst = max(worst, abs(a - b) / a)
    check("A1 Lemma 2: on 20 random transposed equivalents, |w| is unchanged by the cyclic relabeling of the powers "
          "at 200 random points", worst < 1e-10, "largest relative difference %.1e (the solver's tolerance)" % worst)
    spread = 0.0
    for idx in rng.sample(range(len(R.rows)), 12):
        Zf = R.rows[idx]['Zh']
        v = [sum(U[i] * Zf[i][j] for i in range(3)) for j in range(3)]
        for S in SETS[:6]:
            for sgn in (1, -1):
                cs = sum(U[j] * v[j] for j in S)
                m = [sum(Zf[i][l] * U[l] for l in S) for i in range(3)]
                w2 = -2 * sum(v[l] * U[l] ** 2 * m[l].conjugate() for l in S)
                rs = []
                for lam in (0.004, 0.002, 0.001):
                    t = [sgn * lam if j in S else 0.0 for j in range(3)]
                    rs.append(abs(wf(Zf, t) - sgn * lam * cs - lam * lam * w2 / 2) / lam ** 3)
                spread = max(spread, max(rs) / min(rs))
    check("A2 the second-order coefficient w_2 of UNTRANSPOSED_CORNERS Proposition B: on 12 random lines, all six "
          "vertex rays and both directions, the remainder of the second-order expansion scales as lambda^3",
          spread < 1.25, "largest ratio of remainder/lambda^3 between lambda = 0.004, 0.002 and 0.001: %.3f" % spread)

    print("Part B: four line-directions, certified (rational interval arithmetic)")
    k = 3 / S0
    show = [
        ("B1 Al 25 mm2 vertical rack, neutral earthed along the line, rho 10 Ohm m, 50 Hz", 8711, 'h', -1),
        ("B2 Al 185/50 mm2 4-core cable, neutral earthed at the source, 60 Hz", 2455, 'h', 1),
        ("B3 Al 150/150 mm2 4-core cable, neutral earthed at the source, 60 Hz", 1865, 'h', 1),
        ("B3", 1865, 'h', -1),
        ("B4 transposed equivalent of the Al 120/25 mm2 cable H1 (|b/a| = 4.57)", 1730, 't', 1),
        ("B4", 1730, 't', -1),
    ]
    for label, idx, m, sgn in show:
        Rm = R.rational_matrix(R.rows[idx]['Zh'])
        RR = Rm if m == 'h' else R.transposed_rational(Rm)[0]
        c = bind_cert(RR, sgn, sym=(m == 't'))
        Zf = R.as_float(RR)
        cS, lam2 = rules(Zf, sgn)
        Ls = sorted(c['L'].values())
        top, p2 = max(SETS, key=lambda S: cS[S]), min(SETS, key=lambda S: lam2[S])
        if m == 't':
            what = "every %s binds alike (cyclic class), no %s" % (
                "single phase" if len(c['Sb']) == 1 else "pair of phases", "pair" if len(c['Sb']) == 1 else "single phase")
        else:
            what = "%s alone %s" % (name(c['Sb']), "binds" if len(c['Sb']) == 1 else "bind")
        extra = ""
        if m == 'h':
            extra = "; next vertex-ray limit %.2e higher (relative); largest |c_S|: %s%s; second-order rule: %s" % (
                Ls[1] / Ls[0] - 1, name(top), "" if top == c['Sb'] else " (%.2f%% larger)" % (100 * (cS[top] / cS[c['Sb']] - 1)),
                name(p2))
        check("%s, %s" % (label, "exports" if sgn == 1 else "imports"), c['ok'],
              "E* in [%s, %s] (hat units), %s; bracket %.0e, partition n = %s%s" % (
                  R.dn(float(c['lo']), 9), R.up(float(c['up']), 9), what, (2e-5, 2e-7, 2e-9)[c['level']] if c['ok'] else 0,
                  c['n'], extra))

    print("Part C: every grid line with |b/a| >= 3.4 (exact)")
    heavy = [i for i, r in enumerate(R.rows) if r['g'] >= 3.4]
    res = {i: grid_line(i) for i in heavy}
    summarise(res, heavy, "C1 the %d lines with |b/a| >= 3.4" % len(heavy))
    print("%d/%d checks pass, %.0f s" % (sum(RESULTS), len(RESULTS), time.time() - T0))
    sys.exit(0 if all(RESULTS) else 1)


if __name__ == "__main__":
    main()
