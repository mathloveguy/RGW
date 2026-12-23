"""Voltage-secure export allocation on the IEEE LV day. See VOLTVAR_ALLOCATION.md."""

import argparse
import tempfile
from pathlib import Path

import highspy as hs
import numpy as np

import voltvar_global as vg
from eu_case import require
from voltvar_day import BASE, NET, RATING, SPECIAL, Model, cloud_for
from voltvar_global import ROWS, D, N, S, Z, polar, rounded, up


def spending(domain, load, lower, upper, rating, scale):
    """Fifth column underestimates (upper - P)/scale."""

    def fixed(p):
        return cloud_for(domain, load, p, p, rating, scale)

    (left, ll), (right, rr) = fixed(lower), fixed(upper)
    groups = []
    for i in range(N):
        l = left[i, : ll[i]]
        l[:, 4] = int(upper[i] - lower[i]) * S // scale
        groups.append(l if lower[i] == upper[i] else np.vstack([l, right[i, : rr[i]]]))
    lens = np.array(list(map(len, groups)), dtype=Z)
    a = np.zeros((N, max(lens), 5), dtype=Z)
    for i, g in enumerate(groups):
        a[i, : len(g)] = g
    return a, lens


class Bounds(vg.Relaxation):
    def budget(self, limit):
        self.h.addRow(
            -hs.kHighsInf, limit / S, len(self.cols), self.indices[: len(self.cols)], self.f
        )

    def solve(self, c, alpha=0, with_budget=False):
        a = np.r_[-alpha * self.f, c / S]
        self.h.changeColsCost(self.width, self.indices, a)
        self.h.run()
        require(
            self.h.getModelStatus() == hs.HighsModelStatus.kOptimal,
            f"proposal {self.h.getModelStatus()}",
        )
        y = self.h.getSolution().row_dual
        lam = rounded(np.array(y[N + D : N + 2 * D]))
        g = max(0, round(-y[N + 2 * D] * S))
        b = max(0, round(y[-1] * S)) if with_budget else 0
        return list(map(int, lam)) + [g, b]


def bound(B, local, plane, rhs, cost, proposal, alpha=0, limit=0):
    """Integer upper bound on c.J - alpha * sum(shares)."""
    cloud, nv = local
    # Python integers for all products and sums, including the final ceiling.
    P = np.array(proposal, dtype=object)
    L = P[:, :D]
    gamma, beta = P[:, D:].T
    require(min(gamma) >= 0 and min(beta) >= 0, "dual sign")
    require(all(isinstance(x, int) for x in P.flat), "multipliers")
    C = cost.astype(object) * S + gamma[:, None] * plane.astype(object) + L @ B.astype(object)
    error = 2 * S + 3 * gamma + np.sum(abs(L), axis=1)
    out = (beta * int(limit) - gamma * int(rhs)) * S
    out += 32 * (np.sum(abs(C), axis=1) + np.sum(abs(L), axis=1) * S) + D * 2 * S * error
    for i in range(N):
        A = np.stack(
            [-L[:, i] * S, -L[:, i + N] * S, C[:, i], C[:, i + N], -(beta + alpha * S) * S], axis=1
        )
        out += (A @ cloud[i, : nv[i]].astype(object).T).max(axis=1)
    require(all(isinstance(x, int) for x in out), "bound type")
    return np.array([up(t, S * S) for t in out], dtype=Z)


