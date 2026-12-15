"""Exact 4-way simultaneous (power x resistance x source-magnitude x source-angle) pruner & R3 audit.

Extends source_box_3way.py to full 12-dimensional simultaneous box uncertainty on the EN 50160
domain (|delta_j| = |a_j * r(s_j) - 1| <= 0.02):
  - Power box:            p_j in [plo_j, phi_j], |t_j| <= q = 0.0141 (|p_j| <= 1,864.725 W)
  - Resistance box:       d_j in [dlo_j, dhi_j] subset [0.95, 1.05] (0.38-0.42 ohm)
  - Source-magnitude box: a_j in [alo_j, ahi_j]
  - Source-angle box:     s_j in [slo_j, shi_j], exact Eisenstein unit-circle rotation in Q(omega):
                            r(s) = ((1 + 2s - 3s^2) + 4s*omega) / (1 + 3s^2),  |r(s)| == 1,
                            phi(s) = 2*arctan(sqrt(3)*s) (approx 198.48 deg * s).

Because r(s) is an EXACT unit phasor in Q(omega), v_j = a_j * r(s_j) * u_j lies strictly in
Q(omega) with zero trigonometric rounding, and |a_j*r(s_j) - 1|^2 = (a_j-1)^2 + 12*a_j*s_j^2/(1+3s_j^2)
is checked in exact rationals at all four (a_j, s_j) box corners against (2/100)^2.

By the Z3 QF_NRA theorems in r3_z3.py (Parts B & D), |w|^2 is strictly convex in each t_j, d_j,
a_j, and phi_j, and uniform power, uniform magnitude, and uniform angle corners are all eliminated
simultaneously, reducing 8^4 = 4,096 vertices to 6 x 8 x 6 x 6 = 1,728 mixed vertices.

Writing w_0(t, d, a, s) = sum_k mu_k r(s_k) u_k^2 with mu_k = a_k + d_k t_k / a_k yields exact
Q(omega) radial S_j = Re(conj(w_0) r(s_j) u_j^2) and tangential T_j = Re(conj(w_0) i r(s_j) u_j^2)
leading derivatives, enabling coupled 3-variable iterative (a_j, s_j, d_j) derivative-sign fixing
inside a 3-stage exact rational pruner before exact Q(omega) enclosure.

Two parts:
  1. Independent adversarial audit:
       - 25,000 random 4-way boxes (75,000 da + 75,000 dphi/a + 75,000 dd = 225,000 derivatives);
       - 100 rational edge-case boxes (vs all 4,096 vertices + 5,000 interior points) plus
         degenerate/fixed-source tie regression cases.
  2. Direct wall-time exact rational Q(omega) 5-method benchmark:
       all4096    all distinct (p, d, a, s) vertices (up to 4,096/box);
       mixed1728  6 mixed power x 8 resistance x 6 mixed mag x 6 mixed angle (up to 1,728/box);
       lin1728    mixed1728 pruned by vertex-level exact linear bound E(t, d, a, s);
       pruned     3-stage exact pruner (box-level power-corner drop + coupled iterative (a, s, d)
                  derivative-sign fixing + vertex-level linear bound pruning);
       verdict    same 3-stage pruner stopping at the first proved > limit violation.
     Tested across three workloads (random_4way, near_1v_4way, en50160_4way) with 100% agreement
     checked on verdicts and 10-decimal-place maximum bounds.

Run from the repository root:
    python3 projects/grid-computation/source_box_4way.py [--repeat N]
Requires numpy.
"""
import argparse
import math
import random
import statistics
from fractions import Fraction as F
from itertools import product
from time import perf_counter_ns as now

import numpy as np

from benchmark import ref
import source_asymmetry_check as sac

S = sac.S                       # 230 V
R0 = sac.R0                     # 0.4 ohm
Q = sac.Q                       # 0.0141
DMIN, DMAX = sac.DMIN, sac.DMAX # [0.95, 1.05]
EPS_EN = sac.EPS_EN             # 0.02
EPS2_EN = EPS_EN * EPS_EN       # 1/2500
SMAX_ABS = F("0.0057")          # |sin(Delta)| < 0.04 < 0.05 (Z3 D4 domain)
M = sac.M_EN                    # 0.91
M2 = sac.M2_EN
M3 = sac.M3_EN
P_EN = sac.P_EN
U = sac.U
U2 = sac.U2
CORNERS = sac.CORNERS
S3_LO, S3_HI = ref.sqrt_bounds(F(3))
S3H_LO, S3H_HI = S3_LO / 2, S3_HI / 2


def r_eisenstein(s):
    """Exact unit-norm rotation r(s) = ((1 + 2s - 3s^2) + 4s*omega) / (1 + 3s^2) in Q(omega)."""
    s2 = s * s
    den = F(1) + 3 * s2
    return ref.Phasor((F(1) + 2 * s - 3 * s2) / den, (4 * s) / den)


def check_4way_inputs(plo, phi, dlo, dhi, alo, ahi, slo, shi):
    for j in range(3):
        if plo[j] > phi[j] or max(abs(plo[j]), abs(phi[j])) * R0 > Q * S * S:
            raise ValueError("Power outside proof domain")
        if not (DMIN <= dlo[j] <= dhi[j] <= DMAX):
            raise ValueError("Resistance outside [0.95, 1.05]")
        if alo[j] > ahi[j] or alo[j] <= 0:
            raise ValueError("Invalid source-magnitude range")
        if slo[j] > shi[j] or max(abs(slo[j]), abs(shi[j])) > SMAX_ABS:
            raise ValueError("Source-angle parameter outside Z3 domain")
        for aj in (alo[j], ahi[j]):
            for sj in (slo[j], shi[j]):
                s2 = sj * sj
                dist2 = (aj - F(1)) ** 2 + 12 * aj * s2 / (F(1) + 3 * s2)
                if dist2 > EPS2_EN:
                    raise ValueError("Source corner outside EN 50160 |delta_j| <= 0.02 domain")


