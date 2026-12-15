"""Exact verdicts for R5 boxes with unequal customer ranges and varying phase resistances.

Normalized R5 model (../grid-envelopes/UNEQUAL.md, resistance_boxes.py):
  z = u + D h + 1 1^T h,  h_j = t_j / conj(z_j),  w = u^T z = u^T D h,  N = s |w| / 3,
with |t_j| <= q = 0.0141, d_j in [0.95, 1.05], s = 230 V, r0 = 0.4 ohm, limit = 1 V.

Because |w|^2 is convex in each t_j and each d_j, and uniform power corners never win at any
fixed d in [0.95, 1.05]^3, the six mixed power corners at the eight resistance vertices (up to
48 pairs) decide every box.

This checker compares five provably equivalent exact methods, all using ten binary64 Picard
steps followed by an exact rational contraction check (with 14-step rational fallback when an
enclosure straddles the limit):

  all64    every distinct (power corner, resistance vertex) pair (up to 64 per box);
  mixed48  the six mixed power corners at all eight resistance vertices (up to 48 per box);
  lin48    mixed48 pruned by the vertex-level exact rational linear bound E(t, d);
  pruned   two-stage exact pruning before enclosing:
             1) drop whole mixed power corners using a box-level linear bound over B_d;
             2) on each surviving power corner, fix d_j to dhi_j (or dlo_j) wherever the exact
                rational bound proves d|w|^2/dd_j > 0 (or < 0) on all of B_d, and fix d_j when
                t_j = 0; repeat until convergence;
             3) prune remaining (t, d) vertices by their vertex-level linear bound E(t, d).
  verdict  status and proved violating vertex (t, d) only, using the same two-stage pruner and
           stopping at the first proved violation.

Workloads at 230 V, r0 = 0.4 ohm, neutral r0 (rho = 1), limit 1 V (seed 20261215):
  random   300 boxes, integer power endpoints uniform in [-1864, 1864] W per phase and
           resistance multipliers uniform multiples of 0.001 in [0.95, 1.05] per phase;
  near     the shapes able to reach 1 V rescaled so the resistance-box maximum lies within
           1% of 1 V, power endpoints rounded to whole milliwatts.

Run from the repository root: python3 projects/grid-computation/resistance_box_check.py [--repeat N]
"""
import argparse
import random
import statistics
from fractions import Fraction as F
from itertools import product
from time import perf_counter_ns as now

import numpy as np

from benchmark import ref

S = F(230)
R0 = F("0.4")
LIMIT = F(1)
Q = ref.Q                          # 0.0141
D_RAD = ref.D                      # 0.07
M = F(1) - D_RAD                   # 0.93
M2 = M * M
M3 = M2 * M
DMIN, DMAX = F("0.95"), F("1.05")
ALPHA_R5 = (DMAX + 3) * Q / M2     # 4.05 * q / 0.93^2 < 0.0661
P_CONST = F(1) / (F(1) - ALPHA_R5) # ||dz/dd_j||_inf <= P_CONST * |h_j|
U = ref.U
U2 = (ref.Phasor(F(1), F(0)), ref.Phasor(F(0), F(1)), ref.Phasor(F(-1), F(-1)))
STATUS = ("VIOLATION", "CERTIFIED", "UNRESOLVED")


def check_proof_constants():
    """Verify every scalar inequality used by the R5 existence, corner, and pruning proofs."""
    col = DMAX + 3
    h1 = F(1) / (M * (F(1) - ALPHA_R5))
    z1 = (F(1) + DMAX) * h1
    w1_t = DMIN / (F(1) + D_RAD) - DMAX * ALPHA_R5 * h1
    w2_t = DMAX * (2 * z1 / M2 + 6 * Q * z1 ** 2 / M3) / (F(1) - ALPHA_R5)
    c = 3 * DMAX * Q / M
    R_const = (2 * P_CONST / M + 2 * ALPHA_R5 * P_CONST ** 2 / M) / (F(1) - ALPHA_R5)
    W1_d = F(1) - c * P_CONST / M
    W2_d = 2 * P_CONST / M + c * (2 * P_CONST ** 2 / M2 + R_const / M)
    checks = (
        col * Q / M < D_RAD,
        col * Q * F(240, 200) < D_RAD,
        ALPHA_R5 < F("0.067"),
        F(220) * M > F(200),
        F(240) * (F(1) + D_RAD) < F(260),
        w1_t > 0,
        w1_t ** 2 > c * w2_t,
        DMAX * ALPHA_R5 * (F(1) + h1) < DMIN / 2,
        W1_d > 0,
        W1_d ** 2 > c * W2_d,
    )
    if not all(checks):
        raise ArithmeticError("R5 resistance-box proof constants failed")


