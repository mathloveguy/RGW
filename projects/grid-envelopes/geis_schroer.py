#!/usr/bin/env python3
"""GEIS_SCHROER checker: R16's return coupling b on German NAYY and NAYCWY cables, from the
laboratory measurements and calculated parameters of Geis-Schroer et al., Energies 2021, 14(5),
1265, https://doi.org/10.3390/en14051265 (CC BY 4.0).

Standard library only, a few seconds. Holds the transcribed numbers with their table or figure,
recomputes every derived number in GEIS_SCHROER.md and asserts its headline claims.
Figure values are marker centres read from the vector drawing in the PDF, not printed numbers.
"""
import cmath
import itertools
import math
import random

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ((": " + detail) if detail else ""))


# ================================================================ transcribed data
# --- MEASURED, cable A: NAYY-J 4x150 SE, about 100 m, one conductor loaded with about 30 A.
# Resistance (ohm/km) at 24 +- 2 C: Figure 13, p. 19. Self inductance (mH/km): Figure 16, p. 22.
# Mutual inductance (mH/km): Figure 15a, p. 21. Keys are frequencies in Hz (0 = DC).
A_R = {0: dict(a=.20948, b=.21013, c=.20890, n=.21347), 47: dict(a=.22140, b=.22311, c=.22097, n=.22543),
       50: dict(a=.22287, b=.22393, c=.22214, n=.22686), 53: dict(a=.22355, b=.22531, c=.22307, n=.22754),
       57: dict(a=.22501, b=.22682, c=.22451, n=.22892)}
A_L = {47: dict(a=1.16599, b=1.16569, c=1.16763, n=1.17036), 50: dict(a=1.16546, b=1.16617, c=1.16766, n=1.17093),
       53: dict(a=1.16304, b=1.16253, c=1.16475, n=1.16753), 57: dict(a=1.16129, b=1.16073, c=1.16302, n=1.16563)}
A_M = {47: dict(ab=.94676, bc=.94739, an=.94967, cn=.94815, ac=.87681, bn=.87951),
       50: dict(ab=.94684, bc=.94774, an=.94982, cn=.94857, ac=.87673, bn=.88024),
       53: dict(ab=.94393, bc=.94462, an=.94699, cn=.94549, ac=.87419, bn=.87689),
       57: dict(ab=.94230, bc=.94301, an=.94533, cn=.94384, ac=.87264, bn=.87527)}
# Half-width of the drawn error bars at 50 Hz (largest conductor or pair), same figures.
A_ERR = dict(R=.00229, L=.01082, M=.00488)
A_CALC_R50 = .2104        # Figure 13, "calculated" cross at 50 Hz, 24 C (used only in check A2)
# --- MEASURED mutual inductances at 50 Hz (mH/km). Self inductances and resistances of these two
# cables are not reported. Cable C: NAYCWY 4x50 SE/25, Figure 15b, p. 21. S = concentric conductor.
C_M = dict(ab=.96814, bc=.97274, an=.97495, cn=.97549, ac=.90148, bn=.90236, aS=.91630, bS=.91771, cS=.92010, nS=.92007)
# Cable D: NAYCWY 3x50 SE/50, Figure 15c, p. 21.
D_M = dict(ab=.91716, bc=.91454, ac=.91446, aS=.88895, bS=.88891, cS=.88427)
# Drawn error bars at 50 Hz: C up to .0107, D up to .0103.
# --- CALCULATED by the paper: Table A1, p. 32 (20 C, 50 Hz). Ranges are (low, high) insulation tolerance.
# Resistances ohm/km (the paper takes them from Oeding and Oswald), inductances mH/km.
T = {
    "NAYY-J 4x50 SE": dict(cores=4, Rc=.641, Lc=1.168, HV=(.940, .951), Diag=(.871, .882)),
    "NAYY-J 4x150 SE": dict(cores=4, Rc=.207, Lc=1.058, HV=(.848, .856), Diag=(.779, .787)),
    "NAYCWY 3x50 SE/50": dict(cores=3, Rc=.641, Rs=.641, Lc=1.168, Ls=(.909, .919), HV=(.940, .951), CS=(.909, .919)),
    "NAYCWY 3x150 SE/95": dict(cores=3, Rc=.207, Rs=.320, Lc=1.058, Ls=(.819, .827), HV=(.847, .855), CS=(.819, .827)),
    "NAYCWY 4x50 SE/25": dict(cores=4, Rc=.641, Rs=1.20, Lc=1.168, Ls=(.882, .892), HV=(.940, .951), Diag=(.871, .882), CS=(.882, .892)),
}
# Grounding used by the paper's feeder model: 2 ohm at the substation (Sec. 5.3), 6 ohm per building (Sec. 5.2);
# cable segments of 721 m (NAYCWY 3x150) and 130 m (NAYY-J 4x150) in the validation feeder (Sec. 7).

