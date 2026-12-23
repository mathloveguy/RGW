"""IEEE feeder with full Volt-VAR response only at positive generation."""

import argparse
import csv
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import voltvar_day as vd
import voltvar_global as vg
from eu_case import require
from voltvar_global import N, S, Z, polar
from voltvar_response import LOW_BUS
from voltvar_source import deny_range

LIMIT = 74807
OFF = (39, 43, 47)


class Cached(vg.Proposals):
    """A stale dual proposal is safe only with a fresh integer support check."""

    previous = None

    def secondary(self, p, rhs, cost, ids):
        try:
            result = super().secondary(p, rhs, cost, ids)
            self.previous = result
            return result
        except ValueError as exc:
            if not str(exc).startswith("No proposal from HiGHS"):
                raise
            require(
                self.previous is not None and self.previous[0].shape == cost.shape,
                "no valid proposal",
            )
            return self.previous


class Producing(vd.Model):
    wire_angles = True

    # For unassigned devices include both the inactive point and full response
    # on the entire active interval, with zero included for closure.
    def __init__(self, path, kernel):
        super().__init__(path, kernel)
        self.switch = np.zeros(N, dtype=Z)
        self.splits = 0

    def prep(self, rect, params):
        domain = polar(self.physical(rect))
        load, a, b, r, h = params
        require(np.all((self.switch == 1) | (a == 0)), "idle state requires zero output")
        active = vd.cloud_for(domain, *params)
        z = np.zeros(N, dtype=Z)
        x, m = active
        y, n = vd.cloud_for(domain, load, z, z, 0, h)
        out = np.zeros((N, x.shape[1] + y.shape[1], 5), dtype=Z)
        sizes = []
        for j in range(N):
            if self.switch[j] == 0:
                pts = np.unique(np.vstack((x[j, : m[j]], y[j, : n[j]])), axis=0)
            elif self.switch[j] == 1:
                pts = x[j, : m[j]]
            else:
                pts = y[j, : n[j]]
            out[j, : len(pts)] = pts
            sizes.append(len(pts))
        out[:, :, 0] -= self.shift
        rating = np.where(self.switch == 0, r / 2, np.where(self.switch == 1, r, 0))
        upper = np.where(self.switch == -1, 0, b)
        return (out, np.array(sizes, dtype=Z)), vg.approx_inverse(
            self.B, vd.propose(domain, load, a, upper, rating, h)
        )

    def slopes(self, domain, params):
        load, a, _, _, h = params
        l1, h1 = vd.derivatives(domain, *params)
        l0, h0 = vd.derivatives(domain, load, a, a, 0, h)
        return np.minimum(l0, l1), np.maximum(h0, h1)

    def branch(self, minute, params, ceiling):
        self.switch = np.zeros(N, dtype=Z)
        self.splits = 0
        self.tape = Cached()
        return self.root(params)

    def choice(self, params):
        p = params[2] * (self.ph != 1)
        p[np.array(OFF) - 1] = 0
        return p

    def group(self, rect, params, ranges, rows, ref, low, angle=None, detail=False, depth=0):
        if ref == 34 and low:
            p = self.choice(params)
            q = self.point((params[0], p, p, self.rating * (p > 0), self.scale))
            angle = int(q[N + ref]) * S // (S + int(q[ref]))

        def subdivide(box, wire, keep):
            total = 0
            order = OFF
            require(depth < len(order), "unresolved gains")
            i = order[depth] - 1
            if detail:
                print("split", i + 1, depth, len(keep), flush=True)
            self.splits += 1
            for state in (-1, 1):
                self.switch[i] = state
                trial = box.copy()
                for _ in range(3):
                    trial = vg.intersect(trial, self.image(trial, params, self.B))
                    if np.any(trial[0] > trial[1]):
                        break
                else:
                    total += self.group(
                        trial, params, wire.copy(), keep, ref, low, angle, detail, depth + 1
                    )
                self.switch[i] = 0
            return total

        return super().group(
            rect,
            params,
            ranges,
            rows,
            ref,
            low,
            angle,
            detail,
            rounds=3 if depth < 3 else 12,
            subdivide=subdivide,
        )


def observe(sim, cap, detail):
    params = sim.params(568, cap)
    rect, _ = sim.branch(568, params, cap)
    take = sim.choice(params)
    require(np.count_nonzero(take) == 33, "responding count")
    sim.switch = np.where(take > 0, 1, -1)
    bounds = vd.enclosure(sim, params, rect, take, LOW_BUS)[0]
    print("minute 568", cap, "639B", vd.display(bounds), flush=True)
    if cap == LIMIT + 1:
        fixed = (params[0], take, take, sim.rating, sim.scale)
        deny_range(sim, fixed, 0, True, "producing low", detail)
    return bounds


def sweep(sim, start=1, end=1440, detail=False):
    timer = time.monotonic()
    require(1 <= start <= end <= 1440, "invalid day")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    for minute in range(start, end + 1):
        row = sim.check(minute, LIMIT, detail=detail)
        require(not sim.switch.any(), "mask left set")
        writer.writerow((*row, sim.splits))
        sys.stdout.flush()
        if minute % 50 == 0 or minute == end:
            print(
                "verified through",
                minute,
                "in",
                round(time.monotonic() - timer, 1),
                file=sys.stderr,
                flush=True,
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("--day", action="store_true")
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int, default=1440)
    parser.add_argument("--detail", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as td:
        sim = Producing(args.zip, vg.compile_kernel(td))
        if args.day:
            sweep(sim, args.start, args.end, args.detail)
            return
        lo, _ = observe(sim, LIMIT, args.detail)
        _, hi = observe(sim, LIMIT + 1, args.detail)
        require(hi < 9 * S // 10 <= lo, "straddle the lower bound")
        sweep(sim, 568, 568, args.detail)


if __name__ == "__main__":
    main()
