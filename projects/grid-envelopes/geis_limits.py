#!/usr/bin/env python3
"""GEIS_LIMITS checker: certified per-phase export and import limits of the measured NAYY-J 4x150 cable
of Geis-Schroer et al. (GEIS_SCHROER.md section 9), against the paper's calculated parameters and the
project's Carson cable.

Standard library only, single process, about 20 s of processor time (about 70 s on a busy machine). Imports, unmodified and from this folder:
geis_schroer.py (transcribed data), return_split.py (Theorem A' and rational interval arithmetic),
binding_sets.py (Lemma 1), first_order_window.py (Theorem 3) and closed_form.py (Theorems 3 and 4).

"Certified" = rational interval arithmetic on the matrix in hat units rounded to six decimals.
The conversion to kW km, the error-bar sweep and the direct power flow are floating point.
The model has no fixed line length: P * length is what the limits determine (kW km per phase).
"""
import cmath
import contextlib
import io
import itertools
import math
import os
import random
import sys
import time
from fractions import Fraction as F

T0 = time.time()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):     # geis_schroer runs its own checks on import
    import geis_schroer as G
import return_split as R  # noqa: E402
import binding_sets as BS  # noqa: E402
import first_order_window as FW  # noqa: E402
import closed_form as CF  # noqa: E402

assert all(G.RESULTS), "geis_schroer.py checks must pass"
SETS, U, ru, rd = R.SETS, R.U, R.ru, R.rd
VOLTS = (220, 230, 240)
DIRS = ((1, "export"), (-1, "import"))
EXAMPLE_KM = 0.3                                    # the 300 m example segment of UNTRANSPOSED
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print("%s %s%s" % ("PASS" if ok else "FAIL", name, (": " + detail) if detail else ""), flush=True)


# ---------------------------------------------------------------- matrices
SEQ = {"a-b-c": (0, 1, 2), "c-b-a": (2, 1, 0)}      # order[p] = core that carries source phase p+1


def permuted(Zp, order):
    return [[Zp[order[i]][order[j]] for j in range(3)] for i in range(3)]


def measured4(r=None, l=None, m=None):
    return G.z_measured(r or G.A_R[50], l or G.A_L[50], m or G.A_M[50], G.W50)


def loop(Z4):
    return G.loop_matrix(Z4, [3])


Z4M = measured4()
CABLES = {
    "measured": Z4M,
    "calculated, low": G.z_table(G.T["NAYY-J 4x150 SE"], 0),
    "calculated, high": G.z_table(G.T["NAYY-J 4x150 SE"], 1),
    "Carson 1 mm": G.carson_cable(150, 150, .001),
    "Carson 2 mm": G.carson_cable(150, 150, .002),
}


def corename(S, order):
    return "+".join("abc"[order[i]] for i in S)


def kwkm(t, a, s):
    """Hat units to kW km per phase: P * length = t s^2 / |a_eq| (ohm/km)."""
    return float(t) * s * s / abs(a) / 1000


# ---------------------------------------------------------------- Theorem A of UNTRANSPOSED_CORNERS
# loc_radius and theorem_a_exact are copied from untransposed_corners.py, which has no main guard and
# would run its whole survey on import. Only the module prefix R. was added.
def loc_radius(q, A, M):
    """Smallest r with q A + M q r/(1 - r) <= r (the smaller root of r^2 - (1 + qA - Mq) r + qA = 0)."""
    b = 1 + q * A - M * q
    disc = b * b - 4 * q * A
    return (b - math.sqrt(disc)) / 2 if disc >= 0 else 1.0


