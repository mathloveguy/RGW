"""Continuous voltage limits over the full 1,440-minute feeder day. See OCHRE_DAY.md."""

import argparse
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
import voltvar_day as vd
import voltvar_global as vg
from eu_case import require
from ochre_feeder import MODELS, UNIT, C, N, S

from ochre_limits import BUS, MIN, contract
from ochre_pool import Pool, check_box

# Last safe factor in millionths. For labels and nominal, the upper
# witness uses only pumps, so it also decides the pump-only question.
SCALE = {
    "ordinary": 1353975,
    "labels": 1308023,
    "nominal": 1268471,
    "swapped": 1347956,
    "swapped-only": 1560370,
}
CRITICAL = 567  # 09:28, zero based


def inputs(h, load, key, scale):
    h.model = {"ordinary": "labels", "swapped-only": "swapped"}.get(key, key)
    h.scale = scale
    h.load = load.tolist()
    if key == "swapped-only":
        return ([[(0, 0), (0, p)] for p in h.capacity()], *MODELS[h.model])
    return h.domain(0 if key == "ordinary" else sum(h.capacity()))


def blocks(day, ph):
    """A grouping heuristic. A block only passes with its own certificate."""
    a = 0
    while a < len(day):
        if a == CRITICAL:
            yield a, a + 1
            a += 1
            continue
        b = a + 1
        limit = min(len(day), CRITICAL if a < CRITICAL else len(day), a + 120)
        while b < limit:
            top = day[a : b + 1].max(0)
            if any(top[ph == i].sum() > w for i, w in enumerate([2350000, 2580000, 2400000])):
                break
            b += 1
        yield a, b
        a = b


def cover(h, day, key, a, b):
    """Use the per-customer maximum over a block. Bisect if inconclusive."""
    # All nonbinding minutes get a stronger common test for comparing pump caps.
    require(not (a <= CRITICAL < b) or (a == CRITICAL and b == a + 1), "critical block")
    scale = SCALE[key] if a == CRITICAL else max(1354000, SCALE[key])
    par = inputs(h, day[a:b].max(0), key, scale)
    if b - a == 1:
        return [(a, b, *check_box(h, par))]
    try:
        rect, theta = h.root(par)
        require(np.all(rect[0] < 0) and np.all(rect[1] > 0), "branch")
        _, low, high = h.screen(rect, par)
        if not len(low) + len(high):
            return [(a, b, theta, 0, 0, 0, 0)]
    except ValueError:
        # No claim about this outer box. Both children must still pass.
        pass
    mid = (a + b) // 2
    return cover(h, day, key, a, mid) + cover(h, day, key, mid, b)


def daily(h, day, key, verbose):
    results = []
    for a, b in blocks(day, h.ph):
        results.extend(cover(h, day, key, a, b))
    require([i for a, b, *_ in results for i in range(a, b)] == list(range(1440)), "day partition")
    if verbose:
        for a, b, theta, lo, hi, count, splits in results:
            print(key, a + 1, b, theta, lo, hi, count, splits, flush=True)
    critical = [r for r in results if r[:2] == (CRITICAL, CRITICAL + 1)]
    require(len(critical) == 1, "critical minute")
    print(
        f"{key} passes at {SCALE[key] / UNIT:.6f}, {len(results)} boxes, "
        f"max theta {max(r[2] for r in results)}, 09:28 {critical[0][2:]}",
        flush=True,
    )


def pattern(h, key):
    b = set(np.flatnonzero(h.ph == 1).tolist())
    a = set(np.flatnonzero(h.ph == 0).tolist())
    if key == "ordinary":
        return b, set()
    if key in ("labels", "nominal"):
        return set(), a | b
    if key == "swapped-only":
        return set(), b | {0, 2}
    require(key == "swapped", "model")
    heat = {i - 1 for i in (1, 2, 3, 6, 7, 10, 11, 13, 15)}
    return b - heat, heat


