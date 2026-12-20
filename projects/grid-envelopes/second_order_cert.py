#!/usr/bin/env python3
"""SECOND_ORDER_CERT checker: rigorous exact-integer-interval certification of
CLOSED_FORM's second-order no-power-flow formula (and third-order extension)
across all 56,640 untransposed line-directions of UNTRANSPOSED's grid.

Standard library only. Uses return_split.py (Theorem A', exact rationals) and
holo_ray.py (exact 96-bit scaled-integer complex discs, holomorphic Taylor-Cauchy
enclosures on vertex rays). Zero floating-point rounding in any certificate.

Certifies:
  1. At B = 1 V and s = 220, 230, 240 V: outward-rounded bounds on
     E_so(k) / E*(k) - 1  and  E_to(k) / E*(k) - 1  (third-order formula)
     for every line-direction.
  2. Uniformly for every B <= 1 V and every s in [220, 240] V (i.e. all k in (0, 3/220]):
     outward-rounded bounds on E_so(k) / E*(k) - 1 using Lemma 1's exact O(k^2)
     remainder near k = 0 and subinterval enclosures up to K1 = 3/220.
  3. Re-certifies Theorem A' (s = 240 V, rmax <= 1 - 200/220 <= 21/50) directly
     on every line-direction so the script is 100% self-contained.

Usage:
  python3 second_order_cert.py            # Parts A (exact self-checks) + B (showcases) + C (200 random lines)
  python3 second_order_cert.py --grid [out.pkl] [--procs N]
  python3 second_order_cert.py --tight-unif [out.pkl] [--procs N] [--target-hi-bps 5] [--target-lo-bps 172] [--max-dep 8]
"""
import math
import multiprocessing
import os
import pickle
import random
import sys
import time
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import return_split as R  # noqa: E402
import holo_ray as H  # noqa: E402

SETS = R.SETS
SHIFT, SCALE = H.SHIFT, H.SCALE
K1 = F(3, 220)
K_POINTS = [(220, F(3, 220)), (230, F(3, 230)), (240, F(3, 240))]
RCAP = 1 - F(200, 220)          # 1/11 < 21/50 = R_poly
RP_NUM, RP_DEN = 21, 50
N_SERIES = 14
T0 = time.time()
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print("%s %s%s" % ("PASS" if ok else "FAIL", name, (": " + detail) if detail else ""), flush=True)


def set_coeffs(data):
    """Exact scaled bounds on u0 = 1/|c_S|, alpha = g_S/(2|c_S|^4), and beta = c2/|c_S|^3
    for the second-order u_hat2 = u0 + sgn*k*alpha and third-order u_hat3 = u_hat2 + k^2*beta.
    Returns dict of (lo, hi) scaled integers, or None if |c_S| is not certified > 0.
    """
    a1, a2, a3 = data['ws'][0], data['ws'][1], data['ws'][2]
    c_lo, c_hi = H.d_mag_lo(a1), H.d_mag_hi(a1)
    if c_lo <= 0:
        return None
    # u0 = 1 / |c_S|
    u0_lo = H.div_dn(SCALE * SCALE, c_hi)
    u0_hi = H.div_up(SCALE * SCALE, c_lo)
    # p = 2 Re(conj(a1) a2) = -g_S
    rp_lo, rp_hi = H.d_re_conj_dot(a1, a2)
    g_lo, g_hi = -2 * rp_hi, -2 * rp_lo
    # |c_S|^4 bounds (scaled by SCALE^4)
    c2_lo, c2_hi = c_lo * c_lo, c_hi * c_hi
    c4_lo, c4_hi = c2_lo * c2_lo, c2_hi * c2_hi
    # alpha = g_S / (2 |c_S|^4) (unscaled): scaled = g_S_s * SCALE^4 / (2 * c4)
    def div_signed_interval(num_lo, num_hi, den_lo, den_hi):
        # den_lo > 0
        cands_lo = [H.div_dn(num_lo, den_hi) if num_lo >= 0 else H.div_dn(num_lo, den_lo)]
        cands_hi = [H.div_up(num_hi, den_lo) if num_hi >= 0 else H.div_up(num_hi, den_hi)]
        return cands_lo[0], cands_hi[0]

    al_lo, al_hi = div_signed_interval(g_lo * (SCALE ** 4), g_hi * (SCALE ** 4), 2 * c4_lo, 2 * c4_hi)
    # Third-order term: c2 = 5 g_S^2 / (8 |c_S|^4) - (|a2|^2 + 2 Re(conj(a1) a3)) / (2 |c_S|^2)
    #   and u_hat3 = u0 + sgn*k*alpha + k^2 * c2 / |c_S|^3
    # Compute g_S^2 (scaled by SCALE^2)
    if g_lo >= 0:
        g2_lo, g2_hi = g_lo * g_lo, g_hi * g_hi
    elif g_hi <= 0:
        g2_lo, g2_hi = g_hi * g_hi, g_lo * g_lo
    else:
        g2_lo, g2_hi = 0, max(g_lo * g_lo, g_hi * g_hi)
    t1_lo = H.div_dn(5 * g2_lo * (SCALE ** 3), 8 * c4_hi)
    t1_hi = H.div_up(5 * g2_hi * (SCALE ** 3), 8 * c4_lo)
    a2_lo, a2_hi = H.d_mag_lo(a2), H.d_mag_hi(a2)
    a2sq_lo, a2sq_hi = a2_lo * a2_lo, a2_hi * a2_hi
    r13_lo, r13_hi = H.d_re_conj_dot(a1, a3)
    q2_lo = a2sq_lo + 2 * r13_lo * SCALE
    q2_hi = a2sq_hi + 2 * r13_hi * SCALE
    t2_lo, t2_hi = div_signed_interval(q2_lo * SCALE, q2_hi * SCALE, 2 * c2_lo, 2 * c2_hi)
    c2f_lo, c2f_hi = t1_lo - t2_hi, t1_hi - t2_lo
    # beta = c2f / |c_S|^3
    c3_lo, c3_hi = c2_lo * c_lo, c2_hi * c_hi
    be_lo, be_hi = div_signed_interval(c2f_lo * (SCALE ** 3), c2f_hi * (SCALE ** 3), c3_lo, c3_hi)
    return dict(
        c_lo=c_lo, c_hi=c_hi, A_lo=H.div_dn(c2_lo, SCALE), A_hi=H.div_up(c2_hi, SCALE),
        p_lo=2 * rp_lo, p_hi=2 * rp_hi, g_lo=g_lo, g_hi=g_hi,
        u0_lo=u0_lo, u0_hi=u0_hi, al_lo=al_lo, al_hi=al_hi, be_lo=be_lo, be_hi=be_hi,
        a2_hi=a2_hi,
    )


def uhat2_interval(co, sgn, ka_s, kb_s):
    """Scaled (lo, hi) for u_hat2(k) = u0 + sgn*k*alpha on k in [ka_s/SCALE, kb_s/SCALE]."""
    al_lo, al_hi = (co['al_lo'], co['al_hi']) if sgn > 0 else (-co['al_hi'], -co['al_lo'])
    # product of [ka, kb] (nonneg) with [al_lo, al_hi]
    p_lo = ka_s * al_lo if al_lo >= 0 else kb_s * al_lo
    p_hi = kb_s * al_hi if al_hi >= 0 else ka_s * al_hi
    return (co['u0_lo'] + H.div_dn(p_lo, SCALE), co['u0_hi'] + H.div_up(p_hi, SCALE))


def uhat3_interval(co, sgn, ka_s, kb_s):
    """Scaled (lo, hi) for u_hat3(k) = u_hat2(k) + k^2*beta on k in [ka_s/SCALE, kb_s/SCALE]."""
    h2_lo, h2_hi = uhat2_interval(co, sgn, ka_s, kb_s)
    k2_lo = H.div_dn(ka_s * ka_s, SCALE)
    k2_hi = H.div_up(kb_s * kb_s, SCALE)
    be_lo, be_hi = co['be_lo'], co['be_hi']
    q_lo = k2_lo * be_lo if be_lo >= 0 else k2_hi * be_lo
    q_hi = k2_hi * be_hi if be_hi >= 0 else k2_lo * be_hi
    return (h2_lo + H.div_dn(q_lo, SCALE), h2_hi + H.div_up(q_hi, SCALE))