def theorem_a_exact(Rm, q):
    Zc = R.as_ci(Rm)
    aZ = [[R.abs_upper(*Rm[i][j]) for j in range(3)] for i in range(3)]
    M = max(sum(row) for row in aZ)
    v = [R.csum(R.UI[i] * Zc[i][j] for i in range(3)) for j in range(3)]
    vhi, vlo = [R.mod_hi(x) for x in v], [R.mod_lo(x) for x in v]
    c = [R.UI[j] * v[j] for j in range(3)]
    A = max(R.mod_hi(R.csum(Zc[i][j] * R.UI[j] for j in range(3) if sg[j]))
            for i in range(3) for sg in itertools.product((0, 1), repeat=3) if any(sg))
    W0 = max(R.mod_hi(R.csum(c[j] for j in S)) for S in SETS)
    r = ru(F(loc_radius(float(q), float(A), float(M))) * (1 + F(1, 10 ** 6)))
    ok = r <= F(1, 12) and q * A + M * q * r / (1 - r) <= r
    rho = max(r, F(6, 5) * M * q)
    ok = ok and rho < 1 and M * q / (1 - rho) ** 2 < 1
    d = ru(1 / (1 - r))
    inv1r = rd(1 / (1 + r))
    den = rd(1 - ru(M * q * d * d))
    ok = ok and den > 0
    Wb = ru(q * W0 + q * r * d * sum(vhi))
    worst = None
    for j in range(3):
        mu = ru(max(aZ[i][j] for i in range(3)) * d / den)
        mh = [ru(aZ[i][j] * d + q * d * d * M * mu) for i in range(3)]
        ell = rd(vlo[j] * inv1r - ru(q * d * d * sum(vhi[i] * mh[i] for i in range(3))))
        base = [ru((2 * d * d * mh[j] if i == j else 0) + 2 * q * d ** 3 * mh[i] ** 2) for i in range(3)]
        eta = ru(max(base) / den)
        Uj = ru(sum(vhi[i] * (base[i] + q * d * d * M * eta) for i in range(3)))
        marg = ell * ell - Wb * Uj if ell > 0 else F(-1)
        worst = marg if worst is None else min(worst, marg)
    return bool(ok and worst > 0), r, worst


# ---------------------------------------------------------------- certificates for one matrix
def certify(Zp, sgn, s):
    """Certified bracket and binding set for Zp and its transposed equivalent, in kW km, with the ratio."""
    Zh, _, a, _ = R.normalise(Zp)
    Rm = R.rational_matrix(Zh)
    Rt = R.transposed_rational(Rm)[0]
    u, t = BS.bind_cert(Rm, sgn, s), BS.bind_cert(Rt, sgn, s, sym=True)
    ok = u['ok'] and t['ok']
    o = dict(ok=ok, S=u['Sb'], St=t['Sb'], a=a, Rm=Rm, Rt=Rt, u=u, t=t)
    if ok:
        o.update(lo=kwkm(u['lo'], a, s), up=kwkm(u['up'], a, s), tlo=kwkm(t['lo'], a, s), tup=kwkm(t['up'], a, s),
                 rlo=float(t['lo'] / u['up']), rup=float(t['up'] / u['lo']))   # transposed / untransposed
    return o


