"""Numerical cross-checks of the interval derivatives in OCHRE_SINGLE.md and OCHRE_POOL.md."""

import argparse
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import voltvar_global as vg
from eu_case import require
from eu_measured import VBASE, MeasuredGrid, feeder, pf_to_t
from ochre_feeder import MODELS, UNIT, N, S

from ochre_limits import BUS, LIMITS, adjoint, contract, signs
from ochre_pool import (
    Pool,
    X,
    Y,
    diff,
    ordinary_face,
    reduce_sites,
    restrict,
    state,
    transfer,
)
from ochre_single import K, Single


def real_form(a):
    return np.block([[a.real, -a.imag], [a.imag, a.real]])


def test_interval(box, value):
    lo, hi = box.astype(float) / S
    require(np.all(lo - 2e-14 <= value) and np.all(value <= hi + 2e-14), "outside enclosure")


class Replay:
    """Alternative CSV reader, complex iteration and primal Jacobian in double precision."""

    def __init__(self, path):
        net = feeder(path)
        grid = MeasuredGrid(net, [0, 0, 1], [0, 0, 1])
        self.cap = 1.52 * grid.p
        self.ph = grid.ph
        self.ports = grid.bus
        u = grid.v0 / (VBASE * 1.05)
        self.A = net["Z"] * 15000 / (VBASE * VBASE) * u[grid.bus][None, :] / u[:, None]
        self.B = self.A[grid.bus]
        self.bus = real_form(self.A)
        self.base = pf_to_t(0.95)
        self.pump = pf_to_t(0.84)

    def solve(self, model, b, h):
        p, q = [np.array(c) / 100 for c in MODELS[model]]

        def injection(v):
            r = abs(v)
            hp = -np.polyval(p, r) + 1j * self.pump * np.polyval(q, r)
            return (b * (-1 + 1j * self.base) + h * hp) / (np.conj(v) * 15000)

        v = np.full(N, 1.05, complex)
        for _ in range(60):
            v = 1.05 + self.B @ injection(v)
        obs = 1.05 + self.A @ injection(v)
        require(np.max(abs(obs[self.ports] - v)) < 2e-14, "residual")
        r = abs(v)
        grad = (
            h
            * (-np.polyval(np.polyder(p), r) + 1j * self.pump * np.polyval(np.polyder(q), r))
            / (np.conj(v) * 15000)
        )
        x = grad * v.real / r - injection(v) / np.conj(v)
        y = grad * v.imag / r + 1j * injection(v) / np.conj(v)
        jac = np.block([[np.diag(x.real), np.diag(y.real)], [np.diag(x.imag), np.diag(y.imag)]])
        # Invert the primal voltage derivative, then differentiate the target.
        mat = real_form(self.B)
        response = jac @ np.linalg.solve(np.eye(2 * N) - mat @ jac, mat)

        def row(i):
            beta = obs[i].real * self.bus[i] + obs[i].imag * self.bus[i + vg.ROWS]
            return beta + beta @ response

        delta = (
            -np.polyval(p, r)
            + 1j * self.pump * np.polyval(q, r)
            - (self.ph == 1) * (-1 + 1j * self.base)
        ) / np.conj(v)
        return v, row, delta


def single_site(h, g, model, number, amount, tied=False):
    h.select(number)
    j = h.site
    if tied:
        share = 664876
        total = g.cap[j] * 0.378
        watts = total * share / UNIT
    else:
        share = Fraction(amount * 10 * UNIT**2, h.load[j] * K)
        watts = amount / 10
        total = g.cap[j] if g.ph[j] == 1 else watts
    h.mix(0, share, not tied)
    par = (h.weights(K), *MODELS[model])
    rect, _ = h.root(par)
    bounds, rows, _ = h.screen(rect, par)
    b = (g.ph == 1) * g.cap
    b[j] = total - watts
    heat = np.zeros(N)
    heat[j] = watts
    v, row, _ = g.solve(model, b, heat)
    count = 0
    for _ in range(4):
        test_interval(h.physical(rect), np.r_[v.real - 1, v.imag])
        dom = vg.polar(h.physical(rect))
        d = h.slopes(dom, par)
        left = np.ones(N, bool)
        for i in rows:
            w = adjoint(h, i, bounds, d)
            test_interval(w, row(i))
            count += 2 * N
            dirs, _ = signs(w, dom, j, *par[1:])
            left &= np.array(dirs) == np.where(g.ph == 1, -1, 1)
        more = False
        for k, (lo, hi) in enumerate(par[0]):
            if k != j and left[k] and hi > lo:
                t = hi if g.ph[k] == 1 else lo
                par[0][k] = (t, t)
                more = True
        if not more:
            break
        rect = contract(h, rect, par)
        bounds, lo, _ = h.screen(rect, par)
        rows = np.intersect1d(rows, lo)
    return count


