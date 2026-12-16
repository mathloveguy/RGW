#!/usr/bin/env python3
"""RETURN_XR checker: the return coupling b of real four-wire line geometries under the
modified Carson equations, and which corner R16 says binds on them.

Standard library only. Part A checks the closed forms, Part B evaluates a grid of
low-voltage line types, Part C locates the limits where the return X/R grows.
See RETURN_XR.md.
"""
import cmath
import itertools
import math
import random

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ((": " + detail) if detail else ""))


# ---------------------------------------------------------------- Carson (per km, SI)
def carson_consts(f, rho_e):
    X0 = 4 * math.pi * f * 1e-4          # omega*mu0/(2 pi), ohm/km
    Re = math.pi ** 2 * f * 1e-4         # omega*mu0/8, ohm/km
    De = 658.5 * math.sqrt(rho_e / f)    # equivalent earth-return depth, m
    return X0, Re, De


def primitive(f, rho_e, Dpp, Dpn, GMRp, rp, GMRn, rn):
    """Transposed four-wire line: Z_s, Z_m, Z_n, Z_pn (ohm/km), modified Carson equations."""
    X0, Re, De = carson_consts(f, rho_e)
    Zs = rp + Re + 1j * X0 * math.log(De / GMRp)
    Zm = Re + 1j * X0 * math.log(De / Dpp)
    Zn = rn + Re + 1j * X0 * math.log(De / GMRn)
    Zpn = Re + 1j * X0 * math.log(De / Dpn)
    return Zs, Zm, Zn, Zpn


def ab(f, rho_e, Dpp, Dpn, GMRp, rp, GMRn, rn, earthed):
    Zs, Zm, Zn, Zpn = primitive(f, rho_e, Dpp, Dpn, GMRp, rp, GMRn, rn)
    a = Zs - Zm
    b = Zm - Zpn ** 2 / Zn if earthed else Zm + Zn - 2 * Zpn
    return a, b


# ---------------------------------------------------------------- Part A: closed forms
print("Part A: closed forms under the modified Carson equations")
rng = random.Random(3)
errA = errB = errK = 0.0
for _ in range(2000):
    f = rng.choice([50, 60])
    rho_e = 10 ** rng.uniform(0, 4)
    Dpp, Dpn = 10 ** rng.uniform(-2.3, 0), 10 ** rng.uniform(-2.3, 0)
    GMRp, GMRn = 10 ** rng.uniform(-3, -1.7), 10 ** rng.uniform(-3, -1.7)
    rp, rn = 10 ** rng.uniform(-1.5, 0.5), 10 ** rng.uniform(-1.5, 0.5)
    X0, Re, De = carson_consts(f, rho_e)
    a, bA = ab(f, rho_e, Dpp, Dpn, GMRp, rp, GMRn, rn, False)
    closedA = rn + 1j * X0 * math.log(Dpn ** 2 / (Dpp * GMRn))
    closed_a = rp + 1j * X0 * math.log(Dpp / GMRp)
    errA = max(errA, abs(bA - closedA), abs(a - closed_a))
    # Kron reduction of the 4x4 primitive with V_n = 0 at both ends, then transposition
    Zs, Zm, Zn, Zpn = primitive(f, rho_e, Dpp, Dpn, GMRp, rp, GMRn, rn)
    Zk_s, Zk_m = Zs - Zpn * Zpn / Zn, Zm - Zpn * Zpn / Zn
    a2, bB = ab(f, rho_e, Dpp, Dpn, GMRp, rp, GMRn, rn, True)
    errB = max(errB, abs(Zk_s - Zk_m - a2), abs(Zk_m - bB))
    # neutral-only return: eliminate I_n = -sum I and measure phase-to-neutral voltage
    I = [complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(3)]
    In = -sum(I)
    dV = []
    for i in range(3):
        vp = Zs * I[i] + Zm * (sum(I) - I[i]) + Zpn * In
        vn = Zpn * sum(I) + Zn * In
        dV.append(vp - vn)
    errK = max(errK, max(abs(dV[i] - (a * I[i] + bA * sum(I))) for i in range(3)))