def main():
    print("Part A: the matrix")
    Zm = loop(Z4M)
    for i in range(3):
        print("   Z'[%s] = %s ohm/km" % ("abc"[i], "  ".join("%.5f%+.5fj" % (z.real, z.imag) for z in Zm[i])))
    # all six assignments: only the rotation sense matters
    k = 3 / 230
    lim = {}
    for order in itertools.permutations(range(3)):
        Zh = R.normalise(permuted(Zm, order))[0]
        for sgn, _ in DIRS:
            L = {corename(S, order) if len(S) == 1 else "".join(sorted(corename(S, order))): R.ray_limit(Zh, S, sgn, k)
                 for S in SETS}
            lim[(order, sgn)] = (min(L.values()), min(L, key=L.get))
    even, odd = [(0, 1, 2), (1, 2, 0), (2, 0, 1)], [(2, 1, 0), (1, 0, 2), (0, 2, 1)]
    spread = max(abs(lim[(o, sg)][0] / lim[(cl[0], sg)][0] - 1) for cl in (even, odd) for o in cl for sg in (1, -1))
    same = all(lim[(o, sg)][1] == lim[(cl[0], sg)][1] for cl in (even, odd) for o in cl for sg in (1, -1))
    check("A1 the six core-to-phase assignments give two cases, the two rotation senses", spread < 1e-9 and same,
          "largest relative spread within a class %.1e" % spread)

    print("\nPart B: certified limits, B = 1 V")
    tab = {}
    okA = okAp = okB = True
    worstA = worstAp = 9.0
    for cab, Z4 in CABLES.items():
        for seq, order in SEQ.items():
            Zp = permuted(loop(Z4), order)
            for s in VOLTS:
                for sgn, dn in DIRS:
                    c = tab[(cab, seq, s, sgn)] = certify(Zp, sgn, s)
                    okB &= c['ok']
                    if not c['ok']:
                        print("   NOT CERTIFIED", cab, seq, s, dn)
                        continue
                    for M_, x in ((c['Rm'], c['u']), (c['Rt'], c['t'])):
                        q = x['up']
                        h, r, w = theorem_a_exact(M_, q)
                        okA &= h
                        worstA = min(worstA, float(w))
                        th = R.theorem_split(R.Data(M_), q, sgn, s)
                        okAp &= th is not None and th['n'] == 1
                        worstAp = min(worstAp, float(th['worst'])) if th else -1
                    print("   %-16s %s %d V %s: [%s, %s] kW km, core %s alone (phase set %s); transposed [%s, %s], %d-phase class;"
                          " transposed/actual [%s, %s]" % (cab, seq, s, dn, R.dn(c['lo'], 4), R.up(c['up'], 4), corename(c['S'], order),
                          "+".join(str(i + 1) for i in c['S']), R.dn(c['tlo'], 4), R.up(c['tup'], 4), len(c['St']), R.dn(c['rlo'], 4), R.up(c['rup'], 4)))
    check("B1 Theorem A (UNTRANSPOSED_CORNERS) holds for every matrix, its transposed equivalent, voltage and direction", okA,
          "smallest convexity margin %.3f" % worstA)
    check("B2 Theorem A' (RETURN_SPLIT) holds for the same cases with one box", okAp, "smallest convexity margin %.3f" % worstAp)
    check("B3 every limit is bracketed and its binding set certified (BINDING_SETS Lemma 1)", okB)
    check("B4 on every cable one core binds alone in both directions, the one that leads the core opposite the neutral",
          all(c['S'] == (0,) for c in tab.values()))
    check("B5 the transposed equivalents bind one export and two imports", all(len(c['St']) == (1 if key[3] == 1 else 2) for key, c in tab.items()))

    m = {(q, g): tab[("measured", q, 230, g)] for q in SEQ for g in (1, -1)}
    check("B6 headline at 230 V, both rotation senses: export 2.615-2.617 and import 2.504-2.506 kW km per phase; the transposed model "
          "gives 3.000-3.001 and 2.823-2.824, that is 14.6-14.8% and 12.7-12.8% too much",
          all(2.615 < m[(q, 1)]['lo'] and m[(q, 1)]['up'] < 2.617 and 2.504 < m[(q, -1)]['lo'] and m[(q, -1)]['up'] < 2.506
              and 3.000 < m[(q, 1)]['tlo'] and m[(q, 1)]['tup'] < 3.001 and 2.823 < m[(q, -1)]['tlo'] and m[(q, -1)]['tup'] < 2.824
              and 1.146 < m[(q, 1)]['rlo'] and m[(q, 1)]['rup'] < 1.148 and 1.127 <= round(m[(q, -1)]['rlo'], 4) and m[(q, -1)]['rup'] < 1.128 for q in SEQ))

    print("\nPart C: first-order window and closed form")
    okW = okC = True
    b0 = {}
    for cab, Z4 in CABLES.items():
        for seq, order in SEQ.items():
            Zp = permuted(loop(Z4), order)
            Zh, _, a, _ = R.normalise(Zp)
            Rm = R.rational_matrix(Zh)
            C = max(R.cS_float(R.as_float(Rm)).values())
            cs = sorted(R.cS_float(R.as_float(Rm)).items(), key=lambda x: -x[1])
            print("   %-16s %s |a| = %.5f; |c_S|: %s" % (cab, seq, abs(a), ", ".join("%s %.4f" % (corename(S, order), v) for S, v in cs)))
            for sgn, dn in DIRS:
                for s in VOLTS:
                    w = FW.window_cert(Rm, sgn, s)
                    c = tab[(cab, seq, s, sgn)]
                    okW &= w['ok'] and w['S'] == c['S']
                    b0[(cab, seq, s, sgn)] = float(w['B0'] or 0)
                cf = CF.cf_cert(Rm, sgn)
                okC &= cf['ok']
                c = tab[(cab, seq, 230, sgn)]
                pcf = 3 * 230 / (C * abs(a)) / 1000
                print("      %s: window B0 = %s V at 220/230/240 V; closed form %.4f kW km at 230 V, limit/closed form = %.4f, certified range %s"
                      % (dn, "/".join("%.3f" % b0[(cab, seq, s, sgn)] for s in VOLTS), pcf, (c['lo'] + c['up']) / 2 / pcf,
                         "[%s, %s]" % (R.dn(float(cf['lo']), 4), R.up(float(cf['hi']), 4)) if cf['ok'] else "FAILED: %s" % cf['why']))
    check("C1 the first-order window is certified everywhere, for the set that binds at 1 V", okW, "smallest B0 %.4f V" % min(b0.values()))
    check("C2 measured cable: the window covers B = 1 V, so the largest-|c_S| rule is exact there",
          min(v for key, v in b0.items() if key[0] == "measured") > 1,
          "smallest B0 %.4f V" % min(v for key, v in b0.items() if key[0] == "measured"))
    check("C3 the closed form is a certified lower bound for exports and upper bound for imports, 220-240 V, B <= 1 V", okC)

    print("\nPart D: independent checks at the limit (volts, four explicit conductors, Newton)")
    direct_checks(tab)

    print("\nPart E: error bars (floating point sweep, 230 V)")
    error_bars(tab)

    print("\nPart F: unreported mutual resistance (certified limits, 230 V)")
    mutual_resistance()

    print("\n%d/%d checks passed in %.0f s" % (sum(RESULTS), len(RESULTS), time.time() - T0))
    sys.exit(0 if all(RESULTS) else 1)


