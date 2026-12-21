#!/usr/bin/env python3
"""Independent replay of HEAVY_RETURN Propositions 2 and 3 (|b| <= 4|a|).

Written from the formulas in HEAVY_RETURN.md, without reusing heavy_return.py.

A. Floating-point replay of the Proposition 2 iteration (from the a-priori
   ball R_0) and of the four-piece table in Proposition 3: r, |w|, |w'|,
   |w''| and the margin |w'|^2 - |w||w''| on each piece of |l|.
B. The real derivatives at operating points that satisfy the neutral bound:
   random powers in [-q, q]^3 with |w| <= k (a one-point box passes the vertex
   test), |beta| <= 4. Derivatives come from Cauchy integrals of the
   holomorphic extension in t_j. Each sample is checked against the table
   row for its own |l|.

Run: python3 heavy_return_p3_check.py (numpy, about 1 minute). Exits 1 on a failure.
"""
import cmath
import math
import random
import sys

import numpy as np

FAILS = []


def check(label, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + label + (f"  [{detail}]" if detail else ""))
    if not ok:
        FAILS.append(label)


q, rho, k = 0.0146, 4.0, 3 / 220

# ---------------------------------------------------------------------------
# Part A
# ---------------------------------------------------------------------------
print("Part A: replay of Propositions 1-3 from the formulas")
R0 = 1.2 * q * (1 + 3 * rho)
phi = q / (1 - R0) + rho * (2 * q + 3 * q * R0 / (1 - R0))
lip = (1 + 3 * rho) * q / (1 - R0) ** 2
check("P1 a-priori ball R_0 = 0.22776, image 0.18738, Lipschitz 0.3183",
      abs(R0 - 0.22776) < 1e-5 and phi <= R0 and abs(phi - 0.18738) < 1e-5 and abs(lip - 0.3183) < 1e-4,
      f"{R0:.5f}, {phi:.5f}, {lip:.4f}")


def vertex_step(r):
    d = 1 / (1 - r)
    a = q * q * d * d
    Lmax = k + 3 * q * r * d
    h = lambda L: (L + a) / (1 - rho * k)
    P = lambda L: k + a + rho * h(L) * (3 * q - L + 3 * a + rho * h(L) ** 2) - L
    hmax = h(Lmax)
    dP = rho / (1 - rho * k) * (3 * q + 3 * a + rho * hmax ** 2) + 2 * rho ** 2 * hmax ** 2 / (1 - rho * k) - 1
    assert dP < 0, dP
    if P(Lmax) >= 0:
        return Lmax
    lo, hi = 0.0, Lmax
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if P(mid) > 0 else (lo, mid)
    return hi


def box_step(lam, r, H=None):
    """|w| <= W and |S_h| <= H at box points with |l| <= lam; returns (W, H)."""
    d = 1 / (1 - r)
    a = q * q * d * d
    H = lam + 3 * q * r * d if H is None else H
    for _ in range(500):
        W = lam + a + rho * H * (3 * q - lam + 3 * a + rho * H * H)
        Hn = (lam + a) / (1 - rho * W)
        if abs(Hn - H) < 1e-16:
            break
        H = Hn
    return W, Hn


r = R0
for _ in range(500):
    lam = vertex_step(r)
    W, H = box_step(lam, r)
    rn = q / (1 - r) + rho * H
    if abs(rn - r) < 1e-15:
        break
    r = rn
check("P2 iteration settles at lambda 0.015933, |S_h| 0.017464, |w| 0.018273, r 0.085828",
      max(abs(lam - 0.015933), abs(H - 0.017464), abs(W - 0.018273), abs(r - 0.085828)) < 2e-6,
      f"{lam:.6f}, {H:.6f}, {W:.6f}, {r:.6f}")
LAM = lam


def piece(La, Lb):
    """Proposition 3 bounds on the box points with La <= |l| <= Lb."""
    rr = r
    Hb = None
    for _ in range(500):
        Wb, Hb = box_step(Lb, rr, Hb)
        rn = q / (1 - rr) + rho * Hb
        if abs(rn - rr) < 1e-15:
            break
        rr = rn
    d = 1 / (1 - rr)
    a = q * q * d * d
    eps = q * d * d
    Q = 3 * q - La + 3 * a + rho * Hb ** 2
    sig = Lb + 2 * (a + rho * Hb * Q) + 3 * q * rr ** 2 * d ** 2
    sig_u = min(3 * eps, (3 * q - La) + 6 * a + 2 * rho * Hb ** 2 + 3 * q * rr ** 2 * d ** 2)
    D = 1 - rho * sig - 3 * rho * eps ** 2 / (1 - eps)
    assert D > 0
    S = d / ((1 - eps) * D)
    gj = (d + eps * rho * S) / (1 - eps)
    gl = eps * rho * S / (1 - eps)
    wp = 1 / (1 + q + rho * Hb) - eps * (gj + 2 * gl) - rho * S * sig_u
    mj, ml = gj + rho * S, gl + rho * S
    SF = 2 * d * d * mj + 2 * q * d ** 3 * (mj ** 2 + 2 * ml ** 2)
    Sp = SF / ((1 - eps) * D)
    wpp = SF + eps * (SF + 3 * eps * rho * Sp) / (1 - eps) + rho * Sp * sig_u
    return rr, Wb, wp, wpp, wp * wp - Wb * wpp


