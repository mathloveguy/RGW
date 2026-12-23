"""Total heat-pump cap and placement-independent coincidence. See OCHRE_COINCIDENCE.md."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import voltvar_day as vd
import voltvar_global as vg
from eu_case import require
from ochre_additional import menu, replay_point
from ochre_day import CRITICAL, compare_profiles
from ochre_feeder import N, S, SOURCE
from ochre_limits import BUS, MIN, contract
from ochre_pool import Pool
from ochre_relief import FULL, affine_support, best_change, dispatch

SITES = (35, 37, 36, 23, 53, 50, 26, 45, 41, 40, 44, 38, 15, 13, 11)
SAFE_W = 14825


def placement(watts):
    values = [0] * N
    for k in SITES:
        values[k - 1] = min(FULL, 100 * watts - sum(values))
    require(min(values) >= 0 and sum(values) == 100 * watts, "test pattern")
    return values


def aggregate(h, b, box):
    """Conditional exclusion of any low voltage with a global real-power budget."""
    off, on = (dispatch(b, [v] * N) for v in (0, FULL))
    par = dispatch(b, placement(15000))
    x = h.approx(par)
    inv = vg.approx_inverse(h.B, h.predict(vg.polar(np.array([x - 100, x + 100])), par))
    budget = 100 * SAFE_W

    def maximum(values):
        return np.array([best_change(c, budget) for c in values.T])

    _, lo, hi = h.screen(box, menu(b, b, FULL, "labels"))
    require(not len(hi), "upper voltage")
    base, delta = affine_support(h, box, off, on, inv, -h.A[lo])
    require(list(lo[base + maximum(delta) >= SOURCE - MIN]) == [BUS], "low candidates")

    # For a low magnitude the negative projection onto any given direction
    # must reach its threshold. Append this necessary condition as a last row.
    ref = 34
    require(h.ports[ref] == BUS, "reference")
    angle = int(x[N + ref]) * S // (S + int(x[ref]))
    planes, rhs = h.low_planes(np.array([BUS]), angle)
    mat = np.vstack([h.B, -h.B, np.zeros_like(h.B[:1])])
    gamma = np.zeros(len(mat), dtype=vg.Z)
    gamma[-1] = S
    for step in range(5):
        a, d = affine_support(h, box, off, on, inv, mat, planes=planes, rhs=rhs + h.shift, gamma=gamma)
        m, gains = int(a[-1]), d[:, -1]
        gap = m + best_change(gains, budget)
        print("Projection bound", step, gap / S)
        if gap < 0:
            return
        # On any violating dispatch the last row is nonnegative. Add any
        # nonnegative multiple to another row before taking the budget maximum.
        a, d = a[:-1], d[:, :-1]
        limit = max(abs(int(v)) for v in (a.min(), a.max(), m, d.min(), d.max(),
                                          gains.min(), gains.max()))
        require(limit < 10**14, "integer range")
        out = a + maximum(d)
        for k in (1, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 24, 28, 32, 48, 64, 96, 128, 256):
            upper = a * 16 + k * m + maximum(16 * d + k * gains[:, None])
            out = np.minimum(out, (upper + 15) // 16)
        box = vg.intersect(box, np.stack([-out[2 * N :], out[: 2 * N]]))
        if np.any(box[0] > box[1]):
            return
    raise ValueError("inconclusive projection")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--crosscheck", action="store_true")
    args = parser.parse_args()
    day, times = vd.day(args.archive)
    require(times[CRITICAL] == "09:28:00", "time")
    b = day[CRITICAL].tolist()
    net = compare_profiles(args.archive, day, times) if args.crosscheck else None
    with TemporaryDirectory() as td:
        h = Pool(args.archive, vg.compile_kernel(Path(td)))
        root, _ = h.root(menu([0] * N, b, FULL, "labels"))
        require(np.all(root[0] < 0) and np.all(root[1] > 0), "branch")
        box = contract(h, root, menu(b, b, FULL, "labels"))
        aggregate(h, b, box)
        print("All choices through", SAFE_W, "W pass.")
        for watts in (14830, 15000):
            case = dispatch(b, placement(watts))
            rect = contract(h, root, case, 12)
            obs = vd.intervals(h.physical(h.image(rect, case, h.A)))
            require(int(obs[BUS, 1]) < MIN, "witness")
            print(watts, "W, 639B upper bound", int(obs[BUS, 1]) / S)
            if net is not None:
                replay_point(h, net, "labels", day[CRITICAL].astype(float),
                             np.array(placement(watts)), obs)


if __name__ == "__main__":
    main()