# ---------------------------------------------------------------- Part D
def powerflow4(Z4, order, P, s, km):
    """Phase-to-neutral voltages (V) with powers P (W, export positive) at the end of a four-wire segment.
    Newton on the six real unknowns; the neutral conductor's voltage is explicit."""
    idx = list(order) + [3]
    Z = [[Z4[i][j] * km for j in idx] for i in idx]
    V = [s * u for u in U]

    def ends(V):
        I = [P[i] / V[i].conjugate() for i in range(3)]
        I.append(-sum(I))
        E = [(s * U[i] if i < 3 else 0) + sum(Z[i][j] * I[j] for j in range(4)) for i in range(4)]
        return [V[i] - (E[i] - E[3]) for i in range(3)]

    for _ in range(30):
        f = ends(V)
        if max(map(abs, f)) < 1e-11:
            break
        J = [[0.0] * 6 for _ in range(6)]
        for c in range(6):                          # Jacobian by central differences
            h = 1e-3 * (1 if c < 3 else 1j)
            Vp, Vm = list(V), list(V)
            Vp[c % 3] += h
            Vm[c % 3] -= h
            d = [(x - y) / 2e-3 for x, y in zip(ends(Vp), ends(Vm))]
            for r in range(3):
                J[r][c], J[r + 3][c] = d[r].real, d[r].imag
        dx = G.solve_lin(J, [-x.real for x in f] + [-x.imag for x in f])
        V = [V[i] + complex(dx[i], dx[i + 3]) for i in range(3)]
    assert max(map(abs, ends(V))) < 1e-9
    return V


def v2(V):
    w = cmath.exp(2j * math.pi / 3)
    return abs(V[0] + w * w * V[1] + w * V[2]) / 3