def certify_first_root_bracket(data, sgn, k_s, Lam_s, it_bis=24):
    """Certify exact scaled bracket [e_lo, e_hi] for the FIRST root e_S(k) in (0, Lam_s/SCALE]
    with |w_S(sgn*e)| = k_s/SCALE, assuming Theorem A' holds on T_sgn(Lam) with r <= RP.
    No monotonicity assumption needed:
      - e_lo: proved max_{lam in [0, e_lo]} |w_S(sgn*lam)| < k_s/SCALE (subdividing if needed);
      - e_hi: proved |w_S(sgn*e_hi)| > k_s/SCALE (single point eval!).
    Returns (e_lo, e_hi) or None.
    """
    ws, Bw_hi, T_lo, m_hi = data['ws'], data['Bw_hi'], data['T_lo'], data['m_hi']
    assert Lam_s < T_lo
    # Quick float guess for e_S(k) using 2nd-order formula
    kf = k_s / SCALE
    c1f = complex(ws[0][0] / SCALE, ws[0][1] / SCALE)
    a2f = complex(ws[1][0] / SCALE, ws[1][1] / SCALE)
    gS = -2.0 * (c1f.conjugate() * a2f).real
    e_est = (kf / abs(c1f)) * (1.0 + sgn * kf * gS / (2.0 * abs(c1f) ** 3))
    # Refine guess with 6 Newton steps in float (only used as a hint!)
    lf = min(max(e_est, 1e-12), Lam_s / SCALE * 0.99)
    for _ in range(8):
        t = sgn * lf
        pv = sum(complex(ws[j][0] / SCALE, ws[j][1] / SCALE) * (t ** j) for j in range(len(ws)))
        fv = lf * abs(pv) - kf
        if abs(fv) < 1e-14:
            break
        df = max(abs(pv), 1e-6)
        lf = min(max(lf - fv / df, 1e-12), Lam_s / SCALE * 0.999)
    # Find certified bracket around lf: start with [lf*(1-d), lf*(1+d)]
    hi_s = None
    lo_s = None
    for d_num in (1, 10, 100, 1000, 10000):
        cand_hi = min(Lam_s, H.div_up(int(lf * SCALE) * (1000000 + d_num), 1000000))
        if cand_hi >= T_lo:
            continue
        wd = H.poly_eval_interval(ws, Bw_hi, T_lo, m_hi, sgn, cand_hi, cand_hi)
        if H.div_dn(cand_hi * H.d_mag_lo(wd), SCALE) > k_s:
            hi_s = cand_hi
            break
    if hi_s is None:
        # Try Lam_s itself
        wd = H.poly_eval_interval(ws, Bw_hi, T_lo, m_hi, sgn, Lam_s, Lam_s)
        if H.div_dn(Lam_s * H.d_mag_lo(wd), SCALE) > k_s:
            hi_s = Lam_s
        else:
            return None  # e_S(k) may exceed Lam_s (non-binding competitor)
    # Verify max_{lam in [0, lo_s]} |w_S(sgn*lam)| < k_s/SCALE
    # Note: if |w_S| is strictly increasing on [0, hi_s], we only need |w_S(lo_s)| < k_s/SCALE!
    # Check deriv_abs2_div_lam2? Even simpler: check on (0, lo_s] via small recursive cover of |w_S(lam)|/lam <= k/lo_s!
    # Actually, on [0, lo_s], check d/dlam |w_S(sgn*lam)|^2 > 0 OR direct 2-piece cover!
    def clear_below(end_s):
        if end_s <= 0:
            return True
        # Fast check: check |w_S(lam)/lam| * end_s < k_s on [0, end_s] (bisect up to 12 levels if needed)
        stack = [(0, end_s, 0)]
        while stack:
            a, b, dep = stack.pop()
            wd = H.poly_eval_interval(ws, Bw_hi, T_lo, m_hi, sgn, a, b)
            if H.div_up(b * H.d_mag_hi(wd), SCALE) < k_s:
                continue
            if dep >= 10:
                return False
            m = (a + b) >> 1
            stack.append((a, m, dep + 1))
            stack.append((m, b, dep + 1))
        return True

    for d_num in (1, 10, 100, 1000, 10000):
        cand_lo = max(0, H.div_dn(int(lf * SCALE) * (1000000 - d_num), 1000000))
        if cand_lo < hi_s and clear_below(cand_lo):
            lo_s = cand_lo
            break
    if lo_s is None:
        return None
    # Tighten bracket by bisection (check deriv > 0 on [lo_s, hi_s] once? Or just point check at hi and 1-piece at lo!)
    # If |w(lam)/lam| * mid < k on [lo_s, mid], we advance lo_s -> mid!
    for _ in range(it_bis):
        if hi_s - lo_s <= max(1, (hi_s >> 28)):
            break
        mid_s = (lo_s + hi_s) >> 1
        wm = H.poly_eval_interval(ws, Bw_hi, T_lo, m_hi, sgn, mid_s, mid_s)
        if H.div_dn(mid_s * H.d_mag_lo(wm), SCALE) > k_s:
            hi_s = mid_s
        else:
            # Check interval [lo_s, mid_s] clears k_s
            wi = H.poly_eval_interval(ws, Bw_hi, T_lo, m_hi, sgn, lo_s, mid_s)
            if H.div_up(mid_s * H.d_mag_hi(wi), SCALE) < k_s:
                lo_s = mid_s
            else:
                break
    return (lo_s, hi_s)


def clear_up_to(data, sgn, k_s, L_s):
    """Certify |w_S(sgn*lam)| < k_s/SCALE for ALL lam in [0, L_s/SCALE] (so e_S(k) > L_s/SCALE)."""
    ws, Bw_hi, T_lo, m_hi = data['ws'], data['Bw_hi'], data['T_lo'], data['m_hi']
    if L_s >= T_lo:
        return False
    stack = [(0, L_s, 0)]
    while stack:
        a, b, dep = stack.pop()
        wd = H.poly_eval_interval(ws, Bw_hi, T_lo, m_hi, sgn, a, b)
        if H.div_up(b * H.d_mag_hi(wd), SCALE) < k_s:
            continue
        if dep >= 12:
            return False
        m = (a + b) >> 1
        stack.append((a, m, dep + 1))
        stack.append((m, b, dep + 1))
    return True


def ratio_bracket(num_lo, num_hi, den_lo, den_hi):
    """Scaled (lo, hi) for num / den - 1, with num_lo > 0, den_lo > 0."""
    assert num_lo > 0 and den_lo > 0
    r_lo = H.div_dn(num_lo * SCALE, den_hi) - SCALE
    r_hi = H.div_up(num_hi * SCALE, den_lo) - SCALE
    return (r_lo, r_hi)


