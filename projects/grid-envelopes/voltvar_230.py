#!/usr/bin/env python3
"""EN 50160 (230.00 V tap) Autonomous Volt-VAR: global root contraction, 40-digit
partial-use interior witness, and weighted-slab octree obstruction diagnostic.

Builds on eu_nonlinear_cert.py without modifying it. Requires numpy and mpmath
(same dependencies as eu_nonlinear_cert.py) plus European_LV_Test_Feeder_v2.zip.

Usage:
  python3 projects/grid-envelopes/voltvar_230.py workspace/codex/20261213-afternoon/feeder/European_LV_Test_Feeder_v2.zip
"""
import argparse
import os
import sys
import time
from fractions import Fraction as F

import mpmath as mp
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eu_case  # noqa: E402
import eu_nonlinear_cert as enc  # noqa: E402
import eu_replay  # noqa: E402

V_SRC = 230.0
E_OK = 3629.1
E_FAIL = "3629.2"
E_BIN_OK = "3629.8"
E_BIN_FAIL = "3629.9"
LOAD23_STR = "0.586706398442581"  # 1-based LOAD23 partial export fraction


def make_f_vectors(ph):
    f_A = (ph == 0).astype(float)
    f_B = (ph == 1).astype(float)
    f_bin = f_A.copy()
    for b in (10, 35, 36, 37):
        f_bin[b - 1] = 1.0
    f_part = f_A.copy()
    for b in (35, 36, 37):
        f_part[b - 1] = 1.0
    f_part[22] = float(LOAD23_STR)
    return f_A, f_B, f_bin, f_part


def build_model(fd, g0, E_w=E_OK):
    ph = g0.ph
    u3 = np.array([1.0, np.exp(-2j * np.pi / 3), np.exp(2j * np.pi / 3)])
    rot_all = np.conj(u3[np.arange(2718) % 3])[:, None] * u3[ph][None, :] / (V_SRC ** 2)
    M_all_c = fd["Z"] * rot_all
    M_bus_c = M_all_c[g0.bus]
    M_all_r = enc.build_real_mat(M_all_c)
    M_bus_r = enc.build_real_mat(M_bus_c)
    r1, r2 = 234.6 / V_SRC, 248.4 / V_SRC
    r0l, r0s = 225.4 / V_SRC, 211.6 / V_SRC
    Q = 0.44 * (E_w / 0.9)
    kq_hi, kq_lo = Q / (r2 - r1), Q / (r0l - r0s)
    idx_by_ph = [np.flatnonzero(ph == p) for p in range(3)]
    # Exact-Fraction normalized electrical-distance weights summing to 1 per phase
    w_ph = []
    w_tot_check = []
    for p in range(3):
        idx = idx_by_ph[p]
        raw = np.real(M_all_c[2715, idx]) * E_w * (1.0 if p == 0 else -1.0)
        eu_case.require(bool(np.all(raw > 0.0)), f"non-positive raw weight on phase {p}")
        wt_ex = sum(F(float(x)) for x in raw)
        wn = np.array([float(F(float(x)) / wt_ex) for x in raw])
        w_ph.append(wn)
        w_tot_check.append(float(sum(F(float(x)) for x in wn)))
    return dict(
        ph=ph, M_all_c=M_all_c, M_bus_c=M_bus_c, M_all_r=M_all_r, M_bus_r=M_bus_r,
        r1=r1, r2=r2, r0l=r0l, r0s=r0s, Q=Q, kq_hi=kq_hi, kq_lo=kq_lo,
        idx_by_ph=idx_by_ph, w_ph=w_ph, w_tot_check=w_tot_check, E_w=E_w,
    )


def q_of_r(rv, m):
    return np.where(rv > m["r1"], m["Q"] * np.minimum(1.0, (rv - m["r1"]) / (m["r2"] - m["r1"])),
                    np.where(rv < m["r0l"], -m["Q"] * np.minimum(1.0, (m["r0l"] - rv) / (m["r0l"] - m["r0s"])), 0.0))


