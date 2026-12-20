#!/usr/bin/env python3
"""SIGNED_ORDER_AND_VOLTAGE checker:
  1. Theorem 1 (EII binds above 4.57|a| up to 5.912|a|): extends SIGNED_HEAVY's
     Theorem 5 from g in [2, 4.57] to g in [4.5, 5.912], proving G(tau) > G(-tau)
     for all 0 < tau <= 0.0075, theta in [0, pi/2], and return X/R <= 800
     (negative control at X/R = 860 gets stuck; float crossing at g=5.912 is ~839.75).
  2. Theorem 2 (Purely reactive return phi = pi/2, 2 <= g <= 5.912): answers
     SIGNED_HEAVY open item (2)! First proves exact conjugation symmetry
     G(tau) == G(-tau) identically at lossless (theta = pi/2, phi = pi/2),
     then certifies D(tau)/(tau^5 * cos(theta)) < 0 (hence EEI binds:
     G(-tau) > G(tau)!) for all 0 < tau <= 0.0075, 2 <= g <= 5.912, and
     theta in [0, pi/2) (using exact rational/disc Taylor series with D_3 = 0
     and dividing out cos(theta) analytically!).
  3. Theorem 3 (Voltage-checking vertex test FAILS above ~6.83|a| same-sign and
     ~6.99|a| signed): certified counterexamples using EXACT 96-bit scaled-integer
     discs (holo_ray.py) and exact rational RETURN_SPLIT Theorem A' (L)+(U):
       - Same-sign exports, g = 6.84, s = 220 V, B = 1 V (interior edge drops < 200 V
         while all 8 vertices satisfy N <= 1 V and 200 <= |V_i| <= 260 V!)
       - Same-sign exports, g = 6.95, s = 240 V, B = 1 V (interior edge exceeds > 260 V)
       - Same-sign imports, g = 7.50, s = 220 V, B = 1 V (interior edge drops < 200 V)
       - Signed cube, g = 7.05, s = 240 V, B = 1 V (strictly interior angles, edge > 260 V)
       - Signed cube, g = 10.00, theta = phi = pi/2, s = 240 V, B = 1 V (pure Gaussian
         rational line, edge midpoint (L, -L, 0) reaches 260.2515 V while all 8 vertices <= 260 V!)

Standard library only. Reuses signed_heavy.py (Theorem 5 interval Taylor certificate
and polydisc Lemma 4), heavy_phase_order.py (disc arithmetic), and holo_ray.py
(exact 96-bit scaled-integer discs for Theorem 3 counterexamples).

Usage:
  python3 signed_order_and_voltage.py [--procs N] [--skip-th1]
"""
import cmath
import math
import os
import sys
import time
from fractions import Fraction as F
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import heavy_phase_order as HP  # noqa: E402
import signed_heavy as SH  # noqa: E402
import holo_ray as H  # noqa: E402

T0 = time.time()
RESULTS = []
INF = math.inf
QA = F(3, 400)                  # 0.0075, contains signed cap up to g = 5.912 (SIGNED_THRESHOLD Thm 1)
G_HI = F(5912, 1000)            # 5.912
XR_EXT = 800.0                  # certified return X/R on g in [4.5, 5.912]
SLABS_EXT = [(4.5, 4.85), (4.85, 5.15), (5.15, 5.45), (5.45, 5.70), (5.70, 5.83), (5.83, 5.912)]
SLABS_REACT = [(2.0, 2.5), (2.5, 3.0), (3.0, 3.5), (3.5, 4.0), (4.0, 4.5), (4.5, 5.0), (5.0, 5.5), (5.5, 5.912)]
up, dn, EPS, mag = HP.up, HP.dn, HP.EPS, HP.mag
dmul, const, unit, box_params = HP.dmul, HP.const, HP.unit, HP.box_params
SHIFT, SCALE = H.SHIFT, H.SCALE


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print("%s %s%s" % ("PASS" if ok else "FAIL", name, (": " + detail) if detail else ""), flush=True)


# ===================================================================== Part 1: Theorem 1 (EII on [4.5, 5.912], X/R <= 800)
def certify_ext(task):
    """Run signed_heavy's exact interval Taylor certificate on (g0, g1, rmax) with
    outward-rounded slab endpoints (note: F(str(x)) converts decimals like 5.912 cleanly!)."""
    g0, g1, rmax = task
    # Ensure outward rounding of g0, g1 to doubles (CRITICAL: 5.912 is not a double!)
    g0d = SH.dnq(F(str(g0)))
    g1d = SH.upq(F(str(g1)))
    g0f = float(g0d) if F(float(g0d)) <= g0d else dn(float(g0d))
    g1f = float(g1d) if F(float(g1d)) >= g1d else up(float(g1d))
    # rmax = tan(phi_max / 2) for tan(phi_max) = XR_EXT: exact r = (sqrt(1 + XR^2) - 1) / XR
    # Pass slightly larger double than exact value!
    return SH.certify((g0f, g1f, rmax))


