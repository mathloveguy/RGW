"""Exact checker, 50-digit witnesses, and R3/R5 pruner audit under source asymmetry.

Extends unequal_check.py and resistance_box_check.py to arbitrary unbalanced three-phase
sources E_j = s (u_j + delta_j) with |delta_j| <= eps:
  z = v + D h + rho 1 1^T h,  v_j = u_j + delta_j,  h_j = t_j / conj(z_j),
  w = u^T z = w_src + u^T D h,  w_src = u^T delta,  N = s |w| / 3.

Certified domains (verified in exact rationals here and in Z3 QF_NRA in r3_z3.py):
  - EN 50160 domain:  eps = 0.02 (2% complex per-phase unbalance, s in [220, 238] V), r_z = 0.07
  - Full R1/R5 band:  eps = 0.014 (s in [220, 240] V on [200, 260] V), r_z = 0.069

Four parts:
  0. Exact rational proof constants for both domains + independent adversarial audit of
     resistance_box_check.py across 25,000 random (t, dlo, dhi) resistance boxes.
  1. 50-digit explicit witnesses separating what breaks vs what survives under source asymmetry:
       (a) R10 / rotation breakdown on a symmetric [-850, 850]^3 W box (all 6 mixed corners win);
       (b) R5 "export on largest resistance" reversal under +0.30 V on the smallest phase;
       (c) 6-mixed-corner survival even when HHH itself exceeds 1 V;
       (d) Exact rational replay of DSS.md's 0.0001-degree angle rounding sensitivity.
  2. Stress tests of 3-way simultaneous uncertainty (power box x resistance box x source
     magnitude or source angle box), confirming 0 uniform or interior winners (288 vs 512 vertices).
  3. Exact rational 5-method benchmark (all64, mixed48, lin48, pruned, verdict) using the
     source-adjusted linear bound E_src(t, d) and iterative derivative-sign pruner L_j(t, d)
     in exact Q(omega) arithmetic across three workloads (random_1v, near_1v, en50160_2pct).

Run from the repository root:
    python3 projects/grid-computation/source_asymmetry_check.py [--repeat N]
Requires numpy and mpmath.
"""
import argparse
import math
import random
import statistics
from fractions import Fraction as F
from itertools import product
from time import perf_counter_ns as now

import mpmath as mp
import numpy as np

from benchmark import ref
import resistance_box_check as rbc

S = F(230)
R0 = F("0.4")
Q = ref.Q                         # 0.0141
DMIN, DMAX = F("0.95"), F("1.05")
EPS_EN = F("0.02")                # 2% per-phase complex source asymmetry (EN 50160 domain)
RZ_EN = F("0.07")
M_EN = F(1) - EPS_EN - RZ_EN      # 0.91
M2_EN = M_EN * M_EN
M3_EN = M2_EN * M_EN
ALPHA_EN = (DMAX + 3) * Q / M2_EN
P_EN = F(1) / (F(1) - ALPHA_EN)

U = ref.U                         # (1, omega^2, omega) = ((1,0), (-1,-1), (0,1))
U2 = (ref.Phasor(F(1), F(0)), ref.Phasor(F(0), F(1)), ref.Phasor(F(-1), F(-1)))
STATUS = ("VIOLATION", "CERTIFIED", "UNRESOLVED")
CORNERS = list(product((0, 1), repeat=3))
NAMES = ["".join("LH"[b] for b in c) for c in CORNERS]
MIXED_IDX = [i for i, c in enumerate(CORNERS) if 0 < sum(c) < 3]


def dot_w(x, y):
    """Exact Re(conj(x) * y) in Q(omega): for x = a + b*w, y = c + d*w, equals a*c - (a*d+b*c)/2 + b*d."""
    return x.a * y.a - (x.a * y.b + x.b * y.a) / 2 + x.b * y.b


def conj_w(x):
    """Exact complex conjugate in Q(omega): conj(a + b*w) = (a - b) - b*w."""
    return ref.Phasor(x.a - x.b, -x.b)


def div_conj_u(u_j, v_j):
    """Exact c_j = u_j / conj(v_j) = u_j * v_j / |v_j|^2 in Q(omega)."""
    p = u_j * v_j
    n2 = v_j.norm2()
    return ref.Phasor(p.a / n2, p.b / n2)