def mu_bounds(t, dlo, dhi, alo, ahi):
    """Exact rational [mu_min, mu_max] of mu_k = a_k + d_k * t_k / a_k on [dlo, dhi] x [alo, ahi]."""
    mmin, mmax = [], []
    for k in range(3):
        tk = t[k]
        d_min = dlo[k] if tk >= 0 else dhi[k]
        d_max = dhi[k] if tk >= 0 else dlo[k]
        mmin.append(alo[k] + d_min * tk / alo[k])
        mmax.append(ahi[k] + d_max * tk / ahi[k])
    return mmin, mmax


def arc_radius(s_lo, s_hi, r_mid):
    """Exact rational upper bound on max_{s in [s_lo, s_hi]} |r(s) - r(s_mid)|."""
    if s_lo == s_hi:
        return F(0)
    d1 = (r_eisenstein(s_lo) - r_mid).norm2()
    d2 = (r_eisenstein(s_hi) - r_mid).norm2()
    _, hi = ref.sqrt_bounds(d1 if d1 >= d2 else d2)
    return hi


def power_box_4way_bound(t, dlo, dhi, alo, ahi, slo, shi):
    """Exact rational [lb, ub] for max_{(d, a, s)} N(t, d, a, s) in volts over the 4-way box."""
    dmid = tuple((x + y) / 2 for x, y in zip(dlo, dhi))
    amid = tuple((x + y) / 2 for x, y in zip(alo, ahi))
    smid = tuple((x + y) / 2 for x, y in zip(slo, shi))
    rmid = tuple(r_eisenstein(sk) for sk in smid)
    at = [abs(x) for x in t]
    sat = sum(at)

    # Lower bound evaluated at midpoint (dmid, amid, smid)
    w0_m = sum(
        (u2 * rk * (am + dm * tk / am) for u2, rk, dm, am, tk in zip(U2, rmid, dmid, amid, t)),
        ref.ZERO,
    )
    lo_m, _ = ref.sqrt_bounds(w0_m.norm2())
    e_m = sum(dm * ak * (dm * ak + sat) / am for dm, am, ak in zip(dmid, amid, at)) / M2
    lb = S * max(F(0), lo_m - e_m) / 3

    # Upper bound over whole (d, a, s) box
    mmin, mmax = mu_bounds(t, dlo, dhi, alo, ahi)
    mmid = [(x + y) / 2 for x, y in zip(mmin, mmax)]
    mrad = [(y - x) / 2 for x, y in zip(mmin, mmax)]
    rrad = [arc_radius(slo[k], shi[k], rmid[k]) for k in range(3)]
    w0_c = sum((u2 * rk * mm for u2, rk, mm in zip(U2, rmid, mmid)), ref.ZERO)
    _, hi_c = ref.sqrt_bounds(w0_c.norm2())
    e_hi = sum(dh * ak * (dh * ak + sat) / al for dh, al, ak in zip(dhi, alo, at)) / M2
    rad_sum = sum(mrad[k] + mmax[k] * rrad[k] for k in range(3))
    ub = S * (hi_c + rad_sum + e_hi) / 3
    return lb, ub


def linear_4way(t, d, a, r_tup):
    """Exact rational vertex-level linear enclosure for N(t, d, a, s) in volts."""
    w0 = sum((u2 * rk * (aj + dj * tj / aj) for u2, rk, dj, aj, tj in zip(U2, r_tup, d, a, t)), ref.ZERO)
    at = [abs(x) for x in t]
    sat = sum(at)
    e = sum(dj * ak * (dj * ak + sat) / aj for dj, aj, ak in zip(d, a, at)) / M2
    lo, hi = ref.sqrt_bounds(w0.norm2())
    return S * max(F(0), lo - e) / 3, S * (hi + e) / 3


def vertices_from_box(lo, hi, drop_uniform=False):
    nondeg = all(lo[j] < hi[j] for j in range(3))
    out = []
    for c in CORNERS:
        if drop_uniform and nondeg and sum(c) in (0, 3):
            continue
        v = tuple(hi[j] if c[j] else lo[j] for j in range(3))
        if v not in out:
            out.append(v)
    return out