check("A1 neutral-only return: b = r_n + i X0 ln(D_pn^2/(D_pp GMR_n)) and a = r_p + i X0 ln(D_pp/GMR_p); the earth terms cancel",
      errA < 1e-12 and errK < 1e-12, "largest error %.1e (closed form), %.1e (KVL with I_n = -sum I)" % (errA, errK))
check("A2 multi-earthed neutral: Kron reduction gives a = Z_s - Z_m and b = Z_m - Z_pn^2/Z_n", errB < 1e-12, "largest error %.1e" % errB)

# A3: neutral-only return X/R = X0 ln(D_pn^2/(D_pp GMR_n)) / r_n, an explicit bound
X0_50, _, _ = carson_consts(50, 100)
X0_60, _, _ = carson_consts(60, 100)
check("A3 X0 = 0.0628 (50 Hz) and 0.0754 (60 Hz) ohm/km; R_e = 0.0493 and 0.0592 ohm/km; at 60 Hz and 100 ohm m these are Kersting's 0.12134 and 0.09530 ohm/mile and ln(D_e/ft) = 7.934",
      abs(X0_60 * 1.609344 - 0.12134) < 2e-5 and abs(math.pi ** 2 * 60e-4 * 1.609344 - 0.09530) < 2e-5
      and abs(math.log(658.5 * math.sqrt(100 / 60) / 0.3048) - 7.93402) < 1e-3,
      "X0 = %.5f, %.5f; R_e = %.5f, %.5f" % (X0_50, X0_60, math.pi ** 2 * 50e-4, math.pi ** 2 * 60e-4))

# ---------------------------------------------------------------- conductor data
# IEC 60228 class 2, maximum DC resistance at 20 C (ohm/km)
IEC = {
    'Cu': {16: 1.15, 25: 0.727, 35: 0.524, 50: 0.387, 70: 0.268, 95: 0.193, 120: 0.153,
           150: 0.124, 185: 0.0991, 240: 0.0754, 300: 0.0601, 400: 0.047},
    'Al': {16: 1.91, 25: 1.20, 35: 0.868, 50: 0.641, 70: 0.443, 95: 0.320, 120: 0.253,
           150: 0.206, 185: 0.164, 240: 0.125, 300: 0.100, 400: 0.0778},
}


def radius(A):
    """Overall radius (m) of a compacted stranded conductor of A mm^2 (fill factor 0.9)."""
    return math.sqrt(A / (0.9 * math.pi)) * 1e-3


def gmr(A):
    return 0.7788 * radius(A)


def gmd(p, q_):
    return math.prod(math.dist(x, y) for x, y in itertools.product(p, q_)) ** (1 / (len(p) * len(q_)))


def gmd_pp(p):
    ds = [math.dist(p[i], p[j]) for i in range(3) for j in range(i + 1, 3)]
    return math.prod(ds) ** (1 / 3)


def layouts(kind, Ap, An, s=None, ins=None):
    """Conductor coordinates (phases, neutral) for a few layouts. Distances in m."""
    if kind in ("cable", "abc"):
        # four touching insulated round cores at the corners of a square
        rp, rn = radius(Ap) + ins, radius(An) + ins
        d = rp + max(rp, rn)
        pts = [(0, 0), (d, 0), (d, d), (0, d)]
        out = []
        for npos in range(4):   # every corner is equivalent; keep one
            ph = [pts[i] for i in range(4) if i != npos]
            out.append((ph, [pts[npos]]))
        return out[:1]
    if kind == "rack":
        # vertical or horizontal line of four conductors at spacing s; neutral at an end or inside
        pts = [(0, i * s) for i in range(4)]
        out = []
        for npos in (0, 1):
            ph = [pts[i] for i in range(4) if i != npos]
            out.append((ph, [pts[npos]]))
        return out
    if kind == "square":
        pts = [(0, 0), (s, 0), (s, s), (0, s)]
        return [([pts[0], pts[1], pts[2]], [pts[3]])]
    raise ValueError(kind)


