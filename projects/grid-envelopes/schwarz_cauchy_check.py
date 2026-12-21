#!/usr/bin/env python3
"""Independent check of the Schwarz-plus-Cauchy step and its constants.

Covers PHASE_ORDER Theorem 1 (a)-(d), REDUCED_NEUTRAL Theorem 1' (a)-(d),
REDUCED_NEUTRAL Proposition 2 and the polydisc constants of SIGNED_NEUTRAL
section 3. It does not reuse the exact series code of phase_order.py or
reduced_neutral.py. See SCHWARZ_CAUCHY.md. Two parts:

A. Exact rational recomputation of every stated constant from its formula.
B. Numerical tests on the complexified model itself: the fixed point is
   solved at complex t with beta* independent of beta, so the polydisc bound
   |N| <= M_N, the double zero in beta, the Cauchy bound |K| <= M_N on |t| = T
   and the Taylor coefficients N_4, N_5, |N_n| <= A_n |beta|^2 are measured
   directly (Taylor coefficients by FFT on a circle in the complex t plane).
   A lambda-scaling test checks the double zero of step (c) at complex t,
   with a negative control. Proposition 2's three derivative bounds are
   sampled with Cauchy-integral derivatives of the same holomorphic extension.

Run: python3 schwarz_cauchy_check.py (about 25 s).

Standard library plus numpy. Prints PASS/FAIL per check, exits 1 on any FAIL.
"""
import cmath
import math
import random
import sys
from fractions import Fraction as Fr

import numpy as np

FAILS = []


def check(label, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + label + (f"  [{detail}]" if detail else ""))
    if not ok:
        FAILS.append(label)


# ---------------------------------------------------------------------------
# Part A. Exact constants
# ---------------------------------------------------------------------------
print("Part A: exact rational recomputation of the stated constants")


def theorem_constants(T, rho, R, n_active_w=(1, 2)):
    """(image radius, Lipschitz, |F| bound, |L| bound) for the complexified map."""
    img = (1 + 2 * rho) * T / (1 - R)
    lip = (1 + 2 * rho) * T / (1 - R) ** 2
    F = sum(n * n for n in n_active_w) * T ** 2 / (1 - R) ** 2
    P = 1 / (1 - R) ** 2
    L = 2 * T ** 3 * P ** 2 * rho * (1 + 2 * T * P) / (1 - T ** 2 * P ** 2)
    return img, lip, F, L


ROUNDED_WRONG_WAY = []


def stated(label, exact, text, kind):
    """The text prints `text`; check it is `exact` rounded to its digits, and note if it falls on the wrong side.

    kind is 'upper' when the text uses the number as an upper bound and 'lower' for a lower bound.
    """
    digits = len(text.split(".")[1]) if "." in text else 0
    printed, unit = Fr(text), Fr(1, 10 ** digits)
    nearest = abs(printed - exact) <= unit / 2
    safe = (kind == "upper" and 0 <= printed - exact < unit) or (kind == "lower" and 0 <= exact - printed < unit)
    ok = nearest or safe
    wrong = (kind == "upper" and printed < exact) or (kind == "lower" and printed > exact)
    if wrong:
        ROUNDED_WRONG_WAY.append(f"{label}: printed {text}, exact {float(exact):.7g}")
    check(f"{label} = {text} (the exact value to the printed digits)", ok, f"{float(exact):.7g}")


def eta(t, m, A, MN, T):
    s = sum(A[n - 4] * t ** (n - 4) for n in range(m, 12))
    return s + MN * (t / T) ** 12 / ((1 - t / T) * t ** 4)


# PHASE_ORDER Theorem 1
T, rho, R = Fr(69, 1000), Fr(101, 100), Fr(3, 10)
img, lip, F, L = theorem_constants(T, rho, R)
check("PO (a) the complexified map sends the polydisc into itself: (1+2rho)T/(1-R) <= R", img <= R, f"{float(img):.6f}")
check("PO (a) and contracts: (1+2rho)T/(1-R)^2 < 1", lip < 1, f"{float(lip):.6f}")
stated("PO (a) image radius", img, "0.2977", "upper")
stated("PO (a) Lipschitz constant", lip, "0.4253", "upper")
stated("PO (b) |F| bound 5T^2/(1-R)^2", F, "0.04858", "upper")
stated("PO (b) |L| bound", L, "0.00362", "upper")
MN = Fr(5220, 100000)
check("PO (b) M_N = 0.05220 >= |F| + |L| (the value used in the proof)", F + L <= MN, f"|F|+|L| = {float(F + L):.7f}")
A_PO = [3, 52, 438, 3240, 23319, 165760, 1171898, 8289688]
q = Fr(141, 10000)
for tt, m, txt in [(q, 5, "0.8392"), (q, 6, "0.1060"), (Fr(3, 230), 5, "0.7653"), (Fr(3, 230), 6, "0.0871")]:
    stated(f"PO eta_{m}({float(tt):.6f})", eta(tt, m, A_PO, MN, T), txt, "upper")

