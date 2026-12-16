#!/usr/bin/env python3
"""signed_return.py: checker for SIGNED_RETURN.md (grid-envelopes).

Which mixed corner sets the symmetric signed cap on a general line
    V_i = s u_i + a I_i + b sum_j I_j,   complex a, b,  0 < |b| <= |a|.
With zeta = a/|a|, beta = b/a, gamma = b/|a| and normalized powers t_i = |a| P_i / s^2,
the offset form y_i = conj(u_i) z_i solves  y_i = 1 + c conj(u_i) + zeta t_i / conj(y_i),
c = zeta beta S,  S = sum_i t_i u_i / conj(y_i),  and the imbalance is w = sum_i u_i^2 y_i.
"EII" is t = tau (1, -1, -1) (one export, two imports), "EEI" is t = -tau (1, -1, -1).

Part A  exact rational arithmetic: the constants of SIGNED_RETURN.md sections 4-6,
        Delta* < 0.0315, the lower bound g on |w| and the threshold at the cap.
Part B  floating point: every lemma bound on random lines, the exact identities, the sign
        rule and its converse, the exact ties, the width of the undecided band, reference caps.
Part C  (optional) every bus of the IEEE European LV Test Feeder v2, as in EU_RETURN.md.

Usage: python3 -I signed_return.py [European_LV_Test_Feeder_v2.zip]   (standard library only)
"""
import cmath
import csv
import math
import random
import sys
from collections import deque
from fractions import Fraction as Fr
from hashlib import sha256
from math import isqrt, floor, ceil
from zipfile import ZipFile

IEEE = "47fcb8188d958426cdeae225e3b82591c55a97e70e0e65dc6b7ce8e560446ddc"   # same pin as eu_case.py

def sqrt_lo(x, n=1 << 64):
    return Fr(isqrt(floor(Fr(x) * n * n)), n)

checks = []
def check(name, ok, detail=""):
    checks.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f"   ({detail})" if detail else ""))

# ================================================================== Part A
print("Part A: constants of the proof (exact rationals)")
q = Fr(141, 10000)
def Lam(x):                                   # section 4, Lemma 1: |y_i - 1| <= Lam(x)|tau| if |y_i - 1| <= x
    return (3 + x) / (1 - x)
x = Fr(7, 100); x0 = Fr(7, 100)               # RETURN_PATH section 2: the root lies in ||z - u|| <= 0.07
for _ in range(4):
    x, x0 = q * Lam(x), q / (1 - x0)
lam, lam0 = Lam(x), 1 / (1 - x0)
m, m0 = 1 - lam * q, 1 - lam0 * q
sig1 = 2 + 3 * lam * q / m
e2, e20 = lam / m, lam0 / m0
e3, e30 = e2 + lam ** 2 / m, e20 + lam0 ** 2 / m0
s1 = 2 * sig1 + 3 * e3 * q
KS = 2 * s1 + 3 * e3
rg = lam ** 2 / m + lam0 ** 2 / m0 + lam * lam0 / (m * m0)
G = 1 / (m * m0)
KP = 2 * s1 + 3 * e2 + 3 * e20 + 3 * rg + 3 * G ** 3 / (1 - G ** 2 * q ** 2)
kphi = 6 * (e2 + e20 + rg) + 3 * (lam + lam0 + rg * q) ** 2
Kq = 8 + 3 * sig1 + (kphi + 3 * G ** 4 / (1 - G ** 2 * q ** 2)) * q
K5, K6 = 4 + KS * q, 10 + KP * q
K4 = sig1 * Kq + 2 * KP + KS + K5 * K6
K3 = sig1 * Kq * q + 2 * K6 + K5 + (4 * KP + 10 * KS + KS * KP * q) * q ** 2
Dstar = q ** 2 * (e30 + K4 * (1 + e30 * q ** 2) / 2 + K3 * (2 + K4 * q ** 2) / 4)
g_low = 1 - e30 * q ** 2 - sig1 / 2 * q * (1 + K6 * q + Kq * q ** 2)
const = dict(lam=lam, lam0=lam0, m=m, m0=m0, sig1=sig1, e2=e2, e3=e3, e20=e20, e30=e30, s1=s1, KS=KS,
             rg=rg, G=G, KP=KP, kphi=kphi, Kq=Kq, K5=K5, K6=K6, K4=K4, K3=K3, Dstar=Dstar, g=g_low)
