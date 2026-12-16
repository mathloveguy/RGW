#!/usr/bin/env python3
"""eu_return.py: checker for EU_RETURN.md (grid-envelopes).

Applies RETURN_PATH.md to every bus of the IEEE European LV Test Feeder v2.

For one three-phase prosumer at bus k (every other load idle) the feeder has no shunt
elements (C1 = C0 = 0, no magnetising branch), and every line code is a symmetric
sequence impedance. Series sequence impedances add, so the prosumer sees exactly
    V_i = s u_i + a I_i + b sum_j I_j,   a = Z1(k),  b = (Z0(k) - Z1(k)) / 3,
with Z1(k), Z0(k) the path sums from the source to k.

Part A  exact rational check of the ordering theorem for either sign of Im b.
Part B  exact rational check of the theorem's hypotheses at every bus (lines only).
Part C  the same with the substation transformer and 11 kV source (floating point).
Part D  floating-point solves of the full model at every bus: corner ordering and limits.

Usage: python3 -I eu_return.py European_LV_Test_Feeder_v2.zip   (standard library only)
"""
import cmath
import csv
import math
import sys
from collections import deque
from fractions import Fraction as Fr
from hashlib import sha256
from math import isqrt, floor, ceil
from zipfile import ZipFile

IEEE = "47fcb8188d958426cdeae225e3b82591c55a97e70e0e65dc6b7ce8e560446ddc"   # same pin as eu_case.py

def sqrt_hi(x, n=1 << 64):
    return Fr(isqrt(ceil(Fr(x) * n * n)) + 1, n)

def sqrt_lo(x, n=1 << 64):
    return Fr(isqrt(floor(Fr(x) * n * n)), n)

checks = []
def check(name, ok, detail=""):
    checks.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f"   ({detail})" if detail else ""))

w3 = cmath.exp(2j * math.pi / 3)
U = (1, w3 ** 2, w3)
def wabs(t, zeta, beta):
    zz = list(U)
    for _ in range(400):
        h = [t[i] / zz[i].conjugate() for i in range(3)]
        S = sum(h)
        zn = [U[i] + zeta * (h[i] + beta * S) for i in range(3)]
        dz = max(abs(zn[i] - zz[i]) for i in range(3)); zz = zn
        if dz < 1e-17:
            break
    return abs(sum(U[i] * zz[i] for i in range(3)))

# ================================================================== Part A
print("Part A: ordering theorem without a sign condition on Im b (exact rationals, |b| <= |a|)")
q = Fr(141, 10000); bb = Fr(1); s3 = sqrt_hi(3)
mu = 1 - Fr(4655, 100000)                             # RETURN_PATH section 2 location radius
rq = q / mu
db = 1 - Fr(1, 2) * (4 + 6 * bb + s3 * bb) * rq
Kb = (s3 / 2) / db
Cx = sqrt_hi((1 + 3 * bb) ** 2 + (1 + bb) ** 2)
KE = Kb * ((2 + 6 * bb) * bb * Kb * rq + 2 * s3 * Cx) / mu ** 3
R0 = Fr(158, 10000)
inj = 2 * (1 + 2 * bb) * R0
Ke = KE / (1 - inj)
mmax = Fr(152, 10000)
c0 = sqrt_lo(1 - 9 * mmax ** 2)
sigma = 5 * mmax / (2 * c0)                           # bracket bound uses |Im b|, either sign
den = (1 + 4 * mmax) * (1 + 3 * mmax) ** 2
print(f"  Ke = {float(Ke):.3f} (as RETURN_PATH), sigma = {float(sigma):.5f}")
cI, cE = Fr(31, 100), Fr(35, 100)
check("imports: cos(arg b) >= 0.31 gives cos - sigma|sin| > Ke q",
      cI - sigma * sqrt_hi(1 - cI ** 2) > Ke * q,
      f"{float(cI - sigma*sqrt_hi(1-cI**2)):.4f} > {float(Ke*q):.4f}; return |X|/R <= {float(sqrt_lo(1/cI**2-1)):.3f}")