# REDUCED_NEUTRAL Theorem 1'
T, rhoS, R = Fr(488, 10000), Fr(202, 100), Fr(44, 100)
img, lip, F, L = theorem_constants(T, rhoS, R)
check("RN (a) the complexified map sends the polydisc into itself", img <= R, f"{float(img):.6f}")
check("RN (a) and contracts", lip < 1, f"{float(lip):.6f}")
stated("RN (a) image radius", img, "0.4392", "upper")
stated("RN (a) Lipschitz constant", lip, "0.7843", "upper")
stated("RN (b) |F| bound", F, "0.03797", "upper")
stated("RN (b) |L| bound", L, "0.00642", "upper")
MN_RN = F + L  # what (b) establishes; reduced_neutral.py uses this exact value
stated("RN (b) M_N = |F| + |L|", MN_RN, "0.04438", "upper")
stated("RN (c) M_N / rho_S^2", MN_RN / rhoS ** 2, "0.01088", "upper")
A_RN = [3, 80, 819, 7512, 75276, 776924, 7970347, 82462232]
qr = Fr(145, 10000)
for tt, m, txt in [(qr, 5, "1.5248"), (qr, 6, "0.3648"), (Fr(3, 230), 5, "1.2702"), (Fr(3, 230), 6, "0.2267"),
                   (Fr(3, 220), 5, "1.3642"), (Fr(3, 220), 6, "0.2733")]:
    stated(f"RN eta_{m}({float(tt):.6f})", eta(tt, m, A_RN, MN_RN / rhoS ** 2, T), txt, "upper")
tail_share = float((MN_RN / rhoS ** 2) * (qr / T) ** 12 / ((1 - qr / T) * qr ** 4) / eta(qr, 5, A_RN, MN_RN / rhoS ** 2, T))
print(f"     note: the Cauchy tail is {100 * tail_share:.1f}% of RN eta_5(q)")

# REDUCED_NEUTRAL Proposition 2
r, qp, b = Fr(816, 10000), Fr(145, 10000), Fr(2)
d = 1 / (1 - r)
K = 1 + 3 * b
Sm = K * d / (1 - K * qp * d ** 2)
H = d + qp * d ** 2 * Sm
wp = 1 / (1 + r) - qp * d ** 2 * Sm
mj = (d + b * H) / (1 - qp * d ** 2)
ml = b * H / (1 - qp * d ** 2)
wpp = (2 * d ** 2 * mj + 2 * qp * d ** 3 * (mj ** 2 + 2 * ml ** 2)) / (1 - K * qp * d ** 2)
w = 2 * qp + 3 * qp * r * d
curv = 2 * wp ** 2 - 2 * w * wpp
check("P2 the chain closes: 2|w'|^2 - 2|w||w''| > 0 with exact bounds", curv > 0, f"{float(curv):.6f}")
stated("P2 |w'| lower bound", wp, "0.7756", "lower")
stated("P2 |w''| upper bound", wpp, "10.876", "upper")
stated("P2 |w| upper bound", w, "0.03286", "upper")
stated("P2 (|w|^2)'' lower bound", curv, "0.4882", "lower")

# SIGNED_NEUTRAL section 3 polydiscs
for rho_s, Ts in [(Fr(1), Fr(620, 10000)), (Fr(3, 2), Fr(450, 10000)), (Fr(2), Fr(353, 10000))]:
    Rs = Fr(46, 100)
    img_s = (1 + 3 * rho_s) * Ts / (1 - Rs)
    lip_s = (1 + 3 * rho_s) * Ts / (1 - Rs) ** 2
    check(f"SN rho = {float(rho_s)}: (1+3rho)T/(1-R) < R and (1+3rho)T/(1-R)^2 < 0.86", img_s < Rs and lip_s < Fr(86, 100),
          f"{float(img_s):.5f}, {float(lip_s):.5f}")