# ================================================================ derivation of a and b
W50 = 2 * math.pi * 50 * 1e-3      # mH/km -> ohm/km
om = cmath.exp(2j * math.pi / 3)
U = [1, om ** 2, om]


def solve_lin(M, y):
    n = len(M)
    A = [list(M[i]) + [y[i]] for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(A[r][i]))
        A[i], A[p] = A[p], A[i]
        for r in range(n):
            if r != i:
                f = A[r][i] / A[i][i]
                A[r] = [x - f * z for x, z in zip(A[r], A[i])]
    return [A[i][n] / A[i][i] for i in range(n)]


def loop_matrix(Z, ret, common=0, Rel=None):
    """3x3 phase-to-neutral matrix. Conductors 0-2 are phases, `ret` the bonded return conductors.
    Rel=None: all return current stays in `ret`. Otherwise earth is a parallel path through electrodes of
    total resistance Rel (ohm per km of line) and `common` is the earth term added to every entry of Z."""
    m = len(ret)
    Zp = [[0] * 3 for _ in range(3)]
    for j in range(3):
        M = [[Z[r][q] + common for q in ret] + [-1] for r in ret]
        y = [-(Z[r][j] + common) for r in ret]
        if Rel is None:
            M.append([1] * m + [0])
            y.append(-1)
        else:
            M.append([Rel] * m + [1])
            y.append(-Rel)
        x = solve_lin(M, y)
        for i in range(3):
            Zp[i][j] = Z[i][j] + common + sum((Z[i][q] + common) * x[k] for k, q in enumerate(ret)) - x[m]
    return Zp


def ab(Zp):
    d = sum(Zp[i][i] for i in range(3)) / 3
    o = sum(Zp[i][j] for i in range(3) for j in range(3) if i != j) / 6
    return d - o, o


def stats(a, b):
    return abs(b) / abs(a), b.imag / b.real


def z_measured(R, L, M, w):
    n = "abcn"
    return [[(R[n[i]] + 1j * w * L[n[i]]) if i == j else 1j * w * M[min(n[i], n[j]) + max(n[i], n[j])] for j in range(4)] for i in range(4)]


def z_table(t, e):
    """Primitive matrix from Table A1; e = 0 or 1 picks the low or high end (one insulation tolerance moves all)."""
    n = t["cores"]
    N = n + ("Rs" in t)
    Z = [[0] * N for _ in range(N)]
    for i in range(N):
        for j in range(N):
            if i == j:
                Z[i][j] = (t["Rc"] + 1j * W50 * t["Lc"]) if i < n else t["Rs"] + 1j * W50 * t["Ls"][e]
            elif max(i, j) >= n:
                Z[i][j] = 1j * W50 * t["CS"][e]
            else:   # cores in order round the cable: a, b, c, n; opposite cores differ by 2
                Z[i][j] = 1j * W50 * t["Diag" if n == 4 and abs(i - j) == 2 else "HV"][e]
    return Z