print("  " + ", ".join(f"{n} = {float(v):.6g}" for n, v in const.items()))
check("a priori radii stay below 1 and G q < 1", x < 1 and x0 < 1 and m > 0 and m0 > 0 and G * q < 1,
      f"x4 = {float(x):.6f}, lambda q = {float(lam*q):.6f}, G q = {float(G*q):.6f}")
check("Delta* < 0.0315 (theorem threshold on cos(arg b), return X/R < 31.7)", Dstar < Fr(315, 10000),
      f"Delta* = {float(Dstar):.6f}; cos > 0.0315 iff X/R < {float(sqrt_lo(1/Fr(315,10000)**2 - 1)):.3f}")
check("lower bound |w| >= 2 g |tau| on both mixed classes with g > 0.98", g_low > Fr(98, 100),
      f"g = {float(g_low):.6f}")
thr = {}
for s_volt in (220, 230):
    k = Fr(3, s_volt)                          # B = 1 V
    tstar = k / (2 * g_low)
    thr[s_volt] = Dstar * (tstar / q) ** 2
    check(f"cap at s = {s_volt} V, B = 1 V: tau* <= k/(2g) <= q, cap-level threshold "
          f"{float(thr[s_volt]):.5f} < 0.0078", tstar <= q and thr[s_volt] < Fr(78, 10000),
          f"tau* <= {float(tstar):.6f}; decided for return X/R < {float(sqrt_lo(1/thr[s_volt]**2 - 1)):.1f}")

# exact identities in Z[omega]: elements (p, r) mean p + r*omega with omega^2 = -1 - omega
def mul(x1, x2):
    (p1, r1), (p2, r2) = x1, x2
    return (p1 * p2 - r1 * r2, p1 * r2 + r1 * p2 - r1 * r2)
def add(*xs):
    return (sum(x_[0] for x_ in xs), sum(x_[1] for x_ in xs))
def conj(x1):
    return (x1[0] - x1[1], -x1[1])
def sc(c_, x1):
    return (c_ * x1[0], c_ * x1[1])
uz = [(1, 0), (-1, -1), (0, 1)]               # u = (1, omega^2, omega)
vz = (1, -1, -1)
check("identities: sum u = sum u^2 = 0, sum v u = sum v u^2 = 2, sum v = -1, u^3 = 1, sum u conj(u) = 3",
      add(*uz) == (0, 0) and add(*[mul(x_, x_) for x_ in uz]) == (0, 0)
      and add(*[sc(vz[i], uz[i]) for i in range(3)]) == (2, 0)
      and add(*[sc(vz[i], mul(uz[i], uz[i])) for i in range(3)]) == (2, 0) and sum(vz) == -1
      and all(mul(mul(x_, x_), x_) == (1, 0) for x_ in uz)
      and add(*[mul(x_, conj(x_)) for x_ in uz]) == (3, 0))
check("symmetries: u_i = omega^2 u_(i-1) (rotation) and conj(u) = u with phases 2, 3 swapped (reversal)",
      all(mul((-1, -1), uz[i - 1]) == uz[i] for i in range(3))
      and [conj(x_) for x_ in uz] == [uz[0], uz[2], uz[1]])

# ================================================================== Part B
print("\nPart B: floating-point checks of the full model")
W = cmath.exp(2j * math.pi / 3)
U = (1, W * W, W); V = (1, -1, -1)
C = {n: float(v) for n, v in const.items()}
qf = float(q)