def uniform_zero_bound_set(data, co, sgn, kb_s, Lam_s):
    """Prove exact O(k^2) bound on |e_S(k)/k - u_hat2(k)| <= C_S * k^2 for ALL k in (0, kb_s/SCALE].
    Also returns (u_lo, u_hi) enclosing e_S(k)/k on (0, kb_s/SCALE] (if e_S(k) <= Lam_s),
    or ('clear', u_lower_bound) if e_S(k)/k > u_lower_bound for all k in (0, kb_s/SCALE].
    Uses the exact identity: for f(lam) = |w(sgn*lam)/lam|^2 = A + sgn*p*lam + lam^2*Q(lam),
      u = lam/k satisfies u^2 * f(k*u) = 1,
      and 1/sqrt(1+s) - (1 - s/2) = s^2(3-s) / (4 sqrt(1+s) (1 + (1-s/2)sqrt(1+s))).
    """
    A_lo, A_hi = co['A_lo'], co['A_hi']
    p_lo, p_hi = (co['p_lo'], co['p_hi']) if sgn > 0 else (-co['p_hi'], -co['p_lo'])
    # Try L_s = min(Lam_s, 1.3 * kb_s * u0_hi)
    L_s = min(Lam_s, H.div_up(kb_s * co['u0_hi'] * 13, 10 * SCALE))
    if L_s >= data['T_lo'] or L_s <= 0:
        return None
    G_s = H.rem_tail_hi(data, 2, L_s)
    a1_hi, a2_hi = data['m_hi'][0], data['m_hi'][1]
    # Q in [Q_lo, Q_hi]: |a2|^2 + 2 Re((a1* + sgn*lam*a2*) R2) + lam^2 |R2|^2
    a2sq_lo = H.div_dn(H.d_mag_lo(data['ws'][1]) ** 2, SCALE)
    a2sq_hi = H.div_up(a2_hi * a2_hi, SCALE)
    cross_hi = 2 * H.div_up((a1_hi + H.div_up(L_s * a2_hi, SCALE)) * G_s, SCALE)
    L2G2_hi = H.div_up(H.div_up(L_s * L_s, SCALE) * H.div_up(G_s * G_s, SCALE), SCALE)
    Q_lo = a2sq_lo - cross_hi
    Q_hi = a2sq_hi + cross_hi + L2G2_hi
    # f(lam) on [0, L_s]
    pL_lo = H.div_dn(p_lo * L_s, SCALE) if p_lo < 0 else 0
    pL_hi = H.div_up(p_hi * L_s, SCALE) if p_hi > 0 else 0
    QL2_lo = H.div_dn(Q_lo * H.div_up(L_s * L_s, SCALE), SCALE) if Q_lo < 0 else 0
    QL2_hi = H.div_up(Q_hi * H.div_up(L_s * L_s, SCALE), SCALE) if Q_hi > 0 else 0
    f_lo = A_lo + pL_lo + QL2_lo
    f_hi = A_hi + pL_hi + QL2_hi
    if f_lo <= 0:
        return None
    # Check L_s * sqrt(f_lo) > kb_s (so the first root e_S(k) < L_s for all k <= kb_s)
    sf_lo = math.isqrt(f_lo * SCALE)
    sf_hi = H.isqrt_up(f_hi * SCALE)
    if H.div_dn(L_s * sf_lo, SCALE) <= kb_s:
        return None
    u_lo = H.div_dn(SCALE * SCALE, sf_hi)
    u_hi = H.div_up(SCALE * SCALE, sf_lo)
    # Bound |s| = |(sgn*p*k*u + k^2*u^2*Q) / A| <= s_max (and compute S1_hi where |s| <= S1_hi * k!)
    p_abs = max(abs(p_lo), abs(p_hi))
    Q_abs = max(abs(Q_lo), abs(Q_hi))
    S1_hi = H.div_up((H.div_up(p_abs * u_hi, SCALE) + H.div_up(kb_s * H.div_up(H.div_up(u_hi * u_hi, SCALE) * Q_abs, SCALE), SCALE)) * SCALE, A_lo)
    s_max = H.div_up(S1_hi * kb_s, SCALE)
    if s_max >= (SCALE >> 1):  # require |s| < 1/2 so 1 + (1-s/2)sqrt(1+s) > 1 and 3-s < 3.5
        return None
    # Bound 0 <= (1/sqrt(1+s) - (1 - s/2)) <= (3 + s_max) / (4 * sqrt(1 - s_max)) * s^2 <= R2_hi * s^2
    s1m_lo = math.isqrt((SCALE - s_max) * SCALE)
    # (3 + s_max) / (4 * sqrt(1-s_max)) scaled by SCALE:
    # (3*SCALE + s_max) * SCALE / (4 * s1m_lo)
    R2_hi = H.div_up((3 * SCALE + s_max) * SCALE, 4 * s1m_lo)
    # |u - u0| <= k * U1_hi where U1_hi = (1/sqrt(A_lo)) * (S1_hi/2 + R2_hi * S1_hi^2 * kb_s)
    # Wait: even simpler, |u - u0| = |1/sqrt(f) - 1/sqrt(A)| <= (S1_hi * k) / (2 * sqrt(A_lo) * (1 - s_max)^(3/2))!
    # Check: d/ds (1+s)^(-1/2) = -(1/2)(1+s)^(-3/2), exact MVT on [-s_max, s_max]!
    # So U1_hi = div_up(S1_hi * SCALE^3, 2 * sf_A_lo * s1m_lo * (SCALE - s_max))!
    # Wait: check dims! f = A*(1+s), so |1/sqrt(f) - 1/sqrt(A)| = (1/sqrt(A)) * |1/sqrt(1+s) - 1|
    #   <= (1/sqrt(A_lo)) * |s| / (2 * (1-s_max)^(3/2)) <= k * S1_hi / (2 * sqrt(A_lo) * (1-s_max)^(3/2)).
    # With A_lo scaled by SCALE, sqrt(A_lo*SCALE) = c_lo!
    # s1m_lo / SCALE <= sqrt(1 - s_max), (SCALE - s_max)/SCALE = 1 - s_max.
    U1_hi = H.div_up(S1_hi * (SCALE ** 3), 2 * co['c_lo'] * s1m_lo * (SCALE - s_max))
    # Now bound |u - (u0 + sgn*k*alpha)| <= k^2 * C_hi:
    #   u - (u0 - sgn*p/(2 A^2) * k)
    #     = -sgn*p/(2 A^(3/2)) * k * (u - u0)  -  Q/(2 A^(3/2)) * k^2 * u^2  +  (1/sqrt(A)) * r2(s)
    #   with sqrt(A) = |c_S| >= c_lo/SCALE and A^(3/2) >= (A_lo/SCALE) * (c_lo/SCALE):
    #   term1 <= (p_abs / (2 A_lo c_lo)) * U1_hi * k^2
    #   term2 <= (Q_abs / (2 A_lo c_lo)) * u_hi^2 * k^2
    #   term3 <= (1 / c_lo) * R2_hi * S1_hi^2 * k^2
    term1 = H.div_up(p_abs * U1_hi * SCALE, 2 * A_lo * co['c_lo'])
    term2 = H.div_up(Q_abs * u_hi * u_hi, 2 * A_lo * co['c_lo'])
    term3 = H.div_up(R2_hi * S1_hi * S1_hi, co['c_lo'] * SCALE)
    C_hi = term1 + term2 + term3
    return dict(C_hi=C_hi, u_lo=u_lo, u_hi=u_hi)


def uniform_zero_bound_order3(data, co, sgn, kb_s, Lam_s):
    """Prove exact O(k^3) bound |e_S(k)/k - u_hat3(k)| <= C3_S * k^3 for ALL k in (0, kb_s/SCALE],
    and signed bounds d_lo <= e_S(k)/k - u_hat2(k) <= d_hi on (0, kb_s/SCALE].

    Exact decomposition of f(lam) = |a1 + a2*tau + a3*tau^2 + tau^3*R3(tau)|^2
      = A + sgn*p*lam + q*lam^2 + lam^3*T(lam),  tau = sgn*lam,
    with s = (sgn*p*k*u + q*k^2*u^2 + T*k^3*u^3) / A = s1*k + s2*k^2 + s_ge3,
    where s1 = sgn*p*u0/A, s2 = (p*alpha + q*u0^2)/A, and
      u - u_hat3(k) = u0 * (-s_ge3/2 + 3*(s^2 - (s1*k)^2)/8 + r3(s)),
      |r3(s)| <= 5 / (16 * (1 - s_max)^(7/2)) * |s|^3.
    No higher-order k powers are dropped:
      |s_ge3| <= (|p|*C2 + |q|*U1*(u_hi + u0_hi) + T_max*u_hi^3) / A_lo * k^3,
      |s^2 - (s1*k)^2| <= S2 * (S1 + |s1|) * k^3,
      S2 = (|p|*U1 + |q|*u_hi^2 + T_max*u_hi^3*kb) / A_lo.
    """
    z2 = uniform_zero_bound_set(data, co, sgn, kb_s, Lam_s)
    if z2 is None:
        return None
    A_lo, c_lo = co['A_lo'], co['c_lo']
    p_lo, p_hi = (co['p_lo'], co['p_hi']) if sgn > 0 else (-co['p_hi'], -co['p_lo'])
    p_abs = max(abs(p_lo), abs(p_hi))
    u0_hi = co['u0_hi']
    L_s = min(Lam_s, H.div_up(kb_s * u0_hi * 13, 10 * SCALE))
    if L_s >= data['T_lo'] or L_s <= 0:
        return None
    G2_s = H.rem_tail_hi(data, 2, L_s)
    a1, a2, a3 = data['ws'][0], data['ws'][1], data['ws'][2]
    a1_hi, a2_hi, a3_hi = data['m_hi'][0], data['m_hi'][1], data['m_hi'][2]
    a2sq_lo = H.div_dn(H.d_mag_lo(a2) ** 2, SCALE)
    a2sq_hi = H.div_up(a2_hi * a2_hi, SCALE)
    cross2_hi = 2 * H.div_up((a1_hi + H.div_up(L_s * a2_hi, SCALE)) * G2_s, SCALE)
    L2_hi = H.div_up(L_s * L_s, SCALE)
    L2G2_hi = H.div_up(L2_hi * H.div_up(G2_s * G2_s, SCALE), SCALE)
    Q_lo, Q_hi = a2sq_lo - cross2_hi, a2sq_hi + cross2_hi + L2G2_hi
    pL_lo = H.div_dn(p_lo * L_s, SCALE) if p_lo < 0 else 0
    pL_hi = H.div_up(p_hi * L_s, SCALE) if p_hi > 0 else 0
    QL2_lo = H.div_dn(Q_lo * L2_hi, SCALE) if Q_lo < 0 else 0
    QL2_hi = H.div_up(Q_hi * L2_hi, SCALE) if Q_hi > 0 else 0
    f_lo, f_hi = A_lo + pL_lo + QL2_lo, co['A_hi'] + pL_hi + QL2_hi
    if f_lo <= 0:
        return None
    sf_lo, sf_hi = math.isqrt(f_lo * SCALE), H.isqrt_up(f_hi * SCALE)
    if H.div_dn(L_s * sf_lo, SCALE) <= kb_s:
        return None
    u_lo, u_hi = H.div_dn(SCALE * SCALE, sf_hi), H.div_up(SCALE * SCALE, sf_lo)
    Q_abs = max(abs(Q_lo), abs(Q_hi))
    S1_hi = H.div_up((H.div_up(p_abs * u_hi, SCALE) + H.div_up(kb_s * H.div_up(H.div_up(u_hi * u_hi, SCALE) * Q_abs, SCALE), SCALE)) * SCALE, A_lo)
    s_max = H.div_up(S1_hi * kb_s, SCALE)
    if s_max >= (SCALE >> 1):
        return None
    s1m_lo = math.isqrt((SCALE - s_max) * SCALE)
    U1_hi = H.div_up(S1_hi * (SCALE ** 3), 2 * c_lo * s1m_lo * (SCALE - s_max))
    C2_hi = z2['C_hi']
    # Order-3 polynomial coefficients q and tail bound T_max on [0, L_s]
    r13_lo, r13_hi = H.d_re_conj_dot(a1, a3)
    q_lo, q_hi = a2sq_lo + 2 * r13_lo, a2sq_hi + 2 * r13_hi
    q_abs = max(abs(q_lo), abs(q_hi))
    r23_lo, r23_hi = H.d_re_conj_dot(a2, a3)
    r23_abs = max(abs(r23_lo), abs(r23_hi))
    G3_s = H.rem_tail_hi(data, 3, L_s)
    L3_hi = H.div_up(L2_hi * L_s, SCALE)
    poly_mag = a1_hi + H.div_up(L_s * a2_hi, SCALE) + H.div_up(L2_hi * a3_hi, SCALE)
    a3sqL_hi = H.div_up(L_s * H.div_up(a3_hi * a3_hi, SCALE), SCALE)
    T_max = 2 * r23_abs + a3sqL_hi + 2 * H.div_up(poly_mag * G3_s, SCALE) + H.div_up(L3_hi * H.div_up(G3_s * G3_s, SCALE), SCALE)
    s1_abs = H.div_up(p_abs * u0_hi, A_lo)
    u2_hi = H.div_up(u_hi * u_hi, SCALE)
    u3_hi = H.div_up(u2_hi * u_hi, SCALE)
    s3_num = H.div_up(p_abs * C2_hi, SCALE) + H.div_up(q_abs * H.div_up(U1_hi * (u_hi + u0_hi), SCALE), SCALE) + H.div_up(T_max * u3_hi, SCALE)
    S3_hi = H.div_up(s3_num * SCALE, A_lo)
    s2_num = H.div_up(p_abs * U1_hi, SCALE) + H.div_up(q_abs * u2_hi, SCALE) + H.div_up(T_max * H.div_up(u3_hi * kb_s, SCALE), SCALE)
    S2_hi = H.div_up(s2_num * SCALE, A_lo)
    one_m_s = SCALE - s_max
    one_m_s3 = H.div_dn(H.div_dn(one_m_s * one_m_s, SCALE) * one_m_s, SCALE)
    R3_hi = H.div_up(5 * (SCALE ** 2), 16 * H.div_dn(one_m_s3 * s1m_lo, SCALE))
    t1 = H.div_up(S3_hi, 2)
    t2 = H.div_up(3 * S2_hi * (S1_hi + s1_abs), 8 * SCALE)
    S1_3 = H.div_up(H.div_up(S1_hi * S1_hi, SCALE) * S1_hi, SCALE)
    t3 = H.div_up(R3_hi * S1_3, SCALE)
    C3_hi = H.div_up((t1 + t2 + t3) * SCALE, c_lo)
    kb2_s = H.div_up(kb_s * kb_s, SCALE)
    kb3_s = H.div_up(kb2_s * kb_s, SCALE)
    c3k3 = H.div_up(C3_hi * kb3_s, SCALE)
    d_lo = min(0, H.div_dn(co['be_lo'] * kb2_s, SCALE)) - c3k3
    d_hi = max(0, H.div_up(co['be_hi'] * kb2_s, SCALE)) + c3k3
    return dict(C3_hi=C3_hi, C2_hi=C2_hi, u_lo=u_lo, u_hi=u_hi, d_lo=d_lo, d_hi=d_hi)


