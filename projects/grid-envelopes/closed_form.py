#!/usr/bin/env python3
"""CLOSED_FORM checker: the closed-form limit k / max_S |c_S| (3Bs / max_S |C_S| per phase in watts) is never above
the true export limit and never below the true import limit, with certified two-sided ratios.

Standard library only. Uses return_split.py (Theorem A', rational interval arithmetic) and first_order_window.py
(FIRST_ORDER_WINDOW's Proposition 2: third-order bounds D_S and the coefficients c_S, w_2) from the same folder.

Part A checks the exact identity of Lemma 1, the exact one-phase limit of Proposition 2, the one-phase second-order
coefficient and Theorem 3's bracket against the solved model (floating point). Part B certifies Theorems 3 and 4 on
showcase line-directions, Part C on a random sample of the grid. With --grid [checkpoint] [--shard i n] it certifies
them on all 56,640 untransposed line-directions of UNTRANSPOSED's grid, uniformly for every neutral bound B <= 1 V
and every source voltage from 220 to 240 V (resumable; --summary merges shard checkpoints). See CLOSED_FORM.md.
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
import first_order_window as FW  # noqa: E402

SETS, U = R.SETS, R.U
ru, rd = R.ru, R.rd
K1 = F(3, 220)                 # the largest k = 3B/s with B <= 1 V and s >= 220 V
RCAP = 1 - F(200, 220)         # Theorem A' location radius allowed at every s in [220, 240] (zcap is checked at 240)
T0 = time.time()
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print("%s %s%s" % ("PASS" if ok else "FAIL", name, (": " + detail) if detail else ""), flush=True)


def enclose_z(Zc, Zf, T_lo, T_hi, rho_u, rad0=F(1, 10 ** 12)):
    """As return_split.enclose_split, but returns the rational box X holding the unique acceptable root."""
    T = [R.I(T_lo[j], T_hi[j]) for j in range(3)]
    pts = [R.solve(Zf, [float(x) for x in T_lo]), R.solve(Zf, [float(x) for x in T_hi]),
           R.solve(Zf, [float(T_lo[j] + T_hi[j]) / 2 for j in range(3)])]
    spread = max(abs(pts[a][i] - pts[b][i]) for a in range(3) for b in range(3) for i in range(3))
    X = R.box_around(pts, F(spread) / 2 + rad0)
    for _ in range(12):
        Y = R.PhiI(X, Zc, T)
        if all(Y[i].within(X[i]) for i in range(3)):
            break
        H = [R.CI(Y[i].re.hull(X[i].re), Y[i].im.hull(X[i].im)) for i in range(3)]
        X = [R.CI(R.I(rd(h.re.lo - (h.re.hi - h.re.lo) / 10 - rad0), ru(h.re.hi + (h.re.hi - h.re.lo) / 10 + rad0)),
                  R.I(rd(h.im.lo - (h.im.hi - h.im.lo) / 10 - rad0), ru(h.im.hi + (h.im.hi - h.im.lo) / 10 + rad0)))
             for h in H]
    else:
        return None
    if not all((X[i] - R.UI[i]).abs2().hi < rho_u * rho_u for i in range(3)):
        return None
    return X


def piece_test(D, Zf, S, sgn, a0, b0, rho_u, test, maxdepth=26):
    """test(lo, hi) on interval enclosures of |w_S(lam)| / lam = |sum_{i in S} v_i / conj(z_i)| (Lemma 1) for every
    lam in [a0, b0], bisecting until every piece passes."""
    stack, pieces = [(a0, b0, 0)], 0
    while stack:
        a, b, dep = stack.pop()
        lo, hi = R.vertex(S, sgn, a), R.vertex(S, sgn, b)
        X = enclose_z(D.Zc, Zf, [min(lo[j], hi[j]) for j in range(3)], [max(lo[j], hi[j]) for j in range(3)], rho_u)
        if X is not None:
            acc = R.csum(D.v[i] * X[i].conj().inv() for i in S)
            if test(R.mod_lo(acc), R.mod_hi(acc)):
                pieces += 1
                continue
        if dep >= maxdepth:
            return False, pieces
        m = rd((a + b) / 2)
        stack += [(a, m, dep + 1), (m, b, dep + 1)]
    return True, pieces


def wl_float(Zf, S, sgn, lam):
    return abs(R.wval(Zf, [sgn * lam if i in S else 0 for i in range(3)])) / lam


def largest_ok(cond, hi):
    """Largest rational L in (0, hi] (up to a factor 0.999) with cond(L) true, cond being monotone; or 0."""
    if cond(hi):
        return hi
    lo_, hi_ = 0.0, float(hi)
    for _ in range(60):
        m = (lo_ + hi_) / 2
        lo_, hi_ = (m, hi_) if cond(F(m)) else (lo_, m)
    L = rd(F(lo_) * F(999, 1000))
    return L if L > 0 and cond(L) else F(0)


def cf_cert(RR, sgn, lam_fac=F(1003, 1000), rels=(F(2, 10 ** 4), F(2, 10 ** 3), F(2, 10 ** 2))):
    """Theorems 3 and 4 on one line-direction, exactly, for every k <= K1 and every s in [220, 240] V.
    Returns a dict: ok, sign (the one-sided statement holds), S (largest-|c_S| set), Lam, lam_a (end of the
    closed-form part), ratio bounds (lo, hi) on E* * W0 / k, piece counts and the reason for a failure."""
    D = R.Data(RR)
    Zf = R.as_float(D.R)
    coef = {S: FW.ray_coeffs(D, S, sgn) for S in SETS}          # sgn c_S and w_2,S (Proposition B(a))
    A2 = {S: coef[S][0].abs2() for S in SETS}                    # |c_S|^2
    Rw = {S: (coef[S][0].conj() * coef[S][1]).re for S in SETS}  # Re(conj(sgn c_S) w_2,S)
    W2 = {S: coef[S][1].abs2() for S in SETS}                    # |w_2,S|^2
    Sst = max(SETS, key=lambda S: A2[S].lo)
    out = dict(ok=False, sign=False, S=Sst, why=None)
    if not all(A2[Sst].lo > A2[T].hi for T in SETS if T != Sst):
        out['why'] = 'first-order tie'
        return out
    W0lo, W0hi = R.mod_lo(coef[Sst][0]), R.mod_hi(coef[Sst][0])
    if sgn > 0:
        Lam = F(math.ceil(R.ray_limit(Zf, Sst, sgn, float(K1), hi=0.06) * float(lam_fac) * 1e8), 10 ** 8)
    else:
        Lam = F(math.ceil(float(K1) / float(W0lo) * 1.003 * 1e8), 10 ** 8)
    out['Lam'] = Lam
    th = R.theorem_split(D, Lam, sgn, 240)
    if th is None or th['rmax'] > RCAP:
        out['why'] = "Theorem A'"
        return out
    d = ru(1 / (1 - th['r']))
    rho_u = th['rho_u']
    aZ = [[R.abs_upper(*D.R[i][j]) for j in range(3)] for i in range(3)]
    D3 = {S: FW.d3_bound(aZ, D.vhi, S, Lam, d) for S in SETS}
    if any(x is None for x in D3.values()):
        out['why'] = 'D3'
        return out
    out.update(n=th['n'], r=th['r'], D3=D3)
    Ds, Dmax = D3[Sst], max(D3.values())
    pieces = 0
    Lh = rd(Lam / 2)
    if sgn > 0:
        # Theorem 4(a) on (0, lam_a]: closed-form conditions, monotone in L
        def cond(L):
            ok = -Rw[Sst].hi > L * (W2[Sst].hi / 4 + W0hi * Ds / 3) and W0lo >= L * L * Dmax / 6
            for T in SETS:
                if ok and T != Sst:
                    ok = (A2[Sst].lo - A2[T].hi
                          >= L * max(F(0), Rw[T].hi) + L * L * (W2[T].hi / 4 + W0hi * D3[T] / 3))
            return ok
        lam_a = largest_ok(cond, Lam)
        sign = lam_a > 0
        if sign and lam_a < Lam:      # Theorem 4(a) on [lam_a, Lam]: enclosures via Lemma 1
            for S in SETS:
                good, p = piece_test(D, Zf, S, sgn, lam_a, Lam, rho_u, lambda lo, hi: hi <= W0lo)
                pieces += p
                sign = sign and good
        # Theorem 3: m <= Phi-_{S*} (closed form on (0, Lm]) and <= |w_{S*}| / lam (enclosures on [Lm, Lam])
        Lm = min(lam_a, Lh) if lam_a > 0 else Lh
        m_cf = R.sqrt_dn(A2[Sst].lo + Lm * min(F(0), Rw[Sst].lo)) - Lm * Lm * Ds / 6
        fmin = min(wl_float(Zf, Sst, sgn, float(Lm) + (float(Lam) - float(Lm)) * i / 40) for i in range(41))
        m = None
        for rel in rels:
            mt = rd(F(fmin) * (1 - rel))
            good, p = piece_test(D, Zf, Sst, sgn, Lm, Lam, rho_u, lambda lo, hi, mt=mt: lo >= mt)
            pieces += p
            if good:
                m = min(m_cf, mt)
                break
        valid = m is not None and m > 0 and K1 < Lam * m
        lo_r, hi_r = (F(1) if sign else None), (ru(W0hi / m) if valid else None)
    else:
        # Theorem 4(b) on (0, lam_a]: closed form; on [lam_a, Lam]: enclosures
        def cond(L):
            return Rw[Sst].lo > L * max(F(0), W0hi * Ds / 3 - W2[Sst].lo / 4) + L ** 3 * Ds * Ds / 36
        lam_a = largest_ok(cond, Lam)
        sign = lam_a > 0
        if sign and lam_a < Lam:
            good, p = piece_test(D, Zf, Sst, sgn, lam_a, Lam, rho_u, lambda lo, hi: lo >= W0hi)
            pieces += p
            sign = good
        # Theorem 3: M >= Phi+_S for every S on (0, K1/M]: closed form on (0, K1/(2M)], enclosures beyond
        def Mcf(S, L):
            return R.sqrt_up(A2[S].hi + L * max(F(0), Rw[S].hi) + L * L * W2[S].hi / 4) + L * L * D3[S] / 6
        Ef = min(R.ray_limit(Zf, S, sgn, float(K1), hi=0.06) for S in SETS)
        M = None
        for rel in rels:
            Mt = ru(F(float(K1) / Ef) * (1 + rel))
            LM = ru(K1 / Mt)
            LM2 = rd(LM / 2)
            good = LM <= Lam and all(Mcf(S, LM2) <= Mt for S in SETS)
            for S in SETS:
                if good and Mcf(S, LM) > Mt:
                    g, p = piece_test(D, Zf, S, sgn, LM2, LM, rho_u, lambda lo, hi, Mt=Mt: hi <= Mt)
                    pieces += p
                    good = g
            if good:
                M = Mt
                break
        valid = sign and M is not None and K1 < Lam * W0lo
        lo_r, hi_r = (rd(W0lo / M) if M is not None else None), (F(1) if sign else None)
    ok = bool(sign and valid)
    out.update(sign=sign, valid=valid, lo=lo_r, hi=hi_r, ok=ok, lam_a=lam_a, pieces=pieces,
               why=None if ok else ('sign' if not sign else 'range'))
    return out


def grid_line(idx):
    Rm = R.rational_matrix(R.rows[idx]['Zh'])
    out = {}
    for sgn in (1, -1):
        c = cf_cert(Rm, sgn)
        out[sgn] = {k: c.get(k) for k in ('ok', 'sign', 'valid', 'S', 'lo', 'hi', 'n', 'Lam', 'lam_a', 'pieces', 'why')}
    return out


# ---------------------------------------------------------------- floating helpers
def cvec(Zh):
    v = [sum(Zh[i][j] * U[i] for i in range(3)) for j in range(3)]
    return [U[j] * v[j] for j in range(3)]


def W0f(Zh):
    c = cvec(Zh)
    return max(abs(sum(c[j] for j in S)) for S in SETS)


def Estar(Zh, sgn, k):
    return min(R.ray_limit(Zh, S, sgn, k, hi=0.06) for S in SETS)


def describe(idx):
    return FW.describe(idx)


def qtl(xs, ps):
    xs = sorted(xs)
    return [xs[min(len(xs) - 1, int(p * (len(xs) - 1)))] for p in ps]


def name(S):
    return R.name(S)


def parts():
    rng = random.Random(20261217)
    print("Part A: Lemma 1, Proposition 2, the one-phase coefficient and Theorem 3 against the solved model "
          "(floating point)")
    worst = 0.0
    for idx in rng.sample(range(len(R.rows)), 30):
        Zh = R.rows[idx]['Zh']
        c = cvec(Zh)
        for sgn in (1, -1):
            for S in SETS:
                for lam in (0.003, 0.008, 0.013):
                    tau = [sgn * lam if i in S else 0 for i in range(3)]
                    z = R.solve(Zh, tau)
                    w = R.wval(Zh, tau)
                    rhs = sgn * lam * sum(c[i] * (U[i] / z[i]).conjugate() for i in S)
                    worst = max(worst, abs(w - rhs) / abs(w))
    check("A1 Lemma 1: w_S = sgn lam sum_{i in S} c_i conj(u_i / z_i) along all seven rays of 30 random lines, both "
          "directions, at 3 points", worst < 1e-9, "largest relative difference %.1e" % worst)
    worst = 0.0
    for idx in rng.sample(range(len(R.rows)), 40):
        Zh = R.rows[idx]['Zh']
        c = cvec(Zh)
        for i in range(3):
            for sgn in (1, -1):
                for k in (0.002, 3 / 240, 3 / 220, 0.025):
                    eps = k / abs(c[i])
                    pred = eps * (math.sqrt(1 - (eps * Zh[i][i].imag) ** 2) + sgn * eps * Zh[i][i].real)
                    e = R.ray_limit(Zh, (i,), sgn, k, hi=2 * eps)
                    worst = max(worst, abs(e - pred) / pred)
    check("A2 Proposition 2: the one-phase vertex-ray limit is eps (sqrt(1 - eps^2 X_ii^2) + sgn eps R_ii), "
          "eps = k / |c_i|, on 40 random lines, all phases, both directions, 4 values of k up to 0.025",
          worst < 1e-9, "largest relative difference %.1e" % worst)
    worst = 0.0
    for idx in rng.sample(range(len(R.rows)), 40):
        Rm = R.rational_matrix(R.rows[idx]['Zh'])
        D = R.Data(Rm)
        for i in range(3):
            cS, w2 = FW.ray_coeffs(D, (i,), 1)
            g = -(FW.cfloat(cS).conjugate() * FW.cfloat(w2)).real
            pred = 2 * abs(FW.cfloat(cS)) ** 2 * R.as_float(Rm)[i][i].real
            worst = max(worst, abs(g - pred) / abs(pred))
    check("A3 one-phase sets: -Re(conj(c_i) w_2) = 2 |c_i|^2 Re(Zhat_ii) on 40 random lines", worst < 1e-12,
          "largest relative difference %.1e" % worst)
    bad, tot, nok = 0, 0, 0
    for idx in rng.sample(range(len(R.rows)), 12):
        Rm = R.rational_matrix(R.rows[idx]['Zh'])
        Zr = R.as_float(Rm)
        W = W0f(Zr)
        for sgn in (1, -1):
            c = cf_cert(Rm, sgn)
            if not c['ok']:
                nok += 1
                continue
            for B in (0.05, 0.3, 0.6, 1.0):
                for s in (220, 230, 240):
                    k = 3 * B / s
                    rat = Estar(Zr, sgn, k) * W / k
                    tot += 1
                    if not (float(c['lo']) - 1e-9 <= rat <= float(c['hi']) + 1e-9):
                        bad += 1
    check("A4 Theorems 3 and 4: the solved E* * W0 / k lies in the certified bracket at 4 bounds and 3 voltages on 12 "
          "random lines, both directions", bad == 0 and nok == 0,
          "%d of %d inside; %d line-directions not certified" % (tot - bad, tot, nok))

    print("Part B: showcase line-directions (rational interval arithmetic, every B <= 1 V and 220-240 V)")
    shows = [("B1", 27426, 1, "the smallest margin for exports"), ("B2", 2800, 1, "the largest export error"),
             ("B3", 27466, -1, "the smallest margin for imports"), ("B4", 4920, -1, "the largest import error")]
    for lab, idx, sgn, why in shows:
        Zh = R.rows[idx]['Zh']
        c = cf_cert(R.rational_matrix(Zh), sgn)
        W = W0f(Zh)
        fl = Estar(Zh, sgn, 3 / 220) * W / (3 / 220)
        dirn = "exports" if sgn > 0 else "imports"
        if sgn > 0:
            txt = ("the closed form is at most the export limit for every B <= 1 V, and the limit is at most %.4f "
                   "times it (solved at 1 V and 220 V: %.4f)" % (float(c['hi']), fl)) if c['ok'] else c['why']
        else:
            txt = ("the closed form is at least the import limit for every B <= 1 V, and the limit is at least %.4f "
                   "times it (solved at 1 V and 220 V: %.4f)" % (float(c['lo']), fl)) if c['ok'] else c['why']
        check("%s %s, %s (%s); %s first-order" % (lab, describe(idx), dirn, why, name(c['S'])),
              c['ok'], txt)

    print("Part C: 200 random grid lines (exact)")
    t = time.time()
    res = {idx: grid_line(idx) for idx in rng.sample(range(len(R.rows)), 200)}
    nok = sum(o[s]['ok'] for o in res.values() for s in (1, -1))
    his = [float(o[1]['hi']) for o in res.values() if o[1]['ok']]
    los = [float(o[-1]['lo']) for o in res.values() if o[-1]['ok']]
    check("C1 Theorems 3 and 4 certified on random line-directions", nok == 400,
          "%d of 400; export ratio at most %.4f, import ratio at least %.4f; %.0f s"
          % (nok, max(his), min(los), time.time() - t))
    print("%d/%d checks pass, %.0f s" % (sum(RESULTS), len(RESULTS), time.time() - T0))
    sys.exit(0 if all(RESULTS) else 1)


def summarise(res, idxs):
    idxs = list(idxs)
    nd = 2 * len(idxs)
    ok = {s: [i for i in idxs if res[i][s]['ok']] for s in (1, -1)}
    nok = len(ok[1]) + len(ok[-1])
    why = {}
    for i in idxs:
        for s in (1, -1):
            if not res[i][s]['ok']:
                why[res[i][s]['why']] = why.get(res[i][s]['why'], 0) + 1
    his = [(float(res[i][1]['hi']), i) for i in ok[1]]
    los = [(float(res[i][-1]['lo']), i) for i in ok[-1]]
    hq = qtl([h for h, _ in his], (0.5, 0.9, 0.99))
    lq = qtl([x for x, _ in los], (0.5, 0.1, 0.01))
    check("G1 all %d lines: the closed form is certified below the export limit and above the import limit, for "
          "every B <= 1 V and 220-240 V" % len(idxs), nok == nd,
          "%d of %d line-directions (%s); export limit at most %.4f times it (line %d; quantiles 50/90/99%%: %s), "
          "import limit at least %.4f times it (line %d; quantiles 50/10/1%%: %s)"
          % (nok, nd, why or "no failures", max(his)[0], max(his)[1], ", ".join("%.4f" % x for x in hq),
             min(los)[0], min(los)[1], ", ".join("%.4f" % x for x in lq)))
    ns = {}
    for i in idxs:
        for s in (1, -1):
            ns[res[i][s]['n']] = ns.get(res[i][s]['n'], 0) + 1
    print("     Theorem A' partitions:", sorted(ns.items(), key=lambda x: (x[0] is None, x[0] or 0)))
    kinds = {}
    for i in idxs:
        r = R.rows[i]
        key = (r['kind'], r['earthed'])
        kk = kinds.setdefault(key, [0, 0.0, 9.0])
        kk[0] += 1
        if res[i][1]['ok']:
            kk[1] = max(kk[1], float(res[i][1]['hi']))
        if res[i][-1]['ok']:
            kk[2] = min(kk[2], float(res[i][-1]['lo']))
    for key in sorted(kinds):
        print("     %-7s earthed=%-5s lines %5d  export ratio <= %.4f  import ratio >= %.4f" % (key + tuple(kinds[key])))


def survey_line(idx):
    """Floating point: E* W0 / k at B = 1 V and 220, 230, 240 V, both directions, and the second-order estimate."""
    Zh = R.rows[idx]['Zh']
    v = [sum(Zh[i][j] * U[i] for i in range(3)) for j in range(3)]
    c = [U[j] * v[j] for j in range(3)]
    co = {}
    for S in SETS:
        y = [sum(Zh[l][m] * U[m] for m in S) for l in range(3)]
        co[S] = (sum(c[j] for j in S), -2 * sum(v[l] * U[l] ** 2 * y[l].conjugate() for l in S))
    W = max(abs(co[S][0]) for S in SETS)
    out = {'g': {S: -(co[S][0].conjugate() * co[S][1]).real for S in SETS}, 'rel': {S: abs(co[S][0]) / W for S in SETS}}
    for s in (220, 230, 240):
        k = 3 / s
        for sgn in (1, -1):
            est = min((k / abs(co[S][0])) * (1 + sgn * k * out['g'][S] / (2 * abs(co[S][0]) ** 3)) for S in SETS
                      if abs(co[S][0]) > 0 and 1 + sgn * k * out['g'][S] / (2 * abs(co[S][0]) ** 3) > 0)
            E = Estar(Zh, sgn, k)
            out[(s, sgn)] = (E * W / k, est / E)
    return idx, out


def survey(nproc):
    """Floating-point survey of the whole grid (Section 5 of CLOSED_FORM.md)."""
    import multiprocessing
    with multiprocessing.Pool(nproc) as pool:
        res = dict(pool.map(survey_line, range(len(R.rows)), chunksize=50))
    for s in (220, 230, 240):
        for sgn in (1, -1):
            r = sorted((res[i][(s, sgn)][0], i) for i in res)
            e2 = [res[i][(s, sgn)][1] - 1 for i in res]
            print("%d V %s: E* W0 / k from %.5f (line %d) to %.5f (line %d); second-order estimate / E* - 1 from "
                  "%.5f to %.5f" % (s, "exports" if sgn > 0 else "imports", r[0][0], r[0][1], r[-1][0], r[-1][1],
                                    min(e2), max(e2)))
    bad = [(i, S) for i in res for S in SETS if res[i]['g'][S] <= 0]
    print("sets with g_S <= 0: %d, largest |c_S| / W0 among them %.4f" % (len(bad), max(res[i]['rel'][S] for i, S in bad)))
    kinds = {}
    for i in res:
        key = (R.rows[i]['kind'], R.rows[i]['earthed'])
        kk = kinds.setdefault(key, [0, 9.0, 0.0, 9.0, 0.0])
        kk[0] += 1
        kk[1] = min(kk[1], res[i][(230, 1)][0])
        kk[2] = max(kk[2], res[i][(230, 1)][0])
        kk[3] = min(kk[3], res[i][(230, -1)][0])
        kk[4] = max(kk[4], res[i][(230, -1)][0])
    for key in sorted(kinds):
        print("  %-7s earthed=%-5s lines %5d  230 V exports %.4f-%.4f  imports %.4f-%.4f" % (key + tuple(kinds[key])))


def main():
    if "--survey" in sys.argv:
        j = sys.argv.index("--survey")
        survey(int(sys.argv[j + 1]) if len(sys.argv) > j + 1 else 1)
        return
    if "--summary" in sys.argv:
        res = {}
        for p in sys.argv[sys.argv.index("--summary") + 1:]:
            res.update(pickle.load(open(p, 'rb')))
        summarise(res, sorted(res))
        print("%d/%d checks pass, %.0f s" % (sum(RESULTS), len(RESULTS), time.time() - T0))
        sys.exit(0 if all(RESULTS) else 1)
    if "--grid" in sys.argv:
        k = sys.argv.index("--grid")
        ck = sys.argv[k + 1] if len(sys.argv) > k + 1 and not sys.argv[k + 1].startswith("--") else "closed_form_grid.pkl"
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
            summarise(res, range(len(R.rows)))
        print("%d/%d checks pass, %.0f s" % (sum(RESULTS), len(RESULTS), time.time() - T0))
        sys.exit(0 if all(RESULTS) else 1)
    parts()


if __name__ == "__main__":
    main()