def fix_4way_box(t, dlo, dhi, alo, ahi, slo, shi):
    """Coupled 3-variable exact rational derivative-sign fixing on (d, a, s) at fixed power corner t.

    Iteratively fixes source magnitudes a_j (via S_j), source angles s_j (via T_j), and phase
    resistances d_j (via S_j / a_j) until convergence, then enforces simultaneous 6-mixed-vertex
    elimination for source magnitudes and source angles. Returns surviving (d, a, s) triples.
    """
    dl, dh = list(dlo), list(dhi)
    al, ah = list(alo), list(ahi)
    sl, sh = list(slo), list(shi)
    at = [abs(x) for x in t]
    sat = sum(at)
    for j in range(3):
        if t[j] == 0:
            dl[j] = dh[j]

    # Cache Eisenstein phasors r(s) and conj(r(s)) for endpoints encountered
    r_cache = {}
    def get_r(sv):
        val = r_cache.get(sv)
        if val is None:
            r = r_eisenstein(sv)
            val = (r, sac.conj_w(r))
            r_cache[sv] = val
        return val

    changed = True
    while changed:
        changed = False
        if dl == dh and al == ah and sl == sh:
            break
        mmin, mmax = mu_bounds(t, dl, dh, al, ah)
        mmid = [(x + y) / 2 for x, y in zip(mmin, mmax)]
        mrad = [(y - x) / 2 for x, y in zip(mmin, mmax)]
        smid = [(x + y) / 2 for x, y in zip(sl, sh)]
        rmid = [get_r(sk)[0] for sk in smid]
        rrad = [arc_radius(sl[k], sh[k], rmid[k]) for k in range(3)]
        w0_c = sum((u2 * rk * mm for u2, rk, mm in zip(U2, rmid, mmid)), ref.ZERO)
        _, hi_c = ref.sqrt_bounds(w0_c.norm2())
        e_hi = sum(dh[k] * at[k] * (dh[k] * at[k] + sat) / al[k] for k in range(3)) / M2
        w_max = hi_c + sum(mrad[k] + mmax[k] * rrad[k] for k in range(3)) + e_hi

        sd_at = sum(dh[k] * at[k] for k in range(3))
        gamma_a = P_EN * sd_at / M2
        gamma_d = P_EN * sd_at / M3
        err_a = e_hi + w_max * gamma_a

        for j in range(3):
            if al[j] == ah[j] and sl[j] == sh[j] and dl[j] == dh[j]:
                continue
            kp, km = (j + 1) % 3, (j - 1) % 3
            rj_lo, _ = get_r(sl[j])
            rj_hi, _ = get_r(sh[j])
            _, cr_kp_lo = get_r(sl[kp])
            _, cr_kp_hi = get_r(sh[kp])
            _, cr_km_lo = get_r(sl[km])
            _, cr_km_hi = get_r(sh[km])

            # Exact Q(omega) endpoint rotations for Delta_min = phi(sl_j)-phi(sh_k) and Delta_max = phi(sh_j)-phi(sl_k)
            q_dp_lo = rj_lo * cr_kp_hi
            q_dp_hi = rj_hi * cr_kp_lo
            q_dm_lo = rj_lo * cr_km_hi
            q_dm_hi = rj_hi * cr_km_lo

            # Exact Z3-proved Q(omega) formulas: f1 < 0 (inc), f2 < 0 (dec), g1 > 0 (inc), g2 < 0 (inc)
            if al[j] < ah[j] or (dl[j] < dh[j] and t[j] != 0):
                f1_lo = -q_dp_lo.a / 2 + q_dp_lo.b
                f1_hi = -q_dp_hi.a / 2 + q_dp_hi.b
                f2_lo = -q_dm_hi.a / 2 - q_dm_hi.b / 2
                f2_hi = -q_dm_lo.a / 2 - q_dm_lo.b / 2
                Smin = mmin[j] + mmax[kp] * f1_lo + mmax[km] * f2_lo
                Smax = mmax[j] + mmin[kp] * f1_hi + mmin[km] * f2_hi

                # 1) Try fixing source magnitude a_j
                if al[j] < ah[j]:
                    if Smin > err_a:
                        al[j] = ah[j]
                        changed = True
                    elif Smax < -err_a:
                        ah[j] = al[j]
                        changed = True

                # 2) Try fixing resistance d_j
                if dl[j] < dh[j] and t[j] != 0:
                    eta_j = (dh[j] * at[j] + sat) / (M2 * al[j])
                    err_d = e_hi / al[j] + w_max * (eta_j + gamma_d)
                    if Smin > 0 and Smin / ah[j] > err_d:
                        if t[j] > 0:
                            dl[j] = dh[j]
                        else:
                            dh[j] = dl[j]
                        changed = True
                    elif Smax < 0 and Smax / ah[j] < -err_d:
                        if t[j] > 0:
                            dh[j] = dl[j]
                        else:
                            dl[j] = dh[j]
                        changed = True

            # 3) Try fixing source angle s_j (since dphi/ds > 0 and a_j > 0, sign matches T_j)
            if sl[j] < sh[j]:
                g1_lo = S3H_LO * q_dp_lo.a
                g1_hi = S3H_HI * q_dp_hi.a
                g2_lo = -S3H_HI * (q_dm_lo.a - q_dm_lo.b)
                g2_hi = -S3H_LO * (q_dm_hi.a - q_dm_hi.b)
                Tmin = mmin[kp] * g1_lo + mmax[km] * g2_lo
                Tmax = mmax[kp] * g1_hi + mmin[km] * g2_hi
                if Tmin > err_a:
                    sl[j] = sh[j]
                    changed = True
                elif Tmax < -err_a:
                    sh[j] = sl[j]
                    changed = True

    d_verts = vertices_from_box(dl, dh, drop_uniform=False)
    a_verts = vertices_from_box(al, ah, drop_uniform=True)
    if all(alo[j] < ahi[j] for j in range(3)):
        a_verts = [av for av in a_verts if av != alo and av != ahi]
    s_verts = vertices_from_box(sl, sh, drop_uniform=True)
    if all(slo[j] < shi[j] for j in range(3)):
        s_verts = [sv for sv in s_verts if sv != slo and sv != shi]
    return [(dv, av, sv) for dv in d_verts for av in a_verts for sv in s_verts]


def enclose_4way(point, d, a, r_tup, stats, limit):
    t = tuple(p * R0 / S ** 2 for p in point)
    v_src = tuple(U[j] * r_tup[j] * a[j] for j in range(3))
    vf = tuple((float(v_j.a), float(v_j.b)) for v_j in v_src)
    stats["solved"] += 1
    lo, hi = sac.bound_candidate_src(sac.proposal_src(t, d, vf, 10), t, d, v_src)
    if lo <= limit < hi:
        stats["retries"] += 1
        lo, hi = sac.enclosure_src(t, d, v_src)
    return lo, hi


def verdict_of(lo, hi, limit):
    if lo > limit:
        return "VIOLATION"
    if hi <= limit:
        return "CERTIFIED"
    return "UNRESOLVED"