def check_proof_constants():
    """Part 0a: Verify all exact rational proof constants for both source-asymmetry domains."""
    print("=== 0a. Exact Rational Source-Asymmetry Proof Constants ===")
    domains = [
        ("EN 50160 (eps=0.02, rz=0.07, s in [220,238] V)", EPS_EN, RZ_EN, F(220), F(238)),
        ("Full R1/R5 (eps=0.014, rz=0.069, s in [220,240] V)", F("0.014"), F("0.069"), F(220), F(240)),
    ]
    for lbl, eps, rz, s_lo, s_hi in domains:
        m = F(1) - eps - rz
        M = F(1) + eps + rz
        col = DMAX + 3
        self_map = col * Q / m
        uniq_200 = col * Q * (s_hi / F(200))
        alpha = col * Q / (m * m)
        g = Q / (m * m)
        A11, A12 = F(1) - g * (DMAX + 1), -g
        A21, A22 = -2 * g, F(1) - g * (DMAX + 2)
        det = A11 * A22 - A12 * A21
        ca, cb = A22 / det, -A21 / det
        ci = ca + (F(1) + DMAX) * cb
        wmax = 3 * eps + 3 * DMAX * Q / m

        # Coupled (d_j, r_j) power convexity worst-case at r_j = m, d_j in {DMIN, DMAX}
        crits = []
        for dj in (DMIN, DMAX):
            cj = (dj + 1) * ca + cb
            w1n = dj - DMAX * g * (cj + 2 * ci)
            quad = (2 * Q / (m ** 3)) * (cj * cj + 2 * ci * ci)
            h2_r2 = (2 * cj / m + quad) / (F(1) - alpha)
            w2_r2 = 2 * dj * cj / m + DMAX * (quad + alpha * h2_r2)
            assert w1n > 0 and w1n * w1n > wmax * w2_r2
            crits.append(w1n * w1n / w2_r2)

        P = F(1) / (F(1) - alpha)
        R = (2 * P / m + 2 * alpha * P * P / m) / (F(1) - alpha)
        c = 3 * DMAX * Q / m
        W1_d = F(1) - c * P / m
        W2_d = 2 * P / m + c * (2 * P * P / (m * m) + R / m)
        half_d = W1_d * W1_d - wmax * W2_d

        h1_all = F(1) / (m * (F(1) - alpha))
        dev_u2 = DMAX * (eps + self_map) / m + DMAX * alpha * h1_all

        R_s = (2 * alpha * P * P / m) / (F(1) - alpha)
        W1_s = F(1) - c * P / m
        W2_s = c * (2 * P * P / (m * m) + R_s / m)
        half_s = W1_s * W1_s - wmax * W2_s
        dev_s = c * P / m

        Z1_phi = (F(1) + eps) * P
        Z2_phi = ((F(1) + eps) + 2 * alpha * Z1_phi * Z1_phi / m) / (F(1) - alpha)
        W1_phi = (F(1) - eps) - c * Z1_phi / m
        W2_phi = (F(1) + eps) + c * (2 * Z1_phi * Z1_phi / (m * m) + Z2_phi / m)
        half_phi = W1_phi * W1_phi - wmax * W2_phi
        dev_phi = eps + c * Z1_phi / m

        checks = (
            self_map < rz,
            uniq_200 < rz,
            alpha < F("0.07"),
            s_lo * m > F(200),
            s_hi * M < F(260),
            min(crits) > wmax,
            W1_d > 0 and half_d > 0,
            dev_u2 < DMIN / 2,
            W1_s > 0 and half_s > 0 and dev_s < F(1, 2),
            W1_phi > 0 and half_phi > 0 and dev_phi < F(1, 2),
        )
        if not all(checks):
            raise ArithmeticError(f"Proof constants failed for {lbl}")
        print(f"  [OK] {lbl}")
        print(f"       m={float(m):.3f}, alpha={float(alpha):.5f}, wmax={float(wmax):.4f}, "
              f"crit_|w|(t)={float(min(crits)):.4f} (margin {float(min(crits)-wmax):+.4f})")
        print(f"       dev_u2={float(dev_u2):.4f}<0.475 | half_d={float(half_d):.4f} | "
              f"half_s={float(half_s):.4f} (dev_s={float(dev_s):.4f}<0.5) | "
              f"half_phi={float(half_phi):.4f} (dev_phi={float(dev_phi):.4f}<0.5)")


