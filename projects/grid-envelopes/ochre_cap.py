"""Shared pump cap at 1.35 times the minute profile. See OCHRE_DAY.md."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import voltvar_day as vd
import voltvar_global as vg
from eu_case import require
from ochre_feeder import MODELS, C, N, S

from ochre_day import CRITICAL, compare_profiles, inputs
from ochre_limits import BUS, MIN, adjoint, contract, signs
from ochre_pool import (
    Pool,
    U,
    ordinary_face,
    projection,
    restrict,
    state,
    support,
    transfer,
    wk,
)

SCALE = 1350000


def draw(h, total):
    if h.model == "nominal":
        return {34: total}
    cap = h.capacity()
    if h.model == "labels":
        heat = {28: cap[28], 30: cap[30], 29: 6300 * U}
        heat[24] = total - sum(heat.values())
        return heat
    heat = {j: cap[j] for j in (1, 5, 6, 10)}
    heat[9] = total - sum(heat.values())
    return heat


def prices(h, rect, par):
    """Enclose derivatives of half the squared magnitude at 639B."""
    k = int(np.flatnonzero(h.ports == BUS)[0])
    v = h.physical(rect)[:, [k, k + N]]
    b = np.zeros((2, vg.ROWS * 2), dtype=vg.Z)
    b[:, [BUS, BUS + vg.ROWS]] = v
    end = v.astype(object)
    end[:, 0] += S
    dom = vg.polar(h.physical(rect))
    d = h.slopes(dom, par)
    w = adjoint(h, BUS, b, d)
    return dom, w, state(w, d), end, h.injection_changes(rect)


def local(h, T, ordinary, active, full):
    par = h.domain(T, ordinary, active)
    for i in full:
        par[0][i] = [(0, h.capacity()[i])]
    return par


def rank(h, rect, T, ordinary, active, full):
    """Certify the sites that must be full or empty at a violating minimum."""
    cap = h.capacity()
    free = active - full
    remain = T - sum(cap[i] for i in full)
    require(all(h.ph[i] != 1 or i in ordinary for i in free), "phase B must use residual capacity")
    _, w, st, end, p = prices(h, rect, local(h, T, ordinary, active, full))
    hi = {i: max(support(v, p[i]) for v in wk(w, i)) for i in free}
    low = {i: -max(support(v, p[i], True) for v in wk(w, i)) for i in free}
    # A free ordinary amount might leave no room for the incoming watt.
    # Only use receivers whose ordinary law is already fixed.
    receiver = {i for i in free & ordinary if hi[i] < 0}
    better = {
        i: {j for j in free - {i} if hi[i] < low[j] or transfer(h, w, st, end, p, i, j) < 0}
        for i in receiver
    }
    require(sum(cap[i] for i in receiver) >= remain, "full budget")
    empty = {j for j in free if sum(cap[i] for i in receiver if j in better[i]) >= remain}
    filled = {i for i in receiver if sum(cap[j] for j in free - better[i]) <= remain}
    require(not filled & empty, "inconsistent ranks")
    return active - empty, full | filled


def finish(h, T, rect, inv, a, active, full):
    cap = h.capacity()
    free = active - full
    print("  full", sorted(i + 1 for i in full), "free", sorted(i + 1 for i in free), flush=True)
    pinned = {i: cap[i] for i in full}
    remain = T - sum(pinned.values())
    require(0 <= remain <= sum(cap[i] for i in free), "remainder")
    if len(free) == 1:
        endpoints = [{**pinned, min(free): remain}]
    else:
        require(len(free) == 2, "unresolved allocation")
        i, j = sorted(free)
        endpoints = [
            {**pinned, i: t, j: remain - t} for t in (max(0, remain - cap[j]), min(cap[i], remain))
        ]
    for _ in range(7):
        clouds = [h.prep(rect, h.fixed(t))[0] for t in endpoints]
        if projection(h, BUS, clouds, inv, a) < 0:
            print(h.model, "passes through", T / U / 100, "W", flush=True)
            return
        rect = restrict(h, rect, clouds, inv)
    raise RuntimeError("unresolved endpoints")


def swapped_first(h, T):
    """One common ordinary pass isolates 639B, leaving some ordinary draws free."""
    par = h.domain(T)
    rect, theta = h.root(par)
    require(np.all(rect[0] < 0) and np.all(rect[1] > 0), "zero")
    bounds, rows, high = h.screen(rect, par)
    require(not len(high), "upper bound")
    dom = vg.polar(h.physical(rect))
    d = h.slopes(dom, par)
    target = np.where(h.ph == 1, -1, 1)
    common = np.ones(N, bool)
    for i in rows:
        w = adjoint(h, i, bounds, d)
        dirs, _ = signs(w, dom, 0, *par[1:])
        common &= np.array(dirs) == target
    ordinary = set(np.flatnonzero(common).tolist())
    par = h.domain(T, ordinary)
    rect = contract(h, rect, par)
    _, left, _ = h.screen(rect, par)
    require(list(np.intersect1d(rows, left)) == [BUS], "swapped targets")
    print("swapped root", theta, "targets", len(rows), "ordinary fixed", len(ordinary), flush=True)
    return rect, ordinary


def simplex(h, T, rect, ordinary, active, full, equality):
    # For a free ordinary load write b_i = f_i (L_i-h_i). At fixed f,
    # each linear support still attains its maximum at a simplex vertex.
    cap = h.capacity()
    fix = {i: cap[i] for i in full}
    remain = T - sum(fix.values())
    clouds = []
    for i in sorted(active - full) + ([] if equality else [None]):
        t = fix if i is None else {**fix, i: remain}
        par = h.fixed(t)
        for j in set(range(N)) - ordinary:
            heat = t.get(j, 0)
            par[0][j] = [(0, heat), (cap[j] - heat, heat)]
        clouds.append(h.prep(rect, par)[0])
    return clouds


def prove(h, T):
    inv, a = h.proposal(draw(h, T))
    active = set(range(N))
    full = set()
    if h.model != "swapped":
        ordinary = set(range(N))
        rect, rows = ordinary_face(h, T)
        clouds = h.clouds(rect, T, active, False)
        require([i for i in rows if projection(h, i, clouds, inv, a) >= 0] == [BUS], "low targets")
        rect = restrict(h, rect, clouds, inv)
        active, full = rank(h, rect, T, ordinary, active, full)
    else:
        rect, ordinary = swapped_first(h, T)
        for step in range(6):
            par = local(h, T, ordinary, active, full)
            rect = contract(h, rect, par, 4)
            dom, w, _, _, p = prices(h, rect, par)
            dirs, _ = signs(w, dom, 0, *par[1:])
            ordinary |= {i for i in range(N) if dirs[i] == (-1 if h.ph[i] == 1 else 1)}
            # A positive pump derivative off B permits a decrease even at
            # a saturated candidate. The original cap is an inequality.
            active -= {
                j
                for j in active - full
                if h.ph[j] != 1 and max(support(v, p[j], True) for v in wk(w, j)) < 0
            }
            clouds = simplex(h, T, rect, ordinary, active, full, step > 0)
            rect = restrict(h, rect, clouds, inv)
            active, full = rank(h, rect, T, ordinary, active, full)
            print(
                "  ordinary fixed",
                len(ordinary),
                "possible pumps",
                len(active),
                "full",
                len(full),
                flush=True,
            )
            if len(active - full) <= 2 and len(ordinary) == N:
                break
        require(len(ordinary) == N, "ordinary draws")
    finish(h, T, rect, inv, a, active, full)


def witness(h, T, net):
    heat = draw(h, T)
    cap = h.capacity()
    require(sum(heat.values()) == T and all(0 <= x <= cap[i] for i, x in heat.items()), "pump cap")
    rect, theta = h.root(h.domain(T))
    require(np.all(rect[0] < 0) and np.all(rect[1] > 0), "zero")
    par = h.fixed(heat)
    rect = contract(h, rect, par, 14)
    obs = vd.intervals(h.physical(h.image(rect, par, h.A)))
    lo, hi = map(int, obs[BUS])
    require(hi < MIN, "witness")
    print(
        h.model,
        "fails at",
        T / U / 100,
        "W",
        {i + 1: z / U / 100 for i, z in heat.items()},
        f"639B [{lo / S:.13f}, {hi / S:.13f}], theta {theta}",
        flush=True,
    )
    if net is None:
        return
    from eu_measured import MeasuredGrid, mp_check, pf_to_t

    f = np.zeros(N)
    tau = np.full(N, pf_to_t(0.95))
    fp = np.tile(np.array(C) / 100, (N, 1))
    fq = fp.copy()
    for i, row in enumerate(par[0]):
        b, q = row[0]
        if b + q == 0:
            continue
        f[i] = (b + q) / cap[i]
        a = q / (b + q)
        x = (1 - a) * pf_to_t(0.95)
        y = a * pf_to_t(0.84)
        tau[i] = x + y
        p1, p2 = (np.array(v) / 100 for v in MODELS[h.model])
        fp[i] = (1 - a) * fp[i] + a * p1
        fq[i] = (x * fq[i] + y * p2) / tau[i]
    g = MeasuredGrid(net, fp, fq, base_t=tau)
    require(np.array_equal(g.bus, h.ports), "ports")
    g.p = np.array(h.load) / 100
    mi, ma, _, res = mp_check(net, g, "1.35", f, tau, 0.95)
    for v, (low, high) in [(mi, obs.min(axis=0)), (ma, obs.max(axis=0))]:
        require(int(low) < v * S < int(high), "point mismatch")
    require(res < 1e-29, "40-digit residual")
    print(
        f"  40-digit min {float(mi):.12f} max {float(ma):.12f} residual {float(res):.3e}",
        flush=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--crosscheck", action="store_true")
    args = parser.parse_args()
    day, times = vd.day(args.archive)
    net = compare_profiles(args.archive, day, times) if args.crosscheck else None
    require(times[CRITICAL] == "09:28:00", "minute")
    with TemporaryDirectory() as td:
        h = Pool(args.archive, vg.compile_kernel(Path(td)))
        for model, amount in [("labels", 87400), ("nominal", 157280), ("swapped", 436130)]:
            inputs(h, day[CRITICAL], model, SCALE)
            prove(h, amount * U)
            witness(h, (amount + 10) * U, net)


if __name__ == "__main__":
    main()