def solve_bruteforce(plo, phi, dlo, dhi, alo, ahi, slo, shi, limit, drop_uniform):
    stats = {"solved": 0, "retries": 0}
    p_verts = vertices_from_box(plo, phi, drop_uniform=drop_uniform)
    d_verts = vertices_from_box(dlo, dhi, drop_uniform=False)
    a_verts = vertices_from_box(alo, ahi, drop_uniform=drop_uniform)
    s_verts = vertices_from_box(slo, shi, drop_uniform=drop_uniform)
    r_map = {sv: tuple(r_eisenstein(x) for x in sv) for sv in s_verts}
    best_lo, best_hi = F(0), F(0)
    for pt in p_verts:
        for dv in d_verts:
            for av in a_verts:
                for sv in s_verts:
                    lo, hi = enclose_4way(pt, dv, av, r_map[sv], stats, limit)
                    if lo > best_lo:
                        best_lo = lo
                    if hi > best_hi:
                        best_hi = hi
    return verdict_of(best_lo, best_hi, limit), best_lo, best_hi, stats


def solve_lin1728(plo, phi, dlo, dhi, alo, ahi, slo, shi, limit):
    stats = {"solved": 0, "retries": 0}
    p_verts = vertices_from_box(plo, phi, drop_uniform=True)
    d_verts = vertices_from_box(dlo, dhi, drop_uniform=False)
    a_verts = vertices_from_box(alo, ahi, drop_uniform=True)
    s_verts = vertices_from_box(slo, shi, drop_uniform=True)
    r_map = {sv: tuple(r_eisenstein(x) for x in sv) for sv in s_verts}
    cands = []
    for pt in p_verts:
        t = tuple(p * R0 / S ** 2 for p in pt)
        for dv in d_verts:
            for av in a_verts:
                for sv in s_verts:
                    r_tup = r_map[sv]
                    l_lo, l_hi = linear_4way(t, dv, av, r_tup)
                    cands.append((l_hi, l_lo, pt, dv, av, r_tup))
    cands.sort(key=lambda x: x[0], reverse=True)
    best_lo, best_hi = F(0), F(0)
    for l_hi, _, pt, dv, av, r_tup in cands:
        if l_hi < best_lo:
            break
        lo, hi = enclose_4way(pt, dv, av, r_tup, stats, limit)
        if lo > best_lo:
            best_lo = lo
        if hi > best_hi:
            best_hi = hi
    return verdict_of(best_lo, best_hi, limit), best_lo, best_hi, stats


def solve_pruned_4way(plo, phi, dlo, dhi, alo, ahi, slo, shi, limit, stop_on_violation=False):
    stats = {"solved": 0, "retries": 0, "corners_kept": 0, "das_kept": 0}
    p_verts = vertices_from_box(plo, phi, drop_uniform=True)
    # Stage 1: box-level power-corner pruning over whole (d, a, s) box
    p_info = []
    best_box_lo = F(0)
    for pt in p_verts:
        t = tuple(p * R0 / S ** 2 for p in pt)
        bl, bh = power_box_4way_bound(t, dlo, dhi, alo, ahi, slo, shi)
        if bl > best_box_lo:
            best_box_lo = bl
        p_info.append((bh, bl, pt, t))
    p_info.sort(key=lambda x: x[0], reverse=True)

    # Stage 2: coupled 3-variable (a, s, d) derivative-sign fixing on surviving power corners
    r_cache = {}
    def get_rtup(sv):
        rt = r_cache.get(sv)
        if rt is None:
            rt = tuple(r_eisenstein(x) for x in sv)
            r_cache[sv] = rt
        return rt

    cands = []
    for bh, _, pt, t in p_info:
        if bh < best_box_lo:
            break
        stats["corners_kept"] += 1
        das_triples = fix_4way_box(t, dlo, dhi, alo, ahi, slo, shi)
        stats["das_kept"] += len(das_triples)
        for dv, av, sv in das_triples:
            rt = get_rtup(sv)
            l_lo, l_hi = linear_4way(t, dv, av, rt)
            if l_lo > best_box_lo:
                best_box_lo = l_lo
            cands.append((l_hi, l_lo, pt, dv, av, rt))

    # Stage 3: vertex-level linear pruning + exact Q(omega) enclosure
    cands.sort(key=lambda x: x[0], reverse=True)
    best_lo, best_hi = F(0), F(0)
    for l_hi, _, pt, dv, av, rt in cands:
        if l_hi < best_lo:
            break
        lo, hi = enclose_4way(pt, dv, av, rt, stats, limit)
        if lo > best_lo:
            best_lo = lo
        if hi > best_hi:
            best_hi = hi
        if stop_on_violation and best_lo > limit:
            return "VIOLATION", best_lo, best_hi, stats
    return verdict_of(best_lo, best_hi, limit), best_lo, best_hi, stats


# =============================================================================
# PART 1: ADVERSARIAL AUDIT OF 4-WAY DERIVATIVE BOUNDS, STRESS & EDGE CASES
# =============================================================================