# ---------------------------------------------------------------- full model (hat units)
om = cmath.exp(2j * math.pi / 3)
U = [1, om ** 2, om]


def solve(t, zeta, beta):
    y = [1 + 0j] * 3
    for _ in range(20000):
        p = [1 / v.conjugate() for v in y]
        c = zeta * beta * sum(t[i] * U[i] * p[i] for i in range(3))
        yn = [1 + c * U[i].conjugate() + zeta * t[i] * p[i] for i in range(3)]
        if max(abs(yn[i] - y[i]) for i in range(3)) < 1e-15:
            return yn
        y = [0.5 * (y[i] + yn[i]) for i in range(3)]
    raise RuntimeError("no convergence")


def wabs(t, zeta, beta):
    y = solve(t, zeta, beta)
    return abs(sum(U[i] ** 2 * y[i] for i in range(3)))


def one_phase_limit(sign, zeta, beta, k):
    lo, hi = 0.0, 0.03
    for _ in range(60):
        m = (lo + hi) / 2
        if wabs([sign * m, 0, 0], zeta, beta) < k:
            lo = m
        else:
            hi = m
    return lo


def ordering(a, b, k):
    """Signs of E = |w_one|^2 - |w_two|^2 at the one-phase import and export limits."""
    zeta = a / abs(a)
    beta = b / a
    ti = one_phase_limit(-1, zeta, beta, k)
    te = one_phase_limit(+1, zeta, beta, k)
    Ei = wabs([-ti, 0, 0], zeta, beta) ** 2 - wabs([-ti, -ti, 0], zeta, beta) ** 2
    Ee = wabs([te, 0, 0], zeta, beta) ** 2 - wabs([te, te, 0], zeta, beta) ** 2
    return Ei, Ee


def proved_import(xr, g, cosb):
    """R16's proved two-import thresholds at 220 V (the lowest source voltage), B = 1 V."""
    if cosb <= 0:
        return False
    if g <= 1:
        return xr <= 19.79
    if g <= 1.5:
        return xr <= 15.78
    if g <= 2:
        return xr <= 13.29
    return False


# ---------------------------------------------------------------- Part B: line types
print("\nPart B: a grid of low-voltage line types (IEC 60228 conductors at 20 C)")
configs = []
for metal in ("Al", "Cu"):
    for Ap in (35, 50, 70, 95, 120, 150, 185, 240, 300):
        for frac in (1.0, 0.5, 0.25):
            An = min(IEC[metal], key=lambda A: abs(A - frac * Ap))
            for ins in (0.001, 0.002):
                configs.append(("cable", metal, Ap, An, None, ins))
for Ap in (25, 35, 50, 70, 95, 120, 150):
    for An in sorted({Ap, min(IEC['Al'], key=lambda A: abs(A - Ap / 2))}):
        for ins in (0.0013, 0.0018):
            configs.append(("abc", "Al", Ap, An, None, ins))
for metal in ("Al", "Cu"):
    for Ap in (25, 35, 50, 70, 95, 120, 150):
        for frac in (1.0, 0.5):
            An = min(IEC[metal], key=lambda A: abs(A - frac * Ap))
            for s in (0.2, 0.3, 0.4, 0.6):
                configs.append(("rack", metal, Ap, An, s, None))
                configs.append(("square", metal, Ap, An, s, None))

rows = []
for (kind, metal, Ap, An, s, ins) in configs:
    for (ph, nn) in layouts(kind, Ap, An, s, ins):
        Dpp = gmd_pp(ph)
        Dpn = gmd(ph, nn)
        rp, rn = IEC[metal][Ap], IEC[metal][An]
        for f in (50, 60):
            for earthed in (False, True):
                for rho_e in ((10, 100, 1000, 10000) if earthed else (100,)):
                    a, b = ab(f, rho_e, Dpp, Dpn, gmr(Ap), rp, gmr(An), rn, earthed)
                    rows.append(dict(kind=kind, metal=metal, Ap=Ap, An=An, s=s, f=f, earthed=earthed, rho=rho_e,
                                     geo=(Dpp, Dpn, gmr(Ap), rp, gmr(An), rn),
                                     a=a, b=b, xr=b.imag / b.real, g=abs(b) / abs(a), cosb=b.real / abs(b),
                                     theta=math.degrees(cmath.phase(a))))