def uhat2_guard_interval(co, sgn, ka_s, kb_s):
    """Scaled (lo, hi) for the guarded 2nd-order formula:
      u_hat2^guard(k) = u0 + sgn*k*alpha  if |k*alpha| < u0/2,  else u0.
    Returns (lo, hi, is_guarded_branch_possible).
    """
    al_abs_hi = max(abs(co['al_lo']), abs(co['al_hi']))
    al_abs_lo = 0 if co['al_lo'] <= 0 <= co['al_hi'] else min(abs(co['al_lo']), abs(co['al_hi']))
    u0_half_lo = co['u0_lo'] >> 1
    u0_half_hi = H.div_up(co['u0_hi'], 2)
    h2_lo, h2_hi = uhat2_interval(co, sgn, ka_s, kb_s)
    if H.div_up(kb_s * al_abs_hi, SCALE) < u0_half_lo:
        return (h2_lo, h2_hi, False)
    if H.div_dn(ka_s * al_abs_lo, SCALE) >= u0_half_hi:
        return (co['u0_lo'], co['u0_hi'], True)
    # Straddles the guard threshold: hull of u0 and uhat2 (bounded below by 0.5*u0_lo!)
    return (min(co['u0_lo'], max(u0_half_lo, h2_lo)), max(co['u0_hi'], h2_hi), True)


def u_from_e_bracket(data, sgn, e_lo, e_hi):
    """Since e_S(k) = k / |g_S(e_S(k))|, e_S(k) in [e_lo, e_hi] implies
    u_S(k) = e_S(k)/k = 1 / |g_S(e_S(k))| in [1/max|g_S|, 1/min|g_S|]!
    Much tighter than dividing e_lo/k_hi when k varies over an interval [ka, kb].
    """
    wd = H.poly_eval_interval(data['ws'], data['Bw_hi'], data['T_lo'], data['m_hi'], sgn, e_lo, e_hi)
    g_lo, g_hi = H.d_mag_lo(wd), H.d_mag_hi(wd)
    if g_lo <= 0:
        return None
    return (H.div_dn(SCALE * SCALE, g_hi), H.div_up(SCALE * SCALE, g_lo))