def audit_resistance_box_pruner():
    """Part 0b: Independent adversarial numerical audit of resistance_box_check.py."""
    print("\n=== 0b. Adversarial Audit of resistance_box_check.py (25,000 random boxes + edge cases) ===")
    om = np.exp(2j * np.pi / 3)
    u = np.array([1.0, om ** 2, om])

    def solve_r5(t, d):
        t, d = np.broadcast_arrays(t, d)
        z = np.broadcast_to(u, t.shape).astype(complex).copy()
        for _ in range(300):
            h = t / np.conj(z)
            nz = u + d * h + h.sum(axis=-1, keepdims=True)
            if np.max(np.abs(nz - z)) < 1e-15:
                break
            z = nz
        return (u * d * (t / np.conj(nz))).sum(axis=-1)

    rng = np.random.default_rng(20261215)
    n = 25000
    t = rng.uniform(-0.0141, 0.0141, (n, 3))
    # Force 5% of coordinates to exact zero to exercise t_j = 0 edge cases
    zero_mask = rng.random((n, 3)) < 0.05
    t[zero_mask] = 0.0
    dp = rng.uniform(0.95, 1.05, (n, 3, 2))
    dlo, dhi = dp.min(-1), dp.max(-1)
    dmid = 0.5 * (dlo + dhi)
    delta = 0.5 * (dhi - dlo)
    # Sample a random interior/boundary point d_pt in [dlo, dhi]
    d_pt = dlo + rng.uniform(0, 1, (n, 3)) * (dhi - dlo)

    # Check exact numerical d(|w|^2/2)/dd_j against resistance_box_check's [Lmin - err_j, Lmax + err_j]
    w_pt = solve_r5(t, d_pt)
    u2 = np.array([1.0, om, om ** 2])
    w0_mid = (dmid * u2 * t).sum(-1)
    at = np.abs(t)
    sat = at.sum(-1)
    e_hi = (dhi * at * (dhi * at + sat[:, None])).sum(-1) / 0.93 ** 2
    w_max = np.abs(w0_mid) + (delta * at).sum(-1) + e_hi
    alpha_r5 = 4.05 * 0.0141 / 0.93 ** 2
    p_const = 1.0 / (1.0 - alpha_r5)
    gamma = p_const * (dhi * at).sum(-1) / 0.93 ** 3

    eps_fd = 1e-5
    max_ratio = 0.0
    for j in range(3):
        step = np.zeros(3); step[j] = eps_fd
        dw = (solve_r5(t, d_pt + step) - solve_r5(t, d_pt - step)) / (2 * eps_fd)
        exact_d = np.real(np.conj(w_pt) * dw)
        tj = t[:, j]
        Lmin = dlo[:, j] * tj * tj
        Lmax = dhi[:, j] * tj * tj
        for k in range(3):
            if k == j:
                continue
            prod = tj * t[:, k]
            Lmin = Lmin - np.where(prod > 0, dhi[:, k] * prod, dlo[:, k] * prod) / 2.0
            Lmax = Lmax - np.where(prod > 0, dlo[:, k] * prod, dhi[:, k] * prod) / 2.0
        eta_j = (dhi[:, j] * at[:, j] + sat) / 0.93 ** 2
        err_j = at[:, j] * (e_hi + w_max * (eta_j + gamma))
        lo_b, hi_b = Lmin - err_j, Lmax + err_j
        if np.any(exact_d < lo_b - 1e-11) or np.any(exact_d > hi_b + 1e-11):
            raise AssertionError(f"Derivative enclosure violated on phase {j}")
        # Also verify fixing direction: whenever Lmin > err_j, exact_d > 0; whenever Lmax < -err_j, exact_d < 0
        pos_fix = Lmin > err_j
        neg_fix = Lmax < -err_j
        if np.any(exact_d[pos_fix] <= 0) or np.any(exact_d[neg_fix] >= 0):
            raise AssertionError(f"Fixing sign violated on phase {j}")
        # Check tightness against exact L_j at d_pt
        L_pt = tj * (d_pt[:, j] * tj - 0.5 * sum(d_pt[:, k] * t[:, k] for k in range(3) if k != j))
        nz = err_j > 1e-20
        max_ratio = max(max_ratio, float(np.max(np.abs(exact_d[nz] - L_pt[nz]) / err_j[nz])))

    # Check exact rational fix_resistance_box on 200 edge-case boxes against all 8 resistance vertices
    rng_py = random.Random(99)
    for idx in range(200):
        # Include exact zeros, near-sign-change ties, and 1D/2D degenerate resistance intervals
        t_r = tuple(F(0) if rng_py.random() < 0.2 else F(rng_py.randint(-1864, 1864)) * R0 / S ** 2 for _ in range(3))
        dp_r = [sorted((rng_py.randint(950, 1050), rng_py.randint(950, 1050))) for _ in range(3)]
        if idx < 20:
            dp_r[idx % 3] = [1000, 1000]
        dlo_r = tuple(F(a, 1000) for a, _ in dp_r)
        dhi_r = tuple(F(b, 1000) for _, b in dp_r)
        kept = rbc.fix_resistance_box(t_r, dlo_r, dhi_r)
        all_v = rbc.resistance_vertices(dlo_r, dhi_r)
        max_all = max(abs(solve_r5(np.array([float(x) for x in t_r]), np.array([float(x) for x in d]))) for d in all_v)
        max_kept = max(abs(solve_r5(np.array([float(x) for x in t_r]), np.array([float(x) for x in d]))) for d in kept)
        if max_kept + 1e-13 < max_all:
            raise AssertionError(f"fix_resistance_box dropped optimum: {max_kept} < {max_all}")
        # Also verify power_box_bound encloses max_all
        pb_lo, pb_hi = rbc.power_box_bound(t_r, dlo_r, dhi_r)
        v_all = 230.0 * max_all / 3.0
        if not (float(pb_lo) - 1e-12 <= v_all <= float(pb_hi) + 1e-12):
            raise AssertionError(f"power_box_bound failed: {v_all} not in [{float(pb_lo)}, {float(pb_hi)}]")

    print(f"  [OK] 0 violations across 25,000 random boxes (75,000 phase derivatives, max |exact-L|/err = {max_ratio:.4f})")
    print("  [OK] 0 dropped optima and 0 power_box_bound violations across 200 rational edge-case boxes")


def mp_imbalance(p_w, d_vec, v_src_mp, s_v=mp.mpf(230), r0=mp.mpf("0.4"), rho=mp.mpf(1)):
    """50-digit fixed-point solve returning (N in V, certified contraction error bound in V)."""
    om = mp.expjpi(mp.mpf(2) / 3)
    u = [mp.mpc(1), om ** 2, om]
    t = [mp.mpf(p) * r0 / (s_v ** 2) for p in p_w]
    d = [mp.mpf(x) for x in d_vec]
    z = list(v_src_mp)
    for _ in range(300):
        h = [t[j] / mp.conj(z[j]) for j in range(3)]
        sh = sum(h)
        nz = [v_src_mp[j] + d[j] * h[j] + rho * sh for j in range(3)]
        done = max(abs(nz[j] - z[j]) for j in range(3)) < mp.mpf("1e-46")
        z = nz
        if done:
            break
    h = [t[j] / mp.conj(z[j]) for j in range(3)]
    sh = sum(h)
    resid = max(abs(v_src_mp[j] + d[j] * h[j] + rho * sh - z[j]) for j in range(3))
    assert max(abs(z[j] - v_src_mp[j]) for j in range(3)) < mp.mpf("0.07")
    w = sum(u[j] * z[j] for j in range(3))
    alpha = mp.mpf("4.05") * mp.mpf("0.0141") / mp.mpf("0.91") ** 2
    return s_v * abs(w) / 3, s_v * resid / (1 - alpha)


