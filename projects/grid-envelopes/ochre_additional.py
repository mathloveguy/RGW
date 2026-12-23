"""Keep every original IEEE demand on and allow an additional pump at every home."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import voltvar_day as vd
import voltvar_global as vg
from eu_case import require
from ochre_feeder import MODELS, C, N, S

from ochre_day import CRITICAL, blocks, compare_profiles
from ochre_limits import BUS, MIN, contract
from ochre_pool import Pool, U

# Last safe draw at each home, centiwatts.
CAP = {"labels": 82700, "nominal": 84170, "swapped": 101540}


def selected(h, model):
    return (h.ph != 2) if model != "swapped" else ((h.ph == 1) | np.isin(np.arange(N), [0, 2]))


def menu(low, high, cap, model):
    return (
        [sorted({(b * U, p * U) for b in (a, c) for p in (0, cap)}) for a, c in zip(low, high)],
        *MODELS[model],
    )


def corner(h, demand, cap, model):
    return (
        [[(b * U, cap * U if take else 0)] for b, take in zip(demand, selected(h, model))],
        *MODELS[model],
    )


def single(h, rect, par, bounds, lo, hi, point):
    h.splits = 0
    h.tape = vg.Proposals()
    x = h.approx(point)
    count = 0
    for rows, low in ((lo, True), (hi, False)):
        groups = {}
        for j in rows:
            refs = np.flatnonzero(h.ph == j % 3)
            ref = min(refs, key=lambda k: sum(abs(v) for v in (h.A[j] - h.B[k]).tolist()))
            groups.setdefault(ref, []).append(j)
        for ref, subset in groups.items():
            angle = int(x[N + ref]) * S // (S + int(x[ref])) if low else None
            count += h.cover(rect, par, bounds.copy(), np.array(subset), ref, low, angle, False)
    return count, h.splits


def attempt(h, day, model, a, b, cap):
    high = day[a:b].max(0).tolist()
    low = day[a:b].min(0).tolist()
    rect, theta = h.root(menu([0] * N, high, cap, model))
    require(np.all(rect[0] < 0) and np.all(rect[1] > 0), "zero")
    par = menu(low, high, cap, model)
    rect = contract(h, rect, par, 4)
    bounds, lo, hi = h.screen(rect, par)
    if not len(lo) + len(hi):
        return (theta, 0, 0, 0, 0)
    if b - a > 1:
        return None
    count, splits = single(h, rect, par, bounds, lo, hi, corner(h, high, cap, model))
    return (theta, len(lo), len(hi), count, splits)


def cover(h, day, model, a, b, cap):
    try:
        res = attempt(h, day, model, a, b, cap)
    except ValueError:
        if b - a == 1:
            raise
        res = None
    if res:
        print(model, a + 1, b, *res, flush=True)
        return [(a, b, *res)]
    require(b - a >= 2, "unresolved minute")
    mid = (a + b) // 2
    return cover(h, day, model, a, mid, cap) + cover(h, day, model, mid, b, cap)


def replay(h, day, model):
    out = cover(h, day, model, CRITICAL, CRITICAL + 1, CAP[model])
    for a, b in blocks(day, h.ph):
        if a != CRITICAL:
            out += cover(h, day, model, a, b, CAP[model])
    require(sorted(i for a, b, *_ in out for i in range(a, b)) == list(range(1440)), "partition")
    print(
        f"{model} all minutes at {CAP[model] / 100:.1f} W, {len(out)} blocks, max theta {max(r[2] for r in out)}",
        flush=True,
    )


def witness(h, day, model, cap, net, fail, all_on=False):
    demand = day[CRITICAL].tolist()
    rect, theta = h.root(menu([0] * N, demand, cap, model))
    require(np.all(rect[0] < 0) and np.all(rect[1] > 0), "zero")
    mask = np.ones(N, dtype=bool) if all_on else selected(h, model)
    par = ([[(b * U, cap * U if take else 0)] for b, take in zip(demand, mask)], *MODELS[model])
    if all_on:
        print("All 55 pumps at 09:28", flush=True)
    rect = contract(h, rect, par, 14)
    obs = vd.intervals(h.physical(h.image(rect, par, h.A)))
    lo, hi = map(int, obs[BUS])
    if fail:
        require(hi < MIN, "failure")
    else:
        require(np.all(obs[:, 0] > MIN) and np.all(obs[:, 1] < vg.LIMIT), "point")
    print(
        f"{model} {cap / 100:.1f} W, 639B [{lo / S:.13f}, {hi / S:.13f}], theta {theta}", flush=True
    )
    if net is not None:
        replay_point(h, net, model, day[CRITICAL].astype(float), cap * mask, obs)


def replay_point(h, net, model, b, p, obs):
    """Independently replay background and pump draws (both in centiwatts)."""
    from eu_measured import MeasuredGrid, mp_check, pf_to_t

    # At fixed dispatch, combine the two ZIP laws with distinct real
    # and reactive weights and solve again in physical volts.
    q1 = b * pf_to_t(0.95)
    q2 = p * pf_to_t(0.84)
    total = b + p
    tau = np.divide(q1 + q2, total, out=np.zeros(N), where=total > 0)

    def mix(x, y, poly):
        part = np.divide(y, x + y, out=np.zeros(N), where=x + y > 0)[:, None]
        return ((1 - part) * np.array(C) + part * np.array(poly)) / 100

    fp = mix(b, p, MODELS[model][0])
    fq = mix(q1, q2, MODELS[model][1])
    g = MeasuredGrid(net, fp, fq, base_t=tau)
    require(np.array_equal(g.bus, h.ports), "ports")
    g.p = total / 100
    mi, ma, _, res = mp_check(net, g, "1.0", total > 0, tau, 0.95)
    for v, (low, high) in [(mi, obs.min(axis=0)), (ma, obs.max(axis=0))]:
        require(int(low) < v * S < int(high), "point mismatch")
    require(res < 1e-29, "40-digit residual")
    print(
        f"  40-digit min {float(mi):.12f} max {float(ma):.12f} residual {float(res):.3e}",
        flush=True,
    )


def together(h, day, a, b):
    high = day[a:b].max(0).tolist()
    low = day[a:b].min(0).tolist()
    cap = 100000
    model = "labels"
    rect, theta = h.root(menu([0] * N, high, cap, model))
    require(np.all(rect[0] < 0) and np.all(rect[1] > 0), "zero")
    par = menu(low, high, cap, model)
    for j in range(N):
        par[0][j] = [v for v in par[0][j] if v[1] == cap * U]
        require(par[0][j], "empty full-load interval")
    rect = contract(h, rect, par, 5)
    _, lo, hi = h.screen(rect, par)
    if not len(lo) + len(hi):
        return [(a, b, theta)]
    require(b - a >= 2, "full load inconclusive")
    mid = (a + b) // 2
    return together(h, day, a, mid) + together(h, day, mid, b)


def uniform(h, day):
    out = []
    for a, b in blocks(day, h.ph):
        out.extend(together(h, day, a, b))
    require([i for a, b, _ in out for i in range(a, b)] == list(range(1440)), "full-load coverage")
    print(
        f"All pumps at 1000 W, 1440 minutes passed in {len(out)} blocks, max theta {max(r[2] for r in out)}",
        flush=True,
    )


def rolling(h, day, net):
    """Compare exact fixed minute loads with every consecutive five-minute average."""
    uniform(h, day)
    witness(h, day, "labels", 100000, net, False, all_on=True)
    witness(h, day, "labels", 100000, net, True)
    sums = sum(day[j : 1436 + j] for j in range(5))
    require(np.all(sums % 5 == 0), "inexact mean")
    for data, cap in ((day, 100000), (sums // 5, 120000)):
        passed = []
        for a, b in blocks(data, h.ph):
            if len(data) == 1440 and a == CRITICAL:
                continue
            passed += cover(h, data, "labels", a, b, cap)
        indices = [i for a, b, *_ in passed for i in range(a, b)]
        expected = [i for i in range(len(data)) if len(data) != 1440 or i != CRITICAL]
        require(indices == expected, "coverage")
        print(
            "resolution",
            len(data),
            "cases",
            len(indices),
            "passed through",
            cap / 100,
            "W, blocks",
            len(passed),
            "max theta",
            max(r[2] for r in passed),
            flush=True,
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--model", choices=list(CAP))
    parser.add_argument("--crosscheck", action="store_true")
    parser.add_argument("--points-only", action="store_true")
    parser.add_argument("--rolling", action="store_true", help="Run only the resolution comparison")
    args = parser.parse_args()
    day, times = vd.day(args.archive)
    require(times[CRITICAL] == "09:28:00", "minute")
    net = compare_profiles(args.archive, day, times) if args.crosscheck else None
    with TemporaryDirectory() as td:
        h = Pool(args.archive, vg.compile_kernel(Path(td)))
        if args.rolling:
            rolling(h, day, net)
            return
        for model in [args.model] if args.model else CAP:
            if not args.points_only:
                replay(h, day, model)
            witness(h, day, model, CAP[model], net, False)
            witness(h, day, model, CAP[model] + 10, net, True)


if __name__ == "__main__":
    main()
