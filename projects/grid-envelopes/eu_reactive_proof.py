"""R15 interval proof: one reactive-endpoint phase pattern decides each band (EUROPEAN.md, R15).

Each customer j chooses real power p_j = c_j f_j with f_j in [0, lam/M] and a ratio
q_j = Q_j/P_j in [q_lo, q_hi]: [0, tan] (0.95 lagging to unity) or [-tan, tan]
(0.95 lagging to 0.95 leading), with tan = sqrt(39)/19. eu_box.py's arithmetic and
contraction argument are reused (EU_PROOF.md 1-2). What changes:

1. Coefficients. The ratio interval sits only in the coupling matrix A (columns of
   customers whose ratio is free). Direct terms of the sensitivity recursion stay
   thin: -K0 (1 - i q) C_j at q = q_lo and q = q_hi for d/dp_j, and i K0 C_j for
   d/dQ_j. At a fixed input the p_j-sensitivity is affine in q_j, so the hull of the
   two endpoint enclosures bounds it for any q_j between them.
2. Paths. From a candidate vertex move each customer's ratio first, then its power.
   A ratio move changes nothing while the customer is off and costs at most
   c_j (q_hi - q_lo) times the adverse part of d/dQ_j while it is on.
3. Faces. A row that fails with the whole-box allowance is re-examined alone. Any
   coordinate whose derivative has a definite sign over the current face is moved
   to its favourable endpoint, which cannot hurt the row; the derivatives are then
   re-enclosed on the smaller face, and so on. The remaining allowance is computed
   on the final face.
4. Brackets. For a row that fails at U, the same reduction over the union of the
   faces for all multipliers in [L, U] must fix every coordinate at one phase
   pattern, and that pattern's active derivatives must keep their sign up to M.

Run from the repository root (takes a few minutes):
    python3 projects/grid-envelopes/eu_reactive_proof.py European_LV_Test_Feeder_v2.zip
"""
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eu_box as b  # noqa: E402
from eu_box import (S, EPS, MAX, ZERO, coefficient, derivatives, enclosure, label,  # noqa: E402
                    loads, neg, network, norm_bound, outer, require, scale, source, supplies, up)

TAN = (F("0.3286840"), F("0.3286842"))     # encloses sqrt(39)/19, as eu_case.SLOPES


def tables(edges, customers, cap, slope_sets):
    """Coefficient enclosures for each slope set, cached by common bus as in eu_box.build."""
    supply = supplies()
    buses, phases, profiles = zip(*customers.values())
    ph = np.array(phases)
    ports = 3*(np.array(buses)-1) + ph
    downstream = np.zeros((907, 55), dtype=bool)
    downstream[buses, np.arange(55)] = True
    for j in reversed(edges):
        downstream[edges[j][0]] |= downstream[j]
    common = np.ones((907, 55), dtype=int)
    paths = {1: (ZERO, ZERO)}
    table = np.zeros((907, 3, len(slope_sets), 2, 2), dtype=np.int64)
    for j in range(1, 907):
        parent, pos, mutual = edges.get(j, (1, ZERO, ZERO))
        common[j] = np.where(downstream[j], j, common[parent])
        p, m = paths[parent]
        p = tuple(u+v for u, v in zip(p, pos))
        m = tuple(u+v for u, v in zip(m, mutual))
        paths[j] = p, m
        for delta in range(3):
            z = tuple(u+v for u, v in zip(p, m)) if delta == 0 else m
            for s, slopes in enumerate(slope_sets):
                table[j, delta, s] = coefficient(z, delta, slopes, supply)
    delta = (np.arange(906*3)[:, None] - ph) % 3
    raw = table[np.repeat(common[1:], 3, axis=0), delta]
    ks = [tuple((raw[:, :, s, i, 0], raw[:, :, s, i, 1]) for i in range(2))
          for s in range(len(slope_sets))]
    caps = np.array([(outer(S*cap*r[566]*(1-EPS))[0], outer(S*cap*r[566]*(1+EPS))[1])
                     for r in profiles], dtype=np.int64)
    return ks, caps, ports, ph


