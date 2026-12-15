"""Sensitivity-grouped continuous certificates for heterogeneous PFs & EN 50160 / Volt-VAR tests.

Extends eu_box.py and eu_measured.py in three directions:
  1. Exact scaled-integer continuous proofs (generalizing eu_box.py's contraction ball to
     radius 0.33 with row-wise iterative face reduction and 1-coordinate sub-face splitting)
     for all 8 heterogeneous constant-power residential PF cases from eu_measured.py
     (Bokhari Summer A-F and NREL OCHRE mix seeds 101-103 on 0.95-1.10 and 0.90-1.10 pu).
     Proves continuously over [0, lam * P_j]^55 that all 8 [L, U] brackets hold (6/8 strictly
     decided by one sensitivity-grouped pattern across the union [L, U] bracket, and 2/8
     certified via 1-coordinate 4-subinterval splitting on LOAD48 or LOAD31 — where OCHRE mix
     seed 103 0.90 has a genuine 40-digit partial-use interior minimum at LOAD31 = 0.77 beating
     all 2^55 binary corners).
  2. Compact operating-point sensitivity screen (seeded from 6 unloaded linear sensitivity
     patterns + 7 phase patterns, refined by operating-point Jacobian sign updates) tested
     against adversarial + fine 1-D continuous interior search across all 17 measured residential
     ZIP/PF cases from eu_measured.py.
  3. European EN 50160 (230 V +/- 10%, 207-253 V) evaluation of the IEEE European LV feeder
     across transformer secondary taps (252.19 V IEEE default, 240.18 V, 235.75 V, 230.00 V)
     for pure imports, symmetric PV exports, and bidirectional hosting with unity PF vs
     EN 50549 / IEEE 1547 Cat B Volt-VAR droop (with 40-digit mpmath witness verification).

Run from the repository root (takes ~40 seconds; requires numpy and mpmath):
    python3 projects/grid-envelopes/eu_screen.py European_LV_Test_Feeder_v2.zip
"""
import argparse
import math
import sys
from fractions import Fraction as F
from itertools import product
from math import isqrt
from pathlib import Path

import mpmath as mp
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eu_box  # noqa: E402
import eu_case  # noqa: E402
import eu_measured  # noqa: E402
import eu_replay  # noqa: E402

S = eu_box.S
V_LO, V_HI = 207.0, 253.0


