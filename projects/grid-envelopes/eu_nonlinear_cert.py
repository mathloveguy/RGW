"""Independent audit of eu_screen.py & continuous [0,1]^55 nonlinear ZIP / Volt-VAR certificates.

Extends eu_box.py and eu_screen.py in three parts:
  1. Independent 50-digit audit of eu_screen.py's scaled-integer primitives (`reciprocal_r` at
     radius 0.33 on 5,000 random complex boxes, plus analytic 110x110 Jacobian check against
     `derivatives_r` across 20 random operating points) AND 50-digit mpmath audit of this script's
     own outward-rounded float64 interval primitives, Rump `verifylss`, fused `verifylss_fused`,
     and gap-free 2-D bus-wise subdivision enclosure `eval_subdiv_all`.
  2. Continuous [0, 1]^55 preconditioned Picard + gap-free bus-subdivision + fused Perron-Frobenius
     Krawczyk/Rump `verifylss_fused` certificates for ALL TEN measured residential ZIP cases from
     eu_measured.py (all 5 models x both 0.95-1.10 pu and 0.90-1.10 pu voltage bands):
       - Bokhari Summer A-F (ZIP)           [0.95-1.10 pu & 0.90-1.10 pu]
       - NREL OCHRE mix seeds 101, 102, 103 [0.95-1.10 pu & 0.90-1.10 pu]
       - Hajagos ASHP (unif 0.95 PF, ZIP)   [0.95-1.10 pu & 0.90-1.10 pu]
     Every case certifies global existence, uniqueness, and no-load branch containment (x = 1 in X_root,
     with every sub-face X_sub and anchor box strictly inside X_root) on the unpartitioned [0, 1]^55
     hypercube, proves all 2,718 bus-phases stay inside the band at lam_ok, and pairs each with a
     40-digit mpmath verified FAIL witness at lam_fail.
  3. Global continuous [0, 1]^55 Clarke-Krawczyk certificates for EN 50160 autonomous EN 50549 /
     IEEE 1547 Cat B Volt-VAR export at BOTH 240.18 V (+4.4%) and 235.75 V (+2.5%) taps:
     - At 240.18 V, uses preconditioned Picard + gap-free bus-wise 2-D subdivision + fused Clarke
       sensitivity (Go = -M_eff_g (dI_df + dJ G) - (M_all J_mid E_g) G, audited in Part 1 across
       kink-straddling boxes) to globally certify the 0.1 W bracket [2.0022, 2.0023] kW/cust
       across ALL f in [0, 1]^55 and ALL 2,718 bus-phases (unres=0, 31 faces, 0 splits, x*(0) in
       X_root and every X_sub subset X_root), collapsing 55 -> 0 free coordinates in 8 pure
       Lebourg face steps to prove `A + 11 B homes` (LOAD 2,6,7,10,11,13,15,23,35,36,37) is the
       EXACT UNIQUE GLOBAL MAXIMIZER of 906A, paired with a 40-digit FAIL witness at 2.0023 kW/cust
       and 1-step screen recovery from A-only at 2.0300 kW/cust.
     - At 235.75 V (+2.5% tap, where 19/19 random coordinate-ascent starts get trapped in a false
       local maximum A + 14 B at 252.214 V), uses an exact Fraction-normalized Lagrangian-dual
       weighted-slab octree over electrical-distance phase totals (w_A, w_B, w_C) in [0, 1]^3
       (audited in Part 1G to 50 digits) with exact centered affine envelopes and Lebourg corner
       dominance to globally certify [2.6260, 2.6262] kW/cust across ALL f in [0, 1]^55 and ALL
       2,718 bus-phases (root Banach contraction th_root < 1, x*(0) in X_root, every leaf inside
       X_root), proving A-only attains the true global continuous limit (40-digit FAIL witness at
       2.6262 kW/cust: 906A = 253.000488 V).

Run from the repository root (takes ~2 minutes; requires numpy and mpmath):
    python3 projects/grid-envelopes/eu_nonlinear_cert.py European_LV_Test_Feeder_v2.zip
"""
import argparse
import math
import sys
import time
from fractions import Fraction as F
from pathlib import Path

import mpmath as mp
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eu_box  # noqa: E402
import eu_case  # noqa: E402
import eu_measured  # noqa: E402
import eu_replay  # noqa: E402
import eu_screen  # noqa: E402

EPS64 = np.finfo(np.float64).eps
ETA64 = 1e-300


# =============================================================================
# RIGOROUS OUTWARD-ROUNDED FLOAT64 INTERVAL ARITHMETIC & RUMP VERIFYLSS
# =============================================================================

def iv_add(a, b):
    al, ah = a
    bl, bh = b
    lo, hi = al + bl, ah + bh
    return lo - (2.0 * EPS64 * np.abs(lo) + ETA64), hi + (2.0 * EPS64 * np.abs(hi) + ETA64)


def iv_sub(a, b):
    return iv_add(a, (-b[1], -b[0]))


def iv_mul(a, b):
    al, ah = a
    bl, bh = b
    p1, p2, p3, p4 = al * bl, al * bh, ah * bl, ah * bh
    lo = np.minimum(np.minimum(p1, p2), np.minimum(p3, p4))
    hi = np.maximum(np.maximum(p1, p2), np.maximum(p3, p4))
    return lo - (2.0 * EPS64 * np.abs(lo) + ETA64), hi + (2.0 * EPS64 * np.abs(hi) + ETA64)


def iv_sq(a):
    al, ah = a
    p1, p2 = al * al, ah * ah
    lo = np.where((al <= 0.0) & (ah >= 0.0), 0.0, np.minimum(p1, p2))
    hi = np.maximum(p1, p2)
    return np.maximum(0.0, lo - (2.0 * EPS64 * lo + ETA64)), hi + (2.0 * EPS64 * hi + ETA64)


def iv_div_pos(a, b):
    al, ah = a
    bl, bh = b
    eu_case.require(bool(np.all(bl > 0.0)), "non-positive interval denominator")
    p1, p2, p3, p4 = al / bl, al / bh, ah / bl, ah / bh
    lo = np.minimum(np.minimum(p1, p2), np.minimum(p3, p4))
    hi = np.maximum(np.maximum(p1, p2), np.maximum(p3, p4))
    return lo - (3.0 * EPS64 * np.abs(lo) + ETA64), hi + (3.0 * EPS64 * np.abs(hi) + ETA64)


def iv_sqrt_pos(a):
    al, ah = a
    eu_case.require(bool(np.all(al > 0.0)), "non-positive interval sqrt")
    lo, hi = np.sqrt(al), np.sqrt(ah)
    return lo - (3.0 * EPS64 * lo + ETA64), hi + (3.0 * EPS64 * hi + ETA64)


def iv_matmul_exact_left(M, X):
    Xl, Xh = X
    n = M.shape[1]
    Mp, Mm = np.maximum(M, 0.0), np.minimum(M, 0.0)
    lo = Mp @ Xl + Mm @ Xh
    hi = Mp @ Xh + Mm @ Xl
    err = ((n + 4) * EPS64) * (np.abs(M) @ np.maximum(np.abs(Xl), np.abs(Xh))) + (n + 4) * ETA64
    return lo - err, hi + err


def iv_matmul(A, B):
    Al, Ah = A
    Bl, Bh = B
    n = Al.shape[1]
    Am = 0.5 * (Al + Ah)
    Ar = 0.5 * (Ah - Al) + 2.0 * EPS64 * np.maximum(np.abs(Al), np.abs(Ah)) + ETA64
    Bm = 0.5 * (Bl + Bh)
    Br = 0.5 * (Bh - Bl) + 2.0 * EPS64 * np.maximum(np.abs(Bl), np.abs(Bh)) + ETA64
    Cm = Am @ Bm
    absA, absB = np.abs(Am) + Ar, np.abs(Bm) + Br
    Cr = np.abs(Am) @ Br + Ar @ absB + ((n + 6) * EPS64) * (absA @ absB) + (n + 6) * ETA64
    return Cm - Cr, Cm + Cr


def iv_abs_max(a):
    return np.maximum(np.abs(a[0]), np.abs(a[1]))


def build_real_mat(Mc):
    m, n = Mc.shape
    Mr = np.zeros((2 * m, 2 * n))
    Mr[0::2, 0::2] = Mc.real
    Mr[0::2, 1::2] = -Mc.imag
    Mr[1::2, 0::2] = Mc.imag
    Mr[1::2, 1::2] = Mc.real
    return Mr


def block_diag_J(d11, d12, d21, d22):
    Jl = np.zeros((110, 110))
    Jh = np.zeros((110, 110))
    idx = np.arange(55)
    Jl[2 * idx, 2 * idx], Jh[2 * idx, 2 * idx] = d11
    Jl[2 * idx, 2 * idx + 1], Jh[2 * idx, 2 * idx + 1] = d12
    Jl[2 * idx + 1, 2 * idx], Jh[2 * idx + 1, 2 * idx] = d21
    Jl[2 * idx + 1, 2 * idx + 1], Jh[2 * idx + 1, 2 * idx + 1] = d22
    return Jl, Jh


def df_mat(dr, di):
    Dl = np.zeros((110, 55))
    Dh = np.zeros((110, 55))
    idx = np.arange(55)
    Dl[2 * idx, idx], Dh[2 * idx, idx] = dr
    Dl[2 * idx + 1, idx], Dh[2 * idx + 1, idx] = di
    return Dl, Dh


def iv_mul_right_block2(M_r, j_blocks):
    """Exact outward-rounded enclosure of M_r @ block_diag(2x2 blocks)."""
    j00, j01, j10, j11 = j_blocks
    Me, Mo = M_r[:, 0::2], M_r[:, 1::2]
    c0 = iv_add(iv_mul((Me, Me), (j00[None, :], j00[None, :])),
                iv_mul((Mo, Mo), (j10[None, :], j10[None, :])))
    c1 = iv_add(iv_mul((Me, Me), (j01[None, :], j01[None, :])),
                iv_mul((Mo, Mo), (j11[None, :], j11[None, :])))
    lo = np.empty_like(M_r)
    hi = np.empty_like(M_r)
    lo[:, 0::2], hi[:, 0::2] = c0
    lo[:, 1::2], hi[:, 1::2] = c1
    return lo, hi


def dual_weighted_slab_centered(A_lo, A_hi, fm, w_bounds, idx_by_ph, w_ph):
    """Sound outward enclosure of sum_j c_ij (f_j - fm_j) over a convex phase-weighted slab.

    Holds for ALL c_ij in [A_lo, A_hi] and ALL f in [0, 1]^n satisfying
    Wl_p <= sum_{j in p} w_j f_j <= Wh_p for each phase p in {0, 1, 2}.
    Uses the exact affine envelope on [0, 1] at endpoints f_j in {0, 1}:
      c_ij (f_j - fm_j) <= (A_hi (1 - fm_j) + A_lo fm_j) f_j - A_lo fm_j
      -c_ij (f_j - fm_j) <= (-A_lo (1 - fm_j) - A_hi fm_j) f_j + A_hi fm_j
    followed by unconditionally sound Lagrangian weak duality for any dual multiplier lam:
      sum m_j f_j <= sum max(0, m_j - lam w_j) + max(lam Wl, lam Wh).
    """
    eu_case.require(bool(np.all((fm >= 0.0) & (fm <= 1.0))), "fm out of [0, 1]")
    n = fm.shape[0]
    fm_iv = (fm[None, :], fm[None, :])
    om_iv = iv_sub((np.ones((1, n)), np.ones((1, n))), fm_iv)
    u_slope_h = iv_add(iv_mul((A_hi, A_hi), om_iv), iv_mul((A_lo, A_lo), fm_iv))[1]
    u_const_h = iv_mul((-A_lo, -A_lo), fm_iv)[1]
    l_slope_neg_h = iv_add(iv_mul((-A_lo, -A_lo), om_iv), iv_mul((-A_hi, -A_hi), fm_iv))[1]
    l_const_neg_h = iv_mul((A_hi, A_hi), fm_iv)[1]

    m = A_lo.shape[0]
    lo_tot = np.zeros(m)
    hi_tot = np.zeros(m)
    abs_tot = np.zeros(m)
    for p in range(len(idx_by_ph)):
        idx = idx_by_ph[p]
        w = w_ph[p]
        Wl, Wh = w_bounds[p]
        eu_case.require(bool(np.all(w > 0.0)) and Wl <= Wh, "invalid slab weights or bounds")
        for sgn, M_use, C_use in (
            (1, u_slope_h[:, idx], u_const_h[:, idx]),
            (-1, l_slope_neg_h[:, idx], l_const_neg_h[:, idx]),
        ):
            c_sum = np.sum(C_use, axis=1)
            c_abs = np.sum(np.abs(C_use), axis=1)
            r = M_use / w[None, :]
            ord_i = np.argsort(r, axis=1)[:, ::-1]
            w_s = np.take_along_axis(np.broadcast_to(w, M_use.shape), ord_i, axis=1)
            r_s = np.take_along_axis(r, ord_i, axis=1)
            cw = np.cumsum(w_s, axis=1)
            pos_w = np.sum(np.where(r_s > 0.0, w_s, 0.0), axis=1)
            lam = np.zeros(m)
            need_hi = pos_w > Wh
            if np.any(need_hi):
                hit_hi = cw[need_hi] >= Wh
                k_hi = np.where(np.any(hit_hi, axis=1), np.argmax(hit_hi, axis=1), w_s.shape[1] - 1)
                lam[need_hi] = np.maximum(0.0, r_s[need_hi, k_hi])
            need_lo = pos_w < Wl
            if np.any(need_lo):
                hit_lo = cw[need_lo] >= Wl
                k_lo = np.where(np.any(hit_lo, axis=1), np.argmax(hit_lo, axis=1), w_s.shape[1] - 1)
                lam[need_lo] = np.minimum(0.0, r_s[need_lo, k_lo])
            lw_l, lw_h = iv_mul((lam[:, None], lam[:, None]), (w[None, :], w[None, :]))
            res_h = iv_sub((M_use, M_use), (lw_l, lw_h))[1]
            s_val = np.sum(np.maximum(0.0, res_h), axis=1)
            t_val = np.maximum(
                iv_mul((lam, lam), (np.full(m, Wl), np.full(m, Wl)))[1],
                iv_mul((lam, lam), (np.full(m, Wh), np.full(m, Wh)))[1],
            )
            if sgn == 1:
                hi_tot = hi_tot + s_val + t_val + c_sum
            else:
                lo_tot = lo_tot - (s_val + t_val + c_sum)
            abs_tot = abs_tot + s_val + np.abs(t_val) + c_abs
    # Higham Lemma 3.1: <= 2*n + 3*len(idx_by_ph) additions; (3*n + 20)*EPS64 = (6*n + 40)*u
    k_pad = float(3 * n + 20)
    pad = (k_pad * EPS64) * abs_tot + k_pad * ETA64
    return lo_tot - pad, hi_tot + pad


def current_and_jac_from_PQ(x_iv, P, Q, dPdr, dQdr, dPdf, dQdf):
    """Exact interval enclosure of I(x) = conj((P + iQ)/x) and its 2x2 real Clarke Jacobian."""
    u = (x_iv[0][0::2], x_iv[1][0::2])
    w = (x_iv[0][1::2], x_iv[1][1::2])
    u2, w2, uw = iv_sq(u), iv_sq(w), iv_mul(u, w)
    r2 = iv_add(u2, w2)
    r = iv_sqrt_pos(r2)
    r3 = iv_mul(r2, r)
    r4 = iv_sq(r2)
    u2_m_w2 = iv_sub(u2, w2)
    w2_m_u2 = (-u2_m_w2[1], -u2_m_w2[0])
    two_uw = (2.0 * uw[0], 2.0 * uw[1])
    neg_two_uw = (-two_uw[1], -two_uw[0])

    I_re = iv_div_pos(iv_add(iv_mul(P, u), iv_mul(Q, w)), r2)
    I_im = iv_div_pos(iv_sub(iv_mul(P, w), iv_mul(Q, u)), r2)

    u2_r3, w2_r3, uw_r3 = iv_div_pos(u2, r3), iv_div_pos(w2, r3), iv_div_pos(uw, r3)
    u2mw2_r4, w2mu2_r4 = iv_div_pos(u2_m_w2, r4), iv_div_pos(w2_m_u2, r4)
    n2uw_r4 = iv_div_pos(neg_two_uw, r4)
    p2uw_r4 = (-n2uw_r4[1], -n2uw_r4[0])

    dIre_du = iv_add(
        iv_add(iv_mul(dPdr, u2_r3), iv_mul(P, w2mu2_r4)),
        iv_add(iv_mul(dQdr, uw_r3), iv_mul(Q, n2uw_r4)),
    )
    dIre_dw = iv_add(
        iv_add(iv_mul(dPdr, uw_r3), iv_mul(P, n2uw_r4)),
        iv_add(iv_mul(dQdr, w2_r3), iv_mul(Q, u2mw2_r4)),
    )
    dIim_du = iv_add(
        iv_add(iv_mul(dPdr, uw_r3), iv_mul(P, n2uw_r4)),
        iv_add((-iv_mul(dQdr, u2_r3)[1], -iv_mul(dQdr, u2_r3)[0]), iv_mul(Q, u2mw2_r4)),
    )
    dIim_dw = iv_add(
        iv_add(iv_mul(dPdr, w2_r3), iv_mul(P, u2mw2_r4)),
        iv_add((-iv_mul(dQdr, uw_r3)[1], -iv_mul(dQdr, uw_r3)[0]), iv_mul(Q, p2uw_r4)),
    )
    dIre_df = iv_div_pos(iv_add(iv_mul(dPdf, u), iv_mul(dQdf, w)), r2)
    dIim_df = iv_div_pos(iv_sub(iv_mul(dPdf, w), iv_mul(dQdf, u)), r2)

    I_lo, I_hi = np.empty(110), np.empty(110)
    I_lo[0::2], I_hi[0::2] = I_re
    I_lo[1::2], I_hi[1::2] = I_im
    return (I_lo, I_hi), (dIre_du, dIre_dw, dIim_du, dIim_dw), (dIre_df, dIim_df)