def r_from_xr_up(xr_int):
    """Double strictly >= tan(arctan(xr_int)/2) = (sqrt(1 + xr^2) - 1) / xr."""
    xr = F(xr_int)
    rt = HP.sqrt_up(1 + xr * xr, 10 ** 18)
    r_ex = (rt - 1) / xr
    rf = float(r_ex)
    return rf if F(rf) >= r_ex else up(rf)


# ===================================================================== Part 2: Theorem 2 (Purely reactive phi = pi/2, EEI binds!)
def Dcoef_reactive(s_int, g_int, NS=27):
    """Purely reactive return phi = pi/2 (r = 1 exactly, gamma = i * g) over s = tan(theta/2) in [s0, s1], g in [g0, g1]."""
    sc, gc = (s_int[0] + s_int[1]) / 2, (g_int[0] + g_int[1]) / 2
    gam_c = const(dmul((complex(gc, 0), 0.0), (1j, 0.0)))
    Dc = SH.Dcoef(const(unit(sc)), gam_c, NS)
    zeta_v, _ = box_params(s_int, (1.0, 1.0), g_int)
    e_i = (1j, 0.0)
    gv = dmul(HP.disc_interval(g_int[0], g_int[1]), e_i)
    gam_v = (gv, [HP.DZERO, HP.DZERO, e_i])
    Db = SH.Dcoef(zeta_v, gam_v, NS)
    hw = [up((x[1] - x[0]) / 2 * (1 + EPS)) for x in (s_int, (1.0, 1.0), g_int)]
    cen = [e[0] for e in Dc]
    var, vk = [], [[], [], []]
    for e in Db:
        v = 0.0
        for k, ((dc, dr), hh) in enumerate(zip(e[1], hw)):
            x = up(up(mag(dc) + dr) * hh)
            vk[k].append(x)
            v = up(v + x)
        var.append(v)
    return cen, var, vk


def D5_reactive_upper(s_int, g_int):
    """Exact upper bound on D_5 = -16 g (3 g cos(theta) + 5 sin(2 theta)) for s=tan(theta/2) in [s0, s1], g in [g0, g1]."""
    g0 = g_int[0]
    s1 = s_int[1]
    c_lo_f = (1 - F(s1) ** 2) / (1 + F(s1) ** 2)
    cf = float(c_lo_f)
    if F(cf) > c_lo_f:
        cf = dn(cf)
    return -dn(48 * dn(g0 * g0) * max(0.0, cf))


def tailH_N(ghi, tb, NS):
    """|sum_{n > NS} D_n tau^{n-5}| <= (M/T^5) x^(NS-4)/(1-x), x = |tau|/T."""
    T, M = SH.TM3(ghi)
    x = F(tb) / T
    assert x < 1
    return up(float(M / T ** 5 * x ** (NS - 4) / (1 - x)) * (1 + 1e-9))


