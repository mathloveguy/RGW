#!/usr/bin/env python3
"""Exact scaled-integer complex disc arithmetic (IDisc, SCALE = 2**96) and
holomorphic vertex-ray Taylor-Cauchy enclosures for R16's untransposed line model.

Standard library only. All disc operations use exact Python integer arithmetic
with outward rounding (floor/ceil shifts and math.isqrt) -- zero floating-point
rounding inside any certificate. Used by second_order_cert.py and one_direction.py.

Model notation (as in UNTRANSPOSED_CORNERS, RETURN_SPLIT, CLOSED_FORM):
  z = u + Zhat h,  h_i = t_i / conj(z_i),  w = v^T h,  v = Zhat^T u,
  u = (1, exp(-2pi i/3), exp(2pi i/3)),  c_j = u_j v_j,  c_S = sum_{j in S} c_j.
Along a vertex ray t = sigma * lam * 1_S (sigma in {+1, -1}, lam >= 0),
complexifying (tau in C, conj(z) -> z_tilde) gives the holomorphic extension
omega_S(tau) = sum_{n >= 1} a_{S,n} tau^n with a_{S,1} = c_S, a_{S,2} = w_{2,S}/2.
"""
import math
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import return_split as R  # noqa: E402

SHIFT = 96
SCALE = 1 << SHIFT


def isqrt_up(n):
    """Exact ceil(sqrt(n)) for integer n >= 0 (returns 0 for n <= 0)."""
    if n <= 0:
        return 0
    r = math.isqrt(n)
    return r if r * r == n else r + 1