check("exports: cos(arg b) >= 0.35 gives cos - sigma|sin| > Ke q den",
      cE - sigma * sqrt_hi(1 - cE ** 2) > Ke * q * den,
      f"{float(cE - sigma*sqrt_hi(1-cE**2)):.4f} > {float(Ke*q*den):.4f}")
import random
rng = random.Random(20261216)
viol = 0
for _ in range(400):
    zeta = cmath.exp(1j * rng.uniform(0, math.pi / 2)); mb = rng.uniform(0.01, 1)
    for c, sign in ((0.31, -1), (0.35, 1)):
        phi = -rng.uniform(0, math.acos(c))              # Im b < 0
        gam = mb * cmath.exp(1j * phi); beta = gam / zeta
        t = sign * rng.uniform(1e-4, float(q))
        one, two = wabs((t, 0, 0), zeta, beta), wabs((t, t, 0), zeta, beta)
        viol += (two <= one) if sign < 0 else (one <= two)
check("floating point: 800 random lines with Im b < 0 inside these thresholds, no violation", viol == 0,
      f"{viol} violations")
print()

# ================================================================== data
if len(sys.argv) != 2:
    sys.exit("Usage: python3 -I eu_return.py European_LV_Test_Feeder_v2.zip")
raw = open(sys.argv[1], "rb").read()
if sha256(raw).hexdigest() != IEEE:
    sys.exit("Expected the IEEE European LV Test Feeder v2 archive (sha256 mismatch)")
z = ZipFile(sys.argv[1])
def rows(name, skip):
    text = z.read("European_LV_CSV/" + name + ".csv").decode("utf-8-sig")
    return list(csv.DictReader(text.splitlines()[skip:]))
codes = {r["Name"]: r for r in rows("LineCodes", 1)}
lines = rows("Lines", 1)
load_bus = sorted({r["Bus"].strip() for r in rows("Loads", 2)}, key=int)
check("archive: 10 line codes, 905 lines, 55 loads on 55 buses",
      len(codes) == 10 and len(lines) == 905 and len(load_bus) == 55)
check("every line is three-phase with zero shunt capacitance",
      all(r["Phases"].strip() == "ABC" for r in lines) and
      all(Fr(c["C1"]) == 0 and Fr(c["C0"]) == 0 and c["nphases"].strip() == "3" for c in codes.values()))

# ================================================================== Part B
print("\nPart B: line codes and path sums (exact rationals; units ohm/km for codes, ohm for buses)")
seq = {n: (Fr(c["R1"]), Fr(c["X1"]), Fr(c["R0"]), Fr(c["X0"])) for n, c in codes.items()}
print("    code          R1     X1     R0     X0  |  Re b    Im b   |b|/|a|  return X/R")
for n, (r1, x1, r0, x0) in sorted(seq.items(), key=lambda kv: kv[0]):
    rb, xb = (r0 - r1) / 3, (x0 - x1) / 3
    ratio = math.hypot(rb, xb) / math.hypot(r1, x1)
    xr = "  -" if rb == 0 and xb == 0 else ("inf" if rb == 0 else f"{float(xb / rb):.3f}")
    print(f"    {n:13s} {float(r1):5.3f} {float(x1):6.4f} {float(r0):6.3f} {float(x0):6.4f} | "
          f"{float(rb):6.4f} {float(xb):7.4f}  {ratio:6.3f}   {xr}")
adj = {}
for r in lines:
    L = Fr(r["Length"]) / 1000
    e = tuple(L * v for v in seq[r["LineCode"]])
    for u, v in ((r["Bus1"].strip(), r["Bus2"].strip()), (r["Bus2"].strip(), r["Bus1"].strip())):
        adj.setdefault(u, []).append((v, e, L))
path = {"1": (Fr(0), Fr(0), Fr(0), Fr(0))}; dist_m = {"1": 0.0}
order = deque(["1"]); n_edges = 0
while order:
    u = order.popleft()
    for v, e, L in adj.get(u, []):
        if v not in path:
            path[v] = tuple(x + y for x, y in zip(path[u], e)); dist_m[v] = dist_m[u] + float(L) * 1000
            order.append(v); n_edges += 1