def solve(t, zeta, beta):
    y = [1 + 0j] * 3
    for _ in range(100):
        S = sum(t[i] * U[i] / y[i].conjugate() for i in range(3)); c = zeta * beta * S
        yn = [1 + c * U[i].conjugate() + zeta * t[i] / y[i].conjugate() for i in range(3)]
        d = max(abs(yn[i] - y[i]) for i in range(3)); y = yn
        if d < 1e-17:
            break
    S = sum(t[i] * U[i] / y[i].conjugate() for i in range(3))
    return y, S, zeta * beta * S

def wof(y):
    return sum(U[i] ** 2 * y[i] for i in range(3))

def Gcls(tau, zeta, beta):                    # |w| at t = tau (1, -1, -1)
    return abs(wof(solve([tau * v for v in V], zeta, beta)[0]))

def D(tau, zeta, beta):                       # EII minus EEI
    return Gcls(tau, zeta, beta) - Gcls(-tau, zeta, beta)

def line(zeta, beta):
    return zeta, beta, zeta * beta            # zeta, beta, gamma = b/|a|

rng = random.Random(20261216)
ratio = {}
def upd(key, val):
    ratio[key] = max(ratio.get(key, 0.0), val)
for trial in range(2500):
    zeta = cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    mb = 1.0 if trial % 2 == 0 else rng.uniform(1e-3, 1)
    beta = mb * cmath.exp(1j * rng.uniform(-math.pi, math.pi)); gam = zeta * beta
    T = qf if trial % 5 == 0 else rng.uniform(5e-4, qf)
    res = {}
    for tau in (T, -T):
        t = [tau * v for v in V]
        y, S, c = solve(t, zeta, beta); y0, _, _ = solve(t, zeta, 0)
        a_ = abs(tau)
        upd("lam", max(abs(yy - 1) for yy in y) / a_ / C["lam"])
        upd("lam0", max(abs(yy - 1) for yy in y0) / a_ / C["lam0"])
        upd("sig1", abs(S) / a_ / C["sig1"])
        for i in range(3):
            eps = y[i] - 1
            upd("e2", abs(eps - (zeta * t[i] + c * U[i].conjugate())) / a_ ** 2 / C["e2"])
            upd("e3", abs(eps - (zeta * t[i] + c * U[i].conjugate() - tau ** 2
                                 - zeta * c.conjugate() * t[i] * U[i])) / a_ ** 3 / C["e3"])
            upd("e20", abs((y0[i] - 1) - zeta * t[i]) / a_ ** 2 / C["e20"])
            upd("e30", abs((y0[i] - 1) - (zeta * t[i] - tau ** 2)) / a_ ** 3 / C["e30"])
        upd("s1", abs(S - 2 * tau) / a_ ** 2 / C["s1"])
        upd("KS", abs(S - 2 * tau + 4 * gam.conjugate() * tau ** 2) / a_ ** 3 / C["KS"])
        g = [zeta * t[i] / (y[i].conjugate() * y0[i].conjugate()) for i in range(3)]
        Sig = sum(g[i] / (1 - abs(g[i]) ** 2) for i in range(3))
        Q = sum(U[i] / (1 - abs(g[i]) ** 2) for i in range(3))
        upd("KP", abs(Sig + zeta * tau + (6 + 4 * zeta * gam.conjugate()) * tau ** 2) / a_ ** 3 / C["KP"])
        phi = [1 / (abs(y[i]) ** 2 * abs(y0[i]) ** 2) for i in range(3)]
        upd("kphi", abs(sum(U[i] * phi[i] for i in range(3)) + 8 * zeta.real * tau + 3 * c) / a_ ** 2 / C["kphi"])
        upd("Kq", abs(Q) / a_ ** 3 / C["Kq"])
        w, w0 = wof(y), wof(y0); dl = w - w0
        upd("identity delta = cQ - conj(c) Sigma (x1e-15)", abs(dl - (c * Q - c.conjugate() * Sig)) / 1e-15)
        upd("g (lower bound on |w|/(2|tau|), inverted)", 2 * a_ * C["g"] / abs(w))
        res[tau > 0] = (w, w0, dl)
    (wp, w0p, dp), (wm, w0m, dm) = res[True], res[False]
    de, do = (dp + dm) / 2, (dp - dm) / 2
    wo, we = (wp - wm) / 2, (wp + wm) / 2
    upd("W0 odd (x1e-15)", abs(w0p + w0m) / 1e-15)
    upd("K4", abs(de - 2 * zeta * gam.conjugate() * T ** 2) / (mb * T ** 4) / C["K4"])
    upd("K3", abs(do) / (mb * T ** 3) / C["K3"])
    upd("epsW", abs(w0p / (2 * zeta * T) - 1) / T ** 2 / C["e30"])
    lhs = abs(wp) ** 2 - abs(wm) ** 2
    upd("identity |w+|^2 - |w-|^2 = 4 Re(conj(w_odd) w_even) (x1e-17)",
        abs(lhs - 4 * (wo.conjugate() * we).real) / 1e-17)
    upd("Delta", abs(lhs / (16 * mb * T ** 3) - math.cos(cmath.phase(gam))) / (T ** 2 / qf ** 2) / C["Dstar"])