def direct_checks(tab):
    rng = random.Random(24)
    ok, okp, okin, okb = True, True, True, True
    for seq, order in SEQ.items():
        Zp = permuted(loop(Z4M), order)
        for s in VOLTS:
            for sgn, dn in DIRS:
                c = tab[("measured", seq, s, sgn)]
                P = lambda e, S: [sgn * e / EXAMPLE_KM * 1000 * (i in S) for i in range(3)]
                Vat = powerflow4(Z4M, order, P(c['lo'], c['S']), s, EXAMPLE_KM)
                at, above = v2(Vat), v2(powerflow4(Z4M, order, P(c['lo'] * 1.001, c['S']), s, EXAMPLE_KM))
                oth = max(v2(powerflow4(Z4M, order, P(c['up'], S), s, EXAMPLE_KM)) for S in SETS if S != c['S'])
                ok &= .9999 < at <= 1 < above and oth < 1
                # CLOSED_FORM Proposition 2: exact one-phase limit
                i = c['S'][0]
                Ci = sum(U[m] * Zp[m][i] for m in range(3))
                e = 3 / (s * abs(Ci))
                p2 = 3 * s / abs(Ci) * (math.sqrt(1 - (e * Zp[i][i].imag) ** 2) + sgn * e * Zp[i][i].real) / 1000
                okp &= c['lo'] * (1 - 1e-6) <= p2 <= c['up'] * (1 + 1e-6)
                top = 0
                for _ in range(150):
                    V = powerflow4(Z4M, order, [sgn * c['lo'] / EXAMPLE_KM * 1000 * rng.random() ** .3 for _ in range(3)], s, EXAMPLE_KM)
                    top = max(top, v2(V))
                    okb &= all(200 <= abs(x) <= 260 for x in V)
                okin &= top <= 1
                print("   measured %s %d V %s, %.0f m: %.3f kW per phase; N = %.6f V at the limit, %.6f V at 1.001 times it; worst other set %.4f V;"
                      " exact one-phase formula %.4f kW km; customer voltage %.1f V" % (seq, s, dn, 1000 * EXAMPLE_KM, c['lo'] / EXAMPLE_KM, at, above, oth, p2, abs(Vat[i])))
    check("D1 the direct four-wire power flow meets 1 V at the certified limit, exceeds it 0.1% above, and no other phase set reaches it", ok)
    check("D2 the exact one-phase formula (CLOSED_FORM Proposition 2) lies in every certified bracket", okp)
    check("D3 1,800 random operating points inside the limit boxes stay at or below 1 V and inside 200-260 V", okin and okb)


# ---------------------------------------------------------------- Part E
def fast_limits(Zp, s, k):
    """Smallest vertex-ray limit (kW km) for each direction, over the one- and two-phase sets, by joint fixed-point
    iteration of the operating point and the limit. Floating point."""
    v = [sum(U[i] * Zp[i][j] for i in range(3)) for j in range(3)]
    c = [U[j] * v[j] for j in range(3)]
    cs = {S: abs(sum(c[j] for j in S)) for S in SETS}
    top = max(cs.values())
    out = {}
    for sgn in (1, -1):
        best = None
        for S in SETS:
            if cs[S] < .85 * top:       # its limit is at least 15% higher at first order, against corrections of at most a few percent
                continue
            lam = sgn * k / cs[S]
            z = {i: U[i] for i in S}
            for _ in range(60):
                p = {i: 1 / z[i].conjugate() for i in S}
                new = sgn * k / abs(sum(v[i] * p[i] for i in S))
                zn = {i: U[i] + new * sum(Zp[i][j] * p[j] for j in S) for i in S}
                done = abs(new / lam - 1) < 1e-10 and max(abs(zn[i] - z[i]) for i in S) < 1e-11
                lam, z = new, zn
                if done:
                    break
            if best is None or abs(lam) < best[0]:
                best = (abs(lam), S)
        out[sgn] = (best[0] * s * s / 1000, best[1])
    return out