def necessary(sim, minute, ceiling, ref, extra, budget):
    """Assume a safe allocation that loses at most budget centiwatts."""
    full = sim.params(minute, ceiling)
    load, _, u, rating, scale = full
    require(scale == BASE and sim.width == 1, "single minute")
    # A feasible dispatch for every candidate allocation. On the selected
    # homes use every watt allowed and on all other homes choose zero.
    upper = u * (sim.ph == 0)
    take = np.array(extra) - 1
    upper[take] = u[take]
    lower = np.minimum(load, upper)
    params = load, lower, upper, rating, scale
    rect, theta = sim.root(full)
    if ceiling > NET:
        # Solutions under the original 3 kW cap remain on the same branch.
        old = sim.params(minute, NET)
        subset, _ = sim.root(old)
        for _ in range(10):
            subset = vg.intersect(subset, sim.image(subset, old, sim.B))
        require(
            np.all(subset[0] <= subset[1]) and np.array_equal(subset, vg.intersect(subset, rect)),
            "branch agreement",
        )
    for _ in range(8):
        rect = vg.intersect(rect, sim.image(rect, params, sim.B))
        require(np.all(rect[0] <= rect[1]), "dispatch restriction")
    sel = sim.ports[ref]
    limit = up(budget * S, BASE)
    print(
        f"minute {minute} ceiling {ceiling / 100:.2f} W, theta {theta}, test loss <= {budget / 100:.2f} W"
    )
    cost = np.vstack([sim.B, -sim.B])
    for step in range(12):
        local = spending(polar(rect), *params)
        # The chosen port must reach 207 V. Get its outer linear condition
        # by the same circle chord as for an upper-voltage violation.
        ran = np.zeros((2, 2 * ROWS), dtype=Z)
        ran[:, sel] = rect[:, ref]
        ran[:, sel + ROWS] = rect[:, N + ref]
        p, d = vg.planes_for(sim.A, ran, [sel], 9 * S // 10)
        lp = Bounds(sim.B, local)
        lp.condition(p[0], d[0])
        zero = np.zeros((1, D), dtype=Z)
        guess = lp.solve(zero[0], alpha=1)
        v = bound(sim.B, local, p[0], d[0], zero, [guess], alpha=1)[0]
        minimum = -int(v) * BASE
        print(
            f"  step {step}, necessary loss under hypothesis >= {minimum * 10**6 // (S * 100) / 1e6:.6f} W",
            flush=True,
        )
        if minimum > budget * S:
            print(f"PASS loss must exceed {budget / 100:.2f} W")
            return
        lp.budget(limit)
        proposals = [lp.solve(c, with_budget=True) for c in cost]
        res = bound(sim.B, local, p[0], d[0], cost, proposals, limit=limit)
        rect = vg.intersect(rect, np.stack([-res[D:], res[:D]]))
        if np.any(rect[0] > rect[1]):
            print(f"PASS empty box, loss must exceed {budget / 100:.2f} W")
            return
    raise RuntimeError("no loss certificate")


def allocation(sim, minute, ceiling, overrides, detail):
    load, z, u, r, t = sim.params(minute, ceiling)
    old = int(u.sum())
    cap = np.full(N, ceiling, dtype=Z)
    for home, watts in overrides.items():
        cap[home - 1] = watts
    require(np.all((0 <= cap) & (cap <= ceiling)), "limit")
    u = np.minimum(r, cap + load)
    effective = int(np.maximum(0, u - load).sum())
    loss = old - int(u.sum())
    print(f"minute {minute}, ceiling {ceiling / 100:.2f} W, custom net limits in cW {overrides}")
    sim.check(minute, ceiling, params=(load, z, u, r, t), detail=detail)
    print(f"PASS positive net sum {effective / 100:.2f} W, loss {loss / 100:.2f} W", flush=True)
    return loss, effective


def run(path, mode, detail):
    with tempfile.TemporaryDirectory() as td:
        sim = Model(path, vg.compile_kernel(td))
        if mode in ("all", "necessary"):
            necessary(sim, 568, NET, 34, [18, 33], 1413433)
            necessary(sim, 568, RATING, 34, [18, 33], 2202548)
            necessary(sim, 567, NET, 34, [18, 19, 33], 450000)
            necessary(sim, 620, NET, 52, [39, 42, 43, 47], 430000)
        if mode in ("all", "solutions"):
            shared = {25: 0, 29: 0, 30: 0, 31: 0, 34: 86566}
            for m in SPECIAL:
                loss, total = allocation(sim, m, NET, shared, detail)
                require(loss == 1413434, "common cost")
                if m == 568:
                    require(total == 13081519, "baseline net")
            raised = {20: 236670, 22: 0, 25: 0, 29: 0, 30: 0, 31: 0, 34: 0}
            loss, total = allocation(sim, 568, RATING, raised, detail)
            require((loss, total) == (2202549, 14269852), "redistribution")
            for m, homes in [(567, (29, 31)), (620, (52, 55)), (621, (55,)), (622, (55,))]:
                allocation(sim, m, NET, dict.fromkeys(homes, 0), detail)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("--mode", choices=["all", "necessary", "solutions"], default="all")
    parser.add_argument("--detail", action="store_true")
    args = parser.parse_args()
    run(args.zip, args.mode, args.detail)