def cert_line_dir(idx, sgn, do_uniform=True):
    """Fully self-contained certificate for one grid line-direction."""
    Rm = R.rational_matrix(R.rows[idx]['Zh'])
    D = R.Data(Rm)
    Zf = R.as_float(D.R)
    Zd = H.zh_to_idisc(Rm)
    data = {S: H.ray_taylor_data(Zd, S, N=N_SERIES, Rp_num=RP_NUM, Rp_den=RP_DEN) for S in SETS}
    co = {S: set_coeffs(data[S]) for S in SETS}
    if any(c is None for c in co.values()):
        return dict(ok=False, why='c_S=0')
    Sst = max(SETS, key=lambda S: co[S]['c_lo'])
    Lam_f = R.ray_limit(Zf, Sst, sgn, float(K1), hi=0.06) * 1.003
    if sgn < 0:
        Lam_f = max(Lam_f, float(K1) / (co[Sst]['c_lo'] / SCALE) * 1.003)
    Lam = F(math.ceil(Lam_f * 1e8), 10 ** 8)
    th = R.theorem_split(D, Lam, sgn, 240)
    if th is None or th['rmax'] > RCAP:
        return dict(ok=False, why="Theorem A'")
    Lam_s = H.q_dn(Lam)
    if any(Lam_s >= data[S]['T_lo'] for S in SETS):
        return dict(ok=False, why='Lam>=T')
    out = dict(ok=True, Sst=Sst, n=th['n'], pt={}, unif=None, orig_diff=False)
    # 1. Pointwise certifications at B = 1 V, s in {220, 230, 240} V (BOTH original & guarded formula!)
    for s, kf in K_POINTS:
        k_s = H.q_dn(kf)
        k_hi = H.q_up(kf)
        u2 = {S: uhat2_interval(co[S], sgn, k_s, k_hi) for S in SETS}
        u2g = {S: uhat2_guard_interval(co[S], sgn, k_s, k_hi) for S in SETS}
        u3 = {S: uhat3_interval(co[S], sgn, k_s, k_hi) for S in SETS}
        active_so = [S for S in SETS if u2[S][1] > 0]
        active_to = [S for S in SETS if u3[S][1] > 0]
        u_lo_map, u_hi_map = {}, {}
        b_st = certify_first_root_bracket(data[Sst], sgn, k_s, Lam_s)
        if b_st is None:
            return dict(ok=False, why='bracket Sst at %d' % s)
        b_st_hi = certify_first_root_bracket(data[Sst], sgn, k_hi, Lam_s)
        if b_st_hi is None:
            return dict(ok=False, why='bracket Sst hi at %d' % s)
        u_lo_map[Sst] = H.div_dn(b_st[0] * SCALE, k_hi)
        u_hi_map[Sst] = H.div_up(b_st_hi[1] * SCALE, k_s)
        E_ub_k = b_st_hi[1]
        comp = [Sst]
        for S in SETS:
            if S == Sst:
                continue
            if clear_up_to(data[S], sgn, k_s, min(Lam_s, E_ub_k)):
                continue
            bs_lo = certify_first_root_bracket(data[S], sgn, k_s, Lam_s)
            bs_hi = certify_first_root_bracket(data[S], sgn, k_hi, Lam_s)
            if bs_lo is None or bs_hi is None:
                return dict(ok=False, why='bracket %s at %d' % (S, s))
            u_lo_map[S] = H.div_dn(bs_lo[0] * SCALE, k_hi)
            u_hi_map[S] = H.div_up(bs_hi[1] * SCALE, k_s)
            comp.append(S)
        if any(u2[S][0] <= 0 or u2g[S][2] for S in comp):
            return dict(ok=False, why='comp uhat2<=0/guard at %d' % s)
        if any(u3[S][0] <= 0 for S in comp):
            return dict(ok=False, why='comp uhat3<=0 at %d' % s)
        Estar_lo = min(u_lo_map[S] for S in comp)
        Estar_hi = min(u_hi_map[S] for S in comp)
        pos_so = [S for S in active_so if u2[S][0] > 0]
        if not pos_so or any(u2[S][0] <= 0 < u2[S][1] for S in active_so):
            return dict(ok=False, why='ambiguous sign uhat2 at %d' % s)
        pos_to = [S for S in active_to if u3[S][0] > 0]
        if not pos_to or any(u3[S][0] <= 0 < u3[S][1] for S in active_to):
            return dict(ok=False, why='ambiguous sign uhat3 at %d' % s)
        Eso_lo = min(u2[S][0] for S in pos_so)
        Eso_hi = min(u2[S][1] for S in pos_so)
        Eto_lo = min(u3[S][0] for S in pos_to)
        Eto_hi = min(u3[S][1] for S in pos_to)
        win_so = [S for S in pos_so if u2[S][0] <= Eso_hi]
        win_sog = [S for S in SETS if u2g[S][0] <= min(u2g[T][1] for T in SETS)]
        if set(win_so) != set(win_sog) or any(u2g[S][2] for S in win_sog):
            out['orig_diff'] = True
        win_st = [S for S in comp if u_lo_map[S] <= Estar_hi]
        win_to = [S for S in pos_to if u3[S][0] <= Eto_hi]
        r2_lo, r2_hi = ratio_bracket(Eso_lo, Eso_hi, Estar_lo, Estar_hi)
        if all(S in u_hi_map for S in win_so):
            r2_lo = max(r2_lo, min(ratio_bracket(u2[S][0], u2[S][1], u_lo_map[S], u_hi_map[S])[0] for S in win_so))
        if all(S in u2 for S in win_st):
            r2_hi = min(r2_hi, max(ratio_bracket(u2[S][0], u2[S][1], u_lo_map[S], u_hi_map[S])[1] for S in win_st))
        r3_lo, r3_hi = ratio_bracket(Eto_lo, Eto_hi, Estar_lo, Estar_hi)
        if all(S in u_hi_map for S in win_to):
            r3_lo = max(r3_lo, min(ratio_bracket(u3[S][0], u3[S][1], u_lo_map[S], u_hi_map[S])[0] for S in win_to))
        if all(S in u3 for S in win_st):
            r3_hi = min(r3_hi, max(ratio_bracket(u3[S][0], u3[S][1], u_lo_map[S], u_hi_map[S])[1] for S in win_st))
        if r2_lo > r2_hi or r3_lo > r3_hi:
            return dict(ok=False, why='empty ratio bracket at %d' % s)
        out['pt'][s] = dict(r2=(r2_lo, r2_hi), r3=(r3_lo, r3_hi), win_st=win_st)

    # 2. Uniform-in-k certification of E_so^guard over ALL k in (0, K1] (every B <= 1 V and s in [220, 240] V!)
    if do_uniform:
        K1_s = H.q_up(K1)
        cuts = [0, H.div_up(K1_s, 4), H.div_up(K1_s, 2), H.div_up(3 * K1_s, 4), K1_s]
        unif_lo = SCALE
        unif_hi = -SCALE
        # (a) (0, cuts[1]]: exact O(k^2) lemma on Sst and any possibly-competing set; clear tiny-|c| sets
        kb_s = cuts[1]
        zinfo = {Sst: uniform_zero_bound_set(data[Sst], co[Sst], sgn, kb_s, Lam_s)}
        if zinfo[Sst] is None:
            cuts = [0, H.div_up(K1_s, 8), H.div_up(K1_s, 4), H.div_up(K1_s, 2), H.div_up(3 * K1_s, 4), K1_s]
            kb_s = cuts[1]
            zinfo = {Sst: uniform_zero_bound_set(data[Sst], co[Sst], sgn, kb_s, Lam_s)}
        if zinfo[Sst] is None:
            return dict(ok=False, why='uniform zero bound Sst')
        u2g_z = {S: uhat2_guard_interval(co[S], sgn, 0, kb_s) for S in SETS}
        if u2g_z[Sst][2]:
            return dict(ok=False, why='unif zero guard hit Sst')
        kb2_s = H.div_up(kb_s * kb_s, SCALE)
        E_ub_z = min(Lam_s, H.div_up(kb_s * zinfo[Sst]['u_hi'], SCALE))
        u_st_err = H.div_up(zinfo[Sst]['C_hi'] * kb2_s, SCALE)
        u_st_hi_z = u2g_z[Sst][1] + u_st_err
        w_min_st = H.div_dn(SCALE * SCALE, u_st_hi_z)
        comp_z = [Sst]
        for S in SETS:
            if S == Sst:
                continue
            wd = H.poly_eval_interval(data[S]['ws'], data[S]['Bw_hi'], data[S]['T_lo'], data[S]['m_hi'], sgn, 0, E_ub_z)
            if H.d_mag_hi(wd) < w_min_st and u2g_z[S][0] > u2g_z[Sst][1]:
                continue
            zi = uniform_zero_bound_set(data[S], co[S], sgn, kb_s, Lam_s)
            if zi is None or u2g_z[S][2]:
                return dict(ok=False, why='uniform zero bound/guard ' + str(S))
            zinfo[S] = zi
            comp_z.append(S)
        for S in comp_z:
            err_k = H.div_up(zinfo[S]['C_hi'] * kb2_s, SCALE)
            rel_err = H.div_up(err_k * SCALE, zinfo[S]['u_lo'])
            unif_lo = min(unif_lo, -rel_err)
            unif_hi = max(unif_hi, rel_err)
        # (b) Subintervals [cuts[m], cuts[m+1]] using exact u_S = 1 / |g_S([e_a, e_b])| (tight!)
        stack = [(cuts[m], cuts[m + 1], 0) for m in range(1, len(cuts) - 1)]
        while stack:
            ka_s, kb_s, dep = stack.pop()
            u2g = {S: uhat2_guard_interval(co[S], sgn, ka_s, kb_s) for S in SETS}
            Eso_lo = min(u2g[S][0] for S in SETS)
            Eso_hi = min(u2g[S][1] for S in SETS)
            b_st_a = certify_first_root_bracket(data[Sst], sgn, ka_s, Lam_s, it_bis=10)
            b_st_b = certify_first_root_bracket(data[Sst], sgn, kb_s, Lam_s, it_bis=10)
            if b_st_a is None or b_st_b is None:
                return dict(ok=False, why='unif bracket Sst')
            u_st = u_from_e_bracket(data[Sst], sgn, b_st_a[0], b_st_b[1])
            if u_st is None:
                return dict(ok=False, why='unif u_st')
            u_lo_map, u_hi_map = {Sst: u_st[0]}, {Sst: u_st[1]}
            comp = [Sst]
            need_split = False
            for S in SETS:
                if S == Sst:
                    continue
                if clear_up_to(data[S], sgn, ka_s, min(Lam_s, b_st_b[1])):
                    continue
                ba = certify_first_root_bracket(data[S], sgn, ka_s, Lam_s, it_bis=10)
                if ba is None:
                    if dep < 5:
                        need_split = True
                        break
                    return dict(ok=False, why='unif bracket ' + str(S))
                # If S wins E*(k) for some k in [ka, kb], then ba[0] <= e_S(k) <= e_Sst(k) <= b_st_b[1]!
                e_hi_eff = b_st_b[1]
                if ba[0] > e_hi_eff:
                    continue  # S strictly cannot win E*(k) on [ka, kb]!
                uS = u_from_e_bracket(data[S], sgn, ba[0], e_hi_eff)
                if uS is None:
                    return dict(ok=False, why='unif uS')
                u_lo_map[S] = uS[0]
                bb = certify_first_root_bracket(data[S], sgn, kb_s, Lam_s, it_bis=10)
                if bb is not None:
                    uS2 = u_from_e_bracket(data[S], sgn, ba[0], bb[1])
                    if uS2 is not None:
                        u_lo_map[S], u_hi_map[S] = uS2
                comp.append(S)
            if need_split:
                km = (ka_s + kb_s) >> 1
                stack.append((ka_s, km, dep + 1))
                stack.append((km, kb_s, dep + 1))
                continue
            if any(u2g[S][2] for S in comp):
                return dict(ok=False, why='unif comp guard hit')
            Estar_lo = min(u_lo_map[S] for S in comp)
            Estar_hi = min(u_hi_map.values())
            win_so = [S for S in SETS if u2g[S][0] <= Eso_hi]
            win_st = [S for S in comp if u_lo_map[S] <= Estar_hi]
            if any(u2g[S][2] for S in win_so):
                return dict(ok=False, why='unif win_so guard hit')
            # For upper bound on E_so/E* - 1, if we need a tighter bound when dep < 3:
            r_lo, r_hi = ratio_bracket(Eso_lo, Eso_hi, Estar_lo, Estar_hi)
            if all(S in u_hi_map for S in win_so):
                r_lo = max(r_lo, min(H.div_dn(u2g[S][0] * SCALE, u_hi_map[S]) - SCALE for S in win_so))
            if all(S in u2g for S in win_st):
                r_hi = min(r_hi, max(H.div_up(u2g[S][1] * SCALE, u_lo_map[S]) - SCALE for S in win_st))
            # If u_lo_map[S] came from ba..b_st_b[1] and is slightly loose, or interval width is wide, split!
            if dep < 2 and (r_hi > H.div_up(30 * SCALE, 10000) or r_lo < -H.div_up(20 * SCALE, 1000)):
                km = (ka_s + kb_s) >> 1
                stack.append((ka_s, km, dep + 1))
                stack.append((km, kb_s, dep + 1))
                continue
            unif_lo = min(unif_lo, r_lo)
            unif_hi = max(unif_hi, r_hi)
        out['unif'] = (unif_lo, unif_hi)
    return out