ident = {k_: v_ for k_, v_ in ratio.items() if k_.startswith(("identity", "W0"))}
bnd = {k_: v_ for k_, v_ in ratio.items() if k_ not in ident}
print("  largest ratio actual/bound over 2,500 random lines (every angle of a and b, |beta| <= 1, tau = +-T):")
print("    " + ", ".join(f"{k_}: {v_:.4f}" if v_ < 0.9999 else f"{k_}: {v_:.10f}" for k_, v_ in bnd.items()))
check("every lemma bound holds on all samples (all ratios <= 1)", all(v_ <= 1 for v_ in bnd.values()),
      "lam0, e20, e30 are nearly attained for some angles of a")
check("exact identities hold to rounding", all(v_ < 10 for v_ in ident.values()),
      ", ".join(f"{k_}: {v_:.2f}" for k_, v_ in ident.items()))

# sign rule and its converse
bad = 0; bad_cap = 0; n_cap = 0
kf = 3 / 230; tcap = kf / (2 * C["g"])
for trial in range(1500):
    zeta = cmath.exp(1j * rng.uniform(-math.pi, math.pi)); mb = rng.uniform(0.01, 1)
    cth = rng.choice((-1, 1)) * rng.uniform(float(Dstar) + 1e-9, 1)
    phb = rng.choice((-1, 1)) * math.acos(cth)
    gam = mb * cmath.exp(1j * phb); beta = gam / zeta
    tau = rng.uniform(1e-4, qf)
    bad += (D(tau, zeta, beta) > 0) != (cth > 0)
    cth2 = rng.choice((-1, 1)) * rng.uniform(float(thr[230]) + 1e-9, float(Dstar))
    phb2 = rng.choice((-1, 1)) * math.acos(cth2)
    beta2 = mb * cmath.exp(1j * phb2) / zeta
    tau2 = rng.uniform(1e-4, tcap); n_cap += 1
    bad_cap += (D(tau2, zeta, beta2) > 0) != (cth2 > 0)
check("1,500 random lines with |cos(arg b)| > Delta*, tau in (0, q]: sign(D) = sign(Re b)", bad == 0,
      f"{bad} violations")
check(f"1,500 more with |cos(arg b)| in ({float(thr[230]):.5f}, Delta*), tau <= k/(2g) at 230 V: sign(D) = sign(Re b)",
      bad_cap == 0, f"{bad_cap} violations")

# exact ties
tie = 0.0
for _ in range(200):
    zeta = cmath.exp(1j * rng.uniform(-math.pi, math.pi)); tau = rng.uniform(1e-4, qf)
    tie = max(tie, abs(D(tau, zeta, 0)))
    zl = rng.choice((1j, -1j)); bl = rng.uniform(-1, 1)          # lossless: zeta = +-i, beta real
    tie = max(tie, abs(D(tau, zl, bl)))
    mb = rng.uniform(0.01, 1); zeta2 = cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    beta2 = mb * cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    tie = max(tie, abs(D(tau, zeta2, beta2) + D(tau, -zeta2.conjugate(), beta2.conjugate())))
