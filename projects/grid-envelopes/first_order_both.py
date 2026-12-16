#!/usr/bin/env python3
"""FIRST_ORDER_BOTH checker: the first-order rule can fail for exports and imports at once.

Standard library only. Uses return_split.py (line models, Theorem A', rational root enclosures) and
binding_sets.py (Lemma 1's binding-set certificate) from the same folder.
Part A (floating point) checks the second-order expansion of the vertex-ray limits.
Part B (exact) certifies two four-wire racks on which the set with the largest first-order sensitivity binds
neither for exports nor for imports. Part C (floating point) surveys UNTRANSPOSED's grid, random four-wire
geometries and racks with unequal spacing. With --fine the rack survey uses 0.025 m steps (about 5 min on
4 cores) instead of 0.05 m. See FIRST_ORDER_BOTH.md.
"""
import math
import os
import random
import sys
import time
from fractions import Fraction as F
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import return_split as R  # noqa: E402
import binding_sets as B  # noqa: E402

SETS, U = R.SETS, R.U
S0 = 230
K = 3 / S0
T0 = time.time()
RESULTS = []
SIZES = [25, 35, 50, 70, 95, 120, 150, 185, 240, 300]


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print("%s %s%s" % ("PASS" if ok else "FAIL", name, (": " + detail) if detail else ""), flush=True)


# ---------------------------------------------------------------- first- and second-order data (floating point)
def coeffs(Zh):
    """c_S and w_2(S) = w''(0) (UNTRANSPOSED_CORNERS Proposition B(a)) for every nonempty S."""
    v = [sum(U[i] * Zh[i][j] for i in range(3)) for j in range(3)]
    out = {}
    for S in SETS:
        c = sum(U[j] * v[j] for j in S)
        m = [sum(Zh[i][l] * U[l] for l in S) for i in range(3)]
        w2 = -2 * sum(v[l] * U[l] ** 2 * m[l].conjugate() for l in S)
        out[S] = (c, w2)
    return out


def second(Zh, k=K):
    """x_S = k/|c_S| and the second-order limits x_S -/+ k^2 r_S, r_S = Re(conj(c_S) w_2)/(2|c_S|^4)."""
    out = {}
    for S, (c, w2) in coeffs(Zh).items():
        if abs(c) < 1e-9:
            continue
        x = k / abs(c)
        r = k * k * (c.conjugate() * w2).real / (2 * abs(c) ** 4)
        out[S] = (x, x - r, x + r)
    return out


def exact_sets(Zh, k=K):
    """First-order set, and the exact (floating-point) binding vertex for exports and imports."""
    cs = {S: abs(c) for S, (c, _) in coeffs(Zh).items()}
    first = max(cs, key=cs.get)
    Le = {S: R.ray_limit(Zh, S, 1, k, hi=0.05) for S in SETS}
    Li = {S: R.ray_limit(Zh, S, -1, k, hi=0.05) for S in SETS}
    ex, im = min(Le, key=Le.get), min(Li, key=Li.get)
    v = sorted(cs.values(), reverse=True)
    return dict(first=first, ex=ex, im=im, third=1 - v[2] / v[0], gap=v[0] / v[1] - 1,
                ovE=Le[first] / Le[ex] - 1, ovI=Li[first] / Li[im] - 1)


def zmat(metal, Ap, An, pos, earthed, rho=100, f=50):
    gm = [R.gmr(Ap)] * 3 + [R.gmr(An)]
    r = [R.IEC[metal][Ap]] * 3 + [R.IEC[metal][An]]
    Zh, Zt, a, o = R.normalise(R.phase_matrix(R.primitive4(pos, gm, r, f, rho), earthed))
    return Zh, abs(o / a)


def rack_pos(sp, npos, perm):
    """Four conductors in a line with gaps sp (m); the neutral at position npos, the phases in order perm."""
    xs = [0, sp[0], sp[0] + sp[1], sp[0] + sp[1] + sp[2]]
    base = [(0, xs[i]) for i in range(4) if i != npos]
    return [base[i] for i in perm] + [(0, xs[npos])]


