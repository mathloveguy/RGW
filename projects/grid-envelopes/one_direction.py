#!/usr/bin/env python3
"""ONE_DIRECTION checker: explicit fixed-bound one-direction theorem for R16's
first-order rule, uniform-in-k certification of all 28,320 grid lines (incl.
the 1,320 / 1,263 / 1,185 one-direction failures), at-most-one crossing proof
as B grows from 0 to 1 V, and sharpness test against FIRST_ORDER_BOTH's 40
double-failure racks.

Standard library only. Uses return_split.py (Theorem A'), holo_ray.py (exact
96-bit scaled-integer discs), and second_order_cert.py (set_coeffs,
certify_first_root_bracket, clear_up_to, uniform_zero_bound_set).

Usage:
  python3 one_direction.py                  # Parts A, B (showcases + double-failure racks), C (200 random)
  python3 one_direction.py --grid [--procs N] [--out path.pkl]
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
import second_order_cert as SO  # noqa: E402

SETS = R.SETS
SHIFT, SCALE = H.SHIFT, H.SCALE
K1 = F(3, 220)
K230 = F(3, 230)
K240 = F(3, 240)
RCAP = 1 - F(200, 220)
RP_NUM, RP_DEN = 21, 50
N_SERIES = 14
T0 = time.time()
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print("%s %s%s" % ("PASS" if ok else "FAIL", name, (": " + detail) if detail else ""), flush=True)


def rem_C_for_N(data, co, sgn, k_s, Lam_s, N_use):
    """Closed-form upper bound eta_{S,sgn} = C_S * k^3 on |e_{S,sgn}(k) - (x_S - sgn*k^2*rho_S)|
    using ONLY Taylor terms a_1..a_{N_use} and the Cauchy tail (no bisection, no root-finding!).
    If N_use == 2, uses pure 2nd-order a_1, a_2 + Cauchy tail beyond N=2 (pure closed-form!).
    """
    A_lo, A_hi = co['A_lo'], co['A_hi']
    p_lo, p_hi = (co['p_lo'], co['p_hi']) if sgn > 0 else (-co['p_hi'], -co['p_lo'])
    L_s = min(Lam_s, H.div_up(k_s * co['u0_hi'] * 13, 10 * SCALE))
    if L_s >= data['T_lo'] or L_s <= 0:
        return None
    # Bound |R_2(tau)| on |tau| <= L_s using truncated series up to N_use + Cauchy tail beyond N_use!
    sub = dict(data, N=N_use, ws=data['ws'][:N_use], m_hi=data['m_hi'][:N_use])
    G_s = H.rem_tail_hi(sub, 2, L_s)
    a1_hi, a2_hi = data['m_hi'][0], data['m_hi'][1]
    a2sq_lo = H.div_dn(H.d_mag_lo(data['ws'][1]) ** 2, SCALE)
    a2sq_hi = H.div_up(a2_hi * a2_hi, SCALE)
    cross_hi = 2 * H.div_up((a1_hi + H.div_up(L_s * a2_hi, SCALE)) * G_s, SCALE)
    L2G2_hi = H.div_up(H.div_up(L_s * L_s, SCALE) * H.div_up(G_s * G_s, SCALE), SCALE)
    Q_lo = a2sq_lo - cross_hi
    Q_hi = a2sq_hi + cross_hi + L2G2_hi
    pL_lo = H.div_dn(p_lo * L_s, SCALE) if p_lo < 0 else 0
    pL_hi = H.div_up(p_hi * L_s, SCALE) if p_hi > 0 else 0
    QL2_lo = H.div_dn(Q_lo * H.div_up(L_s * L_s, SCALE), SCALE) if Q_lo < 0 else 0
    QL2_hi = H.div_up(Q_hi * H.div_up(L_s * L_s, SCALE), SCALE) if Q_hi > 0 else 0
    f_lo = A_lo + pL_lo + QL2_lo
    f_hi = A_hi + pL_hi + QL2_hi
    if f_lo <= 0:
        return None
    sf_lo = math.isqrt(f_lo * SCALE)
    sf_hi = H.isqrt_up(f_hi * SCALE)
    # IVT: |w_S(0)| = 0 and |w_S(L_s)| > k_s => first root e_S(k) lies strictly in (0, L_s)!
    if H.div_dn(L_s * sf_lo, SCALE) <= k_s:
        wd_L = H.poly_eval_interval(sub['ws'], sub['Bw_hi'], sub['T_lo'], sub['m_hi'], sgn, L_s, L_s)
        if H.div_dn(L_s * H.d_mag_lo(wd_L), SCALE) <= k_s:
            return None
    u_lo = H.div_dn(SCALE * SCALE, sf_hi)
    u_hi = H.div_up(SCALE * SCALE, sf_lo)
    p_abs = max(abs(p_lo), abs(p_hi))
    Q_abs = max(abs(Q_lo), abs(Q_hi))
    S1_hi = H.div_up((H.div_up(p_abs * u_hi, SCALE) + H.div_up(k_s * H.div_up(H.div_up(u_hi * u_hi, SCALE) * Q_abs, SCALE), SCALE)) * SCALE, A_lo)
    s_max = H.div_up(S1_hi * k_s, SCALE)
    if s_max >= (SCALE >> 1):
        return None
    s1m_lo = math.isqrt((SCALE - s_max) * SCALE)
    R2_hi = H.div_up((3 * SCALE + s_max) * SCALE, 4 * s1m_lo)
    U1_hi = H.div_up(S1_hi * (SCALE ** 3), 2 * co['c_lo'] * s1m_lo * (SCALE - s_max))
    # u - (u0 - sgn*p/(2 A^2) * k) = -sgn*p*k*(u - u0)/(2 A^(3/2)) - Q*k^2*u^2/(2 A^(3/2)) + r2(s)/sqrt(A),
    # with sqrt(A) = |c_S| >= c_lo/SCALE and A^(3/2) >= (A_lo/SCALE) * (c_lo/SCALE).
    term1 = H.div_up(p_abs * U1_hi * SCALE, 2 * A_lo * co['c_lo'])
    term2 = H.div_up(Q_abs * u_hi * u_hi, 2 * A_lo * co['c_lo'])
    term3 = H.div_up(R2_hi * S1_hi * S1_hi, co['c_lo'] * SCALE)
    C_hi = term1 + term2 + term3
    k2 = H.div_up(k_s * k_s, SCALE)
    k3 = H.div_up(k2 * k_s, SCALE)
    eta = H.div_up(C_hi * k3, SCALE)
    return dict(eta=eta, C_hi=C_hi, u_lo=u_lo, u_hi=u_hi)


def theorem1_check(data, co, Sst, kf, Lam_s_map, N_use):
    """Test Theorem 1's pure closed-form conditions (C1) + (C2) at fixed k = kf (no bisection!).
    Returns dict: ok, c1_ok, c2_ok, why, cor_ok (Three-Way Separation Corollary).
    """
    k_lo, k_hi = H.q_dn(kf), H.q_up(kf)
    x_int = {S: (H.div_dn(k_lo * co[S]['u0_lo'], SCALE), H.div_up(k_hi * co[S]['u0_hi'], SCALE)) for S in SETS}
    e2 = {(S, sgn): (
        H.div_dn(k_lo * SO.uhat2_interval(co[S], sgn, k_lo, k_hi)[0], SCALE),
        H.div_up(k_hi * SO.uhat2_interval(co[S], sgn, k_lo, k_hi)[1], SCALE),
    ) for S in SETS for sgn in (1, -1)}
    r_st = {sgn: rem_C_for_N(data[Sst], co[Sst], sgn, k_hi, Lam_s_map[sgn], N_use) for sgn in (1, -1)}
    if r_st[1] is None or r_st[-1] is None:
        return dict(ok=False, c1_ok=False, c2_ok=False, cor_ok=False, why='rem Sst')
    e_ub_st = {sgn: min(Lam_s_map[sgn], e2[(Sst, sgn)][1] + r_st[sgn]['eta']) for sgn in (1, -1)}
    can_beat = {1: [], -1: []}
    eta_T = {}
    for T in SETS:
        if T == Sst:
            continue
        for sgn in (1, -1):
            rT = rem_C_for_N(data[T], co[T], sgn, k_hi, Lam_s_map[sgn], N_use)
            if rT is not None:
                eta_T[(T, sgn)] = rT['eta']
                # Delta_sgn(T) - eta_T - eta_Sst > 0  <=>  e2_T_lo - eta_T > e2_Sst_hi + eta_Sst
                if e2[(T, sgn)][0] - rT['eta'] <= e2[(Sst, sgn)][1] + r_st[sgn]['eta']:
                    can_beat[sgn].append(T)
            else:
                # Fallback for tiny-|c| set (e.g. (0,1,2)): verify |w_T(sgn*lam)|/lam * e_ub_st < k_lo on [0, e_ub_st]
                sub = dict(data[T], N=N_use, ws=data[T]['ws'][:N_use], m_hi=data[T]['m_hi'][:N_use])
                wd = H.poly_eval_interval(sub['ws'], sub['Bw_hi'], sub['T_lo'], sub['m_hi'], sgn, 0, e_ub_st[sgn])
                if H.div_up(e_ub_st[sgn] * H.d_mag_hi(wd), SCALE) >= k_lo:
                    # Try 4 pieces (still closed-form, no root-finding)
                    ok4 = True
                    for i in range(4):
                        la = (e_ub_st[sgn] * i) >> 2
                        lb = (e_ub_st[sgn] * (i + 1)) >> 2
                        w4 = H.poly_eval_interval(sub['ws'], sub['Bw_hi'], sub['T_lo'], sub['m_hi'], sgn, la, lb)
                        if H.div_up(lb * H.d_mag_hi(w4), SCALE) >= k_lo:
                            ok4 = False
                            break
                    if not ok4:
                        can_beat[sgn].append(T)
                        eta_T[(T, sgn)] = None
    # Condition (C1): no single set T in can_beat[+1] & can_beat[-1] fails 2(x_T - x_Sst) > sum(eta)!
    both_cands = set(can_beat[1]) & set(can_beat[-1])
    c1_ok = True
    for T in both_cands:
        if eta_T.get((T, 1)) is None or eta_T.get((T, -1)) is None:
            c1_ok = False
            break
        lhs = 2 * (x_int[T][0] - x_int[Sst][1])
        rhs = eta_T[(T, 1)] + eta_T[(T, -1)] + r_st[1]['eta'] + r_st[-1]['eta']
        if lhs <= rhs:
            c1_ok = False
            break
    # Condition (C2): no distinct pair (T1, T2) with T1 in can_beat[+1], T2 in can_beat[-1], T1 != T2!
    c2_ok = not any(T1 != T2 for T1 in can_beat[1] for T2 in can_beat[-1])
    # Also check clean Three-Way Separation Corollary:
    # Let S_(2), S_(3) be 2nd and 3rd largest |c_S|; check if at most 2 sets (Sst and one T) can enter either list!
    all_beat = set(can_beat[1]) | set(can_beat[-1])
    cor_ok = c1_ok and len(all_beat) <= 1
    return dict(ok=(c1_ok and c2_ok), c1_ok=c1_ok, c2_ok=c2_ok, cor_ok=cor_ok,
                n_bp=len(can_beat[1]), n_bm=len(can_beat[-1]),
                why=None if (c1_ok and c2_ok) else ('C1' if not c1_ok else 'C2'))


def gap_dir_uniform(data, co, Sst, sgn, Lam_s, k_s, max_depth=24):
    """Certify |w_{Sst}(sgn*lam)|/lam > |w_T(sgn*lam)|/lam for ALL lam in (0, u1] and all T != Sst,
    where |w_{Sst}(sgn*u1)| > k_s/SCALE. Proves Sst binds alone in direction sgn for ALL k in (0, k_s/SCALE]!
    Returns (ok, min_rel_margin_scaled, pieces).
    """
    # Find u1 <= Lam_s with |w_{Sst}(sgn*u1)| > k_s/SCALE
    bs = SO.certify_first_root_bracket(data[Sst], sgn, k_s, Lam_s, it_bis=14)
    if bs is None:
        return False, 0, 0
    u1 = bs[1]
    ws1, Bw1, T1, m1 = data[Sst]['ws'], data[Sst]['Bw_hi'], data[Sst]['T_lo'], data[Sst]['m_hi']
    min_rel = SCALE
    pieces = 0
    for T in SETS:
        if T == Sst:
            continue
        ws2, Bw2, T2, m2 = data[T]['ws'], data[T]['Bw_hi'], data[T]['T_lo'], data[T]['m_hi']
        # Bisect (0, u1] using |g1(lam)| > |g2(lam)|; near 0 use |c1| - |c2| - lam*(...)!
        stack = [(0, u1, 0)]
        while stack:
            a, b, dep = stack.pop()
            if a == 0:
                # Near 0, compare centered Taylor: g1 - g2 = (a1-b1) + t*(a2-b2) + ...
                # Better: bound |g1| - |g2| using interval [0, b]
                w1 = H.poly_eval_interval(ws1, Bw1, T1, m1, sgn, 0, b)
                w2 = H.poly_eval_interval(ws2, Bw2, T2, m2, sgn, 0, b)
                g1_lo = H.d_mag_lo(w1)
                g2_hi = H.d_mag_hi(w2)
                if g1_lo > g2_hi:
                    pieces += 1
                    min_rel = min(min_rel, H.div_dn((g1_lo - g2_hi) * SCALE, max(1, H.d_mag_hi(w1))))
                    continue
                # Special exact check near 0: write w1/w2 = c + t*R1(t), prove |c1| - |c2| > b * (R1_hi + R2_hi)!
                R1_hi = H.rem_tail_hi(data[Sst], 1, b)
                R2_hi = H.rem_tail_hi(data[T], 1, b)
                c1_lo, c2_hi = co[Sst]['c_lo'], co[T]['c_hi']
                if c1_lo - c2_hi > H.div_up(b * (R1_hi + R2_hi), SCALE):
                    pieces += 1
                    # relative margin at least (c1_lo - c2_hi - b*(R1+R2)) / (c1_hi + b*R1)
                    num = (c1_lo - c2_hi) - H.div_up(b * (R1_hi + R2_hi), SCALE)
                    den = co[Sst]['c_hi'] + H.div_up(b * R1_hi, SCALE)
                    min_rel = min(min_rel, H.div_dn(num * SCALE, den))
                    continue
                if dep >= max_depth:
                    return False, 0, pieces
                m = b >> 1
                stack.append((0, m, dep + 1))
                stack.append((m, b, dep + 1))
            else:
                w1 = H.poly_eval_interval(ws1, Bw1, T1, m1, sgn, a, b)
                w2 = H.poly_eval_interval(ws2, Bw2, T2, m2, sgn, a, b)
                g1_lo = H.d_mag_lo(w1)
                g2_hi = H.d_mag_hi(w2)
                if g1_lo > g2_hi:
                    pieces += 1
                    min_rel = min(min_rel, H.div_dn((g1_lo - g2_hi) * SCALE, max(1, H.d_mag_hi(w1))))
                    continue
                if dep >= max_depth:
                    return False, 0, pieces
                m = (a + b) >> 1
                stack.append((a, m, dep + 1))
                stack.append((m, b, dep + 1))
    return True, min_rel, pieces


def diff_f_and_deriv_interval(d1, d2, sgn, la_s, lb_s):
    """Exact scaled intervals for f1(lam) - f2(lam) and d/dlam(f1(lam) - f2(lam))
    where f_S(lam) = |w_S(sgn*lam)/lam|^2 on [la_s/SCALE, lb_s/SCALE].
    """
    w1 = H.poly_eval_interval(d1['ws'], d1['Bw_hi'], d1['T_lo'], d1['m_hi'], sgn, la_s, lb_s)
    w2 = H.poly_eval_interval(d2['ws'], d2['Bw_hi'], d2['T_lo'], d2['m_hi'], sgn, la_s, lb_s)
    f1_lo, f1_hi = H.d_abs2(w1)
    f2_lo, f2_hi = H.d_abs2(w2)
    df1_lo, df1_hi = H.deriv_abs2_div_lam2_interval(d1, sgn, la_s, lb_s)
    df2_lo, df2_hi = H.deriv_abs2_div_lam2_interval(d2, sgn, la_s, lb_s)
    return (f1_lo - f2_hi, f1_hi - f2_lo), (df1_lo - df2_hi, df1_hi - df2_lo)


def certify_at_most_one_switch(data, co, Sst, sgn, Lam_s, k_s):
    """Certify that as k grows on (0, k_s/SCALE] (within [0, Lam_s/SCALE]):
      1. Every competing set S has |w_S(sgn*lam)|^2 strictly increasing on (0, Lam_s/SCALE].
      2. At most one competitor T can ever tie/beat Sst on (0, Lam_s/SCALE], and on the entire
         interval where |g_{Sst}|^2 - |g_T|^2 can vanish, d/dlam(|g_{Sst}|^2 - |g_T|^2) < 0 strictly!
         (Wait: hence Sst beats T for all lam < lam_c and T beats Sst for all lam > lam_c,
         so the binding set is Sst for k <= k_c and T for k > k_c -- at most one switch!)
    Returns dict: ok, competitor (None or T), switch_lam_bracket or None, why.
    """
    # Find E_ub <= Lam_s for k_s
    bs = SO.certify_first_root_bracket(data[Sst], sgn, k_s, Lam_s, it_bis=14)
    if bs is None:
        return dict(ok=False, why='bracket Sst')
    u1 = bs[1]
    # Collect all sets T != Sst that are NOT strictly beaten by Sst on (0, u1]
    cands = []
    for T in SETS:
        if T == Sst:
            continue
        # Quick check: can |w_T(sgn*lam)|/lam reach |w_{Sst}(sgn*lam)|/lam on (0, u1]?
        ok_clear = True
        stack = [(0, u1, 0)]
        while stack:
            a, b, dep = stack.pop()
            if a == 0:
                R1_hi = H.rem_tail_hi(data[Sst], 1, b)
                R2_hi = H.rem_tail_hi(data[T], 1, b)
                if co[Sst]['c_lo'] - co[T]['c_hi'] > H.div_up(b * (R1_hi + R2_hi), SCALE):
                    continue
            else:
                w1 = H.poly_eval_interval(data[Sst]['ws'], data[Sst]['Bw_hi'], data[Sst]['T_lo'], data[Sst]['m_hi'], sgn, a, b)
                w2 = H.poly_eval_interval(data[T]['ws'], data[T]['Bw_hi'], data[T]['T_lo'], data[T]['m_hi'], sgn, a, b)
                if H.d_mag_lo(w1) > H.d_mag_hi(w2):
                    continue
            if dep >= 24:
                ok_clear = False
                break
            m = (a + b) >> 1
            stack.append((a, m, dep + 1))
            stack.append((m, b, dep + 1))
        if not ok_clear:
            cands.append(T)
    if not cands:
        return dict(ok=True, competitor=None, n_cands=0)
    # Check strict monotonicity of |w_S(sgn*lam)|^2 on (0, u1] for Sst and all cands:
    # d/dlam (lam^2 f_S) = lam * (2 f_S + lam f_S') > 0  <=>  2 f_S + lam f_S' > 0!
    for S in [Sst] + cands:
        stack = [(0, u1, 0)]
        while stack:
            a, b, dep = stack.pop()
            w = H.poly_eval_interval(data[S]['ws'], data[S]['Bw_hi'], data[S]['T_lo'], data[S]['m_hi'], sgn, a, b)
            f_lo, _ = H.d_abs2(w)
            df_lo, _ = H.deriv_abs2_div_lam2_interval(data[S], sgn, a, b)
            if 2 * f_lo + H.div_dn(b * df_lo if df_lo < 0 else a * df_lo, SCALE) > 0:
                continue
            if dep >= 10:
                return dict(ok=False, why='non-monotone |w|^2 on ' + str(S))
            m = (a + b) >> 1
            stack.append((a, m, dep + 1))
            stack.append((m, b, dep + 1))
    # For each cand T, check that wherever f_Sst - f_T can vanish on [0, u1], its derivative is strictly < 0!
    # That implies f_Sst - f_T has at most one root lam_c in (0, u1], crossing from + to -!
    # If len(cands) > 1, also check pairwise single crossing (or just verify only 1 cand can beat max(f_Sst, f_T)!)
    if len(cands) == 1:
        T = cands[0]
        stack = [(0, u1, 0)]
        cross_lo, cross_hi = u1, 0
        while stack:
            a, b, dep = stack.pop()
            (dlo, dhi), (_, ddhi) = diff_f_and_deriv_interval(data[Sst], data[T], sgn, a, b)
            if dlo > 0 or dhi < 0:
                continue
            if ddhi < 0:
                cross_lo = min(cross_lo, a)
                cross_hi = max(cross_hi, b)
                continue
            if dep >= 12:
                return dict(ok=False, why='deriv sign ambiguous')
            m = (a + b) >> 1
            stack.append((a, m, dep + 1))
            stack.append((m, b, dep + 1))
        # Ensure crossing interval is connected / derivative < 0 on all of [cross_lo, cross_hi]!
        if cross_lo <= cross_hi:
            # Check ddhi < 0 on [cross_lo, cross_hi] directly (split if needed)
            stack2 = [(cross_lo, cross_hi, 0)]
            while stack2:
                a, b, dep = stack2.pop()
                _, (_, ddhi) = diff_f_and_deriv_interval(data[Sst], data[T], sgn, a, b)
                if ddhi < 0:
                    continue
                if dep >= 8:
                    return dict(ok=False, why='non-monotone on cross hull')
                m = (a + b) >> 1
                stack2.append((a, m, dep + 1))
                stack2.append((m, b, dep + 1))
        return dict(ok=True, competitor=T, n_cands=1, cross=(cross_lo, cross_hi))
    # Multiple candidates (e.g., line 4920 imports?): check if any single T beats ALL other cands beyond cross_T!
    # Check pairwise: for every pair (A, B) in [Sst] + cands, f_A - f_B has strict derivative sign on its zero set,
    # and check the actual order of crossings (simple sequential winner check!).
    pair_ok = True
    crosses = {}
    for i, A in enumerate([Sst] + cands):
        for B in ([Sst] + cands)[i + 1:]:
            stack = [(0, u1, 0)]
            clo, chi, sgn_d = u1, 0, 0
            while stack:
                a, b, dep = stack.pop()
                (dlo, dhi), (ddlo, ddhi) = diff_f_and_deriv_interval(data[A], data[B], sgn, a, b)
                if dlo > 0 or dhi < 0:
                    continue
                if ddhi < 0 and sgn_d <= 0:
                    sgn_d = -1
                    clo, chi = min(clo, a), max(chi, b)
                    continue
                if ddlo > 0 and sgn_d >= 0:
                    sgn_d = 1
                    clo, chi = min(clo, a), max(chi, b)
                    continue
                if dep >= 12:
                    pair_ok = False
                    break
                m = (a + b) >> 1
                stack.append((a, m, dep + 1))
                stack.append((m, b, dep + 1))
            if not pair_ok:
                break
            if clo <= chi:
                crosses[(A, B)] = (clo, chi, sgn_d)
        if not pair_ok:
            break
    if not pair_ok:
        return dict(ok=False, why='multi-cand deriv', n_cands=len(cands))
    # Check if there is a unique winner T0 among cands such that Sst beats T0 before t0 and T0 beats ALL others after t0!
    # Even simpler: check whether max(f_Sst, f_T) strictly beats all other candidates on (0, u1]!
    # That guarantees at most one switch (Sst -> T) with NO third set ever binding!
    for T in cands:
        # Check [0, cross(Sst, T)_hi] vs other cands using Sst, and [cross(Sst, T)_lo, u1] using T
        c_key = (Sst, T)
        if c_key not in crosses:
            continue
        clo, chi, sd = crosses[c_key]
        if sd != -1:
            continue
        # Verify Sst beats every U != Sst, T on [0, chi], and T beats every U != Sst, T on [clo, u1]
        ok_T = True
        for U in cands:
            if U == T:
                continue
            # Check f_Sst > f_U on [0, chi]
            for seg_lo, seg_hi, win_S in ((0, chi, Sst), (clo, u1, T)):
                stack = [(seg_lo, seg_hi, 0)]
                while stack:
                    a, b, dep = stack.pop()
                    if a == 0:
                        R1_hi = H.rem_tail_hi(data[win_S], 1, b)
                        R2_hi = H.rem_tail_hi(data[U], 1, b)
                        if co[win_S]['c_lo'] - co[U]['c_hi'] > H.div_up(b * (R1_hi + R2_hi), SCALE):
                            continue
                    else:
                        w1 = H.poly_eval_interval(data[win_S]['ws'], data[win_S]['Bw_hi'], data[win_S]['T_lo'], data[win_S]['m_hi'], sgn, a, b)
                        w2 = H.poly_eval_interval(data[U]['ws'], data[U]['Bw_hi'], data[U]['T_lo'], data[U]['m_hi'], sgn, a, b)
                        if H.d_mag_lo(w1) > H.d_mag_hi(w2):
                            continue
                    if dep >= 10:
                        ok_T = False
                        break
                    m = (a + b) >> 1
                    stack.append((a, m, dep + 1))
                    stack.append((m, b, dep + 1))
                if not ok_T:
                    break
            if not ok_T:
                break
        if ok_T:
            return dict(ok=True, competitor=T, n_cands=len(cands), cross=(clo, chi))
    return dict(ok=False, why='multi-cand no single T', n_cands=len(cands))


def cert_line(idx):
    Rm = R.rational_matrix(R.rows[idx]['Zh'])
    D = R.Data(Rm)
    Zf = R.as_float(D.R)
    Zd = H.zh_to_idisc(Rm)
    data = {S: H.ray_taylor_data(Zd, S, N=N_SERIES, Rp_num=RP_NUM, Rp_den=RP_DEN) for S in SETS}
    co = {S: SO.set_coeffs(data[S]) for S in SETS}
    if any(c is None for c in co.values()):
        return dict(ok=False, why='c_S=0')
    Sst = max(SETS, key=lambda S: co[S]['c_lo'])
    if not all(co[Sst]['c_lo'] > co[T]['c_hi'] for T in SETS if T != Sst):
        return dict(ok=False, why='first-order tie')
    Lam_s_map = {}
    for sgn in (1, -1):
        Lam_f = R.ray_limit(Zf, Sst, sgn, float(K1), hi=0.06) * 1.003
        if sgn < 0:
            Lam_f = max(Lam_f, float(K1) / (co[Sst]['c_lo'] / SCALE) * 1.003)
        Lam = F(math.ceil(Lam_f * 1e8), 10 ** 8)
        th = R.theorem_split(D, Lam, sgn, 240)
        if th is None or th['rmax'] > RCAP:
            return dict(ok=False, why="Theorem A'")
        Lam_s_map[sgn] = H.q_dn(Lam)
        if any(Lam_s_map[sgn] >= data[S]['T_lo'] for S in SETS):
            return dict(ok=False, why='Lam>=T')
    # 1. Pure closed-form Theorem 1 counts at 220, 230, 240 V (N = 2, 3, 4, 14)
    th1 = {}
    for s, kf in ((220, K1), (230, K230), (240, K240)):
        for N_use in (2, 3, 4, 14):
            r = theorem1_check(data, co, Sst, kf, Lam_s_map, N_use)
            th1[(s, N_use)] = (r['ok'], r['cor_ok'], r['why'])
    # 2. Uniform-in-k one-direction certification (Theorem 2): Sst binds alone for all B <= 1 V, 220-240 V
    k1_hi = H.q_up(K1)
    g1_ok, g1_m, _ = gap_dir_uniform(data, co, Sst, 1, Lam_s_map[1], k1_hi)
    gm_ok, gm_m, _ = gap_dir_uniform(data, co, Sst, -1, Lam_s_map[-1], k1_hi)
    # 3. At-most-one crossing on any direction where Sst does not stay dominant up to K1
    sw = {}
    for sgn, ok_d in ((1, g1_ok), (-1, gm_ok)):
        if not ok_d:
            sw[sgn] = certify_at_most_one_switch(data, co, Sst, sgn, Lam_s_map[sgn], k1_hi)
        else:
            sw[sgn] = dict(ok=True, competitor=None, n_cands=0)
    return dict(
        ok=(g1_ok or gm_ok),
        both=(g1_ok and gm_ok),
        exp_ok=g1_ok, imp_ok=gm_ok,
        exp_m=g1_m, imp_m=gm_m,
        sw=sw,
        th1=th1,
        Sst=Sst,
        g2=H.div_dn((co[Sst]['c_lo'] - max(co[T]['c_hi'] for T in SETS if T != Sst)) * SCALE, co[Sst]['c_hi']),
        g3=H.div_dn((co[Sst]['c_lo'] - sorted(co[T]['c_hi'] for T in SETS)[-3]) * SCALE, co[Sst]['c_hi']),
    )


def test_double_failure_racks():
    """Sharpness check: confirm 0/2 certified double-failure racks (FIRST_ORDER_BOTH B1, B2)
    falsely pass Theorem 1 (N=14) or Theorem 2!
    B1: Al 120/50 mm^2 vertical rack, phases (0, 0.75, 0.20), neutral 1.30 m, source-earthed, 50 Hz.
    B2: Al 120/50 mm^2 vertical rack, phases (0, 0.85, 1.15), neutral 0.25 m, source-earthed, 50 Hz.
    """
    gm = [R.gmr(120)] * 3 + [R.gmr(50)]
    r_cond = [R.IEC['Al'][120]] * 3 + [R.IEC['Al'][50]]
    b_racks = [
        ("B1", R.phase_matrix(R.primitive4([(0, 0.0), (0, 0.75), (0, 0.20), (0, 1.30)], gm, r_cond, 50, 100), False)),
        ("B2", R.phase_matrix(R.primitive4([(0, 0.0), (0, 0.85), (0, 1.15), (0, 0.25)], gm, r_cond, 50, 100), False)),
    ]
    bad = 0
    for lab, Zp in b_racks:
        Zh, _, _, _ = R.normalise(Zp)
        Rm = R.rational_matrix(Zh)
        Zd = H.zh_to_idisc(Rm)
        data = {S: H.ray_taylor_data(Zd, S, N=N_SERIES, Rp_num=RP_NUM, Rp_den=RP_DEN) for S in SETS}
        co = {S: SO.set_coeffs(data[S]) for S in SETS}
        Sst = max(SETS, key=lambda S: co[S]['c_lo'])
        Lam_s = H.q_dn(F(13, 1000))
        r1 = theorem1_check(data, co, Sst, K230, {1: Lam_s, -1: Lam_s}, 14)
        gp, _, _ = gap_dir_uniform(data, co, Sst, 1, Lam_s, H.q_up(K230))
        gm, _, _ = gap_dir_uniform(data, co, Sst, -1, Lam_s, H.q_up(K230))
        print("  FIRST_ORDER_BOTH %s: S*=%s Th1=%s (why=%s) Th2_exp=%s Th2_imp=%s" % (
            lab, Sst, r1['ok'], r1['why'], gp, gm))
        if r1['ok'] or gp or gm:
            bad += 1
    return bad == 0


def summarise(res, idxs):
    idxs = list(idxs)
    n = len(idxs)
    n_one = sum(1 for i in idxs if res[i].get('ok'))
    n_both = sum(1 for i in idxs if res[i].get('both'))
    n_exp = sum(1 for i in idxs if res[i].get('exp_ok'))
    n_imp = sum(1 for i in idxs if res[i].get('imp_ok'))
    check("G1 Uniform-in-k one-direction rule (all B<=1 V, 220-240 V) certified on all %d lines" % n,
          n_one == n,
          "%d/%d (both=%d, exp_only=%d, imp_only=%d)" % (n_one, n, n_both, n_one - n_both - (n_imp - n_both), n_imp - n_both))
    # Opposite-direction margin on lines where one direction did NOT dominate up to K1
    one_only = [i for i in idxs if res[i].get('ok') and not res[i].get('both')]
    if one_only:
        min_opp = min((res[i]['exp_m'] if res[i]['exp_ok'] else res[i]['imp_m'], i) for i in one_only)
        min_g3 = min((res[i]['g3'], i) for i in idxs)
        print("  One-direction-only lines (at K1=3/220): %d (%d exp dominates, %d imp dominates)" % (
            len(one_only),
            sum(1 for i in one_only if res[i]['exp_ok']),
            sum(1 for i in one_only if res[i]['imp_ok'])))
        print("  Smallest certified opposite-direction relative gap on those %d lines: %s%% (line %d)" % (
            len(one_only), H.dec_dn(min_opp[0] * 100, 4), min_opp[1]))
        print("  Smallest certified 3rd-largest |c_S| gap g3 over all %d lines: %s%% (line %d)" % (
            n, H.dec_dn(min_g3[0] * 100, 4), min_g3[1]))
    # At-most-one crossing summary
    sw_tot = sum(1 for i in idxs for sgn in (1, -1) if not (res[i]['exp_ok'] if sgn > 0 else res[i]['imp_ok']))
    sw_ok = sum(1 for i in idxs for sgn in (1, -1)
                if not (res[i]['exp_ok'] if sgn > 0 else res[i]['imp_ok']) and res[i]['sw'][sgn]['ok'])
    sw_fails = [(i, sgn, res[i]['sw'][sgn].get('why')) for i in idxs for sgn in (1, -1)
                if not (res[i]['exp_ok'] if sgn > 0 else res[i]['imp_ok']) and not res[i]['sw'][sgn]['ok']]
    check("G2 At-most-one crossing certified on every non-uniform line-direction (0 < k <= 3/220)",
          sw_ok == sw_tot, "%d/%d (fails=%s)" % (sw_ok, sw_tot, sw_fails[:10]))
    # Pure closed-form Theorem 1 counts
    print("\n--- Pure closed-form Theorem 1 (no bisection) certified pass counts ---")
    for s in (220, 230, 240):
        parts_s = []
        for N_use in (2, 3, 4, 14):
            ok_c = sum(1 for i in idxs if res[i]['th1'][(s, N_use)][0])
            cor_c = sum(1 for i in idxs if res[i]['th1'][(s, N_use)][1])
            parts_s.append("N=%d: %d/%d (cor %d)" % (N_use, ok_c, n, cor_c))
        print("  %d V, B=1 V:  %s" % (s, " | ".join(parts_s)))
    # Failure breakdown at 220 V N=14
    whys = {}
    for i in idxs:
        if not res[i]['th1'][(220, 14)][0]:
            w = res[i]['th1'][(220, 14)][2]
            whys[w] = whys.get(w, 0) + 1
    if whys:
        print("  220 V N=14 misses:", whys)


def parts():
    print("Part A: holo_ray self-test + FIRST_ORDER_BOTH double-failure rack sharpness check", flush=True)
    check("A1 holo_ray self-test", H.self_test())
    check("A2 FIRST_ORDER_BOTH racks B1, B2 rejected by Theorems 1 and 2", test_double_failure_racks())

    print("Part B: showcases (1730, 2800, 4920, 8224, 8254, 9380, 9540, 9551, 27426, 27466)", flush=True)
    show = (1730, 2800, 4920, 8224, 8254, 9380, 9540, 9551, 27426, 27466)
    ok_b = True
    for idx in show:
        c = cert_line(idx)
        ok_b = ok_b and c['ok'] and c['sw'][1]['ok'] and c['sw'][-1]['ok']
        print("  L%5d: ok=%s both=%s exp=%s imp=%s sw=(%s,%s) g2=%s%% g3=%s%% Th1@220(N=2,3,14)=(%s,%s,%s)" % (
            idx, c['ok'], c['both'], c['exp_ok'], c['imp_ok'],
            c['sw'][1]['ok'], c['sw'][-1]['ok'],
            H.dec_dn(c['g2'] * 100, 4), H.dec_dn(c['g3'] * 100, 4),
            c['th1'][(220, 2)][0], c['th1'][(220, 3)][0], c['th1'][(220, 14)][0]))
    check("B1 all 10 showcase lines certified (one-dir + at-most-one crossing)", ok_b)

    print("Part C: 200 random grid lines", flush=True)
    rng = random.Random(20261221)
    s200 = rng.sample(range(len(R.rows)), 200)
    res200 = {idx: cert_line(idx) for idx in s200}
    summarise(res200, s200)
    print("Done in %.1f s" % (time.time() - T0), flush=True)
    sys.exit(0 if all(RESULTS) else 1)


def main():
    if '--grid' in sys.argv:
        nproc = int(sys.argv[sys.argv.index('--procs') + 1]) if '--procs' in sys.argv else 8
        out_path = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
        t1 = time.time()
        print("Running full grid (%d lines) on %d processes..." % (len(R.rows), nproc), flush=True)
        res = {}
        with multiprocessing.Pool(nproc) as pool:
            for k, val in enumerate(pool.imap_unordered(_wrap, range(len(R.rows)), chunksize=25), 1):
                res[val[0]] = val[1]
                if k % 5000 == 0 or k == len(R.rows):
                    print("  progress: %d / %d (%.1f s)" % (k, len(R.rows), time.time() - t1), flush=True)
        summarise(res, range(len(R.rows)))
        if out_path:
            with open(out_path, 'wb') as f:
                pickle.dump(res, f)
            print("Saved results to %s" % out_path, flush=True)
        print("Total elapsed: %.1f s" % (time.time() - T0), flush=True)
        sys.exit(0 if all(RESULTS) else 1)
    parts()


def _wrap(idx):
    return idx, cert_line(idx)


if __name__ == "__main__":
    main()