def verifylss(A, B):
    """Perron-Frobenius weighted Krawczyk + Rump verified enclosure for A @ G = B.

    Returns (G_lo, G_hi, theta). When theta < 1, proves every real matrix in A is nonsingular
    and every solution satisfies G in [G_lo, G_hi].
    """
    n = A[0].shape[0]
    C = np.linalg.inv(0.5 * (A[0] + A[1]))
    CA = iv_matmul_exact_left(C, A)
    I_n = np.eye(n)
    Kabs = iv_abs_max(iv_sub((I_n, I_n), CA))

    v = np.ones(n)
    for _ in range(60):
        v = Kabs @ v + 1e-12
        v /= np.max(v)
    Kv_hi = (Kabs @ v) * (1.0 + (n + 6) * EPS64) + (n + 6) * ETA64
    theta = float(np.max(Kv_hi / v)) * (1.0 + 4 * EPS64)
    if not (theta < 1.0):
        return None, None, theta

    G0 = C @ (0.5 * (B[0] + B[1]))
    Res = iv_sub(B, iv_matmul(A, (G0, G0)))
    Rabs = iv_abs_max(iv_matmul_exact_left(C, Res))
    alpha = np.max(Rabs / v[:, None], axis=0) / (1.0 - theta) * (1.0 + 8 * EPS64)
    rad = v[:, None] * alpha[None, :] + ETA64
    for _ in range(15):
        Krad = (Kabs @ rad) * (1.0 + (n + 6) * EPS64) + (n + 6) * ETA64
        rad = np.minimum(rad, (Rabs + Krad) * (1.0 + 4 * EPS64) + ETA64)
    pad_g = 2.0 * EPS64 * (np.abs(G0) + rad) + ETA64
    return G0 - rad - pad_g, G0 + rad + pad_g, theta


def verifylss_fused(M_bus_r, J_iv, dI_df_iv):
    """Fused Perron-Frobenius weighted Krawczyk + Rump solver for (I + M J) G = -M dI_df.

    Fuses C @ M BEFORE multiplying by block-diagonal J_iv and dI_df_iv, eliminating the
    C @ (M @ J) wrapping effect while preserving full mathematical soundness.
    """
    n = M_bus_r.shape[0]
    I_n = np.eye(n)
    J_mid = 0.5 * (J_iv[0] + J_iv[1])
    dI_mid = 0.5 * (dI_df_iv[0] + dI_df_iv[1])
    C = np.linalg.inv(I_n + M_bus_r @ J_mid)
    CM_iv = iv_matmul_exact_left(C, (M_bus_r, M_bus_r))
    ImC_iv = iv_sub((I_n, I_n), (C, C))
    Kmat = iv_sub(ImC_iv, iv_matmul(CM_iv, J_iv))
    Kabs = iv_abs_max(Kmat)

    v = np.ones(n)
    for _ in range(60):
        v = Kabs @ v + 1e-12
        v /= np.max(v)
    Kv_hi = (Kabs @ v) * (1.0 + (n + 6) * EPS64) + (n + 6) * ETA64
    theta = float(np.max(Kv_hi / v)) * (1.0 + 4.0 * EPS64)
    if not (theta < 1.0):
        return None, None, theta

    G0 = -(C @ (M_bus_r @ dI_mid))
    CG0 = iv_matmul_exact_left(C, (G0, G0))
    inner = iv_add(dI_df_iv, iv_matmul(J_iv, (G0, G0)))
    R_iv = iv_sub((-CG0[1], -CG0[0]), iv_matmul(CM_iv, inner))
    Rabs = iv_abs_max(R_iv)

    alpha = np.max(Rabs / v[:, None], axis=0) / (1.0 - theta) * (1.0 + 8.0 * EPS64)
    rad = v[:, None] * alpha[None, :] + ETA64
    for _ in range(15):
        Krad = (Kabs @ rad) * (1.0 + (n + 6) * EPS64) + (n + 6) * ETA64
        rad = np.minimum(rad, (Rabs + Krad) * (1.0 + 4.0 * EPS64) + ETA64)
    pad_g = 2.0 * EPS64 * (np.abs(G0) + rad) + ETA64
    return G0 - rad - pad_g, G0 + rad + pad_g, theta


def eval_zip_unit(x_iv, p0, q0, zp, zq, c0=1.05):
    """Exact interval enclosure of unit-load current I_1(x) and its 2x2 real Jacobian J_1(x) at f = 1."""
    u = (x_iv[0][0::2], x_iv[1][0::2])
    w = (x_iv[0][1::2], x_iv[1][1::2])
    r = iv_sqrt_pos(iv_add(iv_sq(u), iv_sq(w)))
    m = (c0 * r[0] * (1.0 - 2.0 * EPS64), c0 * r[1] * (1.0 + 2.0 * EPS64))

    def qiv(co):
        a, b, c = co[:, 0], co[:, 1], co[:, 2]
        y1, y2 = a * m[0] ** 2 + b * m[0] + c, a * m[1] ** 2 + b * m[1] + c
        lo, hi = np.minimum(y1, y2), np.maximum(y1, y2)
        vv = a != 0.0
        mv = np.where(vv, -b / np.where(vv, 2.0 * a, 1.0), -1.0)
        inv = vv & (mv >= m[0]) & (mv <= m[1])
        yv = a * mv ** 2 + b * mv + c
        lo = np.where(inv, np.minimum(lo, yv), lo)
        hi = np.where(inv, np.maximum(hi, yv), hi)
        pad = 8.0 * EPS64 * (np.abs(a) * m[1] ** 2 + np.abs(b) * m[1] + np.abs(c)) + ETA64
        d1, d2 = c0 * (2.0 * a * m[0] + b), c0 * (2.0 * a * m[1] + b)
        dlo, dhi = np.minimum(d1, d2), np.maximum(d1, d2)
        dpad = 8.0 * EPS64 * c0 * (2.0 * np.abs(a) * m[1] + np.abs(b)) + ETA64
        return (lo - pad, hi + pad), (dlo - dpad, dhi + dpad)

    fp, dfp = qiv(zp)
    fq, dfq = qiv(zq)
    P = iv_mul((p0, p0), fp)
    Q = iv_mul((q0, q0), fq)
    dP = iv_mul((p0, p0), dfp)
    dQ = iv_mul((q0, q0), dfq)
    return current_and_jac_from_PQ(x_iv, P, Q, dP, dQ, P, Q)


def eval_subdiv_all(X, fl, fh, J0_blocks, p0, q0, zp, zq, nu=8, nw=2, c0=1.05):
    """Gap-free 2-D bus-wise subdivision enclosure of h_j(x_j, f_j) = f_j I_{1,j}(x_j) - J_{0,j} x_j,
    I_{1,j}(x_j), and J_{1,j}(x_j) over x_j in X_j and f_j in [fl_j, fh_j].

    Because h_j is affine in f_j, its range over f_j in [fl_j, fh_j] equals the hull of its
    endpoints f_j = fl_j and f_j = fh_j. Adjacent sub-cell edges are bit-for-bit shared.
    """
    j00, j01, j10, j11 = J0_blocks
    ul, uh = X[0][0::2], X[1][0::2]
    wl, wh = X[0][1::2], X[1][1::2]
    u_edges = [ul] + [ul + (uh - ul) * (k / nu) for k in range(1, nu)] + [uh]
    w_edges = [wl] + [wl + (wh - wl) * (k / nw) for k in range(1, nw)] + [wh]
    h_lo_r = np.full(55, np.inf); h_hi_r = np.full(55, -np.inf)
    h_lo_i = np.full(55, np.inf); h_hi_i = np.full(55, -np.inf)
    i1_lo_r = np.full(55, np.inf); i1_hi_r = np.full(55, -np.inf)
    i1_lo_i = np.full(55, np.inf); i1_hi_i = np.full(55, -np.inf)
    j1_lo = [np.full(55, np.inf) for _ in range(4)]
    j1_hi = [np.full(55, -np.inf) for _ in range(4)]

    for iu in range(nu):
        u0, u1 = u_edges[iu], u_edges[iu + 1]
        for iw in range(nw):
            w0, w1 = w_edges[iw], w_edges[iw + 1]
            xs_l, xs_h = np.empty(110), np.empty(110)
            xs_l[0::2], xs_h[0::2] = u0, u1
            xs_l[1::2], xs_h[1::2] = w0, w1
            xm = 0.5 * (xs_l + xs_h)
            Im1, _, _ = eval_zip_unit((xm, xm), p0, q0, zp, zq, c0)
            _, J1t, _ = eval_zip_unit((xs_l, xs_h), p0, q0, zp, zq, c0)
            d11, d12, d21, d22 = J1t
            for k, (jl, jh) in enumerate(J1t):
                j1_lo[k] = np.minimum(j1_lo[k], jl)
                j1_hi[k] = np.maximum(j1_hi[k], jh)
            du = iv_sub((u0, u1), (xm[0::2], xm[0::2]))
            dw = iv_sub((w0, w1), (xm[1::2], xm[1::2]))
            um, wm = (xm[0::2], xm[0::2]), (xm[1::2], xm[1::2])
            Ir1 = (Im1[0][0::2], Im1[1][0::2])
            Ii1 = (Im1[0][1::2], Im1[1][1::2])
            ir1_c = iv_add(Ir1, iv_add(iv_mul(d11, du), iv_mul(d12, dw)))
            ii1_c = iv_add(Ii1, iv_add(iv_mul(d21, du), iv_mul(d22, dw)))
            i1_lo_r = np.minimum(i1_lo_r, ir1_c[0]); i1_hi_r = np.maximum(i1_hi_r, ir1_c[1])
            i1_lo_i = np.minimum(i1_lo_i, ii1_c[0]); i1_hi_i = np.maximum(i1_hi_i, ii1_c[1])
            j0xm_r = iv_add(iv_mul((j00, j00), um), iv_mul((j01, j01), wm))
            j0xm_i = iv_add(iv_mul((j10, j10), um), iv_mul((j11, j11), wm))
            for fv in (fl, fh):
                fiv = (fv, fv)
                hm_r = iv_sub(iv_mul(fiv, Ir1), j0xm_r)
                hm_i = iv_sub(iv_mul(fiv, Ii1), j0xm_i)
                s00 = iv_sub(iv_mul(fiv, d11), (j00, j00))
                s01 = iv_sub(iv_mul(fiv, d12), (j01, j01))
                s10 = iv_sub(iv_mul(fiv, d21), (j10, j10))
                s11 = iv_sub(iv_mul(fiv, d22), (j11, j11))
                hr = iv_add(hm_r, iv_add(iv_mul(s00, du), iv_mul(s01, dw)))
                hi = iv_add(hm_i, iv_add(iv_mul(s10, du), iv_mul(s11, dw)))
                h_lo_r = np.minimum(h_lo_r, hr[0]); h_hi_r = np.maximum(h_hi_r, hr[1])
                h_lo_i = np.minimum(h_lo_i, hi[0]); h_hi_i = np.maximum(h_hi_i, hi[1])

    hl, hh = np.empty(110), np.empty(110)
    hl[0::2], hh[0::2] = h_lo_r, h_hi_r
    hl[1::2], hh[1::2] = h_lo_i, h_hi_i
    J1_tight = tuple((j1_lo[k], j1_hi[k]) for k in range(4))
    I1_tight = ((i1_lo_r, i1_hi_r), (i1_lo_i, i1_hi_i))
    return (hl, hh), I1_tight, J1_tight


def precond_picard_box(fl, fh, x_mid_c, M_bus_r, one_bus, p0, q0, zp, zq, c0=1.05):
    """Certify a Brouwer trapping box X_trap of T(x,f) = C*1 - (CM)h(x,f) + E*x, intersect to
    convex X <= X_trap (preserving every fixed point of X_trap by invariance), and prove fused
    Perron-Frobenius contraction th_T < 1 on X (existence & uniqueness in X and X_trap).
    """
    I110 = np.eye(110)
    fm = 0.5 * (fl + fh)
    xm = np.empty(110)
    xm[0::2], xm[1::2] = x_mid_c.real, x_mid_c.imag
    Im1, J1m, _ = eval_zip_unit((xm, xm), p0, q0, zp, zq, c0)
    J0_blocks = tuple(fm * (0.5 * (a + b)) for a, b in J1m)
    J0_mat = block_diag_J(*((b, b) for b in J0_blocks))[0]
    A0_iv = iv_add((I110, I110), iv_matmul_exact_left(M_bus_r, (J0_mat, J0_mat)))
    C = np.linalg.inv(0.5 * (A0_iv[0] + A0_iv[1]))
    C1_iv = iv_matmul_exact_left(C, (one_bus, one_bus))
    CM_iv = iv_matmul_exact_left(C, (M_bus_r, M_bus_r))
    E_iv = iv_sub((I110, I110), iv_matmul_exact_left(C, A0_iv))
    eu_case.require(float(np.max(np.sum(iv_abs_max(E_iv), axis=1))) < 1e-6, "preconditioner C not verified invertible")

    dI1_mid = 0.5 * sum(df_mat((Im1[0][0::2], Im1[1][0::2]), (Im1[0][1::2], Im1[1][1::2])))
    G0 = -(C @ (M_bus_r @ dI1_mid))
    X0 = iv_add((xm, xm), iv_matmul_exact_left(G0, (fl - fm, fh - fm)))
    X = (X0[0] - 0.010, X0[1] + 0.010)

    verified = False
    for it in range(14):
        u_span = float(np.max(X[1][0::2] - X[0][0::2]))
        w_span = float(np.max(X[1][1::2] - X[0][1::2]))
        nu = 8 if u_span > 0.14 else (4 if u_span > 0.06 else 2)
        nw = 2 if w_span > 0.06 else 1
        h_iv, _, _ = eval_subdiv_all(X, fl, fh, J0_blocks, p0, q0, zp, zq, nu=nu, nw=nw, c0=c0)
        Xn = iv_add(iv_sub(C1_iv, iv_matmul(CM_iv, h_iv)), iv_matmul(E_iv, X))
        if np.all(Xn[0] > X[0]) and np.all(Xn[1] < X[1]):
            prev_w = float(np.max(X[1] - X[0]))
            verified = True
            X = Xn
            new_w = float(np.max(X[1] - X[0]))
            if it >= 2 and new_w > 0.985 * prev_w:
                break
        elif verified:
            X = (np.maximum(X[0], Xn[0]), np.minimum(X[1], Xn[1]))
            eu_case.require(bool(np.all(X[0] <= X[1])), "empty trapping intersection")
            break
        else:
            lo_new = np.minimum(X[0], Xn[0] - 0.02 * (Xn[1] - Xn[0]) - 1e-4)
            hi_new = np.maximum(X[1], Xn[1] + 0.02 * (Xn[1] - Xn[0]) + 1e-4)
            X = (lo_new, hi_new)
            if X[0][0::2].min() < 0.55:
                return None

    if not verified:
        return None
    u_span = float(np.max(X[1][0::2] - X[0][0::2]))
    w_span = float(np.max(X[1][1::2] - X[0][1::2]))
    nu = 8 if u_span > 0.14 else (4 if u_span > 0.06 else 2)
    nw = 2 if w_span > 0.06 else 1
    h_iv, I1_t, J1_t = eval_subdiv_all(X, fl, fh, J0_blocks, p0, q0, zp, zq, nu=nu, nw=nw, c0=c0)

    J_iv = block_diag_J(*(iv_mul((fl, fh), Jc) for Jc in J1_t))
    ImC_iv = iv_sub((I110, I110), (C, C))
    Kabs_T = iv_abs_max(iv_sub(ImC_iv, iv_matmul(CM_iv, J_iv)))
    v = np.ones(110)
    for _ in range(60):
        v = Kabs_T @ v + 1e-12
        v /= np.max(v)
    Kv_hi = (Kabs_T @ v) * (1.0 + 116 * EPS64) + 116 * ETA64
    th_T = float(np.max(Kv_hi / v)) * (1.0 + 4.0 * EPS64)
    if not (th_T < 1.0):
        return None
    return X, h_iv, I1_t, J_iv, J0_mat, C1_iv, CM_iv, E_iv, th_T