def audit_4way_pruner():
    print("=== 1. Adversarial Audit of 4-Way Coupled (a, s, d) Bounds, Stress & Edge Cases ===")
    rng = np.random.default_rng(20261215)
    om = np.exp(2j * np.pi / 3)
    u = np.array([1.0, om ** 2, om])
    u2 = np.array([1.0, om, om ** 2])
    m_f, m2_f, m3_f, p_f = float(M), float(M2), float(M3), float(P_EN)

    def solve_np(t, d, a, phi):
        v = a * np.exp(1j * phi) * u
        z = v.astype(complex).copy()
        for _ in range(100):
            h = t / np.conj(z)
            nz = v + d * h + h.sum(axis=-1, keepdims=True)
            if np.max(np.abs(nz - z)) < 1e-14:
                z = nz
                break
            z = nz
        return (z * u).sum(axis=-1)

    # 1A: 25,000 random 4-way boxes (225,000 da, dphi/a, dd derivatives)
    N = 25000
    t = rng.uniform(-0.0141, 0.0141, size=(N, 3))
    dlo = rng.uniform(0.95, 1.05, size=(N, 3)); dhi = rng.uniform(0.95, 1.05, size=(N, 3))
    dlo, dhi = np.minimum(dlo, dhi), np.maximum(dlo, dhi)
    alo = rng.uniform(0.99, 1.01, size=(N, 3)); ahi = rng.uniform(0.99, 1.01, size=(N, 3))
    alo, ahi = np.minimum(alo, ahi), np.maximum(alo, ahi)
    slo = rng.uniform(-0.0049, 0.0049, size=(N, 3)); shi = rng.uniform(-0.0049, 0.0049, size=(N, 3))
    slo, shi = np.minimum(slo, shi), np.maximum(slo, shi)

    d = dlo + rng.uniform(0, 1, size=(N, 3)) * (dhi - dlo)
    a = alo + rng.uniform(0, 1, size=(N, 3)) * (ahi - alo)
    s = slo + rng.uniform(0, 1, size=(N, 3)) * (shi - slo)
    phi = 2.0 * np.arctan(np.sqrt(3.0) * s)
    assert np.max(np.abs(a * np.exp(1j * phi) - 1.0)) <= 0.02

    at = np.abs(t); sat = at.sum(axis=-1)
    mu_min = alo + np.where(t >= 0, dlo * t, dhi * t) / alo
    mu_max = ahi + np.where(t >= 0, dhi * t, dlo * t) / ahi
    mu_mid = 0.5 * (mu_min + mu_max); mu_rad = 0.5 * (mu_max - mu_min)
    smid = 0.5 * (slo + shi)
    ph_lo = 2.0 * np.arctan(np.sqrt(3.0) * slo)
    ph_hi = 2.0 * np.arctan(np.sqrt(3.0) * shi)
    ph_mid = 2.0 * np.arctan(np.sqrt(3.0) * smid)
    r_rad = np.maximum(np.abs(np.exp(1j * ph_lo) - np.exp(1j * ph_mid)), np.abs(np.exp(1j * ph_hi) - np.exp(1j * ph_mid)))
    w0_mid = (mu_mid * np.exp(1j * ph_mid) * u2).sum(axis=-1)
    e_hi = (dhi * at * (dhi * at + sat[:, None]) / alo).sum(axis=-1) / m2_f
    w_max = np.abs(w0_mid) + (mu_rad + mu_max * r_rad).sum(axis=-1) + e_hi
    sd_at = (dhi * at).sum(axis=-1)
    gamma_a = p_f * sd_at / m2_f
    gamma_d = p_f * sd_at / m3_f
    err_a = e_hi + w_max * gamma_a

    s3h = math.sqrt(3.0) / 2.0
    eps_fd = 1e-7
    viol_a = viol_p = viol_d = 0
    max_ra = max_rp = max_rd = 0.0
    w0_pt_s = ((a + d * t / a) * np.exp(1j * phi) * u2).sum(axis=-1)

    for j in range(3):
        kp, km = (j + 1) % 3, (j - 1) % 3
        dp_lo = ph_lo[:, j] - ph_hi[:, kp]; dp_hi = ph_hi[:, j] - ph_lo[:, kp]
        dm_lo = ph_lo[:, j] - ph_hi[:, km]; dm_hi = ph_hi[:, j] - ph_lo[:, km]
        f1_lo = -0.5 * np.cos(dp_lo) + s3h * np.sin(dp_lo); f1_hi = -0.5 * np.cos(dp_hi) + s3h * np.sin(dp_hi)
        f2_lo = -0.5 * np.cos(dm_hi) - s3h * np.sin(dm_hi); f2_hi = -0.5 * np.cos(dm_lo) - s3h * np.sin(dm_lo)
        g1_lo = s3h * np.cos(dp_lo) + 0.5 * np.sin(dp_lo); g1_hi = s3h * np.cos(dp_hi) + 0.5 * np.sin(dp_hi)
        g2_lo = -s3h * np.cos(dm_lo) + 0.5 * np.sin(dm_lo); g2_hi = -s3h * np.cos(dm_hi) + 0.5 * np.sin(dm_hi)
        Smin = mu_min[:, j] + mu_max[:, kp] * f1_lo + mu_max[:, km] * f2_lo
        Smax = mu_max[:, j] + mu_min[:, kp] * f1_hi + mu_min[:, km] * f2_hi
        Tmin = mu_min[:, kp] * g1_lo + mu_max[:, km] * g2_lo
        Tmax = mu_max[:, kp] * g1_hi + mu_min[:, km] * g2_hi

        ap, am = a.copy(), a.copy(); ap[:, j] += eps_fd; am[:, j] -= eps_fd
        da_ex = (np.abs(solve_np(t, d, ap, phi)) ** 2 - np.abs(solve_np(t, d, am, phi)) ** 2) / (4 * eps_fd)
        pp, pm = phi.copy(), phi.copy(); pp[:, j] += eps_fd; pm[:, j] -= eps_fd
        dp_ex = (np.abs(solve_np(t, d, a, pp)) ** 2 - np.abs(solve_np(t, d, a, pm)) ** 2) / (4 * eps_fd * a[:, j])
        dp2, dm2 = d.copy(), d.copy(); dp2[:, j] += eps_fd; dm2[:, j] -= eps_fd
        dd_ex = (np.abs(solve_np(t, dp2, a, phi)) ** 2 - np.abs(solve_np(t, dm2, a, phi)) ** 2) / (4 * eps_fd)

        viol_a += int(np.sum((da_ex < Smin - err_a) | (da_ex > Smax + err_a)))
        viol_p += int(np.sum((dp_ex < Tmin - err_a) | (dp_ex > Tmax + err_a)))
        eta_j = (dhi[:, j] * at[:, j] + sat) / (m2_f * alo[:, j])
        err_d = e_hi / alo[:, j] + w_max * (eta_j + gamma_d)
        dd_lo = np.where(
            t[:, j] >= 0,
            t[:, j] * (np.where(Smin >= 0, Smin / ahi[:, j], Smin / alo[:, j]) - err_d),
            t[:, j] * (np.where(Smax >= 0, Smax / alo[:, j], Smax / ahi[:, j]) + err_d),
        )
        dd_hi = np.where(
            t[:, j] >= 0,
            t[:, j] * (np.where(Smax >= 0, Smax / alo[:, j], Smax / ahi[:, j]) + err_d),
            t[:, j] * (np.where(Smin >= 0, Smin / ahi[:, j], Smin / alo[:, j]) - err_d),
        )
        viol_d += int(np.sum((dd_ex < dd_lo) | (dd_ex > dd_hi)))

        S_pt = np.real(np.conj(w0_pt_s) * np.exp(1j * phi[:, j]) * u2[j])
        T_pt = np.real(np.conj(w0_pt_s) * 1j * np.exp(1j * phi[:, j]) * u2[j])
        max_ra = max(max_ra, float(np.max(np.abs(da_ex - S_pt) / err_a)))
        max_rp = max(max_rp, float(np.max(np.abs(dp_ex - T_pt) / err_a)))
        nz = np.abs(t[:, j]) > 1e-6
        max_rd = max(max_rd, float(np.max(np.abs(dd_ex[nz] / t[nz, j] - S_pt[nz] / a[nz, j]) / err_d[nz])))

    assert viol_a == 0 and viol_p == 0 and viol_d == 0
    print(f"  25,000 random 4-way boxes (225,000 derivatives): viol=(a:{viol_a}, phi:{viol_p}, d:{viol_d}) | "
          f"max|err|/bd=(a:{max_ra:.4f}, phi:{max_rp:.4f}, d:{max_rd:.4f})")

    # 1B: 100 rational edge-case 4-way boxes checked against ALL 4,096 vertices!
    prng = random.Random(20261215)
    edge_viol = 0
    for idx in range(100):
        # Mix degenerate/zero-power/narrow/wide edge cases
        if idx < 25:
            p_vals = [prng.choice([-1864, -1000, 0, 1000, 1864]) for _ in range(6)]
        else:
            p_vals = [prng.randint(-1864, 1864) for _ in range(6)]
        plo = tuple(F(min(p_vals[2 * j], p_vals[2 * j + 1])) for j in range(3))
        phi_p = tuple(F(max(p_vals[2 * j], p_vals[2 * j + 1])) for j in range(3))
        d_raw = [prng.randint(950, 1050) for _ in range(6)]
        dlo = tuple(F(min(d_raw[2 * j], d_raw[2 * j + 1]), 1000) for j in range(3))
        dhi = tuple(F(max(d_raw[2 * j], d_raw[2 * j + 1]), 1000) for j in range(3))
        a_raw = [prng.randint(990, 1010) for _ in range(6)]
        alo = tuple(F(min(a_raw[2 * j], a_raw[2 * j + 1]), 1000) for j in range(3))
        ahi = tuple(F(max(a_raw[2 * j], a_raw[2 * j + 1]), 1000) for j in range(3))
        s_raw = [prng.randint(-49, 49) for _ in range(6)]
        slo = tuple(F(min(s_raw[2 * j], s_raw[2 * j + 1]), 10000) for j in range(3))
        shi = tuple(F(max(s_raw[2 * j], s_raw[2 * j + 1]), 10000) for j in range(3))
        check_4way_inputs(plo, phi_p, dlo, dhi, alo, ahi, slo, shi)

        # Fast numpy check of ALL 4,096 vertices + 40 random interior points vs exact pruned box
        pv = vertices_from_box(plo, phi_p, drop_uniform=False)
        dv = vertices_from_box(dlo, dhi, drop_uniform=False)
        av = vertices_from_box(alo, ahi, drop_uniform=False)
        sv = vertices_from_box(slo, shi, drop_uniform=False)
        # Vectorize all vertex combinations for this box
        n_v = len(pv) * len(dv) * len(av) * len(sv)
        t_arr = np.empty((n_v, 3)); d_arr = np.empty((n_v, 3)); a_arr = np.empty((n_v, 3)); ph_arr = np.empty((n_v, 3))
        k = 0
        for p_c in pv:
            tc = [float(x * R0 / S ** 2) for x in p_c]
            for d_c in dv:
                dc = [float(x) for x in d_c]
                for a_c in av:
                    ac = [float(x) for x in a_c]
                    for s_c in sv:
                        t_arr[k] = tc; d_arr[k] = dc; a_arr[k] = ac
                        ph_arr[k] = [2.0 * math.atan(math.sqrt(3.0) * float(x)) for x in s_c]
                        k += 1
        max_all = float(np.max(np.abs(solve_np(t_arr, d_arr, a_arr, ph_arr)))) * float(S) / 3.0
        # Also test 50 interior points
        t_i = np.array([[float(plo[j] + (phi_p[j] - plo[j]) * F(prng.randint(1, 99), 100)) * float(R0 / S ** 2) for j in range(3)] for _ in range(50)])
        d_i = np.array([[float(dlo[j] + (dhi[j] - dlo[j]) * F(prng.randint(1, 99), 100)) for j in range(3)] for _ in range(50)])
        a_i = np.array([[float(alo[j] + (ahi[j] - alo[j]) * F(prng.randint(1, 99), 100)) for j in range(3)] for _ in range(50)])
        s_i = np.array([[2.0 * math.atan(math.sqrt(3.0) * float(slo[j] + (shi[j] - slo[j]) * F(prng.randint(1, 99), 100))) for j in range(3)] for _ in range(50)])
        max_int = float(np.max(np.abs(solve_np(t_i, d_i, a_i, s_i)))) * float(S) / 3.0
        if max_int > max_all + 1e-10:
            edge_viol += 1
        # Exact pruned enclosure must enclose max_all!
        _, lo_p, hi_p, _ = solve_pruned_4way(plo, phi_p, dlo, dhi, alo, ahi, slo, shi, F(1))
        if not (float(lo_p) - 1e-10 <= max_all <= float(hi_p) + 1e-10):
            edge_viol += 1
    assert edge_viol == 0
    # 1C: Degenerate & fixed-source zero-power tie regression tests (exact bl == bh == best_box_lo cases)
    reg_boxes = [
        ((F(-100), F(0), F(0)), (F(0), F(1500), F(1500)),
         (F("0.95"), F("0.95"), F("0.95")), (F("1.05"), F("1.05"), F("1.05")),
         (F("1.01305"), F(1), F(1)), (F("1.01305"), F(1), F(1)),
         (F("0.001"), F("0.001"), F("0.001")), (F("0.001"), F("0.001"), F("0.001"))),
        ((F(0), F(0), F(0)), (F(0), F(1475), F(0)),
         (F("0.95"), F("0.95"), F("0.95")), (F("1.05"), F("1.05"), F("1.05")),
         (F("1.01305"), F(1), F(1)), (F("1.01305"), F(1), F(1)),
         (F(0), F(0), F(0)), (F(0), F(0), F(0))),
        ((F(0), F(0), F(0)), (F(0), F(0), F(0)),
         (F("0.95"), F("0.95"), F("0.95")), (F("1.05"), F("1.05"), F("1.05")),
         (F("1.02"), F("0.98"), F("0.98")), (F("1.02"), F("0.98"), F("0.98")),
         (F(0), F(0), F(0)), (F(0), F(0), F(0))),
        ((F(0), F(0), F(0)), (F(0), F(0), F(0)),
         (F("0.95"), F("0.95"), F("0.95")), (F("1.05"), F("1.05"), F("1.05")),
         (F("1.01"), F(1), F(1)), (F("1.01"), F(1), F(1)),
         (F(0), F(0), F(0)), (F(0), F(0), F(0))),
    ]
    for rb in reg_boxes:
        check_4way_inputs(*rb)
        r_st, r_lo, r_hi, _ = solve_bruteforce(*rb, F(1), drop_uniform=False)
        for stop_v in (False, True):
            p_st, p_lo, p_hi, _ = solve_pruned_4way(*rb, F(1), stop_on_violation=stop_v)
            assert p_st == r_st, f"regression verdict mismatch: {p_st} vs {r_st}"
            if not stop_v:
                assert ref.decimal(p_lo) == ref.decimal(r_lo) and ref.decimal(p_hi, up=True) == ref.decimal(r_hi, up=True)
    print("  100 rational edge-case 4-way boxes (vs all 4,096 vertices + 5,000 interior points) + 4 tie regressions: 0 violations")