def check_box_inputs(plo, phi, dlo, dhi):
    for j in range(3):
        if plo[j] > phi[j]:
            raise ValueError("Invalid power range ordering")
        if max(abs(plo[j]), abs(phi[j])) * R0 > Q * S * S:
            raise ValueError("Power range outside R5 proof domain")
        if not (DMIN <= dlo[j] <= dhi[j] <= DMAX):
            raise ValueError("Resistance range outside [0.95, 1.05]")


def image_r5(z, t, d):
    h = tuple(v * (p / v.norm2()) for p, v in zip(t, z))
    common = sum(h, ref.ZERO)
    return tuple(a + i * dj + common for a, i, dj in zip(U, h, d))


def proposal_r5(t, d, steps=10):
    """Untrusted binary64 Picard iterate in the (1, omega) basis."""
    a, b, c = map(float, t)
    d0, d1, d2 = map(float, d)
    x, y, z, w, u, v = 1.0, 0.0, -1.0, -1.0, 0.0, 1.0
    for _ in range(steps):
        i = a / (x * x - x * y + y * y)
        j = b / (z * z - z * w + w * w)
        h = c / (u * u - u * v + v * v)
        p, q, r, s, m, n = i * x, i * y, j * z, j * w, h * u, h * v
        ca, cb = p + r + m, q + s + n
        x, y = 1.0 + d0 * p + ca, d0 * q + cb
        z, w = -1.0 + d1 * r + ca, -1.0 + d1 * s + cb
        u, v = d2 * m + ca, 1.0 + d2 * n + cb
    return tuple(ref.Phasor(F(re), F(co)) for re, co in ((x, y), (z, w), (u, v)))


def bound_candidate_r5(z, t, d):
    if any((v - u).norm2() > D_RAD ** 2 for v, u in zip(z, U)):
        raise ArithmeticError("Candidate outside certified polydisc")
    residual2 = max((v - c).norm2() for v, c in zip(image_r5(z, t, d), z))
    err = ref.sqrt_bounds(residual2)[1] / (F(1) - ALPHA_R5)
    seq = sum((a * v for a, v in zip(U, z)), ref.ZERO)
    lo, hi = ref.sqrt_bounds(seq.norm2())
    return max(F(0), S * lo / 3 - S * err), S * hi / 3 + S * err


def enclosure_r5(t, d):
    z = U
    for _ in range(14):
        z = tuple(v.rounded() for v in image_r5(z, t, d))
    return bound_candidate_r5(z, t, d)


def enclose(point, d, stats):
    t = tuple(p * R0 / S ** 2 for p in point)
    stats["solved"] += 1
    lo, hi = bound_candidate_r5(proposal_r5(t, d, 10), t, d)
    if lo <= LIMIT < hi:
        stats["retries"] += 1
        lo, hi = enclosure_r5(t, d)
    return lo, hi


def power_corners(plo, phi, mixed_only):
    pts = []
    for c in product((0, 1), repeat=3):
        if mixed_only and sum(c) in (0, 3):
            continue
        p = tuple(phi[j] if c[j] else plo[j] for j in range(3))
        if p not in pts:
            pts.append(p)
    return pts


def resistance_vertices(dlo, dhi):
    verts = []
    for c in product((0, 1), repeat=3):
        v = tuple(dhi[j] if c[j] else dlo[j] for j in range(3))
        if v not in verts:
            verts.append(v)
    return verts


def linear_r5(t, d):
    """Exact rational linear enclosure for N(t, d) in volts."""
    w0 = sum((u * (dj * tj) for u, dj, tj in zip(U2, d, t)), ref.ZERO)
    at = [abs(x) for x in t]
    sat = sum(at)
    e = sum(dj * aj * (dj * aj + sat) for dj, aj in zip(d, at)) / M2
    lo, hi = ref.sqrt_bounds(w0.norm2())
    return S * max(F(0), lo - e) / 3, S * (hi + e) / 3