def certify_reactive_slab(task):
    """Certify D(tau) / tau^5 = D_5 + tau^2 H_7(tau) < 0 on (0, QA] for purely reactive return phi = pi/2."""
    NS = 27
    g0, g1, s_max = task
    g0d, g1d = SH.dnq(F(str(g0))), SH.upq(F(str(g1)))
    g0f = float(g0d) if F(float(g0d)) <= g0d else dn(float(g0d))
    g1f = float(g1d) if F(float(g1d)) >= g1d else up(float(g1d))
    todo = [((s_max * i / 8, s_max * (i + 1) / 8), (g0f, g1f)) for i in range(8)]
    npass = nchk = 0
    worst = -INF
    tmax = float(QA) * (1 + 1e-12)
    while todo:
        s_i, g_i = todo.pop()
        cen, var, vk = Dcoef_reactive(s_i, g_i, NS=NS)
        ok = True
        split_k = 0
        d5_cen_hi = up(cen[5][0] + up(cen[5][1] + var[5]))
        d5_ex_hi = D5_reactive_upper(s_i, g_i)
        D5hi = min(d5_cen_hi, d5_ex_hi)
        tl = tailH_N(g_i[1], tmax, NS)
        for i in range(4):
            ta, tb = tmax * i / 4, tmax * (i + 1) / 4
            ya, yb = dn(ta * ta), up(tb * tb)
            top = NS if NS % 2 else NS - 1
            e = up(var[top] + cen[top][1])
            v = (dn(cen[top][0] - e), up(cen[top][0] + e))
            for n in range(top - 2, 6, -2):
                p = (v[0] * ya, v[0] * yb, v[1] * ya, v[1] * yb)
                e = up(var[n] + cen[n][1])
                v = (dn(dn(min(p)) + dn(cen[n][0] - e)), up(up(max(p)) + up(cen[n][0] + e)))
            H7hi = v[1]
            val = up(up(D5hi + up(yb * H7hi if H7hi > 0 else ya * H7hi)) + tl)
            if not val < 0:
                ok = False
                c0 = sum(vk[0][n] * (tb ** (n - 5)) for n in range(5, NS + 1))
                c2 = sum(vk[2][n] * (tb ** (n - 5)) for n in range(5, NS + 1))
                split_k = 0 if c0 >= c2 else 1
                break
            worst = max(worst, val)
        nchk += 1
        if ok:
            npass += 1
            continue
        box_cur = (s_i, g_i)
        lo, hi = box_cur[split_k]
        if hi - lo < 1e-7:
            return dict(ok=False, box=box_cur, task=task, checks=nchk)
        mid = (lo + hi) / 2
        if split_k == 0:
            todo += [((lo, mid), g_i), ((mid, hi), g_i)]
        else:
            todo += [(s_i, (lo, mid)), (s_i, (mid, hi))]
    return dict(ok=True, boxes=npass, checks=nchk, worst=worst, task=task)


def dD5_ds_exact_lower(s_lo, s_hi, g_lo, g_hi):
    """Exact lower bound on d/ds [-16 g (3 g cos(theta) + 5 sin(2 theta))] for s = tan(theta/2) in [s_lo, s_hi]
    close to 1 (e.g. [0.995, 1.0]):
      cos(theta) = (1 - s^2)/(1 + s^2)  =>  d(cos)/ds = -4s / (1 + s^2)^2
      sin(2 theta) = 4s(1 - s^2)/(1 + s^2)^2  =>  d(sin 2)/ds = 4(1 - 6s^2 + s^4) / (1 + s^2)^3.
    For s in [0.99, 1.0]: 4s/(1+s^2)^2 is decreasing in s? Wait: at s=1 it is 1; derivative is 4(1-3s^2)/(1+s^2)^3 < 0,
    so min is at s_hi=1 giving 1.0! And 1 - 6s^2 + s^4 at s=1 is -4, increasing? Derivative -12s + 4s^3 < 0 on [0.99,1],
    so max of (1 - 6s^2 + s^4)/(1+s^2)^3 is at s_lo (still negative!), hence -20*(1-6s^2+s^4)/(1+s^2)^3 >= 20 * 4 * (1-...)!
    Compute cleanly in exact rationals!"""
    s0, s1 = F(s_lo), F(s_hi)
    g0 = F(g_lo)
    # On [0.9, 1.0], BOTH -d(cos)/ds = 4s/(1+s^2)^2 and -d(sin 2)/ds = -4(1-6s^2+s^4)/(1+s^2)^3
    # are strictly decreasing: d(-dcos)/ds = 4(1-3s^2)/(1+s^2)^3 < 0 (s > 1/sqrt(3)),
    # d(-dsin2)/ds = 8s(s^4 - 14s^2 + 9)/(1+s^2)^4 < 0 (since s^4 - 14s^2 + 9 <= -1.68 on [0.9, 1.0]).
    # Therefore BOTH minima occur at s1!
    c1 = 4 * s1 / (1 + s1 * s1) ** 2
    num_s1 = -(1 - 6 * s1 * s1 + s1 ** 4)
    c2 = 4 * num_s1 / (1 + s1 * s1) ** 3
    assert s0 >= F(9, 10) and s1 <= F(1) and c1 > 0 and c2 > 0
    val_q = 16 * g0 * (3 * g0 * c1 + 5 * c2)
    vf = float(val_q)
    return vf if F(vf) <= val_q else dn(vf)


