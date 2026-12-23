"""A shared heat-pump budget for the 55 customers. See OCHRE_POOL.md."""

import argparse
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import voltvar_day as vd
import voltvar_global as vg
from eu_case import require
from ochre_feeder import MODELS, UNIT, C, N, S, Z

from ochre_limits import BUS, MIN, adjoint, contract, signs
from ochre_single import DEN, K, Single

X, Y = 28, 30
U = UNIT**2


class Pool(Single):
    model = "labels"
    scale = K

    def vertices(self, weights):
        return weights

    def capacity(self):
        return [int(v) * self.scale * UNIT for v in self.load]

    def domain(self, budget, ordinary=frozenset(), active=None):
        menu = []
        for i, L in enumerate(self.capacity()):
            cap = min(budget, L) if active is None or i in active else 0
            row = []
            for pump in sorted({0, cap}):
                base = L - pump
                if i in ordinary:
                    row.append((base if self.ph[i] == 1 else 0, pump))
                else:
                    row.extend([(0, pump), (base, pump)])
            menu.append(sorted(set(row)))
        return (menu, *MODELS[self.model])

    def fixed(self, t):
        """Extend the worst ordinary face affinely to pump powers t.

        A simplex endpoint may extrapolate b=L-h below zero. Only use those
        vertices for linear bounds at a fixed voltage, never as dispatches.
        """
        menu = []
        for i, L in enumerate(self.capacity()):
            heat = t.get(i, 0)
            menu.append([(L - heat if self.ph[i] == 1 else 0, heat)])
        return (menu, *MODELS[self.model])

    def clouds(self, rect, budget, active, equality):
        endpoints = [{i: budget} for i in sorted(active)]
        if not equality:
            endpoints.append({})
        return [self.prep(rect, self.fixed(t))[0] for t in endpoints]

    def proposal(self, t):
        # Used solely to choose multipliers and projection directions.
        par = self.fixed(t)
        a = self.approx(par)
        dom = vg.polar(np.array([a - 100, a + 100]))
        return vg.approx_inverse(self.B, self.predict(dom, par)), a

    def injection_changes(self, rect):
        # Directional injection per unit of normalized pump power.
        # On B, a watt of heat replaces a watt of ordinary demand.
        params = ([[(-DEN if j == 1 else 0, DEN)] for j in self.ph], *MODELS[self.model])
        (v, sizes), _ = self.prep(rect, params)
        return [p[:n, 2:4].tolist() for p, n in zip(v, sizes)]


def restrict(h, rect, clouds, inv):
    # The same equality multiplier applies to every simplex vertex.
    mat = np.vstack([h.B, -h.B])
    lam = vg.rounded((mat / S) @ inv)
    out = np.maximum.reduce([h.extreme(c, mat, lam)[0] for c in clouds])
    box = vg.intersect(rect, np.array([-out[2 * N :], out[: 2 * N]]))
    require(np.all(box[0] <= box[1]), "empty")
    return box


def projection(h, row, clouds, inv, a):
    j = int(np.flatnonzero(h.ports == BUS)[0])
    angle = int(a[j + N]) * S // (S + int(a[j]))
    p, d = h.low_planes(np.array([row]), angle)
    lam = vg.rounded((p / S) @ inv)
    return max(
        int(
            h.extreme(
                c,
                np.zeros_like(p),
                lam,
                planes=p,
                rhs=d + h.shift,
                gamma=np.array([S], dtype=Z),
                low=True,
            )[0, 0]
        )
        for c in clouds
    )


def ordinary_face(h, budget):
    """Eliminate only common, strict derivative signs at fixed pump powers."""
    par = h.domain(budget)
    rect, theta = h.root(par)
    require(np.all(rect[0] < 0) and np.all(rect[1] > 0), "branch")
    bounds, rows, high = h.screen(rect, par)
    require(not len(high), "high voltage")
    print(f"{h.model} root theta {theta}, {len(rows)} low candidates", flush=True)
    target = np.where(h.ph == 1, -1, 1)
    ordinary = set()
    while len(ordinary) < N:
        dom = vg.polar(h.physical(rect))
        d = h.slopes(dom, par)
        common = np.ones(N, bool)
        for i in rows:
            w = adjoint(h, i, bounds, d)
            dirs, _ = signs(w, dom, X, *par[1:])
            common &= np.array(dirs) == target
        new = set(np.flatnonzero(common)) - ordinary
        require(new, "unresolved ordinary control")
        ordinary |= new
        par = h.domain(budget, ordinary)
        rect = contract(h, rect, par)
        bounds, left, _ = h.screen(rect, par)
        rows = np.intersect1d(rows, left)
        print(f"  {len(ordinary)} ordinary controls fixed, {len(rows)} targets", flush=True)
    return rect, rows