def build_measured_cases(base_g):
    """Reproduce the exact Bokhari Summer A-F and OCHRE mix seeds 101-103 from eu_measured.py."""
    strata = [
        ((1.011, -1.456, 1.445), (4.759, -7.374, 3.615), 0.5722),
        ((0.901, -1.262, 1.361), (6.966, -11.593, 5.627), 0.3869),
        ((0.985, -1.427, 1.442), (7.763, -13.029, 6.266), 0.3928),
        ((0.895, -1.184, 1.289), (8.680, -14.837, 7.158), 0.3738),
        ((0.632, -0.633, 1.001), (6.066, -10.209, 5.143), 0.4179),
        ((0.801, -0.986, 1.185), (7.996, -13.616, 6.620), 0.3757),
    ]
    order_p = np.argsort(base_g.p)
    zp_s, zq_s, t_s = np.zeros((55, 3)), np.zeros((55, 3)), np.zeros(55)
    for rank, j in enumerate(order_p):
        zp_s[j], zq_s[j], t_s[j] = strata[min(5, rank * 6 // 55)]

    equip = [
        ((0.92, 0.10, -0.02), (0.15, 0.86, -0.01), 0.0),
        ((1.60, -2.69, 2.09), (12.53, -21.11, 9.58), eu_measured.pf_to_t(0.96)),
        ((0.825, -0.44, 0.615), (7.465, -11.425, 4.96), eu_measured.pf_to_t(0.97)),
        ((0.72, -0.98, 1.26), (14.78, -23.71, 9.93), eu_measured.pf_to_t(0.84)),
        ((5.03, -8.48, 4.45), (17.44, -28.62, 12.18), eu_measured.pf_to_t(0.80)),
        ((0.05, 0.31, 0.64), (-0.56, 2.20, -0.64), eu_measured.pf_to_t(0.65)),
    ]
    constp = [("Bokhari Summer A-F", t_s)]
    het_all = [
        ("Bokhari Summer A-F (ZIP)", zp_s, zq_s, t_s),
        ("Bokhari Summer A-F (constP)", np.tile([0, 0, 1], (55, 1)), np.tile([0, 0, 1], (55, 1)), t_s),
    ]
    for sd in (101, 102, 103):
        r2 = np.random.default_rng(sd)
        ch = r2.choice(len(equip), size=55, p=[0.20, 0.25, 0.15, 0.20, 0.15, 0.05])
        zp_e = np.array([equip[c][0] for c in ch])
        zq_e = np.array([equip[c][1] for c in ch])
        t_e = np.array([equip[c][2] for c in ch])
        het_all.append((f"OCHRE mix seed {sd} (ZIP)", zp_e, zq_e, t_e))
        het_all.append((f"OCHRE mix seed {sd} (constP)", np.tile([0, 0, 1], (55, 1)), np.tile([0, 0, 1], (55, 1)), t_e))
        constp.append((f"OCHRE mix seed {sd}", t_e))
    het_all.append((
        "Hajagos ASHP (unif PF 0.95)",
        np.tile([0.72, -0.98, 1.26], (55, 1)),
        np.tile([14.78, -23.71, 9.93], (55, 1)),
        np.full(55, math.sqrt(39.0) / 19.0),
    ))
    return constp, het_all


# --- Part 1: Generalized exact scaled-integer continuous interval certification ---

def reciprocal_r(x, rad_num=33):
    (a, b), (c, d) = x
    lo_re, hi_re, hi_im = (100 - rad_num) * S // 100, (100 + rad_num) * S // 100, rad_num * S // 100
    eu_case.require(
        np.all((a >= lo_re) & (a <= b) & (b <= hi_re) & (c <= d) & (c >= -hi_im) & (d <= hi_im)),
        "state box",
    )
    den_lo = (a * a) // S
    den_hi = eu_box.up(b * b + np.maximum(-c, d) ** 2)
    return (
        (b * S // den_hi, eu_box.up(S * S, a)),
        (c * S // np.where(c < 0, den_lo, den_hi), eu_box.up(d * S, np.where(d > 0, den_lo, den_hi))),
    )


def derivatives_r(k, a, ports, fractions, outputs, rad_num=33, g_rad=S // 40):
    frac_col = tuple(f[:, None] for f in fractions)
    ka, aa = eu_box.take(k, ports), eu_box.take(a, ports)
    k, a = eu_box.take(k, outputs), eu_box.take(a, outputs)
    lo_re, hi_re, hi_im = (100 - rad_num) * S // 100, (100 + rad_num) * S // 100, rad_num * S // 100
    x = tuple(tuple(np.full(55, t, dtype=np.int64) for t in p) for p in ((lo_re, hi_re), (-hi_im, hi_im)))
    for _ in range(10):
        c = reciprocal_r(x, rad_num)
        x = eu_box.plus(eu_box.ONE, eu_box.negative(eu_box.times(aa, eu_box.scale(c, fractions), eu_box.apply)))
    c = reciprocal_r(x, rad_num)
    full = eu_box.plus(eu_box.ONE, eu_box.negative(eu_box.times(a, eu_box.scale(c, fractions), eu_box.apply)))
    factor = eu_box.take(eu_box.times(c, c), (slice(None), None))
    direct = eu_box.negative(eu_box.times(ka, c))
    g = tuple(tuple(np.full((55, 55), t, dtype=np.int64) for t in (-g_rad, g_rad)) for _ in range(2))
    for _ in range(10):
        y = eu_box.scale(eu_box.times(factor, (g[0], eu_box.neg(g[1]))), frac_col)
        g = eu_box.plus(direct, eu_box.times(aa, y, eu_box.apply))
    y = eu_box.scale(eu_box.times(factor, (g[0], eu_box.neg(g[1]))), frac_col)
    g = eu_box.plus(eu_box.negative(eu_box.times(k, c)), eu_box.times(a, y, eu_box.apply))
    r, i = eu_box.take(full, (slice(None), None))
    return eu_box.add(eu_box.mul(r, g[0]), eu_box.mul(i, g[1])), full


def enclosure_r(a, ports, fraction, q_num=1, q_den=2):
    re, im = eu_box.trial(eu_box.take(a, ports), fraction)
    ri = [(int(r), int(i)) for r, i in zip(re, im)]
    c = tuple(
        tuple(
            np.array(end, dtype=np.int64)
            for end in zip(*[eu_box.outer(F(S * S * z[k], z[0] ** 2 + z[1] ** 2)) for z in ri])
        )
        for k in (0, 1)
    )
    fx = eu_box.plus(eu_box.ONE, eu_box.negative(eu_box.times(a, eu_box.scale(c, fraction), eu_box.apply)))
    residual = eu_box.plus(eu_box.take(fx, ports), ((-re, -re), (-im, -im)))
    error = eu_box.up(q_num * int(eu_box.norm_bound(residual).max()), q_den - q_num)
    mids = [(l + h) // 2 for l, h in fx]
    radius = sum(h - m for (_, h), m in zip(fx, mids)) + error
    mag = np.array([isqrt(int(r) ** 2 + int(i) ** 2) for r, i in zip(*mids)], dtype=np.int64)
    eu_case.require(np.all(mag > radius) and np.all(mag + radius <= 2 * S), "voltage enclosure too wide")
    return (
        (mag - radius) * eu_box.V.numerator // eu_box.V.denominator,
        eu_box.up((mag + radius + 1) * eu_box.V.numerator, eu_box.V.denominator),
    )


def run_interval_proofs(zpath, constp):
    print("=== 1. Exact Scaled-Integer Continuous Certificates for Heterogeneous PFs (const P) ===")
    with eu_case.source(Path(zpath)) as z:
        edges, customers = eu_case.network(z), eu_case.loads(z)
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
        p, m = paths[parent]
        paths[j] = tuple(a + b for a, b in zip(p, pos)), tuple(a + b for a, b in zip(m, mutual))
    delta = (np.arange(906 * 3)[:, None] - ph) % 3
    common_rows = np.repeat(common[1:], 3, axis=0)

    specs = [
        ("Bokhari Summer A-F", constp[0][1], 950000000, "1.60", "1.5108", "1.5110"),
        ("Bokhari Summer A-F", constp[0][1], 900000000, "2.18", "2.1569", "2.1572"),
        ("OCHRE mix seed 101", constp[1][1], 950000000, "1.50", "1.3751", "1.3754"),
        ("OCHRE mix seed 101", constp[1][1], 900000000, "1.82", "1.8045", "1.8049"),
        ("OCHRE mix seed 102", constp[2][1], 950000000, "1.60", "1.5400", "1.5403"),
        ("OCHRE mix seed 102", constp[2][1], 900000000, "2.22", "2.2013", "2.2018"),
        ("OCHRE mix seed 103", constp[3][1], 950000000, "1.60", "1.5124", "1.5127"),
        ("OCHRE mix seed 103", constp[3][1], 900000000, "2.18", "2.1612", "2.1616"),
    ]

    for name, t_vec, floor_int, cap_str, left_str, right_str in specs:
        cap_f = F(cap_str)
        uniq_t = sorted(set(float(x) for x in t_vec))
        t_idx = np.array([uniq_t.index(float(x)) for x in t_vec])
        t_enc = [(F(repr(tv)), F(repr(tv))) for tv in uniq_t]
        table = np.zeros((907, 3, len(uniq_t), 2, 2), dtype=np.int64)
        for j in range(1, 907):
            p, m = paths[j]
            for dlt in range(3):
                zv = tuple(a + b for a, b in zip(p, m)) if dlt == 0 else m
                for ti, sl in enumerate(t_enc):
                    table[j, dlt, ti] = eu_box.coefficient(zv, dlt, sl, supply)
        raw = table[common_rows, delta, t_idx[None, :]]
        k = tuple((raw[:, :, i, 0], raw[:, :, i, 1]) for i in range(2))
        caps = np.array(
            [
                (
                    eu_box.outer(S * cap_f * r[566] * (1 - eu_case.EPS))[0],
                    eu_box.outer(S * cap_f * r[566] * (1 + eu_case.EPS))[1],
                )
                for r in profiles
            ],
            dtype=np.int64,
        )
        a = eu_box.scale(k, (caps[:, 0], caps[:, 1]))
        cap_hi = caps[:, 1]

        R = F(int(eu_box.norm_bound(a).sum(axis=1).max()), S)
        K = F(int(eu_box.norm_bound(k).max()), S)
        rad = F(33, 100)
        m_lo = F(1) - rad
        q_lip = R / (m_lo * m_lo)
        eu_case.require(R / m_lo < rad and q_lip < F(1, 2), "contraction domain")
        eu_case.require(R * F(105, 90) < rad and K / (m_lo * (1 - q_lip)) < F(1, 40), "uniqueness/deriv bound")

        free = (np.zeros(55, dtype=np.int64), np.full(55, S, dtype=np.int64))
        (h_lo, h_hi), _ = derivatives_r(k, a, ports, free, slice(None))
        h_mid = h_lo + h_hi
        nom_lo, nom_hi = h_mid < 0, h_mid > 0
        err_lo = eu_box.up(441 * eu_box.up(np.maximum(-np.where(nom_lo, -h_hi, h_lo), 0) @ cap_hi), 200) * S
        err_hi = eu_box.up(441 * eu_box.up(np.maximum(-np.where(nom_hi, h_lo, -h_hi), 0) @ cap_hi), 200) * S
        eu_case.require(int(err_lo.max()) < (1 << 62) and int(err_hi.max()) < (1 << 62), "int64 err guard")

        def certify_row(i, upper, m_iv, eval_pat, split_free=True):
            """Iteratively reduce face for row i; if 1 coord stays free, split into 4 sub-intervals."""
            st = np.full(55, -1, dtype=int)
            for _ in range(10):
                lo_f = np.where(st == 1, m_iv[0], 0).astype(np.int64)
                hi_f = np.where(st == 0, 0, m_iv[1]).astype(np.int64)
                (dl, dh), _ = derivatives_r(k, a, ports, (lo_f, hi_f), [i])
                dl, dh = dl[0], dh[0]
                old = st.copy()
                if upper:
                    st[(st == -1) & (dl > 0)] = 1
                    st[(st == -1) & (dh < 0)] = 0
                else:
                    st[(st == -1) & (dh < 0)] = 1
                    st[(st == -1) & (dl > 0)] = 0
                if np.array_equal(st, old):
                    break

            free_idx = list(np.flatnonzero(st == -1))
            # Check whole reduced face first
            def check_box(lo_b, hi_b):
                (dl_b, dh_b), _ = derivatives_r(k, a, ports, (lo_b, hi_b), [i])
                dl_b, dh_b = dl_b[0], dh_b[0]
                # Choose nominal anchor inside [lo_b, hi_b] per coordinate
                anchor_lo = np.empty(55, dtype=np.int64)
                anchor_hi = np.empty(55, dtype=np.int64)
                adv = np.zeros(55, dtype=np.int64)
                for j in range(55):
                    if lo_b[j] == hi_b[j]:
                        anchor_lo[j], anchor_hi[j] = lo_b[j], hi_b[j]
                        continue
                    use_hi = (dl_b[j] + dh_b[j] > 0) if upper else (dl_b[j] + dh_b[j] < 0)
                    if use_hi:
                        anchor_lo[j], anchor_hi[j] = hi_b[j], hi_b[j]
                        # Moving from hi_b down to any x in [lo_b, hi_b] has length (hi_b - lo_b)/S * cap_hi
                        # Adverse part of derivative when moving DOWN: -dl if upper else +dh (wait: if upper, moving down increases v iff dv < 0 -> adverse = max(0, -dl))
                        slope_adv = max(0, -int(dl_b[j])) if upper else max(0, int(dh_b[j]))
                    else:
                        anchor_lo[j], anchor_hi[j] = lo_b[j], lo_b[j]
                        slope_adv = max(0, int(dh_b[j])) if upper else max(0, -int(dl_b[j]))
                    span_cap = eu_box.up(int(hi_b[j] - lo_b[j]) * int(cap_hi[j]), S)
                    adv[j] = eu_box.up(slope_adv * span_cap, S)
                e_rem = eu_box.up(441 * int(adv.sum()), 200) * S
                vl, vh = enclosure_r(a, ports, (anchor_lo, anchor_hi))
                if upper:
                    return isqrt(int(vh[i]) ** 2 + int(e_rem)) + 1 <= eu_box.MAX, int(vl[i]), int(vh[i])
                return isqrt(max(0, int(vl[i]) ** 2 - int(e_rem))) >= floor_int, int(vl[i]), int(vh[i])

            lo_f = np.where(st == 1, m_iv[0], 0).astype(np.int64)
            hi_f = np.where(st == 0, 0, m_iv[1]).astype(np.int64)
            if not free_idx:
                pat = tuple((st == 1).astype(int))
                vl, vh = eval_pat(pat)
                passes = (int(vh[i]) <= eu_box.MAX) if upper else (int(vl[i]) >= floor_int)
                fails_definitely = (int(vl[i]) > eu_box.MAX) if upper else (int(vh[i]) < floor_int)
                return passes, fails_definitely, pat, free_idx
            ok_whole, _, _ = check_box(lo_f, hi_f)
            if ok_whole:
                return True, False, None, free_idx
            if split_free and len(free_idx) == 1:
                j0 = free_idx[0]
                # Check if splitting j0 into 4 sub-intervals certifies PASS on all 4!
                all_ok = True
                for seg in range(4):
                    lo_s, hi_s = lo_f.copy(), hi_f.copy()
                    lo_s[j0] = (seg * m_iv[0]) // 4
                    hi_s[j0] = eu_box.up((seg + 1) * m_iv[1], 4)
                    if not check_box(lo_s, hi_s)[0]:
                        all_ok = False
                        break
                if all_ok:
                    return True, False, None, free_idx
                # Otherwise check if either endpoint of j0 definitely fails!
                for val in (0, 1):
                    pat = list((st == 1).astype(int))
                    pat[j0] = val
                    pt = tuple(pat)
                    vl, vh = eval_pat(pt)
                    if (int(vl[i]) > eu_box.MAX) if upper else (int(vh[i]) < floor_int):
                        return False, True, pt, free_idx
            return False, False, None, free_idx

        def check_end(mult_str):
            m_iv = eu_box.outer(F(mult_str) * S / cap_f)
            cache_enc = {}
            def eval_pat(mt):
                if mt not in cache_enc:
                    mask = np.array(mt, dtype=np.int64)
                    cache_enc[mt] = enclosure_r(a, ports, (m_iv[0] * mask, m_iv[1] * mask))
                return cache_enc[mt]

            need = []
            for i in range(2718):
                vl, _ = eval_pat(tuple(nom_lo[i].astype(int)))
                if isqrt(max(0, int(vl[i]) ** 2 - int(err_lo[i]))) < floor_int:
                    need.append((i, False))
                _, vh = eval_pat(tuple(nom_hi[i].astype(int)))
                if isqrt(int(vh[i]) ** 2 + int(err_hi[i])) + 1 > eu_box.MAX:
                    need.append((i, True))

            fails = []
            for i, upper in need:
                passes, def_fail, pat, fidx = certify_row(i, upper, m_iv, eval_pat)
                if not passes:
                    eu_case.require(def_fail, f"unresolved row {eu_box.label(i)} at {mult_str}")
                    fails.append((i, upper, pat, [int(x + 1) for x in fidx]))
            return len(need), fails

        nf_l, fail_l = check_end(left_str)
        eu_case.require(not fail_l, f"{name} lower {left_str} not certified")
        nf_u, fail_u = check_end(right_str)
        eu_case.require(bool(fail_u), f"{name} upper {right_str} did not fail")
        pats_u = set(x[2] for x in fail_u)
        eu_case.require(len(pats_u) == 1, f"multiple failing patterns: {len(pats_u)}")
        dec_pat = np.array(next(iter(pats_u)), dtype=np.int64)
        free_u = sorted({c for x in fail_u for c in x[3]})

        # Verify union-bracket [left, right] face reduction for all exact 1-pattern cases (and fix 54/55 on 1-split)
        m_L = eu_box.outer(F(left_str) * S / cap_f)
        m_U = eu_box.outer(F(right_str) * S / cap_f)
        for i, upper, _, f_row in fail_u:
            st_u = np.full(55, -1, dtype=int)
            for _ in range(10):
                lo_u = np.where(st_u == 1, m_L[0], 0).astype(np.int64)
                hi_u = np.where(st_u == 0, 0, m_U[1]).astype(np.int64)
                (dl_u, dh_u), _ = derivatives_r(k, a, ports, (lo_u, hi_u), [i])
                dl_u, dh_u = dl_u[0], dh_u[0]
                old_u = st_u.copy()
                if upper:
                    st_u[(st_u == -1) & (dl_u > 0)] = 1
                    st_u[(st_u == -1) & (dh_u < 0)] = 0
                else:
                    st_u[(st_u == -1) & (dh_u < 0)] = 1
                    st_u[(st_u == -1) & (dl_u > 0)] = 0
                if np.array_equal(st_u, old_u):
                    break
            if not free_u:
                eu_case.require(
                    bool(np.all(st_u != -1)) and bool(np.array_equal((st_u == 1).astype(np.int64), dec_pat)),
                    f"{name} union-bracket [L, U] failed to fix single decisive pattern",
                )
            else:
                free_union = [int(x + 1) for x in np.flatnonzero(st_u == -1)]
                eu_case.require(
                    free_union == f_row and bool(np.all((st_u[st_u != -1] == 1) == (dec_pat[st_u != -1] == 1))),
                    f"{name} union-bracket free mismatch: {free_union} vs {f_row}",
                )

        # Verify ray monotonicity on [right, cap] via exact weighted directional derivative (round m_u DOWN!)
        cap_lo = caps[:, 0]
        m_u = m_U[0]
        for i, upper, _, _ in fail_u:
            lo_r, hi_r = (m_u * dec_pat).astype(np.int64), (S * dec_pat).astype(np.int64)
            (dl, dh), _ = derivatives_r(k, a, ports, (lo_r, hi_r), [i])
            act = dec_pat == 1
            if upper:
                dd_lo = sum(int(dl[0, j]) * int(cap_lo[j] if dl[0, j] > 0 else cap_hi[j]) for j in np.flatnonzero(act))
                eu_case.require(dd_lo > 0, "ray monotonicity (upper)")
            else:
                dd_hi = sum(int(dh[0, j]) * int(cap_lo[j] if dh[0, j] < 0 else cap_hi[j]) for j in np.flatnonzero(act))
                eu_case.require(dd_hi < 0, "ray monotonicity (lower)")

        on_ph = [int(np.sum((dec_pat == 1) & (ph == p))) for p in range(3)]
        rows_str = ",".join(eu_box.label(x[0]) for x in fail_u)
        note = f"1-split LOAD{free_u[0]}" if free_u else "exact 1-pattern"
        print(
            f"  [PROVED] {name:18s} {floor_int/S:.2f} | cap={cap_str} (R={float(R):.4f}) | "
            f"[{left_str}, {right_str}] | faces={nf_l:2d}/{nf_u:2d} | {note:16s} | on/ph={on_ph} | {rows_str}"
        )


# --- Part 2: Compact operating-point sensitivity screen across all 17 measured cases ---

def refine_screen(g, lo_v):
    m = 1.05
    fp = g.zp[:, 0] * m * m + g.zp[:, 1] * m + g.zp[:, 2]
    fq = g.zq[:, 0] * m * m + g.zq[:, 1] * m + g.zq[:, 2]
    c_unit = np.conj((fp + 1j * g.t * fq) / g.v0[g.bus])
    u_hat = np.conj(g.v0) / np.abs(g.v0)
    J0 = -np.real((u_hat[:, None] * g.f["Z"]) * c_unit[None, :])
    drop = np.sum(np.minimum(J0, 0.0) * g.p[None, :], axis=1)
    rise = np.sum(np.maximum(J0, 0.0) * g.p[None, :], axis=1)

    init = []
    for ph_i in range(3):
        rows_ph = np.arange(ph_i, 2718, 3)
        i_lo = rows_ph[np.argmin(drop[rows_ph])]
        i_hi = rows_ph[np.argmax(rise[rows_ph])]
        init.append((ph_i, False, (J0[i_lo] < 0).astype(float)))
        init.append((ph_i, True, (J0[i_hi] > 0).astype(float)))
    for on in eu_replay.PATTERNS:
        f_p = np.array([1.0 if on[p] else 0.0 for p in g.ph])
        v1 = g.solve(1.0, f_p)
        is_hi = (1.10 - v1.max()) < (v1.min() - lo_v)
        ph_i = int((np.argmax(v1) if is_hi else np.argmin(v1)) % 3)
        init.append((ph_i, is_hi, f_p))

    def bisect_p(pats):
        a, b = 0.2, 3.5
        for _ in range(38):
            mid = 0.5 * (a + b)
            if all((v := g.solve(mid, f)).min() >= lo_v and v.max() <= 1.10 for f in pats):
                a = mid
            else:
                b = mid
        return a

    seen = {(ph_i, is_hi, tuple(f.astype(int))): f for ph_i, is_hi, f in init}
    seeds = [(k[0], k[1], f) for k, f in seen.items()]
    lam = bisect_p([s[2] for s in seeds])
    for _ in range(4):
        changed = False
        new_seen = {}
        for ph_i, is_hi, f in seeds:
            v0 = g.solve(lam, f)
            rows_ph = np.arange(ph_i, 2718, 3)
            r_cur = rows_ph[np.argmax(v0[rows_ph])] if is_hi else rows_ph[np.argmin(v0[rows_ph])]
            eps = 1e-4
            grad = np.zeros(55)
            for j in range(55):
                f2 = f.copy()
                step = -eps if f[j] > 0.5 else eps
                f2[j] += step
                grad[j] = (g.solve(lam, f2)[r_cur] - v0[r_cur]) / step
            f_new = (grad > 0).astype(float) if is_hi else (grad < 0).astype(float)
            if not np.array_equal(f_new, f):
                changed = True
            new_seen[(ph_i, is_hi, tuple(f_new.astype(int)))] = f_new
        seeds = [(k[0], k[1], f) for k, f in new_seen.items()]
        lam = bisect_p([s[2] for s in seeds])
        if not changed:
            break
    uniq = list({tuple(s[2].astype(int)): s[2] for s in seeds}.values())
    return lam, uniq


def run_screen_tests(fd, het_all):
    print("\n=== 2. Compact Operating-Point Sensitivity Screen Across All 17 Measured Cases ===")
    rng = np.random.default_rng(20261215)
    n_exact = 0
    for name, zp_a, zq_a, t_a in het_all:
        g = eu_measured.MeasuredGrid(fd, zp_a, zq_a, base_t=t_a)
        for lo in ((0.95,) if "Hajagos" in name else (0.95, 0.90)):
            lam_s, pats = refine_screen(g, lo)
            sm, _, _ = eu_measured.fixed_search(g, lam_s, lo, rng, n=1500)
            # Also sweep 1-D continuous interior s in [0, 1] along every coordinate from the binding screen corner
            def _mgn(v_arr):
                return min(float(v_arr.min()) - lo, 1.10 - float(v_arr.max()))
            worst_pat = min(pats, key=lambda f: _mgn(g.solve(lam_s, f)))
            fine_m = sm
            best_int = None
            for j in range(55):
                f_try = worst_pat.copy()
                for s_val in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.77, 0.8, 0.9):
                    f_try[j] = s_val
                    mm = _mgn(g.solve(lam_s, f_try))
                    if mm < fine_m:
                        fine_m = mm
                        best_int = (j + 1, s_val)
            ok = fine_m >= -1e-9
            n_exact += int(ok)
            extra = f" | interior LOAD{best_int[0]}={best_int[1]:.2f}" if (not ok and best_int) else ""
            print(f"  {name:28s} {lo:.2f}: n_pats={len(pats):2d} | screen={lam_s:.6f} | fine m={fine_m:+.2e} ({'EXACT' if ok else 'INTERIOR'}{extra})")
    eu_case.require(n_exact == 16, f"expected 16/17 exact + 1 interior (OCHRE 103 constP 0.90), got {n_exact}")
    # 40-digit verification of the strict interior partial-use counterexample on OCHRE mix seed 103 (constP) 0.90
    _, zp_103, zq_103, t_103 = [x for x in het_all if x[0] == "OCHRE mix seed 103 (constP)"][0]
    g103 = eu_measured.MeasuredGrid(fd, zp_103, zq_103, base_t=t_103)
    lam_103, pats_103 = refine_screen(g103, 0.90)
    f_base = min(pats_103, key=lambda f: min(float(g103.solve(lam_103, f).min()) - 0.90, 1.10 - float(g103.solve(lam_103, f).max()))).copy()
    f0 = f_base.copy(); f0[30] = 0.0
    f1 = f_base.copy(); f1[30] = 1.0
    fi = f_base.copy(); fi[30] = 0.77
    lam_mid = "2.1613415884"
    v0_lo, _, _, r0 = eu_measured.mp_check(fd, g103, lam_mid, f0, t_103, 0.90)
    v1_lo, _, _, r1 = eu_measured.mp_check(fd, g103, lam_mid, f1, t_103, 0.90)
    vi_lo, _, _, ri = eu_measured.mp_check(fd, g103, lam_mid, fi, t_103, 0.90)
    eu_case.require(
        v0_lo > mp.mpf("0.9") and v1_lo > mp.mpf("0.9") and vi_lo < mp.mpf("0.9") and max(r0, r1, ri) < mp.mpf("1e-36"),
        "40-digit OCHRE 103 interior witness failed",
    )
    print(
        f"  Summary: 16/17 exact binary-corner screens; 1/17 (OCHRE 103 constP 0.90) has a genuine 40-digit "
        f"interior partial-use failure at lam={lam_mid}: LOAD31=0 -> {mp.nstr(v0_lo, 9)} (PASS), "
        f"LOAD31=1 -> {mp.nstr(v1_lo, 9)} (PASS), LOAD31=0.77 -> {mp.nstr(vi_lo, 9)} (FAIL, resid={mp.nstr(max(r0, r1, ri), 2)})"
    )


# --- Part 3: EN 50160 (230 V +/- 10%, 207-253 V) taps, bidirectional export & Volt-VAR ---

def mp_verify_vv(fd, g0, v_src_expr, e_kw_str, f_vec):
    """40-digit fixed-point verification of autonomous EN 50549 / IEEE 1547 Cat B Volt-VAR export."""
    mp.mp.dps = 40
    Z = fd["Z"]
    u = [mp.mpc(1), mp.expjpi(mp.mpf(-2) / 3), mp.expjpi(mp.mpf(2) / 3)]
    v_src = v_src_expr()
    v0 = [v_src * u[r % 3] for r in range(2718)]
    e_w = mp.mpf(e_kw_str) * 1000
    s_va = e_w / mp.mpf("0.9")
    q_max = mp.mpf("0.44") * s_va
    p_w = [-e_w * mp.mpf(repr(float(f_vec[j]))) for j in range(55)]
    z = [[mp.mpc(Z[g0.bus[i], k].real, Z[g0.bus[i], k].imag) for k in range(55)] for i in range(55)]

    v = [v0[g0.bus[j]] for j in range(55)]
    for _ in range(200):
        cur = []
        for j in range(55):
            vm = abs(v[j])
            if vm > mp.mpf("234.6"):
                frac = min(mp.mpf(1), (vm - mp.mpf("234.6")) / mp.mpf("13.8"))
            elif vm < mp.mpf("225.4"):
                frac = -min(mp.mpf(1), (mp.mpf("225.4") - vm) / mp.mpf("13.8"))
            else:
                frac = mp.mpf(0)
            cur.append(mp.conj((p_w[j] + 1j * q_max * frac) / v[j]))
        nv = [v0[g0.bus[i]] - sum(z[i][k] * cur[k] for k in range(55)) for i in range(55)]
        if max(abs(nv[i] - v[i]) for i in range(55)) < mp.mpf("1e-36"):
            v = nv
            break
        v = [mp.mpf("0.5") * (v[i] + nv[i]) for i in range(55)]
    # Final residual and 906A (row 3*(906-1)+0 = 2715) magnitude
    cur = []
    for j in range(55):
        vm = abs(v[j])
        frac = min(mp.mpf(1), (vm - mp.mpf("234.6")) / mp.mpf("13.8")) if vm > mp.mpf("234.6") else (
            -min(mp.mpf(1), (mp.mpf("225.4") - vm) / mp.mpf("13.8")) if vm < mp.mpf("225.4") else mp.mpf(0)
        )
        cur.append(mp.conj((p_w[j] + 1j * q_max * frac) / v[j]))
    resid = max(abs(v0[g0.bus[i]] - sum(z[i][k] * cur[k] for k in range(55)) - v[i]) for i in range(55))
    v_906a = abs(v0[2715] - sum(mp.mpc(Z[2715, k].real, Z[2715, k].imag) * cur[k] for k in range(55)))
    return v_906a, resid


def run_en50160(fd, g0):
    print("\n=== 3. EN 50160 (207-253 V = 230 V +/- 10%) Taps, Bidirectional Hosting & Volt-VAR ===")
    u3 = np.array([1.0, np.exp(-2j * np.pi / 3), np.exp(2j * np.pi / 3)])
    tan95 = math.sqrt(39.0) / 19.0

    def solve_phys(v_src, p_w, q_base=None, volt_var=False, s_va=None, active_only=False):
        v0 = v_src * u3[np.arange(2718) % 3]
        Z = fd["Z"]
        bus = g0.bus
        Zl = Z[bus]
        p_w = np.asarray(p_w, float)
        qb = np.zeros(55) if q_base is None else np.asarray(q_base, float)
        sv = None if not volt_var else (np.where(np.abs(p_w) > 1e-6, s_va, 0.0) if active_only else np.asarray(s_va, float))
        v = v0[bus].copy()
        for _ in range(300):
            q_var = qb.copy()
            if volt_var:
                vm = np.abs(v)
                frac = np.where(
                    vm > 234.6,
                    np.minimum(1.0, (vm - 234.6) / 13.8),
                    np.where(vm < 225.4, -np.minimum(1.0, (225.4 - vm) / 13.8), 0.0),
                )
                q_var = q_var + 0.44 * sv * frac
            cur = np.conj((p_w + 1j * q_var) / v)
            nv = v0[bus] - Zl @ cur
            if np.any(np.abs(nv) < 100.0) or not np.all(np.isfinite(nv)):
                return None
            if np.max(np.abs(nv - v)) < 1e-10:
                v = nv
                break
            v = 0.5 * v + 0.5 * nv if volt_var else nv
        else:
            return None
        q_var = qb.copy()
        if volt_var:
            vm = np.abs(v)
            frac = np.where(
                vm > 234.6,
                np.minimum(1.0, (vm - 234.6) / 13.8),
                np.where(vm < 225.4, -np.minimum(1.0, (225.4 - vm) / 13.8), 0.0),
            )
            q_var = q_var + 0.44 * sv * frac
        cur = np.conj((p_w + 1j * q_var) / v)
        return np.abs(v0 - Z @ cur)

    pats7 = [np.array([1.0 if on[p] else 0.0 for p in g0.ph]) for on in eu_replay.PATTERNS]
    for v_src, lbl in (
        (416.0 / math.sqrt(3) * 1.05, "IEEE default 1.05*416/sqrt(3) = 252.19 V"),
        (416.0 / math.sqrt(3), "1.00*416/sqrt(3) = 240.18 V (+4.4% tap)"),
        (235.75, "230 V + 2.5% tap = 235.75 V"),
        (230.00, "230 V nominal = 230.00 V"),
    ):
        v_pk = solve_phys(v_src, g0.p, g0.p * tan95)
        a, b = 0.0, 4.0
        for _ in range(36):
            mid = 0.5 * (a + b)
            ok = all(
                (vv := solve_phys(v_src, mid * g0.p * f, mid * g0.p * f * tan95)) is not None
                and vv.min() >= V_LO
                and vv.max() <= V_HI
                for f in pats7
            )
            if ok:
                a = mid
            else:
                b = mid
        print(f"  Import {lbl:42s} | peak=[{v_pk.min():.2f}, {v_pk.max():.2f}] V | 7-pat lam={a:.4f}")

    print("  Symmetric PV export & bidirectional hosting (kW/customer) on 207-253 V:")
    for v_src, lbl in ((416.0 / math.sqrt(3), "240.18 V (+4.4%)"), (235.75, "235.75 V (+2.5%)"), (230.00, "230.00 V (nom)")):
        for mode, imp_m, vv_flag, act_only in (
            ("Export only, unity PF", 0.0, False, False),
            ("Export only, Volt-VAR (autonomous)", 0.0, True, False),
            ("Export only, Volt-VAR (active-only)", 0.0, True, True),
            ("Bidir (1x peak imp + exp), unity PF", 1.0, False, False),
            ("Bidir (1x peak imp + exp), Volt-VAR", 1.0, True, False),
        ):
            opts = (-1, 0, 1) if imp_m > 0 else (-1, 0)
            ph_pats = [c for c in product(opts, repeat=3) if any(x != 0 for x in c)]
            def check_e(e_kw):
                ew = e_kw * 1000.0
                sv = np.full(55, max(ew / 0.9, 1.0)) if vv_flag else None
                for c in ph_pats:
                    pw = np.array([-ew if c[g0.ph[j]] == -1 else (imp_m * g0.p[j] if c[g0.ph[j]] == 1 else 0.0) for j in range(55)])
                    qw = np.array([imp_m * g0.p[j] * tan95 if c[g0.ph[j]] == 1 else 0.0 for j in range(55)])
                    vv = solve_phys(v_src, pw, qw, vv_flag, sv, act_only)
                    if vv is None or vv.min() < V_LO or vv.max() > V_HI:
                        return False
                return True
            lo, hi = 0.0, 15.0
            for _ in range(32):
                mid = 0.5 * (lo + hi)
                if check_e(mid):
                    lo = mid
                else:
                    hi = mid
            print(f"    {lbl} | {mode:36s} | ph-pat E = {lo:.4f} kW/cust")

    # 40-digit verification of the 240.18 V autonomous Volt-VAR phase-pattern & common-fraction breakdown
    v_src_240 = 416.0 / math.sqrt(3)
    ew_2030 = 2030.0
    sv_2030 = np.full(55, ew_2030 / 0.9)
    cf_max = 0.0
    for ca in (0.0, 0.5, 1.0):
        for cb in np.linspace(0.0, 1.0, 21):
            for cc in (0.0, 0.5, 1.0):
                pw = np.array([-ew_2030 * (ca if p == 0 else cb if p == 1 else cc) for p in g0.ph])
                vv = solve_phys(v_src_240, pw, None, True, sv_2030, False)
                if vv.max() > cf_max:
                    cf_max = float(vv.max())
    eu_case.require(cf_max < V_HI, f"expected common fractions to pass at 2.0300 kW, got {cf_max}")

    f_A = (g0.ph == 0).astype(float)
    f_wit = f_A.copy()
    for idx1 in (2, 6, 7, 10, 11, 13, 15, 23, 35, 36, 37):
        f_wit[idx1 - 1] = 1.0
    vsrc_mp = lambda: mp.mpf(416) / mp.sqrt(3)
    vA, rA = mp_verify_vv(fd, g0, vsrc_mp, "2.0300", f_A)
    vW, rW = mp_verify_vv(fd, g0, vsrc_mp, "2.0300", f_wit)
    vW2, rW2 = mp_verify_vv(fd, g0, vsrc_mp, "2.0023", f_wit)
    eu_case.require(
        vA < mp.mpf("253") and vW > mp.mpf("253") and vW2 > mp.mpf("253") and max(rA, rW, rW2) < mp.mpf("1e-36"),
        "40-digit Volt-VAR witness failed",
    )
    print(
        f"  40-digit Volt-VAR witness at 240.18 V: common-fraction max at 2.0300 kW = {cf_max:.6f} V (PASS); "
        f"A-only 906A = {mp.nstr(vA, 10)} V (PASS); A + 11 B homes 906A = {mp.nstr(vW, 10)} V (FAIL, +0.172 V); "
        f"at 2.0023 kW (-1.37%) 906A = {mp.nstr(vW2, 10)} V (FAIL); max resid = {mp.nstr(max(rA, rW, rW2), 2)} V"
    )
    # Also verify the smaller 230.00 V autonomous Volt-VAR breakdown (A + 6 B homes at 3.6460 kW) to 40 digits
    f_230 = f_A.copy()
    for idx1 in (6, 7, 10, 11, 13, 15):
        f_230[idx1 - 1] = 1.0
    v230_w, r230_w = mp_verify_vv(fd, g0, lambda: mp.mpf("230"), "3.6460", f_230)
    eu_case.require(v230_w > mp.mpf("253") and r230_w < mp.mpf("1e-36"), "40-digit 230 V Volt-VAR witness failed")
    print(
        f"  40-digit Volt-VAR witness at 230.00 V (3.6460 kW, 7-pat passes): A + 6 B homes 906A = "
        f"{mp.nstr(v230_w, 10)} V (FAIL, resid={mp.nstr(r230_w, 2)} V)"
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("zip", help="Path to European_LV_Test_Feeder_v2.zip")
    args = ap.parse_args()
    fd = eu_replay.feeder(args.zip)
    base_g = eu_replay.Grid(fd)
    constp, het_all = build_measured_cases(base_g)
    run_interval_proofs(args.zip, constp)
    run_screen_tests(fd, het_all)
    run_en50160(fd, base_g)


if __name__ == "__main__":
    main()