def witnesses_50digit():
    """Part 1: 50-digit explicit witnesses of what breaks and what survives under source asymmetry."""
    print("\n=== 1. 50-Digit Witnesses Under Source Asymmetry ===")
    mp.mp.dps = 50
    om = mp.expjpi(mp.mpf(2) / 3)
    u = [mp.mpc(1), om ** 2, om]

    # 1a: R10 / rotation breakdown on symmetric [-815, 815]^3 W (equal 0.40 ohm):
    # Balanced source gives 0.951 V (CERTIFIED); adding +-0.25 V on one phase flips to VIOLATION
    # and makes each of the 6 mixed corners the UNIQUE failing corner!
    print("  1a. Symmetric cube [-815, 815]^3 W (equal 0.40 ohm) with +/-0.25 V on one phase:")
    for sign, slbl in ((1, "+0.25 V"), (-1, "-0.25 V")):
        for ph in range(3):
            v_src = [u[j] * (1 + (mp.mpf(sign) * mp.mpf("0.25") / 230 if j == ph else 0)) for j in range(3)]
            vals = [mp_imbalance([815 if c[j] else -815 for j in range(3)], [1, 1, 1], v_src) for c in CORNERS]
            order = sorted(range(8), key=lambda i: -vals[i][0])
            top, nxt = vals[order[0]], vals[order[1]]
            assert top[0] - top[1] > 1 and nxt[0] + nxt[1] < 1
            print(f"      phase {ph+1} {slbl}: ONLY {NAMES[order[0]]} fails ({mp.nstr(top[0], 8)} V), "
                  f"next {NAMES[order[1]]} = {mp.nstr(nxt[0], 8)} V (err < {mp.nstr(max(top[1], nxt[1]), 2)} V)")

    # 1b: R5 "export on largest resistance" reversal under +0.30 V on smallest resistance phase (0.38 ohm)
    d_r5 = [mp.mpf("0.95"), mp.mpf("1.00"), mp.mpf("1.05")]
    v_src_b = [u[0] * (1 + mp.mpf("0.30") / 230), u[1], u[2]]
    vals_b = [mp_imbalance([816 if c[j] else -816 for j in range(3)], d_r5, v_src_b) for c in CORNERS]
    ord_b = sorted(range(8), key=lambda i: -vals_b[i][0])
    # HLL is index 4 (1,0,0) = export on 0.38 ohm; LLH is index 1 (0,0,1) = export on 0.42 ohm
    assert NAMES[ord_b[0]] == "HLL" and vals_b[ord_b[0]][0] - vals_b[ord_b[0]][1] > 1
    assert vals_b[1][0] + vals_b[1][1] < 1
    print(f"  1b. R5 reversal on [-816, 816]^3 W with (0.38, 0.40, 0.42) ohm and +0.30 V on phase 1:")
    print(f"      winner = HLL (export on SMALLEST 0.38 ohm) = {mp.nstr(vals_b[4][0], 8)} V (FAIL), "
          f"while R5 winner LLH (export on 0.42 ohm) = {mp.nstr(vals_b[1][0], 8)} V (PASS)")

    # 1c: Survival of 6 mixed corners even when HHH itself violates 1 V!
    v_src_c = [u[0] * mp.mpf(228) / 230, u[1], u[2] * mp.mpf(232) / 230]
    vals_c = [mp_imbalance([1000 if c[j] else 0 for j in range(3)], [1, 1, 1], v_src_c) for c in CORNERS]
    best_m = max(MIXED_IDX, key=lambda i: vals_c[i][0])
    assert vals_c[7][0] - vals_c[7][1] > 1 and vals_c[0][0] - vals_c[0][1] > 1
    assert vals_c[best_m][0] - vals_c[best_m][1] > max(vals_c[0][0] + vals_c[0][1], vals_c[7][0] + vals_c[7][1])
    print(f"  1c. Source (228, 230, 232) V on [0, 1000]^3 W (open-circuit N_src = {mp.nstr(vals_c[0][0], 7)} V > 1 V):")
    print(f"      LLL = {mp.nstr(vals_c[0][0], 8)} V, HHH = {mp.nstr(vals_c[7][0], 8)} V (both > 1 V), "
          f"yet mixed {NAMES[best_m]} strictly wins at {mp.nstr(vals_c[best_m][0], 8)} V")

    # 1d: DSS.md-style 0.0001-degree angle rounding on phase B breaks 3-way rotation symmetry at +-856.60045024 W
    # 0.0001 deg = pi / 1,800,000 rad ~ 1.745329e-6 rad
    dphi = mp.pi / 1800000
    v_src_d = [u[0], u[1] * mp.expj(dphi), u[2]]
    p_cap = mp.mpf("856.600450240133")
    vals_d = [mp_imbalance([p_cap if c[j] else -p_cap for j in range(3)], [1, 1, 1], v_src_d) for c in CORNERS]
    # Three 1-export-2-import corners: HLL (4), LHL (2), LLH (1)
    assert vals_d[1][0] != vals_d[2][0] and abs(vals_d[4][0] - vals_d[1][0]) > mp.mpf("1e-5")
    print("  1d. 0.0001-deg phase-B angle shift at signed cap +/-856.600450240133 W:")
    print(f"      HLL = {mp.nstr(vals_d[4][0], 11)} V, LHL = {mp.nstr(vals_d[2][0], 11)} V, "
          f"LLH = {mp.nstr(vals_d[1][0], 11)} V (rotation split = {mp.nstr(max(vals_d[i][0] for i in (1,2,4)) - min(vals_d[i][0] for i in (1,2,4)), 4)} V)")