def earth_common(rho, f=50):
    """Carson earth term for partial inductances written as (mu0/2pi) ln(1/D), D in m."""
    return math.pi ** 2 * f * 1e-4 + 1j * 4 * math.pi * f * 1e-4 * math.log(658.5 * math.sqrt(rho / f))


mean = lambda d, ks: sum(d[k] for k in ks) / len(ks)

print("Part A: the conversion")
rng = random.Random(1)
err = 0.0
for _ in range(500):
    Lc, Ln, Lm, Lpn = (rng.uniform(.7, 1.2) for _ in range(4))
    rp, rn, off = rng.uniform(.1, 2), rng.uniform(.1, 2), rng.uniform(-5, 5)
    Z = [[(rp + 1j * W50 * Lc) if i == j else 1j * W50 * Lm for j in range(3)] + [1j * W50 * Lpn] for i in range(3)]
    Z.append([1j * W50 * Lpn] * 3 + [rn + 1j * W50 * Ln])
    a, b = ab(loop_matrix(Z, [3]))
    err = max(err, abs(a - rp - 1j * W50 * (Lc - Lm)), abs(b - rn - 1j * W50 * (Lm + Ln - 2 * Lpn)))
    a2, b2 = ab(loop_matrix(Z, [3], common=1j * off))      # a common offset cancels without earth
    err = max(err, abs(a - a2), abs(b - b2))
    Rel, com = rng.uniform(0, 5), earth_common(100)
    zm, zn, zpn = (Z[0][1] + com, Z[3][3] + com, Z[0][3] + com)
    ae, be = ab(loop_matrix(Z, [3], com, Rel))
    err = max(err, abs(be - (zm - zpn + (zn - zpn) * (zpn + Rel) / (zn + Rel))))      # RETURN_XR's electrode formula
check("A1 metallic return gives a = R_p + jw(L_self - L_pp), b = R_n + jw(L_pp + L_n - 2 L_pn); a common offset in all inductances cancels; the earthed case matches RETURN_XR",
      err < 1e-11, "largest error %.1e" % err)

hv = lambda d: mean(d, ("ab", "bc", "an", "cn") if "an" in d else ("ab", "bc", "ac"))
mid = lambda t: sum(t["HV"]) / 2
r1 = A_R[50]["n"] / A_CALC_R50 - 1
r2 = A_R[50]["n"] / A_R[50]["c"] - 1
r3 = [hv(A_M[50]) / mid(T["NAYY-J 4x150 SE"]) - 1, hv(C_M) / mid(T["NAYCWY 4x50 SE/25"]) - 1, hv(D_M) / mid(T["NAYCWY 3x50 SE/50"]) - 1]
check("A2 the figure readings reproduce the paper's own prose (Sec. 4.4.1-4.4.2): measured R up to 8% above calculated, c to n offset about 2%, mutuals about 10% (A) and 3-4% (C) above and below calculated for D",
      .07 < r1 < .085 and .015 < r2 < .025 and .09 < r3[0] < .12 and .025 < r3[1] < .045 and r3[2] < 0,
      "%.1f%%, %.1f%%; A %+.1f%%, C %+.1f%%, D %+.1f%%" % (100 * r1, 100 * r2, 100 * r3[0], 100 * r3[1], 100 * r3[2]))

print("\nPart B: metallic return only (no earth)")
rows = {}


def show(name, a, b, note=""):
    g, xr = stats(a, b)
    rows[name] = (a, b, g, xr)
    print("  %-44s a = %.4f%+.4fj  b = %.4f%+.4fj  g = %.3f  X/R = %.3f %s" % (name, a.real, a.imag, b.real, b.imag, g, xr, note))


for f in (47, 50, 53, 57):
    a, b = ab(loop_matrix(z_measured(A_R[f], A_L[f], A_M[f], 2 * math.pi * f * 1e-3), [3]))
    show("A NAYY-J 4x150 measured, %d Hz" % f, a, b, "(X scaled to 50 Hz: %.3f)" % (b.imag / b.real * 50 / f))