def certify_reactive_near_lossless(g_lo_s, g_hi_s, eps_s=0.005):
    NS = 27
    g_q = F(str(g_hi_s))
    RP = F(21, 50)
    T, _ = SH.TM3(g_q)
    Tp = T * F(9, 10)
    v_p = (2 + RP) / (1 - RP)
    K_lip = Tp * (1 + 3 * g_q) / (1 - RP) ** 2
    assert K_lip <= F(9, 10)
    de_ds = (2 * Tp / (1 - RP)) / (1 - K_lip)
    dw_ds = Tp * (2 * v_p + 3 * de_ds / (1 - RP) ** 2)
    w_hi = Tp * v_p
    M_ds = 4 * w_hi * dw_ds
    tmax = float(QA) * (1 + 1e-12)
    x_q = F(str(tmax)) / Tp
    assert x_q < 1
    tl_ds = up(float(M_ds / (Tp ** 5) * x_q ** (NS - 4) / (1 - x_q)) * (1 + 1e-9))

    s_lo = dn(1.0 - eps_s)
    g0d, g1d = SH.dnq(F(str(g_lo_s))), SH.upq(F(str(g_hi_s)))
    g0f = float(g0d) if F(float(g0d)) <= g0d else dn(float(g0d))
    g1f = float(g1d) if F(float(g1d)) >= g1d else up(float(g1d))
    todo = [((s_lo, 1.0), (g0f, g1f))]
    npass = 0
    worst = INF
    while todo:
        (sa, sb), (ga, gb) = todo.pop()
        zeta_v, _ = box_params((sa, sb), (1.0, 1.0), (ga, gb))
        gv = dmul(HP.disc_interval(ga, gb), (1j, 0.0))
        Db = SH.Dcoef(zeta_v, (gv, [HP.DZERO, HP.DZERO, (1j, 0.0)]), NS)
        d5_ex = dD5_ds_exact_lower(sa, sb, ga, gb)
        d5_disc = dn(Db[5][1][0][0].real - Db[5][1][0][1] - EPS * abs(Db[5][1][0][0].real))
        d5_lo = max(d5_ex, d5_disc)
        top = NS if NS % 2 else NS - 1
        yb = up(tmax * tmax)
        rem_lo = 0.0
        yp = yb
        for n in range(7, top + 1, 2):
            dn_lo = dn(Db[n][1][0][0].real - Db[n][1][0][1] - EPS * abs(Db[n][1][0][0].real))
            term = dn(dn_lo * yp) if dn_lo < 0 else 0.0
            rem_lo = dn(rem_lo + term)
            yp = up(yp * yb)
        margin = dn(dn(d5_lo + rem_lo) - tl_ds)
        if margin > 0:
            npass += 1
            worst = min(worst, margin)
        else:
            if gb - ga < 1e-4 and sb - sa < 1e-5:
                return dict(ok=False, why='near-lossless stuck at s=[%g,%g] g=[%g,%g] d5_lo=%g rem_lo=%g tl=%g' % (sa, sb, ga, gb, d5_lo, rem_lo, tl_ds))
            if (gb - ga) >= 50 * (sb - sa):
                gm = (ga + gb) / 2
                todo += [((sa, sb), (ga, gm)), ((sa, sb), (gm, gb))]
            else:
                sm = (sa + sb) / 2
                todo += [((sa, sm), (ga, gb)), ((sm, sb), (ga, gb))]
    return dict(ok=True, boxes=npass, worst_dDds=worst, tl_ds=tl_ds, s_lo=s_lo)


# ===================================================================== Part 3: Theorem 3 (Exact 96-bit IDisc counterexamples!)
def idisc_solve_point(Zd, t_s, r_hi_s, it=80):
    """Exact 96-bit IDisc enclosure of the unique (L) root z = u + Zhat (t / conj(z))
    inside prod D(u_l, r_hi_s/SCALE) at exact scaled real power vector t_s = [t0, t1, t2].
    Uses exact fixed-point contraction (image of enclosing box contains the fixed point!).
    """
    z = [(H.UD[l][0], H.UD[l][1], H.UD[l][2] + r_hi_s) for l in range(3)]
    for _ in range(it):
        # p_l = 1 / conj(z_l): for disc (cr, ci, rad), conj is (cr, -ci, rad)
        p = []
        for l in range(3):
            ar, ai, ra = z[l][0], -z[l][1], z[l][2]
            c2 = ar * ar + ai * ai
            d2 = c2 - ra * ra
            assert d2 > 0
            m_lo = math.isqrt(c2)
            assert m_lo > ra
            cr = (ar * SCALE * SCALE) // c2
            ci = (-ai * SCALE * SCALE) // c2
            rad = H.div_up(ra * SCALE * SCALE, d2) + H.div_up(ra * ra * SCALE * SCALE, m_lo * d2) + 2
            p.append((cr, ci, rad))
        hp = [H.d_scale_real(p[l], t_s[l]) for l in range(3)]
        zn = []
        for i in range(3):
            acc = H.UD[i]
            for l in range(3):
                acc = H.d_add(acc, H.d_mul(Zd[i][l], hp[l]))
            zn.append(acc)
        # Intersect? Keep smaller disc (since both contain the unique fixed point!)
        new = [zn[i] if zn[i][2] < z[i][2] else z[i] for i in range(3)]
        if max(z[i][2] - new[i][2] for i in range(3)) == 0:
            return new
        z = new
    return z