print("     %d configurations (%d line types x layouts x 50/60 Hz x grounding x earth resistivity)" % (len(rows), len(configs)))
for kind in ("cable", "abc", "rack", "square"):
    for earthed in (False, True):
        sub = [r for r in rows if r['kind'] == kind and r['earthed'] == earthed]
        hi = max(sub, key=lambda r: r['xr'])
        print("     %-6s %-14s return X/R in [%.3f, %.3f] (max at %s %d/%d mm2, %d Hz%s); |b|/|a| in [%.2f, %.2f]"
              % (kind, "multi-earthed" if earthed else "neutral only", min(r['xr'] for r in sub), hi['xr'],
                 hi['metal'], hi['Ap'], hi['An'], hi['f'], ", %g ohm m" % hi['rho'] if earthed else "",
                 min(r['g'] for r in sub), max(r['g'] for r in sub)))
xr_max = max(r['xr'] for r in rows)
check("B1 every line type has 0 < return X/R <= 5.04, below R16's lowest proved threshold 13.29 (220 V, |b| <= 2|a|)",
      all(r['b'].real > 0 and r['b'].imag > 0 for r in rows) and xr_max < 5.04 + 1e-3 and xr_max < 13.29,
      "largest return X/R %.3f" % xr_max)

# B2: earth electrodes of total resistance R (ohm per km of line) at the two ends
def b_ends(Zm, Zn, Zpn, R):
    return Zm - Zpn + (Zn - Zpn) * (Zpn + R) / (Zn + R)
arc_xr = arc_g = 0.0
arc_err = 0.0
Rgrid = [0.0] + [10 ** (-3 + 8 * i / 160) for i in range(161)]
for r in rows:
    if not r['earthed']:
        continue
    Zs, Zm, Zn, Zpn = primitive(r['f'], r['rho'], *r['geo'])
    a = Zs - Zm
    arc_err = max(arc_err, abs(b_ends(Zm, Zn, Zpn, 0.0) - r['b']), abs(b_ends(Zm, Zn, Zpn, 1e12) - (Zm + Zn - 2 * Zpn)))
    for R in Rgrid:
        b = b_ends(Zm, Zn, Zpn, R)
        arc_xr = max(arc_xr, b.imag / b.real)
        arc_g = max(arc_g, abs(b) / abs(a))
check("B2 earthing the neutral at both ends through any electrode resistance moves b along an arc from the multi-earthed to the neutral-only value; return X/R stays below 5.1 on every arc",
      arc_err < 1e-9 and arc_xr < 5.1, "largest X/R on the arcs %.3f, largest |b|/|a| %.2f" % (arc_xr, arc_g))

cov = [r for r in rows if r['g'] <= 2]
check("B3 where |b| <= 2|a|, the return X/R is below R16's proved threshold for its |b|/|a| band, so two imports and one export provably bind",
      all(proved_import(r['xr'], r['g'], r['cosb']) for r in cov),
      "%d of %d configurations have |b| <= 2|a|; the other %d are neutral-only cables and bundles with half or quarter neutrals (largest |b|/|a| %.2f)"
      % (len(cov), len(rows), len(rows) - len(cov), max(r['g'] for r in rows)))

# B4: full model ordering, every configuration with |b| > 2|a| and a sample of the rest, at 220 and 230 V
sample = [r for r in rows if r['g'] > 2] + random.Random(5).sample([r for r in rows if r['g'] <= 2], 100)
bad = 0
for r in sample:
    for k in (3 / 220, 3 / 230):
        Ei, Ee = ordering(r['a'], r['b'], k)
        bad += (Ei >= 0) + (Ee <= 0)