check("the line graph is a tree rooted at bus 1 spanning all 906 buses",
      len(path) == 906 and n_edges == 905 and len(lines) == 905)

def ab(r1, x1, r0, x0):
    return (r1, x1), ((r0 - r1) / 3, (x0 - x1) / 3)
ok_all = True; worst_cos2 = Fr(1); worst_ratio2 = Fr(0); worst_bus = None
for bus, (r1, x1, r0, x0) in path.items():
    if bus == "1":
        continue
    (ra, xa), (rb, xb) = ab(r1, x1, r0, x0)
    na2, nb2 = ra * ra + xa * xa, rb * rb + xb * xb
    cos2 = rb * rb / nb2
    ok = ra > 0 and xa >= 0 and rb > 0 and xb >= 0 and 0 < nb2 <= na2 and cos2 >= cE ** 2
    ok_all &= ok
    if cos2 < worst_cos2:
        worst_cos2, worst_bus = cos2, bus
    worst_ratio2 = max(worst_ratio2, nb2 / na2)
check("lines only: every bus except the source has Re a > 0, Re b > 0, Im b >= 0, 0 < |b| <= |a|, cos(arg b) >= 0.35",
      ok_all, f"smallest cos(arg b) = {math.sqrt(worst_cos2):.6f} at bus {worst_bus};"
              f" largest |b|/|a| = {math.sqrt(worst_ratio2):.4f}")
lb = [path[b] for b in load_bus]
mx_xr = max(float((x0 - x1) / (r0 - r1)) for (r1, x1, r0, x0) in lb)
print(f"  load buses: return X/R <= {mx_xr:.4f}; |b|/|a| in "
      f"[{min(math.hypot(r0-r1, x0-x1)/3/math.hypot(r1, x1) for (r1, x1, r0, x0) in lb):.3f}, "
      f"{max(math.hypot(r0-r1, x0-x1)/3/math.hypot(r1, x1) for (r1, x1, r0, x0) in lb):.3f}]; "
      f"|a| in [{min(math.hypot(r1, x1) for (r1, x1, _, _) in lb):.4f}, {max(math.hypot(r1, x1) for (r1, x1, _, _) in lb):.4f}] ohm")

# ================================================================== Part C
print("\nPart C: adding the 800 kVA Dyn transformer (R 0.4 %, X 4 %) and the 11 kV source (Isc3 3 kA, X/R 4)")
zb = 0.416 ** 2 / 0.8
ztx = complex(0.004, 0.04) * zb
zsrc = 11000 / (math.sqrt(3) * 3000) * (0.416 / 11) ** 2 * complex(1, 4) / math.sqrt(17)
print(f"  transformer {ztx.real:.6f}+{ztx.imag:.6f}j ohm, source referred to 416 V {zsrc.real:.6f}+{zsrc.imag:.6f}j ohm")
print("  delta primary: zero sequence sees the transformer only, so b gains -zsrc/3")
def ab_tr(p):
    r1, x1, r0, x0 = (float(v) for v in p)
    a = complex(r1, x1) + ztx + zsrc
    b = (complex(r0, x0) + ztx - a) / 3
    return a, b
neg_im = 0; inside = 0; outside = []; minc = 1.0; maxr = 0.0
for bus, p in path.items():
    a, b = ab_tr(p)
    if bus == "1":
        print(f"  bus 1 (transformer terminals): b = {b.real:.6f}{b.imag:+.6f}j ohm, Re b < 0, cos(arg b) = {b.real/abs(b):.4f}")
        continue
    neg_im += b.imag < 0
    c = b.real / abs(b); maxr = max(maxr, abs(b) / abs(a))
    if a.real > 0 and 0 < abs(b) <= abs(a) and c >= 0.35 + 1e-9:
        inside += 1; minc = min(minc, c)
    else:
        outside.append((bus, dist_m[bus], c))