TABLE = [(0.032267, 0.004908, 0.7539, 16.668, 0.4865), (0.049459, 0.009458, 0.7442, 17.964, 0.3839),
         (0.067306, 0.013912, 0.7333, 19.456, 0.2671), (0.085828, 0.018273, 0.7209, 21.191, 0.1325)]
edges = [LAM * i / 4 for i in range(5)]
rows = []
for i in range(4):
    got = piece(edges[i], edges[i + 1])
    rows.append(got)
    want = TABLE[i]
    close = all(abs(g - w) <= 1.5 * 10 ** -(len(str(w).split(".")[1])) for g, w in zip(got, want))
    check(f"P3 piece [{edges[i]:.6f}, {edges[i + 1]:.6f}]: r, |w|, |w'|, |w''|, margin match the table", close,
          ", ".join(f"{g:.6g}" for g in got))
check("P3 every piece has a positive margin; the smallest is 0.1325", min(x[4] for x in rows) > 0.1324,
      f"{min(x[4] for x in rows):.5f}")
one = piece(0, LAM)[4]
check("P3 without the four-way split the chain still closes, with a smaller margin", 0 < one < 0.1325,
      f"one piece over [0, lambda]: margin {one:.4f}")

# ---------------------------------------------------------------------------
# Part B
# ---------------------------------------------------------------------------
print("\nPart B: derivatives at operating points with |w| <= k, |beta| <= 4")
om = cmath.exp(2j * math.pi / 3)
U = np.array([1, om ** 2, om])
UB = np.conj(U)


def fixed_point(t, zeta, beta, betas, iters=600):
    """Complexified offset form (y_i = conj(u_i) z_i); returns y, y*."""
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


def w_of(t, zeta, beta):
    y, ys = fixed_point(t, zeta, beta, np.conj(beta))
    return np.sum(U ** 2 * y), np.sum(UB ** 2 * ys), y


def derivs(t, j, zeta, beta, h=5e-4, n=32):
    th = h * np.exp(2j * np.pi * np.arange(n) / n)
    vals = []
    for e in th:
        tv = np.array(t, complex)
        tv[j] += e
        w, ws, _ = w_of(tv, zeta, beta)
        vals.append((w, ws))
    vals = np.array(vals)
    out = []
    for col in (0, 1):
        c = np.fft.fft(vals[:, col]) / n
        out.append((c[0], c[1] / h, 2 * c[2] / h ** 2))
    (w, w1, w2), (ws0, ws1, ws2) = out
    return w, w1, w2


rng = random.Random(20261221)
kept = 0
worst_ratio = 0.0
min_margin = 1e9
max_w = 0.0
max_r = 0.0
max_l = 0.0
per_piece = [[1e9, 0.0, 1e9] for _ in range(4)]  # min |w'|, max |w''|, min margin
tries = 0
while kept < 1200 and tries < 400000:
    tries += 1
    zeta = cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    beta = (4.0 if rng.random() < 0.5 else rng.uniform(0, 4)) * cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    t = np.array([rng.uniform(-q, q) for _ in range(3)])
    w, _, y = w_of(t, zeta, beta)
    if abs(w) > k:
        continue
    kept += 1
    ell = abs(np.sum(U ** 2 * t))
    z = U * y
    max_w, max_r, max_l = max(max_w, abs(w)), max(max_r, np.max(np.abs(z - U))), max(max_l, ell)
    pc = min(3, int(ell / (LAM / 4))) if ell <= LAM else None
    for j in range(3):
        w0, w1, w2 = derivs(t, j, zeta, beta)
        margin = abs(w1) ** 2 - abs(w0) * abs(w2)
        min_margin = min(min_margin, margin)
        if pc is not None:
            p = per_piece[pc]
            p[0], p[1], p[2] = min(p[0], abs(w1)), max(p[1], abs(w2)), min(p[2], margin)
print(f"     {kept} operating points with |w| <= k from {tries} draws")
check("B Proposition 2 location: sampled |l| <= lambda, |w| <= 0.018273, |z - u| <= 0.085828",
      max_l <= LAM and max_w <= 0.018273 and max_r <= 0.085828, f"{max_l:.6f}, {max_w:.6f}, {max_r:.6f}")
ok = True
detail = []
for i, (p, row) in enumerate(zip(per_piece, rows)):
    if p[0] < 1e8:
        ok &= p[0] >= row[2] and p[1] <= row[3] and p[2] >= row[4]
        detail.append(f"piece {i + 1}: |w'| >= {p[0]:.3f}, |w''| <= {p[1]:.2f}, margin >= {p[2]:.3f}")
check("B every sample satisfies its own piece's bounds", ok, "; ".join(detail))
check("B smallest sampled margin |w'|^2 - |w||w''| >= 0.1325", min_margin >= 0.1325, f"{min_margin:.4f}")

print(f"\n{'ALL PASS' if not FAILS else str(len(FAILS)) + ' FAIL'}")
sys.exit(1 if FAILS else 0)