def power_box_bound(t, dlo, dhi):
    """Exact rational enclosure of max_{d in [dlo, dhi]} N(t, d) using one midpoint evaluation.

    Lower bound holds at d = dmid (an interior/boundary point of [dlo, dhi]).
    Upper bound uses |w0(t, d) - w0(t, dmid)| <= sum delta_k |t_k| and E(t, d) <= E(t, dhi).
    """
    dmid = tuple((a + b) / 2 for a, b in zip(dlo, dhi))
    delta = tuple((b - a) / 2 for a, b in zip(dlo, dhi))
    w0 = sum((u * (dj * tj) for u, dj, tj in zip(U2, dmid, t)), ref.ZERO)
    lo0, hi0 = ref.sqrt_bounds(w0.norm2())
    at = [abs(x) for x in t]
    sat = sum(at)
    e_mid = sum(dj * aj * (dj * aj + sat) for dj, aj in zip(dmid, at)) / M2
    e_hi = sum(dj * aj * (dj * aj + sat) for dj, aj in zip(dhi, at)) / M2
    slack = sum(dk * ak for dk, ak in zip(delta, at))
    return S * max(F(0), lo0 - e_mid) / 3, S * (hi0 + slack + e_hi) / 3


def fix_resistance_box(t, dlo, dhi):
    """Exact rational derivative-sign fixing on [dlo, dhi] at fixed power corner t.

    Fixes d_j = dhi_j when d|w|^2/dd_j > 0 on the entire remaining box, d_j = dlo_j when < 0,
    and d_j = dhi_j when t_j = 0 (no dependence on d_j). Repeats while any coordinate fixes.
    Returns the surviving resistance vertices.
    """
    lo = list(dlo)
    hi = list(dhi)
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
        w0 = sum((u * (dj * tj) for u, dj, tj in zip(U2, dmid, t)), ref.ZERO)
        _, hi0 = ref.sqrt_bounds(w0.norm2())
        w0_max = hi0 + sum(delta[k] * at[k] for k in range(3))
        e_hi = sum(hi[k] * at[k] * (hi[k] * at[k] + sat) for k in range(3)) / M2
        w_max = w0_max + e_hi
        gamma = P_CONST * sum(hi[k] * at[k] for k in range(3)) / M3
        for j in range(3):
            if lo[j] == hi[j]:
                continue
            tj = t[j]
            Lmin = lo[j] * tj * tj
            Lmax = hi[j] * tj * tj
            for k in range(3):
                if k == j:
                    continue
                prod = tj * t[k]
                if prod > 0:
                    Lmin -= hi[k] * prod / 2
                    Lmax -= lo[k] * prod / 2
                else:
                    Lmin -= lo[k] * prod / 2
                    Lmax -= hi[k] * prod / 2
            eta_j = (hi[j] * at[j] + sat) / M2
            err_j = at[j] * (e_hi + w_max * (eta_j + gamma))
            if Lmin > err_j:
                lo[j] = hi[j]
                changed = True
            elif Lmax < -err_j:
                hi[j] = lo[j]
                changed = True
    return resistance_vertices(tuple(lo), tuple(hi))


def summarize(rows):
    lower, _, witness = max(rows, key=lambda x: x[0])
    upper = max(x[1] for x in rows)
    status = STATUS[0] if lower > LIMIT else STATUS[1] if upper <= LIMIT else STATUS[2]
    return status, lower, upper, witness