def name(S):
    return R.name(S)


# ---------------------------------------------------------------- Part B: certificates
def certify(metal, Ap, An, sp, npos, perm, misses, s=S0):
    Zh, g = zmat(metal, Ap, An, rack_pos(sp, npos, perm), False)
    RR = R.rational_matrix(Zh)
    D = R.Data(RR)
    cS = {}
    for S in SETS:
        acc = D.c[S[0]]
        for j in S[1:]:
            acc = acc + D.c[j]
        cS[S] = (R.mod_lo(acc), R.mod_hi(acc))
    Sstar = max(cS, key=lambda S: cS[S][0])
    first_ok = all(cS[Sstar][0] > cS[S][1] for S in SETS if S != Sstar)
    gap = cS[Sstar][0] / max(cS[S][1] for S in SETS if S != Sstar) - 1
    k = F(3, s)
    out = dict(g=g, Sstar=Sstar, first_ok=first_ok, gap=gap)
    for sgn, m in zip((1, -1), misses):
        c = B.bind_cert(RR, sgn, s)
        res = dict(Sb=c['Sb'], ok=c['ok'], lo=c['lo'], up=c['up'], miss_ok=False)
        if c['ok']:
            e = F(math.floor(float(c['up']) * (1 + m) * 10 ** 9), 10 ** 9)
            th = R.theorem_split(D, e, sgn, s)
            if th is not None:
                okc, pieces = R.ray_clear_split(D.Zc, R.as_float(D.R), Sstar, sgn, e, k, th['rho_u'])
                res.update(miss_ok=okc, miss=e / c['up'] - 1, pieces=pieces)
        out[sgn] = res
    return out


# ---------------------------------------------------------------- Part C: surveys
def gen(rng):
    """A random four-wire line: open wire (0.1 m clearances in a 0.6 m square) or four round cores in contact
    range (insulation 1.5-3 mm, in a box six core radii wide); neutral of the phase size or half of it."""
    metal = rng.choice(['Al', 'Cu'])
    Ap = rng.choice(SIZES)
    An = min(R.IEC[metal], key=lambda A: abs(A - Ap * rng.choice([1.0, 0.5])))
    kind = rng.choice(['open wire', 'cable'])
    rp, rn = R.radius(Ap), R.radius(An)
    ins = rng.choice([0.0015, 0.002, 0.003])
    hi = 0.6 if kind == 'open wire' else 6 * (rp + ins)
    pos = []
    for c in range(4):
        rc = rp if c < 3 else rn
        for _ in range(500):
            p = (rng.uniform(0, hi), rng.uniform(0, hi))
            if kind == 'open wire':
                ok = all(math.dist(p, q) >= 0.1 for q in pos)
            else:
                ok = all(math.dist(p, q) >= rc + (rp if j < 3 else rn) + 2 * ins for j, q in enumerate(pos))
            if ok:
                pos.append(p)
                break
        else:
            return None
    earthed = rng.random() < 0.5
    rho = rng.choice([10, 100, 1000]) if earthed else 100
    return dict(kind=kind, metal=metal, Ap=Ap, An=An, pos=pos, earthed=earthed, rho=rho)


def random_job(seed, n=2000):
    rng = random.Random(seed)
    lines, hits, thirds = 0, [], []
    for _ in range(n):
        d = gen(rng)
        if d is None:
            continue
        Zh, g = zmat(d['metal'], d['Ap'], d['An'], d['pos'], d['earthed'], d['rho'])
        if g > 4.0:
            continue
        lines += 1
        e = exact_sets(Zh)
        if e['ex'] != e['first'] and e['im'] != e['first']:
            d.update(e, g=g, so=second(Zh))
            hits.append(d)
    return lines, hits


