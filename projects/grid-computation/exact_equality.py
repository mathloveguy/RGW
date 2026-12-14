"""Decide R1's common-interval boxes exactly, including equality at the limit.

verify.py encloses each corner's imbalance in a rational interval and reports UNRESOLVED
when the interval straddles the limit, as it must at exact equality (cases.csv,
"exact-boundary"). This script adds an algebraic fallback. For a corner (t, p, p),
FRONTIER.md's reduction gives four polynomial equations in real a, b, x and the signed
imbalance w:

    a(1 + x + a) = t,  b(1 + b)(1 - x + x^2) = p,  w = a - (1 + x) b,  x = rho (w + 3 x b).

A lexicographic Groebner basis (SymPy) eliminates a, b and x, leaving a polynomial P(w).
Ordering the corner with the single phase first makes w real. A rounded rational
candidate, its exact residual and the contraction bound enclose that real w, and Sturm
counting must find exactly one root of P there. If P(+-k) = 0 at a point of that interval the corner
sits exactly on the limit. Otherwise the root is refined in rationals until its interval
excludes the limit. Uniform corners give w = 0 exactly.

For each of the 14 cases it prints the numerical verdict, the exact verdict and both
times; with --all the exact method also runs where the numerical one already decided.
Run from the repository root: python3 projects/grid-computation/exact_equality.py [--all]
"""
import argparse
import csv
from fractions import Fraction as F
from time import perf_counter_ns as now

import sympy as sp

from benchmark import GRID, ref

A, B, X, W = sp.symbols("a b x w", real=True)


def real_enclosure(ts, tp, rho):
    """Rational interval for the real w at corner (ts, tp, tp): a rounded candidate as in
    verify.py, its exact residual and the contraction bound |w - w_hat| <= 3 |z - z_hat|."""
    t = (ts, tp, tp)
    z = ref.U
    for _ in range(14):
        z = tuple(v.rounded() for v in ref.image(z, t, rho))
    if any((v - u).norm2() > ref.D ** 2 for v, u in zip(z, ref.U)):
        raise ArithmeticError("candidate outside the certified region")
    residual2 = max((v - c).norm2() for v, c in zip(ref.image(z, t, rho), z))
    err = 3 * ref.sqrt_bounds(residual2)[1] / (1 - ref.ALPHA)
    seq = sum((u * v for u, v in zip(ref.U, z)), ref.ZERO)
    centre = seq.a - seq.b / 2               # real part of a + b*omega
    return centre - err, centre + err


def corner_exact(ts, tp, rho, k):
    """Compare |w| at corner (ts, tp, tp) with k exactly: returns -1, 0 or +1."""
    if ts == tp:
        return -1                             # uniform corner: w = 0 < k
    lo, hi = (sp.Rational(x) for x in real_enclosure(ts, tp, rho))
    ts, tp, rho = sp.Rational(ts), sp.Rational(tp), sp.Rational(rho)
    eqs = [A * (1 + X + A) - ts, B * (1 + B) * (1 - X + X ** 2) - tp, W - A + (1 + X) * B, X - rho * (W + 3 * X * B)]
    G = sp.groebner(eqs, A, B, X, W, order="lex")
    P = sp.Poly([g for g in G.exprs if g.free_symbols <= {W}][0], W)
    if P.count_roots(lo, hi) != 1:
        raise ArithmeticError("enclosure does not isolate one root")
    for target in (k, -k):
        if lo <= target <= hi and P.eval(target) == 0:
            return 0
    (rl, rh), = [iv for iv, _ in P.intervals(inf=lo, sup=hi)]
    while rl <= k <= rh or rl <= -k <= rh:
        rl, rh = P.refine_root(rl, rh, eps=(rh - rl) / 1000)
    return 1 if rl > k or rh < -k else -1


def exact(args):
    low, high, s, r, rho, limit = ref.check_inputs(*args)
    k = sp.Rational(3 * limit / s)
    worst, where = -1, None
    for count in range(1 if low == high else 4):
        point = (low,) * (3 - count) + (high,) * count
        single, pair = (high, low) if count == 1 else (low, high)
        verdict = corner_exact(single * r / s ** 2, pair * r / s ** 2, rho, k) if count in (1, 2) else -1
        if verdict > worst or where is None:
            worst, where = verdict, point
    return {1: "VIOLATION", 0: "CERTIFIED (equality)", -1: "CERTIFIED"}[worst], where


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--all", action="store_true", help="also run the exact method on decided cases")
    a = ap.parse_args()
    fields = ("low_W", "high_W", "source_V", "phase_ohm", "rho", "limit_V")
    with (GRID / "cases.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        args = tuple(row[x] for x in fields)
        t0 = now()
        status, bounds, _ = ref.certify(*args)
        t1 = now()
        if status != row["expected"]:
            raise ArithmeticError(f"{row['case']}: numerical verdict changed")
        line = f"{row['case']:15s} numerical {status:10s} {(t1 - t0) / 1e6:7.2f} ms"
        if status == "UNRESOLVED" or a.all:
            verdict, point = exact(args)
            t2 = now()
            if status != "UNRESOLVED" and not verdict.startswith(status):
                raise ArithmeticError(f"{row['case']}: exact verdict {verdict} differs")
            line += f" | exact {verdict:21s} {(t2 - t1) / 1e6:8.2f} ms"
            if verdict != "CERTIFIED":
                line += f", deciding corner {', '.join(map(ref.watts, point))} W"
        print(line)


if __name__ == "__main__":
    main()