def stress_3way_uncertainty():
    """Part 2: Stress test 3-way simultaneous uncertainty (power x resistance x source box)."""
    print("\n=== 2. 3-Way Simultaneous Uncertainty Stress Test (Power x Resistance x Source) ===")
    om = np.exp(2j * np.pi / 3)
    u = np.array([1.0, om ** 2, om])
    c_arr = np.array(CORNERS, bool)

    def solve(t, d, v_src):
        t, d, v_src = np.broadcast_arrays(t, d, v_src)
        z = v_src.astype(complex).copy()
        for _ in range(300):
            h = t / np.conj(z)
            nz = v_src + d * h + h.sum(axis=-1, keepdims=True)
            if np.max(np.abs(nz - z)) < 1e-14:
                break
            z = nz
        return np.abs((u * nz).sum(axis=-1))

    rng = np.random.default_rng(20261215)
    # 2a: 2,000 random 3-way boxes (power x resistance x source-magnitude in [0.98, 1.02])
    # Check ALL 512 vertices vs 288 mixed-power x res x mixed-source vertices, plus 500 random interior samples per box!
    for mode in ("magnitude (+/-2%)", "angle (+/-1.1 deg)"):
        m_box = 2000
        xp = rng.uniform(-0.0141, 0.0141, (m_box, 3, 2)); plo, phi = xp.min(-1), xp.max(-1)
        xd = rng.uniform(0.95, 1.05, (m_box, 3, 2)); dlo, dhi = xd.min(-1), xd.max(-1)
        if mode.startswith("mag"):
            xs = rng.uniform(0.98, 1.02, (m_box, 3, 2)); slo, shi = xs.min(-1), xs.max(-1)
            Sv = np.where(c_arr, shi[:, None, :], slo[:, None, :]) * u
        else:
            lim = math.radians(1.1)
            xs = rng.uniform(-lim, lim, (m_box, 3, 2)); slo, shi = xs.min(-1), xs.max(-1)
            Sv = u * np.exp(1j * np.where(c_arr, shi[:, None, :], slo[:, None, :]))
        Tv = np.where(c_arr, phi[:, None, :], plo[:, None, :])
        Dv = np.where(c_arr, dhi[:, None, :], dlo[:, None, :])
        # Evaluate all 8 x 8 x 8 = 512 vertices per box
        W512 = solve(Tv[:, :, None, None, :], Dv[:, None, :, None, :], Sv[:, None, None, :, :])
        max512 = W512.max(axis=(1, 2, 3))
        max288 = W512[:, MIXED_IDX, :, :][:, :, :, MIXED_IDX].max(axis=(1, 2, 3))
        # Also sample 200 continuous interior points per box across all 9 dimensions!
        Ti = plo[:, None, :] + rng.uniform(0, 1, (m_box, 200, 3)) * (phi - plo)[:, None, :]
        Di = dlo[:, None, :] + rng.uniform(0, 1, (m_box, 200, 3)) * (dhi - dlo)[:, None, :]
        Si_raw = slo[:, None, :] + rng.uniform(0, 1, (m_box, 200, 3)) * (shi - slo)[:, None, :]
        Si = Si_raw * u if mode.startswith("mag") else u * np.exp(1j * Si_raw)
        max_int = solve(Ti, Di, Si).max(axis=1)
        unif_drop = float(np.max(max512 - max288))
        int_gap = float(np.max(max_int - max288))
        assert unif_drop <= 1e-13 and int_gap <= 1e-13
        print(f"  [OK] 3-way {mode:18s} ({m_box:,} boxes, 512 verts + 200 interior pts/box): "
              f"max(512 - 288) = {unif_drop:+.2e}, max(interior - 288) = {int_gap:+.2e}")


# --- Part 3: Exact rational 5-method checker under complex source asymmetry in Q(omega) ---

def check_src_inputs(plo, phi, dlo, dhi, v_src):
    for j in range(3):
        if plo[j] > phi[j]:
            raise ValueError("Invalid power range")
        if max(abs(plo[j]), abs(phi[j])) * R0 > Q * S * S:
            raise ValueError("Power outside proof domain")
        if not (DMIN <= dlo[j] <= dhi[j] <= DMAX):
            raise ValueError("Resistance outside [0.95, 1.05]")
        if (v_src[j] - U[j]).norm2() > EPS_EN ** 2:
            raise ValueError("Source perturbation exceeds |delta_j| <= 0.02")


def src_context(v_src):
    """Precompute exact Q(omega) source constants: w_src, c_j = u_j/conj(v_j), and outward 1/v_lo_j."""
    w_src = sum((u_j * (v_j - u_j) for u_j, v_j in zip(U, v_src)), ref.ZERO)
    c_vec = tuple(div_conj_u(u_j, v_j) for u_j, v_j in zip(U, v_src))
    v_lo = tuple(ref.sqrt_bounds(v_j.norm2())[0] for v_j in v_src)
    inv_v = tuple(F(1) / x for x in v_lo)
    # Exact dot products: ws_c[j] = Re(conj(w_src) c_j), cc[j][k] = Re(conj(c_k) c_j)
    ws_c = tuple(dot_w(w_src, c_vec[j]) for j in range(3))
    cc = tuple(tuple(dot_w(c_vec[k], c_vec[j]) for k in range(3)) for j in range(3))
    vf = tuple((float(v_j.a), float(v_j.b)) for v_j in v_src)
    return w_src, c_vec, inv_v, ws_c, cc, vf