def delta_mvt_rel_bound(data, co, sgn, ka_s, kb_s, e_lo, e_hi, Lam_s, it_bis=18):
    """Exact MVT slope-cancellation bound on u_hat2(S, k) / u_S(k) - 1 over ALL k in [ka_s, kb_s].
    Cancels the linear slope sgn*alpha identically using delta_S(k) = u_S(k) - u_hat2(S, k):
      u_S'(k) = -f'(e_S) / (f(e_S) * (2 f(e_S) + e_S f'(e_S))),  where f(lam) = |w_S(sgn*lam)/lam|^2.
    Requires 2 f(lam) + lam f'(lam) > 0 on [e_lo, e_hi] (guarantees F(lam)=lam*sqrt(f(lam)) strictly
    increasing and differentiable on [e_lo, e_hi]). Returns (r_lo, r_hi) scaled, or None.
    """
    ws, Bw_hi, T_lo, m_hi = data['ws'], data['Bw_hi'], data['T_lo'], data['m_hi']
    if e_hi >= T_lo or e_lo < 0 or e_lo > e_hi:
        return None
    # Bound f(lam) and f'(lam) on [e_lo, e_hi]
    gd = H.poly_eval_interval(ws, Bw_hi, T_lo, m_hi, sgn, e_lo, e_hi)
    glo, ghi = H.d_mag_lo(gd), H.d_mag_hi(gd)
    if glo <= 0:
        return None
    f_lo = H.div_dn(glo * glo, SCALE)
    f_hi = H.div_up(ghi * ghi, SCALE)
    fp_lo, fp_hi = H.deriv_abs2_div_lam2_interval(data, sgn, e_lo, e_hi)
    # 2 f + lam f' > 0 on [e_lo, e_hi]
    efp_lo = H.div_dn(e_hi * fp_lo, SCALE) if fp_lo < 0 else H.div_dn(e_lo * fp_lo, SCALE)
    den_in_lo = 2 * f_lo + efp_lo
    if den_in_lo <= 0:
        return None
    efp_hi = H.div_up(e_hi * fp_hi, SCALE) if fp_hi >= 0 else H.div_up(e_lo * fp_hi, SCALE)
    den_in_hi = 2 * f_hi + efp_hi
    den_lo = H.div_dn(f_lo * den_in_lo, SCALE)
    den_hi = H.div_up(f_hi * den_in_hi, SCALE)
    if den_lo <= 0:
        return None
    # u_S'(k) = -f' / (f * (2f + e f')) in [up_lo, up_hi]
    n_lo, n_hi = -fp_hi, -fp_lo
    up_lo = H.div_dn(n_lo * SCALE, den_hi if n_lo >= 0 else den_lo)
    up_hi = H.div_up(n_hi * SCALE, den_lo if n_hi >= 0 else den_hi)
    al_lo, al_hi = (co['al_lo'], co['al_hi']) if sgn > 0 else (-co['al_hi'], -co['al_lo'])
    dp_lo = up_lo - al_hi
    dp_hi = up_hi - al_lo
    dp_abs = max(abs(dp_lo), abs(dp_hi))
    # Evaluate delta_S(km) at midpoint km
    km_s = (ka_s + kb_s) >> 1
    h_s = max(km_s - ka_s, kb_s - km_s)
    bm = certify_first_root_bracket(data, sgn, km_s, Lam_s, it_bis=it_bis)
    if bm is None or not (e_lo <= bm[0] and bm[1] <= e_hi):
        return None
    um = u_from_e_bracket(data, sgn, bm[0], bm[1])
    if um is None:
        return None
    h2m_lo, h2m_hi = uhat2_interval(co, sgn, km_s, km_s)
    dm_lo = um[0] - h2m_hi
    dm_hi = um[1] - h2m_lo
    mvt_err = H.div_up(dp_abs * h_s, SCALE)
    d_lo = dm_lo - mvt_err
    d_hi = dm_hi + mvt_err
    # u_S(k) in [1/ghi, 1/glo] on [ka_s, kb_s]
    u_lo = H.div_dn(SCALE * SCALE, ghi)
    u_hi = H.div_up(SCALE * SCALE, glo)
    num_lo, num_hi = -d_hi, -d_lo
    r_lo = H.div_dn(num_lo * SCALE, u_hi if num_lo >= 0 else u_lo)
    r_hi = H.div_up(num_hi * SCALE, u_lo if num_hi >= 0 else u_hi)
    return (r_lo, r_hi)


def cert_line_dir_tight_unif(idx, sgn, target_hi_bps=5, target_lo_bps=172, max_dep=6):
    """Tightened uniform-in-k certification of E_so^guard/E* - 1 over ALL k in (0, K1].
    Uses exact order-3 remainder cancellation (uniform_zero_bound_order3) near k = 0
    and exact MVT slope-cancellation (delta_mvt_rel_bound) on [kb, K1].
    """
    Rm = R.rational_matrix(R.rows[idx]['Zh'])
    D = R.Data(Rm)
    Zf = R.as_float(D.R)
    Zd = H.zh_to_idisc(Rm)
    data = {S: H.ray_taylor_data(Zd, S, N=N_SERIES, Rp_num=RP_NUM, Rp_den=RP_DEN) for S in SETS}
    co = {S: set_coeffs(data[S]) for S in SETS}
    if any(c is None for c in co.values()):
        return dict(ok=False, why='c_S=0')
    Sst = max(SETS, key=lambda S: co[S]['c_lo'])
    Lam_f = R.ray_limit(Zf, Sst, sgn, float(K1), hi=0.06) * 1.003
    if sgn < 0:
        Lam_f = max(Lam_f, float(K1) / (co[Sst]['c_lo'] / SCALE) * 1.003)
    Lam = F(math.ceil(Lam_f * 1e8), 10 ** 8)
    th = R.theorem_split(D, Lam, sgn, 240)
    if th is None or th['rmax'] > RCAP:
        return dict(ok=False, why="Theorem A'")
    Lam_s = H.q_dn(Lam)
    if any(Lam_s >= data[S]['T_lo'] for S in SETS):
        return dict(ok=False, why='Lam>=T')
    K1_s = H.q_up(K1)
    tgt_hi = H.div_up(target_hi_bps * SCALE, 10000)
    tgt_lo = H.div_up(target_lo_bps * SCALE, 10000)

    # (a) Choose smallest power-of-two fraction kb = K1 / 2^m in {4, 8, 16, 32} where order-3 bound meets target
    chosen = None
    kb_used = None
    for div in (4, 8, 16, 32):
        kb_s = H.div_up(K1_s, div)
        z_st = uniform_zero_bound_order3(data[Sst], co[Sst], sgn, kb_s, Lam_s)
        if z_st is None:
            continue
        u2g_z = {S: uhat2_guard_interval(co[S], sgn, 0, kb_s) for S in SETS}
        if u2g_z[Sst][2]:
            continue
        zinfo = {Sst: z_st}
        u_st_hi_z = min(z_st['u_hi'], u2g_z[Sst][1] + z_st['d_hi'])
        E_ub_z = min(Lam_s, H.div_up(kb_s * u_st_hi_z, SCALE))
        w_min_st = H.div_dn(SCALE * SCALE, u_st_hi_z)
        comp_z = [Sst]
        ok_z = True
        for S in SETS:
            if S == Sst:
                continue
            wd = H.poly_eval_interval(data[S]['ws'], data[S]['Bw_hi'], data[S]['T_lo'], data[S]['m_hi'], sgn, 0, E_ub_z)
            if H.d_mag_hi(wd) < w_min_st and u2g_z[S][0] > u2g_z[Sst][1]:
                continue
            zi = uniform_zero_bound_order3(data[S], co[S], sgn, kb_s, Lam_s)
            if zi is None or u2g_z[S][2]:
                ok_z = False
                break
            zinfo[S] = zi
            comp_z.append(S)
        if not ok_z:
            continue
        zlo, zhi = SCALE, -SCALE
        for S in comp_z:
            zi = zinfo[S]
            # u_hat2 / u - 1 = -(u - u_hat2) / u in [-d_hi / u_lo, -d_lo / u_lo] (since d_lo <= 0 <= d_hi)
            rlo_s = -H.div_up(zi['d_hi'] * SCALE, zi['u_lo'])
            rhi_s = -H.div_dn(zi['d_lo'] * SCALE, zi['u_lo'])
            zlo = min(zlo, rlo_s)
            zhi = max(zhi, rhi_s)
        chosen = (zlo, zhi)
        kb_used = kb_s
        if (zhi <= tgt_hi and zlo >= -tgt_lo) or div == 32:
            break
    if chosen is None:
        return dict(ok=False, why='uniform order-3 zero bound failed')
    unif_lo, unif_hi = chosen

    # (b) Adaptive cover of [kb_used, K1]
    cuts = [kb_used]
    for m in (4, 2, 1):
        c_pt = K1_s if m == 1 else H.div_up(K1_s, m)
        if c_pt > cuts[-1]:
            cuts.append(c_pt)
    if cuts[-1] < K1_s:
        cuts.append(K1_s)
    stack = [(cuts[m], cuts[m + 1], 0) for m in range(len(cuts) - 1)]
    splits = 0
    while stack:
        ka_s, kb_s, dep = stack.pop()
        it_bis = 10 if dep < 3 else 14
        u2g = {S: uhat2_guard_interval(co[S], sgn, ka_s, kb_s) for S in SETS}
        Eso_lo = min(u2g[S][0] for S in SETS)
        Eso_hi = min(u2g[S][1] for S in SETS)
        b_st_a = certify_first_root_bracket(data[Sst], sgn, ka_s, Lam_s, it_bis=it_bis)
        b_st_b = certify_first_root_bracket(data[Sst], sgn, kb_s, Lam_s, it_bis=it_bis)
        if b_st_a is None or b_st_b is None:
            return dict(ok=False, why='unif bracket Sst')
        u_st = u_from_e_bracket(data[Sst], sgn, b_st_a[0], b_st_b[1])
        if u_st is None:
            return dict(ok=False, why='unif u_st')
        u_lo_map, u_hi_map = {Sst: u_st[0]}, {Sst: u_st[1]}
        e_map = {Sst: (b_st_a[0], b_st_b[1])}
        comp = [Sst]
        need_split = False
        for S in SETS:
            if S == Sst:
                continue
            if clear_up_to(data[S], sgn, ka_s, min(Lam_s, b_st_b[1])):
                continue
            ba = certify_first_root_bracket(data[S], sgn, ka_s, Lam_s, it_bis=it_bis)
            if ba is None:
                if dep < max_dep:
                    need_split = True
                    break
                return dict(ok=False, why='unif bracket ' + str(S))
            e_hi_eff = b_st_b[1]
            if ba[0] > e_hi_eff:
                continue
            uS = u_from_e_bracket(data[S], sgn, ba[0], e_hi_eff)
            if uS is None:
                return dict(ok=False, why='unif uS')
            u_lo_map[S] = uS[0]
            e_map[S] = (ba[0], e_hi_eff)
            bb = certify_first_root_bracket(data[S], sgn, kb_s, Lam_s, it_bis=it_bis)
            if bb is not None:
                uS2 = u_from_e_bracket(data[S], sgn, ba[0], bb[1])
                if uS2 is not None:
                    u_lo_map[S], u_hi_map[S] = uS2
                    e_map[S] = (ba[0], bb[1])
            comp.append(S)
        if need_split:
            km = (ka_s + kb_s) >> 1
            if km <= ka_s or km >= kb_s:
                return dict(ok=False, why='unif split exhausted')
            splits += 1
            stack.append((ka_s, km, dep + 1))
            stack.append((km, kb_s, dep + 1))
            continue
        if any(u2g[S][2] for S in comp):
            return dict(ok=False, why='unif comp guard hit')
        Estar_lo = min(u_lo_map[S] for S in comp)
        Estar_hi = min(u_hi_map.values())
        win_so = [S for S in SETS if u2g[S][0] <= Eso_hi]
        win_st = [S for S in comp if u_lo_map[S] <= Estar_hi]
        if any(u2g[S][2] for S in win_so):
            return dict(ok=False, why='unif win_so guard hit')
        r_lo, r_hi = ratio_bracket(Eso_lo, Eso_hi, Estar_lo, Estar_hi)
        delta_rel = {}
        for S in set(win_so) | set(win_st):
            if S in e_map and S in u_hi_map:
                dr = delta_mvt_rel_bound(data[S], co[S], sgn, ka_s, kb_s, e_map[S][0], e_map[S][1], Lam_s, it_bis=max(it_bis, 18))
                if dr is not None:
                    delta_rel[S] = dr
        if all(S in u_hi_map for S in win_so):
            r_lo = max(r_lo, min(H.div_dn(u2g[S][0] * SCALE, u_hi_map[S]) - SCALE for S in win_so))
        if all(S in delta_rel for S in win_so):
            r_lo = max(r_lo, min(delta_rel[S][0] for S in win_so))
        if all(S in u2g for S in win_st):
            r_hi = min(r_hi, max(H.div_up(u2g[S][1] * SCALE, u_lo_map[S]) - SCALE for S in win_st))
        if all(S in delta_rel for S in win_st):
            r_hi = min(r_hi, max(delta_rel[S][1] for S in win_st))
        if r_lo > r_hi:
            return dict(ok=False, why='unif empty ratio')
        if dep < max_dep and ((r_hi > tgt_hi and r_hi > unif_hi) or (r_lo < -tgt_lo and r_lo < unif_lo)):
            km = (ka_s + kb_s) >> 1
            if km > ka_s and km < kb_s:
                splits += 1
                stack.append((ka_s, km, dep + 1))
                stack.append((km, kb_s, dep + 1))
                continue
        unif_lo = min(unif_lo, r_lo)
        unif_hi = max(unif_hi, r_hi)
    return dict(ok=True, Sst=Sst, n=th['n'], unif=(unif_lo, unif_hi), kb_used=kb_used, splits=splits)