check("exact ties: D = 0 for b = 0 and for lossless lines; D(zeta, beta) = -D(-conj zeta, conj beta)",
      tie < 1e-14, f"largest |residual| {tie:.1e} on 600 cases")

# leading order and parity
fit = 0.0
for _ in range(20):
    zeta = cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    beta = rng.uniform(0.1, 1) * cmath.exp(1j * rng.uniform(-math.pi, math.pi)); gam = zeta * beta
    h = 2e-3
    c2 = (D(h, zeta, beta) / h ** 2 * 4 - D(2 * h, zeta, beta) / (2 * h) ** 2) / 3   # removes the tau^2 term of D/tau^2
    fit = max(fit, abs(c2 - 4 * gam.real) / abs(gam))
check("leading term: D = 4 Re(gamma) tau^2 + O(tau^4) (Richardson fit on 20 lines)", fit < 1e-4,
      f"largest relative error {fit:.1e}")

# width of the undecided band: roots of D in cos(arg b) at |beta| in {0.1, 0.5, 1}
def root_cos(tau, zeta, mb, sgn):
    def f(cv):
        return D(tau, zeta, mb * cmath.exp(1j * sgn * math.acos(cv)) / zeta)
    lo, hi = -float(Dstar), float(Dstar)
    flo, fhi = f(lo), f(hi)
    if not (flo < 0 < fhi):
        return None
    for _ in range(45):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    return (lo + hi) / 2
band = {}
for tau, label in ((qf, "tau = q"), (kf / 2, "tau = k/2 at 230 V")):
    worst = 0.0; ok = True
    for j in range(24):
        zeta = cmath.exp(1j * (-math.pi + j * math.pi / 12))
        for mb in (0.1, 0.5, 1.0):
            for sgn in (1, -1):
                r_ = root_cos(tau, zeta, mb, sgn)
                ok &= r_ is not None
                if r_ is not None:
                    worst = max(worst, abs(r_))
    band[label] = (ok, worst)
check("the sign change of D always lies inside the proved band (144 sweeps each at tau = q and tau = k/2)",
      all(v_[0] for v_ in band.values()),
      "; ".join(f"{k_}: true band |cos(arg b)| <= {v_[1]:.5f}" for k_, v_ in band.items()))

# reference signed caps
print("  signed caps, s = 230 V, B = 1 V, watts per phase; the class that reaches B first binds:")
def cap(a, b, s_volt=230.0, B=1.0):
    k = 3 * B / s_volt; zeta = a / abs(a); beta = b / a
    lo, hi = 0.0, qf
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if max(Gcls(mid, zeta, beta), Gcls(-mid, zeta, beta)) < k else (lo, mid)
    L = (lo + hi) / 2
    other = []
    for sg in (1, -1):
        l2, h2 = 0.0, qf
        for _ in range(60):
            md = (l2 + h2) / 2
            l2, h2 = (md, h2) if Gcls(sg * md, zeta, beta) < k else (l2, md)
        other.append((l2 + h2) / 2 * s_volt ** 2 / abs(a))
    dd = D(L, zeta, beta)
    return L * s_volt ** 2 / abs(a), ("EII" if dd > 1e-14 else "EEI" if dd < -1e-14 else "tie"), other, dd
rows = [("R1, rho = 1 (SIGNED.md)", 0.4, 0.4),
        ("R1, rho = 0 (decoupled)", 0.4, 0.0),
        ("REACTANCE, r = 0.4, X/R = 0.25, rho = 1", complex(0.4, 0.1), complex(0.4, 0.1)),
        ("REACTANCE, r = 0.4, X/R = 0.5, rho = 1", complex(0.4, 0.2), complex(0.4, 0.2)),
        ("REACTANCE, r = 0.4, X/R = 1, rho = 1", complex(0.4, 0.4), complex(0.4, 0.4))]
def ang(xr):
    return math.pi / 2 if xr == math.inf else math.atan(xr)
