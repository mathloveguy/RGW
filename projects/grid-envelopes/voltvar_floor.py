"""Maximize total net export limits with a 1,874.12 W floor. See VOLTVAR_ALLOCATION.md."""

import argparse
import tempfile
from pathlib import Path

import numpy as np
import voltvar_day as vd
import voltvar_global as vg
from eu_case import require
from voltvar_allocation import allocation, bound
from voltvar_global import ROWS, D, N, S, Z, polar, rounded, support

FLOOR = 187412
BONUS = 196
PIVOT = 17  # zero based LOAD18
PARTIAL = 18  # LOAD19
CONTROL = 34  # LOAD35, bus 639B


def group_ids(sim):
    # All phase A except the already rating-limited LOAD48, plus two C homes.
    mask = sim.ph == 0
    mask[47] = False
    mask[[17, 32]] = True
    ids = np.flatnonzero(mask)
    require(
        len(ids) == 22 and sim.ph[47] == 0 and sim.ph[17] == sim.ph[18] == sim.ph[32] == 2,
        "phase assignment",
    )
    return ids


class Floor(vd.Model):
    def group(self, rect, params, ranges, rows, ref, low, angle=None, detail=False):
        if ref != CONTROL or not low:
            return super().group(rect, params, ranges, rows, ref, low, angle, detail)
        load, a, b, r, h = params
        # Only an angle proposal. At the kink, the worst usage of LOAD19 is interior.
        p = vd.dispatch(self, b)
        p[PARTIAL] = 64503
        q = self.point((load, p, p, r, h))
        angle = int(q[N + ref]) * S // (S + int(q[ref]))

        def split(box, wire, keep):
            total = 0
            require(a[PARTIAL] == 0 and b[PARTIAL] >= 64700, "split coverage")
            for left, right in [(0, 64300), (64300, 64700), (64700, b[PARTIAL])]:
                if detail:
                    print("LOAD19", left, right, flush=True)
                start, end = a.copy(), b.copy()
                start[PARTIAL], end[PARTIAL] = left, right
                subset = load, start, end, r, h
                trial = box.copy()
                for _ in range(4):
                    trial = vg.intersect(trial, self.image(trial, subset, self.B))
                    if (trial[0] > trial[1]).any():
                        break
                else:
                    total += super(Floor, self).group(
                        trial, subset, wire.copy(), keep, ref, low, angle, detail
                    )
            return total

        return super().group(
            rect, params, ranges, rows, ref, low, angle, detail, rounds=7, subdivide=split
        )


def vertices(base, ids, left, right, extra):
    # With LOAD18 fixed at a slab endpoint, give the remaining watts to
    # one other member. Every power vector in this slice is a mixture.
    for k in (left, right):
        for i in ids:
            if i == PIVOT:
                continue
            p = base.copy()
            p[PIVOT] += k
            p[i] += extra - k
            yield p
            if k == extra:
                break


def exclude(sim, base, ids, left, right, extra, detail):
    minute = 568
    load, _, limit, r, h = sim.params(minute, vd.NET)
    uses = np.stack(list(vertices(base, ids, left, right, extra)))
    lo, hi = uses.min(axis=0), uses.max(axis=0)
    require(
        np.all((lo >= 0) & (hi <= limit)) and np.all((uses - base).sum(axis=1) == extra), "vertices"
    )
    params = load, lo, hi, r, h
    rect, _ = sim.branch(minute, params, vd.NET)
    bus = sim.ports[CONTROL]
    require(bus == 3 * (639 - 1) + 1, "port")
    cost = np.vstack([sim.B, -sim.B])
    zero = np.zeros((1, D), dtype=Z)
    for step in range(6):
        # To reach .90 pu with this imaginary part one must reach this chord.
        ran = np.zeros((2, 2 * ROWS), dtype=Z)
        ran[:, bus] = rect[:, CONTROL]
        ran[:, bus + ROWS] = rect[:, N + CONTROL]
        plane, d = vg.planes_for(sim.A, ran, [bus], 9 * S // 10)
        domain = polar(rect)
        inv = vg.approx_inverse(sim.B, vd.propose(domain, *params))
        # The same multipliers AND the same voltage box must be used at
        # every vertex for the affine interpolation argument.
        lam = rounded((cost / S) @ inv)
        ell = rounded((plane / S) @ inv)
        bounds = []
        scores = []
        for take in uses:
            local = vd.cloud_for(domain, load, take, take, r, h)
            scores.append(
                int(
                    support(
                        sim,
                        local,
                        zero,
                        ell,
                        planes=plane,
                        rhs=d,
                        gamma=np.array([S], dtype=Z),
                        variable=False,
                    )[0, 0]
                )
            )
            # Cross-check the critical chord score with Python integers and
            # untruncated coefficients, using the allocation proof's dual.
            dual = [[*map(int, ell[0]), S, 0]]
            exact = bound(sim.B, local, plane[0], d[0], zero, dual)[0]
            require(int(exact) <= scores[-1], "chord support discrepancy")
            bounds.append(support(sim, local, cost, lam, variable=False)[0])
        score = max(scores)
        if detail or score < 0:
            print(
                "LOAD18 extra cW",
                left,
                right,
                "vertices",
                len(uses),
                "round",
                step,
                "chord excess",
                score,
            )
        if score < 0:
            return
        b = np.max(bounds, axis=0)
        rect = vg.intersect(rect, np.stack([-b[D:], b[:D]]))
        require(np.all(rect[0] <= rect[1]), "simplex image")
    raise ValueError("unresolved extra access")


def upper_bound(sim, detail):
    ids = group_ids(sim)
    _, _, floor, r, _ = sim.params(568, FLOOR)
    base = vd.dispatch(sim, floor)
    base[PARTIAL] = 64502
    extra = BONUS + 1
    require(np.all(base <= floor) and np.all(base[ids] == floor[ids]), "mandatory dispatch")
    require(floor[47] == r and np.all(floor[ids] + extra <= r), "rating headroom")
    cut = 193
    require(0 < cut < extra, "coverage")
    for lo, hi in [(0, cut), (cut, extra)]:
        exclude(sim, base, ids, lo, hi, extra, detail)
    print("PASS aggregate additional access among 22 homes must be below", extra, "cW")


def lower_bound(sim, detail):
    ids = group_ids(sim)
    reduced = dict.fromkeys((ids + 1).tolist(), FLOOR)
    reduced[PIVOT + 1] += BONUS
    total = sum(reduced.values()) + (N - len(reduced)) * vd.NET
    require(total == 14023260, "written sum")
    for minute in vd.SPECIAL:
        loss, net = allocation(sim, minute, vd.NET, reduced, detail)
        if minute == 568:
            require((loss, net) == (2373257, 12121696), "usable sum")
    print("PASS written sum", total, "cW")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("--detail", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as td:
        sim = Floor(args.zip, vg.compile_kernel(td))
        upper_bound(sim, args.detail)
        lower_bound(sim, args.detail)


if __name__ == "__main__":
    main()