def _fmt_out_lo(v):
    return f"{math.floor(F(float(v)) * 1_000_000) / 1e6:.6f}"


def _fmt_out_hi(v):
    return f"{math.ceil(F(float(v)) * 1_000_000) / 1e6:.6f}"


# =============================================================================
# PART 1: INDEPENDENT AUDIT OF eu_screen.py & OWN INTERVAL PRIMITIVES (50-DIGIT)
# =============================================================================

def audit_primitives(zpath_arg):
    print("=== 1. Independent 50-Digit Audit of eu_screen.py & Outward Float64 Primitives ===")
    t0 = time.time()
    mp.mp.dps = 50
    rng = np.random.default_rng(20261215)
    S = eu_box.S

    # 1A. Audit eu_screen.reciprocal_r at rad_num=33 across 5,000 random complex boxes (25,000 corner/interior points)
    n_boxes = 5000
    a = rng.integers(67 * S // 100, 133 * S // 100 - 1, size=n_boxes, dtype=np.int64)
    b = rng.integers(a, 133 * S // 100 + 1, size=n_boxes, dtype=np.int64)
    c = rng.integers(-33 * S // 100, 33 * S // 100, size=n_boxes, dtype=np.int64)
    d = rng.integers(c, 33 * S // 100 + 1, size=n_boxes, dtype=np.int64)
    (rl, rh), (il, ih) = eu_screen.reciprocal_r(((a, b), (c, d)), rad_num=33)
    viol_r = 0
    for idx in range(n_boxes):
        # Test all 4 corners, midpoint, and w=0 interior points (when c < 0 < d, Re(1/conj(z)) peaks at w=0)
        pts = [
            (int(a[idx]), int(c[idx])), (int(a[idx]), int(d[idx])),
            (int(b[idx]), int(c[idx])), (int(b[idx]), int(d[idx])),
            ((int(a[idx]) + int(b[idx])) // 2, (int(c[idx]) + int(d[idx])) // 2),
        ]
        if int(c[idx]) < 0 < int(d[idx]):
            pts.extend([(int(a[idx]), 0), (int(b[idx]), 0)])
        for ui, wi in pts:
            u_m, w_m = mp.mpf(ui) / S, mp.mpf(wi) / S
            den = u_m * u_m + w_m * w_m
            re_v = u_m / den * S
            im_v = w_m / den * S
            if re_v < int(rl[idx]) or re_v > int(rh[idx]) or im_v < int(il[idx]) or im_v > int(ih[idx]):
                viol_r += 1
    eu_case.require(viol_r == 0, f"eu_screen.reciprocal_r violations: {viol_r}")

    # 1B. Audit eu_screen.derivatives_r against exact analytic complex-to-real Jacobian on Bokhari const-P
    zpath = Path(zpath_arg)
    fd_a = eu_replay.feeder(str(zpath))
    g_a = eu_replay.Grid(fd_a)
    constp_a, _ = eu_screen.build_measured_cases(g_a)
    t_bok = constp_a[0][1]
    with eu_case.source(zpath) as zf:
        edges, customers = eu_case.network(zf), eu_case.loads(zf)
    supply = eu_box.supplies()
    buses, phases, profiles = zip(*customers.values())
    ph = np.array(phases)
    ports = 3 * (np.array(buses) - 1) + ph
    downstream = np.zeros((907, 55), dtype=bool)
    downstream[buses, np.arange(55)] = True
    for j in reversed(edges):
        downstream[edges[j][0]] |= downstream[j]
    common = np.ones((907, 55), dtype=int)
    paths = {1: (eu_box.ZERO, eu_box.ZERO)}
    for j in range(1, 907):
        parent, pos, mutual = edges.get(j, (1, eu_box.ZERO, eu_box.ZERO))
        common[j] = np.where(downstream[j], j, common[parent])
        p_e, m_e = paths[parent]
        paths[j] = tuple(x + y for x, y in zip(p_e, pos)), tuple(x + y for x, y in zip(m_e, mutual))
    uniq_t = sorted(set(float(x) for x in t_bok))
    t_idx = np.array([uniq_t.index(float(x)) for x in t_bok])
    t_enc = [(F(repr(tv)), F(repr(tv))) for tv in uniq_t]
    table = np.zeros((907, 3, len(uniq_t), 2, 2), dtype=np.int64)
    for j in range(1, 907):
        p_e, m_e = paths[j]
        for dlt in range(3):
            zv = tuple(x + y for x, y in zip(p_e, m_e)) if dlt == 0 else m_e
            for ti, sl in enumerate(t_enc):
                table[j, dlt, ti] = eu_box.coefficient(zv, dlt, sl, supply)
    delta_ph = (np.arange(906 * 3)[:, None] - ph) % 3
    raw = table[np.repeat(common[1:], 3, axis=0), delta_ph, t_idx[None, :]]
    k_iv = tuple((raw[:, :, i, 0], raw[:, :, i, 1]) for i in range(2))
    cap_f = F("1.60")
    caps = np.array(
        [(eu_box.outer(S * cap_f * r[566] * (1 - eu_case.EPS))[0],
          eu_box.outer(S * cap_f * r[566] * (1 + eu_case.EPS))[1]) for r in profiles],
        dtype=np.int64,
    )
    a_iv = eu_box.scale(k_iv, (caps[:, 0], caps[:, 1]))
    (dl_s, dh_s), _ = eu_screen.derivatives_r(k_iv, a_iv, ports, (np.zeros(55, np.int64), np.full(55, S, np.int64)), slice(None))
    # Compare against analytic complex-to-real Jacobian at 20 random operating points inside [0, 1.60]
    k_mid = ((k_iv[0][0] + k_iv[0][1]) + 1j * (k_iv[1][0] + k_iv[1][1])) / (2 * S)
    p_kw_nom = np.array([float(cap_f * r[566]) for r in profiles])
    viol_j = 0
    for _ in range(20):
        f_s = rng.uniform(0.0, 1.0, size=55)
        pf = f_s * p_kw_nom
        x_pt = np.ones(55, complex)
        kb = k_mid[ports]
        for _ in range(40):
            x_pt = 1.0 - kb @ (pf / x_pt.conj())
        x_all = 1.0 - k_mid @ (pf / x_pt.conj())
        # Solve analytic d(x_bus)/d(p_j): (I - A_real) dx = -K_real_direct
        # Real form of x = 1 - kb @ (pf / conj(x)): dx = -kb @ (dp / conj(x)) + kb @ (pf * conj(dx) / conj(x)^2)
        c_inv = 1.0 / x_pt.conj()
        M_re = build_real_mat(kb * (pf * (c_inv ** 2))[None, :])
        # Conjugate flips sign of imaginary column!
        M_re[:, 1::2] *= -1.0
        D_re = build_real_mat(-kb * c_inv[None, :])[:, 0::2]  # real dp_j only
        G_bus = np.linalg.solve(np.eye(110) - M_re, D_re)
        # Propagate to all 2,718 outputs
        M_all_j = build_real_mat(k_mid * (pf * (c_inv ** 2))[None, :])
        M_all_j[:, 1::2] *= -1.0
        D_all_j = build_real_mat(-k_mid * c_inv[None, :])[:, 0::2]
        G_all = D_all_j + M_all_j @ G_bus
        d_ana = x_all.real[:, None] * G_all[0::2, :] + x_all.imag[:, None] * G_all[1::2, :]
        # Check enclosure against [dl_s / S, dh_s / S]
        viol_j += int(np.sum((d_ana < dl_s / S) | (d_ana > dh_s / S)))
    eu_case.require(viol_j == 0, f"eu_screen.derivatives_r Jacobian violations: {viol_j}")

    # 1C. Audit our own iv_matmul & verifylss against exact 50-digit solves on 100 random 10x10 interval systems
    viol_lss = 0
    for _ in range(100):
        A0 = np.eye(10) + 0.08 * rng.standard_normal((10, 10))
        Ar = 0.01 * rng.uniform(0.0, 1.0, size=(10, 10))
        B0 = rng.standard_normal((10, 3))
        Br = 0.02 * rng.uniform(0.0, 1.0, size=(10, 3))
        Gl, Gh, th = verifylss((A0 - Ar, A0 + Ar), (B0 - Br, B0 + Br))
        eu_case.require(th < 1.0, "random test system did not contract")
        # Sample 3 exact matrices inside [A0-Ar, A0+Ar] and solve at 50 digits
        for _ in range(3):
            As = A0 + rng.uniform(-1.0, 1.0, size=(10, 10)) * Ar
            Bs = B0 + rng.uniform(-1.0, 1.0, size=(10, 3)) * Br
            Am = mp.matrix([[mp.mpf(float(As[r, c])) for c in range(10)] for r in range(10)])
            for col in range(3):
                bv = mp.matrix([mp.mpf(float(Bs[r, col])) for r in range(10)])
                xv = mp.lu_solve(Am, bv)
                for r in range(10):
                    if xv[r] < mp.mpf(float(Gl[r, col])) or xv[r] > mp.mpf(float(Gh[r, col])):
                        viol_lss += 1
    eu_case.require(viol_lss == 0, f"verifylss violations: {viol_lss}")

    # 1D. Audit verifylss_fused on 100 random 10x10 (I + M J) G = -M dI_df systems (9,000 50-digit entries)
    viol_flss = 0
    for _ in range(100):
        M_t = 0.05 * rng.standard_normal((10, 10))
        J0_t = rng.standard_normal((10, 10))
        Jr_t = 0.02 * rng.uniform(0.0, 1.0, size=(10, 10))
        D0_t = rng.standard_normal((10, 3))
        Dr_t = 0.05 * rng.uniform(0.0, 1.0, size=(10, 3))
        Gl, Gh, th = verifylss_fused(M_t, (J0_t - Jr_t, J0_t + Jr_t), (D0_t - Dr_t, D0_t + Dr_t))
        eu_case.require(th < 1.0, "random fused test system did not contract")
        for _ in range(3):
            Js = J0_t + rng.uniform(-1.0, 1.0, size=(10, 10)) * Jr_t
            Ds = D0_t + rng.uniform(-1.0, 1.0, size=(10, 3)) * Dr_t
            Mm = mp.matrix([[mp.mpf(float(M_t[r, c])) for c in range(10)] for r in range(10)])
            Jm = mp.matrix([[mp.mpf(float(Js[r, c])) for c in range(10)] for r in range(10)])
            Am = mp.eye(10) + Mm * Jm
            Bm = -(Mm * mp.matrix([[mp.mpf(float(Ds[r, c])) for c in range(3)] for r in range(10)]))
            for col in range(3):
                bv = mp.matrix([Bm[r, col] for r in range(10)])
                xv = mp.lu_solve(Am, bv)
                for r in range(10):
                    if xv[r] < mp.mpf(float(Gl[r, col])) or xv[r] > mp.mpf(float(Gh[r, col])):
                        viol_flss += 1
    eu_case.require(viol_flss == 0, f"verifylss_fused violations: {viol_flss}")

    # 1E. Audit eval_subdiv_all (h_iv, I1_t, J1_t) at 50 digits on OCHRE 102 ZIP (50 boxes x 4 pts = 11,000 checks)
    _, het_a = eu_screen.build_measured_cases(g_a)
    _, zp_a, zq_a, tv_a = [x for x in het_a if "102 (ZIP)" in x[0]][0]
    p0_a = 2.4 * g_a.p; q0_a = p0_a * tv_a
    viol_sub = 0
    for _ in range(50):
        ul = rng.uniform(0.84, 0.96, size=55); uh = ul + rng.uniform(0.02, 0.14, size=55)
        wl = rng.uniform(-0.06, 0.00, size=55); wh = wl + rng.uniform(0.02, 0.10, size=55)
        xl, xh = np.empty(110), np.empty(110)
        xl[0::2], xh[0::2] = ul, uh; xl[1::2], xh[1::2] = wl, wh
        fl = rng.uniform(0.0, 0.4, size=55); fh = rng.uniform(0.6, 1.0, size=55)
        j0b = tuple(rng.uniform(-0.2, 0.2, size=55) for _ in range(4))
        h_iv, I1_t, J1_t = eval_subdiv_all((xl, xh), fl, fh, j0b, p0_a, q0_a, zp_a, zq_a, nu=4, nw=2)
        for _ in range(4):
            us = ul + rng.uniform(0.0, 1.0, size=55) * (uh - ul)
            ws = wl + rng.uniform(0.0, 1.0, size=55) * (wh - wl)
            fs = fl + rng.uniform(0.0, 1.0, size=55) * (fh - fl)
            for j in range(55):
                u_m = mp.mpf(float(us[j])); w_m = mp.mpf(float(ws[j]))
                f_m = mp.mpf(float(fs[j])); c0_m = mp.mpf("1.05")
                r2 = u_m * u_m + w_m * w_m; r = mp.sqrt(r2); m = c0_m * r
                fp = mp.mpf(float(zp_a[j, 0])) * m * m + mp.mpf(float(zp_a[j, 1])) * m + mp.mpf(float(zp_a[j, 2]))
                fq = mp.mpf(float(zq_a[j, 0])) * m * m + mp.mpf(float(zq_a[j, 1])) * m + mp.mpf(float(zq_a[j, 2]))
                P = mp.mpf(float(p0_a[j])) * fp; Q = mp.mpf(float(q0_a[j])) * fq
                ir1 = (P * u_m + Q * w_m) / r2; ii1 = (P * w_m - Q * u_m) / r2
                hr = f_m * ir1 - mp.mpf(float(j0b[0][j])) * u_m - mp.mpf(float(j0b[1][j])) * w_m
                hi = f_m * ii1 - mp.mpf(float(j0b[2][j])) * u_m - mp.mpf(float(j0b[3][j])) * w_m
                if (ir1 < mp.mpf(float(I1_t[0][0][j])) or ir1 > mp.mpf(float(I1_t[0][1][j]))
                        or ii1 < mp.mpf(float(I1_t[1][0][j])) or ii1 > mp.mpf(float(I1_t[1][1][j]))
                        or hr < mp.mpf(float(h_iv[0][2 * j])) or hr > mp.mpf(float(h_iv[1][2 * j]))
                        or hi < mp.mpf(float(h_iv[0][2 * j + 1])) or hi > mp.mpf(float(h_iv[1][2 * j + 1]))):
                    viol_sub += 1
    eu_case.require(viol_sub == 0, f"eval_subdiv_all violations: {viol_sub}")

    # 1F. Audit nonsmooth piecewise-linear Volt-VAR bus-subdivision & fused Go across 50 kink-straddling boxes
    v_src_vv = 416.0 / math.sqrt(3)
    E_vv = 2002.2
    Q_vv = 0.44 * (E_vv / 0.9)
    r1_vv, r2_vv = 234.6 / v_src_vv, 248.4 / v_src_vv
    r0l_vv, r0s_vv = 225.4 / v_src_vv, 211.6 / v_src_vv
    kq_hi_vv = Q_vv / (r2_vv - r1_vv)
    kq_lo_vv = Q_vv / (r0l_vv - r0s_vv)
    eps_bp = 8.0 * EPS64
    u3_a = np.array([1.0, np.exp(-2j * np.pi / 3), np.exp(2j * np.pi / 3)])
    rot_a = np.conj(u3_a[np.arange(2718) % 3])[:, None] * u3_a[g_a.ph][None, :] / (v_src_vv ** 2)
    M_all_vv = build_real_mat(fd_a["Z"] * rot_a)
    M_bus_vv = build_real_mat((fd_a["Z"] * rot_a)[g_a.bus])

    def eval_vv_unit(x_iv, fl_v, fh_v):
        u, w = (x_iv[0][0::2], x_iv[1][0::2]), (x_iv[0][1::2], x_iv[1][1::2])
        r = iv_sqrt_pos(iv_add(iv_sq(u), iv_sq(w)))
        def q_of_r(rv):
            return np.where(rv > r1_vv, Q_vv * np.minimum(1.0, (rv - r1_vv) / (r2_vv - r1_vv)),
                            np.where(rv < r0l_vv, -Q_vv * np.minimum(1.0, (r0l_vv - rv) / (r0l_vv - r0s_vv)), 0.0))
        ql = q_of_r(r[0]) - 16 * EPS64 * Q_vv
        qh = q_of_r(r[1]) + 16 * EPS64 * Q_vv
        in_hi = (r[0] > r1_vv * (1.0 + eps_bp)) & (r[1] < r2_vv * (1.0 - eps_bp))
        out_hi = (r[1] < r1_vv * (1.0 - eps_bp)) | (r[0] > r2_vv * (1.0 + eps_bp))
        in_lo = (r[0] > r0s_vv * (1.0 + eps_bp)) & (r[1] < r0l_vv * (1.0 - eps_bp))
        out_lo = (r[1] < r0s_vv * (1.0 - eps_bp)) | (r[0] > r0l_vv * (1.0 + eps_bp))
        dql = np.where(in_hi, kq_hi_vv * (1.0 - 16 * EPS64), np.where(in_lo, kq_lo_vv * (1.0 - 16 * EPS64), 0.0))
        dqh = np.maximum(np.where(out_hi, 0.0, kq_hi_vv * (1.0 + 16 * EPS64)),
                         np.where(out_lo, 0.0, kq_lo_vv * (1.0 + 16 * EPS64)))
        P = (-E_vv * fh_v - 2 * EPS64 * E_vv, -E_vv * fl_v + 2 * EPS64 * E_vv)
        z0 = (np.zeros(55), np.zeros(55))
        return current_and_jac_from_PQ(x_iv, P, (ql, qh), z0, (dql, dqh), (np.full(55, -E_vv), np.full(55, -E_vv)), z0)

    viol_vv_h = 0
    viol_vv_g = 0
    viol_vv_g50 = 0
    for b_idx in range(30):
        # Straddle both upper (234.6/248.4 V) and lower (211.6/225.4 V) kinks across the 30 boxes
        if b_idx < 20:
            ul = rng.uniform(0.95, 1.02, size=55); uh = ul + rng.uniform(0.02, 0.06, size=55)
        else:
            ul = rng.uniform(0.86, 0.93, size=55); uh = ul + rng.uniform(0.01, 0.04, size=55)
        wl = rng.uniform(-0.03, 0.00, size=55); wh = wl + rng.uniform(0.01, 0.04, size=55)
        xl, xh = np.empty(110), np.empty(110)
        xl[0::2], xh[0::2] = ul, uh; xl[1::2], xh[1::2] = wl, wh
        fl = rng.uniform(0.0, 0.4, size=55); fh = rng.uniform(0.6, 1.0, size=55)
        j0b = tuple(rng.uniform(-0.2, 0.2, size=55) for _ in range(4))
        # Evaluate 4x2 gap-free Lebourg MVT enclosure
        u_edges = [ul] + [ul + (uh - ul) * (k / 4) for k in range(1, 4)] + [uh]
        w_edges = [wl] + [wl + (wh - wl) * (k / 2) for k in range(1, 2)] + [wh]
        hl_r = np.full(55, np.inf); hh_r = np.full(55, -np.inf)
        hl_i = np.full(55, np.inf); hh_i = np.full(55, -np.inf)
        jl = [np.full(55, np.inf) for _ in range(4)]; jh = [np.full(55, -np.inf) for _ in range(4)]
        dl_r = np.full(55, np.inf); dh_r = np.full(55, -np.inf)
        dl_i = np.full(55, np.inf); dh_i = np.full(55, -np.inf)
        j00, j01, j10, j11 = j0b
        for iu in range(4):
            u0, u1 = u_edges[iu], u_edges[iu + 1]
            for iw in range(2):
                w0, w1 = w_edges[iw], w_edges[iw + 1]
                xsl, xsh = np.empty(110), np.empty(110)
                xsl[0::2], xsh[0::2] = u0, u1; xsl[1::2], xsh[1::2] = w0, w1
                xmc = 0.5 * (xsl + xsh)
                du = iv_sub((u0, u1), (xmc[0::2], xmc[0::2]))
                dw = iv_sub((w0, w1), (xmc[1::2], xmc[1::2]))
                um, wm = (xmc[0::2], xmc[0::2]), (xmc[1::2], xmc[1::2])
                j0xm_r = iv_add(iv_mul((j00, j00), um), iv_mul((j01, j01), wm))
                j0xm_i = iv_add(iv_mul((j10, j10), um), iv_mul((j11, j11), wm))
                for fv in (fl, fh):
                    Imc, _, _ = eval_vv_unit((xmc, xmc), fv, fv)
                    _, Jtc, dftc = eval_vv_unit((xsl, xsh), fv, fv)
                    d11, d12, d21, d22 = Jtc
                    for k, (a_j, b_j) in enumerate(Jtc):
                        jl[k] = np.minimum(jl[k], a_j); jh[k] = np.maximum(jh[k], b_j)
                    dl_r = np.minimum(dl_r, dftc[0][0]); dh_r = np.maximum(dh_r, dftc[0][1])
                    dl_i = np.minimum(dl_i, dftc[1][0]); dh_i = np.maximum(dh_i, dftc[1][1])
                    hr = iv_add(iv_sub((Imc[0][0::2], Imc[1][0::2]), j0xm_r),
                                iv_add(iv_mul(iv_sub(d11, (j00, j00)), du), iv_mul(iv_sub(d12, (j01, j01)), dw)))
                    hi = iv_add(iv_sub((Imc[0][1::2], Imc[1][1::2]), j0xm_i),
                                iv_add(iv_mul(iv_sub(d21, (j10, j10)), du), iv_mul(iv_sub(d22, (j11, j11)), dw)))
                    hl_r = np.minimum(hl_r, hr[0]); hh_r = np.maximum(hh_r, hr[1])
                    hl_i = np.minimum(hl_i, hi[0]); hh_i = np.maximum(hh_i, hi[1])
        # Check 4 random interior/kink points per box at 50 digits
        for _ in range(4):
            us = ul + rng.uniform(0.0, 1.0, size=55) * (uh - ul)
            ws = wl + rng.uniform(0.0, 1.0, size=55) * (wh - wl)
            fs = fl + rng.uniform(0.0, 1.0, size=55) * (fh - fl)
            for j in range(55):
                u_m = mp.mpf(float(us[j])); w_m = mp.mpf(float(ws[j]))
                f_m = mp.mpf(float(fs[j]))
                r2 = u_m * u_m + w_m * w_m; r = mp.sqrt(r2)
                vsrc_ex = mp.mpf(416) / mp.sqrt(3)
                r1m, r2m = mp.mpf("234.6") / vsrc_ex, mp.mpf("248.4") / vsrc_ex
                r0lm, r0sm = mp.mpf("225.4") / vsrc_ex, mp.mpf("211.6") / vsrc_ex
                Qm = mp.mpf("0.44") * (mp.mpf("2002.2") / mp.mpf("0.9"))
                if r > r1m:
                    q_m = Qm * min(mp.mpf(1), (r - r1m) / (r2m - r1m))
                elif r < r0lm:
                    q_m = -Qm * min(mp.mpf(1), (r0lm - r) / (r0lm - r0sm))
                else:
                    q_m = mp.mpf(0)
                p_m = -mp.mpf("2002.2") * f_m
                ir = (p_m * u_m + q_m * w_m) / r2; ii = (p_m * w_m - q_m * u_m) / r2
                hr = ir - mp.mpf(float(j00[j])) * u_m - mp.mpf(float(j01[j])) * w_m
                hi = ii - mp.mpf(float(j10[j])) * u_m - mp.mpf(float(j11[j])) * w_m
                if (hr < mp.mpf(float(hl_r[j])) or hr > mp.mpf(float(hh_r[j]))
                        or hi < mp.mpf(float(hl_i[j])) or hi > mp.mpf(float(hh_i[j]))):
                    viol_vv_h += 1
        # Audit fused Go formula on 906A (2x55 matrix) on first 10 boxes!
        if b_idx < 10:
            J_iv = block_diag_J(*tuple((jl[k], jh[k]) for k in range(4)))
            dI_df_iv = df_mat((dl_r, dh_r), (dl_i, dh_i))
            Gl, Gh, th_v = verifylss_fused(M_bus_vv, J_iv, dI_df_iv)
            eu_case.require(th_v < 1.0, "Volt-VAR audit box did not contract")
            I110 = np.eye(110)
            J_mid = 0.5 * (J_iv[0] + J_iv[1])
            A_mid_iv = iv_add((I110, I110), iv_matmul_exact_left(M_bus_vv, (J_mid, J_mid)))
            C_g = np.linalg.inv(0.5 * (A_mid_iv[0] + A_mid_iv[1]))
            CM_g = iv_matmul_exact_left(C_g, (M_bus_vv, M_bus_vv))
            E_g = iv_sub((I110, I110), iv_matmul_exact_left(C_g, A_mid_iv))
            dJ = iv_sub(J_iv, (J_mid, J_mid))
            Mo = M_all_vv[[2 * 2715, 2 * 2715 + 1]]
            MJm_iv = iv_matmul_exact_left(Mo, (J_mid, J_mid))
            M_eff_g = iv_sub((Mo, Mo), iv_matmul(MJm_iv, CM_g))
            Go = iv_sub(iv_matmul((-M_eff_g[1], -M_eff_g[0]), iv_add(dI_df_iv, iv_matmul(dJ, (Gl, Gh)))),
                        iv_matmul(iv_matmul(MJm_iv, E_g), (Gl, Gh)))
            # Sample 3 random Clarke realizations (J in J_iv, D in dI_df_iv): float64 + true 50-digit check on box 0
            for s_idx in range(3):
                Js = J_iv[0] + rng.uniform(0.0, 1.0, size=(110, 110)) * (J_iv[1] - J_iv[0])
                Ds = dI_df_iv[0] + rng.uniform(0.0, 1.0, size=(110, 55)) * (dI_df_iv[1] - dI_df_iv[0])
                Gs = np.linalg.solve(I110 + M_bus_vv @ Js, -M_bus_vv @ Ds)
                Gos = -Mo @ (Ds + Js @ Gs)
                viol_vv_g += int(np.sum((Gos < Go[0]) | (Gos > Go[1])))
                if b_idx == 0 and s_idx == 0:
                    Mb_m = mp.matrix([[mp.mpf(float(M_bus_vv[r, c])) for c in range(110)] for r in range(110)])
                    Mo_m = mp.matrix([[mp.mpf(float(Mo[r, c])) for c in range(110)] for r in range(2)])
                    Js_m = mp.matrix([[mp.mpf(float(Js[r, c])) for c in range(110)] for r in range(110)])
                    Am_m = mp.eye(110) + Mb_m * Js_m
                    for col in (0, 17, 54):
                        dc = mp.matrix([mp.mpf(float(Ds[r, col])) for r in range(110)])
                        gc = mp.lu_solve(Am_m, -(Mb_m * dc))
                        goc = -(Mo_m * (dc + Js_m * gc))
                        for rr in range(2):
                            if goc[rr] < mp.mpf(float(Go[0][rr, col])) or goc[rr] > mp.mpf(float(Go[1][rr, col])):
                                viol_vv_g50 += 1
    eu_case.require(viol_vv_h == 0 and viol_vv_g == 0 and viol_vv_g50 == 0,
                    f"Volt-VAR audit violations: h={viol_vv_h}, g64={viol_vv_g}, g50={viol_vv_g50}")

    # 1G. Audit iv_mul_right_block2 & dual_weighted_slab_centered at 50 digits
    viol_blk = 0
    for _ in range(20):
        Mt = rng.standard_normal((10, 10))
        jb = tuple(rng.standard_normal(5) for _ in range(4))
        bl, bh = iv_mul_right_block2(Mt, jb)
        Jm = mp.zeros(10, 10)
        for k in range(5):
            Jm[2 * k, 2 * k] = mp.mpf(float(jb[0][k]))
            Jm[2 * k, 2 * k + 1] = mp.mpf(float(jb[1][k]))
            Jm[2 * k + 1, 2 * k] = mp.mpf(float(jb[2][k]))
            Jm[2 * k + 1, 2 * k + 1] = mp.mpf(float(jb[3][k]))
        Mm = mp.matrix([[mp.mpf(float(Mt[r, c])) for c in range(10)] for r in range(10)])
        Pm = Mm * Jm
        for r in range(10):
            for c in range(10):
                if Pm[r, c] < mp.mpf(float(bl[r, c])) or Pm[r, c] > mp.mpf(float(bh[r, c])):
                    viol_blk += 1
    eu_case.require(viol_blk == 0, f"iv_mul_right_block2 violations: {viol_blk}")

    idx_ph_a = [np.flatnonzero(g_a.ph == p) for p in (0, 1, 2)]
    w_ph_a = []
    for p in range(3):
        wt = rng.uniform(0.2, 2.0, size=len(idx_ph_a[p]))
        wt = wt / (float(np.sum(wt)) * (1.0 + 1e-12))
        eu_case.require(sum(F(float(x)) for x in wt) <= 1, "test weights sum > 1")
        w_ph_a.append(wt)
    viol_slab = 0
    for t_idx_s in range(60):
        A_mid = rng.standard_normal((8, 55))
        A_rad = rng.uniform(0.0, 0.35, size=(8, 55))
        A_lo_s, A_hi_s = A_mid - A_rad, A_mid + A_rad
        wb_s = []
        fm_s = np.zeros(55)
        for p in range(3):
            if t_idx_s < 10 and p == 0:
                wl_s, wh_s = 0.0, 0.0
            elif t_idx_s < 20 and p == 1:
                wl_s, wh_s = 0.0, 1.0
            else:
                a_s = float(rng.uniform(0.0, 0.85))
                b_s = float(min(1.0, a_s + rng.uniform(0.05, 0.45)))
                wl_s, wh_s = a_s, b_s
            wb_s.append((wl_s, wh_s))
            fm_s[idx_ph_a[p]] = 0.5 * (wl_s + wh_s)
        lo_s, hi_s = dual_weighted_slab_centered(A_lo_s, A_hi_s, fm_s, wb_s, idx_ph_a, w_ph_a)
        for _ in range(4):
            # Construct a strictly feasible f in [0, 1]^55 with Wl_p <= w_p @ f_p <= Wh_p
            f_s = np.zeros(55)
            for p in range(3):
                idx = idx_ph_a[p]; wp = w_ph_a[p]
                wl_s, wh_s = wb_s[p]
                wsum = float(np.sum(wp))
                tgt = float(rng.uniform(wl_s, min(wh_s, wsum)))
                perm = rng.permutation(len(idx))
                fv = np.zeros(len(idx))
                rem = tgt
                for k_i in perm:
                    take = min(1.0, rem / float(wp[k_i]))
                    fv[k_i] = take
                    rem -= take * float(wp[k_i])
                    if rem <= 1e-15:
                        break
                f_s[idx] = fv
            Cs = A_lo_s + rng.uniform(0.0, 1.0, size=(8, 55)) * (A_hi_s - A_lo_s)
            for row in range(8):
                val = mp.fsum(
                    mp.mpf(float(Cs[row, j])) * (mp.mpf(float(f_s[j])) - mp.mpf(float(fm_s[j])))
                    for j in range(55)
                )
                if val < mp.mpf(float(lo_s[row])) or val > mp.mpf(float(hi_s[row])):
                    viol_slab += 1
    eu_case.require(viol_slab == 0, f"dual_weighted_slab_centered violations: {viol_slab}")

    print(f"  eu_screen.reciprocal_r (rad=0.33): 5,000 boxes (25,000+ 50-digit checks incl. w=0) -> 0 violations")
    print(f"  eu_screen.derivatives_r (Bokhari const-P): 20 random points (2,989,800 analytic Jacobian entries) -> 0 violations")
    print(f"  verifylss & verifylss_fused: 200 systems (18,000 50-digit entries) -> 0 violations")
    print(f"  eval_subdiv_all (OCHRE 102 ZIP): 50 random boxes (11,000 50-digit h_j/I1 checks) -> 0 violations")
    print(f"  Volt-VAR Lebourg MVT & fused Go (upper+lower kinks): 30 boxes (6,600 50-digit h_j + 3,300 float64 & 6 50-digit Go entries) -> 0 violations")
    print(f"  iv_mul_right_block2 & dual_weighted_slab_centered: 2,000 + 1,920 50-digit checks -> 0 violations ({time.time() - t0:.2f}s)")


# =============================================================================
# PART 2: CONTINUOUS [0,1]^55 CERTIFICATES FOR ALL 5 MEASURED ZIP 0.95-1.10 PU CASES
# =============================================================================

def mp_verify_zip(fd, g0, zp, zq, t_vec, lam_str, f_vec):
    """40-digit fixed-point verification of measured residential ZIP load flow at lam_str."""
    mp.mp.dps = 40
    Z = fd["Z"]
    u3 = [mp.mpc(1), mp.expjpi(mp.mpf(-2) / 3), mp.expjpi(mp.mpf(2) / 3)]
    v_base = mp.mpf(416) / mp.sqrt(3)
    v_src = mp.mpf("1.05") * v_base
    v0 = [v_src * u3[r % 3] for r in range(2718)]
    lam = mp.mpf(lam_str)
    p0 = [lam * mp.mpf(repr(float(g0.p[j]))) * mp.mpf(repr(float(f_vec[j]))) for j in range(55)]
    q0 = [p0[j] * mp.mpf(repr(float(t_vec[j]))) for j in range(55)]
    zpb = [[mp.mpf(repr(float(zp[j, k]))) for k in range(3)] for j in range(55)]
    zqb = [[mp.mpf(repr(float(zq[j, k]))) for k in range(3)] for j in range(55)]
    zmat = [[mp.mpc(Z[g0.bus[i], k].real, Z[g0.bus[i], k].imag) for k in range(55)] for i in range(55)]

    v = [v0[g0.bus[j]] for j in range(55)]
    for _ in range(300):
        cur = []
        for j in range(55):
            m = abs(v[j]) / v_base
            fp = zpb[j][0] * m * m + zpb[j][1] * m + zpb[j][2]
            fq = zqb[j][0] * m * m + zqb[j][1] * m + zqb[j][2]
            cur.append(mp.conj((p0[j] * fp + 1j * q0[j] * fq) / v[j]))
        nv = [v0[g0.bus[i]] - sum(zmat[i][k] * cur[k] for k in range(55)) for i in range(55)]
        if max(abs(nv[i] - v[i]) for i in range(55)) < mp.mpf("1e-36"):
            v = nv
            break
        v = [mp.mpf("0.5") * (v[i] + nv[i]) for i in range(55)]
    cur = []
    for j in range(55):
        m = abs(v[j]) / v_base
        fp = zpb[j][0] * m * m + zpb[j][1] * m + zpb[j][2]
        fq = zqb[j][0] * m * m + zqb[j][1] * m + zqb[j][2]
        cur.append(mp.conj((p0[j] * fp + 1j * q0[j] * fq) / v[j]))
    resid = max(abs(v0[g0.bus[i]] - sum(zmat[i][k] * cur[k] for k in range(55)) - v[i]) for i in range(55))
    v_all = [abs(v0[r] - sum(mp.mpc(Z[r, k].real, Z[r, k].imag) * cur[k] for k in range(55))) / v_base for r in range(2718)]
    return min(v_all), max(v_all), resid


def run_zip_certificates(fd, g0, het_all):
    print("\n=== 2. Continuous [0,1]^55 Certificates for All 10 Measured Residential ZIP Cases (0.95 & 0.90 pu) ===")
    u3 = np.array([1.0, np.exp(-2j * np.pi / 3), np.exp(2j * np.pi / 3)])
    v_src = 1.05 * 416.0 / math.sqrt(3)
    c0 = 1.05
    rot_all = np.conj(u3[np.arange(2718) % 3])[:, None] * u3[g0.ph][None, :] / (v_src ** 2)
    M_all_c = fd["Z"] * rot_all
    M_bus_c = M_all_c[g0.bus]
    M_all_r, M_bus_r = build_real_mat(M_all_c), build_real_mat(M_bus_c)
    one_bus = np.zeros(110); one_bus[0::2] = 1.0
    one_all = np.zeros(5436); one_all[0::2] = 1.0
    I110 = np.eye(110)

    zip_cases = [x for x in het_all if "(ZIP)" in x[0] or "Hajagos" in x[0]]
    proved = 0
    for lo_pu in (0.95, 0.90):
        for name, zp, zq, t_vec in zip_cases:
            t0 = time.time()
            g = eu_measured.MeasuredGrid(fd, zp, zq, base_t=t_vec)
            lam_s, pats = eu_screen.refine_screen(g, lo_pu)
            lam_ok = math.floor(lam_s * 10000 - 2) / 10000.0
            lam_fail = math.ceil(lam_s * 10000 + 2) / 10000.0
            p0 = lam_ok * g0.p
            q0 = p0 * t_vec

            def solve_mid(fl, fh):
                fm = 0.5 * (fl + fh)
                x = np.ones(55, complex)
                for _ in range(140):
                    m = c0 * np.abs(x)
                    fp = zp[:, 0] * m ** 2 + zp[:, 1] * m + zp[:, 2]
                    fq = zq[:, 0] * m ** 2 + zq[:, 1] * m + zq[:, 2]
                    nx = 1.0 - M_bus_c @ np.conj((p0 * fm * fp + 1j * q0 * fm * fq) / x)
                    if np.max(np.abs(nx - x)) < 1e-13:
                        return nx
                    x = 0.5 * (x + nx)
                return x

            box_cache, pt_cache = {}, {}

            def eval_face(fl, fh):
                key = (tuple(fl.tolist()), tuple(fh.tolist()))
                if key in box_cache:
                    return box_cache[key]
                pk = precond_picard_box(fl, fh, solve_mid(fl, fh), M_bus_r, one_bus, p0, q0, zp, zq, c0)
                eu_case.require(pk is not None, f"preconditioned Picard failed on {name} ({lo_pu})")
                X, h_iv, I1_t, J_iv, J0_mat, C1_iv, CM_iv, E_iv, th_T = pk
                eu_case.require(th_T < 1.0, f"preconditioned Picard did not contract on {name} ({lo_pu}): th_T={th_T}")
                dI_df_iv = df_mat(*I1_t)
                Gl, Gh, th_lss = verifylss_fused(M_bus_r, J_iv, dI_df_iv)
                eu_case.require(th_lss < 1.0, f"verifylss_fused failed on {name} ({lo_pu}): th={th_lss}")
                MJ0_iv = iv_matmul_exact_left(M_all_r, (J0_mat, J0_mat))
                M_eff = iv_sub((M_all_r, M_all_r), iv_matmul(MJ0_iv, CM_iv))
                Xo = iv_sub(
                    iv_sub((one_all, one_all), iv_matmul(MJ0_iv, C1_iv)),
                    iv_add(iv_matmul(M_eff, h_iv), iv_matmul(iv_matmul(MJ0_iv, E_iv), X)),
                )
                dI = iv_add(dI_df_iv, iv_matmul(J_iv, (Gl, Gh)))
                Go = iv_matmul_exact_left(-M_all_r, dI)
                uo, wo = (Xo[0][0::2], Xo[1][0::2]), (Xo[0][1::2], Xo[1][1::2])
                vm = iv_sqrt_pos(iv_add(iv_sq(uo), iv_sq(wo)))
                vlo, vhi = vm[0] * c0 * (1 - 2 * EPS64), vm[1] * c0 * (1 + 2 * EPS64)
                dx2 = iv_add(
                    iv_mul((uo[0][:, None], uo[1][:, None]), (Go[0][0::2, :], Go[1][0::2, :])),
                    iv_mul((wo[0][:, None], wo[1][:, None]), (Go[0][1::2, :], Go[1][1::2, :])),
                )
                res = (vlo, vhi, 2.0 * dx2[0], 2.0 * dx2[1], max(th_T, th_lss), X)
                box_cache[key] = res
                return res

            fl0, fh0 = np.zeros(55), np.ones(55)
            vlo0, vhi0, _, _, th_root, X_root = eval_face(fl0, fh0)
            eu_case.require(
                bool(np.all(X_root[0] < one_bus) and np.all(one_bus < X_root[1])),
                f"no-load x=1 not strictly inside X_root on {name} ({lo_pu})",
            )

            def cert_pt(anc):
                key = tuple(anc.tolist())
                if key in pt_cache:
                    return pt_cache[key]
                x = solve_mid(anc, anc)
                xr = np.empty(110); xr[0::2], xr[1::2] = x.real, x.imag
                I1_0, _, _ = eval_zip_unit((xr, xr), p0, q0, zp, zq, c0)
                I0_lo, I0_hi = np.empty(110), np.empty(110)
                I0_lo[0::2], I0_hi[0::2] = iv_mul((anc, anc), (I1_0[0][0::2], I1_0[1][0::2]))
                I0_lo[1::2], I0_hi[1::2] = iv_mul((anc, anc), (I1_0[0][1::2], I1_0[1][1::2]))
                F0 = iv_add((xr, xr), iv_sub(iv_matmul_exact_left(M_bus_r, (I0_lo, I0_hi)), (one_bus, one_bus)))
                _, J1t, _ = eval_zip_unit((xr - 1e-6, xr + 1e-6), p0, q0, zp, zq, c0)
                J_iv = block_diag_J(*(iv_mul((anc, anc), Jc) for Jc in J1t))
                A = iv_add((I110, I110), iv_matmul_exact_left(M_bus_r, J_iv))
                dxl, dxh, th = verifylss(A, (-F0[1][:, None], -F0[0][:, None]))
                eu_case.require(th < 0.5, f"point cert contraction failed: th={th}")
                rad = float(np.max(np.maximum(np.abs(dxl), np.abs(dxh))))
                eu_case.require(rad < 1e-6, f"point cert radius too large: rad={rad}")
                x_anc_lo, x_anc_hi = iv_add((xr, xr), (np.full(110, -rad), np.full(110, rad)))
                eu_case.require(
                    bool(np.all(x_anc_lo >= X_root[0]) and np.all(x_anc_hi <= X_root[1])),
                    f"anchor box outside X_root on {name} ({lo_pu})",
                )
                I1_c, _, _ = eval_zip_unit((x_anc_lo, x_anc_hi), p0, q0, zp, zq, c0)
                Ic_lo, Ic_hi = np.empty(110), np.empty(110)
                Ic_lo[0::2], Ic_hi[0::2] = iv_mul((anc, anc), (I1_c[0][0::2], I1_c[1][0::2]))
                Ic_lo[1::2], Ic_hi[1::2] = iv_mul((anc, anc), (I1_c[0][1::2], I1_c[1][1::2]))
                Xa = iv_sub((one_all, one_all), iv_matmul_exact_left(M_all_r, (Ic_lo, Ic_hi)))
                ua, wa = (Xa[0][0::2], Xa[1][0::2]), (Xa[0][1::2], Xa[1][1::2])
                v2a = iv_add(iv_sq(ua), iv_sq(wa))
                pt_cache[key] = v2a
                return v2a

            def cert_row(i, up, fl, fh, depth=0):
                flc, fhc = fl.copy(), fh.copy()
                for _ in range(10):
                    vlo, vhi, dl, dh, _, X_sub = eval_face(flc, fhc)
                    eu_case.require(
                        bool(np.all(X_sub[0] >= X_root[0]) and np.all(X_sub[1] <= X_root[1])),
                        f"sub-face not contained in X_root on {name} ({lo_pu})",
                    )
                    if (up and vhi[i] <= 1.10) or ((not up) and vlo[i] >= lo_pu):
                        return True, (float(vhi[i]) if up else float(vlo[i]))
                    dli, dhi = dl[i], dh[i]
                    fm = flc < fhc
                    th_m = (fm & (dli > 0)) if up else (fm & (dhi < 0))
                    tl_m = (fm & (dhi < 0)) if up else (fm & (dli > 0))
                    if np.any(th_m) or np.any(tl_m):
                        flc = np.where(th_m, fhc, flc)
                        fhc = np.where(tl_m, flc, fhc)
                    else:
                        break
                vlo, vhi, dl, dh, _, X_sub = eval_face(flc, fhc)
                # Strict sub-face containment in X_root guarantees uniqueness links X_sub to the physical branch!
                eu_case.require(
                    bool(np.all(X_sub[0] >= X_root[0]) and np.all(X_sub[1] <= X_root[1])),
                    f"sub-face not contained in X_root on {name} ({lo_pu})",
                )
                if (up and vhi[i] <= 1.10) or ((not up) and vlo[i] >= lo_pu):
                    return True, (float(vhi[i]) if up else float(vlo[i]))
                dli, dhi = dl[i], dh[i]
                free = np.flatnonzero(flc < fhc)
                anc = flc.copy()
                adv_iv = (np.array([0.0]), np.array([0.0]))
                for j in free:
                    sp_iv = iv_sub((np.array([fhc[j]]), np.array([fhc[j]])), (np.array([flc[j]]), np.array([flc[j]])))
                    uh = (dli[j] + dhi[j] > 0) if up else (dli[j] + dhi[j] < 0)
                    if uh:
                        anc[j] = fhc[j]
                        sl = max(0.0, -float(dli[j])) if up else max(0.0, float(dhi[j]))
                    else:
                        anc[j] = flc[j]
                        sl = max(0.0, float(dhi[j])) if up else max(0.0, -float(dli[j]))
                    if sl > 0.0:
                        adv_iv = iv_add(adv_iv, iv_mul((np.array([sl]), np.array([sl])), sp_iv))
                v2l, v2h = cert_pt(anc)
                adv_hi = float(adv_iv[1][0])
                if up:
                    v2_hi = iv_add((np.array([v2h[i]]), np.array([v2h[i]])), (np.array([0.0]), np.array([adv_hi])))[1]
                    bd = float(iv_sqrt_pos((v2_hi, v2_hi))[1][0]) * c0 * (1.0 + 2.0 * EPS64)
                else:
                    v2_lo = iv_sub((np.array([v2l[i]]), np.array([v2l[i]])), (np.array([0.0]), np.array([adv_hi])))[0]
                    bd = 0.0 if float(v2_lo[0]) <= 0.0 else float(iv_sqrt_pos((v2_lo, v2_lo))[0][0]) * c0 * (1.0 - 2.0 * EPS64)
                if (up and bd <= 1.10) or ((not up) and bd >= lo_pu):
                    return True, bd
                if len(free) == 0 or depth >= 4:
                    return False, bd
                js = max(free, key=lambda j: (
                    (max(0.0, -float(dli[j])) if up else max(0.0, float(dhi[j])))
                    if ((dli[j] + dhi[j] > 0) if up else (dli[j] + dhi[j] < 0))
                    else (max(0.0, float(dhi[j])) if up else max(0.0, -float(dli[j])))
                ) * (fhc[j] - flc[j]))
                mid = 0.5 * (flc[js] + fhc[js])
                fhL = fhc.copy(); fhL[js] = mid
                flR = flc.copy(); flR[js] = mid
                okL, bL = cert_row(i, up, flc, fhL, depth + 1)
                if not okL:
                    return False, bL
                okR, bR = cert_row(i, up, flR, fhc, depth + 1)
                return (okL and okR), (max(bL, bR) if up else min(bL, bR))

            unres = 0
            safe_lo = vlo0 >= lo_pu
            safe_hi = vhi0 <= 1.10
            cert_lo = float(vlo0[safe_lo].min()) if np.any(safe_lo) else 2.0
            cert_hi = float(vhi0[safe_hi].max()) if np.any(safe_hi) else 0.0
            need = [(i, False) for i in np.flatnonzero(~safe_lo)] + [(i, True) for i in np.flatnonzero(~safe_hi)]
            for i, up in need:
                ok, bd = cert_row(i, up, fl0, fh0)
                if up:
                    cert_hi = max(cert_hi, bd)
                else:
                    cert_lo = min(cert_lo, bd)
                if not ok:
                    unres += 1
            eu_case.require(unres == 0, f"{name} ({lo_pu}) failed continuous cert with {unres} unresolved rows")

            worst_pat = min(pats, key=lambda f: min(g.solve(lam_fail, f).min() - lo_pu, 1.10 - g.solve(lam_fail, f).max()))
            w_lo, w_hi, w_res = mp_verify_zip(fd, g0, zp, zq, t_vec, f"{lam_fail:.4f}", worst_pat)
            eu_case.require((w_lo < mp.mpf(str(lo_pu)) or w_hi > mp.mpf("1.10")) and w_res < mp.mpf("1e-36"),
                            f"40-digit fail witness failed on {name} ({lo_pu})")
            proved += 1
            print(
                f"  [PROVED] {name:28s} {lo_pu:.2f} | [{lam_ok:.4f}, {lam_fail:.4f}] | th0={th_root:.3f} | "
                f"faces={len(box_cache):2d} pts={len(pt_cache):2d} | cert=[{_fmt_out_lo(cert_lo)}, {_fmt_out_hi(cert_hi)}] | "
                f"40d fail=[{mp.nstr(w_lo, 8)}, {mp.nstr(w_hi, 8)}] (res={mp.nstr(w_res, 2)}) ({time.time() - t0:.2f}s)"
            )
    eu_case.require(proved == 10, f"expected 10/10 ZIP certificates, got {proved}")


# =============================================================================
# PART 3: GLOBAL [0,1]^55 CLARKE-KRAWCZYK CERTIFICATE FOR AUTONOMOUS VOLT-VAR
# =============================================================================

def mp_verify_volt_var(fd, g0, v_src_str, E_w_str, f_vec):
    """40-digit fixed-point verification of autonomous EN 50549 / IEEE 1547 Cat B Volt-VAR."""
    mp.mp.dps = 40
    Z = fd["Z"]
    u3 = [mp.mpc(1), mp.expjpi(mp.mpf(-2) / 3), mp.expjpi(mp.mpf(2) / 3)]
    v_src = mp.mpf(v_src_str)
    v0 = [v_src * u3[r % 3] for r in range(2718)]
    E_w = mp.mpf(E_w_str)
    Q_max = mp.mpf("0.44") * (E_w / mp.mpf("0.9"))
    v1, v2 = mp.mpf("234.6"), mp.mpf("248.4")
    v0_lo, v0_sat = mp.mpf("225.4"), mp.mpf("211.6")
    zmat = [[mp.mpc(Z[g0.bus[i], k].real, Z[g0.bus[i], k].imag) for k in range(55)] for i in range(55)]
    p_vec = [-E_w * mp.mpf(repr(float(f_vec[j]))) for j in range(55)]

    v = [v0[g0.bus[j]] for j in range(55)]
    for _ in range(300):
        cur = []
        for j in range(55):
            vm = abs(v[j])
            if vm > v1:
                qv = Q_max * min(mp.mpf(1), (vm - v1) / (v2 - v1))
            elif vm < v0_lo:
                qv = -Q_max * min(mp.mpf(1), (v0_lo - vm) / (v0_lo - v0_sat))
            else:
                qv = mp.mpf(0)
            cur.append(mp.conj((p_vec[j] + 1j * qv) / v[j]))
        nv = [v0[g0.bus[i]] - sum(zmat[i][k] * cur[k] for k in range(55)) for i in range(55)]
        if max(abs(nv[i] - v[i]) for i in range(55)) < mp.mpf("1e-36"):
            v = nv
            break
        v = [mp.mpf("0.5") * (v[i] + nv[i]) for i in range(55)]
    cur = []
    for j in range(55):
        vm = abs(v[j])
        if vm > v1:
            qv = Q_max * min(mp.mpf(1), (vm - v1) / (v2 - v1))
        elif vm < v0_lo:
            qv = -Q_max * min(mp.mpf(1), (v0_lo - vm) / (v0_lo - v0_sat))
        else:
            qv = mp.mpf(0)
        cur.append(mp.conj((p_vec[j] + 1j * qv) / v[j]))
    resid = max(abs(v0[g0.bus[i]] - sum(zmat[i][k] * cur[k] for k in range(55)) - v[i]) for i in range(55))
    v_all = [abs(v0[r] - sum(mp.mpc(Z[r, k].real, Z[r, k].imag) * cur[k] for k in range(55))) for r in range(2718)]
    return min(v_all), max(v_all), v_all[2715], resid


def run_volt_var_analysis(fd, g0):
    print("\n=== 3. EN 50160 (240.18 V & 235.75 V) Autonomous Volt-VAR: Global [0,1]^55 Certificates ===")
    t0 = time.time()
    u3 = np.array([1.0, np.exp(-2j * np.pi / 3), np.exp(2j * np.pi / 3)])
    ph_bus = g0.ph
    v_src = 416.0 / math.sqrt(3)
    v_src_mp = mp.nstr(mp.mpf(416) / mp.sqrt(3), 42)
    rot_all = np.conj(u3[np.arange(2718) % 3])[:, None] * u3[ph_bus][None, :] / (v_src ** 2)
    M_all_c = fd["Z"] * rot_all
    M_bus_c = M_all_c[g0.bus]
    M_all_r, M_bus_r = build_real_mat(M_all_c), build_real_mat(M_bus_c)
    one_bus = np.zeros(110); one_bus[0::2] = 1.0
    one_all = np.zeros(5436); one_all[0::2] = 1.0
    I110 = np.eye(110)
    r1, r2_vv, r0_lo, r0_sat = 234.6 / v_src, 248.4 / v_src, 225.4 / v_src, 211.6 / v_src

    def build_vv_certifier(E_w):
        Q_max = 0.44 * (E_w / 0.9)
        kq_hi = Q_max / (r2_vv - r1)
        kq_lo = Q_max / (r0_lo - r0_sat)
        eps_bp = 8.0 * EPS64

        def eval_vv(x_iv, fl, fh):
            u, w = (x_iv[0][0::2], x_iv[1][0::2]), (x_iv[0][1::2], x_iv[1][1::2])
            r = iv_sqrt_pos(iv_add(iv_sq(u), iv_sq(w)))
            def q_of_r(rv):
                return np.where(rv > r1, Q_max * np.minimum(1.0, (rv - r1) / (r2_vv - r1)),
                                np.where(rv < r0_lo, -Q_max * np.minimum(1.0, (r0_lo - rv) / (r0_lo - r0_sat)), 0.0))
            ql = q_of_r(r[0]) - 16 * EPS64 * Q_max
            qh = q_of_r(r[1]) + 16 * EPS64 * Q_max
            in_hi = (r[0] > r1 * (1.0 + eps_bp)) & (r[1] < r2_vv * (1.0 - eps_bp))
            out_hi = (r[1] < r1 * (1.0 - eps_bp)) | (r[0] > r2_vv * (1.0 + eps_bp))
            in_lo = (r[0] > r0_sat * (1.0 + eps_bp)) & (r[1] < r0_lo * (1.0 - eps_bp))
            out_lo = (r[1] < r0_sat * (1.0 - eps_bp)) | (r[0] > r0_lo * (1.0 + eps_bp))
            dql = np.where(in_hi, kq_hi * (1.0 - 16 * EPS64), np.where(in_lo, kq_lo * (1.0 - 16 * EPS64), 0.0))
            dqh = np.maximum(np.where(out_hi, 0.0, kq_hi * (1.0 + 16 * EPS64)),
                             np.where(out_lo, 0.0, kq_lo * (1.0 + 16 * EPS64)))
            P = (-E_w * fh - 2 * EPS64 * E_w, -E_w * fl + 2 * EPS64 * E_w)
            z0 = (np.zeros(55), np.zeros(55))
            dPdf = (np.full(55, -E_w), np.full(55, -E_w))
            return current_and_jac_from_PQ(x_iv, P, (ql, qh), z0, (dql, dqh), dPdf, z0)

        def solve_vv_mid(fl, fh):
            fm = 0.5 * (fl + fh)
            x = np.ones(55, complex)
            for _ in range(140):
                rv = np.abs(x)
                qv = np.where(rv > r1, Q_max * np.minimum(1.0, (rv - r1) / (r2_vv - r1)),
                              np.where(rv < r0_lo, -Q_max * np.minimum(1.0, (r0_lo - rv) / (r0_lo - r0_sat)), 0.0))
                nx = 1.0 - M_bus_c @ np.conj((-E_w * fm + 1j * qv) / x)
                if np.max(np.abs(nx - x)) < 1e-13:
                    return nx
                x = 0.5 * (x + nx)
            return x

        box_cache = {}

        def eval_vv_face(fl, fh):
            key = (tuple(fl.tolist()), tuple(fh.tolist()))
            if key in box_cache:
                return box_cache[key]
            fm = 0.5 * (fl + fh)
            x = solve_vv_mid(fl, fh)
            xm = np.empty(110); xm[0::2], xm[1::2] = x.real, x.imag
            _, Jm, _ = eval_vv((xm, xm), fm, fm)
            J0_blocks = tuple(0.5 * (a + b) for a, b in Jm)
            J0_mat = block_diag_J(*((b, b) for b in J0_blocks))[0]
            A0_iv = iv_add((I110, I110), iv_matmul_exact_left(M_bus_r, (J0_mat, J0_mat)))
            C = np.linalg.inv(0.5 * (A0_iv[0] + A0_iv[1]))
            C1_iv = iv_matmul_exact_left(C, (one_bus, one_bus))
            CM_iv = iv_matmul_exact_left(C, (M_bus_r, M_bus_r))
            E_iv = iv_sub((I110, I110), iv_matmul_exact_left(C, A0_iv))
            eu_case.require(float(np.max(np.sum(iv_abs_max(E_iv), axis=1))) < 1e-6, "VV preconditioner not invertible")

            def h_vv_subdiv(X, nu, nw):
                j00, j01, j10, j11 = J0_blocks
                ul, uh = X[0][0::2], X[1][0::2]; wl, wh = X[0][1::2], X[1][1::2]
                u_edges = [ul] + [ul + (uh - ul) * (k / nu) for k in range(1, nu)] + [uh]
                w_edges = [wl] + [wl + (wh - wl) * (k / nw) for k in range(1, nw)] + [wh]
                hl_r = np.full(55, np.inf); hh_r = np.full(55, -np.inf)
                hl_i = np.full(55, np.inf); hh_i = np.full(55, -np.inf)
                jl = [np.full(55, np.inf) for _ in range(4)]; jh = [np.full(55, -np.inf) for _ in range(4)]
                dl_r = np.full(55, np.inf); dh_r = np.full(55, -np.inf)
                dl_i = np.full(55, np.inf); dh_i = np.full(55, -np.inf)
                f_list = (fl,) if np.all(fl == fh) else (fl, fh)
                for iu in range(nu):
                    u0, u1 = u_edges[iu], u_edges[iu + 1]
                    for iw in range(nw):
                        w0, w1 = w_edges[iw], w_edges[iw + 1]
                        xsl, xsh = np.empty(110), np.empty(110)
                        xsl[0::2], xsh[0::2] = u0, u1; xsl[1::2], xsh[1::2] = w0, w1
                        xmc = 0.5 * (xsl + xsh)
                        du = iv_sub((u0, u1), (xmc[0::2], xmc[0::2]))
                        dw = iv_sub((w0, w1), (xmc[1::2], xmc[1::2]))
                        um, wm = (xmc[0::2], xmc[0::2]), (xmc[1::2], xmc[1::2])
                        j0xm_r = iv_add(iv_mul((j00, j00), um), iv_mul((j01, j01), wm))
                        j0xm_i = iv_add(iv_mul((j10, j10), um), iv_mul((j11, j11), wm))
                        for fv in f_list:
                            Imc, _, _ = eval_vv((xmc, xmc), fv, fv)
                            _, Jtc, dftc = eval_vv((xsl, xsh), fv, fv)
                            d11, d12, d21, d22 = Jtc
                            for k, (a_j, b_j) in enumerate(Jtc):
                                jl[k] = np.minimum(jl[k], a_j); jh[k] = np.maximum(jh[k], b_j)
                            dl_r = np.minimum(dl_r, dftc[0][0]); dh_r = np.maximum(dh_r, dftc[0][1])
                            dl_i = np.minimum(dl_i, dftc[1][0]); dh_i = np.maximum(dh_i, dftc[1][1])
                            hm_r = iv_sub((Imc[0][0::2], Imc[1][0::2]), j0xm_r)
                            hm_i = iv_sub((Imc[0][1::2], Imc[1][1::2]), j0xm_i)
                            s00 = iv_sub(d11, (j00, j00)); s01 = iv_sub(d12, (j01, j01))
                            s10 = iv_sub(d21, (j10, j10)); s11 = iv_sub(d22, (j11, j11))
                            hr = iv_add(hm_r, iv_add(iv_mul(s00, du), iv_mul(s01, dw)))
                            hi = iv_add(hm_i, iv_add(iv_mul(s10, du), iv_mul(s11, dw)))
                            hl_r = np.minimum(hl_r, hr[0]); hh_r = np.maximum(hh_r, hr[1])
                            hl_i = np.minimum(hl_i, hi[0]); hh_i = np.maximum(hh_i, hi[1])
                hl, hh = np.empty(110), np.empty(110)
                hl[0::2], hh[0::2] = hl_r, hh_r; hl[1::2], hh[1::2] = hl_i, hh_i
                return (hl, hh), tuple((jl[k], jh[k]) for k in range(4)), ((dl_r, dh_r), (dl_i, dh_i))

            is_pt = bool(np.all(fl == fh))
            rad0 = 1e-6 if is_pt else 0.04
            X = (xm - rad0, xm + rad0)
            verified = False
            for it in range(14):
                nu = 1 if is_pt else (8 if float(np.max(X[1][0::2] - X[0][0::2])) > 0.03 else 4)
                nw = 1 if is_pt else 2
                h_iv, _, _ = h_vv_subdiv(X, nu, nw)
                Xn = iv_add(iv_sub(C1_iv, iv_matmul(CM_iv, h_iv)), iv_matmul(E_iv, X))
                if np.all(Xn[0] > X[0]) and np.all(Xn[1] < X[1]):
                    prev_w = float(np.max(X[1] - X[0]))
                    verified = True; X = Xn
                    if it >= 3 and (prev_w < 1e-12 or float(np.max(X[1] - X[0])) > 0.995 * prev_w):
                        break
                elif verified:
                    X = (np.maximum(X[0], Xn[0]), np.minimum(X[1], Xn[1]))
                    eu_case.require(bool(np.all(X[0] <= X[1])), "empty VV trapping intersection")
                    break
                else:
                    X = (np.minimum(X[0], Xn[0] - 5e-4), np.maximum(X[1], Xn[1] + 5e-4))
            eu_case.require(verified, f"Volt-VAR trapping box failed at E={E_w}")
            nu = 1 if is_pt else (8 if float(np.max(X[1][0::2] - X[0][0::2])) > 0.03 else 4)
            nw = 1 if is_pt else 2
            h_iv, Jt, dft = h_vv_subdiv(X, nu, nw)
            J_iv = block_diag_J(*Jt)
            ImC_iv = iv_sub((I110, I110), (C, C))
            Kabs_T = iv_abs_max(iv_sub(ImC_iv, iv_matmul(CM_iv, J_iv)))
            v = np.ones(110)
            for _ in range(60):
                v = Kabs_T @ v + 1e-12
                v /= np.max(v)
            th_T = float(np.max(((Kabs_T @ v) * (1.0 + 116 * EPS64) + 116 * ETA64) / v)) * (1.0 + 4 * EPS64)
            eu_case.require(th_T < 1.0, f"Volt-VAR Banach contraction failed: th_T={th_T}")

            dI_df_iv = df_mat(*dft)
            Gl, Gh, th_lss = verifylss_fused(M_bus_r, J_iv, dI_df_iv)
            eu_case.require(th_lss < 1.0, f"Volt-VAR verifylss_fused failed: th_lss={th_lss}")
            MJ0_iv = iv_matmul_exact_left(M_all_r, (J0_mat, J0_mat))
            M_eff = iv_sub((M_all_r, M_all_r), iv_matmul(MJ0_iv, CM_iv))
            Xo = iv_sub(
                iv_sub((one_all, one_all), iv_matmul(MJ0_iv, C1_iv)),
                iv_add(iv_matmul(M_eff, h_iv), iv_matmul(iv_matmul(MJ0_iv, E_iv), X)),
            )
            J_mid = 0.5 * (J_iv[0] + J_iv[1])
            A_mid_iv = iv_add((I110, I110), iv_matmul_exact_left(M_bus_r, (J_mid, J_mid)))
            C_g = np.linalg.inv(0.5 * (A_mid_iv[0] + A_mid_iv[1]))
            CM_g = iv_matmul_exact_left(C_g, (M_bus_r, M_bus_r))
            E_g = iv_sub((I110, I110), iv_matmul_exact_left(C_g, A_mid_iv))
            dJ = iv_sub(J_iv, (J_mid, J_mid))
            MJm_iv = iv_matmul_exact_left(M_all_r, (J_mid, J_mid))
            M_eff_g = iv_sub((M_all_r, M_all_r), iv_matmul(MJm_iv, CM_g))
            rhs_g = iv_add(dI_df_iv, iv_matmul(dJ, (Gl, Gh)))
            Go = iv_sub(
                iv_matmul((-M_eff_g[1], -M_eff_g[0]), rhs_g),
                iv_matmul(iv_matmul(MJm_iv, E_g), (Gl, Gh)),
            )
            uo, wo = (Xo[0][0::2], Xo[1][0::2]), (Xo[0][1::2], Xo[1][1::2])
            vm = iv_sqrt_pos(iv_add(iv_sq(uo), iv_sq(wo)))
            vlo, vhi = vm[0] * v_src * (1 - 2 * EPS64), vm[1] * v_src * (1 + 2 * EPS64)
            dx2 = iv_add(
                iv_mul((uo[0][:, None], uo[1][:, None]), (Go[0][0::2, :], Go[1][0::2, :])),
                iv_mul((wo[0][:, None], wo[1][:, None]), (Go[0][1::2, :], Go[1][1::2, :])),
            )
            res = (vlo, vhi, 2.0 * dx2[0], 2.0 * dx2[1], max(th_T, th_lss), X)
            box_cache[key] = res
            return res

        return eval_vv_face, box_cache

    expected_b = [2, 6, 7, 10, 11, 13, 15, 23, 35, 36, 37]

    # 3A. Global [0,1]^55 continuous certification at E_ok = 2.0022 kW/cust across ALL 2,718 bus-phases
    eval_ok, cache_ok = build_vv_certifier(2002.2)
    fl0, fh0 = np.zeros(55), np.ones(55)
    vlo0, vhi0, _, _, th0, X_root = eval_ok(fl0, fh0)
    # Explicitly verify no-load autonomous equilibrium x*(0) lies strictly inside X_root
    _, _, _, _, _, X_noload = eval_ok(fl0, fl0)
    eu_case.require(
        bool(np.all(X_noload[0] >= X_root[0]) and np.all(X_noload[1] <= X_root[1])),
        "no-load autonomous Volt-VAR equilibrium outside X_root",
    )
    safe_lo = vlo0 >= 207.0
    safe_hi = vhi0 <= 253.0
    cert_lo = float(vlo0[safe_lo].min()) if np.any(safe_lo) else 999.0
    cert_hi = float(vhi0[safe_hi].max()) if np.any(safe_hi) else 0.0
    need = [(i, False) for i in np.flatnonzero(~safe_lo)] + [(i, True) for i in np.flatnonzero(~safe_hi)]
    unres = 0
    max_906_corner = None
    max_906_steps = 0
    for i, up in need:
        flc, fhc = fl0.copy(), fh0.copy()
        ok = False
        bd = 999.0 if up else 0.0
        for st in range(15):
            vlo, vhi, dl, dh, _, X_sub = eval_ok(flc, fhc)
            eu_case.require(
                bool(np.all(X_sub[0] >= X_root[0]) and np.all(X_sub[1] <= X_root[1])),
                f"Volt-VAR sub-face outside X_root on row {i}",
            )
            bd = float(vhi[i]) if up else float(vlo[i])
            if (up and bd <= 253.0) or ((not up) and bd >= 207.0):
                ok = True
                if i == 2715:
                    max_906_corner = (flc.copy(), fhc.copy())
                    max_906_steps = st
                break
            dli, dhi = dl[i], dh[i]
            fm = flc < fhc
            th_m = (fm & (dli > 0)) if up else (fm & (dhi < 0))
            tl_m = (fm & (dhi < 0)) if up else (fm & (dli > 0))
            if np.any(th_m) or np.any(tl_m):
                flc = np.where(th_m, fhc, flc)
                fhc = np.where(tl_m, flc, fhc)
            else:
                break
        if up:
            cert_hi = max(cert_hi, bd)
        else:
            cert_lo = min(cert_lo, bd)
        if not ok:
            unres += 1
    eu_case.require(unres == 0, f"Volt-VAR 2.0022 kW failed with {unres} unresolved rows")
    eu_case.require(
        max_906_corner is not None and bool(np.all(max_906_corner[0] == max_906_corner[1])),
        "906A did not collapse to a unique global maximizer",
    )
    f_star = max_906_corner[0]
    b_star = [j + 1 for j in range(55) if f_star[j] > 0.5 and ph_bus[j] == 1]
    eu_case.require(
        b_star == expected_b and int(np.sum(f_star[ph_bus == 0] > 0.5)) == 21 and int(np.sum(f_star[ph_bus == 2] > 0.5)) == 0,
        f"unexpected global maximizer B={b_star}",
    )

    # 3B. 40-digit mpmath verification of failing witness at E_fail = 2.0023 kW/cust
    w_lo, w_hi, w_906, w_res = mp_verify_volt_var(fd, g0, v_src_mp, "2002.3", f_star)
    eu_case.require(w_906 > mp.mpf("253") and w_res < mp.mpf("1e-36"), "40-digit Volt-VAR fail witness failed")
    print(
        f"  [PROVED] Global [0,1]^55 EN 50160 (240.18 V) Autonomous Volt-VAR | [2.0022, 2.0023] kW/cust | "
        f"th0={th0:.4f} | faces={len(cache_ok)} (0 splits) | cert=[{_fmt_out_lo(cert_lo)}, {_fmt_out_hi(cert_hi)}] V"
    )
    print(
        f"  Unique global maximizer of 906A (collapsed 55->0 free in {max_906_steps} pure Lebourg face steps): "
        f"A(21/21) + 11 B homes {b_star} + C(0/15)"
    )
    print(
        f"  40-digit fail witness at 2.0023 kW/cust: 906A = {mp.nstr(w_906, 9)} V > 253 V (res={mp.nstr(w_res, 2)})"
    )

    # 3C. Confirm 1-step closed-loop screen from A-only at 2.0300 kW/cust recovers f_star (where 7-pat passes)
    eval_203, _ = build_vv_certifier(2030.0)
    f_A = (ph_bus == 0).astype(float)
    _, _, dlA, dhA, thA, _ = eval_203(f_A, f_A)
    eu_case.require(int(np.sum((dlA[2715] > 0) | (dhA[2715] < 0))) == 55, "A-only operating-point Clarke signs not sharp")
    f_scr = (dlA[2715] > 0).astype(float)
    eu_case.require(bool(np.all(f_scr == f_star)), "1-step screen from A-only did not match global maximizer")
    _, _, w203_906, w203_res = mp_verify_volt_var(fd, g0, v_src_mp, "2030.0", f_star)
    eu_case.require(w203_906 > mp.mpf("253.17") and w203_res < mp.mpf("1e-36"), "40-digit 2.0300 kW witness failed")
    print(
        f"  At 2.0300 kW/cust (7-pat passes <= 252.9997 V): 1-step closed-loop screen from A-only (th={thA:.2e}) "
        f"recovers exact global max -> 906A = {mp.nstr(w203_906, 9)} V (res={mp.nstr(w203_res, 2)}) ({time.time() - t0:.2f}s)"
    )

    # 3D. Global [0,1]^55 continuous certification at 235.75 V (+2.5% tap), [2.6260, 2.6262] kW/cust
    #     Uses exact Fraction-normalized electrical-distance phase totals (wA, wB, wC) in [0, 1]^3
    #     with Lagrangian-dual centered slab enclosures + Lebourg corner dominance at A-only.
    t_oct = time.time()
    v_src_235 = 235.75
    E_235_ok = 2626.0
    rot_235 = np.conj(u3[np.arange(2718) % 3])[:, None] * u3[ph_bus][None, :] / (v_src_235 ** 2)
    M_all_235_c = fd["Z"] * rot_235
    M_bus_235_c = M_all_235_c[g0.bus]
    M_all_235_r = build_real_mat(M_all_235_c)
    M_bus_235_r = build_real_mat(M_bus_235_c)
    r1_235, r2_235 = 234.6 / v_src_235, 248.4 / v_src_235
    r0l_235, r0s_235 = 225.4 / v_src_235, 211.6 / v_src_235
    Q_235 = 0.44 * (E_235_ok / 0.9)
    kq_hi_235, kq_lo_235 = Q_235 / (r2_235 - r1_235), Q_235 / (r0l_235 - r0s_235)
    eps_bp_235 = 8.0 * EPS64
    idx_by_ph = [np.flatnonzero(ph_bus == p) for p in (0, 1, 2)]
    w_ph_235 = []
    w_tot_235 = []
    for p, row_end in enumerate((2715, 2716, 2717)):
        idx = idx_by_ph[p]
        w_p = np.real(M_all_235_c[row_end, idx]) * E_235_ok
        w_p = w_p / (float(np.sum(w_p)) * (1.0 + 1e-12))
        eu_case.require(bool(np.all(w_p > 0.0)), "non-positive electrical-distance weight")
        wt_ex = sum(F(float(x)) for x in w_p)
        eu_case.require(wt_ex <= 1 and wt_ex > F(999999, 1000000), f"bad exact weight sum {float(wt_ex)}")
        w_ph_235.append(w_p)
        w_tot_235.append(wt_ex)

    def eval_235_QP(x_iv):
        u, w = (x_iv[0][0::2], x_iv[1][0::2]), (x_iv[0][1::2], x_iv[1][1::2])
        r = iv_sqrt_pos(iv_add(iv_sq(u), iv_sq(w)))
        def q_of_r(rv):
            return np.where(rv > r1_235, Q_235 * np.minimum(1.0, (rv - r1_235) / (r2_235 - r1_235)),
                            np.where(rv < r0l_235, -Q_235 * np.minimum(1.0, (r0l_235 - rv) / (r0l_235 - r0s_235)), 0.0))
        ql = q_of_r(r[0]) - 16.0 * EPS64 * Q_235
        qh = q_of_r(r[1]) + 16.0 * EPS64 * Q_235
        in_hi = (r[0] > r1_235 * (1.0 + eps_bp_235)) & (r[1] < r2_235 * (1.0 - eps_bp_235))
        out_hi = (r[1] < r1_235 * (1.0 - eps_bp_235)) | (r[0] > r2_235 * (1.0 + eps_bp_235))
        in_lo = (r[0] > r0s_235 * (1.0 + eps_bp_235)) & (r[1] < r0l_235 * (1.0 - eps_bp_235))
        out_lo = (r[1] < r0s_235 * (1.0 - eps_bp_235)) | (r[0] > r0l_235 * (1.0 + eps_bp_235))
        dql = np.where(in_hi, kq_hi_235 * (1.0 - 16.0 * EPS64), np.where(in_lo, kq_lo_235 * (1.0 - 16.0 * EPS64), 0.0))
        dqh = np.maximum(np.where(out_hi, 0.0, kq_hi_235 * (1.0 + 16.0 * EPS64)),
                         np.where(out_lo, 0.0, kq_lo_235 * (1.0 + 16.0 * EPS64)))
        z0 = (np.zeros(55), np.zeros(55))
        P1 = (np.full(55, -E_235_ok), np.full(55, -E_235_ok))
        IP, JP, _ = current_and_jac_from_PQ(x_iv, P1, z0, z0, z0, P1, z0)
        IQ, JQ, _ = current_and_jac_from_PQ(x_iv, z0, (ql, qh), z0, (dql, dqh), z0, z0)
        return IP, JP, IQ, JQ

    def solve_235(fm):
        x = np.ones(55, complex)
        for _ in range(160):
            rv = np.abs(x)
            qv = np.where(rv > r1_235, Q_235 * np.minimum(1.0, (rv - r1_235) / (r2_235 - r1_235)),
                          np.where(rv < r0l_235, -Q_235 * np.minimum(1.0, (r0l_235 - rv) / (r0l_235 - r0s_235)), 0.0))
            nx = 1.0 - M_bus_235_c @ np.conj((-E_235_ok * fm + 1j * qv) / x)
            if np.max(np.abs(nx - x)) < 1e-13:
                return nx
            x = 0.5 * (x + nx)
        return x

    def eval_235_pt(f_pt, X_root_235=None):
        x = solve_235(f_pt)
        xm = np.empty(110); xm[0::2], xm[1::2] = x.real, x.imag
        _, JPm, _, JQm = eval_235_QP((xm, xm))
        J0b = tuple(f_pt * (0.5 * (a[0] + a[1])) + 0.5 * (b[0] + b[1]) for a, b in zip(JPm, JQm))
        A0_iv = iv_add((I110, I110), iv_mul_right_block2(M_bus_235_r, J0b))
        C = np.linalg.inv(0.5 * (A0_iv[0] + A0_iv[1]))
        C1_iv = iv_matmul_exact_left(C, (one_bus, one_bus))
        CM_iv = iv_matmul_exact_left(C, (M_bus_235_r, M_bus_235_r))
        E_iv = iv_sub((I110, I110), iv_matmul_exact_left(C, A0_iv))
        eu_case.require(float(np.max(np.sum(iv_abs_max(E_iv), axis=1))) < 1e-6, "235.75V point preconditioner singular")
        X = (xm - 1e-6, xm + 1e-6)
        verified = False
        j00, j01, j10, j11 = J0b
        f_iv = (f_pt, f_pt)
        for _ in range(10):
            xmc = 0.5 * (X[0] + X[1])
            du = iv_sub((X[0][0::2], X[1][0::2]), (xmc[0::2], xmc[0::2]))
            dw = iv_sub((X[0][1::2], X[1][1::2]), (xmc[1::2], xmc[1::2]))
            um, wm = (xmc[0::2], xmc[0::2]), (xmc[1::2], xmc[1::2])
            IPm, _, IQm, _ = eval_235_QP((xmc, xmc))
            _, JPc, _, JQc = eval_235_QP(X)
            Im_r = iv_add((IQm[0][0::2], IQm[1][0::2]), iv_mul(f_iv, (IPm[0][0::2], IPm[1][0::2])))
            Im_i = iv_add((IQm[0][1::2], IQm[1][1::2]), iv_mul(f_iv, (IPm[0][1::2], IPm[1][1::2])))
            Jc = tuple(iv_add(JQc[k], iv_mul(f_iv, JPc[k])) for k in range(4))
            j0xr = iv_add(iv_mul((j00, j00), um), iv_mul((j01, j01), wm))
            j0xi = iv_add(iv_mul((j10, j10), um), iv_mul((j11, j11), wm))
            hr = iv_add(iv_sub(Im_r, j0xr), iv_add(iv_mul(iv_sub(Jc[0], (j00, j00)), du), iv_mul(iv_sub(Jc[1], (j01, j01)), dw)))
            hi = iv_add(iv_sub(Im_i, j0xi), iv_add(iv_mul(iv_sub(Jc[2], (j10, j10)), du), iv_mul(iv_sub(Jc[3], (j11, j11)), dw)))
            hl, hh = np.empty(110), np.empty(110); hl[0::2], hh[0::2] = hr; hl[1::2], hh[1::2] = hi
            Xn = iv_add(iv_sub(C1_iv, iv_matmul(CM_iv, (hl, hh))), iv_matmul(E_iv, X))
            if np.all(Xn[0] > X[0]) and np.all(Xn[1] < X[1]):
                verified = True; X = Xn; break
            X = (np.minimum(X[0], Xn[0] - 1e-6), np.maximum(X[1], Xn[1] + 1e-6))
        eu_case.require(verified, "235.75V point certificate failed")
        if X_root_235 is not None:
            eu_case.require(
                bool(np.all(X[0] >= X_root_235[0]) and np.all(X[1] <= X_root_235[1])),
                "235.75V certified point outside X_root",
            )
        IPc, _, IQc, _ = eval_235_QP(X)
        Il, Ih = np.empty(110), np.empty(110)
        Il[0::2], Ih[0::2] = iv_add((IQc[0][0::2], IQc[1][0::2]), iv_mul(f_iv, (IPc[0][0::2], IPc[1][0::2])))
        Il[1::2], Ih[1::2] = iv_add((IQc[0][1::2], IQc[1][1::2]), iv_mul(f_iv, (IPc[0][1::2], IPc[1][1::2])))
        Xo = iv_sub((one_all, one_all), iv_matmul_exact_left(M_all_235_r, (Il, Ih)))
        uo, wo = (Xo[0][0::2], Xo[1][0::2]), (Xo[0][1::2], Xo[1][1::2])
        vm = iv_sqrt_pos(iv_add(iv_sq(uo), iv_sq(wo)))
        return vm[0] * v_src_235 * (1.0 - 2.0 * EPS64), vm[1] * v_src_235 * (1.0 + 2.0 * EPS64), X

    def eval_235_slab(w_bounds, need_grad=False, check_banach=False, X_root_235=None):
        fm = np.zeros(55)
        for p in range(3):
            fm[idx_by_ph[p]] = 0.5 * (w_bounds[p][0] + w_bounds[p][1])
        x = solve_235(fm)
        xm = np.empty(110); xm[0::2], xm[1::2] = x.real, x.imag
        _, JPm, _, JQm = eval_235_QP((xm, xm))
        J0_blocks = tuple(fm * (0.5 * (a[0] + a[1])) + 0.5 * (b[0] + b[1]) for a, b in zip(JPm, JQm))
        A0_iv = iv_add((I110, I110), iv_mul_right_block2(M_bus_235_r, J0_blocks))
        C = np.linalg.inv(0.5 * (A0_iv[0] + A0_iv[1]))
        C1_iv = iv_matmul_exact_left(C, (one_bus, one_bus))
        CM_iv = iv_matmul_exact_left(C, (M_bus_235_r, M_bus_235_r))
        E_iv = iv_sub((I110, I110), iv_matmul_exact_left(C, A0_iv))
        if not (float(np.max(np.sum(iv_abs_max(E_iv), axis=1))) < 1e-6):
            return None
        fl_all, fh_all = np.zeros(55), np.ones(55)

        def mat_h_slab(M_iv, X, nu, nw, need_J=False):
            j00, j01, j10, j11 = J0_blocks
            ul, uh = X[0][0::2], X[1][0::2]; wl, wh = X[0][1::2], X[1][1::2]
            u_edges = [ul] + [ul + (uh - ul) * (k / nu) for k in range(1, nu)] + [uh]
            w_edges = [wl] + [wl + (wh - wl) * (k / nw) for k in range(1, nw)] + [wh]
            h0_lr = np.full(55, np.inf); h0_hr = np.full(55, -np.inf)
            h0_li = np.full(55, np.inf); h0_hi = np.full(55, -np.inf)
            ip_lr = np.full(55, np.inf); ip_hr = np.full(55, -np.inf)
            ip_li = np.full(55, np.inf); ip_hi = np.full(55, -np.inf)
            j_lo = [np.full(55, np.inf) for _ in range(4)]; j_hi = [np.full(55, -np.inf) for _ in range(4)]
            fm_iv = (fm, fm)
            for iu in range(nu):
                u0, u1 = u_edges[iu], u_edges[iu + 1]
                for iw in range(nw):
                    w0, w1 = w_edges[iw], w_edges[iw + 1]
                    xsl, xsh = np.empty(110), np.empty(110)
                    xsl[0::2], xsh[0::2] = u0, u1; xsl[1::2], xsh[1::2] = w0, w1
                    xmc = 0.5 * (xsl + xsh)
                    du = iv_sub((u0, u1), (xmc[0::2], xmc[0::2]))
                    dw = iv_sub((w0, w1), (xmc[1::2], xmc[1::2]))
                    um, wm = (xmc[0::2], xmc[0::2]), (xmc[1::2], xmc[1::2])
                    IPm, _, IQm, _ = eval_235_QP((xmc, xmc))
                    _, JPc, _, JQc = eval_235_QP((xsl, xsh))
                    ipr = iv_add((IPm[0][0::2], IPm[1][0::2]), iv_add(iv_mul(JPc[0], du), iv_mul(JPc[1], dw)))
                    ipi = iv_add((IPm[0][1::2], IPm[1][1::2]), iv_add(iv_mul(JPc[2], du), iv_mul(JPc[3], dw)))
                    ip_lr = np.minimum(ip_lr, ipr[0]); ip_hr = np.maximum(ip_hr, ipr[1])
                    ip_li = np.minimum(ip_li, ipi[0]); ip_hi = np.maximum(ip_hi, ipi[1])
                    if need_J:
                        for k in range(4):
                            jk = iv_add(iv_mul((fl_all, fh_all), JPc[k]), JQc[k])
                            j_lo[k] = np.minimum(j_lo[k], jk[0]); j_hi[k] = np.maximum(j_hi[k], jk[1])
                    Im_r = iv_add((IQm[0][0::2], IQm[1][0::2]), iv_mul(fm_iv, (IPm[0][0::2], IPm[1][0::2])))
                    Im_i = iv_add((IQm[0][1::2], IQm[1][1::2]), iv_mul(fm_iv, (IPm[0][1::2], IPm[1][1::2])))
                    Jm_c = tuple(iv_add(JQc[k], iv_mul(fm_iv, JPc[k])) for k in range(4))
                    j0xm_r = iv_add(iv_mul((j00, j00), um), iv_mul((j01, j01), wm))
                    j0xm_i = iv_add(iv_mul((j10, j10), um), iv_mul((j11, j11), wm))
                    h0r = iv_add(iv_sub(Im_r, j0xm_r),
                                 iv_add(iv_mul(iv_sub(Jm_c[0], (j00, j00)), du), iv_mul(iv_sub(Jm_c[1], (j01, j01)), dw)))
                    h0i = iv_add(iv_sub(Im_i, j0xm_i),
                                 iv_add(iv_mul(iv_sub(Jm_c[2], (j10, j10)), du), iv_mul(iv_sub(Jm_c[3], (j11, j11)), dw)))
                    h0_lr = np.minimum(h0_lr, h0r[0]); h0_hr = np.maximum(h0_hr, h0r[1])
                    h0_li = np.minimum(h0_li, h0i[0]); h0_hi = np.maximum(h0_hi, h0i[1])
            h0l, h0h = np.empty(110), np.empty(110)
            h0l[0::2], h0h[0::2] = h0_lr, h0_hr; h0l[1::2], h0h[1::2] = h0_li, h0_hi
            t0 = iv_matmul(M_iv, (h0l, h0h))
            c1 = iv_mul((M_iv[0][:, 0::2], M_iv[1][:, 0::2]), (ip_lr[None, :], ip_hr[None, :]))
            c2 = iv_mul((M_iv[0][:, 1::2], M_iv[1][:, 1::2]), (ip_li[None, :], ip_hi[None, :]))
            C_f = iv_add(c1, c2)
            tP = dual_weighted_slab_centered(C_f[0], C_f[1], fm, w_bounds, idx_by_ph, w_ph_235)
            return iv_add(t0, tP), ((ip_lr, ip_hr), (ip_li, ip_hi)), tuple((j_lo[k], j_hi[k]) for k in range(4))

        X = (xm - 0.04, xm + 0.04)
        if X_root_235 is not None:
            X = (np.maximum(X[0], X_root_235[0]), np.minimum(X[1], X_root_235[1]))
            if not bool(np.all(X[0] < X[1])):
                X = (X_root_235[0].copy(), X_root_235[1].copy())
        nu_use = 4 if max(b - a for a, b in w_bounds) > 0.25 else 2
        nw_use = 2 if max(b - a for a, b in w_bounds) > 0.25 else 1
        verified = False
        for it in range(18):
            mh, _, _ = mat_h_slab(CM_iv, X, nu=nu_use, nw=nw_use)
            Xn = iv_add(iv_sub(C1_iv, mh), iv_matmul(E_iv, X))
            if np.all(Xn[0] > X[0]) and np.all(Xn[1] < X[1]):
                prev_w = float(np.max(X[1] - X[0]))
                verified = True; X = Xn
                inside_r = True if X_root_235 is None else bool(np.all(X[0] >= X_root_235[0]) and np.all(X[1] <= X_root_235[1]))
                if inside_r and it >= 3 and float(np.max(X[1] - X[0])) > 0.995 * prev_w:
                    break
            elif verified:
                X = (np.maximum(X[0], Xn[0]), np.minimum(X[1], Xn[1]))
                if not bool(np.all(X[0] <= X[1])):
                    return None
                break
            else:
                lo_n = np.minimum(X[0], Xn[0] - 5e-4)
                hi_n = np.maximum(X[1], Xn[1] + 5e-4)
                if X_root_235 is not None:
                    lo_n = np.maximum(lo_n, X_root_235[0])
                    hi_n = np.minimum(hi_n, X_root_235[1])
                X = (lo_n, hi_n)
        if not verified:
            return None
        if X_root_235 is not None and not bool(np.all(X[0] >= X_root_235[0]) and np.all(X[1] <= X_root_235[1])):
            return None
        MJ0_iv = iv_mul_right_block2(M_all_235_r, J0_blocks)
        M_eff = iv_sub((M_all_235_r, M_all_235_r), iv_matmul(MJ0_iv, CM_iv))
        mh_all, ip_t, Jt = mat_h_slab(M_eff, X, nu=nu_use, nw=nw_use, need_J=(need_grad or check_banach))
        th_T = None
        if check_banach:
            J_iv = block_diag_J(*Jt)
            ImC_iv = iv_sub((I110, I110), (C, C))
            Kabs_T = iv_abs_max(iv_sub(ImC_iv, iv_matmul(CM_iv, J_iv)))
            v = np.ones(110)
            for _ in range(60):
                v = Kabs_T @ v + 1e-12; v /= np.max(v)
            th_T = float(np.max(((Kabs_T @ v) * (1.0 + 116.0 * EPS64) + 116.0 * ETA64) / v)) * (1.0 + 4.0 * EPS64)
        Xo = iv_sub(iv_sub((one_all, one_all), iv_matmul(MJ0_iv, C1_iv)),
                    iv_add(mh_all, iv_matmul(iv_matmul(MJ0_iv, E_iv), X)))
        uo, wo = (Xo[0][0::2], Xo[1][0::2]), (Xo[0][1::2], Xo[1][1::2])
        vm = iv_sqrt_pos(iv_add(iv_sq(uo), iv_sq(wo)))
        vlo, vhi = vm[0] * v_src_235 * (1.0 - 2.0 * EPS64), vm[1] * v_src_235 * (1.0 + 2.0 * EPS64)
        if not need_grad:
            return vlo, vhi, None, None, X, th_T
        J_iv = block_diag_J(*Jt)
        dI_df_iv = df_mat(*ip_t)
        Gl, Gh, th_lss = verifylss_fused(M_bus_235_r, J_iv, dI_df_iv)
        if not (th_lss < 1.0):
            return vlo, vhi, None, None, X, th_T
        J_mid = 0.5 * (J_iv[0] + J_iv[1])
        A_mid_iv = iv_add((I110, I110), iv_matmul_exact_left(M_bus_235_r, (J_mid, J_mid)))
        C_g = np.linalg.inv(0.5 * (A_mid_iv[0] + A_mid_iv[1]))
        CM_g = iv_matmul_exact_left(C_g, (M_bus_235_r, M_bus_235_r))
        E_g = iv_sub((I110, I110), iv_matmul_exact_left(C_g, A_mid_iv))
        dJ = iv_sub(J_iv, (J_mid, J_mid))
        MJm_iv = iv_matmul_exact_left(M_all_235_r, (J_mid, J_mid))
        M_eff_g = iv_sub((M_all_235_r, M_all_235_r), iv_matmul(MJm_iv, CM_g))
        Go = iv_sub(iv_matmul((-M_eff_g[1], -M_eff_g[0]), iv_add(dI_df_iv, iv_matmul(dJ, (Gl, Gh)))),
                    iv_matmul(iv_matmul(MJm_iv, E_g), (Gl, Gh)))
        dx2 = iv_add(iv_mul((uo[0][:, None], uo[1][:, None]), (Go[0][0::2, :], Go[1][0::2, :])),
                     iv_mul((wo[0][:, None], wo[1][:, None]), (Go[0][1::2, :], Go[1][1::2, :])))
        return vlo, vhi, 2.0 * dx2[0], 2.0 * dx2[1], X, th_T

    root_235 = eval_235_slab([(0.0, 1.0), (0.0, 1.0), (0.0, 1.0)], check_banach=True)
    eu_case.require(root_235 is not None and (root_235[5] < 1.0), "235.75V root contraction failed")
    X_root_235, th_root_235 = root_235[4], root_235[5]
    eval_235_pt(np.zeros(55), X_root_235=X_root_235)
    vloA_235, vhiA_235, _ = eval_235_pt(f_A, X_root_235=X_root_235)
    vloB_235, vhiB_235, _ = eval_235_pt((ph_bus == 1).astype(float), X_root_235=X_root_235)
    eu_case.require(float(vhiA_235.max()) <= 253.0 and float(vloA_235.min()) >= 207.0, "235.75V A-only failed")
    eu_case.require(float(vhiB_235.max()) <= 253.0 and float(vloB_235.min()) >= 207.0, "235.75V B-only failed")

    stack_235 = [[(0.0, 1.0), (0.0, 1.0), (0.0, 1.0)]]
    cert_leaves_235 = 0
    leb_leaves_235 = 0
    min_c_235 = 999.0
    max_c_235 = 0.0
    while stack_235:
        eu_case.require(cert_leaves_235 + len(stack_235) <= 1200, "235.75V octree exceeded leaf budget")
        wb = stack_235.pop()
        out = eval_235_slab(wb, need_grad=False, X_root_235=X_root_235)
        if out is None:
            p_s = max(range(3), key=lambda p: wb[p][1] - wb[p][0])
            mid = 0.5 * (wb[p_s][0] + wb[p_s][1])
            w1, w2 = list(wb), list(wb); w1[p_s] = (wb[p_s][0], mid); w2[p_s] = (mid, wb[p_s][1])
            stack_235.append(w2); stack_235.append(w1)
            continue
        vlo, vhi, _, _, _, _ = out
        if float(vhi.max()) <= 253.0 and float(vlo.min()) >= 207.0:
            cert_leaves_235 += 1
            max_c_235 = max(max_c_235, float(vhi.max()))
            min_c_235 = min(min_c_235, float(vlo.min()))
            continue
        if float(vlo.min()) >= 207.0 and float(vhi.max()) <= 255.0 and max(b - a for a, b in wb) <= 0.5:
            is_A = (F(wb[0][0]) <= w_tot_235[0] <= F(wb[0][1]) and wb[1][0] == 0.0 and wb[2][0] == 0.0)
            is_B = (wb[0][0] == 0.0 and F(wb[1][0]) <= w_tot_235[1] <= F(wb[1][1]) and wb[2][0] == 0.0)
            if is_A or is_B:
                out2 = eval_235_slab(wb, need_grad=True, X_root_235=X_root_235)
                if out2 is not None and out2[2] is not None and float(out2[0].min()) >= 207.0:
                    vlo2, vhi2, dl, dh, _, _ = out2
                    bad2 = np.flatnonzero(vhi2 > 253.0)
                    if len(bad2) == 0:
                        cert_leaves_235 += 1
                        max_c_235 = max(max_c_235, float(vhi2.max()))
                        min_c_235 = min(min_c_235, float(vlo2.min()))
                        continue
                    safe_rest = float(vhi2[vhi2 <= 253.0].max()) if np.any(vhi2 <= 253.0) else 0.0
                    if is_A and bool(np.all(
                        np.all(dl[bad2][:, idx_by_ph[0]] > 0.0, axis=1)
                        & np.all(dh[bad2][:, idx_by_ph[1]] < 0.0, axis=1)
                        & np.all(dh[bad2][:, idx_by_ph[2]] < 0.0, axis=1)
                    )):
                        eu_case.require(float(vhiA_235[bad2].max()) <= 253.0, "235.75V A-only dominates above 253")
                        cert_leaves_235 += 1; leb_leaves_235 += 1
                        max_c_235 = max(max_c_235, float(vhiA_235[bad2].max()), safe_rest)
                        min_c_235 = min(min_c_235, float(vlo2.min()))
                        continue
                    if is_B and bool(np.all(
                        np.all(dh[bad2][:, idx_by_ph[0]] < 0.0, axis=1)
                        & np.all(dl[bad2][:, idx_by_ph[1]] > 0.0, axis=1)
                        & np.all(dh[bad2][:, idx_by_ph[2]] < 0.0, axis=1)
                    )):
                        eu_case.require(float(vhiB_235[bad2].max()) <= 253.0, "235.75V B-only dominates above 253")
                        cert_leaves_235 += 1; leb_leaves_235 += 1
                        max_c_235 = max(max_c_235, float(vhiB_235[bad2].max()), safe_rest)
                        min_c_235 = min(min_c_235, float(vlo2.min()))
                        continue
        p_s = max(range(3), key=lambda p: wb[p][1] - wb[p][0])
        mid = 0.5 * (wb[p_s][0] + wb[p_s][1])
        w1, w2 = list(wb), list(wb); w1[p_s] = (wb[p_s][0], mid); w2[p_s] = (mid, wb[p_s][1])
        stack_235.append(w2); stack_235.append(w1)

    _, _, w235_906, w235_res = mp_verify_volt_var(fd, g0, mp.mpf("235.75"), "2626.2", f_A)
    eu_case.require(w235_906 > mp.mpf("253") and w235_res < mp.mpf("1e-36"), "40-digit 235.75V fail witness failed")
    print(
        f"  [PROVED] Global [0,1]^55 EN 50160 (235.75 V) Autonomous Volt-VAR | [2.6260, 2.6262] kW/cust | "
        f"th0={th_root_235:.4f} | leaves={cert_leaves_235} (Lebourg={leb_leaves_235}) | "
        f"cert=[{_fmt_out_lo(min_c_235)}, {_fmt_out_hi(max_c_235)}] V ({time.time() - t_oct:.2f}s)"
    )
    print(
        f"  40-digit fail witness at 2.6262 kW/cust (A-only): 906A = {mp.nstr(w235_906, 9)} V > 253 V (res={mp.nstr(w235_res, 2)})"
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("zip", help="Path to European_LV_Test_Feeder_v2.zip")
    args = ap.parse_args()
    t0 = time.time()
    audit_primitives(args.zip)
    fd = eu_replay.feeder(args.zip)
    g0 = eu_replay.Grid(fd)
    _, het_all = eu_screen.build_measured_cases(g0)
    run_zip_certificates(fd, g0, het_all)
    run_volt_var_analysis(fd, g0)
    print(f"\nAll nonlinear checks passed in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