for px, rx in ((3, 3), (3, 0), (30, 30), (0, 100), (0, math.inf), (math.inf, math.inf), (0, -1)):
    a_ = 0.4 * cmath.exp(1j * ang(px))
    b_ = (0.4 * cmath.exp(1j * ang(abs(rx)))) * (-1 if rx < 0 else 1)
    nm = "inf" if px == math.inf else px
    rnm = "inf" if rx == math.inf else ("R < 0" if rx < 0 else rx)
    rows.append((f"|a| = |b| = 0.4, phase X/R = {nm}, return X/R = {rnm}", a_, b_))
print("    line                                              cos(arg b)   cap (W)        binds   EII alone / EEI alone")
results = {}
for name, a_, b_ in rows:
    P, who, other, dd = cap(complex(a_), complex(b_))
    cb = 0.0 if b_ == 0 else (complex(b_).real / abs(b_))
    results[name] = (P, who, cb)
    print(f"    {name:50s} {cb:8.4f}   {P:13.5f}   {who:4s}   {other[0]:.5f} / {other[1]:.5f}")
check("R1 rho = 1 reproduces SIGNED.md's 856.600450240132 W and rho = 0 its 862.426627313883 W",
      abs(results[rows[0][0]][0] - 856.600450240132) < 1e-6 and abs(results[rows[1][0]][0] - 862.426627313883) < 1e-6)
check("REACTANCE's floating signed caps 831.22582 / 766.81864 / 607.11359 W are reproduced, now with EII proved to bind",
      all(abs(results[rows[i][0]][0] - v_) < 1e-5 for i, v_ in ((2, 831.22582), (3, 766.81864), (4, 607.11359)))
      and all(results[rows[i][0]][1] == "EII" for i in (0, 2, 3, 4)))
check("every reference line with cos(arg b) above the cap-level threshold is bound by EII, and the line with Re b < 0 by EEI",
      all(r_[1] == "EII" for r_ in results.values() if r_[2] > float(thr[230]))
      and all(r_[1] == "EEI" for r_ in results.values() if r_[2] < -float(thr[230])))

# ================================================================== Part C
if len(sys.argv) < 2:
    print("\nPart C skipped (give the IEEE European LV Test Feeder v2 zip to run it)")