Zmeas = z_measured(A_R[50], A_L[50], A_M[50], W50)
# error bars: every quantity moved independently to both ends of its bar, and its midpoint
base = (mean(A_R[50], "abc"), A_R[50]["n"], mean(A_L[50], "abc"), A_L[50]["n"],
        mean(A_M[50], ("ab", "bc", "ac")), mean(A_M[50], ("an", "bn", "cn")))
half = (A_ERR["R"], A_ERR["R"], A_ERR["L"], A_ERR["L"], A_ERR["M"], A_ERR["M"])
box = []
for s in itertools.product((-1, 0, 1), repeat=6):
    rp, rn, Lc, Ln, Lm, Lpn = (v + k * h for v, k, h in zip(base, s, half))
    box.append(stats(rp + 1j * W50 * (Lc - Lm), rn + 1j * W50 * (Lm + Ln - 2 * Lpn)))
barg = (min(x[0] for x in box), max(x[0] for x in box))
barx = (min(x[1] for x in box), max(x[1] for x in box))
print("  cable A, all error bars at their worst: g in [%.3f, %.3f], X/R in [%.3f, %.3f]" % (barg + barx))

for name, t in T.items():
    rets = {"core n": [3]} if t["cores"] == 4 else {"concentric": [3]}
    if t["cores"] == 4 and "Rs" in t:
        rets["core n + concentric bonded"] = [3, 4]
    for rn_, ret in rets.items():
        for e in (0, 1):
            show("%s, %s, %s end" % (name, rn_, ("low", "high")[e]), *ab(loop_matrix(z_table(t, e), ret)))
# Cable D: the measured mutuals with Table A1's resistances and L_S = L_cS (the paper's Eq. 21)
Lpp = mean(D_M, ("ab", "bc", "ac"))
LpS = mean(D_M, ("aS", "bS", "cS"))
tD = T["NAYCWY 3x50 SE/50"]
dD = Lpp - LpS
calcD = [tD["HV"][e] - tD["CS"][e] for e in (0, 1)]
dC = mean(C_M, ("ab", "bc", "ac")) - mean(C_M, ("aS", "bS", "cS"))
tC = T["NAYCWY 4x50 SE/25"]
calcC = [(2 * tC["HV"][e] + tC["Diag"][e]) / 3 - tC["CS"][e] for e in (0, 1)]
bD = tD["Rs"] + 1j * W50 * dD
aD = tD["Rc"] + 1j * W50 * (tD["Lc"] - tD["HV"][1])
show("D NAYCWY 3x50/50, measured mutuals (hybrid)", aD, bD)
print("  L_pp - L_pS: cable D measured %.4f against %.4f-%.4f calculated; cable C measured %.4f against %.4f-%.4f mH/km"
      % (dD, calcD[0], calcD[1], dC, calcC[0], calcC[1]))
gmax = max(r[2] for r in rows.values())
xmax = max(r[3] for r in rows.values())
check("B1 every metallic-return row has g <= 1.6 and return X/R <= 0.38, with Re b > 0 and Im b > 0",
      gmax < 1.6 and xmax < .38 and all(r[1].real > 0 and r[1].imag > 0 for r in rows.values()), "largest g %.3f, largest X/R %.3f" % (gmax, xmax))
check("B2 cable A measured at 50 Hz: g = 1.015, return X/R = 0.336; with every error bar at its worst X/R <= 0.38",
      abs(rows["A NAYY-J 4x150 measured, 50 Hz"][2] - 1.015) < .001 and abs(rows["A NAYY-J 4x150 measured, 50 Hz"][3] - .336) < .001 and barx[1] < .38)


def proved(g, xr):
    """R16's proved two-import bounds at 220 V: PHASE_ORDER / REDUCED_NEUTRAL (g <= 2)."""
    return xr <= (19.79 if g <= 1 else 15.78 if g <= 1.5 else 13.29) if g <= 2 else False


