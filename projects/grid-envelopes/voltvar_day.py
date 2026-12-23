"""IEEE LV day with fixed inverter ratings. See VOLTVAR_DAY.md."""

import argparse
import csv
import sys
import tempfile
import time
from fractions import Fraction as F
from itertools import pairwise, product
from math import isqrt
from pathlib import Path

import eu_case as ec
import numpy as np
import voltvar_global as vg
from eu_case import require
from voltvar_global import KNEES, ROWS, D, N, S, V, Z, polar, rounded, support, up

# All active and apparent power inputs are integer centiwatts or centivolt-amperes.
BASE = 1500000
RATING = 362917
PF_LO = isqrt(39 * S * S) // 19
PF_HI = PF_LO + 1
FAIL = {
    1: (567, 568, 620, 621, 622),
    2: (566, 567, 568, 620, 621),
    3: (566, 567, 620),
    4: (566, 567),
    5: (),
    15: (),
}
SPECIAL = FAIL[1]
NET = 300000


def day(path):
    profiles = []
    with ec.source(path) as z:
        shapes = {r["Name"]: r for r in ec.rows(z, "LoadShapes", 1)}
        times = None
        for row in ec.rows(z, "Loads", 2):
            shape = shapes[row["Yearly"]]
            require(
                shape["useactual"] == "TRUE" and row["kW"] == "1" and row["PF"] == "0.95",
                "review profiles",
            )
            prof = ec.rows(z, "Load Profiles/" + shape["File"][:-4])
            labels = [r["time"] for r in prof]
            if times is None:
                times = labels
            require(times == labels and len(times) == 1440, "inconsistent minute labels")
            values = [100000 * F(r["mult"]) for r in prof]
            require(
                all(x.denominator == 1 and 0 <= x <= BASE for x in values), "profile range or units"
            )
            profiles.append([int(x) for x in values])
    return np.array(profiles, dtype=Z).T, times


def cloud_for(domain, demand, p_lo, p_hi, rating, scale):
    """Exact centiwatt inputs. Only the PF coefficient is rounded before division."""
    groups = []
    for j, (lo, hi, tl, th) in enumerate(domain.T.tolist()):
        ends = [lo] + [r for r in KNEES if lo < r < hi] + [hi]
        radii = [(a, a) for a in ends] + list(pairwise(ends))
        pts = set()
        load = int(demand[j])
        for c, d in vg.circle(tl, th):
            for a, b in radii:
                den = a + b
                u = 2 * a * b * c // (den * S) - S
                w = 2 * a * b * d // (den * S)
                q = 54 * load * PF_LO + rating * (vg.droop(a) + vg.droop(b))
                for power in (int(p_lo[j]), int(p_hi[j])):
                    p = 54 * (power - load) * S
                    ir = (p * c - q * d) // (27 * scale * den)
                    ii = (p * d + q * c) // (27 * scale * den)
                    pts.add((u, w, ir, ii, 0))
        groups.append(sorted(pts))
    lengths = np.array(list(map(len, groups)), dtype=Z)
    cloud = np.zeros((N, max(lengths), 5), dtype=Z)
    for j, pts in enumerate(groups):
        cloud[j, : len(pts)] = pts
    return cloud, lengths


def propose(domain, demand, p_lo, p_hi, rating, scale):
    """Untrusted point approximation of the current Jacobian."""
    rl, rh, tl, th = domain / S
    t, r = (tl + th) / 2, (rl + rh) / 2
    e = (1 + 1j * t) / np.hypot(1, t)

    def val(x):
        return np.sign(x - 1) * np.clip((abs(x - 1) - 0.02) * (220 / 27), 0, 22 / 45)

    base = ((p_lo + p_hi) * 0.5 - demand * (1 - 1j * PF_LO / S)) / scale
    jm = -(base + 1j * rating / scale * val(r)) * e**2 / r**2
    adj = 1j * e * rating / scale * (val(rh) - val(rl)) / (r * np.maximum(1e-14, rh - rl))
    jr, ji = jm + adj * e.real, -1j * jm + adj * e.imag
    return np.block([[np.diag(jr.real), np.diag(ji.real)], [np.diag(jr.imag), np.diag(ji.imag)]])


