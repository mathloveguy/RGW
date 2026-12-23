"""Certify targeted heat-pump caps on the IEEE day. See OCHRE_RELIEF.md."""

import argparse
from itertools import combinations
from math import isqrt
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import voltvar_day as vd
import voltvar_global as vg
from eu_case import require
from ochre_additional import cover, menu
from ochre_day import CRITICAL, blocks
from ochre_feeder import DIV, MODELS, N, S, SOURCE
from ochre_limits import MIN, contract
from ochre_pool import Pool, U

FULL = 100_000  # centiwatts
ROWS = {35: (639 - 1) * 3 + 1, 53: (899 - 1) * 3 + 1}
PAIRS = {(23, 35), (35, 36), (35, 37), (36, 37)}
# Two independent dispatches expressed as fractions of the proposed caps.
# Start A and B at their caps and C at zero, then replace these draws.
PROFILES = {
    35: {49: 88600, 52: 42200, 54: 97700, 55: 50200},
    53: {25: 67000, 29: 49300, 30: 92900, 31: 61700},
}


def dispatch(b, pump):
    return ([[(x * U, y * U)] for x, y in zip(b, pump)], *MODELS["labels"])


def best_change(changes, budget):
    """Fractional knapsack, rounded up. Each omission fraction is at most one."""
    order = sorted([max(0, int(x)) for x in changes], reverse=True)
    count, remainder = divmod(budget, FULL)
    require(0 <= count <= len(order) and (not remainder or count < len(order)), "budget")
    part = (order[count] * remainder + FULL - 1) // FULL if remainder else 0
    return sum(order[:count]) + part


def affine_support(h, rect, base, alternate, inv, mat, **kwargs):
    """Affine upper bound for 55 independent interpolations of fixed endpoint draws.

    Use the same voltage box, equality multipliers, objective and padding in
    every support. The kernel rounds the final sum up to a multiple of DIV.
    Subtracting that rounded baseline thus costs at most DIV per difference.
    """
    lam = vg.rounded((mat / S) @ inv)
    if "planes" in kwargs:
        lam[-1] = vg.rounded((kwargs["planes"][0] / S) @ inv)
    points, sizes = h.prep(rect, base)[0]
    other, lengths = h.prep(rect, alternate)[0]
    if other.shape[1] > points.shape[1]:
        padded = np.zeros_like(other)
        padded[:, : points.shape[1]] = points
        points = padded
    constant = h.extreme((points, sizes), mat, lam, **kwargs)[0]
    changes = np.zeros((N, len(constant)), dtype=vg.Z)
    for i, options in enumerate(base[0]):
        if options == alternate[0][i]:
            continue
        altered, counts = points.copy(), sizes.copy()
        counts[i] = lengths[i]
        altered[i, : counts[i]] = other[i, : counts[i]]
        changes[i] = h.extreme((altered, counts), mat, lam, **kwargs)[0] - constant + DIV
    return constant, changes


def necessary(h, b, box, site, budget, partial=True):
    """A safe cap vector must have margin + dot(gains, fractions removed) >= 0."""
    pump = [FULL if ph != 2 else 0 for ph in h.ph]
    if partial:
        for k, w in PROFILES[site].items():
            require(0 <= w <= pump[k - 1], "dispatch fraction")
            pump[k - 1] = w
    base, off = dispatch(b, pump), dispatch(b, [0] * N)
    # Near a trial allocation for tight multipliers. No optimality is assumed.
    center = pump.copy()
    center[34], center[36], center[52] = 0, 48900, 82300
    par = dispatch(b, center)
    x = h.approx(par)
    dom = vg.polar(np.array([x - 100, x + 100]))
    inv = vg.approx_inverse(h.B, h.predict(dom, par))
    rect = box
    for _ in range(4):
        baseline, changes = affine_support(h, rect, base, off, inv, np.vstack([h.B, -h.B]))
        out = baseline + np.array([best_change(row, budget) for row in changes.T])
        rect = vg.intersect(rect, np.stack([-out[2 * N :], out[: 2 * N]]))
        require(np.all(rect[0] <= rect[1]), "empty enclosure")
    i = site - 1
    imag = max(abs(int(t)) for t in rect[:, i + N])
    require(imag < MIN and SOURCE + int(rect[0, i]) > 0, "voltage quadrant")
    minimum_real = isqrt(MIN**2 - imag**2)
    return SOURCE + int(baseline[i]) - minimum_real, changes[:, i].tolist()