print("\nPart C: with earth in parallel (hybrid: cable data plus an earth model)")
arcs = {}
Rgrid = [0.0] + [10 ** (-3 + 8 * i / 160) for i in range(161)]
cases = [("A NAYY-J 4x150 measured", Zmeas, [3])]
for name, t in T.items():
    for e in (0, 1):
        for ret in ([[3]] if not (t["cores"] == 4 and "Rs" in t) else [[3], [3, 4]]):
            cases.append((name + (" n+S" if len(ret) == 2 else ""), z_table(t, e), ret))
okC = True
for name, Z, ret in cases:
    for model, coms in (("Carson", [earth_common(r) for r in (10, 100, 1000, 10000)]), ("point", [0])):
        for com in coms:
            for Rel in Rgrid:
                a, b = ab(loop_matrix(Z, ret, com, Rel))
                g, xr = stats(a, b)
                okC &= b.real > 0 and b.imag > 0 and proved(g, xr)
                k = arcs.setdefault((name, model), [9, 0, 9, 0, None])
                k[0], k[1], k[2] = min(k[0], g), max(k[1], g), min(k[2], xr)
                if xr > k[3]:
                    k[3], k[4] = xr, Rel
for k, v in arcs.items():
    print("  %-28s %-6s g %.3f-%.3f  X/R %.3f-%.3f (largest at electrode resistance %.3g ohm/km)" % ((k[0], k[1]) + tuple(v)))
cmax = max(v[3] for v in arcs.values())
conc = [v for k, v in rows.items() if "3x" in k]
check("B3 the three-core cables with a concentric return have return X/R 0.013-0.028, below RETURN_XR's smallest value 0.054",
      min(v[3] for v in conc) > .013 and max(v[3] for v in conc) < .028)
check("C1 with earth in parallel, for every electrode resistance from 0 up, 10 to 10^4 ohm m, and for the paper's point ground: return X/R <= 2.6 and inside R16's proved bounds",
      okC and cmax < 2.6, "largest X/R %.3f, largest g %.3f" % (cmax, max(v[1] for v in arcs.values())))
a, b = ab(loop_matrix(Zmeas, [3], 0, 8 / .13))
print("  cable A over 130 m with the paper's 2 + 6 ohm electrodes: g %.3f, X/R %.3f" % stats(a, b))

print("\nPart D: RETURN_XR's round-core Carson cable against the paper")
IEC_AL = {25: 1.20, 50: .641, 95: .320, 150: .206}      # as in return_xr.py
rad = lambda A: math.sqrt(A / (.9 * math.pi)) * 1e-3


def carson_cable(Ap, An, ins):
    rp, rn = rad(Ap) + ins, rad(An) + ins
    d = rp + max(rp, rn)
    pos = [(0, 0), (d, 0), (d, d), (0, d)]
    A = [Ap] * 3 + [An]
    return [[IEC_AL[A[i]] * (i == j) - 2j * W50 * .1 * math.log((.7788 * rad(A[i])) if i == j else math.dist(pos[i], pos[j]))
             for j in range(4)] for i in range(4)]


car = {}
for Ap, An in ((150, 150), (50, 50)):
    for ins in (.001, .002):
        Z = carson_cable(Ap, An, ins)
        a, b = ab(loop_matrix(Z, [3]))
        car[(Ap, An, ins)] = (a, b) + stats(a, b)
        ex = [stats(*ab(loop_matrix(Z, [3], earth_common(r), 0))) for r in (10, 100, 1000, 10000)]
        print("  Al %d/%d, %g mm: a = %.4f%+.4fj  b = %.4f%+.4fj  g = %.3f  X/R = %.3f; multi-earthed g %.3f-%.3f, X/R %.3f-%.3f"
              % (Ap, An, ins * 1e3, a.real, a.imag, b.real, b.imag, *stats(a, b), min(x[0] for x in ex), max(x[0] for x in ex), min(x[1] for x in ex), max(x[1] for x in ex)))