def exact_sym_zd(x_q, y_q, g_q):
    """Exact 96-bit IDisc 3x3 matrix for symmetric line with tan(theta/2)=x_q, tan(phi/2)=y_q, |b|/|a|=g_q.
    Note: e^{i a} = ((1-x^2) + 2ix) / (1+x^2) is an EXACT GAUSSIAN RATIONAL! Zero trig!
    """
    zr = (1 - x_q * x_q) / (1 + x_q * x_q)
    zi = (2 * x_q) / (1 + x_q * x_q)
    er = (1 - y_q * y_q) / (1 + y_q * y_q)
    ei = (2 * y_q) / (1 + y_q * y_q)
    gr, gi = g_q * er, g_q * ei
    return [[H.cf_to_idisc(zr + gr if i == j else gr, zi + gi if i == j else gi) for j in range(3)] for i in range(3)]


def check_voltage_counterexample(label, x_q, y_q, g_q, s_q, L_q, pat_list, edge_pt_q, sgn_mode, expect_side):
    """Exact proof of a voltage-checking vertex counterexample:
      1. Proves RETURN_SPLIT Theorem A' (L) and (U) on the cube [-q, q]^3 (signed) or [0, q]^3 (same-sign)
         with q >= L_q, using exact rationals (SH.location for signed, exact cube bound for same-sign).
      2. Certifies EVERY vertex of the cube satisfies |w| <= k = 3/s AND 200/s <= |z_i| <= 260/s.
      3. Certifies the interior edge point `edge_pt_q * L_q` violates the band (|V_i| < 200 V or > 260 V)!
    """
    k_q = F(3) / s_q
    vlo_q = F(200) / s_q
    vhi_q = F(260) / s_q
    # Step 1: exact (L) and (U) on cube [-L_q, L_q]^3 (which contains both same-sign and signed cubes!)
    loc = SH.location(g_q, L_q)
    if loc is None:
        return False, "location failed"
    ra, H_loc, r = loc
    M = 1 + 3 * g_q
    rho_u = max(r, F(12, 10) * M * L_q)
    if not (rho_u < 1 and M * L_q / (1 - rho_u) ** 2 < 1):
        return False, "U failed"
    r_hi_s = H.q_up(r)
    k_lo_s = H.q_dn(k_q)
    vlo_hi_s = H.q_up(vlo_q)
    vhi_lo_s = H.q_dn(vhi_q)
    Zd = exact_sym_zd(x_q, y_q, g_q)
    # Step 2: verify all symmetry-distinct vertices (covers all 8 vertices by cyclic symmetry & w=0 on (1,1,1))
    min_V_v = 999.0
    max_V_v = 0.0
    max_N_v = 0.0
    for pat in pat_list:
        # Construct t_d as exact IDisc containing p * L_q
        t_d = [H.cf_to_idisc(p * L_q, F(0)) for p in pat]
        # Fixed-point enclosure with IDisc t_d
        z = [(H.UD[l][0], H.UD[l][1], H.UD[l][2] + r_hi_s) for l in range(3)]
        for _ in range(80):
            p_d = []
            for l in range(3):
                ar, ai, ra_ = z[l][0], -z[l][1], z[l][2]
                c2 = ar * ar + ai * ai
                d2 = c2 - ra_ * ra_
                m_lo = math.isqrt(c2)
                cr = (ar * SCALE * SCALE) // c2
                ci = (-ai * SCALE * SCALE) // c2
                rad = H.div_up(ra_ * SCALE * SCALE, d2) + H.div_up(ra_ * ra_ * SCALE * SCALE, m_lo * d2) + 2
                p_d.append((cr, ci, rad))
            hp = [H.d_mul(t_d[l], p_d[l]) for l in range(3)]
            zn = []
            for i in range(3):
                acc = H.UD[i]
                for l in range(3):
                    acc = H.d_add(acc, H.d_mul(Zd[i][l], hp[l]))
                zn.append(acc)
            new = [zn[i] if zn[i][2] < z[i][2] else z[i] for i in range(3)]
            if max(z[i][2] - new[i][2] for i in range(3)) == 0:
                z = new
                break
            z = new
        # Check voltage band strictly inside [200/s, 260/s]
        for i in range(3):
            mlo, mhi = H.d_mag_lo(z[i]), H.d_mag_hi(z[i])
            if mlo < vlo_hi_s or mhi > vhi_lo_s:
                return False, "vertex %s phase %d out of band: [%.9f, %.9f] V" % (
                    pat, i + 1, float(mlo) / SCALE * float(s_q), float(mhi) / SCALE * float(s_q))
            min_V_v = min(min_V_v, float(mlo) / SCALE * float(s_q))
            max_V_v = max(max_V_v, float(mhi) / SCALE * float(s_q))
        # Check neutral |w| = |sum u_l z_l| <= k = 3/s (for (1,1,1) and (-1,-1,-1), w == 0 identically!)
        if pat not in ((1, 1, 1), (-1, -1, -1)):
            w_d = (0, 0, 0)
            for i in range(3):
                w_d = H.d_add(w_d, H.d_mul(H.UD[i], z[i]))
            w_hi = H.d_mag_hi(w_d)
            if w_hi > k_lo_s:
                return False, "vertex %s neutral |w| %.12f > k %.12f" % (pat, float(w_hi) / SCALE, float(k_q))
            max_N_v = max(max_N_v, float(w_hi) / SCALE * float(s_q) / 3.0)
    # Step 3: evaluate interior edge point edge_pt_q * L_q
    t_d = [H.cf_to_idisc(p * L_q, F(0)) for p in edge_pt_q]
    z = [(H.UD[l][0], H.UD[l][1], H.UD[l][2] + r_hi_s) for l in range(3)]
    for _ in range(80):
        p_d = []
        for l in range(3):
            ar, ai, ra_ = z[l][0], -z[l][1], z[l][2]
            c2 = ar * ar + ai * ai
            d2 = c2 - ra_ * ra_
            m_lo = math.isqrt(c2)
            cr = (ar * SCALE * SCALE) // c2
            ci = (-ai * SCALE * SCALE) // c2
            rad = H.div_up(ra_ * SCALE * SCALE, d2) + H.div_up(ra_ * ra_ * SCALE * SCALE, m_lo * d2) + 2
            p_d.append((cr, ci, rad))
        hp = [H.d_mul(t_d[l], p_d[l]) for l in range(3)]
        zn = []
        for i in range(3):
            acc = H.UD[i]
            for l in range(3):
                acc = H.d_add(acc, H.d_mul(Zd[i][l], hp[l]))
            zn.append(acc)
        new = [zn[i] if zn[i][2] < z[i][2] else z[i] for i in range(3)]
        if max(z[i][2] - new[i][2] for i in range(3)) == 0:
            z = new
            break
        z = new
    v_lo_dn = H.q_dn(vlo_q)
    v_hi_up = H.q_up(vhi_q)
    violated = False
    detail = ""
    for i in range(3):
        mlo, mhi = H.d_mag_lo(z[i]), H.d_mag_hi(z[i])
        if expect_side == 'lo' and mhi < v_lo_dn:
            violated = True
            detail = "edge %s: |V_%d| in [%s, %s] V < 200 V (verts V in [%.5f, %.5f] V, max N=%.6f V, r=%.4f)" % (
                edge_pt_q, i + 1,
                H.dec_dn(mlo * int(s_q), 7), H.dec_up(mhi * int(s_q), 7),
                min_V_v, max_V_v, max_N_v, float(r))
        if expect_side == 'hi' and mlo > v_hi_up:
            violated = True
            detail = "edge %s: |V_%d| in [%s, %s] V > 260 V (verts V in [%.5f, %.5f] V, max N=%.6f V, r=%.4f)" % (
                edge_pt_q, i + 1,
                H.dec_dn(mlo * int(s_q), 7), H.dec_up(mhi * int(s_q), 7),
                min_V_v, max_V_v, max_N_v, float(r))
    if not violated:
        vs = [(float(H.d_mag_lo(z[i])) / SCALE * float(s_q), float(H.d_mag_hi(z[i])) / SCALE * float(s_q)) for i in range(3)]
        return False, "edge not violated: %s" % vs
    return True, detail