def image_src(z, t, d, v_src):
    h = tuple(v * (p / v.norm2()) for p, v in zip(t, z))
    common = sum(h, ref.ZERO)
    return tuple(vs + i * dj + common for vs, i, dj in zip(v_src, h, d))


def proposal_src(t, d, vf, steps=10):
    a, b, c = map(float, t)
    d0, d1, d2 = map(float, d)
    (v0a, v0b), (v1a, v1b), (v2a, v2b) = vf
    x, y, z, w, u, v = v0a, v0b, v1a, v1b, v2a, v2b
    for _ in range(steps):
        i = a / (x * x - x * y + y * y)
        j = b / (z * z - z * w + w * w)
        h = c / (u * u - u * v + v * v)
        p, q, r, s, m, n = i * x, i * y, j * z, j * w, h * u, h * v
        ca, cb = p + r + m, q + s + n
        x, y = v0a + d0 * p + ca, v0b + d0 * q + cb
        z, w = v1a + d1 * r + ca, v1b + d1 * s + cb
        u, v = v2a + d2 * m + ca, v2b + d2 * n + cb
    return tuple(ref.Phasor(F(re), F(co)) for re, co in ((x, y), (z, w), (u, v)))


def bound_candidate_src(z, t, d, v_src):
    if any((zj - vj).norm2() > RZ_EN ** 2 for zj, vj in zip(z, v_src)):
        raise ArithmeticError("Candidate outside certified source-shifted polydisc")
    residual2 = max((fz - zj).norm2() for fz, zj in zip(image_src(z, t, d, v_src), z))
    err = ref.sqrt_bounds(residual2)[1] / (F(1) - ALPHA_EN)
    seq = sum((u_j * zj for u_j, zj in zip(U, z)), ref.ZERO)
    lo, hi = ref.sqrt_bounds(seq.norm2())
    return max(F(0), S * lo / 3 - S * err), S * hi / 3 + S * err


def enclosure_src(t, d, v_src):
    z = v_src
    for _ in range(14):
        z = tuple(v.rounded() for v in image_src(z, t, d, v_src))
    return bound_candidate_src(z, t, d, v_src)


def enclose(point, d, v_src, vf, limit, stats):
    t = tuple(p * R0 / S ** 2 for p in point)
    stats["solved"] += 1
    lo, hi = bound_candidate_src(proposal_src(t, d, vf, 10), t, d, v_src)
    if lo <= limit < hi:
        stats["retries"] += 1
        lo, hi = enclosure_src(t, d, v_src)
    return lo, hi


def linear_src(t, d, ctx):
    w_src, c_vec, inv_v, _, _, _ = ctx
    w0 = w_src + sum((c_vec[k] * (d[k] * t[k]) for k in range(3)), ref.ZERO)
    at = [abs(x) for x in t]
    sat = sum(at)
    e = sum(d[k] * at[k] * (d[k] * at[k] + sat) * inv_v[k] for k in range(3)) / M2_EN
    lo, hi = ref.sqrt_bounds(w0.norm2())
    return S * max(F(0), lo - e) / 3, S * (hi + e) / 3


def power_box_bound_src(t, dlo, dhi, ctx):
    w_src, c_vec, inv_v, _, _, _ = ctx
    dmid = tuple((a + b) / 2 for a, b in zip(dlo, dhi))
    delta = tuple((b - a) / 2 for a, b in zip(dlo, dhi))
    w0 = w_src + sum((c_vec[k] * (dmid[k] * t[k]) for k in range(3)), ref.ZERO)
    lo0, hi0 = ref.sqrt_bounds(w0.norm2())
    at = [abs(x) for x in t]
    sat = sum(at)
    e_mid = sum(dmid[k] * at[k] * (dmid[k] * at[k] + sat) * inv_v[k] for k in range(3)) / M2_EN
    e_hi = sum(dhi[k] * at[k] * (dhi[k] * at[k] + sat) * inv_v[k] for k in range(3)) / M2_EN
    slack = sum(delta[k] * at[k] * inv_v[k] for k in range(3))
    return S * max(F(0), lo0 - e_mid) / 3, S * (hi0 + slack + e_hi) / 3


def fix_resistance_box_src(t, dlo, dhi, ctx):
    w_src, c_vec, inv_v, ws_c, cc, _ = ctx
    lo, hi = list(dlo), list(dhi)
    at = [abs(x) for x in t]
    sat = sum(at)
    for j in range(3):
        if t[j] == 0:
            lo[j] = hi[j]
    changed = True
    while changed:
        changed = False
        if lo[0] == hi[0] and lo[1] == hi[1] and lo[2] == hi[2]:
            break
        dmid = [(lo[k] + hi[k]) / 2 for k in range(3)]
        delta = [(hi[k] - lo[k]) / 2 for k in range(3)]
        w0 = w_src + sum((c_vec[k] * (dmid[k] * t[k]) for k in range(3)), ref.ZERO)
        _, hi0 = ref.sqrt_bounds(w0.norm2())
        w0_max = hi0 + sum(delta[k] * at[k] * inv_v[k] for k in range(3))
        e_hi = sum(hi[k] * at[k] * (hi[k] * at[k] + sat) * inv_v[k] for k in range(3)) / M2_EN
        w_max = w0_max + e_hi
        gamma = P_EN * sum(hi[k] * at[k] for k in range(3)) / M3_EN
        for j in range(3):
            if lo[j] == hi[j]:
                continue
            tj = t[j]
            Lmin = ws_c[j] * tj
            Lmax = Lmin
            for k in range(3):
                coef = cc[j][k] * t[k] * tj
                if coef >= 0:
                    Lmin += lo[k] * coef
                    Lmax += hi[k] * coef
                else:
                    Lmin += hi[k] * coef
                    Lmax += lo[k] * coef
            eta_j = (hi[j] * at[j] + sat) * inv_v[j] / M2_EN
            err_j = at[j] * (e_hi * inv_v[j] + w_max * (eta_j + gamma))
            if Lmin > err_j:
                lo[j] = hi[j]
                changed = True
            elif Lmax < -err_j:
                hi[j] = lo[j]
                changed = True
    return rbc.resistance_vertices(tuple(lo), tuple(hi))