def prepare(edges, customers, cap, lead):
    lo_set = (-TAN[1], -TAN[0]) if lead else (F(0),)
    free_set = (-TAN[1], TAN[1]) if lead else (F(0), TAN[1])
    (k0, kint, klo, khi), caps, ports, ph = tables(edges, customers, cap,
                                                   [(F(0),), free_set, lo_set, TAN])
    kc = (caps[:, 0], caps[:, 1])
    aint, alo, ahi = (scale(k, kc) for k in (kint, klo, khi))
    require(max(b.bound(t) for k in (k0, kint, klo, khi, aint) for t in k) < S, "coefficient overflow")
    # Every column of a face matrix lies inside aint, so these bounds cover all faces.
    row = int(norm_bound(aint).sum(axis=1).max())
    kmax = max(int(norm_bound(k).max()) for k in (k0, kint, klo, khi))
    require(row <= S//5 and kmax <= 6*S//1000, "contraction bounds")
    d = dict(cap=cap, lead=lead, caps=caps, ports=ports, ph=ph, k0=k0, kq=(k0[1], neg(k0[0])),
             klo=klo, khi=khi, alo=alo, ahi=ahi, aint=aint,
             span=outer(S*(2*TAN[1] if lead else TAN[1]))[1])
    free = (np.zeros(55, dtype=np.int64), np.full(55, S, dtype=np.int64))
    d["glo"], d["ghi"], d["gq"] = (derivatives(k, aint, ports, free, slice(None))[0]
                                   for k in (klo, khi, d["kq"]))
    print(f"cap {cap}, ratio {'-tan' if lead else '0'} to tan: row sum <= {row/S}, |K| <= {kmax/S}")
    return d


def matrix(d, qstate):
    """Coupling matrix with each customer's ratio at q_hi (1), q_lo (-1) or free (0)."""
    return tuple(tuple(np.where(qstate[None, :] == 1, d["ahi"][p][e],
                                np.where(qstate[None, :] == -1, d["alo"][p][e], d["aint"][p][e]))
                       for e in range(2)) for p in range(2))


def oriented(h, j, sgn):
    lo, hi = h[0][..., j], h[1][..., j]
    return (lo, hi) if sgn > 0 else (-hi, -lo)


def fbound(hlo, hhi, j, q, sgn):
    if q == 1:
        return oriented(hhi, j, sgn)
    if q == -1:
        return oriented(hlo, j, sgn)
    a, c = oriented(hlo, j, sgn), oriented(hhi, j, sgn)
    return min(a[0], c[0]), max(a[1], c[1])


def allowance(d, sgn, qstate, fstate, hlo, hhi, hq):
    """Candidate vertex for the free coordinates and the squared-voltage allowance (S^2)."""
    on, hi = fstate == 1, qstate == 1
    deficit = np.zeros(55, dtype=object)
    for j in range(55):
        if qstate[j] == 0:
            lo_, hi_ = oriented(hq, j, sgn)
            hi[j] = lo_ + hi_ > 0
        if fstate[j] == 0:
            lo_, hi_ = fbound(hlo, hhi, j, qstate[j], sgn)
            on[j] = lo_ + hi_ > 0
            deficit[j] += max(0, -lo_) if on[j] else max(0, hi_)
        if qstate[j] == 0 and on[j]:          # an off customer's ratio moves for free
            lo_, hi_ = oriented(hq, j, sgn)
            deficit[j] += up(int(max(0, -lo_) if hi[j] else max(0, hi_)) * d["span"])
    e = up(int(sum(int(x)*int(c) for x, c in zip(deficit, d["caps"][:, 1]))))
    require(e < S, "allowance overflow")
    return on, hi, up(441*e, 200)*S


def vertex(d, multiple, on, hi):
    m = outer(F(multiple)*S/d["cap"])
    require(0 <= m[0] <= m[1] <= S, "outside proof")
    return enclosure(matrix(d, np.where(hi, 1, -1)), d["ports"], tuple(v*on for v in m))


def bound_row(d, i, side, multiple, limit, on, hi, e, cache=None):
    key = (on.tobytes(), hi.tobytes())
    if cache is None or key not in cache:
        value = vertex(d, multiple, on, hi)
        if cache is not None:
            cache[key] = value
    lo, hi_ = cache[key] if cache is not None else value
    if side == "low":
        x = int(lo[i])
        return (isqrt(x*x - e) if x*x > e else 0) >= limit, int(hi_[i]) < limit
    return isqrt(int(hi_[i])**2 + e) + 1 <= limit, int(lo[i]) > limit


def reduce(d, i, side, top, bottom=None, rounds=10):
    """Fix every coordinate of row i whose derivative sign is definite on the current face."""
    sgn = -1 if side == "low" else 1
    qstate = np.zeros(55, dtype=int)
    fstate = np.zeros(55, dtype=int)
    bottom = top[0] if bottom is None else bottom
    for k in range(rounds + 1):
        fr = (np.where(fstate == 1, bottom, 0).astype(np.int64),
              np.where(fstate == -1, 0, top[1]).astype(np.int64))
        a = matrix(d, qstate)
        hlo, hhi, hq = (tuple(x[0] for x in derivatives(kd, a, d["ports"], fr, [i])[0])
                        for kd in (d["klo"], d["khi"], d["kq"]))
        if k == rounds:
            break
        changed = False
        for j in range(55):
            if qstate[j] == 0 and fstate[j] != -1:
                lo_, hi_ = oriented(hq, j, sgn)
                if lo_ > 0 or hi_ < 0:
                    qstate[j], changed = (1 if lo_ > 0 else -1), True
        for j in range(55):
            if fstate[j] == 0:
                lo_, hi_ = fbound(hlo, hhi, j, qstate[j], sgn)
                if lo_ > 0 or hi_ < 0:
                    fstate[j], changed = (1 if lo_ > 0 else -1), True
        if not changed:
            break
    return qstate, fstate, hlo, hhi, hq


def check(d, multiple, floor):
    """All rows pass, except the returned rows, which fail at a definite vertex."""
    sgn_of = {"low": -1, "up": 1}
    m = outer(F(multiple)*S/d["cap"])
    same = np.arange(2718)[:, None] % 3 == d["ph"]
    cache, retry = {}, []
    for i in range(2718):
        for side, limit in (("low", floor), ("up", MAX)):
            sgn = sgn_of[side]
            # Whole-box bounds: own phase on for the minimum, the other two for the
            # maximum, with each active phase's ratio set by its summed midpoint sign.
            on = same[i] if side == "low" else ~same[i]
            q = np.zeros(55, dtype=int)
            for p in range(3):
                sel = (d["ph"] == p) & on
                if sel.any():
                    s = sum(int(x) for x in (d["gq"][0][i, sel] + d["gq"][1][i, sel])) * sgn
                    q[sel] = 1 if s > 0 else -1
            hq, hlo, hhi = ((x[0][i], x[1][i]) for x in (d["gq"], d["glo"], d["ghi"]))
            # Global allowance about this phase-pattern vertex.
            deficit = 0
            for j in range(55):
                lo_, hi_ = fbound(hlo, hhi, j, 0, sgn)
                deficit_j = max(0, -lo_) if on[j] else max(0, hi_)
                if on[j]:
                    ql, qh = oriented(hq, j, sgn)
                    deficit_j += up(int(max(0, -ql) if q[j] == 1 else max(0, qh)) * d["span"])
                deficit += int(deficit_j) * int(d["caps"][j, 1])
            e = up(441*up(deficit), 200)*S
            ok, _ = bound_row(d, i, side, multiple, limit, on, q == 1, e, cache)
            if not ok:
                retry.append((i, side, limit))
    failing = []
    for i, side, limit in retry:
        qstate, fstate, hlo, hhi, hq = reduce(d, i, side, m)
        on, hi, e = allowance(d, sgn_of[side], qstate, fstate, hlo, hhi, hq)
        ok, witness = bound_row(d, i, side, multiple, limit, on, hi, e)
        require(ok or witness, f"unresolved row {label(i)} {side} at {multiple}")
        if not ok:
            failing.append((i, side))
    return retry, failing


def bracket(d, i, side, left, right, floor):
    """On the union of faces for [left, right], row i must reduce to one phase pattern."""
    top, bottom = outer(F(right)*S/d["cap"]), outer(F(left)*S/d["cap"])[0]
    qstate, fstate, hlo, hhi, _ = reduce(d, i, side, top, bottom)
    on = fstate == 1
    require(np.all(fstate != 0) and np.all(qstate[on] != 0), f"free coordinate at {label(i)}")
    pattern = []
    for p in range(3):
        sel = d["ph"] == p
        require(len(set(fstate[sel])) == 1 and len(set(qstate[sel & on])) <= 1, "not a phase pattern")
        low = "0.95 leading" if d["lead"] else "unity"
        pattern.append("off" if not on[sel].any() else ("0.95 lagging" if qstate[sel][0] == 1 else low))
    # Ray from right to M with the pattern's ratios: every active derivative keeps its sign.
    sgn = -1 if side == "low" else 1
    fr = (np.where(on, top[0], 0).astype(np.int64), np.where(on, S, 0).astype(np.int64))
    a = matrix(d, qstate)
    rlo, rhi = (tuple(x[0] for x in derivatives(kd, a, d["ports"], fr, [i])[0])
                for kd in (d["klo"], d["khi"]))
    # The ray adds power to active customers, which moves the row the wrong way.
    worst = min(fbound(rlo, rhi, j, qstate[j], sgn)[0] for j in np.flatnonzero(on))
    require(worst > 0, f"ray not monotone at {label(i)}")
    hi = qstate == 1
    values = [vertex(d, x, on, hi) for x in (left, right)]
    limit = floor if side == "low" else MAX
    lo_end = [(int(v[0][i]), int(v[1][i])) for v in values]
    if side == "low":
        require(lo_end[0][0] >= limit and lo_end[1][1] < limit, "pattern bracket")
    else:
        require(lo_end[0][1] <= limit and lo_end[1][0] > limit, "pattern bracket")
    return pattern, lo_end, worst


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 eu_reactive_proof.py European_LV_Test_Feeder_v2.zip")
    with source(Path(sys.argv[1])) as z:
        edges, customers = network(z), loads(z)
    for cap, lead, bands in ((F("2.00"), False, ((950000000, "1.5266", "1.5269"),
                                                  (900000000, "1.9560", "1.9561"))),
                             (F("1.60"), True, ((950000000, "1.5266", "1.5269"),
                                                (900000000, "1.5475", "1.5476")))):
        d = prepare(edges, customers, cap, lead)
        same = np.arange(2718)[:, None] % 3 == d["ph"]
        h = (np.minimum(d["glo"][0], d["ghi"][0]), np.maximum(d["glo"][1], d["ghi"][1]))
        mf = np.where(same, -h[1], h[0])
        print("  whole-box signs unresolved: power", np.count_nonzero(mf <= 0), "of", mf.size,
              "reactive", np.count_nonzero((d["gq"][0] <= 0) & (d["gq"][1] >= 0)))
        for floor, left, right in bands:
            print(f"  band {floor/S:.2f}-1.10")
            retry, failing = check(d, left, floor)
            require(not failing, "lower endpoint not certified")
            print(f"    {left}: every row passes ({len(retry)} rows needed a face)")
            retry, failing = check(d, right, floor)
            require(failing, "upper endpoint should fail")
            print(f"    {right}: every row passes except {[label(i) + ' ' + s for i, s in failing]} "
                  f"({len(retry)} rows needed a face)")
            for i, side in failing:
                pattern, ends, worst = bracket(d, i, side, left, right, floor)
                print(f"      {label(i)} {side}: decided on [{left}, {right}] by A {pattern[0]}, "
                      f"B {pattern[1]}, C {pattern[2]}; pattern value at {left} "
                      f"[{ends[0][0]/S:.9f}, {ends[0][1]/S:.9f}], at {right} "
                      f"[{ends[1][0]/S:.9f}, {ends[1][1]/S:.9f}]; ray to {cap} signed >= {worst/S:.2e}")