# ---------------------------------------------------------------------------
# Part B. The complexified model, numerically
# ---------------------------------------------------------------------------
print("\nPart B: complexified fixed point at complex t and independent beta*")
om = cmath.exp(2j * math.pi / 3)
U = np.array([1, om ** 2, om])
UB = np.conj(U)


def fixed_point(t, zeta, beta, betas, iters=400):
    """Complexified offset form: y_i = 1 + c ub_i + zeta t_i / ys_i, ys_i = 1 + cs u_i + zetab t_i / y_i."""
    t = np.asarray(t, dtype=complex)
    zb = 1 / zeta
    y = np.ones(3, complex)
    ys = np.ones(3, complex)
    for _ in range(iters):
        c = zeta * beta * np.sum(t * U / ys)
        cs = zb * betas * np.sum(t * UB / y)
        yn = 1 + c * UB + zeta * t / ys
        ysn = 1 + cs * U + zb * t / y
        delta = max(np.max(np.abs(yn - y)), np.max(np.abs(ysn - ys)))
        y, ys = yn, ysn
        if delta < 1e-16:
            break
    return y, ys


def w_pair(t, zeta, beta, betas):
    y, ys = fixed_point(t, zeta, beta, betas)
    return np.sum(U ** 2 * y), np.sum(UB ** 2 * ys), y, ys


def F_gap(t, zeta, beta, betas):
    w1, w1s, y1, y1s = w_pair((t, 0, 0), zeta, beta, betas)
    w2, w2s, y2, y2s = w_pair((t, t, 0), zeta, beta, betas)
    return w1 * w1s - w2 * w2s, max(np.max(np.abs(y1 - 1)), np.max(np.abs(y1s - 1)),
                                    np.max(np.abs(y2 - 1)), np.max(np.abs(y2s - 1)))


def L_lin(t, zeta, beta, betas):
    y0, y0s = fixed_point((t, 0, 0), zeta, 0, 0)
    P = 1 / (y0[0] * y0s[0])
    re_gamma = (zeta * beta + betas / zeta) / 2
    re_beta = (beta + betas) / 2
    return 2 * t ** 3 * P ** 2 * (re_gamma + 2 * t * P * re_beta) / (1 - t * t * P * P)


def real_gap(t, zeta, beta):
    """Physical model in z coordinates (independent of the offset form): z = u + zeta(h + beta 1 1^T h)."""
    def solve(tv):
        z = U.copy()
        for _ in range(400):
            h = np.asarray(tv) / np.conj(z)
            zn = U + zeta * (h + beta * np.sum(h))
            if np.max(np.abs(zn - z)) < 1e-16:
                return zn
            z = zn
        return z
    w1 = np.sum(U * solve((t, 0, 0)))
    w2 = np.sum(U * solve((t, t, 0)))
    return abs(w1) ** 2 - abs(w2) ** 2


rng = random.Random(20261221)

# B1: the complexified model restricts to the physical one.
err = 0.0
for _ in range(200):
    zeta = cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    beta = rng.uniform(0, 2) * cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    t = rng.choice((1, -1)) * rng.uniform(0.002, 0.0145)
    Fv, _ = F_gap(t, zeta, beta, np.conj(beta))
    err = max(err, abs(Fv - real_gap(t, zeta, beta)) / t ** 2)
check("B1 complexified gap equals the z-coordinate model on real parameters", err < 1e-12, f"max |diff|/t^2 = {err:.1e}")


def polydisc_max(T, rho, R, n=3000):
    """Largest |F|, |L|, |N| and |y-1| found on the distinguished boundary |t| = T, |beta| = |beta*| = rho."""
    mF = mL = mN = my = 0.0
    for _ in range(n):
        zeta = cmath.exp(1j * rng.uniform(-math.pi, math.pi))
        t = T * cmath.exp(1j * rng.uniform(-math.pi, math.pi))
        beta = rho * cmath.exp(1j * rng.uniform(-math.pi, math.pi))
        betas = rho * cmath.exp(1j * rng.uniform(-math.pi, math.pi))
        Fv, ymax = F_gap(t, zeta, beta, betas)
        Lv = L_lin(t, zeta, beta, betas)
        mF, mL, mN, my = max(mF, abs(Fv)), max(mL, abs(Lv)), max(mN, abs(Fv - Lv)), max(my, ymax)
    return mF, mL, mN, my


