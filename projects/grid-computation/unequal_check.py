"""Exact verdicts for R1 boxes with unequal customer ranges, with and without pruning.

Every method encloses a corner the way benchmark.py's ten-step method does: ten binary64
steps, a rational residual check, and the 14-step rational reference when the enclosure
straddles the limit. The methods differ only in which corners they enclose.

  all      every distinct corner, as verify.py does for a common interval;
  mixed    the six mixed corners (README: uniform corners are never needed);
  pruned   the mixed corners whose linear interval can reach the largest lower linear bound;
  verdict  no enclosure when the linear intervals decide, otherwise only the mixed corners
           whose linear interval contains the limit, stopping at the first violation.

The linear interval of a corner is s/3 * [|sum u_j^2 t_j| -+ (sum t_j^2 + rho (sum |t_j|)^2)
/ 0.93^2], computed in exact rationals with outward square roots. "all", "mixed" and
"pruned" report the largest enclosure bounds; "verdict" reports only the status and, for a
violation, a corner proved to exceed the limit.

Workloads at 230 V, 0.4 ohm, neutral ratio 1 and a 1 V limit (seed 20261214):
  random   500 boxes, endpoints uniform integers in [-1864, 1864] W per phase;
  near     the same box shapes scaled so the largest imbalance lies within 1% of 1 V,
           endpoints rounded to whole milliwatts.

Run from the repository root: python3 projects/grid-computation/unequal_check.py [--repeat N]
"""
import argparse
import random
import statistics
from fractions import Fraction as F
from itertools import product
from time import perf_counter_ns as now

import numpy as np

from benchmark import proposal, ref

S, R, RHO, LIMIT = F(230), F("0.4"), F(1), F(1)
U2 = (ref.Phasor(F(1), F(0)), ref.Phasor(F(0), F(1)), ref.Phasor(F(-1), F(-1)))   # u_j^2
M2 = F("0.93") ** 2
STATUS = ("VIOLATION", "CERTIFIED", "UNRESOLVED")


def enclose(point, stats):
    t = tuple(p * R / S ** 2 for p in point)
    stats["solved"] += 1
    lo, hi = ref.bound_candidate(proposal(t, RHO, 10), t, S, RHO)
    if lo <= LIMIT < hi:
        stats["retries"] += 1
        lo, hi = ref.enclosure(t, S, RHO)
    return lo, hi


def corners(low, high, mixed_only):
    pts = []
    for c in product((0, 1), repeat=3):
        if mixed_only and sum(c) in (0, 3):
            continue
        p = tuple(high[j] if c[j] else low[j] for j in range(3))
        if p not in pts:
            pts.append(p)
    return pts


def linear(point):
    t = [p * R / S ** 2 for p in point]
    w = sum((u * x for u, x in zip(U2, t)), ref.ZERO)
    e = (sum(x * x for x in t) + RHO * sum(abs(x) for x in t) ** 2) / M2
    lo, hi = ref.sqrt_bounds(w.norm2())
    return S * max(F(0), lo - e) / 3, S * (hi + e) / 3


def summarize(rows):
    lower, _, witness = max(rows, key=lambda x: x[0])
    upper = max(x[1] for x in rows)
    status = STATUS[0] if lower > LIMIT else STATUS[1] if upper <= LIMIT else STATUS[2]
    return status, lower, upper, witness


def check(box, method, stats):
    low, high = box
    if method in ("all", "mixed"):
        return summarize([enclose(p, stats) + (p,) for p in corners(low, high, method == "mixed")])
    pts = corners(low, high, True)
    lin = [linear(p) for p in pts]
    if method == "pruned":
        floor = max(a for a, _ in lin)
        return summarize([enclose(p, stats) + (p,) for p, (_, b) in zip(pts, lin) if b >= floor])
    hit = [p for p, (a, _) in zip(pts, lin) if a > LIMIT]
    if hit:
        return STATUS[0], None, None, hit[0]
    if all(b <= LIMIT for _, b in lin):
        return STATUS[1], None, None, None
    unresolved = False
    for p, _ in sorted(((p, b) for p, (_, b) in zip(pts, lin) if b > LIMIT), key=lambda x: -x[1]):
        lo, hi = enclose(p, stats)
        if lo > LIMIT:
            return STATUS[0], None, None, p
        unresolved |= hi > LIMIT
    return (STATUS[2] if unresolved else STATUS[1]), None, None, None