# =============================================================================
# PART 2: EXACT RATIONAL Q(omega) 5-METHOD 4-WAY BENCHMARK
# =============================================================================

def make_4way_workloads():
    prng = random.Random(20261215)

    def gen_box(a_lo_m, a_hi_m, s_lim):
        ps = [prng.randint(-1864, 1864) for _ in range(6)]
        plo = tuple(F(min(ps[2 * j], ps[2 * j + 1])) for j in range(3))
        phi = tuple(F(max(ps[2 * j], ps[2 * j + 1])) for j in range(3))
        ds = [prng.randint(950, 1050) for _ in range(6)]
        dlo = tuple(F(min(ds[2 * j], ds[2 * j + 1]), 1000) for j in range(3))
        dhi = tuple(F(max(ds[2 * j], ds[2 * j + 1]), 1000) for j in range(3))
        as_ = [prng.randint(a_lo_m, a_hi_m) for _ in range(6)]
        alo = tuple(F(min(as_[2 * j], as_[2 * j + 1]), 1000) for j in range(3))
        ahi = tuple(F(max(as_[2 * j], as_[2 * j + 1]), 1000) for j in range(3))
        ss = [prng.randint(-s_lim, s_lim) for _ in range(6)]
        slo = tuple(F(min(ss[2 * j], ss[2 * j + 1]), 10000) for j in range(3))
        shi = tuple(F(max(ss[2 * j], ss[2 * j + 1]), 10000) for j in range(3))
        check_4way_inputs(plo, phi, dlo, dhi, alo, ahi, slo, shi)
        return (plo, phi, dlo, dhi, alo, ahi, slo, shi)

    # 1. random_4way: 25 boxes, +/-0.5% mag & +/-0.40 deg angle, 1.5 V limit (mix of viol/cert)
    w_rand = [gen_box(995, 1005, 20) for _ in range(25)]

    # 2. near_1v_4way: 25 boxes rescaled so max imbalance lies within +/-3% of 1.0 V
    w_near = []
    while len(w_near) < 25:
        plo, phi, dlo, dhi, alo, ahi, slo, shi = gen_box(997, 1003, 12)
        _, lo_p, hi_p, _ = solve_pruned_4way(plo, phi, dlo, dhi, alo, ahi, slo, shi, F(1))
        val = float((lo_p + hi_p) / 2)
        if val < 0.35:
            continue
        # Rescale power & source offsets smoothly toward 1 V target in [0.97, 1.03] V
        tgt = prng.uniform(0.97, 1.03)
        sc = tgt / val
        if sc * max(max(abs(x), abs(y)) for x, y in zip(plo, phi)) > 1864:
            continue
        plo_n = tuple(F(int(round(float(x) * sc))) for x in plo)
        phi_n = tuple(F(int(round(float(x) * sc))) for x in phi)
        alo_n = tuple(F(1) + F(int(round(float(x - 1) * sc * 10000)), 10000) for x in alo)
        ahi_n = tuple(F(1) + F(int(round(float(x - 1) * sc * 10000)), 10000) for x in ahi)
        slo_n = tuple(F(int(round(float(x) * sc * 100000)), 100000) for x in slo)
        shi_n = tuple(F(int(round(float(x) * sc * 100000)), 100000) for x in shi)
        try:
            check_4way_inputs(plo_n, phi_n, dlo, dhi, alo_n, ahi_n, slo_n, shi_n)
        except ValueError:
            continue
        w_near.append((plo_n, phi_n, dlo, dhi, alo_n, ahi_n, slo_n, shi_n))

    # 3. en50160_4way: 25 boxes, full EN 50160 +/-1.0% mag & +/-0.97 deg angle, 3.0 V limit (mix of viol/cert)
    w_en = [gen_box(990, 1010, 49) for _ in range(25)]
    return [
        ("random_4way", w_rand, F("1.5")),
        ("near_1v_4way", w_near, F(1)),
        ("en50160_4way", w_en, F(3)),
    ]