def witness(h, day, key, scale, net, fail=True):
    par = inputs(h, day[CRITICAL], key, scale)
    rect, theta = h.root(par)
    require(np.all(rect[0] < 0) and np.all(rect[1] > 0), "branch")
    base, heat = pattern(h, key)
    for i, L in enumerate(h.capacity()):
        v = (L if i in base else 0, L if i in heat else 0)
        require(v in par[0][i], "point membership")
        par[0][i] = [v]
    rect = contract(h, rect, par, 14)
    obs = vd.intervals(h.physical(h.image(rect, par, h.A)))
    lo, hi = map(int, obs[BUS])
    if fail:
        require(hi < MIN, "no low violation")
    else:
        require(np.all(obs[:, 0] > MIN) and np.all(obs[:, 1] < vg.LIMIT), "endpoint")
    print(
        f"{key} at {scale / UNIT:.6f}, 639B [{lo / S:.13f}, {hi / S:.13f}], theta {theta}",
        flush=True,
    )
    if net is None:
        return
    from eu_measured import MeasuredGrid, mp_check, pf_to_t

    tau = np.full(N, pf_to_t(0.95))
    fp = np.tile(np.array(C) / 100, (N, 1))
    fq = fp.copy()
    for i in heat:
        tau[i] = pf_to_t(0.84)
        fp[i], fq[i] = (np.array(v) / 100 for v in MODELS[h.model])
    g = MeasuredGrid(net, fp, fq, base_t=tau)
    require(np.array_equal(h.ports, g.bus), "ports")
    # The independent network reader defaults to the 09:26 profile.
    # All entries of day have already been checked via its CSV reader.
    g.p = day[CRITICAL] / 100
    f = [int(i in base or i in heat) for i in range(N)]
    mi, ma, _, res = mp_check(net, g, f"{scale / UNIT:.6f}", f, tau, 0.95)
    for v, (low, high) in [(mi, obs.min(axis=0)), (ma, obs.max(axis=0))]:
        require(int(low) < v * S < int(high), "point mismatch")
    require(res < 1e-29, "40-digit residual")
    print(
        f"  40-digit min {float(mi):.12f} max {float(ma):.12f} residual {float(res):.3e}",
        flush=True,
    )


def compare_profiles(archive, day, times):
    from eu_replay import feeder, table

    net = feeder(archive)
    with ZipFile(archive) as z:
        files = {r["Name"]: r["File"][:-4] for r in table(z, "LoadShapes")}
        for i, row in enumerate(table(z, "Loads")):
            values = table(z, "Load Profiles/" + files[row["Yearly"]])
            require([r["time"] for r in values] == times, "time labels")
            require(
                all(
                    Decimal(row["kW"]) * Decimal(r["mult"]) * 100000 == int(v)
                    for r, v in zip(values, day[:, i])
                ),
                "profile values",
            )
    return net


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--model", choices=list(SCALE))
    parser.add_argument("--points-only", action="store_true")
    parser.add_argument("--crosscheck", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    day, times = vd.day(args.archive)
    require(day.shape == (1440, N) and times[CRITICAL] == "09:28:00", "time")
    net = compare_profiles(args.archive, day, times) if args.crosscheck else None
    with TemporaryDirectory() as td:
        h = Pool(args.archive, vg.compile_kernel(Path(td)))
        require(
            int(day.sum(1).argmax()) == 565 and int(day[:, h.ph == 1].sum(1).argmax()) == CRITICAL,
            "peaks",
        )
        for i in (565, CRITICAL):
            print(
                times[i],
                "total",
                day[i].sum() / 100,
                "B",
                day[i, h.ph == 1].sum() / 100,
                flush=True,
            )
        for key in [args.model] if args.model else SCALE:
            if not args.points_only:
                daily(h, day, key, args.verbose)
            k = SCALE[key]
            witness(h, day, key, k, net, False)
            witness(h, day, key, k + 1, net)
            if key == "ordinary":
                witness(h, day, key, 1520000, net)


if __name__ == "__main__":
    main()