def eval_QP(x_iv, m):
    eps_bp = 8.0 * enc.EPS64
    u, w = (x_iv[0][0::2], x_iv[1][0::2]), (x_iv[0][1::2], x_iv[1][1::2])
    r = enc.iv_sqrt_pos(enc.iv_add(enc.iv_sq(u), enc.iv_sq(w)))
    ql = q_of_r(r[0], m) - 16.0 * enc.EPS64 * m["Q"]
    qh = q_of_r(r[1], m) + 16.0 * enc.EPS64 * m["Q"]
    in_hi = (r[0] > m["r1"] * (1.0 + eps_bp)) & (r[1] < m["r2"] * (1.0 - eps_bp))
    out_hi = (r[1] < m["r1"] * (1.0 - eps_bp)) | (r[0] > m["r2"] * (1.0 + eps_bp))
    in_lo = (r[0] > m["r0s"] * (1.0 + eps_bp)) & (r[1] < m["r0l"] * (1.0 - eps_bp))
    out_lo = (r[1] < m["r0s"] * (1.0 - eps_bp)) | (r[0] > m["r0l"] * (1.0 + eps_bp))
    dql = np.where(in_hi, m["kq_hi"] * (1.0 - 16.0 * enc.EPS64),
                   np.where(in_lo, m["kq_lo"] * (1.0 - 16.0 * enc.EPS64), 0.0))
    dqh = np.maximum(np.where(out_hi, 0.0, m["kq_hi"] * (1.0 + 16.0 * enc.EPS64)),
                     np.where(out_lo, 0.0, m["kq_lo"] * (1.0 + 16.0 * enc.EPS64)))
    z0 = (np.zeros(55), np.zeros(55))
    P1 = (np.full(55, -m["E_w"]), np.full(55, -m["E_w"]))
    IP, JP, _ = enc.current_and_jac_from_PQ(x_iv, P1, z0, z0, z0, P1, z0)
    IQ, JQ, _ = enc.current_and_jac_from_PQ(x_iv, z0, (ql, qh), z0, (dql, dqh), z0, z0)
    return IP, JP, IQ, JQ


def solve_mid(fm, m):
    x = np.ones(55, complex)
    for _ in range(300):
        nx = 1.0 - m["M_bus_c"] @ np.conj((-m["E_w"] * fm + 1j * q_of_r(np.abs(x), m)) / x)
        if np.max(np.abs(nx - x)) < 1e-13:
            return nx
        x = 0.5 * (x + nx)
    return x