def summarize(rows, limit):
    lower, _, witness = max(rows, key=lambda x: x[0])
    upper = max(x[1] for x in rows)
    status = STATUS[0] if lower > limit else STATUS[1] if upper <= limit else STATUS[2]
    return status, lower, upper, witness


def check_box(box, method, limit, stats):
    plo, phi, dlo, dhi, v_src = box
    ctx = src_context(v_src)
    vf = ctx[5]
    if method in ("all64", "mixed48"):
        pts = rbc.power_corners(plo, phi, method == "mixed48")
        ds = rbc.resistance_vertices(dlo, dhi)
        return summarize([enclose(p, d, v_src, vf, limit, stats) + ((p, d),) for p in pts for d in ds], limit)

    pts = rbc.power_corners(plo, phi, True)
    ts = [tuple(x * R0 / S ** 2 for x in p) for p in pts]

    if method == "lin48":
        ds = rbc.resistance_vertices(dlo, dhi)
        cands = []
        for p, t in zip(pts, ts):
            for d in ds:
                a, b = linear_src(t, d, ctx)
                cands.append((a, b, p, d))
        floor = max(a for a, _, _, _ in cands)
        return summarize([enclose(p, d, v_src, vf, limit, stats) + ((p, d),) for _, b, p, d in cands if b >= floor], limit)

    pbounds = [power_box_bound_src(t, dlo, dhi, ctx) for t in ts]

    if method == "pruned":
        pfloor = max(a for a, _ in pbounds)
        cands = []
        for p, t, (_, pb_hi) in zip(pts, ts, pbounds):
            if pb_hi < pfloor:
                continue
            for d in fix_resistance_box_src(t, dlo, dhi, ctx):
                a, b = linear_src(t, d, ctx)
                cands.append((a, b, p, d))
        floor = max(a for a, _, _, _ in cands)
        return summarize([enclose(p, d, v_src, vf, limit, stats) + ((p, d),) for _, b, p, d in cands if b >= floor], limit)

    # method == "verdict"
    if all(pb_hi <= limit for _, pb_hi in pbounds):
        return STATUS[1], None, None, None
    cands = []
    for p, t, (_, pb_hi) in zip(pts, ts, pbounds):
        if pb_hi <= limit:
            continue
        for d in fix_resistance_box_src(t, dlo, dhi, ctx):
            a, b = linear_src(t, d, ctx)
            if a > limit:
                return STATUS[0], None, None, (p, d)
            if b > limit:
                cands.append((b, p, d))
    if not cands:
        return STATUS[1], None, None, None
    unresolved = False
    for _, p, d in sorted(cands, key=lambda x: -x[0]):
        lo, hi = enclose(p, d, v_src, vf, limit, stats)
        if lo > limit:
            return STATUS[0], None, None, (p, d)
        unresolved |= hi > limit
    return (STATUS[2] if unresolved else STATUS[1]), None, None, None


def rand_vsrc(rng, eps_frac):
    """Draw exact Q(omega) perturbed source v_j = u_j + delta_j with |delta_j| <= eps_frac."""
    out = []
    lim = int(eps_frac * 10000)
    for u_j in U:
        while True:
            da = F(rng.randint(-lim, lim), 10000)
            db = F(rng.randint(-lim, lim), 10000)
            dp = ref.Phasor(da, db)
            if dp.norm2() <= eps_frac ** 2:
                out.append(u_j + dp)
                break
    return tuple(out)


def float_max_src(plo, phi, dlo, dhi, v_src, scale):
    om = np.exp(2j * np.pi / 3)
    u = np.array([1.0, om ** 2, om])
    vs = np.array([float(v.a) + float(v.b) * om for v in v_src])
    sel = np.array(CORNERS, bool)
    t = np.where(sel, np.array(phi, float), np.array(plo, float)) * scale * 0.4 / 230.0 ** 2
    d = np.where(sel, np.array(dhi, float), np.array(dlo, float))
    t4, d4 = t[:, None, :], d[None, :, :]
    z = np.broadcast_to(vs, (8, 8, 3)).astype(complex).copy()
    for _ in range(60):
        h = t4 / np.conj(z)
        z = vs + d4 * h + h.sum(axis=-1, keepdims=True)
    return float(np.max(230.0 * np.abs((u * z).sum(axis=-1)) / 3.0))