check("B4 floating point, full model at 220 and 230 V, B = 1 V: two imports and one export bind on every line type checked, including all with |b| > 2|a|",
      bad == 0, "%d line types (%d with |b| > 2|a|)" % (len(sample), len([r for r in rows if r['g'] > 2])))

# B5: where |b| > 4|a| (beyond HEAVY_RETURN), search for the highest and lowest phase voltage with N <= B
def vsearch(zeta, beta, k, q, sgn, n=13):
    def val(t):
        try:
            y = solve(t, zeta, beta)
        except RuntimeError:
            return None
        if abs(sum(U[i] ** 2 * y[i] for i in range(3))) > k:
            return None
        return max(abs(v) for v in y) if sgn > 0 else -min(abs(v) for v in y)
    grid = [q * (2 * i / (n - 1) - 1) for i in range(n)]
    best = max(((v, list(t)) for t in itertools.product(grid, repeat=3) for v in [val(list(t))] if v is not None))
    v0, t = best
    h = q / (n - 1)
    while h > 1e-8:
        moved = False
        for i in range(3):
            for d in (h, -h):
                tt = list(t)
                tt[i] += d
                if abs(tt[i]) <= q:
                    v = val(tt)
                    if v is not None and v > v0 + 1e-15:
                        v0, t, moved = v, tt, True
        if not moved:
            h /= 2
    return v0
heavy = {}
for r in rows:
    if r['g'] > 4:
        heavy[(round(r['a'].real, 9), round(r['a'].imag, 9), round(r['b'].real, 9), round(r['b'].imag, 9))] = r
vmax, vmin, lim1 = 0.0, 1e9, 0.0
for r in heavy.values():
    zeta, beta = r['a'] / abs(r['a']), r['b'] / r['a']
    lim1 = max(lim1, one_phase_limit(+1, zeta, beta, 3 / 220), one_phase_limit(-1, zeta, beta, 3 / 220))
    vmax = max(vmax, 240 * vsearch(zeta, beta, 1 / 80, 0.0148, +1))
    vmin = min(vmin, -220 * vsearch(zeta, beta, 3 / 220, 0.0148, -1))
check("B5 floating point: on the %d line types with |b| > 4|a| (quarter-section neutrals, neutral-only), operating points with N <= B and |t_i| <= 0.0148 stay inside 200-260 V"
      % len(heavy), 200 < vmin and vmax < 260 and lim1 < 0.0148,
      "highest %.2f V (s = 240 V), lowest %.2f V (s = 220 V); one-phase limits <= %.5f" % (vmax, vmin, lim1))

# B6: sensitivity to the conductor idealisations (GMR factor, fill factor, resistance below the IEC maximum)
def geo_rows(fill, gmrf, rscale):
    out = []
    for (kind, metal, Ap, An, s, ins) in configs:
        R = lambda A: math.sqrt(A / (fill * math.pi)) * 1e-3
        if kind in ("cable", "abc"):
            rp_, rn_ = R(Ap) + ins, R(An) + ins
            d = rp_ + max(rp_, rn_)
            pts = [(0, 0), (d, 0), (d, d), (0, d)]
            lay = [(pts[:3], [pts[3]])]
        else:
            lay = layouts(kind, Ap, An, s, None)
        for (ph, nn) in lay:
            for f in (50, 60):
                for earthed in (False, True):
                    for rho_e in ((10, 100, 1000, 10000) if earthed else (100,)):
                        a, b = ab(f, rho_e, gmd_pp(ph), gmd(ph, nn), gmrf * R(Ap), rscale * IEC[metal][Ap],
                                  gmrf * R(An), rscale * IEC[metal][An], earthed)
                        out.append((b.imag / b.real, abs(b) / abs(a)))
    return out
sens = []
for fill in (0.8, 1.0):
    for gmrf in (0.70, 0.7788):
        for rscale in (0.95, 1.0):
            o = geo_rows(fill, gmrf, rscale)
            sens.append((max(x for x, _ in o), max(g for _, g in o)))