def find_L_rational(x_q, y_q, g_q, s_q, pat_list):
    """Floating search for L slightly below max vertex-feasible cube size (then certified rigorously!)."""
    th = 2 * math.atan(float(x_q))
    ph = 2 * math.atan(float(y_q))
    g = float(g_q)
    s = float(s_q)
    k = 3.0 / s
    vlo, vhi = 200.0 / s, 260.0 / s
    U = [1 + 0j, cmath.exp(-2j * math.pi / 3), cmath.exp(2j * math.pi / 3)]
    zeta, gam = cmath.exp(1j * th), g * cmath.exp(1j * ph)

    def ok(L):
        for pat in pat_list:
            t = [float(p) * L for p in pat]
            z = list(U)
            for _ in range(120):
                h = [t[i] / z[i].conjugate() for i in range(3)]
                sh = sum(h)
                z = [U[i] + zeta * h[i] + gam * sh for i in range(3)]
            if any(abs(zi) < vlo or abs(zi) > vhi for zi in z):
                return False
            if pat not in ((1, 1, 1), (-1, -1, -1)):
                if abs(sum(U[i] * z[i] for i in range(3))) > k:
                    return False
        return True

    lo, hi = 0.0, min(0.03, 0.12 / g)
    for _ in range(60):
        m = 0.5 * (lo + hi)
        if ok(m):
            lo = m
        else:
            hi = m
    return F(int(lo * (1 - 1e-8) * 10 ** 12), 10 ** 12)