m = rows["A NAYY-J 4x150 measured, 50 Hz"]
c = car[(150, 150, .002)]
check("D1 at 2 mm insulation the Carson value for Al 4x150 is within 20% of the measured return X/R and within 2% of the measured g",
      abs(c[3] / m[3] - 1) < .20 and abs(c[2] / m[2] - 1) < .02,
      "X/R %.3f against %.3f; Im b %.4f against %.4f; Re b %.4f against %.4f; g %.3f against %.3f" % (c[3], m[3], c[1].imag, m[1].imag, c[1].real, m[1].real, c[2], m[2]))

print("\nPart E: phase asymmetry")


def csens(Zp, order=(0, 1, 2)):
    """First-order sensitivities |c_S| of UNTRANSPOSED Lemma 1 for all one- and two-phase sets."""
    a, _ = ab(Zp)
    v = [sum(U[order.index(i)] * Zp[i][j] for i in range(3)) / abs(a) for j in range(3)]
    c = [U[order.index(j)] * v[j] for j in range(3)]
    return {"".join("abc"[j] for j in S): abs(sum(c[j] for j in S)) for n in (1, 2) for S in itertools.combinations(range(3), n)}


def gap(cs):
    x = sorted(cs.values(), reverse=True)
    return max(cs, key=cs.get), x[0], (x[0] - x[1]) / x[0]


ZA = loop_matrix(Zmeas, [3])
ZT = loop_matrix(z_table(T["NAYY-J 4x150 SE"], 1), [3])
ZK = loop_matrix(carson_cable(150, 150, .002), [3])
res = {}
for order, lab in (((0, 1, 2), "a-b-c"), ((2, 1, 0), "c-b-a")):
    for nm, Zq in (("measured", ZA), ("Table A1", ZT), ("Carson 2 mm", ZK)):
        res[(lab, nm)] = gap(csens(Zq, order))
        print("  sequence %s, %-11s largest |c_S| = %.4f on phase set %-2s, ahead of the next by %.2f%%" % (lab, nm, res[(lab, nm)][1], res[(lab, nm)][0], 100 * res[(lab, nm)][2]))
split = {"A": mean(A_M[50], ("ab", "bc", "an", "cn")) - mean(A_M[50], ("ac", "bn")),
         "C": mean(C_M, ("ab", "bc", "an", "cn")) - mean(C_M, ("ac", "bn"))}
geo = .2 * math.log(math.sqrt(2))
print("  adjacent minus opposite mutual inductance: A %.4f, C %.4f, square geometry %.4f mH/km" % (split["A"], split["C"], geo))
check("E1 the measured adjacent-opposite difference is within 3% of the ln(sqrt 2) term that UNTRANSPOSED uses", all(abs(v / geo - 1) < .03 for v in split.values()))
rng = random.Random(7)
top = {"a-b-c": {}, "c-b-a": {}}
vals = {"a-b-c": [], "c-b-a": []}
for _ in range(4000):
    R = {k: v + rng.uniform(-1, 1) * A_ERR["R"] for k, v in A_R[50].items()}
    L = {k: v + rng.uniform(-1, 1) * A_ERR["L"] for k, v in A_L[50].items()}
    M = {k: v + rng.uniform(-1, 1) * A_ERR["M"] for k, v in A_M[50].items()}
    Zq = loop_matrix(z_measured(R, L, M, W50), [3])
    for order, lab in (((0, 1, 2), "a-b-c"), ((2, 1, 0), "c-b-a")):
        s, v, _ = gap(csens(Zq, order))
        top[lab][s] = top[lab].get(s, 0) + 1
        vals[lab].append(v)
for lab in top:
    print("  independent uniform draws inside the error bars, %s: leading set %s; largest |c_S| %.3f-%.3f" % (lab, top[lab], min(vals[lab]), max(vals[lab])))
check("E2 the transposed model understates the first-order sensitivity of measured cable A (largest |c_S| > 1.05) for both phase sequences and every draw",
      min(min(v) for v in vals.values()) > 1.05 and all(res[(l, "measured")][1] > 1.05 for l in top))

print("\n%d/%d checks passed" % (sum(RESULTS), len(RESULTS)))