def float_max(low, high, scale):
    """Largest corner imbalance in volts, binary64, for choosing near-limit boxes."""
    om = np.exp(2j * np.pi / 3)
    u = np.array([1, om ** 2, om])
    sel = np.array(list(product((0, 1), repeat=3)), bool)
    t = np.where(sel, np.array(high, float), np.array(low, float)) * scale * 0.4 / 230 ** 2
    z = np.tile(u, (8, 1))
    for _ in range(60):
        h = t / np.conj(z)
        z = u + h + h.sum(axis=1, keepdims=True)
    return float(np.max(230 * np.abs((u * z).sum(axis=1)) / 3))


def workloads():
    rng = random.Random(20261214)
    boxes = []
    for _ in range(500):
        pairs = [sorted((rng.randint(-1864, 1864), rng.randint(-1864, 1864))) for _ in range(3)]
        boxes.append((tuple(F(a) for a, _ in pairs), tuple(F(b) for _, b in pairs)))
    near = []
    for low, high in boxes:
        a, b = 0.0, 1.0
        if float_max(low, high, 1.0) < 1.01:
            continue                      # cannot reach the limit inside the proof domain
        for _ in range(45):
            m = (a + b) / 2
            a, b = (m, b) if float_max(low, high, m) < 1 else (a, m)
        g = (a + b) / 2 * (1 + rng.uniform(-0.01, 0.01))
        near.append((tuple(F(round(float(x) * g * 1000), 1000) for x in low),
                     tuple(F(round(float(x) * g * 1000), 1000) for x in high)))
    return {"random": boxes, "near": near}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repeat", type=int, default=5, help="timed passes per method, in rotating order")
    a = ap.parse_args()
    ref.proof_constants()
    methods = ("all", "mixed", "pruned", "verdict")
    for name, boxes in workloads().items():
        for low, high in boxes:
            ref.check_inputs(min(low), max(high), S, R, RHO, LIMIT)
        results, stats, times = {}, {}, {m: [] for m in methods}
        for rep in range(a.repeat):
            for m in methods[rep % 4:] + methods[:rep % 4]:
                st = dict(solved=0, retries=0)
                start = now()
                out = [check(b, m, st) for b in boxes]
                times[m].append((now() - start) / 1e6)
                if rep == 0:
                    results[m], stats[m] = out, st
                elif out != results[m]:
                    raise ArithmeticError(f"{m}: results changed between passes")
        verdicts = [r[0] for r in results["all"]]
        for m in methods[1:]:
            if [r[0] for r in results[m]] != verdicts:
                raise ArithmeticError(f"{m}: verdicts differ from all corners")
        for m in ("mixed", "pruned"):
            same = all(ref.decimal(x[1]) == ref.decimal(y[1]) and ref.decimal(x[2], up=True) == ref.decimal(y[2], up=True)
                       for x, y in zip(results[m], results["all"]))
            if not same:
                raise ArithmeticError(f"{m}: ten-place bounds differ from all corners")
        for b, r in zip(boxes, results["verdict"]):
            if r[0] == STATUS[0] and not max(linear(r[3])[0], ref.enclosure(
                    tuple(p * R / S ** 2 for p in r[3]), S, RHO)[0]) > LIMIT:
                raise ArithmeticError("verdict witness not proved")
        counts = {s: verdicts.count(s) for s in STATUS}
        print(f"\n{name}: {len(boxes)} boxes, {counts['VIOLATION']} violations, {counts['CERTIFIED']} certified, "
              f"{counts['UNRESOLVED']} unresolved; every method gives the same verdicts, and mixed and pruned give "
              f"the same ten-place bounds as all corners")
        base = statistics.median(times["all"])
        for m in methods:
            med = statistics.median(times[m])
            print(f"  {m:8s} corners enclosed {stats[m]['solved']:5d} ({stats[m]['solved'] / len(boxes):.2f} per box), "
                  f"rational retries {stats[m]['retries']:3d}, median {med:9.1f} ms over {a.repeat} passes, "
                  f"{base / med:5.2f}x faster than all")


if __name__ == "__main__":
    main()