def check(box, method, stats):
    plo, phi, dlo, dhi = box
    if method in ("all64", "mixed48"):
        pts = power_corners(plo, phi, method == "mixed48")
        ds = resistance_vertices(dlo, dhi)
        return summarize([enclose(p, d, stats) + ((p, d),) for p in pts for d in ds])

    pts = power_corners(plo, phi, True)
    ts = [tuple(x * R0 / S ** 2 for x in p) for p in pts]

    if method == "lin48":
        ds = resistance_vertices(dlo, dhi)
        cands = []
        for p, t in zip(pts, ts):
            for d in ds:
                a, b = linear_r5(t, d)
                cands.append((a, b, p, d))
        floor = max(a for a, _, _, _ in cands)
        return summarize([enclose(p, d, stats) + ((p, d),) for _, b, p, d in cands if b >= floor])

    # Stage 1: box-level pruning across the 6 mixed power corners.
    pbounds = [power_box_bound(t, dlo, dhi) for t in ts]

    if method == "pruned":
        pfloor = max(a for a, _ in pbounds)
        cands = []
        for p, t, (_, pb_hi) in zip(pts, ts, pbounds):
            if pb_hi < pfloor:
                continue
            for d in fix_resistance_box(t, dlo, dhi):
                a, b = linear_r5(t, d)
                cands.append((a, b, p, d))
        floor = max(a for a, _, _, _ in cands)
        return summarize([enclose(p, d, stats) + ((p, d),) for _, b, p, d in cands if b >= floor])

    # method == "verdict"
    if all(pb_hi <= LIMIT for _, pb_hi in pbounds):
        return STATUS[1], None, None, None
    cands = []
    for p, t, (_, pb_hi) in zip(pts, ts, pbounds):
        if pb_hi <= LIMIT:
            continue
        for d in fix_resistance_box(t, dlo, dhi):
            a, b = linear_r5(t, d)
            if a > LIMIT:
                return STATUS[0], None, None, (p, d)
            if b > LIMIT:
                cands.append((b, p, d))
    if not cands:
        return STATUS[1], None, None, None
    unresolved = False
    for _, p, d in sorted(cands, key=lambda x: -x[0]):
        lo, hi = enclose(p, d, stats)
        if lo > LIMIT:
            return STATUS[0], None, None, (p, d)
        unresolved |= hi > LIMIT
    return (STATUS[2] if unresolved else STATUS[1]), None, None, None


def float_max(plo, phi, dlo, dhi, scale):
    """Largest vertex imbalance in volts, binary64, for constructing near-limit boxes."""
    om = np.exp(2j * np.pi / 3)
    u = np.array([1.0, om ** 2, om])
    sel = np.array(list(product((0, 1), repeat=3)), bool)
    t = np.where(sel, np.array(phi, float), np.array(plo, float)) * scale * 0.4 / 230.0 ** 2
    d = np.where(sel, np.array(dhi, float), np.array(dlo, float))
    t4 = t[:, None, :]
    d4 = d[None, :, :]
    z = np.broadcast_to(u, (8, 8, 3)).astype(complex).copy()
    for _ in range(60):
        h = t4 / np.conj(z)
        z = u + d4 * h + h.sum(axis=-1, keepdims=True)
    return float(np.max(230.0 * np.abs((u * z).sum(axis=-1)) / 3.0))


def workloads():
    rng = random.Random(20261215)
    boxes = []
    for _ in range(300):
        pp = [sorted((rng.randint(-1864, 1864), rng.randint(-1864, 1864))) for _ in range(3)]
        dp = [sorted((rng.randint(950, 1050), rng.randint(950, 1050))) for _ in range(3)]
        boxes.append((
            tuple(F(a) for a, _ in pp),
            tuple(F(b) for _, b in pp),
            tuple(F(a, 1000) for a, _ in dp),
            tuple(F(b, 1000) for _, b in dp),
        ))
    near = []
    for plo, phi, dlo, dhi in boxes:
        if float_max(plo, phi, dlo, dhi, 1.0) < 1.01:
            continue
        a, b = 0.0, 1.0
        for _ in range(45):
            mid = (a + b) / 2
            a, b = (mid, b) if float_max(plo, phi, dlo, dhi, mid) < 1.0 else (a, mid)
        g = (a + b) / 2 * (1.0 + rng.uniform(-0.01, 0.01))
        near.append((
            tuple(F(round(float(x) * g * 1000), 1000) for x in plo),
            tuple(F(round(float(x) * g * 1000), 1000) for x in phi),
            dlo,
            dhi,
        ))
    return {"random": boxes, "near": near}