def exclude(h, b, box):
    # With any two sites disabled, the other sites may still run at this point.
    m, g = necessary(h, b, box, 35, 2 * FULL, partial=False)
    require(m + max(g) < 0, "one site")
    pairs = {(a + 1, c + 1) for a, c in combinations(range(N), 2) if m + g[a] + g[c] >= 0}
    require(pairs == PAIRS, "unclassified pair")
    print("Only possible pairs out of 1485:", sorted(pairs), flush=True)

    # The second row alone rules out less relief on all four surviving pairs.
    q = 192_200
    m, g = necessary(h, b, box, 53, q)
    slack = max(m + best_change([g[a - 1], g[c - 1]], q) for a, c in pairs)
    require(slack < 0, "two-site lower bound")
    print("Two-site cut excluded through", q / 100, "W, upper margin", slack, "/", S, flush=True)

    # Nonnegative weights combine necessary tests from different dispatches.
    q = 168_400
    a, x = necessary(h, b, box, 35, q)
    c, y = necessary(h, b, box, 53, q)
    p, t = 5904, 4096
    gains = [p * u + t * v for u, v in zip(x, y)]
    slack = p * a + t * c + best_change(gains, q)
    require(slack < 0, "global lower bound")
    print("Any cut excluded through", q / 100, "W, upper margin", slack, "/", (p + t) * S, flush=True)


def certify(h, b, root, limits):
    """Cover each remaining low-voltage row by one conditional projection group."""
    par = menu(b, b, FULL, "labels")
    pump = [FULL if ph != 2 else 0 for ph in h.ph]
    for k, w in limits.items():
        require(0 <= w <= FULL and pump[k - 1] == FULL, "target")
        par[0][k - 1] = sorted({(b[k - 1] * U, t * U) for t in (0, w)})
        pump[k - 1] = w
    rect = contract(h, root, par)
    ranges, lo, hi = h.screen(rect, par)
    require(not len(hi), "high voltage")
    h.tape = vg.Proposals()
    checks = 0
    for site, row in ROWS.items():
        subset = lo[(lo < 2300) if site == 35 else (lo >= 2300)]
        if not len(subset):
            continue
        checks += len(subset)
        ref = site - 1
        point = pump.copy()
        point[51 if site == 35 else 28] = 0
        x = h.approx(dispatch(b, point))
        angle = int(x[N + ref]) * S // (S + int(x[ref]))
        h.group(rect, par, ranges, subset, ref, True, angle, rounds=16)
    require(checks == len(lo), "row coverage")
    print("Pass, caps in W:", {i: w / 100 for i, w in limits.items()},
          "total removed", sum(FULL - w for w in limits.values()) / 100, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--day", action="store_true", help="also repeat the other 1,439 minutes")
    args = parser.parse_args()
    day, times = vd.day(args.archive)
    require(times[CRITICAL] == "09:28:00", "time")
    b = day[CRITICAL].tolist()
    with TemporaryDirectory() as td:
        h = Pool(args.archive, vg.compile_kernel(Path(td)))
        require(all(h.ports[k - 1] == v for k, v in ROWS.items()), "port order")
        root, theta = h.root(menu([0] * N, b, FULL, "labels"))
        require(np.all(root[0] < 0) and np.all(root[1] > 0), "branch")
        box = contract(h, root, menu(b, b, FULL, "labels"))
        print("09:28 contraction", theta, flush=True)
        exclude(h, b, box)
        for a, c in sorted(PAIRS):
            certify(h, b, root, {a: 0, c: 0})
        certify(h, b, root, {35: 0, 37: 7200})
        certify(h, b, root, {35: 0, 37: 48800, 53: 82300})
        if args.day:
            passed = []
            for a, c in blocks(day, h.ph):
                if a != CRITICAL:
                    passed.extend(cover(h, day, "labels", a, c, FULL))
            require([i for a, c, *_ in passed for i in range(a, c)] ==
                    [i for i in range(1440) if i != CRITICAL], "other minutes")
            print("All other 1439 minutes pass without cuts.")


if __name__ == "__main__":
    main()
