"""Choose one source voltage for the whole IEEE day. See VOLTVAR_SOURCE.md."""

import argparse
import csv
import sys
import tempfile
import time
from itertools import pairwise
from math import isqrt
from pathlib import Path

import numpy as np
import voltvar_global as vg
from eu_case import require
from voltvar_day import PF_HI, Model, intervals
from voltvar_global import N, S, V, Z, rounded, support, up

SHIFT = 125556043478
PASS = 284846
TRIAL = 284847


def exact_use(sim, m):
    load, _, u, r, h = sim.params(m, TRIAL)
    take = u * (sim.ph == 0)
    if m == 568:
        ids = [18, 19, 24, 33]
        take[26] = 142483
    else:
        require(m == 620, "minute")
        ids = [10, 11, 23, 35, 36, 37]
        take[14] = 311323
    sel = np.array(ids) - 1
    take[sel] = u[sel]
    require(np.all((0 <= take) & (take <= u)), "generation")
    return load, take, take, r, h


def radius(B, params):
    # Under a compliant solution |z| >= .9 at every service.
    demand, _, actual, r, h = params
    upper = []
    for l, p in zip(demand.tolist(), actual.tolist()):
        a = abs(p - l) * S
        b = l * PF_HI + up(22 * r * S, 45)
        upper.append(up(10 * (isqrt(a * a + b * b) + 1), 9 * h))
    rows = []
    for row in B[:N].tolist():
        acc = 0
        for j in range(N):
            m = isqrt((abs(row[j]) + 1) ** 2 + (abs(row[j + N]) + 1) ** 2) + 1
            acc += m * upper[j]
        rows.append(up(acc, S))
    return np.array(rows, dtype=Z)