def workloads():
    rng = random.Random(20261215)
    # Workload 1: 300 random boxes with unequal powers, varying resistances, and complex |delta| <= 0.004 (<=0.92 V/ph)
    rand_1v = []
    for _ in range(300):
        pp = [sorted((rng.randint(-1864, 1864), rng.randint(-1864, 1864))) for _ in range(3)]
        dp = [sorted((rng.randint(950, 1050), rng.randint(950, 1050))) for _ in range(3)]
        vs = rand_vsrc(rng, F("0.004"))
        rand_1v.append((
            tuple(F(a) for a, _ in pp),
            tuple(F(b) for _, b in pp),
            tuple(F(a, 1000) for a, _ in dp),
            tuple(F(b, 1000) for _, b in dp),
            vs,
        ))
    # Workload 2: Near-limit boxes within 1% of 1 V (power scaled while keeping source unbalance fixed)
    near_1v = []
    for plo, phi, dlo, dhi, vs in rand_1v:
        if float_max_src(plo, phi, dlo, dhi, vs, 0.0) >= 0.98 or float_max_src(plo, phi, dlo, dhi, vs, 1.0) <= 1.01:
            continue
        a, b = 0.0, 1.0
        for _ in range(45):
            mid = 0.5 * (a + b)
            a, b = (mid, b) if float_max_src(plo, phi, dlo, dhi, vs, mid) < 1.0 else (a, mid)
        g = 0.5 * (a + b) * (1.0 + rng.uniform(-0.01, 0.01))
        near_1v.append((
            tuple(F(round(float(x) * g * 1000), 1000) for x in plo),
            tuple(F(round(float(x) * g * 1000), 1000) for x in phi),
            dlo,
            dhi,
            vs,
        ))
    # Workload 3: 200 boxes with full EN 50160 source asymmetry |delta| <= 0.02 against 2% VUF limit (4.6 V)
    en50160 = []
    for _ in range(200):
        pp = [sorted((rng.randint(-1864, 1864), rng.randint(-1864, 1864))) for _ in range(3)]
        dp = [sorted((rng.randint(950, 1050), rng.randint(950, 1050))) for _ in range(3)]
        vs = rand_vsrc(rng, EPS_EN)
        en50160.append((
            tuple(F(a) for a, _ in pp),
            tuple(F(b) for _, b in pp),
            tuple(F(a, 1000) for a, _ in dp),
            tuple(F(b, 1000) for _, b in dp),
            vs,
        ))
    return [
        ("random_1v (|delta|<=0.004, limit 1 V)", rand_1v, F(1)),
        ("near_1v   (|delta|<=0.004, within 1% of 1 V)", near_1v, F(1)),
        ("en50160   (|delta|<=0.02, limit 4.6 V)", en50160, F("4.6")),
    ]


def benchmark_exact(repeat):
    print("\n=== 3. Exact Rational 5-Method Benchmark Under Complex Source Asymmetry ===")
    methods = ("all64", "mixed48", "lin48", "pruned", "verdict")
    for label, boxes, limit in workloads():
        for b in boxes:
            check_src_inputs(*b)
        results, stats, times = {}, {}, {m: [] for m in methods}
        for rep in range(repeat):
            order = methods[rep % len(methods):] + methods[:rep % len(methods)]
            for m in order:
                st = dict(solved=0, retries=0)
                start = now()
                out = [check_box(b, m, limit, st) for b in boxes]
                times[m].append((now() - start) / 1e6)
                if rep == 0:
                    results[m], stats[m] = out, st
                elif out != results[m]:
                    raise ArithmeticError(f"{label} {m}: changed between passes")
        verdicts = [r[0] for r in results["all64"]]
        for m in methods[1:]:
            if [r[0] for r in results[m]] != verdicts:
                raise ArithmeticError(f"{label} {m}: verdicts differ from all64")
        for m in ("mixed48", "lin48", "pruned"):
            same = all(
                ref.decimal(x[1]) == ref.decimal(y[1]) and ref.decimal(x[2], up=True) == ref.decimal(y[2], up=True)
                for x, y in zip(results[m], results["all64"])
            )
            if not same:
                raise ArithmeticError(f"{label} {m}: 10-place bounds differ from all64")
        for box, r in zip(boxes, results["verdict"]):
            if r[0] == STATUS[0]:
                p, d = r[3]
                t = tuple(x * R0 / S ** 2 for x in p)
                ctx = src_context(box[4])
                if max(linear_src(t, d, ctx)[0], enclosure_src(t, d, box[4])[0]) <= limit:
                    raise ArithmeticError("verdict witness not proved")
        counts = {s: verdicts.count(s) for s in STATUS}
        print(f"\n  {label}: {len(boxes)} boxes ({counts['VIOLATION']} viol, {counts['CERTIFIED']} cert, "
              f"{counts['UNRESOLVED']} unres); all 5 methods agree & full bounds match to 10 places")
        base64 = statistics.median(times["all64"])
        base48 = statistics.median(times["mixed48"])
        for m in methods:
            med = statistics.median(times[m])
            print(f"    {m:8s} verts {stats[m]['solved']:5d} ({stats[m]['solved'] / len(boxes):5.2f}/box), "
                  f"retries {stats[m]['retries']:3d}, med {med:8.1f} ms ({repeat} passes), "
                  f"{base64 / med:5.2f}x vs all64 ({base48 / med:5.2f}x vs mixed48)")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repeat", type=int, default=5, help="timed passes per method in rotating order")
    args = ap.parse_args()
    check_proof_constants()
    audit_resistance_box_pruner()
    witnesses_50digit()
    stress_3way_uncertainty()
    benchmark_exact(args.repeat)


if __name__ == "__main__":
    main()
