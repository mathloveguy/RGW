"""IEEE LV day with independently variable Volt-VAR response. See VOLTVAR_RESPONSE.md."""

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
from voltvar_source import deny_range

SHIFT = 239607410922
LOW_BUS = 3 * (639 - 1) + 1
HIGH_BUS = 3 * (604 - 1)
MODES = {"mixed": (70469, 0), "off": (116937, 0), "best": (161773, SHIFT)}


class Response(vd.Model):
    """Independent multiplier in [0,1], or a fixed mask for a witness."""

    wire_angles = True
    policy = "mixed"

    def prep(self, rect, params):
        domain = polar(self.physical(rect))
        load, a, b, r, h = params
        require(self.policy in ("mixed", "off", "phase"), "response mode")
        # Affine in the multiplier at fixed radius, angle and active power.
        # Each local support needs only the two gain endpoints.
        y, n = vd.cloud_for(domain, load, a, b, 0, h)
        if self.policy == "off":
            cloud, rating = (y, n), 0
        else:
            x, m = vd.cloud_for(domain, *params)
            out = np.zeros((N, x.shape[1] + y.shape[1], 5), dtype=Z)
            lengths = []
            for j in range(N):
                if self.policy == "mixed":
                    pts = np.unique(np.vstack((x[j, : m[j]], y[j, : n[j]])), axis=0)
                elif self.ph[j] == 0:
                    pts = x[j, : m[j]]
                else:
                    pts = y[j, : n[j]]
                out[j, : len(pts)] = pts
                lengths.append(len(pts))
            cloud = (out, np.array(lengths, dtype=Z))
            rating = r / 2 if self.policy == "mixed" else r * (self.ph == 0)
        cloud[0][:, :, 0] -= self.shift
        return cloud, vg.approx_inverse(self.B, vd.propose(domain, load, a, b, rating, h))

    def slopes(self, domain, params):
        load, a, b, _, h = params
        lo, hi = vd.derivatives(domain, *params)
        off_lo, off_hi = vd.derivatives(domain, load, a, b, 0, h)
        return np.minimum(lo, off_lo), np.maximum(hi, off_hi)

    def branch(self, minute, params, ceiling):
        return self.root(params)

    def group(self, rect, params, ranges, rows, ref, low, angle=None, detail=False):
        if ref == 34 and low:
            use = params[2] * (self.ph != 1)
            gain = 0 if self.policy == "off" else self.rating * (self.ph == 0)
            point = self.point((params[0], use, use, gain, self.scale))
            angle = int(point[N + ref]) * S // (S + int(point[ref]))
        return super().group(rect, params, ranges, rows, ref, low, angle, detail)

    def test(self, mode, minute, detail):
        limit, self.shift = MODES[mode]
        self.policy = "off" if mode == "off" else "mixed"
        return self.check(minute, limit, detail=detail)


def witness(sim, cap, mask):
    require(mask in ("A", "AC"), "phases")
    load, _, u, r, h = sim.params(568, cap)
    take = u * ((sim.ph == 0) if mask == "A" else (sim.ph != 1))
    require(np.all((0 <= take) & (take <= u)), "dispatch")
    return load, take, take, r, h


def exclusion(sim, detail):
    sim.shift = 0
    for mode, (limit, split) in MODES.items():
        sim.policy = "off" if mode == "off" else "phase"
        deny_range(sim, witness(sim, limit + 1, "AC"), split, True, mode + " low", detail)
    sim.policy = "off"
    deny_range(
        sim, witness(sim, MODES["best"][0] + 1, "A"), SHIFT, False, "best high", detail, HIGH_BUS
    )


def observe(sim, cap, mask, policy, shift, bus):
    sim.policy, sim.shift = policy, shift
    p = witness(sim, cap, mask)
    rect, _ = sim.root(p)
    bounds = vd.enclosure(sim, p, rect, p[1], bus)[0]
    print("minute 568", cap, mask, policy, shift, bus, vd.display(bounds))
    return bounds


def critical(sim, detail):
    exclusion(sim, detail)
    for mode, (limit, shift) in MODES.items():
        policy = "off" if mode == "off" else "phase"
        lo, _ = observe(sim, limit, "AC", policy, shift, LOW_BUS)
        _, hi = observe(sim, limit + 1, "AC", policy, shift, LOW_BUS)
        require(hi < 9 * S // 10 <= lo, "low voltage witnesses")
    cap = MODES["best"][0]
    _, hi = observe(sim, cap, "A", "off", SHIFT, HIGH_BUS)
    lo, _ = observe(sim, cap + 1, "A", "off", SHIFT, HIGH_BUS)
    require(hi <= vg.LIMIT < lo, "high voltage witnesses")
    # At 230 V and R17's cap, exactly the generating inverters respond.
    _, hi = observe(sim, 187412, "A", "phase", 0, LOW_BUS)
    require(hi < 9 * S // 10, "active-only witness")
    for mode in MODES:
        print(mode, sim.test(mode, 568, detail))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("--mode", choices=["critical", "exclusion", *MODES], default="critical")
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int, default=1440)
    parser.add_argument("--detail", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as td:
        sim = Response(args.zip, vg.compile_kernel(td))
        if args.mode == "critical":
            critical(sim, args.detail)
            return
        if args.mode == "exclusion":
            exclusion(sim, args.detail)
            return
        require(1 <= args.start <= args.end <= 1440, "day range")
        writer = csv.writer(sys.stdout, lineterminator="\n")
        timer = time.monotonic()
        for m in range(args.start, args.end + 1):
            writer.writerow(sim.test(args.mode, m, args.detail))
            sys.stdout.flush()
            if m % 50 == 0 or m == args.end:
                print(
                    "verified through",
                    m,
                    "in",
                    round(time.monotonic() - timer, 1),
                    "s",
                    file=sys.stderr,
                    flush=True,
                )


if __name__ == "__main__":
    main()