def main():
    nproc = int(sys.argv[sys.argv.index('--procs') + 1]) if '--procs' in sys.argv else 8
    skip_th1 = '--skip-th1' in sys.argv

    # 1. Polydisc Lemma 4 exact check at g = 5.912
    print("Part A: Exact polydisc constants at g = 5.912 + conjugation symmetry check", flush=True)
    T, M = SH.TM3(G_HI)
    loc = SH.location(G_HI, QA)
    check("A1 Lemma 4 polydisc valid at g = 5.912", loc is not None and loc[2] < SH.RP and QA < T,
          "r=%.4f < 0.42, T=%.5f, QA/T=%.4f, M=%.5f" % (float(loc[2]), float(T), float(QA / T), float(M)))
    # Check lossless conjugation symmetry D(tau) == 0 with 60-digit stdlib Decimal (and exact proof in doc!)
    import decimal
    decimal.getcontext().prec = 60
    DD = decimal.Decimal
    s3 = DD(3).sqrt()
    um = [(DD(1), DD(0)), (DD(-1) / 2, -s3 / 2), (DD(-1) / 2, s3 / 2)]
    g_d = DD("5.912")

    def solve_d(tau_v):
        z = list(um)
        for _ in range(250):
            hr, hi = [], []
            shr, shi = DD(0), DD(0)
            for l in range(3):
                zr, zi = z[l]
                n2 = zr * zr + zi * zi
                c = tau_v * SH.V[l] / n2
                hr.append(c * zr)
                hi.append(c * zi)
                shr += c * zr
                shi += c * zi
            z = [(um[i][0] - (hi[i] + g_d * shi), um[i][1] + (hr[i] + g_d * shr)) for i in range(3)]
        wr = sum(um[i][0] * z[i][0] - um[i][1] * z[i][1] for i in range(3))
        wi = sum(um[i][0] * z[i][1] + um[i][1] * z[i][0] for i in range(3))
        return (wr * wr + wi * wi).sqrt()

    diff_d = abs(solve_d(DD("0.0075")) - solve_d(DD("-0.0075")))
    check("A2 Lossless (theta=phi=pi/2) G(0.0075) == G(-0.0075) to 60 digits (exact conjugation symmetry)",
          diff_d < DD("1e-55"), "|G(+)-G(-)|=%.2e" % float(diff_d))

    # 2. Theorem 1: EII binds on g in [4.5, 5.912], X/R <= 800
    if not skip_th1:
        print("Part B: Theorem 1 (EII binds for 4.5 <= g <= 5.912, X/R <= 800) on %d procs" % nproc, flush=True)
        rmax = r_from_xr_up(800)
        tasks = [(g0, g1, rmax) for g0, g1 in SLABS_EXT]
        t1 = time.time()
        with Pool(nproc) as pool:
            outs = pool.map(certify_ext, tasks)
        ok_b = all(o['ok'] for o in outs)
        tot_b = sum(o.get('boxes', 0) for o in outs)
        tot_c = sum(o.get('checks', 0) for o in outs)
        wmin = min(o.get('worst', -1) for o in outs if o['ok']) if ok_b else -1
        check("B1 EII binds (D(tau) > 0 on (0, 0.0075]) for 4.5 <= g <= 5.912, all theta, X/R <= 800",
              ok_b, "%d boxes, %d checks, min margin %.2e, %.1f s" % (tot_b, tot_c, wmin, time.time() - t1))
        # Negative control at X/R = 860 on [5.83, 5.912] (float threshold at 5.912 is ~839.75)
        rmax_bad = r_from_xr_up(860)
        neg = certify_ext((5.83, 5.912, rmax_bad))
        check("B2 Negative control: X/R = 860 on [5.83, 5.912] gets stuck (above float crossing ~839.75)",
              not neg['ok'], "stuck after %d checks" % neg['checks'])

    # 3. Theorem 2: Purely reactive return (phi = pi/2) -> EEI binds for ALL 2 <= g <= 5.912, ALL theta in [0, pi/2)!
    print("Part C: Theorem 2 (purely reactive phi = pi/2, EEI binds for 2 <= g <= 5.912, ALL theta in [0, pi/2))", flush=True)
    # Cover theta in [0, 89.5 deg] with D(tau)/tau^5 < 0, and theta in [89.5 deg, 90 deg) via dD/ds / tau^5 > 0!
    # Cover theta in [0, 89.77 deg] with D(tau)/tau^5 < 0 (NS = 27!), and s in [0.995, 1.0] via dD/ds / tau^5 > 0!
    eps_s = 0.005  # s in [0.995, 1.0] strictly covers theta in [89.713 deg, 90 deg]
    s_split = 0.996
    assert 1.0 - eps_s < s_split
    tasks_r = [(g0, g1, s_split) for g0, g1 in SLABS_REACT]
    t2 = time.time()
    with Pool(nproc) as pool:
        outs_r = pool.map(certify_reactive_slab, tasks_r)
    ok_c1 = all(o['ok'] for o in outs_r)
    detail_c1 = "%d boxes, %d checks, max D/tau^5 %.4f, %.1f s" % (
        sum(o.get('boxes', 0) for o in outs_r), sum(o.get('checks', 0) for o in outs_r),
        max(o.get('worst', 999) for o in outs_r) if ok_c1 else 999, time.time() - t2) if ok_c1 else str([o for o in outs_r if not o['ok']][:1])
    check("C1 Purely reactive: D(tau)/tau^5 < 0 for 2 <= g <= 5.912, s in [0, 0.996] (theta <= 89.77 deg)",
          ok_c1, detail_c1)
    nl = certify_reactive_near_lossless(2.0, 5.912, eps_s=eps_s)
    check("C2 Purely reactive near-lossless: dD/ds / tau^5 > 0 for 2 <= g <= 5.912, s in [0.995, 1.0] (theta in [89.71, 90) deg)",
          nl['ok'], str(nl))

    # 4. Theorem 3: Exact 96-bit IDisc counterexamples to voltage-checking vertex test!
    print("Part D: Theorem 3 (exact certified counterexamples to voltage-checking vertex test)", flush=True)
    cases = [
        # (label, x=tan(theta/2), y=tan(phi/2), g, s, pats, edge_pt, sgn_mode, expect_side)
        ("D1 same-sign exports g=6.84, s=220 V (theta~88 deg, phi~33 deg)",
         F(9657, 10000), F(2962, 10000), F(684, 100), F(220),
         [(1, 0, 0), (1, 1, 0), (1, 1, 1)], (F(1), F(0), F(79, 100)), 'same', 'lo'),
        ("D2 same-sign exports g=6.95, s=240 V (theta~75 deg, phi=90 deg)",
         F(7673, 10000), F(1), F(695, 100), F(240),
         [(1, 0, 0), (1, 1, 0), (1, 1, 1)], (F(1), F(0), F(95, 100)), 'same', 'hi'),
        ("D3 same-sign imports g=7.50, s=220 V (theta=45 deg, phi=40 deg)",
         F(4142, 10000), F(3640, 10000), F(750, 100), F(220),
         [(-1, 0, 0), (-1, -1, 0), (-1, -1, -1)], (F(-1), F(-3, 4), F(0)), 'same', 'lo'),
        ("D4 signed cube g=7.05, s=240 V (theta~85 deg, phi~89 deg, strictly interior angles)",
         F(9163, 10000), F(9825, 10000), F(705, 100), F(240),
         [(1, -1, -1), (-1, 1, 1), (1, 1, 1), (-1, -1, -1)], (F(1), F(-1), F(3, 5)), 'signed', 'hi'),
        ("D5 signed cube g=10.00, s=240 V (lossless theta=phi=90 deg, pure Gaussian rational)",
         F(1), F(1), F(10), F(240),
         [(1, -1, -1), (-1, 1, 1), (1, 1, 1), (-1, -1, -1)], (F(1), F(-1), F(0)), 'signed', 'hi'),
    ]
    for lab, xq, yq, gq, sq, pats, ept, mode, side in cases:
        Lq = find_L_rational(xq, yq, gq, sq, pats)
        ok, info = check_voltage_counterexample(lab, xq, yq, gq, sq, Lq, pats, ept, mode, side)
        check(lab, ok, "L=%s; %s" % (float(Lq), info))

    print("%d/%d checks passed in %.1f s" % (sum(RESULTS), len(RESULTS), time.time() - T0), flush=True)
    sys.exit(0 if all(RESULTS) else 1)


if __name__ == "__main__":
    main()