def rack_job(args):
    metal, Ap, frac, earthed, step = args
    An = min(R.IEC[metal], key=lambda A: abs(A - frac * Ap))
    sp = [0.15 + step * i for i in range(int(round(0.45 / step)) + 1)]
    lines, near, hits = 0, 0, []
    for s1 in sp:
        for s2 in sp:
            for s3 in sp:
                for npos in range(4):
                    for perm in ((0, 1, 2), (0, 2, 1)):
                        Zh, g = zmat(metal, Ap, An, rack_pos((s1, s2, s3), npos, perm), earthed)
                        lines += 1
                        cs = sorted((abs(c) for c, _ in coeffs(Zh).values()), reverse=True)
                        if cs[2] < cs[0] * 0.95:
                            continue
                        near += 1
                        e = exact_sets(Zh)
                        if e['ex'] != e['first'] and e['im'] != e['first']:
                            e.update(metal=metal, Ap=Ap, An=An, sp=(s1, s2, s3), npos=npos, perm=perm,
                                     earthed=earthed, g=g, so=second(Zh))
                            hits.append(e)
    return lines, near, hits


def so_right(h):
    so = h['so']
    return (min(so, key=lambda S: so[S][1]) == h['ex']) + (min(so, key=lambda S: so[S][2]) == h['im'])