def fmt10(x):
    return f"{float(x):.10f}"


def benchmark_4way(repeats):
    print(f"\n=== 2. Exact Rational Q(omega) 5-Method 4-Way Benchmark (repeats={repeats}) ===")
    workloads = make_4way_workloads()
    methods = [
        ("all4096", lambda b, lim: solve_bruteforce(*b, lim, drop_uniform=False)),
        ("mixed1728", lambda b, lim: solve_bruteforce(*b, lim, drop_uniform=True)),
        ("lin1728", lambda b, lim: solve_lin1728(*b, lim)),
        ("pruned", lambda b, lim: solve_pruned_4way(*b, lim, stop_on_violation=False)),
        ("verdict", lambda b, lim: solve_pruned_4way(*b, lim, stop_on_violation=True)),
    ]
    for wname, boxes, limit in workloads:
        n = len(boxes)
        # First pass: strict 100% agreement check across all 5 methods on all boxes
        ref_out = {}
        times = {m[0]: [] for m in methods}
        vcounts = {m[0]: 0 for m in methods}
        retries = {m[0]: 0 for m in methods}
        pruned_corners = 0
        pruned_das = 0
        verdicts_cnt = {"VIOLATION": 0, "CERTIFIED": 0, "UNRESOLVED": 0}

        for r in range(repeats):
            order = methods[r % len(methods):] + methods[:r % len(methods)]
            for mname, fn in order:
                t0 = now()
                outs = [fn(b, limit) for b in boxes]
                dt_ms = (now() - t0) / 1e6
                times[mname].append(dt_ms)
                if r == 0:
                    vcounts[mname] = sum(o[3]["solved"] for o in outs)
                    retries[mname] = sum(o[3]["retries"] for o in outs)
                    if mname == "pruned":
                        pruned_corners = sum(o[3]["corners_kept"] for o in outs)
                        pruned_das = sum(o[3]["das_kept"] for o in outs)
                    if mname == "all4096":
                        ref_out = outs
                        for o in outs:
                            verdicts_cnt[o[0]] += 1
                    else:
                        if ref_out:
                            for idx, (ro, mo) in enumerate(zip(ref_out, outs)):
                                assert ro[0] == mo[0], f"{wname}[{idx}] {mname} verdict mismatch: {mo[0]} vs {ro[0]}"
                                if mname != "verdict":
                                    assert ref.decimal(ro[1]) == ref.decimal(mo[1]) and ref.decimal(ro[2], up=True) == ref.decimal(mo[2], up=True), (
                                        f"{wname}[{idx}] {mname} outward 10-decimal mismatch: "
                                        f"{ref.decimal(mo[1])}-{ref.decimal(mo[2], up=True)} vs {ref.decimal(ro[1])}-{ref.decimal(ro[2], up=True)}"
                                    )
                                elif mo[0] == "VIOLATION":
                                    assert mo[1] > limit

        med_all = statistics.median(times["all4096"])
        med_mix = statistics.median(times["mixed1728"])
        print(f"\nWorkload: {wname} (n={n}, limit={float(limit):.1f} V, viol={verdicts_cnt['VIOLATION']}, cert={verdicts_cnt['CERTIFIED']}, unres={verdicts_cnt['UNRESOLVED']})")
        print(f"  Pruned stage stats: power_corners_kept={pruned_corners/n:.2f}/6, das_kept={pruned_das/n:.2f}/1728")
        print(f"  {'Method':10s} | {'Verts/box':>9s} | {'Retries':>7s} | {'Median ms':>10s} | {'vs all4096':>10s} | {'vs mixed1728':>12s}")
        for mname, _ in methods:
            med = statistics.median(times[mname])
            print(f"  {mname:10s} | {vcounts[mname]/n:9.2f} | {retries[mname]:7d} | {med:10.1f} | {med_all/med:9.2f}x | {med_mix/med:11.2f}x")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repeat", type=int, default=3, help="Number of rotating timing passes")
    args = ap.parse_args()
    audit_4way_pruner()
    benchmark_4way(args.repeat)


if __name__ == "__main__":
    main()
