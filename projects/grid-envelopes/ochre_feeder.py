"""Feeder consequences of three heat-pump ZIP mappings. See OCHRE_FEEDER.md."""

import argparse
import tempfile
from fractions import Fraction as F
from itertools import product
from math import isqrt
from pathlib import Path

import numpy as np
import voltvar_day as vd
import voltvar_global as vg
from eu_case import require
from voltvar_global import ROWS, N, S, Z, polar, rounded, up

P = (72, -98, 126)
Q = (1478, -2371, 993)
C = (0, 0, 100)
MODELS = {"labels": (P, Q), "swapped": (Q, P), "nominal": (C, C)}
TAU = isqrt(184 * S * S) // 21  # sqrt(1 - .84^2)/.84, rounded down
SOURCE = 105 * S // 100
# Grid powers are in centiwatts, the multiplier in millionths.
UNIT = 10**6
DIV = 8


def numerator(z, a, b):
    return 2 * z[0] * a * b + z[1] * S * (a + b) + 2 * z[2] * S * S


def cloud_for(domain, weights, zp, zq):
    """Joint convex hull using tangents to reciprocal radius and to the unit circle."""
    points = []
    for (lo, hi, tl, th), (g0, g1) in zip(domain.T.tolist(), weights):
        pts = set()
        for a, b in ((lo, lo), (hi, hi), (lo, hi)):
            den = S * (a + b)
            p = -numerator(zp, a, b)
            q = numerator(zq, a, b)
            for g in (g0, g1):
                h = 100 * den * UNIT * vd.BASE
                require((abs(p) + abs(q)) * g <= 12 * h, "local rounding budget")
                for c, d in vg.circle(tl, th):
                    u = 2 * a * b * c // den - SOURCE
                    w = 2 * a * b * d // den
                    ir = g * (p * S * c - q * TAU * d) // (h * S)
                    ii = g * (p * S * d + q * TAU * c) // (h * S)
                    pts.add((u, w, ir, ii, 0))
        points.append(sorted(pts))
    sizes = np.array(list(map(len, points)), dtype=Z)
    v = np.zeros((N, max(sizes), 5), dtype=Z)
    for j, pts in enumerate(points):
        v[j, : len(pts)] = pts
    return v, sizes


def proposed(domain, weights, zp, zq):
    """Center Jacobian. Only used to propose multipliers."""
    lo, hi, a, b = domain / S
    r, t = (lo + hi) / 2, (a + b) / 2
    Zc, Ic, Pc = (-np.array(zp) + 1j * (TAU / S) * np.array(zq)) / 100
    g = np.array([x + y for x, y in weights]) / (2 * vd.BASE * UNIT)
    w = (1 + 1j * t) / np.hypot(1, t)
    v = Zc - Pc / r**2
    h = Zc + Ic / r + Pc / r**2
    dx = g * w * (w.real * v - 1j * w.imag * h)
    dy = g * w * (w.imag * v + 1j * w.real * h)
    return np.block([[np.diag(dx.real), np.diag(dy.real)], [np.diag(dx.imag), np.diag(dy.imag)]])


def parts(coeff, x, y, u, v, den):
    """Integer numerators for a ZIP vector in the real Jacobian."""
    minus, turn = S * S - u * v, (u + v) * S
    z0, z1, z2 = coeff
    # Shared denominator for the two complex derivatives.
    A = z0 * den
    B = z1 * S * (x + y)
    C = z2 * 4 * S * S
    real_x = A + 2 * B * u * v - C * minus
    imag_x = -B * turn - C * turn
    real_y = -B * turn - C * turn
    imag_y = A + 2 * B * S * S + C * minus
    return real_x, real_y, imag_x, imag_y