def eval_slab(wb, m, symJ=False, nu=None, nw=None, need_grad=False, check_th=False, J0_ov=None):
    I110 = np.eye(110)
    one_bus = np.empty(110); one_bus[0::2] = 1.0; one_bus[1::2] = 0.0
    one_all = np.empty(2 * 2718); one_all[0::2] = 1.0; one_all[1::2] = 0.0
    mw = max(b - a for a, b in wb)
    if nu is None:
        nu, nw = (6, 3) if mw > 0.5 else ((4, 2) if mw > 0.125 else (2, 1))
    fm = np.zeros(55)
    for p in range(3):
        fm[m["idx_by_ph"][p]] = 0.5 * (wb[p][0] + wb[p][1])
    x = solve_mid(fm, m)
    xm = np.empty(110); xm[0::2], xm[1::2] = x.real, x.imag
    if J0_ov is not None:
        J0 = J0_ov
    elif symJ:
        J0 = (np.full(55, 0.5 * m["E_w"]), np.zeros(55), np.full(55, -0.5 * m["kq_hi"]), np.full(55, -0.5 * m["E_w"]))
    else:
        _, JPm, _, JQm = eval_QP((xm, xm), m)
        J0 = tuple(fm * (0.5 * (a[0] + a[1])) + 0.5 * (b[0] + b[1]) for a, b in zip(JPm, JQm))
    A0 = enc.iv_add((I110, I110), enc.iv_mul_right_block2(m["M_bus_r"], J0))
    C = np.linalg.inv(0.5 * (A0[0] + A0[1]))
    C1 = enc.iv_matmul_exact_left(C, (one_bus, one_bus))
    CM = enc.iv_matmul_exact_left(C, (m["M_bus_r"], m["M_bus_r"]))
    E_iv = enc.iv_sub((I110, I110), enc.iv_matmul_exact_left(C, A0))
    if not (float(np.max(np.sum(enc.iv_abs_max(E_iv), axis=1))) < 1e-6):
        return None

    def mat_h(M_iv, X, need_J=False):
        j00, j01, j10, j11 = J0
        ul, uh = X[0][0::2], X[1][0::2]; wl, wh = X[0][1::2], X[1][1::2]
        ue = [ul] + [ul + (uh - ul) * (k / nu) for k in range(1, nu)] + [uh]
        we = [wl] + [wl + (wh - wl) * (k / nw) for k in range(1, nw)] + [wh]
        h0lr, h0hr = np.full(55, np.inf), np.full(55, -np.inf)
        h0li, h0hi = np.full(55, np.inf), np.full(55, -np.inf)
        iplr, iphr = np.full(55, np.inf), np.full(55, -np.inf)
        ipli, iphi = np.full(55, np.inf), np.full(55, -np.inf)
        jlo = [np.full(55, np.inf) for _ in range(4)]
        jhi = [np.full(55, -np.inf) for _ in range(4)]
        fm_iv = (fm, fm)
        for iu in range(nu):
            u0, u1 = ue[iu], ue[iu + 1]
            for iw in range(nw):
                w0, w1 = we[iw], we[iw + 1]
                xsl, xsh = np.empty(110), np.empty(110)
                xsl[0::2], xsh[0::2] = u0, u1; xsl[1::2], xsh[1::2] = w0, w1
                xmc = 0.5 * (xsl + xsh)
                du = enc.iv_sub((u0, u1), (xmc[0::2], xmc[0::2]))
                dw = enc.iv_sub((w0, w1), (xmc[1::2], xmc[1::2]))
                um, wm = (xmc[0::2], xmc[0::2]), (xmc[1::2], xmc[1::2])
                IPm, _, IQm, _ = eval_QP((xmc, xmc), m)
                _, JPc, _, JQc = eval_QP((xsl, xsh), m)
                if need_J:
                    for k in range(4):
                        jk = enc.iv_add(enc.iv_mul((np.zeros(55), np.ones(55)), JPc[k]), JQc[k])
                        jlo[k] = np.minimum(jlo[k], jk[0]); jhi[k] = np.maximum(jhi[k], jk[1])
                ipr = enc.iv_add((IPm[0][0::2], IPm[1][0::2]), enc.iv_add(enc.iv_mul(JPc[0], du), enc.iv_mul(JPc[1], dw)))
                ipi = enc.iv_add((IPm[0][1::2], IPm[1][1::2]), enc.iv_add(enc.iv_mul(JPc[2], du), enc.iv_mul(JPc[3], dw)))
                iplr, iphr = np.minimum(iplr, ipr[0]), np.maximum(iphr, ipr[1])
                ipli, iphi = np.minimum(ipli, ipi[0]), np.maximum(iphi, ipi[1])
                Im_r = enc.iv_add((IQm[0][0::2], IQm[1][0::2]), enc.iv_mul(fm_iv, (IPm[0][0::2], IPm[1][0::2])))
                Im_i = enc.iv_add((IQm[0][1::2], IQm[1][1::2]), enc.iv_mul(fm_iv, (IPm[0][1::2], IPm[1][1::2])))
                Jm_c = tuple(enc.iv_add(JQc[k], enc.iv_mul(fm_iv, JPc[k])) for k in range(4))
                j0r = enc.iv_add(enc.iv_mul((j00, j00), um), enc.iv_mul((j01, j01), wm))
                j0i = enc.iv_add(enc.iv_mul((j10, j10), um), enc.iv_mul((j11, j11), wm))
                h0r = enc.iv_add(enc.iv_sub(Im_r, j0r), enc.iv_add(
                    enc.iv_mul(enc.iv_sub(Jm_c[0], (j00, j00)), du), enc.iv_mul(enc.iv_sub(Jm_c[1], (j01, j01)), dw)))
                h0i = enc.iv_add(enc.iv_sub(Im_i, j0i), enc.iv_add(
                    enc.iv_mul(enc.iv_sub(Jm_c[2], (j10, j10)), du), enc.iv_mul(enc.iv_sub(Jm_c[3], (j11, j11)), dw)))
                h0lr, h0hr = np.minimum(h0lr, h0r[0]), np.maximum(h0hr, h0r[1])
                h0li, h0hi = np.minimum(h0li, h0i[0]), np.maximum(h0hi, h0i[1])
        h0l, h0h = np.empty(110), np.empty(110)
        h0l[0::2], h0h[0::2] = h0lr, h0hr; h0l[1::2], h0h[1::2] = h0li, h0hi
        t0 = enc.iv_matmul(M_iv, (h0l, h0h))
        Cf = enc.iv_add(enc.iv_mul((M_iv[0][:, 0::2], M_iv[1][:, 0::2]), (iplr[None, :], iphr[None, :])),
                        enc.iv_mul((M_iv[0][:, 1::2], M_iv[1][:, 1::2]), (ipli[None, :], iphi[None, :])))
        tP = enc.dual_weighted_slab_centered(Cf[0], Cf[1], fm, wb, m["idx_by_ph"], m["w_ph"])
        return enc.iv_add(t0, tP), ((iplr, iphr), (ipli, iphi)), tuple((jlo[k], jhi[k]) for k in range(4))

    X = (xm - 0.06, xm + 0.06)
    ok = False
    for it in range(18):
        try:
            mh, _, _ = mat_h(CM, X)
        except ValueError:
            return None
        Xn = enc.iv_add(enc.iv_sub(C1, mh), enc.iv_matmul(E_iv, X))
        if np.all(Xn[0] > X[0]) and np.all(Xn[1] < X[1]):
            prev_w = float(np.max(X[1] - X[0]))
            ok = True; X = Xn
            if it >= 3 and float(np.max(X[1] - X[0])) > 0.99 * prev_w:
                break
        elif ok:
            X = (np.maximum(X[0], Xn[0]), np.minimum(X[1], Xn[1]))
            if not bool(np.all(X[0] <= X[1])):
                return None
            break
        else:
            if float(np.max(Xn[1] - Xn[0])) > 0.8:
                return None
            X = (np.minimum(X[0], Xn[0] - 1e-3), np.maximum(X[1], Xn[1] + 1e-3))
    if not ok:
        return None
    MJ0 = enc.iv_mul_right_block2(m["M_all_r"], J0)
    M_eff = enc.iv_sub((m["M_all_r"], m["M_all_r"]), enc.iv_matmul(MJ0, CM))
    mh_all, ip_t, Jt = mat_h(M_eff, X, need_J=(need_grad or check_th))
    if check_th:
        Jm = tuple(0.5 * (a[0] + a[1]) for a in Jt)
        A0m = enc.iv_add((I110, I110), enc.iv_mul_right_block2(m["M_bus_r"], Jm))
        Cm = np.linalg.inv(0.5 * (A0m[0] + A0m[1]))
        CMm = enc.iv_matmul_exact_left(Cm, (m["M_bus_r"], m["M_bus_r"]))
        J_iv = enc.block_diag_J(*Jt)
        Kabs = enc.iv_abs_max(enc.iv_sub(enc.iv_sub((I110, I110), (Cm, Cm)), enc.iv_matmul(CMm, J_iv)))
        vv = np.ones(110)
        for _ in range(80):
            vv = Kabs @ vv + 1e-12; vv /= np.max(vv)
        th = float(np.max(((Kabs @ vv) * (1.0 + 116.0 * enc.EPS64) + 116.0 * enc.ETA64) / vv)) * (1.0 + 4.0 * enc.EPS64)
        return X, th, Jm
    Xo = enc.iv_sub(enc.iv_sub((one_all, one_all), enc.iv_matmul(MJ0, C1)),
                    enc.iv_add(mh_all, enc.iv_matmul(enc.iv_matmul(MJ0, E_iv), X)))
    uo, wo = (Xo[0][0::2], Xo[1][0::2]), (Xo[0][1::2], Xo[1][1::2])
    vm = enc.iv_sqrt_pos(enc.iv_add(enc.iv_sq(uo), enc.iv_sq(wo)))
    vlo, vhi = vm[0] * V_SRC * (1.0 - 2.0 * enc.EPS64), vm[1] * V_SRC * (1.0 + 2.0 * enc.EPS64)
    if not need_grad:
        return vlo, vhi, None, None
    J_iv = enc.block_diag_J(*Jt)
    dI_df_iv = enc.df_mat(*ip_t)
    Gl, Gh, th_lss = enc.verifylss_fused(m["M_bus_r"], J_iv, dI_df_iv)
    if not (th_lss < 1.0):
        return vlo, vhi, None, None
    J_mid = 0.5 * (J_iv[0] + J_iv[1])
    A_mid_iv = enc.iv_add((I110, I110), enc.iv_matmul_exact_left(m["M_bus_r"], (J_mid, J_mid)))
    C_g = np.linalg.inv(0.5 * (A_mid_iv[0] + A_mid_iv[1]))
    CM_g = enc.iv_matmul_exact_left(C_g, (m["M_bus_r"], m["M_bus_r"]))
    E_g = enc.iv_sub((I110, I110), enc.iv_matmul_exact_left(C_g, A_mid_iv))
    dJ = enc.iv_sub(J_iv, (J_mid, J_mid))
    MJm_iv = enc.iv_matmul_exact_left(m["M_all_r"], (J_mid, J_mid))
    M_eff_g = enc.iv_sub((m["M_all_r"], m["M_all_r"]), enc.iv_matmul(MJm_iv, CM_g))
    Go = enc.iv_sub(enc.iv_matmul((-M_eff_g[1], -M_eff_g[0]), enc.iv_add(dI_df_iv, enc.iv_matmul(dJ, (Gl, Gh)))),
                    enc.iv_matmul(enc.iv_matmul(MJm_iv, E_g), (Gl, Gh)))
    dx2 = enc.iv_add(enc.iv_mul((uo[0][:, None], uo[1][:, None]), (Go[0][0::2, :], Go[1][0::2, :])),
                     enc.iv_mul((wo[0][:, None], wo[1][:, None]), (Go[0][1::2, :], Go[1][1::2, :])))
    return vlo, vhi, 2.0 * dx2[0], 2.0 * dx2[1]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("zip", help="Path to European_LV_Test_Feeder_v2.zip")
    args = ap.parse_args()
    t0 = time.time()
    fd = eu_replay.feeder(args.zip)
    g0 = eu_replay.Grid(fd)
    m = build_model(fd, g0, E_OK)
    f_A, f_B, f_bin, f_part = make_f_vectors(m["ph"])

    # 1. Global unpartitioned [0, 1]^55 root contraction check (unique root!)
    print(f"=== 1. EN 50160 (230.00 V) Unpartitioned [0,1]^55 Root Contraction at E={E_OK:.1f} W/cust ===")
    r1 = eval_slab([(0.0, 1.0)] * 3, m, symJ=True, nu=8, nw=4, check_th=True)
    r2 = eval_slab([(0.0, 1.0)] * 3, m, J0_ov=r1[2], nu=10, nw=5, check_th=True)
    r3 = eval_slab([(0.0, 1.0)] * 3, m, J0_ov=r2[2], nu=10, nw=5, check_th=True)
    eu_case.require(r3 is not None and r3[1] < 1.0, f"root contraction failed: {r3}")
    X_r = r3[0]
    rb = enc.iv_sqrt_pos(enc.iv_add(enc.iv_sq((X_r[0][0::2], X_r[1][0::2])), enc.iv_sq((X_r[0][1::2], X_r[1][1::2]))))
    print(f"  PASS root th_root={r3[1]:.4f} < 1.0 | max_w={np.max(X_r[1]-X_r[0])*V_SRC:.3f} V | "
          f"bus |V| in [{rb[0].min()*V_SRC:.2f}, {rb[1].max()*V_SRC:.2f}] V | w_sum={m['w_tot_check']}")

    # 2. 40-digit mpmath witnesses
    print("\n=== 2. 40-digit mpmath Witnesses (partial-use kink vs binary vs 7-pattern) ===")
    rows = [
        ("A+{35,36,37}+0.586706*LOAD23", str(E_OK), f_part, "<="),
        ("A+{35,36,37}+0.586706*LOAD23", E_FAIL, f_part, ">"),
        ("A+{10,35,36,37} (binary)", E_BIN_OK, f_bin, "<="),
        ("A+{10,35,36,37} (binary)", E_BIN_FAIL, f_bin, ">"),
        ("A-only (7-pat)", "3646.0", f_A, "<="),
        ("B-only (7-pat)", "3646.0", f_B, "<="),
        ("B-only (7-pat)", "3646.1", f_B, "<="),
    ]
    for nm, e_s, fv, cmp_op in rows:
        vlo, vhi, v906, res = enc.mp_verify_volt_var(fd, g0, mp.mpf("230"), e_s, fv)
        ok = (vhi <= mp.mpf("253") and vlo >= mp.mpf("207")) if cmp_op == "<=" else (vhi > mp.mpf("253"))
        eu_case.require(ok and res < mp.mpf("1e-36"), f"witness check failed: {nm} @ {e_s}")
        print(f"  PASS {nm:28s} @ {e_s} W | 906A={mp.nstr(v906, 11)} V | "
              f"[{mp.nstr(vlo, 9)}, {mp.nstr(vhi, 11)}] V | res={mp.nstr(res, 2)}")

    # Check LOAD44 sits right at the 225.4 V capacitive kink on f_part
    x_p = solve_mid(f_part, m)
    v44 = abs(x_p[43]) * V_SRC
    eu_case.require(225.39 < v44 < 225.42, f"unexpected LOAD44 voltage: {v44}")
    print(f"  Kink check: LOAD44 |V| = {v44:.6f} V (capacitive knee 225.400 V), LOAD23 |V| = {abs(x_p[22])*V_SRC:.6f} V")

    # 3. Structural diagnostic: converged slabs near A=1, B=1, C=1, and interior (0.4, 0.4, 0)
    print("\n=== 3. Converged Slab & Obstruction Diagnostic (E=3629.1 W/cust, symJ=False) ===")
    probes = [
        ("A-tight", [(0.999, 1.0), (0.0, 0.001), (0.0, 0.001)], False),
        ("A-mid", [(0.99, 1.0), (0.0, 0.0625), (0.0, 0.01)], False),
        ("A-corner", [(0.9375, 1.0), (0.0, 0.0625), (0.0, 0.0625)], True),
        ("A-near-fbest", [(0.9375, 1.0), (0.0625, 0.125), (0.0, 0.0625)], True),
        ("C-corner", [(0.0, 0.0625), (0.0, 0.0625), (0.9375, 1.0)], False),
        ("B-corner", [(0.0, 0.0625), (0.9375, 1.0), (0.0, 0.0625)], True),
        ("Interior-AB", [(0.375, 0.4375), (0.375, 0.4375), (0.0, 0.0625)], True),
    ]
    int_vhi = None
    for nm, wb, ng in probes:
        vlo, vhi, dl, dh = eval_slab(wb, m, symJ=False, nu=4, nw=2, need_grad=ng)
        if nm == "Interior-AB":
            int_vhi = float(vhi.max())
        bad = np.flatnonzero(vhi > 253.0)
        line = f"  {nm:13s} {wb}: [{vlo.min():.3f}, {vhi.max():.3f}] V, bad={len(bad)}"
        if ng and dl is not None and len(bad) > 0:
            signs = []
            for p, pl in ((0, "A"), (1, "B"), (2, "C")):
                idx = m["idx_by_ph"][p]
                signs.append(f"{pl}:+{int(np.sum(np.all(dl[bad][:, idx] > 0, axis=0)))}/-{int(np.sum(np.all(dh[bad][:, idx] < 0, axis=0)))}")
            line += " | " + " ".join(signs)
        print(line)

    # Compare true sample max on Interior-AB: both 200 loose box draws and strictly in-slab rejection draws
    int_wb = probes[-1][1]
    rng = np.random.default_rng(1)
    vmax_loose, vmax_in, n_in_200 = 0.0, 0.0, 0
    for _ in range(200):
        f = np.zeros(55)
        f[m["idx_by_ph"][0]] = rng.uniform(0.2, 0.7, len(m["idx_by_ph"][0]))
        f[m["idx_by_ph"][1]] = rng.uniform(0.2, 0.7, len(m["idx_by_ph"][1]))
        f[m["idx_by_ph"][2]] = rng.uniform(0.0, 0.1, len(m["idx_by_ph"][2]))
        xf = solve_mid(f, m)
        xa = 1.0 - m["M_all_c"] @ np.conj((-E_OK * f + 1j * q_of_r(np.abs(xf), m)) / xf)
        vm = float(np.max(np.abs(xa)) * V_SRC)
        vmax_loose = max(vmax_loose, vm)
        in_slab = all(int_wb[p][0] <= float(np.dot(m["w_ph"][p], f[m["idx_by_ph"][p]])) <= int_wb[p][1] for p in range(3))
        if in_slab:
            n_in_200 += 1
            vmax_in = max(vmax_in, vm)
    # Rejection-sample 20,000 draws from the same box to gather strictly in-slab feasible points
    rng2 = np.random.default_rng(2026)
    n_rej, vmax_rej = 0, 0.0
    for _ in range(20000):
        f = np.zeros(55)
        f[m["idx_by_ph"][0]] = rng2.uniform(0.2, 0.7, len(m["idx_by_ph"][0]))
        f[m["idx_by_ph"][1]] = rng2.uniform(0.2, 0.7, len(m["idx_by_ph"][1]))
        f[m["idx_by_ph"][2]] = rng2.uniform(0.0, 0.1, len(m["idx_by_ph"][2]))
        if not all(int_wb[p][0] <= float(np.dot(m["w_ph"][p], f[m["idx_by_ph"][p]])) <= int_wb[p][1] for p in range(3)):
            continue
        n_rej += 1
        xf = solve_mid(f, m)
        xa = 1.0 - m["M_all_c"] @ np.conj((-E_OK * f + 1j * q_of_r(np.abs(xf), m)) / xf)
        vmax_rej = max(vmax_rej, float(np.max(np.abs(xa)) * V_SRC))
    print(f"  Interior-AB loose 200 draws ({n_in_200}/200 in-slab): max={vmax_loose:.3f} V (in-slab={vmax_in:.3f} V) vs slab {int_vhi:.3f} V (+{int_vhi - vmax_loose:.3f} V)")
    print(f"  Interior-AB strictly in-slab ({n_rej}/20000 rejection draws): max={vmax_rej:.3f} V vs slab {int_vhi:.3f} V (+{int_vhi - vmax_rej:.3f} V)")
    print(f"\nDone in {time.time() - t0:.2f}s (bracket certified for fbest only; global [0,1]^55 upper certificate remains open)")


if __name__ == "__main__":
    main()