for lab, T, rho, R, MNb in [("PO", 0.069, 1.01, 0.3, 0.05220), ("RN", 0.0488, 2.02, 0.44, 0.04438)]:
    mF, mL, mN, my = polydisc_max(T, rho, R)
    check(f"B2 {lab} fixed point stays in the polydisc |y-1| <= {R} on |t| = T, |beta|,|beta*| = rho", my <= R, f"max {my:.4f}")
    check(f"B2 {lab} sampled |N| <= M_N = {MNb} on the distinguished boundary", mN <= MNb,
          f"max |F| {mF:.5f}, |L| {mL:.6f}, |N| {mN:.5f}")


def taylor_K(zeta, beta0, r, n_pts=64):
    """Taylor coefficients of K(t) = N(t; beta0, conj beta0)/|beta0|^2 from samples on |t| = r."""
    ts = r * np.exp(2j * np.pi * np.arange(n_pts) / n_pts)
    vals = np.array([(F_gap(t, zeta, beta0, np.conj(beta0))[0] - L_lin(t, zeta, beta0, np.conj(beta0))) / abs(beta0) ** 2
                     for t in ts])
    c = np.fft.fft(vals) / n_pts
    return np.array([c[n] / r ** n for n in range(12)]), np.max(np.abs(vals))


def K5_formula(zeta, beta):
    th, phb, mb = cmath.phase(zeta), cmath.phase(zeta * beta), abs(beta)
    return -6 * math.cos(2 * phb - th) - 18 * math.cos(th) - 24 * mb * math.cos(phb) - 4 * mb * math.cos(3 * phb)


for lab, T, bmax, MK, A in [("PO", 0.069, 1.0, 0.05220, A_PO), ("RN", 0.0488, 2.0, 0.04438 / 2.02 ** 2, A_RN)]:
    worst_low = worst4 = worst5 = 0.0
    ratio_n = [0.0] * 12
    maxK_T = 0.0
    for _ in range(60):
        zeta = cmath.exp(1j * rng.uniform(-math.pi, math.pi))
        beta0 = rng.uniform(0.05, bmax) * cmath.exp(1j * rng.uniform(-math.pi, math.pi))
        coef, _ = taylor_K(zeta, beta0, 0.5 * T)
        worst_low = max(worst_low, max(abs(coef[n]) for n in range(4)))
        worst4 = max(worst4, abs(coef[4] - 3))
        worst5 = max(worst5, abs(coef[5] - K5_formula(zeta, beta0)))
        for n in range(4, 12):
            ratio_n[n] = max(ratio_n[n], abs(coef[n]) / A[n - 4])
        # the Cauchy hypothesis: |K| on the circle |t| = T itself
        ts = T * np.exp(2j * np.pi * np.arange(32) / 32)
        maxK_T = max(maxK_T, max(abs(F_gap(t, zeta, beta0, np.conj(beta0))[0] - L_lin(t, zeta, beta0, np.conj(beta0)))
                                 / abs(beta0) ** 2 for t in ts))
    check(f"B3 {lab} K has no t^0..t^3 terms (double zero plus Lemma 1)", worst_low < 1e-8, f"max {worst_low:.1e}")
    check(f"B3 {lab} t^4 coefficient of K is 3", worst4 < 1e-6, f"max |c4 - 3| = {worst4:.1e}")
    check(f"B3 {lab} t^5 coefficient of K is K_5", worst5 < 1e-4, f"max |c5 - K5| = {worst5:.1e}")
    check(f"B3 {lab} |c_n| <= A_n for n = 4..11", max(ratio_n[4:]) <= 1.0 + 1e-9,
          "max |c_n|/A_n by n: " + ", ".join(f"{x:.2f}" for x in ratio_n[4:]))
    check(f"B3 {lab} |K| <= {MK:.5f} on |t| = T (Cauchy hypothesis)", maxK_T <= MK, f"max {maxK_T:.5f}")