def narrow(rect):
    lo, hi = rect
    if (lo > hi).any():
        return False
    for j in range(N):
        require(S + int(lo[j]) > 0, "left half")
        b, d = int(lo[j + N]), int(hi[j + N])
        lo[j] = max(lo[j], isqrt(max(0, (9 * S // 10) ** 2 - max(-b, d) ** 2)) - S)
        h = vg.LIMIT**2 - max(0, b, -d) ** 2
        if h < 0:
            return False
        # A physical coordinate need not be on the integer enclosure grid.
        hi[j] = min(hi[j], isqrt(h) + 1 - S)
    return not np.any(lo > hi)


def with_source(sim, rect, params, a, b, obs=None):
    # Targets are pairs of real and imaginary row blocks of equal length.
    # x = z - 1. For offset d the equality is d e + Bj - x = 0.
    require(not (sim.shift or sim.tolerance), "source offset counted twice")
    costs = sim.B if obs is None else obs
    cloud, inv = sim.prep(rect, params)
    lam = rounded((costs / S) @ inv)
    pos = support(sim, cloud, costs, lam, variable=False)[0]
    neg = -support(sim, cloud, -costs, -lam, variable=False)[0]
    coeff = lam[:, :N].astype(object).sum(axis=1)
    coeff[: len(costs) // 2] += S
    lo = np.array([min(x * a, x * b) // S for x in coeff], dtype=Z)
    hi = np.array([up(max(x * a, x * b), S) for x in coeff], dtype=Z)
    return np.array([neg + lo, pos + hi])


def deny(sim, m, show=False):
    p = exact_use(sim, m)
    deny_range(sim, p, SHIFT, m == 568, f"minute {m}", show)


def deny_range(sim, p, split, lower, label, show=False, wire=None):
    require(np.array_equal(p[1], p[2]), "dispatch must be fixed")
    r = radius(sim.B, p)
    a, b = (-S // 10 - int(min(r)), split) if lower else (split, S // 10 + int(min(r)))
    require(a <= b, "invalid source split")
    require(S + a > max(r), "positive real")
    rect = np.array([np.r_[a - r, -r], np.r_[b + r, r]], dtype=Z)
    print(
        label,
        "radius",
        float(min(r)) * V / S,
        float(max(r)) * V / S,
        "shift range",
        a,
        b,
        flush=True,
    )
    todo = [(a, b, rect, 0)]
    count = images = depth = 0
    while todo:
        x, y, old, level = todo.pop()
        cur = old.copy()
        depth = max(depth, level)
        for it in range(28):
            if not narrow(cur):
                count += 1
                if show:
                    print("eliminated", x, y, it, flush=True)
                break
            new = vg.intersect(cur, with_source(sim, cur, p, x, y))
            images += 1
            if it >= 4 and (abs(new - cur)).max() <= max(50, (y - x) // 50000):
                cur = new
                break
            cur = new
        if narrow(cur):
            if wire is not None:
                obs = sim.A[[wire, wire + vg.ROWS]]
                bound = with_source(sim, cur, p, x, y, obs)
                images += 1
                if intervals(bound)[0, 0] > vg.LIMIT:
                    count += 1
                    if show:
                        print("overvoltage", x, y, wire, flush=True)
                    continue
            require(y > x + 1, "unable to disprove voltage compliance")
            mid = (x + y) // 2
            todo.extend([(x, mid, cur, level + 1), (mid, y, cur, level + 1)])
            if show:
                print("split", x, y, level, flush=True)
    print(f"PASS {label}, {count} source intervals excluded in {images} images, depth {depth}")


class Fixed(Model):
    shift = SHIFT

    def test(self, minute, detail=False):
        self.minute = minute
        return self.check(minute, PASS, detail=detail)

    def linked(self, rect, params, ref):
        # For each port also use its voltage difference from the split port.
        same = self.B - np.vstack([np.tile(self.B[k + ref], (N, 1)) for k in (0, N)])
        cuts = self.image(rect, params, same)
        return vg.intersect(rect, cuts + np.repeat(rect[:, [ref, ref + N]], N, axis=1))

    def group(self, rect, params, ranges, rows, ref, low, angle=None, detail=False):
        group = super().group
        if self.minute != 568 or ref != 34 or not low:
            return group(rect, params, ranges, rows, ref, low, angle, detail)
        # Select the half-plane using the same pattern as the exclusion proof.
        use = exact_use(self, self.minute)[2]
        use = np.minimum(use, params[2])
        point = self.point((params[0], use, use, self.rating, self.scale))
        angle = int(point[N + ref]) * S // (S + int(point[ref]))
        k = 42
        lo, hi = map(int, rect[:, k])
        cuts = [(x - V) * S // V - self.shift for x in (243, 246, 249)]
        require(lo < min(cuts) and max(cuts) < hi, "split range")
        count = 0
        for a, b in pairwise([lo] + cuts + [hi]):
            if detail:
                print("LOAD43 range", a, b, flush=True)
            slab = rect.copy()
            slab[:, k] = a, b
            for _ in range(3):
                slab = self.linked(slab, params, k)
                if np.any(slab[0] > slab[1]):
                    break
                slab = vg.intersect(slab, self.image(slab, params, self.B))
                if np.any(slab[0] > slab[1]):
                    break
            if np.all(slab[0] <= slab[1]):
                count += group(slab, params, ranges.copy(), rows, ref, low, angle, detail)
        return count


class Range(Model):
    # Enclose every source magnitude from 232.5 V through 234.5 V.
    shift = (7 * S + V) // (2 * V)
    tolerance = up(S, V) + 1

    def test(self, minute, detail=False):
        return self.check(minute, 250000, detail=detail)

    def group(self, rect, params, ranges, rows, ref, low, angle=None, detail=False):
        try:
            return super().group(rect, params, ranges.copy(), rows, ref, low, angle, detail)
        except (ValueError, RuntimeError) as exc:
            # An infeasible numerical subproblem alone proves nothing. Keep
            # the original root enclosure and retry both closed half ranges.
            if not str(exc).startswith(("No proposal from HiGHS", "unresolved group")):
                raise
        center, radius = self.shift, self.tolerance
        half = up(radius, 2)
        count = 0
        try:
            for self.shift in (center - half, center + half):
                self.tolerance = half
                slab = rect.copy()
                for _ in range(6):
                    slab = vg.intersect(slab, self.image(slab, params, self.B))
                    require(np.all(slab[0] <= slab[1]), "source subinterval")
                sub = vg.intersect(ranges, self.physical(self.image(slab, params, self.A)))
                require(np.all(sub[0] <= sub[1]), "source projections")
                count += super().group(slab, params, sub, rows, ref, low, angle, detail)
        finally:
            self.shift, self.tolerance = center, radius
        return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument(
        "--mode", choices=["critical", "exclusion", "day", "range"], default="critical"
    )
    parser.add_argument("--detail", action="store_true")
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int, default=1440)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as td:
        kernel = vg.compile_kernel(td)
        if args.mode in ("critical", "exclusion"):
            sim = Model(args.zip, kernel)
            for m in (568, 620):
                deny(sim, m, args.detail)
            if args.mode == "exclusion":
                return
        sim = (Range if args.mode == "range" else Fixed)(args.zip, kernel)
        require(1 <= args.start <= args.end <= 1440, "day range")
        todo = (568, 620) if args.mode == "critical" else range(args.start, args.end + 1)
        timer = time.monotonic()
        writer = csv.writer(sys.stdout, lineterminator="\n")
        for i, m in enumerate(todo, 1):
            v = sim.test(m, detail=args.detail)
            writer.writerow(v)
            sys.stdout.flush()
            if i % 25 == 0:
                print(
                    "verified through",
                    m,
                    "in",
                    round(time.monotonic() - timer, 1),
                    "s",
                    file=sys.stderr,
                    flush=True,
                )
        print(
            "PASS",
            len(todo),
            "minutes in",
            round(time.monotonic() - timer, 1),
            "s",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()