def main():
    fine = '--fine' in sys.argv
    print("Part A: the second-order vertex-ray limits (floating point)")
    rng = random.Random(7)
    worst, n = 0.0, 0
    for _ in range(12):
        Zh = R.rows[rng.randrange(len(R.rows))]['Zh']
        for S in SETS:
            if second(Zh)[S][0] > 0.03:      # far from binding, and beyond the bisection range of ray_limit
                continue
            for sgn in (1, -1):
                errs = []
                for k in (K, K / 2):
                    so = second(Zh, k)[S]
                    errs.append(abs(R.ray_limit(Zh, S, sgn, k, hi=0.05) - (so[1] if sgn > 0 else so[2])))
                if errs[0] > 1e-10:
                    n += 1
                    worst = max(worst, errs[1] / errs[0])
    check("A1 the error of the second-order limit k/|c_S| -/+ k^2 Re(conj(c_S) w_2)/(2|c_S|^4) is third order",
          worst < 0.16, "halving k multiplies it by at most %.3f (1/8 = 0.125 for third order, 0.25 for second) on "
          "%d rays of 12 grid lines with k/|c_S| <= 0.03" % (worst, n))

    print("\nPart B: two racks where the rule fails in both directions (exact)")
    cases = [("B1", ('Al', 120, 50, (0.2, 0.55, 0.55), 3, (0, 2, 1)), (0.004, 0.0017), (2, ), (1, 2), (0, 1)),
             ("B2", ('Al', 120, 50, (0.25, 0.6, 0.3), 1, (0, 1, 2)), (0.006, 0.003), (1, ), (0, 1), (0, 2))]
    for tag, args, misses, ex, im, first in cases:
        c = certify(*args, misses=misses)
        pos = [p[1] for p in rack_pos(args[3], args[4], args[5])]
        ok = (c['first_ok'] and c['Sstar'] == first and c[1]['ok'] and c[1]['Sb'] == ex and c[-1]['ok']
              and c[-1]['Sb'] == im and c[1]['miss_ok'] and c[-1]['miss_ok'])
        check("%s %s %s/%s mm2 rack, phases at %s m, neutral at %s m, earthed at the source, 50 Hz (|b/a| = %.2f)" % (
            tag, args[0], args[1], args[2], ", ".join("%g" % x for x in pos[:3]), "%g" % pos[3], c['g']), ok,
            "largest |c_S| is %s by %.3f%%; exports bind %s, E* in [%.8f, %.8f]; imports bind %s, E* in "
            "[%.8f, %.8f]; the rule's set stays clear at least %.2f%% (exports) and %.2f%% (imports) above E*" % (
                name(c['Sstar']), 100 * float(c['gap']), name(c[1]['Sb']), float(c[1]['lo']), float(c[1]['up']),
                name(c[-1]['Sb']), float(c[-1]['lo']), float(c[-1]['up']),
                100 * float(c[1].get('miss', 0)), 100 * float(c[-1].get('miss', 0))))

    print("\nPart C: surveys (floating point)")
    within = {0.01: 0, 0.0222: 0}
    so_both = 0
    for row in R.rows:
        cs = sorted((abs(c) for c, _ in coeffs(row['Zh']).values()), reverse=True)
        for t in within:
            within[t] += cs[2] >= cs[0] * (1 - t)
        so = second(row['Zh'])
        f = min(so, key=lambda S: so[S][0])
        so_both += (min(so, key=lambda S: so[S][1]) != f and min(so, key=lambda S: so[S][2]) != f)
    check("C1 UNTRANSPOSED's 28,320 lines: no three phase sets within 1% of the largest |c_S|, and the second-order "
          "rule predicts no line where the first-order rule fails both ways", within[0.01] == 0 and so_both == 0,
          "three sets within 2.22%%: %d lines; second-order double failures: %d" % (within[0.0222], so_both))
    with Pool(4) as p:
        res = p.map(random_job, range(1000, 1032))
    lines = sum(r[0] for r in res)
    hits = [h for r in res for h in r[1]]
    mx = max(hits, key=lambda h: min(h['ovE'], h['ovI'])) if hits else None
    same = [h for h in hits if h['ex'] == h['im']]
    check("C2 random four-wire lines with |b/a| <= 4 (every line solved exactly): the rule fails both ways on a few",
          bool(hits) and max(h['third'] for h in hits) < 0.05,
          "%d lines, %d double failures (%d with one set binding both ways, gaps <= %.4f%% and misses <= %.3f%% there), "
          "third set within %.2f%% of the largest |c_S| on each; "
          "misses up to %.2f%% (smaller) and %.2f%% (larger), largest smaller miss on a %s %s %s/%s line; "
          "second-order rule right on %d of %d directions" % (
              lines, len(hits), len(same), 100 * max([h['gap'] for h in same] or [0]),
              100 * max([max(h['ovE'], h['ovI']) for h in same] or [0]), 100 * max(h['third'] for h in hits),
              100 * max(min(h['ovE'], h['ovI']) for h in hits), 100 * max(max(h['ovE'], h['ovI']) for h in hits),
              mx['kind'], mx['metal'], mx['Ap'], mx['An'], sum(so_right(h) for h in hits), 2 * len(hits)))
    step = 0.025 if fine else 0.05
    jobs = [(m, Ap, fr, e, step) for m in ('Al', 'Cu') for Ap in (35, 50, 70, 95, 120, 150) for fr in (1.0, 0.5)
            for e in (False, True)]
    with Pool(4) as p:
        res = p.map(rack_job, jobs)
    lines, near = sum(r[0] for r in res), sum(r[1] for r in res)
    hits = [h for r in res for h in r[2]]
    same = [h for h in hits if h['ex'] == h['im']]
    check("C3 racks with gaps 0.15-0.60 m in %.3f m steps, every neutral position, 24 conductor pairs, both earthings"
          % step, bool(hits) and max(h['third'] for h in hits) < 0.05,
          "%d lines, %d with three sets within 5%% solved exactly, %d double failures (%d earthed at the source only, "
          "%d with one set binding both ways, gaps <= %.4f%% and misses <= %.3f%% there); third set within %.2f%%; "
          "misses up to %.2f%% (smaller) and %.2f%% (larger); second-order rule right on %d of %d directions" % (
              lines, near, len(hits), sum(not h['earthed'] for h in hits), len(same),
              100 * max([h['gap'] for h in same] or [0]), 100 * max([max(h['ovE'], h['ovI']) for h in same] or [0]),
              100 * max(h['third'] for h in hits), 100 * max(min(h['ovE'], h['ovI']) for h in hits),
              100 * max(max(h['ovE'], h['ovI']) for h in hits), sum(so_right(h) for h in hits), 2 * len(hits)))

    print("\n%d/%d checks passed in %.0f s" % (sum(RESULTS), len(RESULTS), time.time() - T0))
    return 0 if all(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