xr_tr = max(abs(ab_tr(path[bu])[1].imag) / ab_tr(path[bu])[1].real for bu in load_bus)
print(f"  load buses: return |X|/R <= {xr_tr:.4f} (Im b < 0 at {sum(ab_tr(path[bu])[1].imag < 0 for bu in load_bus)} of 55)")
print("  buses outside the theorem: " + ", ".join(f"{bu} ({d:.3f} m, cos {c:.3f})" for bu, d, c in outside))
check("with transformer: all buses beyond 1.6 m of cable satisfy 0 < |b| <= |a|, cos(arg b) >= 0.35 (either sign of Im b)",
      inside == 900 and all(d < 1.6 for _, d, _ in outside) and all(dist_m[bu] >= 1.6 for bu in load_bus),
      f"{inside} of 905 buses; smallest cos there {minc:.5f}; largest |b|/|a| {maxr:.4f}; {neg_im} buses with Im b < 0")

# ================================================================== Part D
print("\nPart D: floating-point solves of the full model at every bus (s = 230 V, B = 1 V)")
s, B = 230.0, 1.0
k = 3 * B / s
def limit(pattern, zeta, beta, sign):
    lo, hi = 0.0, 0.0141
    for _ in range(55):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if wabs([sign * mid * x for x in pattern], zeta, beta) < k else (lo, mid)
    return (lo + hi) / 2
def tau_one(G, sign):                                  # RETURN_PATH section 4, exact one-phase limits
    return k * math.sqrt(1 - (G.imag * k) ** 2) + sign * G.real * k * k
summary = {}
for var in ("lines", "transformer"):
    bad = 0; gaps_i = []; gaps_e = []; table = []
    for bus, p in path.items():
        if bus == "1":
            continue
        if var == "lines":
            a = complex(float(p[0]), float(p[1])); b = (complex(float(p[2]), float(p[3])) - a) / 3
        else:
            a, b = ab_tr(p)
        zeta, beta = a / abs(a), b / a
        G1 = (a + b) / abs(a)
        e1, i1 = tau_one(G1, +1), tau_one(G1, -1)
        if True:
            e2 = limit((1, 1, 0), zeta, beta, +1); i2 = limit((1, 1, 0), zeta, beta, -1)
            bad += not (i2 < i1 and e1 < e2)
            gaps_i.append((i1 - i2) / i1); gaps_e.append((e2 - e1) / e1)
            if bus in load_bus:
                table.append((abs(a), bus, e1 * s * s / abs(a), i2 * s * s / abs(a), i1 * s * s / abs(a)))
    summary[var] = (bad, len(gaps_i), min(gaps_i), max(gaps_i), min(gaps_e), max(gaps_e), table)
    check(f"{var}: one phase binds exports and two phases bind imports at all {len(gaps_i)} buses solved", bad == 0,
          f"import gap (1-ph - 2-ph)/1-ph in [{min(gaps_i):.4%}, {max(gaps_i):.4%}],"
          f" export gap in [{min(gaps_e):.4%}, {max(gaps_e):.4%}]")
table = sorted(summary["lines"][6])
print("  per-phase limits at load buses, lines only (W): nearest, median, farthest by |a|")
print("    bus   |a| ohm   export (1-ph, exact)   import (2-ph)   one-phase import would allow")
for row in (table[0], table[len(table) // 2], table[-1]):
    print(f"    {row[1]:>4s}  {row[0]:.5f}   {row[2]:14.1f}          {row[3]:10.1f}        {row[4]:10.1f}")
# The transformer terminals (Re b < 0) for comparison.
a, b = ab_tr(path["1"]); zeta, beta = a / abs(a), b / a
G1 = (a + b) / abs(a)
i1, e1 = tau_one(G1, -1), tau_one(G1, +1)
i2, e2 = limit((1, 1, 0), zeta, beta, -1), limit((1, 1, 0), zeta, beta, +1)
print(f"  bus 1 with transformer (Re b < 0): import 1-ph {i1*s*s/abs(a):.1f} W vs 2-ph {i2*s*s/abs(a):.1f} W;"
      f" export 1-ph {e1*s*s/abs(a):.1f} W vs 2-ph {e2*s*s/abs(a):.1f} W")
check("bus 1 with transformer: both orderings reverse (one phase binds imports, two phases bind exports)",
      i1 < i2 and e2 < e1)
print(f"\nAll checks: {sum(checks)}/{len(checks)} pass")
