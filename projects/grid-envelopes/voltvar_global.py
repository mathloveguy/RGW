"""Continuous IEEE European LV Volt-VAR bounds. See VOLTVAR_GLOBAL.md.

NumPy and a C++17 compiler with __int128 are required. HiGHS and SciPy propose
multipliers for the search. Replay mode checks the saved multipliers without
either solver package. Only integer inequalities decide the certificate.
"""

import argparse
import ctypes
import os
import subprocess
import tempfile
import time
from fractions import Fraction as F
from itertools import pairwise
from math import isqrt
from pathlib import Path

import numpy as np
from eu_case import loads, network, require, source

S = 10**13
N = 55
D = 2 * N
ROWS = 3 * 906
V = 230
LIMIT = 11 * S // 10
DEAD, SAT = S // 50, 2 * S // 25
KNEES = (S - SAT, S - DEAD, S + DEAD, S + SAT)
Z = np.int64


def up(n, d):
    return -((-n) // d)


def rounded(x):
    require(np.all(np.isfinite(x)) and np.max(np.abs(x)) < 900000, "invalid guess")
    return np.rint(x * S).astype(Z)


def zmat(r, i):
    return np.block([[r, -i], [i, r]])


def source_map(path, watts):
    """Construct normalized, phase-rotated network matrix with error <=1/S."""
    with source(path) as z:
        edges, homes = network(z), loads(z)
    buses, phases, _ = zip(*homes.values())
    ph = np.array(phases)
    ports = 3 * (np.array(buses) - 1) + ph
    down = np.zeros((907, N), bool)
    down[buses, np.arange(N)] = True
    for bus in reversed(edges):
        down[edges[bus][0]] |= down[bus]
    common = np.ones((907, N), dtype=Z)
    pq = {1: (F(0),) * 4}
    scale = watts / (V * V)
    # Require the model's nominal voltage, impedance and 120-degree phases.
    g = 10**24
    r3, r51 = isqrt(3 * g * g), isqrt(51 * g * g)
    tr = (F(416**2, 800000) * F("0.004"), F(416**2, 800000) * F("0.04"))
    source_r = [F(416**2 * g, 11000 * 3000 * u) for u in (r51, r51 + 1)]
    table = np.zeros((907, 3, 2), dtype=Z)
    for bus in range(1, 907):
        if bus != 1:
            parent, pos, mutual = edges[bus]
            common[bus] = np.where(down[bus], bus, common[parent])
            pq[bus] = tuple(a + b for a, b in zip(pq[parent], pos + mutual))
        pr, px, mr, mx = pq[bus]
        for delta in range(3):
            r, x = mr, mx
            if delta == 0:
                r += pr + tr[0]
                x += px + tr[1]
            ends = []
            c = F(-1, 2) if delta else F(1)
            for rho in source_r:
                extra = rho * (F(-1, 3) if delta else F(2, 3))
                a, b = r + extra, x + 4 * extra
                for v in (r3, r3 + 1):
                    s = F((0, 1, -1)[delta] * v, 2 * g)
                    ends.append((S * scale * (a * c - b * s), S * scale * (a * s + b * c)))
            for j, coords in enumerate(zip(*ends)):
                mid = round(coords[0])
                require(all(abs(t - mid) <= 1 for t in coords), "impedance rounding")
                table[bus, delta, j] = mid
    raw = table[np.repeat(common[1:], 3, axis=0), (np.arange(ROWS)[:, None] - ph) % 3]
    return zmat(raw[:, :, 0], raw[:, :, 1]), ports, ph


def polar(rect):
    """Outward r and tan(angle) intervals from normalized rectangular shifts."""
    low, high = rect.tolist()
    out = []
    for j in range(N):
        a, b = S + low[j], S + high[j]
        c, d = low[N + j], high[N + j]
        require(0 < a <= b and c <= d, "empty rectangular box")
        lo = isqrt(a * a + max(0, c, -d) ** 2)
        hi = isqrt(b * b + max(-c, d) ** 2) + 1
        tl = c * S // (a if c < 0 else b)
        th = up(d * S, b if d < 0 else a)
        require(
            7 * S // 10 <= lo <= hi <= 13 * S // 10 and -2 * S // 5 <= tl <= th <= 2 * S // 5,
            "polar range",
        )
        out.append((lo, hi, tl, th))
    return np.array(out, dtype=Z).T


def circle(a, b):
    """Unit arc and the intersection of its endpoint tangents, scaled by S."""

    def end(t):
        den = isqrt(S * S + t * t)
        return S * S // den, t * S // den

    p, q = end(a), end(b)
    x, y = p[0] + q[0], p[1] + q[1]
    d = x * x + y * y
    return {p, q, (2 * S * S * x // d, 2 * S * S * y // d)}


def droop(r):
    # Returns 27*S times the signed droop q. Slope = (0.44/0.9)/0.06.
    return 220 * (min(max(r - S - DEAD, 0), SAT - DEAD) - min(max(S - DEAD - r, 0), SAT - DEAD))


def vertices(domain, lower, upper, follow=False):
    """Per-home outer polytopes for (voltage shift, current, usage fraction)."""
    groups = []
    for j, (lo, hi, tl, th) in enumerate(domain.T.tolist()):
        ends = [lo] + [r for r in KNEES if lo < r < hi] + [hi]
        radii = [(a, a) for a in ends] + list(pairwise(ends))
        pts = set()
        for c, d in circle(tl, th):
            for a, b in radii:
                den = a + b
                u = 2 * a * b * c // (den * S) - S
                w = 2 * a * b * d // (den * S)
                for f in (int(lower[j]), int(upper[j])):
                    q = droop(a) + droop(b)
                    active = f if follow else S
                    ir = (54 * f * S * c - active * q * d) // (27 * S * den)
                    ii = (54 * f * S * d + active * q * c) // (27 * S * den)
                    pts.add((u, w, ir, ii, f))
        groups.append(sorted(pts))
    lengths = np.array(list(map(len, groups)), dtype=Z)
    cloud = np.zeros((N, max(lengths), 5), dtype=Z)
    for j, pts in enumerate(groups):
        cloud[j, : len(pts)] = pts
    return cloud, lengths


def compile_kernel(directory):
    lib = Path(directory) / "support.so"
    src = Path(__file__).with_name("voltvar_support.cpp")
    subprocess.run(
        [
            os.environ.get("CXX", "c++"),
            "-std=c++17",
            "-O3",
            "-shared",
            "-fPIC",
            str(src),
            "-o",
            str(lib),
        ],
        check=True,
    )
    func = ctypes.CDLL(str(lib)).upper
    arr = np.ctypeslib.ndpointer(dtype=Z, flags="C_CONTIGUOUS")
    func.argtypes, func.restype = [ctypes.c_int] * 4 + [arr] * 11, ctypes.c_int
    return func


def support(
    run, local, cost, lam, ids=None, planes=None, rhs=None, shift=None, gamma=None, variable=True
):
    """All returned values are integer upper bounds in units 1/S."""
    points, lengths = local
    m = len(cost)
    if planes is None:
        planes = np.zeros((1, D), dtype=Z)
        rhs = np.zeros(1, dtype=Z)
    n = len(planes)
    if gamma is None:
        gamma = np.zeros(m, dtype=Z)
    if shift is None:
        shift = np.zeros((n, D), dtype=Z)
    if ids is None:
        ids = np.zeros(m, dtype=Z)
    out = np.empty((n, m), dtype=Z)
    args = (run.B, points, lengths, cost, ids, lam, gamma, planes, rhs, shift, out)
    shapes = [
        (D, D),
        (N, points.shape[1], 5),
        (N,),
        (m, D),
        (m,),
        (m, D),
        (m,),
        (n, D),
        (n,),
        (n, D),
        (n, m),
    ]
    require(
        all(a.shape == shape and a.dtype == Z for a, shape in zip(args, shapes)), "support shapes"
    )
    err = run.kernel(m, n, points.shape[1], int(variable), *(np.ascontiguousarray(a) for a in args))
    require(err == 0, f"kernel range check failed ({err})")
    return out


def intersect(rect, other):
    return np.array([np.maximum(rect[0], other[0]), np.minimum(rect[1], other[1])])


def heuristic(domain, lower, upper, follow=False):
    """Untrusted secant preconditioner."""
    rl, rh, tl, th = domain / S
    t, r, f = (tl + th) / 2, (rl + rh) / 2, (lower + upper) / (2 * S)
    e = (1 + 1j * t) / np.hypot(1, t)

    def val(x):
        return np.sign(x - 1) * np.clip((abs(x - 1) - 0.02) * (220 / 27), 0, 22 / 45)

    a = f if follow else 1
    jm = -(f + 1j * a * val(r)) * e**2 / r**2
    adj = 1j * e * a * (val(rh) - val(rl)) / (r * np.maximum(1e-14, rh - rl))
    jr, ji = jm + adj * e.real, -1j * jm + adj * e.imag
    return np.block([[np.diag(jr.real), np.diag(ji.real)], [np.diag(jr.imag), np.diag(ji.imag)]])


def approx_inverse(B, J):
    return np.linalg.solve(np.eye(D) - J @ (B / S), J)


def image(run, rect, lower, upper, costs, variable, need_shift=False):
    domain = polar(rect)
    cloud = vertices(domain, lower, upper, run.follow)
    inv = approx_inverse(run.B, heuristic(domain, lower, upper, run.follow))
    lam = rounded((costs / S) @ inv)
    high = support(run, cloud, costs, lam, variable=variable)[0]
    low = -support(run, cloud, -costs, -lam, variable=variable)[0]
    if need_shift:
        require(
            max(sum(abs(x) for x in row) for row in lam.tolist()) < S,
            "singular preconditioner possible",
        )
    return np.array([low, high])


def root(run, lower, upper):
    """Find a trial high-voltage box, then check self-mapping and injectivity."""
    rect = S // 100 * np.array([[-9] * N + [-13] * N, [15] * D], dtype=Z)
    for _ in range(7):
        rect = image(run, rect, lower, upper, run.B, True)
        rect[0] -= S // 5000
        rect[1] += S // 5000
    new = image(run, rect, lower, upper, run.B, True, True)
    require(
        np.all(new[0] > rect[0])
        and np.all(new[1] < rect[1])
        and np.all(rect[0] < 0)
        and np.all(rect[1] > 0),
        "self-mapping",
    )
    theta = uniqueness(run.B, polar(rect), run.follow)
    print(f"Root box contains zero, derivative norm <= {theta:.6f}", flush=True)
    return rect


def derivative_bounds(domain, follow):
    """Piecewise rational enclosures for d(current)/d(shift) in each home."""
    out = []
    for lo, hi, tl, th in domain.T.tolist():
        bounds = [[0] * 4, [0] * 4]  # include size zero
        tmin, tmax = F(tl, S), F(th, S)
        hmin, hmax = max(0, tmin, -tmax) ** 2, max(-tmin, tmax) ** 2
        for a, b, alpha in zip((0,) + KNEES, KNEES + (2 * S,), (0, 1, 0, 1, 0)):
            x, y = max(lo, a), min(hi, b)
            if x > y:
                continue
            den = [F(x, S) ** 2 * (1 + hmin), F(y, S) ** 2 * (1 + hmax)]
            for v in (x, y):
                for f in (0, 1):
                    mult = f if follow else 1
                    q = mult * F(droop(v), 27 * S)
                    kr = mult * alpha * F(220 * v, 27 * S)
                    for t in (tmin, tmax):
                        for h in (hmin, hmax):
                            A = -f * (1 - h) + t * (2 * q - kr)
                            z = -2 * f * t - (1 - h) * q
                            for j, num in enumerate((A, z - h * kr, z + kr, -A)):
                                for divisor in den:
                                    v0 = num * S / divisor
                                    bounds[0][j] = min(bounds[0][j], v0 // 1)
                                    bounds[1][j] = max(bounds[1][j], -((-v0) // 1))
        out.append(bounds)
    return np.array(out, dtype=Z).transpose(1, 2, 0)


def uniqueness(mat, domain, follow):
    """Bound |(I+L) B D - L| by nonnegative K and check K v < v."""
    return weighted_comparison(mat, *derivative_bounds(domain, follow))


def weighted_comparison(mat, jl, jh):
    a, b, c, d = (jl + jh) / (2 * S)
    mid = np.block([[np.diag(a), np.diag(b)], [np.diag(c), np.diag(d)]])
    L = rounded(mat / S @ approx_inverse(mat, mid)).astype(object)
    C = L + np.eye(D, dtype=Z).astype(object) * S
    P = C @ mat.astype(object)
    err = np.sum(abs(C), axis=1)
    K = np.empty((D, D), dtype=Z)
    for row in range(D):
        for col in range(D):
            low = high = -L[row, col] * S * S
            j, k = col % N, col // N
            for i in range(2):
                center = P[row, j + i * N]
                vals = [
                    u * v
                    for u in (center - err[row], center + err[row])
                    for v in (int(jl[k + 2 * i, j]), int(jh[k + 2 * i, j]))
                ]
                low += min(vals)
                high += max(vals)
            K[row, col] = up(max(-low, high), S * S)
    v = np.ones(D)
    for _ in range(50):
        v = (K / S) @ v + 1e-12
        v /= np.max(v)
    w = rounded(v).astype(object)
    require(min(w) > 0, "nonpositive weights")
    ratios = [up(10**6 * y, S * x) for x, y in zip(w, K.astype(object) @ w)]
    require(max(ratios) < 10**6, "uniqueness not established")
    return max(ratios) / 10**6


class Proposals:
    """An optional tape of proposed multipliers. Replay never trusts a solver."""

    def __init__(self, replay=None):
        self.reader = np.load(replay, allow_pickle=False) if replay else None
        self.tape = {}
        self.solver = None

    def get(self, produce):
        key = str(len(self.tape))
        arr = self.reader[key] if self.reader is not None else produce()
        require(arr.dtype == Z, "integer proposal")
        self.tape[key] = arr
        return arr

    def start(self, mat, local):
        if self.reader is None:
            self.solver = Relaxation(mat, local)

    def primary(self, p, fixed):
        return self.get(lambda: self.solver.fixed(p) if fixed else self.solver.dual(p)[0])

    def secondary(self, p, rhs, cost, ids):
        def solve():
            self.solver.condition(p, rhs)
            return np.array([self.solver.dual(c, i) for c, i in zip(cost, ids)], dtype=Z)

        result = self.get(solve)
        return result[:, :D], result[:, D]


class Relaxation:
    """Mixtures of vertices per home, with consistent load-port voltages."""

    def __init__(self, mat, local):
        import highspy as hs
        from scipy import sparse

        cloud, lengths = local
        vertices = np.vstack([a[:n] for a, n in zip(cloud, lengths)]) / S
        self.cols = np.repeat(np.arange(N), lengths)
        self.f = vertices[:, 4]
        size = len(vertices)
        self.width = size + D
        self.indices = np.arange(self.width, dtype=np.int32)
        A = sparse.csc_matrix((np.ones(size), (self.cols, np.arange(size))), shape=(N, size))

        def pair(k):
            return sparse.vstack([A.multiply(vertices[:, k]), A.multiply(vertices[:, k + 1])])

        self.A, self.mat, self.X, self.Y = A, mat, pair(0), pair(2)
        K = sparse.bmat(
            [[A, None], [self.Y, -sparse.eye(D)], [self.X, -sparse.csr_matrix(mat / S)]],
            format="csr",
        )
        h = self.h = hs.Highs()
        for name, value in (
            ("output_flag", False),
            ("threads", 1),
            ("presolve", "off"),
            ("solver", "simplex"),
            ("simplex_strategy", 4),
            ("primal_feasibility_tolerance", 1e-9),
            ("dual_feasibility_tolerance", 1e-9),
        ):
            h.setOptionValue(name, value)
        rhs = np.r_[np.ones(N), np.zeros(2 * D)]
        h.addVars(
            self.width,
            np.r_[np.zeros(size), np.full(D, -hs.kHighsInf)],
            np.full(self.width, hs.kHighsInf),
        )
        h.addRows(
            len(rhs), rhs, rhs, K.nnz, K.indptr.astype(np.int32), K.indices.astype(np.int32), K.data
        )
        h.setMaximize()
        self.limited = False

    def condition(self, p, rhs):
        import highspy as hs

        self.h.addRow(rhs / S, hs.kHighsInf, D, self.indices[-D:], p / S)
        self.limited = True

    def dual(self, c, i=0):
        import highspy as hs

        linear = np.r_[np.sign(i) * (self.cols == abs(i) - 1) * self.f / 1000, c / S]
        self.h.changeColsCost(self.width, self.indices, linear)
        self.h.run()
        require(
            self.h.getModelStatus() == hs.HighsModelStatus.kOptimal,
            f"No proposal from HiGHS ({self.h.getModelStatus()})",
        )
        y = self.h.getSolution().row_dual
        lam = rounded(np.array(y[N + D : N + 2 * D]))
        g = max(0, round(-y[-1] * S)) if self.limited else 0
        return np.r_[lam, g] if self.limited else (lam, g)

    def fixed(self, p):
        """Bound the multipliers if a fixed binary dispatch has no feasible mixture."""
        import scipy.sparse as sp
        from scipy.optimize import linprog

        Y, H, A = self.Y, self.X, self.A
        W = H - sp.csr_matrix(self.mat / S) @ Y
        ones = np.ones((1, N))
        K = sp.bmat(
            [
                [A.T, None, W.T, None],
                [None, A.T, H.T, None],
                [-ones, None, None, sp.eye(1)],
                [None, -ones, None, sp.eye(1)],
            ],
            format="csr",
        )
        r = linprog(
            np.r_[np.zeros(2 * N + D), 1],
            A_ub=-K,
            b_ub=-np.r_[p / S @ Y, np.zeros(A.shape[1] + 2)],
            bounds=[(None, None)] * (2 * N) + [(-0.2, 0.2)] * D + [(None, None)],
        )
        require(r.success, "no bounded multiplier")
        return rounded(r.x[2 * N : -1])


def planes_for(mat, ranges, rows, radius):
    """Inner chord of the right half-circle over the current imaginary interval."""
    planes, rhs = [], []
    for j in rows:
        a, b = map(int, ranges[:, j + ROWS])
        require(-radius < a <= b < radius and ranges[0, j] > -S, "chord domain")
        low, high = (isqrt(radius * radius - w * w) for w in (a, b))
        slope = (a + b) * S // (low + high)
        require(abs(slope) <= S, "chord slope")
        rhs.append(min(low + slope * a // S, high + slope * b // S) - S)
        planes.append([int(x) + slope * int(y) // S for x, y in zip(mat[j], mat[j + ROWS])])
    return np.array(planes, dtype=Z), np.array(rhs, dtype=Z)


def constraints(mat, domain, lower, upper, follow, p, ref):
    J = heuristic(domain, lower, upper, follow)
    return rounded(((p - ref) / S) @ approx_inverse(mat, J))


class Run:
    def __init__(self, kernel, path, watts, follow=False, replay=None):
        self.kernel, self.follow = kernel, follow
        self.watts = watts
        self.A, self.ports, self.ph = source_map(path, watts)
        self.B = self.A[np.r_[self.ports, self.ports + ROWS]]
        self.tape = Proposals(replay)
        self.lower, self.upper = np.zeros(N, dtype=Z), np.full(N, S, dtype=Z)
        self.rect = root(self, self.lower, self.upper)

    def all_rows(self, binary=False, threshold=F(253), max_rounds=25):
        lim = threshold * S / V
        radius = lim // 1
        ranges = image(self, self.rect, self.lower, self.upper, self.A, True)
        lows, highs = ranges
        require(min(lows[:ROWS]) >= -S // 10, "lower band")
        print(f"Minimum >= {V * (S + int(min(lows[:ROWS]))) // (S // 10000) / 10000:.4f} V")
        mask = [
            j
            for j in range(ROWS)
            if (S + int(highs[j])) ** 2 + max(-int(lows[j + ROWS]), int(highs[j + ROWS])) ** 2
            >= radius * radius
        ]
        print(f"Upper screen retains {len(mask)} of {ROWS} positions")
        # Partition active rows by phase and proximity of impedance rows.
        groups = {}
        lookup = ((54, 28), (52,), (42,))
        for j in mask:
            ref = min(
                lookup[j % 3], key=lambda k: sum(abs(v) for v in (self.A[j] - self.B[k]).tolist())
            )
            groups.setdefault(ref, []).append(j)
        require(sum(map(len, groups.values())) == len(mask), "group partition")
        for ref, rows in sorted(groups.items()):
            self.group(ref, np.array(rows), ranges.copy(), radius, binary, max_rounds)
        print(
            f"PASS {'binary' if binary else 'continuous'} [0,{float(self.watts):.2f}] W, "
            f"all {ROWS} positions below {float(threshold):.8f} V",
            flush=True,
        )

    def group(self, ref, rows, ranges, radius, binary, max_rounds):
        rect = self.rect.copy()
        lower, upper = self.lower.copy(), self.upper.copy()
        coeff = np.vstack([self.B, -self.B])
        print(f"LOAD{ref + 1} group ({len(rows)} rows)", flush=True)
        t0 = time.monotonic()
        for step in range(max_rounds):
            domain = polar(rect)
            cloud = vertices(domain, lower, upper, self.follow)
            p, d = planes_for(self.A, ranges, rows, radius)
            # Prefer the outlying load port as the objective.
            idx = list(rows).index(self.ports[ref]) if self.ports[ref] in rows else 0
            self.tape.start(self.B, cloud)
            while True:
                cand = self.tape.primary(p[idx], np.array_equal(lower, upper))
                shift = constraints(self.B, domain, lower, upper, self.follow, p, p[idx])
                score = support(
                    self,
                    cloud,
                    np.zeros((1, D), dtype=Z),
                    cand[None, :],
                    planes=p,
                    rhs=d,
                    shift=shift,
                    gamma=np.array([S], dtype=Z),
                )[:, 0]
                keep = score >= 0
                print(
                    f"  {step:2} {len(rows):4} -> {keep.sum():4}   "
                    f"max dual excess {max(score) * V / S:+.8f} V   "
                    f"{time.monotonic() - t0:.1f}s",
                    flush=True,
                )
                if not keep.any():
                    return
                if keep[idx]:
                    break
                # Refresh the objective if this reference was eliminated.
                rows, p, d = rows[keep], p[keep], d[keep]
                idx = int(np.argmax(score[keep]))
            cost = coeff
            ids = np.zeros(2 * D, dtype=Z)
            if binary:
                free = np.where(lower != upper)[0]
                ids = np.r_[ids, free + 1, -free - 1]
                cost = np.vstack([coeff, np.zeros((2 * len(free), D), dtype=Z)])
            lam, gamma = self.tape.secondary(p[idx], d[idx], cost, ids)
            trace = support(self, cloud, cost, lam, ids, p[keep], d[keep], shift[keep], gamma)
            bounds = trace.max(axis=0)
            rows = rows[keep]
            if binary:
                n = len(free)
                force_off = free[bounds[2 * D : 2 * D + n] < S // 1000]
                force_on = free[bounds[2 * D + n :] < 0]
                lower[force_on] = S
                upper[force_off] = 0
                print(f"     binary constraints force {len(force_on)} on, {len(force_off)} off")
                if (lower > upper).any():
                    print("     forced interior at", np.where(lower > upper)[0] + 1)
                    return
            rect = intersect(rect, np.array([-bounds[D : 2 * D], bounds[:D]]))
            if (rect[0] > rect[1]).any():
                print("     empty voltage intersection")
                return
            # Improve imaginary projections using the imaginary coordinate at the reference.
            ref_i = N + ref
            diff = self.A[rows + ROWS] - self.B[ref_i]
            delta = image(self, rect, lower, upper, diff, True)
            new = delta + rect[:, ref_i, None]
            ranges[:, rows + ROWS] = intersect(ranges[:, rows + ROWS], new)
            if self.ports[ref] in rows:
                ranges[:, self.ports[ref] + ROWS] = rect[:, ref_i]
        raise RuntimeError("unresolved group")


def witness(run, usage, bus, digits=8):
    """Self-map a small box about one point. No floating residual is accepted."""
    require(
        usage.dtype == Z and usage.shape == (N,) and np.all((0 <= usage) & (usage <= S)),
        "bad dispatch",
    )
    x = np.ones(N, complex)
    f = usage / S
    M = (run.B[:N, :N] + 1j * run.B[N:, :N]) / S
    for _ in range(160):
        v = abs(x)
        q = np.sign(v - 1) * np.clip((abs(v - 1) - 0.02) * (220 / 27), 0, 22 / 45)
        if run.follow:
            q *= f
        x = 0.5 * (x + 1 + M @ ((f + 1j * q) / x.conj()))
    trial = rounded(np.r_[x.real - 1, x.imag])
    tiny = np.array([trial - 2000, trial + 2000])
    require(np.array_equal(intersect(tiny, run.rect), tiny), "outside verified branch")
    new = image(run, tiny, usage, usage, run.B, False, True)
    require(np.array_equal(new, intersect(new, tiny)), "witness inclusion")
    bounds = image(run, new, usage, usage, run.A[[bus, bus + ROWS]], False)
    (a, b), (c, d) = bounds.tolist()
    vlo = isqrt((S + a) ** 2 + max(0, b, -d) ** 2)
    vhi = isqrt((S + c) ** 2 + max(-b, d) ** 2) + 1
    require(S + a > 0 and vlo > LIMIT, "witness not proved")
    print(
        f"FAIL at {float(run.watts)} W, bus {bus // 3 + 1}{'ABC'[bus % 3]} "
        f"in [{V * vlo * 10**digits // S / 10**digits:.{digits}f}, "
        f"{up(V * vhi * 10**digits, S) / 10**digits:.{digits}f}] V"
    )
    return new


def make_usage(ph, binary):
    f = (ph == 0).astype(Z) * S
    f[[34, 35, 36]] = S
    if binary:
        f[9] = S
    else:
        f[22] = S * 58601 // 100000
    return f


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--case", choices=("continuous", "binary", "both"), default="both")
    io = parser.add_mutually_exclusive_group()
    io.add_argument("--save", type=Path, help="directory for optional multiplier files")
    io.add_argument("--replay", type=Path, help="check saved proposals without HiGHS")
    args = parser.parse_args()
    if args.save:
        args.save.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        kernel = compile_kernel(td)
        for name, good, bad in (
            ("continuous", "3629.17", "3629.18"),
            ("binary", "3629.85", "3629.86"),
        ):
            if args.case not in (name, "both"):
                continue
            binary = name == "binary"
            print(name, flush=True)
            filename = name + ".npz"
            replay = args.replay / filename if args.replay else None
            run = Run(kernel, args.archive, F(good), replay=replay)
            run.all_rows(binary)
            if args.save:
                np.savez_compressed(args.save / filename, **run.tape.tape)
            run = Run(kernel, args.archive, F(bad))
            usage = make_usage(run.ph, binary)
            w = witness(run, usage, 2715)
            if not binary:
                u, v = map(int, polar(w)[:2, 43])
                print(
                    f"LOAD44 in [{u * V * 10**7 // S / 1e7:.7f}, {up(v * V * 10**7, S) / 1e7:.7f}] V"
                )


if __name__ == "__main__":
    main()