def sanity_checks():
    """Verify R5 reference brackets and degenerate boxes across all five methods."""
    methods = ("all64", "mixed48", "lin48", "pruned", "verdict")
    cases = [
        ("R5 +-850 W indep", (F(-850),) * 3, (F(850),) * 3, (DMIN,) * 3, (DMAX,) * 3, "VIOLATION"),
        ("R5 +-816.07323 W", (F("-816.07323"),) * 3, (F("816.07323"),) * 3, (DMIN,) * 3, (DMAX,) * 3, "CERTIFIED"),
        ("R5 +-816.07324 W", (F("-816.07324"),) * 3, (F("816.07324"),) * 3, (DMIN,) * 3, (DMAX,) * 3, "VIOLATION"),
        ("zero-point", (F(0),) * 3, (F(0),) * 3, (DMIN,) * 3, (DMAX,) * 3, "CERTIFIED"),
        ("1D-seg-fixed-d", (F(500), F(-500), F(-1000)), (F(500), F(-500), F(1000)), (F(1),) * 3, (F(1),) * 3, "CERTIFIED"),
        ("exact-1770-eq", (F(0),) * 3, (F(1770),) * 3, (F(1),) * 3, (F(1),) * 3, "UNRESOLVED"),
    ]
    for label, plo, phi, dlo, dhi, exp in cases:
        check_box_inputs(plo, phi, dlo, dhi)
        outs = {}
        for m in methods:
            st = dict(solved=0, retries=0)
            outs[m] = (check((plo, phi, dlo, dhi), m, st), st)
        for m in methods:
            if outs[m][0][0] != exp:
                raise ArithmeticError(f"{label} {m}: got {outs[m][0][0]}, expected {exp}")
        for m in ("mixed48", "lin48", "pruned"):
            x, y = outs[m][0], outs["all64"][0]
            if ref.decimal(x[1]) != ref.decimal(y[1]) or ref.decimal(x[2], up=True) != ref.decimal(y[2], up=True):
                raise ArithmeticError(f"{label} {m}: 10-place bounds differ from all64")
        print(f"sanity {label:18s}: {exp:10s} [{ref.decimal(outs['pruned'][0][1])}, {ref.decimal(outs['pruned'][0][2], up=True)}] V"
              f" | solved all64={outs['all64'][1]['solved']:2d} lin48={outs['lin48'][1]['solved']:2d}"
              f" pruned={outs['pruned'][1]['solved']:2d} verdict={outs['verdict'][1]['solved']:2d}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repeat", type=int, default=5, help="timed passes per method, in rotating order")
    a = ap.parse_args()
    check_proof_constants()
    sanity_checks()
    methods = ("all64", "mixed48", "lin48", "pruned", "verdict")
    for name, boxes in workloads().items():
        for b in boxes:
            check_box_inputs(*b)
        results, stats, times = {}, {}, {m: [] for m in methods}
        for rep in range(a.repeat):
            order = methods[rep % len(methods):] + methods[:rep % len(methods)]
            for m in order:
                st = dict(solved=0, retries=0)
                start = now()
                out = [check(b, m, st) for b in boxes]
                times[m].append((now() - start) / 1e6)
                if rep == 0:
                    results[m], stats[m] = out, st
                elif out != results[m]:
                    raise ArithmeticError(f"{m}: results changed between passes")
        verdicts = [r[0] for r in results["all64"]]
        for m in methods[1:]:
            if [r[0] for r in results[m]] != verdicts:
                raise ArithmeticError(f"{m}: verdicts differ from all64")
        for m in ("mixed48", "lin48", "pruned"):
            same = all(ref.decimal(x[1]) == ref.decimal(y[1]) and ref.decimal(x[2], up=True) == ref.decimal(y[2], up=True)
                       for x, y in zip(results[m], results["all64"]))
            if not same:
                raise ArithmeticError(f"{m}: ten-place bounds differ from all64")
        for r in results["verdict"]:
            if r[0] == STATUS[0]:
                p, d = r[3]
                t = tuple(x * R0 / S ** 2 for x in p)
                if max(linear_r5(t, d)[0], enclosure_r5(t, d)[0]) <= LIMIT:
                    raise ArithmeticError("verdict witness not proved")
        counts = {s: verdicts.count(s) for s in STATUS}
        print(f"\n{name}: {len(boxes)} boxes, {counts['VIOLATION']} violations, {counts['CERTIFIED']} certified, "
              f"{counts['UNRESOLVED']} unresolved; all five methods match verdicts, and mixed48/lin48/pruned match all64 to ten places")
        base64 = statistics.median(times["all64"])
        base48 = statistics.median(times["mixed48"])
        for m in methods:
            med = statistics.median(times[m])
            print(f"  {m:8s} vertices enclosed {stats[m]['solved']:5d} ({stats[m]['solved'] / len(boxes):5.2f} per box), "
                  f"retries {stats[m]['retries']:3d}, median {med:9.1f} ms over {a.repeat} passes, "
                  f"{base64 / med:5.2f}x vs all64 ({base48 / med:5.2f}x vs mixed48)")


if __name__ == "__main__":
    main()