def jac(domain, weights, zp, zq):
    """Corner bounds after lifting s=1/r and t=tan(angle) to (s,s^2), (t,t^2)."""
    rows = []
    for (a, b, l, h), (g0, g1) in zip(domain.T.tolist(), weights):
        low = [100 * S] * 4
        high = [-100 * S] * 4
        for (x, y), (u, v), q in product(
            ((a, a), (a, b), (b, b)), ((l, l), (l, h), (h, h)), (TAU, TAU + 1)
        ):
            # s=S*(x+y)/(2*x*y), s^2=S^2/(x*y); t=(u+v)/(2*S), t^2=u*v/S^2
            plus = S * S + u * v
            den = 4 * x * y * plus

            a1, b1, c1, d1 = parts(zp, x, y, u, v, den)
            a2, b2, c2, d2 = parts(zq, x, y, u, v, den)
            nums = (-S * a1 - q * c2, -S * b1 - q * d2, -S * c1 + q * a2, -S * d1 + q * b2)
            den *= 100 * vd.BASE * UNIT
            for k, z in enumerate(nums):
                low[k] = min(low[k], z * (g1 if z < 0 else g0) // den)
                high[k] = max(high[k], up(z * (g0 if z < 0 else g1), den))
        require(all(-100 * S < l <= h < 100 * S for l, h in zip(low, high)), "Jacobian range")
        rows.append([low, high])
    return np.array(rows, dtype=Z).transpose(1, 2, 0)


class Heat(vd.Model):
    shift = SOURCE - S
    wire_angles = True
    low = 95 * S // 100

    def __init__(self, path, kernel):
        self.kernel = kernel
        self.A, self.ports, self.ph = vg.source_map(path, F(vd.BASE * 3 * 230**2, 100 * 416**2))
        self.B = self.A[np.r_[self.ports, self.ports + ROWS]]
        values, labels = vd.day(path)
        self.load = values[565].tolist()
        require(labels[565] == "09:26:00" and sum(self.load) == 5735800, "load data")
        self.tape = vg.Proposals()

    def weights(self, K, f=None):
        require(f is None or len(f) == N, "weight vector")
        return (
            [(0, p * K) for p in self.load]
            if f is None
            else [(p * int(t), p * int(t)) for p, t in zip(self.load, f)]
        )

    def prep(self, rect, params):
        domain = polar(self.physical(rect))
        cloud = cloud_for(domain, *params)
        return cloud, vg.approx_inverse(self.B, proposed(domain, *params))

    def slopes(self, domain, params):
        return jac(domain, *params)

    def extreme(self, cloud, cost, lam, low=False, **kwargs):
        # Scale the entire LP by DIV for the integer support kernel, including
        # the violation threshold. Floor that threshold, relaxing the condition.
        pts, lengths = cloud
        if "rhs" in kwargs:
            kwargs["rhs"] = kwargs["rhs"] // DIV
        bounds = vg.support(self, (pts // DIV, lengths), cost, lam, variable=False, **kwargs)
        require(np.all((-(1 << 55) < bounds) & (bounds < (1 << 55))), "support overflow")
        return DIV * bounds

    def low_planes(self, rows, angle):
        p, _ = super().low_planes(rows, angle)
        d = S - up(self.low * (isqrt(S * S + angle * angle) + 1), S)
        return p, np.full(len(rows), d, dtype=Z)

    def screen(self, rect, params):
        ranges, _, hi = super().screen(rect, params)
        lo = np.flatnonzero(ranges[0, :ROWS] <= self.low - S)
        return ranges, lo, hi

    def approx(self, params):
        weights, zp, zq = params
        f = np.array([u + v for u, v in weights]) / (2 * UNIT * vd.BASE)
        M = (self.B[:N, :N] + 1j * self.B[N:, :N]) / S
        h = (-np.array(zp) + 1j * (TAU / S) * np.array(zq)) / 100
        x = np.full(N, 1.05, complex)
        for _ in range(100):
            r = abs(x)
            j = f * np.polyval(h, r) / np.conj(x)
            nx = 1.05 + M @ j
            if max(abs(nx - x)) < 1e-13:
                break
            x = (nx + x) / 2
        return rounded(np.r_[x.real - 1, x.imag])

    def pass_box(self, K, model, floor, detail=False, guess=None, pinned=None):
        self.tape = vg.Proposals()
        self.low = floor * S // 100
        self.splits = 0
        params = (self.weights(K), *MODELS[model])
        rect, theta = self.root(params)
        require(np.all(rect[0] < 0) and np.all(rect[1] > 0), "zero solution")
        if pinned is not None:
            require(pinned in (0, 1), "LOAD29 fraction")
            w = params[0]
            t = self.load[28] * K * pinned
            w[28] = (t, t)
            for _ in range(7):
                rect = vg.intersect(rect, self.image(rect, params, self.B))
                require(np.all(rect[0] <= rect[1]), "empty pinned enclosure")
        ranges, lo, hi = self.screen(rect, params)
        if detail:
            print("Root", theta, len(lo), len(hi), flush=True)
        count = 0
        for rows, low in ((lo, True), (hi, False)):
            groups = {}
            for j in rows:
                refs = np.flatnonzero(self.ph == j % 3)
                ref = min(refs, key=lambda k: sum(abs(v) for v in (self.A[j] - self.B[k]).tolist()))
                groups.setdefault(ref, []).append(j)
            for ref, subset in groups.items():
                angle = None
                if low:
                    f = (K * (self.ph == self.ph[ref])).tolist()
                    if guess is not None and self.ph[ref] == 1:
                        f = guess
                    x = self.approx((self.weights(K, f), *params[1:]))
                    angle = int(x[N + ref]) * S // (S + int(x[ref]))
                count += self.cover(
                    rect, params, ranges.copy(), np.array(subset), ref, low, angle, detail
                )
        return theta, count

    def cover(self, rect, params, ranges, rows, ref, low, angle, detail, depth=0):
        # A fresh tangent to the low-voltage circle helps after a split.
        if depth and low and len(rows) == 1 and rows[0] == self.ports[ref]:
            angle = (
                (int(rect[0, ref + N]) + int(rect[1, ref + N]))
                * S
                // (2 * SOURCE + int(rect[0, ref]) + int(rect[1, ref]))
            )

        def split(box, wire, keep):
            require(depth < 8, "subdivision limit")
            self.splits += 1
            # Split a wide coordinate at a heavily loaded port.
            candidates = (28, 30, 47, 28 + N, 25, 25 + N) if low else (7, 25, 18, 31, 23)
            pos = max(candidates, key=lambda j: int(box[1, j] - box[0, j]) * self.load[j % N])
            a, b = map(int, box[:, pos])
            require(a + 1 < b, "unresolved one-unit segment")
            left, right = box.copy(), box.copy()
            left[1, pos] = right[0, pos] = (a + b) // 2
            return sum(
                self.cover(r, params, wire.copy(), keep, ref, low, angle, detail, depth + 1)
                for r in (left, right)
            )

        return super().group(
            rect,
            params,
            ranges,
            rows,
            ref,
            low,
            angle,
            detail,
            rounds=4 if depth == 0 else 2,
            subdivide=split,
        )

    def enclose(self, K, model, factors):
        require(len(factors) == N and min(factors) >= 0 and max(factors) <= K, "dispatch")
        box, theta = self.root((self.weights(K), *MODELS[model]))
        require(np.all(box[0] < 0) and np.all(box[1] > 0), "upper branch")
        exact = (self.weights(K, factors), *MODELS[model])
        for _ in range(18):
            box = vg.intersect(box, self.image(box, exact, self.B))
            require(np.all(box[0] <= box[1]), "empty point")
            if max(box[1] - box[0]) < 5000:
                break
        return vd.intervals(self.physical(self.image(box, exact, self.A))), theta


# Upper witnesses found by local search. Only the final rational settings matter.
# Arrays are in LOAD1, ..., LOAD55 order. A plus B means both are on.
TESTS = [
    ("labels", 95, 1459600, 1459800, "AB", {29: 360}, 639, "B"),
    ("swapped", 95, 1770000, 1770900, "B", {1: 1000, 3: 1000}, 899, "B"),
    ("nominal", 95, 1425200, 1425300, "AB", {29: 384}, 639, "B"),
    ("labels", 90, 2176000, 2178100, "AB", {29: 184, 31: 881}, 639, "B"),
    (
        "swapped",
        90,
        2110000,
        2110400,
        "B",
        {8: 109, 12: 907, 16: 1000, 17: 1000, 19: 653, 24: 15},
        839,
        "A",
    ),
    ("nominal", 90, 1786100, 1786200, "B", {}, 839, "A"),
]


def profile(h, K, phases, overrides):
    return [
        K * overrides.get(i, 1000 * int("ABC"[j] in phases)) // 1000 for i, j in enumerate(h.ph, 1)
    ]


def interval(pair):
    a, b = map(int, pair)
    return f"[{a // 10**4 / 10**9:.9f}, {up(b, 10**4) / 10**9:.9f}]"


def interior(h, path, points_only, crosscheck, detail):
    """Two entire faces can be safe with an unsafe point between them."""
    K = 1465000
    low = 95 * S // 100
    idx = (639 - 1) * 3 + 1
    if crosscheck:
        from eu_measured import MeasuredGrid, feeder, mp_check, pf_to_t

        net = feeder(path)
        g = MeasuredGrid(net, np.array(P) / 100, np.array(Q) / 100, base_t=pf_to_t(0.84))
        require(g.ph.tolist() == h.ph.tolist(), "phase numbering")

    for t in (0, 360, 1000):
        f = profile(h, K, "AB", {29: t})
        if not points_only and t in (0, 1000):
            theta, steps = h.pass_box(K, "labels", 95, detail, f, pinned=t // 1000)
            print(
                f"LOAD29 {t / 1000:g}: full face passes, theta {theta}, bounds {steps}", flush=True
            )
        obs, _ = h.enclose(K, "labels", f)
        if t == 360:
            require(obs[idx, 1] < low, "interior witness")
        else:
            require(np.all(obs[:, 0] > low) and np.all(obs[:, 1] < vg.LIMIT), "endpoint")
        print(f"LOAD29 {t / 1000:g}: 639B {interval(obs[idx])} pu", flush=True)
        if crosscheck:
            vmin, vmax, _, residual = mp_check(net, g, "1.465", np.array(f) / K, g.t, 0.95)
            for v, bounds in zip((vmin, vmax), (obs.min(axis=0), obs.max(axis=0))):
                require(
                    int(bounds[0]) < v * S < int(bounds[1]), "40-digit voltage outside enclosure"
                )
            require(residual < 1e-30, "point residual")
            print(f"  40-digit calculation min {float(vmin):.12f}, max {float(vmax):.12f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archive", type=Path)
    ap.add_argument("--points-only", action="store_true")
    ap.add_argument("--detail", action="store_true")
    ap.add_argument(
        "--crosscheck",
        action="store_true",
        help="Repeat LOAD29 points using eu_measured and mpmath",
    )
    args = ap.parse_args()
    with tempfile.TemporaryDirectory() as td:
        h = Heat(args.archive, vg.compile_kernel(Path(td)))
        for name, floor, lo, hi, phases, overrides, bus, phase in TESTS:
            key = f"{name} {floor / 100:.2f}"
            idx = (bus - 1) * 3 + "ABC".index(phase)
            fs = profile(h, hi, phases, overrides)
            obs, theta1 = h.enclose(hi, name, fs)
            require(obs[idx, 1] < floor * S // 100 or obs[idx, 0] > vg.LIMIT, "violation")
            print(
                key,
                "fails",
                hi / UNIT,
                "at",
                f"{bus}{phase}",
                interval(obs[idx]),
                "theta",
                theta1,
                flush=True,
            )
            if not args.points_only:
                guess = profile(h, lo, phases, overrides)
                theta, steps = h.pass_box(lo, name, floor, args.detail, guess)
                print(
                    key,
                    "passes",
                    lo / UNIT,
                    "theta",
                    theta,
                    "bounds",
                    steps,
                    "splits",
                    h.splits,
                    flush=True,
                )

        interior(h, args.archive, args.points_only, args.crosscheck, args.detail)

        # Identical physical dispatch in both directions of the decision change.
        for K in (1600000, 2150000):
            fs = profile(h, K, "B", {})
            for name in MODELS:
                obs, _ = h.enclose(K, name, fs)
                lo, hi = obs.min(axis=0), obs.max(axis=0)
                floor = (95 if K == 1600000 else 90) * S // 100
                passes = name == ("swapped" if K == 1600000 else "labels")
                if passes:
                    require(lo[0] > floor and hi[1] < vg.LIMIT, "phase-B dispatch")
                else:
                    require(lo[1] < floor or hi[0] > vg.LIMIT, "phase-B violation")
                r = interval(lo), interval(hi)
                print(name, "B only", K / UNIT, "min", r[0], "max", r[1], flush=True)


if __name__ == "__main__":
    main()