def error_bars(tab):
    s, k = 230, 3 / 230
    names = [("R", x) for x in "abcn"] + [("L", x) for x in "abcn"] + [("M", x) for x in ("ab", "bc", "an", "cn", "ac", "bn")]
    data = {"R": G.A_R[50], "L": G.A_L[50], "M": G.A_M[50]}

    def matrix(x):
        d = {"R": {}, "L": {}, "M": {}}
        for (q, n), e in zip(names, x):
            d[q][n] = data[q][n] + e * G.A_ERR[q]
        return loop(measured4(d["R"], d["L"], d["M"]))

    def evaluate(x):
        Zp = matrix(x)
        d, o, a = R.transposed(Zp)
        t = fast_limits([[d if i == j else o for j in range(3)] for i in range(3)], s, k)
        return {(seq, sgn): f[sgn] + (t[sgn][0] / f[sgn][0],) for seq, order in SEQ.items()
                for f in (fast_limits(permuted(Zp, order), s, k),) for sgn in (1, -1)}

    base = evaluate([0] * 14)
    err = max(abs(base[(seq, sgn)][0] / tab[("measured", seq, s, sgn)]['lo'] - 1) for seq in SEQ for sgn in (1, -1))
    check("E0 the fast solver reproduces the certified limits", err < 1e-4, "largest relative difference %.1e" % err)
    rng = random.Random(2412)
    pops = {"corners": itertools.product((-1, 1), repeat=14), "random": ([rng.uniform(-1, 1) for _ in range(14)] for _ in range(4000))}
    ext, sets = {}, {}
    for pop, xs in pops.items():
        for x in xs:
            for key, (e, S, r) in evaluate(x).items():
                for what, val in (("limit", e), ("ratio", r)):
                    cur = ext.setdefault((pop, key, what), [(9e9, None), (-1, None)])
                    if val < cur[0][0]:
                        cur[0] = (val, x)
                    if val > cur[1][0]:
                        cur[1] = (val, x)
                h = sets.setdefault((pop, key), {})
                h[S] = h.get(S, 0) + 1
    for pop in ("corners", "random"):
        for seq, order in SEQ.items():
            for sgn, dn in DIRS:
                L, Q = ext[(pop, (seq, sgn), "limit")], ext[(pop, (seq, sgn), "ratio")]
                print("   %-7s %s %s: limit %.3f-%.3f kW km; transposed/actual %.4f-%.4f; binding cores %s" % (
                    pop, seq, dn, L[0][0], L[1][0], Q[0][0], Q[1][0],
                    ", ".join("%s: %d" % (corename(S, order), n) for S, n in sorted(sets[(pop, (seq, sgn))].items(), key=lambda y: -y[1]))))
    inside = all(ext[("corners", key, w)][0][0] <= ext[("random", key, w)][0][0] and ext[("random", key, w)][1][0] <= ext[("corners", key, w)][1][0]
                 for key in base for w in ("limit", "ratio"))
    check("E1 no random draw leaves the range spanned by the 16,384 corners", inside)
    # certify the corners that give the extremes
    okc = True
    for key in base:
        for w in ("limit", "ratio"):
            for val, x in ext[("corners", key, w)]:
                c = certify(permuted(matrix(x), SEQ[key[0]]), key[1], s)
                okc &= c['ok'] and ((c['lo'] * .9999 <= val <= c['up'] * 1.0001) if w == "limit" else (c['rlo'] * .9999 <= val <= c['rup'] * 1.0001))
    check("E2 the limit, ratio and binding set are certified at each of the corners that give these extremes", okc)
    lo = min(ext[("corners", key, "ratio")][0][0] for key in base)
    check("E3 the transposed model overstates the limit at every corner and draw, both directions and rotation senses", lo > 1.05,
          "smallest transposed/actual %.4f" % lo)


# ---------------------------------------------------------------- Part F
def mutual_resistance():
    rbar = sum(G.A_R[50].values()) / 4
    ok, rmin = True, 9
    for lab, adj, opp in (("none", 0, 0), ("common +5%", .05, .05), ("common +10%", .1, .1), ("common -5%", -.05, -.05),
                          ("adjacent only +5%", .05, 0), ("adjacent only +10%", .1, 0), ("adjacent only -5%", -.05, 0)):
        Z4 = [[z + (0 if i == j else rbar * (opp if abs(i - j) == 2 else adj)) for j, z in enumerate(row)] for i, row in enumerate(Z4M)]
        for seq, order in SEQ.items():
            cs = {sgn: certify(permuted(loop(Z4), order), sgn, 230) for sgn, _ in DIRS}
            ok &= all(c['ok'] for c in cs.values())
            rmin = min([rmin] + [c['rlo'] for c in cs.values()])
            print("   %-19s %s: export %.3f (core %s), import %.3f (core %s) kW km; transposed/actual %.4f, %.4f" % (
                lab, seq, cs[1]['lo'], corename(cs[1]['S'], order), cs[-1]['lo'], corename(cs[-1]['S'], order), cs[1]['rlo'], cs[-1]['rlo']))
    check("F1 every mutual-resistance case is certified and the transposed model still overstates the limit", ok and rmin > 1, "smallest ratio %.4f" % rmin)


if __name__ == "__main__":
    main()