def grid_worker(idx):
    return idx, {sgn: cert_line_dir(idx, sgn, do_uniform=True) for sgn in (1, -1)}


def tight_unif_worker(task):
    idx, hi_bps, lo_bps, max_dep = task
    return idx, {sgn: cert_line_dir_tight_unif(idx, sgn, hi_bps, lo_bps, max_dep) for sgn in (1, -1)}


def float_check_line(idx):
    """Independent floating-point ground truth for sanity checking certificates."""
    Zh = R.rows[idx]['Zh']
    v = [sum(Zh[i][j] * R.U[i] for i in range(3)) for j in range(3)]
    c = [R.U[j] * v[j] for j in range(3)]
    out = {}
    for s, kf in K_POINTS:
        k = float(kf)
        for sgn in (1, -1):
            E = min(R.ray_limit(Zh, S, sgn, k, hi=0.06) for S in SETS)
            est = 1e9
            for S in SETS:
                cS = sum(c[j] for j in S)
                y = [sum(Zh[l][m] * R.U[m] for m in S) for l in range(3)]
                w2 = -2 * sum(v[l] * R.U[l] ** 2 * y[l].conjugate() for l in S)
                gS = -(cS.conjugate() * w2).real
                e2 = (k / abs(cS)) * (1 + sgn * k * gS / (2 * abs(cS) ** 3))
                if e2 > 0:
                    est = min(est, e2)
            out[(s, sgn)] = est / E - 1
    return out


def summarise_grid(res, idxs):
    idxs = list(idxs)
    nd = 2 * len(idxs)
    ok_n = sum(1 for i in idxs for sgn in (1, -1) if res[i][sgn]['ok'])
    fails = [(i, sgn, res[i][sgn].get('why')) for i in idxs for sgn in (1, -1) if not res[i][sgn]['ok']]
    check("G1 all %d line-directions certified (Theorem A' + 2nd/3rd-order + uniform B<=1 V, 220-240 V)" % nd,
          ok_n == nd, "%d/%d; fails=%s" % (ok_n, nd, fails[:10]))
    if ok_n < nd:
        return
    print("\n--- Certified E_so / E* - 1 and E_to / E* - 1 at B = 1 V ---")
    for s in (220, 230, 240):
        for sgn in (1, -1):
            dn = "exports" if sgn > 0 else "imports"
            r2lo, i2lo = min((res[i][sgn]['pt'][s]['r2'][0], i) for i in idxs)
            r2hi, i2hi = max((res[i][sgn]['pt'][s]['r2'][1], i) for i in idxs)
            r3lo, i3lo = min((res[i][sgn]['pt'][s]['r3'][0], i) for i in idxs)
            r3hi, i3hi = max((res[i][sgn]['pt'][s]['r3'][1], i) for i in idxs)
            print("  %d V %s: 2nd-order [%s%% (L%d), %s%% (L%d)] | 3rd-order [%s%% (L%d), %s%% (L%d)]" % (
                s, dn,
                H.dec_dn(r2lo * 100, 4), i2lo, H.dec_up(r2hi * 100, 4), i2hi,
                H.dec_dn(r3lo * 100, 4), i3lo, H.dec_up(r3hi * 100, 4), i3hi))
    print("\n--- Certified UNIFORM E_so / E* - 1 over ALL B <= 1 V and s in [220, 240] V ---")
    for sgn in (1, -1):
        dn = "exports" if sgn > 0 else "imports"
        ulo, iulo = min((res[i][sgn]['unif'][0], i) for i in idxs)
        uhi, iuhi = max((res[i][sgn]['unif'][1], i) for i in idxs)
        print("  %s: [%s%% (L%d), %s%% (L%d)]" % (
            dn, H.dec_dn(ulo * 100, 4), iulo, H.dec_up(uhi * 100, 4), iuhi))
    n_diff = sum(1 for i in idxs for sgn in (1, -1) if res[i][sgn].get('orig_diff'))
    print("  Lines where original unguarded E_so differs from guarded E_so^guard at B=1 V (220/230/240 V): %d" % n_diff)
    print("\n--- By line type at 220 V, B = 1 V (2nd-order formula) ---")
    kinds = {}
    for i in idxs:
        row = R.rows[i]
        key = (row['kind'], row['earthed'])
        kk = kinds.setdefault(key, [0, SCALE, -SCALE, SCALE, -SCALE])
        kk[0] += 1
        kk[1] = min(kk[1], res[i][1]['pt'][220]['r2'][0])
        kk[2] = max(kk[2], res[i][1]['pt'][220]['r2'][1])
        kk[3] = min(kk[3], res[i][-1]['pt'][220]['r2'][0])
        kk[4] = max(kk[4], res[i][-1]['pt'][220]['r2'][1])
    for key in sorted(kinds):
        n, el, eh, il, ih = kinds[key]
        print("  %-7s earthed=%-5s lines %5d  exp [%s%%, %s%%]  imp [%s%%, %s%%]" % (
            key[0], key[1], n,
            H.dec_dn(el * 100, 3), H.dec_up(eh * 100, 3),
            H.dec_dn(il * 100, 3), H.dec_up(ih * 100, 3)))
    # Safe downward factor for 2nd-order and 3rd-order formulas:
    max_over2 = max(res[i][sgn]['pt'][s]['r2'][1] for i in idxs for sgn in (1, -1) for s in (220, 230, 240))
    max_over2_u = max(res[i][sgn]['unif'][1] for i in idxs for sgn in (1, -1))
    max_over3 = max(res[i][sgn]['pt'][s]['r3'][1] for i in idxs for sgn in (1, -1) for s in (220, 230, 240))
    print("\nMax certified overstatement: 2nd-order B=1 V: %s%%; 2nd-order uniform B<=1 V: %s%%; 3rd-order B=1 V: %s%%" % (
        H.dec_up(max_over2 * 100, 5), H.dec_up(max_over2_u * 100, 5), H.dec_up(max_over3 * 100, 5)))
    # Partitions
    ns = {}
    for i in idxs:
        for sgn in (1, -1):
            ns[res[i][sgn]['n']] = ns.get(res[i][sgn]['n'], 0) + 1
    print("Theorem A' partitions:", sorted(ns.items()))