def state(w, d):
    """Interval for wD in S² units, with the two output coordinates of each port."""
    out = []
    for a in range(2):
        pieces = []
        for b in range(2):
            x = w[:, b * N : (b + 1) * N]
            y = d[:, 2 * b + a].astype(object)
            c = [s * t for s in x for t in y]
            pieces.append(np.stack([np.minimum.reduce(c), np.maximum.reduce(c)]))
        out.append(pieces[0] + pieces[1])
    return np.hstack(out)


def diff(h, end, st, i, j):
    """Adjoint difference using the same voltage and wD on both network columns."""
    rows = [BUS, BUS + vg.ROWS]
    mat = np.vstack([h.A[rows], h.B]).astype(object)
    m = mat[:, [i, i + N]] - mat[:, [j, j + N]]
    pos, neg = np.maximum(m, 0), np.minimum(m, 0)
    lo, hi = np.hstack([end * S, st])
    err = 2 * sum(np.maximum(abs(lo), abs(hi)))
    left = (lo @ pos + hi @ neg - err) // (S * S)
    right = -((-hi @ pos - lo @ neg - err) // (S * S))
    return np.stack([left, right])


def support(w, c, rev=False):
    """Support in direction w or -w, allowing 128 units per current component."""
    a, b = w
    pad = 128 * (abs(a) + abs(b))
    values = [a * x + b * y for x, y in c]
    if rev:
        return pad - min(values)
    return pad + max(values)


def wk(w, i):
    return list(product(w[:, i], w[:, i + N]))


def transfer(h, w, st, end, price, i, j):
    """Upper bound on the derivative for replacing j by i at constant total."""
    dw = diff(h, end, st, i, j)
    t = max(support(v, price[i]) for v in product(*dw.T))
    r = max(support(v, price[i]) + support(v, price[j], True) for v in wk(w, j))
    return t + r


def reduce_sites(h, rect, budget, active, ref):
    k = int(np.flatnonzero(h.ports == BUS)[0])
    v = h.physical(rect)[:, [k, k + N]]
    b = np.zeros((2, vg.ROWS * 2), dtype=Z)
    b[:, [BUS, BUS + vg.ROWS]] = v
    end = v.astype(object)
    end[:, 0] += S
    dom = vg.polar(h.physical(rect))
    par = h.domain(budget, set(range(N)), active)
    d = h.slopes(dom, par)
    w = adjoint(h, BUS, b, d)
    st = state(w, d)
    price = h.injection_changes(rect)
    require(ref in active and h.capacity()[ref] >= budget, "receiver")
    high = max(support(v, price[ref]) for v in wk(w, ref))
    require(high < 0, "total derivative")
    keep = {ref}
    for j in sorted(active - {ref}):
        low = -max(support(v, price[j], True) for v in wk(w, j))
        if high >= low and transfer(h, w, st, end, price, ref, j) >= 0:
            keep.add(j)
    return keep


def pair(h, rect, budget, lo, hi, depth=0):
    """Cover h29 in [lo,hi] with h31=budget-h29."""
    mid = (lo + hi) // 2
    inv, a = h.proposal({X: mid, Y: budget - mid})
    for k in range(3):
        clouds = [h.prep(rect, h.fixed({X: v, Y: budget - v}))[0] for v in (lo, hi)]
        if k < 2:
            rect = restrict(h, rect, clouds, inv)
    score = projection(h, BUS, clouds, inv, a)
    if score < 0:
        return 1
    require(depth < 20 and lo < mid < hi, "unresolved pair")
    return pair(h, rect, budget, lo, mid, depth + 1) + pair(h, rect, budget, mid, hi, depth + 1)


def prove(h, model, centiwatts):
    h.model = model
    budget = centiwatts * U
    rect, rows = ordinary_face(h, budget)
    ref = X if model == "labels" else 34
    t = {X: budget // 2, Y: budget - budget // 2} if model == "labels" else {ref: budget}
    inv, a = h.proposal(t)
    active = set(range(N))
    for step in range(6):
        clouds = h.clouds(rect, budget, active, step > 0)
        if step == 0:
            remaining = [i for i in rows if projection(h, i, clouds, inv, a) >= 0]
            require(remaining == [BUS], "projection")
        rect = restrict(h, rect, clouds, inv)
        active = reduce_sites(h, rect, budget, active, ref)
        print("  possible sites", [i + 1 for i in sorted(active)], flush=True)
        if model == "labels" and active == {X, Y}:
            require(h.capacity()[Y] >= budget, "LOAD31 capacity")
            print("  pair intervals", pair(h, rect, budget, 0, budget), flush=True)
            break
        if active == {ref}:
            for _ in range(6):
                clouds = h.clouds(rect, budget, active, True)
                rect = restrict(h, rect, clouds, inv)
            require(projection(h, BUS, clouds, inv, a) < 0, "point")
            break
    else:
        raise RuntimeError("unresolved dispatch")
    print(f"{model} all splits safe through {centiwatts / 100} W", flush=True)


def check_box(h, par):
    """Certify independent local menus at every bus phase using conditional bounds."""
    h.tape = vg.Proposals()
    h.splits = 0
    root, theta = h.root(par)
    require(np.all(root[0] < 0) and np.all(root[1] > 0), "zero")
    ranges, lo, hi = h.screen(root, par)
    count = 0
    for rows, low in ((lo, True), (hi, False)):
        groups = {}
        for j in rows:
            refs = np.flatnonzero(h.ph == j % 3)
            ref = min(refs, key=lambda k: sum(abs(v) for v in (h.A[j] - h.B[k]).tolist()))
            groups.setdefault(ref, []).append(j)
        for ref, subset in groups.items():
            angle = None
            if low:
                x = h.approx((h.fixed({})[0], *par[1:]))
                angle = int(x[N + ref]) * S // (S + int(x[ref]))
            count += h.cover(root, par, ranges.copy(), np.array(subset), ref, low, angle, False)

    return theta, len(lo), len(hi), count, h.splits


def witness(h, amounts, net):
    h.model = "labels"
    require(h.ph[X] == h.ph[Y] == 0 and h.scale == K, "witness assumptions")
    params = h.domain(sum(amounts) * U, active=[X, Y])
    rect, theta = h.root(params)
    require(np.all(rect[0] < 0) and np.all(rect[1] > 0), "branch")
    f = np.zeros(N)
    for i, L in enumerate(h.capacity()):
        b = L if h.ph[i] == 1 else 0
        heat = amounts[0] * U if i == X else amounts[1] * U if i == Y else 0
        require(0 <= b + heat <= L, "capacity")
        params[0][i] = [(b, heat)]
        f[i] = (b + heat) / L
    rect = contract(h, rect, params, 14)
    obs = vd.intervals(h.physical(h.image(rect, params, h.A)))
    lo, hi = map(int, obs[BUS])
    require(hi < MIN, "low violation")
    print(
        f"LOAD29 {amounts[0] / 100} W and LOAD31 {amounts[1] / 100} W, 639B [{lo / S:.13f}, {hi / S:.13f}], theta {theta}",
        flush=True,
    )
    if net is None:
        return
    from eu_measured import MeasuredGrid, mp_check, pf_to_t

    tau = np.full(N, pf_to_t(0.95))
    fp = np.tile(np.array(C) / 100, (N, 1))
    fq = fp.copy()
    for i in (X, Y):
        tau[i] = pf_to_t(0.84)
        fp[i], fq[i] = (np.array(v) / 100 for v in MODELS["labels"])
    grid = MeasuredGrid(net, fp, fq, base_t=tau)
    require(
        np.array_equal(h.ports, grid.bus) and np.array_equal(np.rint(grid.p * 100), h.load),
        "inputs",
    )
    mi, ma, _, res = mp_check(net, grid, "1.52", f, tau, 0.95)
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
    net = None
    if args.crosscheck:
        from eu_measured import feeder

        net = feeder(args.archive)
    with TemporaryDirectory() as td:
        kernel = vg.compile_kernel(Path(td))
        h = Pool(args.archive, kernel)
        prove(h, "labels", 134030)
        for pair_amounts in [(67020, 67020), (67100, 67100)]:
            witness(h, pair_amounts, net)
        prove(h, "nominal", 239230)
        from fractions import Fraction

        from ochre_limits import point

        single = Single(args.archive, kernel).select(35)
        share = Fraction(239240 * U, single.load[34] * K)
        point(single, "nominal", share, UNIT, net)
        h.model = "swapped"
        print("Swapped, unrestricted", check_box(h, h.domain(sum(h.capacity()))), flush=True)


if __name__ == "__main__":
    main()