# B5: the double zero in step (c), directly. At fixed complex t, N(t, lam e^{ipsi}, lam e^{-ipsi}) / lam^2
# must tend to a finite limit; a surviving linear part would make it grow tenfold per tenfold drop in lam.
# (Below lam = 1e-3 double-precision round-off in F starts to show.)
for lab, T in [("PO", 0.069), ("RN", 0.0488)]:
    worst = 0.0
    for _ in range(40):
        zeta = cmath.exp(1j * rng.uniform(-math.pi, math.pi))
        t = 0.5 * T * cmath.exp(1j * rng.uniform(-math.pi, math.pi))
        e = cmath.exp(1j * rng.uniform(-math.pi, math.pi))
        vals = []
        for lam in (1e-2, 1e-3):
            Fv, _ = F_gap(t, zeta, lam * e, lam / e)
            vals.append((Fv - L_lin(t, zeta, lam * e, lam / e)) / lam ** 2)
        worst = max(worst, abs(abs(vals[1]) / abs(vals[0]) - 1))
    check(f"B5 {lab} N / lam^2 has a finite limit as lam -> 0 at complex t (no linear part)", worst < 0.05,
          f"max | |N/lam^2 at 1e-3| / |at 1e-2| - 1 | = {worst:.4f}")

# Negative control: drop the 2tP Re(beta) term from L. The remainder then keeps a linear part and the test must fail.
def L_wrong(t, zeta, beta, betas):
    y0, y0s = fixed_point((t, 0, 0), zeta, 0, 0)
    P = 1 / (y0[0] * y0s[0])
    return 2 * t ** 3 * P ** 2 * ((zeta * beta + betas / zeta) / 2) / (1 - t * t * P * P)


best = 1e9
for _ in range(10):
    zeta = cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    t = 0.5 * 0.069 * cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    e = cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    v = [(F_gap(t, zeta, lam * e, lam / e)[0] - L_wrong(t, zeta, lam * e, lam / e)) / lam ** 2 for lam in (1e-2, 1e-3)]
    best = min(best, abs(abs(v[1]) / abs(v[0]) - 1))
check("B5 negative control: with a term of L removed, N / lam^2 grows about tenfold", best > 5, f"min ratio - 1 = {best:.2f}")

# B4: Proposition 2 by Cauchy-integral derivatives of the holomorphic extension in t_j.
def wz(t, zeta, beta):
    """w and w* in z coordinates for three real powers, extended holomorphically to complex t."""
    y, ys = fixed_point(t, zeta, beta, np.conj(beta))
    return np.sum(U ** 2 * y), np.sum(UB ** 2 * ys)


def derivs(t, j, zeta, beta, h=1e-3, n=32):
    th = h * np.exp(2j * np.pi * np.arange(n) / n)
    ws = []
    for e in th:
        tv = np.array(t, complex)
        tv[j] += e
        ws.append(wz(tv, zeta, beta))
    ws = np.array(ws)
    out = []
    for col in (0, 1):
        c = np.fft.fft(ws[:, col]) / n
        out.append((c[0], c[1] / h, 2 * c[2] / h ** 2))
    (w, w1, w2), (ws0, ws1, ws2) = out
    return w, w1, w2, (w2 * ws0 + 2 * w1 * ws1 + w * ws2).real


min_w1 = 1e9
max_w2 = 0.0
min_curv = 1e9
for _ in range(1500):
    zeta = cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    beta = rng.uniform(0, 2) * cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    t = [rng.choice((-1, 1)) * 0.0145 if rng.random() < 0.5 else rng.uniform(-0.0145, 0.0145) for _ in range(3)]
    j = rng.randrange(3)
    w, w1, w2, curv = derivs(t, j, zeta, beta)
    min_w1, max_w2, min_curv = min(min_w1, abs(w1)), max(max_w2, abs(w2)), min(min_curv, curv)
check("B4 P2 sampled |w'| >= 0.7756", min_w1 >= 0.7756, f"min {min_w1:.4f}")
check("B4 P2 sampled |w''| <= 10.876", max_w2 <= 10.876, f"max {max_w2:.4f}")
check("B4 P2 sampled (|w|^2)'' >= 0.4882", min_curv >= 0.4882, f"min {min_curv:.4f}")

print("\nPrinted decimals on the wrong side of the exact bound (display rounding only; the checkers use exact values):")
for line in ROUNDED_WRONG_WAY:
    print("     " + line)
print(f"\n{'ALL PASS' if not FAILS else str(len(FAILS)) + ' FAIL'}")
sys.exit(1 if FAILS else 0)
