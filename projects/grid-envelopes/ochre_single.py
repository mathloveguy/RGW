"""One mixed load on the IEEE feeder. See OCHRE_SINGLE.md and ochre_limits.py."""

from itertools import product
from math import isqrt

import numpy as np
import voltvar_day as vd
import voltvar_global as vg
from eu_case import require
from ochre_feeder import SOURCE, TAU, UNIT, C, Heat, N, S, Z, numerator, parts, up

STD = isqrt(39 * S * S) // 19
K = 1520000
DEN = vd.BASE * UNIT * UNIT


class Single(Heat):
    """Vertex sets carry real demand at nominal voltage for the two component laws."""

    site = 28

    def select(self, number):
        require(1 <= number <= N, "LOAD number")
        self.site = number - 1
        return self

    def mix(self, left, right, independent=False):
        # Fractions in millionths. For independent demand the upper limit
        # applies to nameplate watts, not the current total dispatch.
        require(0 <= left <= right <= UNIT and (left == 0 or not independent), "mix")
        self.left, self.right, self.independent = left, right, independent
        return self

    def weights(self, k, f=None):
        require(k == K, "benchmark scale")
        if f is None:
            return super().weights(k)
        require(len(f) == N, "load vector")
        out = []
        for rated, factor in zip(self.load, f):
            w = rated * factor
            require(w == int(w), "inexact load")
            out.append((int(w), int(w)))
        return out

    def vertices(self, weights):
        """(ordinary, ASHP) powers, scaled by UNIT twice. Only the selected site can vary its mix."""
        out = []
        for i, (lo, hi) in enumerate(weights):
            if i != self.site:
                row = [(g * UNIT, 0) for g in (lo, hi)]
            elif self.independent:
                cap = self.load[i] * K * self.right
                # The sloping edge hits the pump cap at total == cap.
                row = [(g * UNIT, 0) for g in (lo, hi)]
                for total in (lo * UNIT, hi * UNIT, cap):
                    if lo * UNIT <= total <= hi * UNIT:
                        heat = min(total, cap)
                        row.append((total - heat, heat))
            else:
                row = [(g * (UNIT - a), g * a) for g in (lo, hi) for a in (self.left, self.right)]
            require(
                all(int(a) == a and int(b) == b and a >= 0 and b >= 0 for a, b in row),
                "inexact vertex",
            )
            out.append(sorted({(int(a), int(b)) for a, b in row}))
        return out

    def prep(self, rect, params):
        # V and the two currents share a direction and a reciprocal radius.
        # Round only after combining the two power contributions.
        domain = vg.polar(self.physical(rect))
        weights, zp, zq = params
        menu = self.vertices(weights)
        cloud = []
        for (lo, hi, tl, th), options in zip(domain.T.tolist(), menu):
            pts = set()
            arc = vg.circle(tl, th)
            for a, b in ((lo, lo), (hi, hi), (lo, hi)):
                den = S * (a + b)
                base = numerator(C, a, b)
                hp = numerator(zp, a, b)
                hq = numerator(zq, a, b)
                bound = 100 * den * DEN
                for normal, heat in options:
                    p = -(normal * base + heat * hp)
                    q = normal * STD * base + heat * TAU * hq
                    require(
                        2 * abs(normal) * abs(base) + abs(heat) * (abs(hp) + abs(hq)) <= 12 * bound,
                        "rounding budget",
                    )
                    for c, d in arc:
                        u = 2 * a * b * c // den - SOURCE
                        w = 2 * a * b * d // den
                        ir = (p * S * c - q * d) // (bound * S)
                        ii = (p * S * d + q * c) // (bound * S)
                        pts.add((u, w, ir, ii, 0))
            cloud.append(sorted(pts))
        sizes = np.array([len(v) for v in cloud], dtype=Z)
        pts = np.zeros((N, max(sizes), 5), dtype=Z)
        for i, v in enumerate(cloud):
            pts[i, : len(v)] = v
        jac = self.predict(domain, params)
        return (pts, sizes), vg.approx_inverse(self.B, jac)

    def slopes(self, domain, params):
        weights, zp, zq = params
        # Differentiate at fixed dispatch. Tau is enclosed by adjacent
        # integers for each law. The two scalar ZIP derivatives use the
        # same lifted radius and angle. See ochre_feeder.parts.
        bounds = []
        for (a, b, l, h), options in zip(domain.T.tolist(), self.vertices(weights)):
            rows = []
            for (x, y), (u, v) in product(((a, a), (a, b), (b, b)), ((l, l), (l, h), (h, h))):
                den = 4 * x * y * (S * S + u * v)
                m = parts(C, x, y, u, v, den)
                p = parts(zp, x, y, u, v, den)
                q = parts(zq, x, y, u, v, den)
                for normal, heat in options:
                    real = [-S * (normal * z + heat * t) for z, t in zip(m, p)]
                    for tn in (STD, STD + 1) if normal else (STD,):
                        for th in (TAU, TAU + 1) if heat else (TAU,):
                            z = [tn * normal * r + th * heat * s for r, s in zip(m, q)]
                            rot = (-z[2], -z[3], z[0], z[1])
                            vals = [r + t for r, t in zip(real, rot)]
                            d = 100 * DEN * den
                            rows.append(([x // d for x in vals], [up(x, d) for x in vals]))
            require(all(abs(v) < 100 * S for r in rows for row in r for v in row), "slope range")
            bounds.append(
                [
                    [min(t) for t in zip(*(p[0] for p in rows))],
                    [max(t) for t in zip(*(p[1] for p in rows))],
                ]
            )
        return np.array(bounds, dtype=Z).transpose(1, 2, 0)

    def coefficients(self, params):
        # Only for floating-point proposals. Bounds use the full integer menu.
        weights, zp, zq = params
        plain = np.array(C) * (-1 + 1j * STD / S) / 100
        hp = (-np.array(zp) + 1j * TAU / S * np.array(zq)) / 100
        return np.array(
            [
                (sum(b for b, h in m) * plain + sum(h for b, h in m) * hp) / (len(m) * DEN)
                for m in self.vertices(weights)
            ]
        ).T

    def predict(self, domain, params):
        z, i, p = self.coefficients(params)
        lo, hi, a, b = domain / S
        r, t = (lo + hi) / 2, (a + b) / 2
        w = (1 + 1j * t) / np.hypot(1, t)
        v = z - p / r**2
        h = z + i / r + p / r**2
        dx = w * (w.real * v - 1j * w.imag * h)
        dy = w * (w.imag * v + 1j * w.real * h)
        return np.block(
            [[np.diag(dx.real), np.diag(dy.real)], [np.diag(dx.imag), np.diag(dy.imag)]]
        )

    def approx(self, params):
        z, i, p = self.coefficients(params)
        mat = (self.B[:N, :N] + 1j * self.B[N:, :N]) / S
        x = np.full(N, 1.05, complex)
        for _ in range(40):
            r = abs(x)
            nx = 1.05 + mat @ ((z * r * r + i * r + p) / np.conj(x))
            if max(abs(nx - x)) < 1e-14:
                break
            x = nx
        return vg.rounded(np.r_[x.real - 1, x.imag])