def allocations(g, budget, ref, active, full):
    """Feasible one-site draws and two-site splits on each reduced face."""
    if not full:
        yield np.zeros(N)
    for j in sorted(active):
        heat = np.zeros(N)
        heat[j] = min(budget, g.cap[j])
        if full:
            heat[ref] += budget - heat[j]
        yield heat
    for j in sorted(active - {ref}):
        heat = np.zeros(N)
        heat[j] = min(budget / 2, g.cap[j])
        heat[ref] = budget - heat[j]
        yield heat


def shared(h, g, model, amount):
    h.model = model
    budget = amount * UNIT**2
    ref = X if model == "labels" else 34
    rect, _ = ordinary_face(h, budget)
    t = {X: budget // 2, Y: budget - budget // 2} if model == "labels" else {ref: budget}
    inv, _ = h.proposal(t)
    active = set(range(N))
    total = 0
    for step in range(4):
        rect = restrict(h, rect, h.clouds(rect, budget, active, step > 0), inv)
        keep = reduce_sites(h, rect, budget, active, ref)
        k = int(np.flatnonzero(h.ports == BUS)[0])
        volts = h.physical(rect)
        b = np.zeros((2, vg.ROWS * 2), dtype=vg.Z)
        b[:, [BUS, BUS + vg.ROWS]] = volts[:, [k, k + N]]
        end = volts[:, [k, k + N]].astype(object)
        end[:, 0] += S
        par = h.domain(budget, set(range(N)), active)
        d = h.slopes(vg.polar(volts), par)
        w = adjoint(h, BUS, b, d)
        st = state(w, d)
        price = h.injection_changes(rect)
        tests = []
        for j in sorted(active - {ref}):
            bound = transfer(h, w, st, end, price, ref, j) / S**2
            tests.append((j, bound, diff(h, end, st, ref, j)))
        for heat in allocations(g, amount / 100, ref, active, step > 0):
            v, row, change = g.solve(model, (g.ph == 1) * (g.cap - heat), heat)
            test_interval(volts, np.r_[v.real - 1, v.imag])
            exact = row(BUS)
            test_interval(w, exact)
            dv = exact[:N] * change.real + exact[N:] * change.imag
            require(dv[ref] < 0, "saturation sign")
            for j, bound, delta in tests:
                test_interval(delta, exact[[ref, ref + N]] - exact[[j, j + N]])
                require(dv[ref] - dv[j] <= bound + 2e-14, "transfer bound")
                require(j in keep or dv[ref] < dv[j], "elimination sign")
                total += 1
        active = keep
        if len(active) == 1 or (model == "labels" and active == {X, Y}):
            return total
    raise RuntimeError("unfinished reduction")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    g = Replay(args.archive)
    with TemporaryDirectory() as td:
        kernel = vg.compile_kernel(Path(td))
        h = Single(args.archive, kernel)
        require(
            np.array_equal(g.ph, h.ph)
            and np.array_equal(g.ports, h.ports)
            and np.allclose(g.cap, np.array(h.load) * 0.0152, atol=1e-9, rtol=0),
            "source",
        )
        count = sum(
            single_site(h, g, m, n, x) for m, table in LIMITS.items() for n, x in table.items()
        )
        count += single_site(h, g, "labels", 29, None, True)
        print("Single-site adjoint entries", count, flush=True)
        pool = Pool(args.archive, kernel)
        for model, cap in (("labels", 134030), ("nominal", 239230)):
            print(model, "transfer bounds", shared(pool, g, model, cap), flush=True)


if __name__ == "__main__":
    main()