def parts():
    print("Part A: holo_ray self-test + floating-point containment check", flush=True)
    ok_h = H.self_test()
    check("A1 holo_ray exact self-test", ok_h)
    rng = random.Random(20261220)
    sample = rng.sample(range(len(R.rows)), 40)
    bad = 0
    for idx in sample:
        fl = float_check_line(idx)
        for sgn in (1, -1):
            c = cert_line_dir(idx, sgn, do_uniform=True)
            if not c['ok']:
                bad += 1
                print("  NOT OK:", idx, sgn, c.get('why'))
                continue
            for s, _ in K_POINTS:
                lo, hi = c['pt'][s]['r2']
                v = fl[(s, sgn)]
                if not (lo / SCALE - 1e-7 <= v <= hi / SCALE + 1e-7):
                    bad += 1
                    print("  MISMATCH:", idx, s, sgn, v, lo / SCALE, hi / SCALE)
                ulo, uhi = c['unif']
                if not (ulo / SCALE - 1e-7 <= v <= uhi / SCALE + 1e-7):
                    bad += 1
                    print("  UNIF MISMATCH:", idx, s, sgn, v, ulo / SCALE, uhi / SCALE)
    check("A2 40 random lines: solved E_so/E*-1 lies inside certified pointwise & uniform brackets", bad == 0,
          "bad=%d" % bad)

    print("Part B: showcases (lines 2800, 4920, 1730, 9540, 27426, 27466)", flush=True)
    ok_b = True
    for idx in (2800, 4920, 1730, 9540, 27426, 27466):
        for sgn in (1, -1):
            c = cert_line_dir(idx, sgn, do_uniform=True)
            ok_b = ok_b and c['ok']
            if c['ok']:
                r2 = c['pt'][220]['r2']
                r3 = c['pt'][220]['r3']
                u = c['unif']
                print("  line %5d sgn=%+d: 2nd@220V [%s%%, %s%%] 3rd@220V [%s%%, %s%%] unif [%s%%, %s%%] win@220=%s" % (
                    idx, sgn, H.dec_dn(r2[0] * 100, 5), H.dec_up(r2[1] * 100, 5),
                    H.dec_dn(r3[0] * 100, 5), H.dec_up(r3[1] * 100, 5),
                    H.dec_dn(u[0] * 100, 5), H.dec_up(u[1] * 100, 5), c['pt'][220]['win_st']))
            else:
                print("  line %5d sgn=%+d: FAIL %s" % (idx, sgn, c.get('why')))
    check("B1 all 12 showcase line-directions certified", ok_b)

    print("Part C: 200 random lines", flush=True)
    t1 = time.time()
    s200 = rng.sample(range(len(R.rows)), 200)
    res200 = {idx: {sgn: cert_line_dir(idx, sgn, do_uniform=True) for sgn in (1, -1)} for idx in s200}
    summarise_grid(res200, s200)
    print("Done in %.1f s (Part C %.1f s)" % (time.time() - T0, time.time() - t1), flush=True)
    sys.exit(0 if all(RESULTS) else 1)


def main():
    if '--tight-unif' in sys.argv:
        ai = sys.argv.index('--tight-unif')
        out_path = sys.argv[ai + 1] if ai + 1 < len(sys.argv) and not sys.argv[ai + 1].startswith('--') else None
        nproc = int(sys.argv[sys.argv.index('--procs') + 1]) if '--procs' in sys.argv else 4
        hi_bps = int(sys.argv[sys.argv.index('--target-hi-bps') + 1]) if '--target-hi-bps' in sys.argv else 5
        lo_bps = int(sys.argv[sys.argv.index('--target-lo-bps') + 1]) if '--target-lo-bps' in sys.argv else 172
        max_dep = int(sys.argv[sys.argv.index('--max-dep') + 1]) if '--max-dep' in sys.argv else 8
        t1 = time.time()
        print("Running tightened uniform-in-k grid (%d lines, %d dirs; target=[-%dbps, +%dbps], max_dep=%d) on %d procs..." % (
            len(R.rows), 2 * len(R.rows), lo_bps, hi_bps, max_dep, nproc), flush=True)
        tasks = [(i, hi_bps, lo_bps, max_dep) for i in range(len(R.rows))]
        res = {}
        with multiprocessing.Pool(nproc) as pool:
            for k, (idx, val) in enumerate(pool.imap_unordered(tight_unif_worker, tasks, chunksize=25), 1):
                res[idx] = val
                if k % 5000 == 0 or k == len(R.rows):
                    print("  progress: %d / %d (%.1f s)" % (k, len(R.rows), time.time() - t1), flush=True)
        idxs = list(range(len(R.rows)))
        nd = 2 * len(idxs)
        ok_n = sum(1 for i in idxs for sgn in (1, -1) if res[i][sgn]['ok'])
        fails = [(i, sgn, res[i][sgn].get('why')) for i in idxs for sgn in (1, -1) if not res[i][sgn]['ok']]
        check("U1 all %d line-directions certified (order-3 tightened uniform B<=1 V, 220-240 V)" % nd,
              ok_n == nd, "%d/%d; fails=%s" % (ok_n, nd, fails[:10]))
        if ok_n == nd:
            print("\n--- Certified TIGHTENED UNIFORM E_so^guard / E* - 1 over ALL B <= 1 V and s in [220, 240] V ---")
            for sgn in (1, -1):
                dn = "exports" if sgn > 0 else "imports"
                ulo, iulo = min((res[i][sgn]['unif'][0], i) for i in idxs)
                uhi, iuhi = max((res[i][sgn]['unif'][1], i) for i in idxs)
                print("  %s: [%s%% (L%d), %s%% (L%d)]" % (
                    dn, H.dec_dn(ulo * 100, 4), iulo, H.dec_up(uhi * 100, 4), iuhi))
            max_over = max(res[i][sgn]['unif'][1] for i in idxs for sgn in (1, -1))
            max_under = min(res[i][sgn]['unif'][0] for i in idxs for sgn in (1, -1))
            tot_splits = sum(res[i][sgn]['splits'] for i in idxs for sgn in (1, -1))
            kb_dist = {}
            for i in idxs:
                for sgn in (1, -1):
                    d_lbl = "K1/%d" % round(H.q_up(K1) / res[i][sgn]['kb_used'])
                    kb_dist[d_lbl] = kb_dist.get(d_lbl, 0) + 1
            print("  Worst bounds: [%s%%, +%s%%]; total splits=%d; kb_used=%s" % (
                H.dec_dn(max_under * 100, 5), H.dec_up(max_over * 100, 5), tot_splits, sorted(kb_dist.items())))
            ns = {}
            for i in idxs:
                for sgn in (1, -1):
                    ns[res[i][sgn]['n']] = ns.get(res[i][sgn]['n'], 0) + 1
            print("  Theorem A' partitions:", sorted(ns.items()))
        if out_path:
            with open(out_path, 'wb') as f:
                pickle.dump(res, f)
            print("Saved results to %s" % out_path, flush=True)
        print("Total elapsed: %.1f s" % (time.time() - T0), flush=True)
        sys.exit(0 if all(RESULTS) else 1)
    if '--grid' in sys.argv:
        ai = sys.argv.index('--grid')
        out_path = sys.argv[ai + 1] if ai + 1 < len(sys.argv) and not sys.argv[ai + 1].startswith('--') else None
        nproc = 8
        if '--procs' in sys.argv:
            nproc = int(sys.argv[sys.argv.index('--procs') + 1])
        t1 = time.time()
        print("Running full grid (%d lines, %d line-directions) on %d processes..." % (
            len(R.rows), 2 * len(R.rows), nproc), flush=True)
        res = {}
        with multiprocessing.Pool(nproc) as pool:
            for k, (idx, val) in enumerate(pool.imap_unordered(grid_worker, range(len(R.rows)), chunksize=25), 1):
                res[idx] = val
                if k % 5000 == 0 or k == len(R.rows):
                    print("  progress: %d / %d (%.1f s)" % (k, len(R.rows), time.time() - t1), flush=True)
        summarise_grid(res, range(len(R.rows)))
        if out_path:
            with open(out_path, 'wb') as f:
                pickle.dump(res, f)
            print("Saved results to %s" % out_path, flush=True)
        print("Total elapsed: %.1f s" % (time.time() - T0), flush=True)
        sys.exit(0 if all(RESULTS) else 1)
    parts()


if __name__ == "__main__":
    main()