def derivatives(domain, demand, p_lo, p_hi, rating, scale):
    # Freeze a droop piece. Endpoints in r, f, t, t**2 and PF cover the numerator.
    bounds = []
    for j, (lo, hi, tl, th) in enumerate(domain.T.tolist()):
        dl, dh = [100 * S] * 4, [-100 * S] * 4
        hmin, hmax = max(0, tl, -th) ** 2, max(-tl, th) ** 2
        load = int(demand[j])
        for a, b, alpha in zip((0,) + KNEES, KNEES + (2 * S,), (0, 1, 0, 1, 0)):
            x, y = max(lo, a), min(hi, b)
            if x > y:
                continue
            den0 = 27 * scale * x * x * (S * S + hmin)
            den1 = 27 * scale * y * y * (S * S + hmax)
            for r in (x, y):
                for f in (int(p_lo[j]) - load, int(p_hi[j]) - load):
                    p = 27 * S * f
                    kr = rating * alpha * 220 * r
                    for pf in (PF_LO, PF_HI):
                        q = 27 * load * pf + rating * vg.droop(r)
                        for t in (tl, th):
                            for h in (hmin, hmax):
                                A = -p * (S * S - h) + S * t * (2 * q - kr)
                                z = -2 * p * t * S - (S * S - h) * q
                                for k, u in enumerate((A, z - h * kr, z + S * S * kr, -A)):
                                    num = u * S * S
                                    dl[k] = min(dl[k], num // (den0 if num < 0 else den1))
                                    dh[k] = max(dh[k], up(num, den1 if num < 0 else den0))
        require(all(-100 * S < l <= h < 100 * S for l, h in zip(dl, dh)), "derivative")
        bounds.append([dl, dh])
    return np.array(bounds, dtype=Z).transpose(1, 2, 0)


class Model:
    # Port boxes store y = B j. A nonzero common shift is in grid units.
    # The normalized physical voltage is 1 + shift/S + y.
    shift = 0
    tolerance = 0
    wire_angles = False

    def physical(self, bounds):
        if not (self.shift or self.tolerance):
            return bounds
        bounds = bounds.copy()
        bounds[:, : bounds.shape[1] // 2] += self.shift + np.array(
            [[-self.tolerance], [self.tolerance]], dtype=Z
        )
        return bounds

    def __init__(self, path, kernel, width=1):
        require(1 <= width <= 1440, "window size")
        self.scale, self.width = BASE * width, width
        rating = RATING * width
        self.kernel, self.rating = kernel, rating
        self.A, self.ports, self.ph = vg.source_map(path, F(BASE, 100))
        self.B = self.A[np.r_[self.ports, self.ports + ROWS]]
        self.powers, self.times = day(path)
        require(self.powers.shape == (1440, N), "experiment range")
        prefix = np.cumsum(np.vstack([np.zeros((1, N), dtype=Z), self.powers]), axis=0)
        self.powers = prefix[width:] - prefix[:-width]
        self.times = self.times[: 1441 - width]
        self.tape = vg.Proposals()

    def params(self, minute, limit, net=True):
        require(1 <= minute <= len(self.times) and 0 <= limit <= RATING, "minute/limit")
        load = self.powers[minute - 1]
        upper = np.minimum(self.rating, limit * self.width + load * int(net))
        return load, np.zeros(N, dtype=Z), upper, self.rating, self.scale

    def prep(self, rect, params):
        domain = polar(self.physical(rect))
        cloud = cloud_for(domain, *params)
        cloud[0][:, :, 0] -= self.shift
        inv = vg.approx_inverse(self.B, propose(domain, *params))
        return cloud, inv

    @staticmethod
    def offset(cloud, x):
        if not x:
            return cloud
        points, sizes = cloud
        copy = points.copy()
        copy[:, :, 0] -= x
        return copy, sizes

    def extreme(self, cloud, cost, lam, low=False, **kwargs):
        # An uncertain common source moves every local equality by the
        # same offset. The sum of local support functions is convex in it.
        def evaluate(x):
            args = kwargs.copy()
            if "rhs" in args:
                args["rhs"] = args["rhs"] + (x if low else -x)
            return support(self, self.offset(cloud, x), cost, lam, variable=False, **args)

        if self.tolerance:
            return np.maximum(evaluate(-self.tolerance), evaluate(self.tolerance))
        return evaluate(0)

    def image(self, rect, params, costs, verify=False):
        cloud, inv = self.prep(rect, params)
        lam = rounded((costs / S) @ inv)
        if verify:
            norm = np.sum(np.abs(lam / S), axis=1, keepdims=True)
            lam = rounded(lam / S / np.maximum(1, norm / 0.995))
        high = self.extreme(cloud, costs, lam)[0]
        low = -self.extreme(cloud, -costs, -lam)[0]
        if verify:
            require(max(sum(abs(x) for x in row) for row in lam.tolist()) < S, "singular map")
        return np.array([low, high])

    def slopes(self, domain, params):
        return derivatives(domain, *params)

    def root(self, params):
        rect = S // 100 * np.array([[-14] * N + [-13] * N, [15] * D], dtype=Z)
        for step in range(7):
            rect = self.image(rect, params, self.B)
            rect[0] -= S // 4000
            rect[1] += S // 4000
        new = self.image(rect, params, self.B, True)
        require(np.all(new[0] > rect[0]) and np.all(new[1] < rect[1]), "self map")
        theta = vg.weighted_comparison(self.B, *self.slopes(polar(self.physical(rect)), params))
        return rect, theta

    def screen(self, rect, params):
        ranges = self.physical(self.image(rect, params, self.A))
        l, h = ranges
        lo = np.flatnonzero(l[:ROWS] <= -S // 10)
        hi = np.array(
            [
                i
                for i in range(ROWS)
                if (S + int(h[i])) ** 2 + max(-int(l[i + ROWS]), int(h[i + ROWS])) ** 2
                >= vg.LIMIT**2
            ],
            dtype=int,
        )
        require(np.all(l[:ROWS] > -S), "voltage sign")
        return ranges, lo, hi

    def point(self, params):
        load, _, p, rating, scale = params
        x = np.ones(N, complex)
        M = (self.B[:N, :N] + 1j * self.B[N:, :N]) / S
        for _ in range(100):
            v = abs(x)
            q = np.sign(v - 1) * np.clip((abs(v - 1) - 0.02) * (220 / 27), 0, 22 / 45)
            j = ((p - load) + 1j * (rating * q + load * PF_LO / S)) / scale / x.conj()
            xn = 0.5 * (x + 1 + self.shift / S + M @ j)
            if max(abs(xn - x)) < 1e-14:
                break
            x = xn
        return rounded(np.r_[x.real - 1, x.imag])

    def low_planes(self, rows, angle):
        require(abs(angle) < S, "projection angle")
        planes = np.array(
            [
                [-int(x) - angle * int(y) // S for x, y in zip(self.A[j], self.A[j + ROWS])]
                for j in rows
            ],
            dtype=Z,
        )
        d = S - up(9 * (isqrt(S * S + angle * angle) + 1), 10)
        return planes, np.full(len(rows), d, dtype=Z)

    def group(
        self, rect, params, ranges, rows, ref, low, angle=None, detail=False,
        *, rounds=24, subdivide=None,
    ):
        count = 0
        cost = np.vstack([self.B, -self.B])
        for step in range(rounds):
            cloud, inv = self.prep(rect, params)
            p, d = (
                self.low_planes(rows, angle)
                if low
                else vg.planes_for(self.A, ranges, rows, vg.LIMIT)
            )
            d = d + (self.shift if low else -self.shift)
            if self.ports[ref] in rows:
                ix = list(rows).index(self.ports[ref])
            elif low:
                ix = int(np.argmin(ranges[0, rows]))
            else:
                ix = int(np.argmax(ranges[1, rows]))
            self.tape.start(self.B, self.offset(cloud, -self.tolerance if low else self.tolerance))
            while True:
                try:
                    cand = self.tape.primary(p[ix], False)
                except ValueError:
                    cand = bounded(self.tape.solver, p[ix])
                shift = rounded((p - p[ix]) / S @ inv)
                score = self.extreme(
                    cloud,
                    np.zeros((1, D), dtype=Z),
                    cand[None, :],
                    planes=p,
                    rhs=d,
                    shift=shift,
                    gamma=np.array([S], dtype=Z),
                    low=low,
                )[:, 0]
                # Near the limiting 639B dispatch, the LP becomes ill-conditioned.
                # Also try the adjoint at a candidate corner. Both scores are
                # independent integer upper bounds for the same target.
                if low and len(rows) == 1 and step >= 4 and ref == 34 and not self.shift:
                    use = dispatch(self, params[2])
                    exact = (params[0], use, use, self.rating, self.scale)
                    center = self.point(exact)
                    near = polar(np.array([center - S // 10**7, center + S // 10**7]))
                    alt = rounded((p[ix] / S) @ vg.approx_inverse(self.B, propose(near, *exact)))
                    score = np.minimum(
                        score,
                        support(
                            self,
                            cloud,
                            np.zeros((1, D), dtype=Z),
                            alt[None, :],
                            planes=p,
                            rhs=d,
                            shift=shift,
                            gamma=np.array([S], dtype=Z),
                            variable=False,
                        )[:, 0],
                    )
                keep = score >= 0
                if detail:
                    print(
                        "  ",
                        ref + 1,
                        "low" if low else "high",
                        step,
                        len(rows),
                        keep.sum(),
                        int(rows[ix]),
                        round(max(score) * V / S, 9),
                        flush=True,
                    )
                count += 1
                if not keep.any():
                    return count
                if keep[ix]:
                    break
                rows, p, d = rows[keep], p[keep], d[keep]
                ix = int(np.argmax(score[keep]))
            wires = self.wire_angles and not low and step >= 1 and keep.sum() <= 10
            if wires:
                # A limiting phase can lie between customer ports. Bound the
                # imaginary component directly under the violation condition.
                a = self.A[rows[keep] + ROWS]
                cost = np.vstack([self.B, -self.B, a, -a])
            # Reuse the previous multipliers on tiny conditional boxes.
            # They remain valid because the support is evaluated afresh.
            if not (low and ref == 34 and step >= 4 and len(rows) == 1 and not self.shift):
                lam, gamma = self.tape.secondary(
                    p[ix], d[ix] - self.tolerance, cost, np.zeros(len(cost), dtype=Z)
                )
            trace = self.extreme(
                cloud,
                cost,
                lam,
                planes=p[keep],
                rhs=d[keep],
                shift=shift[keep],
                gamma=gamma,
                low=low,
            )
            bounds = trace.max(axis=0)
            rows = rows[keep]
            rect = vg.intersect(rect, np.array([-bounds[D : 2 * D], bounds[:D]]))
            if (rect[0] > rect[1]).any():
                return count
            if wires:
                n = len(rows)
                axis = rows + ROWS
                image = np.array([-bounds[-n:], bounds[2 * D : 2 * D + n]])
                ranges[:, axis] = vg.intersect(ranges[:, axis], image)
                require(np.all(ranges[0, axis] <= ranges[1, axis]), "wire angle bounds")
            if not low:
                delta = self.image(rect, params, self.A[rows + ROWS] - self.B[ref + N])
                new = delta + rect[:, ref + N, None]
                ranges[:, rows + ROWS] = vg.intersect(ranges[:, rows + ROWS], new)
        if subdivide is not None:
            # Remaining rows can still violate in the contracted port box.
            # The callback must prove both halves of its partition.
            return count + subdivide(rect, ranges, rows)
        raise RuntimeError("unresolved group")

    def branch(self, minute, params, ceiling=NET):
        # Use one solution branch for all sublimits of this ceiling.
        full = self.params(minute, ceiling)
        require(
            np.array_equal(full[0], params[0])
            and np.all((0 <= params[1]) & (params[1] <= params[2]) & (params[2] <= full[2]))
            and params[3:] == full[3:],
            "sub-box",
        )
        rect, theta = self.root(full)
        if not (np.array_equal(full[2], params[2]) and np.all(params[1] == 0)):
            for _ in range(7):
                rect = vg.intersect(rect, self.image(rect, params, self.B))
                require(np.all(rect[0] <= rect[1]), "contracted box")
        return rect, theta

    def check(self, minute, limit, net=True, detail=False, params=None):
        self.tape = vg.Proposals()
        if params is None:
            params = self.params(minute, limit, net)
        rect, theta = self.branch(minute, params, limit if self.shift else max(NET, limit))
        ranges, lo, hi = self.screen(rect, params)
        if detail:
            print(
                "minute",
                minute,
                "limit",
                limit / 100,
                "net" if net else "gross",
                "theta",
                theta,
                "low/high left",
                len(lo),
                len(hi),
                flush=True,
            )
        count = 0
        for roots, rows, low in [
            (((54, 28), (52,), (42,)), hi, False),
            (((54, 28), (34, 52), (42,)), lo, True),
        ]:
            groups = {}
            for j in rows:
                ref = min(
                    roots[j % 3],
                    key=lambda k: sum(abs(v) for v in (self.A[j] - self.B[k]).tolist()),
                )
                groups.setdefault(ref, []).append(j)
            require(sum(map(len, groups.values())) == len(rows), "group coverage")
            for ref, subset in groups.items():
                angle = None
                if low:
                    usage = params[2] * (self.ph != self.ph[ref])
                    if self.ph[ref] == 1:
                        usage = dispatch(self, params[2])
                    if (
                        self.width == 1
                        and minute == 568
                        and ref == 34
                        and limit < NET
                        and not self.shift
                    ):
                        usage = example(params[2], self.ph, net)
                    point = self.point((params[0], usage, usage, self.rating, self.scale))
                    angle = int(point[N + ref]) * S // (S + int(point[ref]))
                count += self.group(
                    rect, params, ranges.copy(), np.array(subset), ref, low, angle, detail
                )
        return (
            self.width,
            minute,
            self.times[minute - 1],
            str(F(int(params[0].sum()), 100 * self.width)),
            F(int(limit), 100),
            "net" if net else "gross",
            theta,
            len(lo),
            len(hi),
            count,
        )


def example(upper, ph, net):
    p = upper * (ph == 0)
    p[[17, 32]] = upper[[17, 32]]
    p[18] = int(upper[18]) * (2773 if net else 4037) // 10000
    return p


def bounded(solver, p):
    # A previous conditional step can exclude the whole mixture polytope.
    # Use bounded multipliers in that case, still checked by integer support.
    import scipy.sparse as sp
    from scipy.optimize import linprog

    y = solver.Y
    h = solver.X - sp.csr_matrix(solver.mat / S) @ y
    k = sp.hstack([solver.A.T, h.T], format="csr")
    result = linprog(
        np.r_[np.ones(N), np.zeros(D)],
        A_ub=-k,
        b_ub=-(p / S @ y),
        bounds=[(None, None)] * N + [(-1, 1)] * D,
    )
    require(result.success, "bounded multipliers")
    return rounded(result.x[N:])


def intervals(bounds):
    """All magnitude intervals, normalized and outward rounded."""
    low, high = bounds.tolist()
    result = []
    for j in range(len(low) // 2):
        a, c = S + low[j], S + high[j]
        b, d = low[j + len(low) // 2], high[j + len(low) // 2]
        require(0 < a <= c and b <= d, "positive real")
        result.append((isqrt(a * a + max(0, b, -d) ** 2), isqrt(c * c + max(-b, d) ** 2) + 1))
    return np.array(result, dtype=Z)


def enclosure(sim, params, root, usage, bus=None):
    """Contract the certified branch for the given dispatch."""
    require(
        usage.dtype == Z
        and usage.shape == (N,)
        and np.all((usage >= params[1]) & (usage <= params[2])),
        "dispatch outside limits",
    )
    exact = (params[0], usage, usage, sim.rating, sim.scale)
    y = root
    for step in range(15):
        y = vg.intersect(y, sim.image(y, exact, sim.B))
        require(np.all(y[0] <= y[1]), "empty witness box")
        if max(y[1] - y[0]) < 4000:
            break
    obs = sim.A if bus is None else sim.A[[bus, ROWS + bus]]
    return intervals(sim.physical(sim.image(y, exact, obs)))


def display(bounds):
    a, b = map(int, bounds)
    return f"[{a * V * 10**7 // S / 1e7:.7f}, {up(b * V * 10**7, S) / 1e7:.7f}]"


def dispatch(sim, upper):
    # Each A home, and just two C homes, at its own allowed maximum.
    p = upper * (sim.ph == 0)
    p[[17, 32]] = upper[[17, 32]]
    require(np.count_nonzero(p) == 23, "changed phase assignment")
    return p


def checked_failure(sim, params, box, p, bus, label):
    w = enclosure(sim, params, box, p, bus)[0]
    require(int(w[1]) * V < 207 * S, "low voltage not proved")
    print(label, f"{bus // 3 + 1}{'ABC'[bus % 3]} {display(w)} V", flush=True)


def failures(path, kernel):
    sim = Model(path, kernel)
    for minute in SPECIAL:
        params = sim.params(minute, 300000)
        box, _ = sim.root(params)
        bus = sim.ports[34 if minute <= 568 else 52]
        checked_failure(sim, params, box, dispatch(sim, params[2]), bus, f"minute {minute}")
        if minute in (567, 568, 620):
            only_a = params[2] * (sim.ph == 0)
            checked_failure(sim, params, box, only_a, bus, "  A only")
        patterns = list(product((0, 1), repeat=3)) if minute in (621, 622) else [(1, 1, 1)]
        lo, hi = 2 * S, 0
        for pattern in patterns:
            p = params[2] * np.array(pattern, dtype=Z)[sim.ph]
            b = enclosure(sim, params, box, p)
            lo, hi = min(lo, int(min(b[:, 0]))), max(hi, int(max(b[:, 1])))
        require(lo * V >= 207 * S and hi * V <= 253 * S, "phase-pattern failure")
        print(f"  {len(patterns)} pattern(s) within {display((lo, hi))} V")
    for net, cap in ((True, 187413), (False, 210845)):
        params = sim.params(568, cap, net)
        box, _ = sim.branch(568, params)
        p = example(params[2], sim.ph, net)
        desc = f"{'net' if net else 'gross'} {cap / 100} W, LOAD19 at {int(p[18]) / 100} W"
        checked_failure(sim, params, box, p, sim.ports[34], desc)
    for width in (2, 3, 4):
        averaged = Model(path, kernel, width)
        for start in FAIL[width]:
            params = averaged.params(start, NET)
            box, _ = averaged.root(params)
            p = dispatch(averaged, params[2])
            if width == 4 and start == 567:
                p[18] = params[2][18]
            bus = averaged.ports[34 if start <= 568 else 52]
            checked_failure(averaged, params, box, p, bus, f"{width}-min mean from {start}")
    # Same total customer energy as five separate minute dispatches.
    averaged = Model(path, kernel, 5)
    params = averaged.params(566, 300000)
    box, _ = averaged.root(params)
    p = sum(dispatch(sim, sim.params(n, 300000)[2]) for n in range(566, 571))
    b = enclosure(averaged, params, box, p, sim.ports[34])[0]
    require(int(b[0]) * V > 207 * S, "mean example")
    print("5-min mean of loads AND dispatches, 566-570, 639B", display(b), "V")

    fixed = np.min([dispatch(sim, sim.params(n, NET)[2]) for n in range(566, 571)], axis=0)
    for n in range(566, 571):
        params = sim.params(n, NET)
        box, _ = sim.root(params)
        b = enclosure(sim, params, box, fixed, sim.ports[34])[0]
        print(f"fixed W at minute {n} 639B", display(b), "V")
        if n == 568:
            require(int(b[1]) * V < 207 * S, "fixed output")
    params = averaged.params(566, NET)
    box, _ = averaged.root(params)
    b = enclosure(averaged, params, box, fixed * 5, sim.ports[34])[0]
    require(int(b[0]) * V > 207 * S, "fixed mean")
    print("5-min mean of loads at fixed output, 566-570, 639B", display(b), "V")


def tasks(mode):
    if mode == "critical":
        yield (1, 568, 187412, True)
        yield (1, 568, 210844, False)
        yield (5, 566, NET, True)
        return
    width = int(mode)
    for minute in range(1, 1442 - width, width if width == 15 else 1):
        if width == 1:
            limit = 187412 if minute == 568 else (250000 if minute in SPECIAL else NET)
            yield width, minute, limit, True
            if minute == 568:
                yield width, minute, 210844, False
        elif minute not in FAIL[width]:
            yield width, minute, NET, True


def sweep(path, kernel, mode, detail):
    start = time.monotonic()
    report = csv.writer(sys.stdout, lineterminator="\n")
    report.writerow(
        [
            "width",
            "start",
            "time",
            "mean_demand_W",
            "limit_W",
            "type",
            "theta",
            "low_candidates",
            "high_candidates",
            "projections",
        ]
    )
    sim = None
    for i, (width, n, limit, net) in enumerate(tasks(mode), 1):
        if sim is None or sim.width != width:
            sim = Model(path, kernel, width)
        result = sim.check(n, limit, net, detail)
        report.writerow(result)
        sys.stdout.flush()
        if i % 100 == 0:
            print(mode, i, round(time.monotonic() - start, 1), file=sys.stderr, flush=True)
    print(
        "PASS",
        mode,
        i,
        "safe boxes",
        round(time.monotonic() - start, 1),
        "s",
        file=sys.stderr,
        flush=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    modes = [str(x) for x in FAIL]
    parser.add_argument(
        "--mode",
        choices=["critical", "examples", "all"] + modes,
        default="critical",
        help="Use a numbered mode for a full sweep of passing cases at that width in minutes.",
    )
    parser.add_argument("--detail", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as td:
        kernel = vg.compile_kernel(td)
        if args.mode in ("examples", "critical", "all"):
            failures(args.zip, kernel)
        if args.mode != "examples":
            for mode in modes if args.mode == "all" else [args.mode]:
                sweep(args.zip, kernel, mode, args.detail)