check("B6 the grid's largest return X/R stays below 6 when the GMR factor is 0.70 instead of 0.7788, the fill factor is 0.8 or 1.0, and resistances are 5% below the IEC maximum",
      max(x for x, _ in sens) < 6, "largest X/R %.3f, largest |b|/|a| %.2f" % (max(x for x, _ in sens), max(g for _, g in sens)))

# ---------------------------------------------------------------- Part C: where the return X/R grows
print("\nPart C: limits outside the grid")
# C1: neutral-only return. X/R = X0 ln(D_pn^2/(D_pp GMR_n))/r_n reaches 13.29 only for a large neutral far from close phases
need = []
for metal in ("Cu", "Al"):
    for An, rn in sorted(IEC[metal].items()):
        for f in (50, 60):
            X0, _, _ = carson_consts(f, 100)
            need.append((metal, An, f, math.exp(13.29 * rn / X0) * gmr(An)))
worst = min(need, key=lambda x: x[3])
gm = max(gmd(ph, nn) ** 2 / gmd_pp(ph) for kind in ("rack", "square") for s in (0.6,) for (ph, nn) in layouts(kind, 50, 50, s, None))
check("C1 neutral-only return: X/R >= 13.29 needs D_pn^2/D_pp >= %.1f m even for the largest neutral (%s %d mm2, %d Hz); the widest layouts here have %.2f m"
      % (worst[3], worst[0], worst[1], worst[2], gm), worst[3] > 10 * gm)

# C2: multi-earthed return with the neutral's resistance, size and position decoupled
X0, Re, _ = carson_consts(50, 100)
lim_err = 0.0
fail_lo, fail_hi = 0.0, 1e9
xr_iec = g_iec = 0.0
bad_iec = 0
rgrid = [10 ** (-4 + 6 * i / 600) for i in range(601)]
for Dpp in (0.015, 0.02, 0.03, 0.05, 0.1, 0.2, 0.3, 0.4, 0.6):
    for Dpn in (Dpp, 1.5 * Dpp, 2 * Dpp):
        for An in (16, 50, 150, 400):
            for rho_e in (10, 100, 1000, 10000):
                for f in (50, 60):
                    X0, Re, De = carson_consts(f, rho_e)
                    a, b = ab(f, rho_e, Dpp, Dpn, gmr(120), IEC['Al'][120], gmr(An), 1e9, True)
                    lim_err = max(lim_err, abs(b.imag / b.real - 4 / math.pi * math.log(De / Dpp)))
                    for rn in rgrid:
                        a, b = ab(f, rho_e, Dpp, Dpn, gmr(120), IEC['Al'][120], gmr(An), rn, True)
                        xr, g = b.imag / b.real, abs(b) / abs(a)
                        if xr >= 13.29:
                            if rn < 1:
                                fail_lo = max(fail_lo, rn)
                            else:
                                fail_hi = min(fail_hi, rn)
                        if 0.047 <= rn <= 1.91:
                            xr_iec = max(xr_iec, xr)
                            g_iec = max(g_iec, g)
                            if g <= 2 and not proved_import(xr, g, b.real / abs(b)):
                                bad_iec += 1
check("C2 multi-earthed neutral at any position up to twice the phase spacing, resistance decoupled from size: for r_n between 0.047 (400 mm2 Cu) and 1.91 ohm/km (16 mm2 Al) the return X/R stays below 13.29, and R16's proved condition holds wherever |b| <= 2|a|",
      fail_lo < 0.047 and fail_hi > 1.91 and bad_iec == 0 and xr_iec < 13.29 and lim_err < 1e-6,
      "X/R >= 13.29 needs r_n <= %.4f or r_n >= %.1f ohm/km; largest X/R in the range %.2f, largest |b|/|a| %.2f; with no neutral b -> Z_m and X/R -> (4/pi) ln(D_e/D_pp) (error %.1e)"
      % (fail_lo, fail_hi, xr_iec, g_iec, lim_err))

print("\n%d/%d checks passed" % (sum(RESULTS), len(RESULTS)))