else:
    print("\nPart C: every bus of the IEEE European LV Test Feeder v2 (as EU_RETURN.md)")
    raw = open(sys.argv[1], "rb").read()
    if sha256(raw).hexdigest() != IEEE:
        sys.exit("Expected the IEEE European LV Test Feeder v2 archive (sha256 mismatch)")
    z = ZipFile(sys.argv[1])
    def rows_csv(name, skip):
        text = z.read("European_LV_CSV/" + name + ".csv").decode("utf-8-sig")
        return list(csv.DictReader(text.splitlines()[skip:]))
    codes = {r["Name"]: r for r in rows_csv("LineCodes", 1)}
    lines = rows_csv("Lines", 1)
    load_bus = sorted({r["Bus"].strip() for r in rows_csv("Loads", 2)}, key=int)
    seq = {n: (Fr(c_["R1"]), Fr(c_["X1"]), Fr(c_["R0"]), Fr(c_["X0"])) for n, c_ in codes.items()}
    adj = {}
    for r in lines:
        Lk = Fr(r["Length"]) / 1000
        e = tuple(Lk * v_ for v_ in seq[r["LineCode"]])
        for u_, v_ in ((r["Bus1"].strip(), r["Bus2"].strip()), (r["Bus2"].strip(), r["Bus1"].strip())):
            adj.setdefault(u_, []).append((v_, e, Lk))
    path = {"1": (Fr(0),) * 4}; dist_m = {"1": 0.0}; order = deque(["1"])
    while order:
        u_ = order.popleft()
        for v_, e, Lk in adj.get(u_, []):
            if v_ not in path:
                path[v_] = tuple(x_ + y_ for x_, y_ in zip(path[u_], e)); dist_m[v_] = dist_m[u_] + float(Lk) * 1000
                order.append(v_)
    check("feeder: 905 lines, a tree on 906 buses, 55 load buses", len(lines) == 905 and len(path) == 906
          and len(load_bus) == 55)
    zb = 0.416 ** 2 / 0.8
    ztx = complex(0.004, 0.04) * zb
    zsrc = 11000 / (math.sqrt(3) * 3000) * (0.416 / 11) ** 2 * complex(1, 4) / math.sqrt(17)
    def ab_var(p, var):
        r1, x1, r0, x0 = (float(v_) for v_ in p)
        a_ = complex(r1, x1); z0 = complex(r0, x0)
        if var == "transformer":
            a_ = a_ + ztx + zsrc; z0 = z0 + ztx
        return a_, (z0 - a_) / 3
    # lines only, exact: Re b > 0 and cos(arg b) > Delta* with |b| <= |a| at every bus but the source
    okx = True
    for bus, (r1, x1, r0, x0) in path.items():
        if bus == "1":
            continue
        ra, xa, rb, xb = r1, x1, (r0 - r1) / 3, (x0 - x1) / 3
        okx &= rb > 0 and rb * rb + xb * xb <= ra * ra + xa * xa and rb * rb > Dstar ** 2 * (rb * rb + xb * xb)
    check("lines only (exact rationals): every bus has |b| <= |a| and cos(arg b) > Delta*, so EII binds at all 905 buses", okx)
    sample = {}
    for var in ("lines", "transformer"):
        cls = {"EII": 0, "EEI": 0, "band": 0}; agree = 0; tot = 0; notes = []; ratio_ok = True
        for bus, p in path.items():
            if var == "lines" and bus == "1":
                continue
            a_, b_ = ab_var(p, var)
            ratio_ok &= abs(b_) <= abs(a_) and abs(b_) > 0
            cb = b_.real / abs(b_)
            who = "EII" if cb > float(thr[230]) else "EEI" if cb < -float(thr[230]) else "band"
            cls[who] += 1
            zeta, beta = a_ / abs(a_), b_ / a_
            dd = D(kf / 2, zeta, beta); tot += 1
            agree += (who == "band") or ((dd > 0) == (who == "EII"))
            if var == "transformer" and (cb < 0.35 or bus == "1"):
                notes.append(f"{bus} ({dist_m[bus]:.3f} m, cos {cb:+.3f} -> {who})")
        check(f"{var}: 0 < |b| <= |a| at every bus; classes at the 230 V cap: {cls}; float D at tau = k/2 agrees at {agree}/{tot}",
              ratio_ok and agree == tot and cls["band"] == 0)
        if notes:
            print("    buses with cos(arg b) < 0.35: " + ", ".join(notes))
    print("  signed caps (s = 230 V, B = 1 V), floating point:")
    lb = sorted(load_bus, key=lambda bu: abs(ab_var(path[bu], "lines")[0]))
    picks = [("lines", lb[0]), ("lines", lb[len(lb) // 2]), ("lines", lb[-1]), ("transformer", lb[0]),
             ("transformer", lb[-1]), ("transformer", "1")]
    eu_caps = {}
    for var, bu in picks:
        a_, b_ = ab_var(path[bu], var)
        P, who, other, dd = cap(a_, b_)
        eu_caps[(var, bu)] = (P, who)
        print(f"    {var:11s} bus {bu:>4s}  |a| {abs(a_):.5f} ohm  cos(arg b) {b_.real/abs(b_):+.4f}  cap {P:10.2f} W  "
              f"binds {who}  (EII alone {other[0]:.2f}, EEI alone {other[1]:.2f})")
    check("bus 1 with transformer (Re b < 0): EEI (two exports, one import) binds; every load bus: EII binds",
          eu_caps[("transformer", "1")][1] == "EEI" and all(v_[1] == "EII" for k_, v_ in eu_caps.items() if k_[1] != "1"))

print(f"\nAll checks: {sum(checks)}/{len(checks)} pass")