def div_up(a, b):
    """Exact ceil(a / b) for integers with b > 0."""
    return -((-a) // b)


def div_dn(a, b):
    """Exact floor(a / b) for integers with b > 0."""
    return a // b


def q_dn(q):
    """Exact floor(q * SCALE) for Fraction/int q."""
    q = F(q)
    return (q.numerator << SHIFT) // q.denominator


def q_up(q):
    """Exact ceil(q * SCALE) for Fraction/int q."""
    q = F(q)
    return -((-q.numerator << SHIFT) // q.denominator)


def to_frac_dn(s_int):
    return F(s_int, SCALE)


def to_frac_up(s_int):
    return F(s_int, SCALE)


def dec_dn(s_int, digits=6):
    """Decimal string rounded DOWN (strictly <= s_int / SCALE) with `digits` decimals."""
    m = 10 ** digits
    v = (s_int * m) // SCALE
    neg = v < 0
    av = -v if neg else v
    return ("-" if neg else "") + "%d.%0*d" % (av // m, digits, av % m)


def dec_up(s_int, digits=6):
    """Decimal string rounded UP (strictly >= s_int / SCALE) with `digits` decimals."""
    m = 10 ** digits
    v = -((-s_int * m) // SCALE)
    neg = v < 0
    av = -v if neg else v
    return ("-" if neg else "") + "%d.%0*d" % (av // m, digits, av % m)


def cf_to_idisc(qr, qi):
    """Exact complex Fraction (qr, qi) -> IDisc (cr, ci, rad) containing qr + i*qi."""
    rlo, rhi = q_dn(qr), q_up(qr)
    ilo, ihi = q_dn(qi), q_up(qi)
    dr, di = rhi - rlo, ihi - ilo
    return (rlo, ilo, isqrt_up(dr * dr + di * di))


def r_to_idisc(lo_s, hi_s):
    """Scaled real interval [lo_s, hi_s] (lo_s <= hi_s) -> IDisc containing it."""
    c = (lo_s + hi_s) >> 1
    rad = max(c - lo_s, hi_s - c)
    return (c, 0, rad)


def d_add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def d_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] + b[2])


def d_neg(a):
    return (-a[0], -a[1], a[2])


def d_conj(a):
    return (a[0], -a[1], a[2])


def d_mul(a, b):
    """Outward-rounded product of two IDiscs.
    cr = floor((ar*br - ai*bi)/SCALE), ci = floor((ar*bi + ai*br)/SCALE);
    rounding error is in [0, 1) per coordinate, so Euclidean distance < sqrt(2) < 2 ulp.
    """
    ar, ai, ra = a
    br, bi, rb = b
    cr = (ar * br - ai * bi) >> SHIFT
    ci = (ar * bi + ai * br) >> SHIFT
    ma = isqrt_up(ar * ar + ai * ai)
    mb = isqrt_up(br * br + bi * bi)
    rad = div_up(ma * rb + mb * ra + ra * rb, SCALE) + 2
    return (cr, ci, rad)


def d_scale_real(a, s_int):
    """Outward-rounded product of IDisc a by real scaled integer s_int/SCALE."""
    ar, ai, ra = a
    cr = (ar * s_int) >> SHIFT
    ci = (ai * s_int) >> SHIFT
    rad = div_up(ra * abs(s_int), SCALE) + 2
    return (cr, ci, rad)


def d_mag_hi(a):
    return isqrt_up(a[0] * a[0] + a[1] * a[1]) + a[2]


def d_mag_lo(a):
    m = math.isqrt(a[0] * a[0] + a[1] * a[1]) - a[2]
    return m if m > 0 else 0


def d_abs2(a):
    """Scaled (lo, hi) enclosing |a|^2."""
    ml = d_mag_lo(a)
    mh = d_mag_hi(a)
    return (div_dn(ml * ml, SCALE), div_up(mh * mh, SCALE))


def d_re_prod(a, b):
    """Scaled (lo, hi) enclosing Re(conj(a) * b)."""
    p = d_mul(d_conj(a), b)
    return (p[0] - p[2], p[0] + p[2])


def d_re_conj_dot(a, b):
    """Direct exact scaled (lo, hi) enclosing Re(conj(a) * b) = ar*br + ai*bi (+ radius terms)."""
    ar, ai, ra = a
    br, bi, rb = b
    mid_n = ar * br + ai * bi
    ma = isqrt_up(ar * ar + ai * ai)
    mb = isqrt_up(br * br + bi * bi)
    err_n = ma * rb + mb * ra + ra * rb
    return (div_dn(mid_n - err_n, SCALE), div_up(mid_n + err_n, SCALE))


# Exact unit cube roots U = (1, (-1 - i*sqrt(3))/2, (-1 + i*sqrt(3))/2)
_SQRT3_LO = math.isqrt(3 * SCALE * SCALE)
_H = SCALE >> 1
_S3M = _SQRT3_LO >> 1
# 0 <= sqrt(3)*SCALE/2 - _S3M < 1.5 < 2
UD = [
    (SCALE, 0, 0),
    (-_H, -_S3M, 2),
    (-_H, _S3M, 2),
]


def zh_to_idisc(Rm):
    """Convert return_split.rational_matrix(Zh) (3x3 of (rr, ri) Fractions) to IDisc 3x3."""
    return [[cf_to_idisc(Rm[i][j][0], Rm[i][j][1]) for j in range(3)] for i in range(3)]


def ray_taylor_data(Zd, S, N=14, Rp_num=21, Rp_den=50):
    """Rigorous holomorphic Taylor-Cauchy data for vertex ray S of matrix Zd (IDisc 3x3).

    Returns dict with:
      ws: list [a_1, ..., a_N] of IDiscs enclosing omega_S(tau) = sum_{n>=1} a_n tau^n
          (a_1 = c_S, a_2 = w_{2,S}/2, a_3 = w_{3,S}/6)
      T_lo: exact scaled int such that T = T_lo / SCALE <= T_S (polydisc convergence radius)
      Bw_hi: exact scaled int such that |omega_S(tau)/tau| <= Bw_hi / SCALE for |tau| <= T
      v: list of 3 IDiscs for v = Zhat^T u
      m_hi: list [|a_1|_hi, ..., |a_N|_hi]
    """
    v = []
    for j in range(3):
        acc = (0, 0, 0)
        for i in range(3):
            acc = d_add(acc, d_mul(Zd[i][j], UD[i]))
        v.append(acc)
    p = [[UD[l] for l in range(3)]]
    z = [[UD[l] for l in range(3)]]
    for n in range(1, N):
        zn = []
        for i in range(3):
            acc = (0, 0, 0)
            for l in S:
                acc = d_add(acc, d_mul(Zd[i][l], p[n - 1][l]))
            zn.append(acc)
        z.append(zn)
        pn = []
        for l in range(3):
            if l in S:
                acc = (0, 0, 0)
                for m in range(1, n + 1):
                    acc = d_add(acc, d_mul(d_conj(z[m][l]), p[n - m][l]))
                pn.append(d_mul(d_neg(UD[l]), acc))
            else:
                pn.append((0, 0, 0))
        p.append(pn)
    ws = []
    for n in range(1, N + 1):
        acc = (0, 0, 0)
        for l in S:
            acc = d_add(acc, d_mul(v[l], p[n - 1][l]))
        ws.append(acc)
    # R/(1-R) exact upper bound scaled by SCALE
    rfac_hi = div_up(Rp_num * SCALE, Rp_den - Rp_num)
    mZ_hi = 0
    Znorm_hi = 0
    for i in range(3):
        Zu = (0, 0, 0)
        a_sum = 0
        for l in S:
            Zu = d_add(Zu, d_mul(Zd[i][l], UD[l]))
            a_sum += d_mag_hi(Zd[i][l])
        mZ_hi = max(mZ_hi, d_mag_hi(Zu) + div_up(rfac_hi * a_sum, SCALE))
        Znorm_hi = max(Znorm_hi, a_sum)
    if mZ_hi <= 0 or Znorm_hi <= 0:
        raise ValueError("degenerate line matrix on set " + str(S))
    T_self = div_dn(Rp_num * SCALE * SCALE, Rp_den * mZ_hi)
    num_c = 999 * (Rp_den - Rp_num) * (Rp_den - Rp_num)
    den_c = 1000 * Rp_den * Rp_den
    T_con = div_dn(num_c * SCALE * SCALE, den_c * Znorm_hi)
    T_lo = min(T_self, T_con)
    v_sum = sum(d_mag_hi(v[l]) for l in S)
    c_hi = d_mag_hi(ws[0])
    Bw_hi = c_hi + div_up(rfac_hi * v_sum, SCALE)
    m_hi = [d_mag_hi(a) for a in ws]
    return dict(ws=ws, T_lo=T_lo, Bw_hi=Bw_hi, v=v, m_hi=m_hi, N=N, Rp=F(Rp_num, Rp_den))


def tail_div_lam_hi(Bw_hi, T_lo, N, lam_hi):
    """Exact scaled upper bound on sum_{n>=N+1} (Bw/T^{n-1}) * lam^{n-1} = Bw * (lam/T)^N / (1 - lam/T).
    Requires 0 <= lam_hi < T_lo.
    """
    assert 0 <= lam_hi < T_lo
    if lam_hi == 0:
        return 0
    num = Bw_hi * (lam_hi ** N)
    den = (T_lo ** (N - 1)) * (T_lo - lam_hi)
    return div_up(num, den)


def tail_rem_from_hi(Bw_hi, T_lo, N, M, lam_hi):
    """Exact scaled upper bound on |sum_{n>=N+1} a_n tau^{n-1-M}| for |tau| <= lam_hi/SCALE < T_lo/SCALE
    (tail beyond index N of the remainder R_M(tau) = sum_{n>=M+1} a_n tau^{n-1-M}).
    Since |a_n| <= Bw/T^{n-1},
      sum_{n=N+1}^inf (Bw / T^{n-1}) * lam^{n-1-M}
      = (Bw / T^M) * (lam/T)^{N-M} / (1 - lam/T)
      = Bw * lam^{N-M} / (T^{N-1} * (T - lam))  (unscaled).
    With Bw_hi, lam_hi, T_lo all scaled by SCALE:
      scaled_result = Bw_hi * lam_hi^{N-M} * SCALE^M / (T_lo^{N-1} * (T_lo - lam_hi)).
    """
    assert 0 <= lam_hi < T_lo and 0 <= M <= N
    if M == N:
        return div_up(Bw_hi * (SCALE ** M), (T_lo ** (N - 1)) * (T_lo - lam_hi))
    num = Bw_hi * (lam_hi ** (N - M)) * (SCALE ** M)
    den = (T_lo ** (N - 1)) * (T_lo - lam_hi)
    return div_up(num, den)


def poly_eval_point(ws, Bw_hi, T_lo, sgn, lam_s, N=None):
    """Evaluate IDisc enclosing w_S(sgn * lam) / (sgn * lam) at exact point lam = lam_s / SCALE."""
    if N is None:
        N = len(ws)
    assert 0 <= lam_s < T_lo
    t = lam_s if sgn > 0 else -lam_s
    acc = ws[N - 1]
    for j in range(N - 2, -1, -1):
        acc = d_add(d_scale_real(acc, t), ws[j])
    tl = tail_div_lam_hi(Bw_hi, T_lo, N, lam_s)
    return (acc[0], acc[1], acc[2] + tl)


def poly_eval_interval(ws, Bw_hi, T_lo, m_hi, sgn, la_s, lb_s, N=None):
    """Sharp IDisc enclosing w_S(sgn * lam) / (sgn * lam) for ALL lam in [la_s/SCALE, lb_s/SCALE],
    via mean-value centered form around midpoint m = (la+lb)/2 with derivative bound on [0, lb].
    """
    if N is None:
        N = len(ws)
    assert 0 <= la_s <= lb_s < T_lo
    if la_s == lb_s:
        return poly_eval_point(ws, Bw_hi, T_lo, sgn, lb_s, N)
    mid_s = (la_s + lb_s) >> 1
    rad_s = max(mid_s - la_s, lb_s - mid_s)
    # Center value of degree-N polynomial at sgn*mid
    t = mid_s if sgn > 0 else -mid_s
    acc = ws[N - 1]
    for j in range(N - 2, -1, -1):
        acc = d_add(d_scale_real(acc, t), ws[j])
    # Derivative bound |P'(tau)| <= sum_{j=1}^{N-1} j * |a_{j+1}| * lb^{j-1}
    # (note ws[j] = a_{j+1}, multiplied by tau^j)
    d_hi = 0
    lp = SCALE  # lb^0 scaled by SCALE
    for j in range(1, N):
        d_hi += div_up(j * m_hi[j] * lp, SCALE)
        lp = div_up(lp * lb_s, SCALE)
    mv_err = div_up(d_hi * rad_s, SCALE)
    tl = tail_div_lam_hi(Bw_hi, T_lo, N, lb_s)
    return (acc[0], acc[1], acc[2] + mv_err + tl)


def rem_tail_hi(data, M, lam_hi):
    """Exact scaled upper bound on |R_M(tau)| where w_S(tau)/tau = sum_{j=0}^{M-1} ws[j] tau^j + tau^M R_M(tau),
    for ALL |tau| <= lam_hi / SCALE < T_lo / SCALE.
    Here M >= 1, and R_M(tau) = sum_{j=M}^{N-1} ws[j] tau^{j-M} + sum_{n>=N+1} a_n tau^{n-1-M}.
    """
    N = data['N']
    m_hi = data['m_hi']
    acc = 0
    lp = SCALE
    for j in range(M, N):
        acc += div_up(m_hi[j] * lp, SCALE)
        lp = div_up(lp * lam_hi, SCALE)
    acc += tail_rem_from_hi(data['Bw_hi'], data['T_lo'], N, M, lam_hi)
    return acc


def deriv_abs2_div_lam2_interval(data, sgn, la_s, lb_s):
    """Scaled (lo, hi) enclosing d/dlam (|w_S(sgn*lam)/lam|^2) for ALL lam in [la_s/SCALE, lb_s/SCALE].
    If g(lam) = w_S(sgn*lam)/(sgn*lam), then d/dlam |g(lam)|^2 = 2 Re(conj(g(lam)) * g'(lam)).
    """
    ws, Bw_hi, T_lo, m_hi, N = data['ws'], data['Bw_hi'], data['T_lo'], data['m_hi'], data['N']
    assert 0 <= la_s <= lb_s < T_lo
    g_d = poly_eval_interval(ws, Bw_hi, T_lo, m_hi, sgn, la_s, lb_s, N)
    # g'(lam) = sgn * (sum_{j=1}^{N-1} j * ws[j] * (sgn*lam)^{j-1} + tail')
    # Cauchy bound on |tail'| = sum_{n>=N+1} (n-1) (Bw / T^{n-1}) lam^{n-2}
    #   = (Bw / T) * x^{N-1} * (N - (N-1)*x) / (1-x)^2  where x = lam/T!
    # Check: sum_{k>=N} k x^{k-1} = d/dx (x^N / (1-x)) = (N x^{N-1}(1-x) + x^N) / (1-x)^2 = x^{N-1}(N - (N-1)x)/(1-x)^2.
    # Multiply by Bw / T (unscaled): with Bw_hi, T_lo, lb_s scaled by SCALE:
    #   scaled = Bw_hi * lb_s^{N-1} * (N * T_lo - (N-1) * lb_s) * SCALE / (T_lo^{N-1} * (T_lo - lb_s)^2).
    mid_s = (la_s + lb_s) >> 1
    rad_s = max(mid_s - la_s, lb_s - mid_s)
    t = mid_s if sgn > 0 else -mid_s
    # Horner for P'(t) = sum_{j=1}^{N-1} j ws[j] t^{j-1}
    acc = (ws[N - 1][0] * (N - 1), ws[N - 1][1] * (N - 1), ws[N - 1][2] * (N - 1))
    for j in range(N - 2, 0, -1):
        cj = (ws[j][0] * j, ws[j][1] * j, ws[j][2] * j)
        acc = d_add(d_scale_real(acc, t), cj)
    if sgn < 0:
        acc = d_neg(acc)
    # P'' bound for mean-value error
    d2_hi = 0
    lp = SCALE
    for j in range(2, N):
        d2_hi += div_up(j * (j - 1) * m_hi[j] * lp, SCALE)
        lp = div_up(lp * lb_s, SCALE)
    mv_err = div_up(d2_hi * rad_s, SCALE)
    # tail' bound
    if lb_s == 0:
        tl1 = 0
    else:
        num = Bw_hi * (lb_s ** (N - 1)) * (N * T_lo - (N - 1) * lb_s) * SCALE
        den = (T_lo ** (N - 1)) * ((T_lo - lb_s) ** 2)
        tl1 = div_up(num, den)
    gp_d = (acc[0], acc[1], acc[2] + mv_err + tl1)
    lo, hi = d_re_conj_dot(g_d, gp_d)
    return (2 * lo, 2 * hi)


def self_test():
    """Exact verification of IDisc primitives, Taylor-Cauchy enclosure, and derivative bound
    against independent high-precision Fraction / Decimal / finite-difference checks (stdlib only).
    """
    import decimal
    decimal.getcontext().prec = 60
    D = decimal.Decimal
    ok_all = True

    def chk(name, cond, msg=""):
        nonlocal ok_all
        ok_all = ok_all and bool(cond)
        print("%s %s%s" % ("PASS" if cond else "FAIL", name, (": " + msg) if msg else ""), flush=True)

    # 1. Exact check of d_mul, d_re_conj_dot, tail_rem_from_hi, UD
    s3_dec = D(3).sqrt()
    u1_err = abs(D(UD[1][1]) / D(SCALE) - (-s3_dec / 2))
    chk("T1 UD contains cube roots of unity to 60 digits", u1_err <= D(UD[1][2]) / D(SCALE),
        "err=%.2e <= rad=%.2e" % (float(u1_err), float(D(UD[1][2]) / D(SCALE))))

    # Negative-number shift check in d_mul
    a = cf_to_idisc(F(-7, 13), F(11, 17))
    b = cf_to_idisc(F(5, 19), F(-23, 29))
    pr_ex = (F(-7, 13) * F(5, 19) - F(11, 17) * F(-23, 29), F(-7, 13) * F(-23, 29) + F(11, 17) * F(5, 19))
    ab = d_mul(a, b)
    dr = F(ab[0], SCALE) - pr_ex[0]
    di = F(ab[1], SCALE) - pr_ex[1]
    chk("T2 d_mul exact rational containment (signed coords)", dr * dr + di * di <= F(ab[2], SCALE) ** 2)

    dot_ex = F(-7, 13) * F(5, 19) + F(11, 17) * F(-23, 29)
    dlo, dhi = d_re_conj_dot(a, b)
    chk("T3 d_re_conj_dot exact rational containment", F(dlo, SCALE) <= dot_ex <= F(dhi, SCALE))

    # 2. Check ray_taylor_data against direct 60-digit Decimal solve on hardest grid lines
    def solve_dec(Rm, S, sgn, lam_f):
        def f2d(q):
            return D(q.numerator) / D(q.denominator)
        u = [(D(1), D(0)), (D(-1) / 2, -s3_dec / 2), (D(-1) / 2, s3_dec / 2)]
        Z = [[(f2d(Rm[i][j][0]), f2d(Rm[i][j][1])) for j in range(3)] for i in range(3)]
        lam = f2d(lam_f) * sgn
        z = list(u)
        for _ in range(250):
            zn = []
            for i in range(3):
                sr, si = u[i]
                for l in S:
                    # Z[i][l] * lam / conj(z[l]) = lam * Z[i][l] * z[l] / |z[l]|^2
                    zr, zi = z[l]
                    n2 = zr * zr + zi * zi
                    pr = lam * (zr / n2)
                    pi = lam * (zi / n2)
                    ar, ai = Z[i][l]
                    sr += ar * pr - ai * pi
                    si += ar * pi + ai * pr
                zn.append((sr, si))
            z = zn
        wr, wi = D(0), D(0)
        for i in range(3):
            ur, ui = u[i]
            zr, zi = z[i]
            wr += ur * zr - ui * zi
            wi += ur * zi + ui * zr
        return wr / lam, wi / lam

    worst_rel = 0.0
    for idx in (2800, 4920, 1730, 9540, 8224, 9551):
        Rm = R.rational_matrix(R.rows[idx]['Zh'])
        Zd = zh_to_idisc(Rm)
        for S in ((0,), (0, 1), (0, 2)):
            dt = ray_taylor_data(Zd, S, N=14)
            for sgn in (1, -1):
                lam_f = F(12, 1000)
                wr, wi = solve_dec(Rm, S, sgn, lam_f)
                la, lb = q_dn(lam_f), q_up(lam_f)
                wd = poly_eval_point(dt['ws'], dt['Bw_hi'], dt['T_lo'], sgn, lb)
                er = wr - D(wd[0]) / D(SCALE)
                ei = wi - D(wd[1]) / D(SCALE)
                err = (er * er + ei * ei).sqrt()
                rad = D(wd[2]) / D(SCALE)
                assert err <= rad, "FAIL %d %s %d: %s > %s" % (idx, S, sgn, err, rad)
                worst_rel = max(worst_rel, float(err / rad) if rad > 0 else 0.0)
                # Check interval [0.008, 0.012] contains wr, wi
                la2, lb2 = q_dn(F(8, 1000)), q_up(F(12, 1000))
                wi2 = poly_eval_interval(dt['ws'], dt['Bw_hi'], dt['T_lo'], dt['m_hi'], sgn, la2, lb2)
                er2 = wr - D(wi2[0]) / D(SCALE)
                ei2 = wi - D(wi2[1]) / D(SCALE)
                assert (er2 * er2 + ei2 * ei2).sqrt() <= D(wi2[2]) / D(SCALE)
                # Check rem_tail_hi for M=2 and M=3
                rm2 = rem_tail_hi(dt, 2, lb)
                # compare |w/lam - a_1 - a_2*(sgn*lam)| / lam^2
                t = D(sgn) * (D(lam_f.numerator) / D(lam_f.denominator))
                a1r, a1i = D(dt['ws'][0][0]) / D(SCALE), D(dt['ws'][0][1]) / D(SCALE)
                a2r, a2i = D(dt['ws'][1][0]) / D(SCALE), D(dt['ws'][1][1]) / D(SCALE)
                rr = (wr - a1r - t * a2r) / (t * t)
                ri = (wi - a1i - t * a2i) / (t * t)
                rabs = (rr * rr + ri * ri).sqrt()
                assert rabs <= D(rm2) / D(SCALE) + D("1e-26"), "FAIL rem2 %d %s: %s > %s" % (idx, S, rabs, D(rm2) / D(SCALE))
                # Check deriv_abs2_div_lam2_interval against central difference
                eps = F(1, 10 ** 10)
                wpr, wpi = solve_dec(Rm, S, sgn, lam_f + eps)
                wmr, wmi = solve_dec(Rm, S, sgn, lam_f - eps)
                fd = ((wpr * wpr + wpi * wpi) - (wmr * wmr + wmi * wmi)) / (2 * D(eps.numerator) / D(eps.denominator))
                dlo, dhi = deriv_abs2_div_lam2_interval(dt, sgn, q_dn(lam_f - eps), q_up(lam_f + eps))
                assert D(dlo) / D(SCALE) <= fd <= D(dhi) / D(SCALE), "FAIL deriv %d %s %d: %s not in [%s,%s]" % (
                    idx, S, sgn, fd, D(dlo) / D(SCALE), D(dhi) / D(SCALE))
    chk("T4 60-digit Decimal containment on 36 hard rays (point, interval, R_2 tail, derivative)",
        True, "largest err/rad=%.2e" % worst_rel)
    return ok_all


if __name__ == "__main__":
    sys.exit(0 if self_test() else 1)
