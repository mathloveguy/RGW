"""A small end-to-end comparison on the sibling grid-envelopes workload."""

import argparse
import csv
import sys
from fractions import Fraction as F
from itertools import permutations
from pathlib import Path
from time import perf_counter_ns as now

GRID = Path(__file__).resolve().parents[1] / "grid-envelopes"
sys.path.insert(0, str(GRID))
import verify as ref


def proposal(t, rho, steps):
    """Untrusted binary64 iterate in the basis 1, omega. Start at no load."""
    a, b, c = map(float, t)
    k = float(rho)
    x, y, z, w, u, v = 1., 0., -1., -1., 0., 1.
    for _ in range(steps):
        i = a / (x*x - x*y + y*y)
        j = b / (z*z - z*w + w*w)
        h = c / (u*u - u*v + v*v)
        p, q, r, s, m, n = i*x, i*y, j*z, j*w, h*u, h*v
        ca, cb = k * (p + r + m), k * (q + s + n)
        x, y = 1 + p + ca, q + cb
        z, w = -1 + r + ca, -1 + s + cb
        u, v = m + ca, 1 + n + cb
    return tuple(ref.Phasor(F(real), F(coeff)) for real, coeff in ((x, y), (z, w), (u, v)))


def reduced(args, steps, stats):
    low, high, source, resistance, rho, limit = ref.check_inputs(*args)
    candidates = []
    # Equal phases, balanced source and a common interval only. See README.
    for count in range(1 if low == high else 4):
        point = (low,) * (3-count) + (high,) * count
        t = tuple(p*resistance/source**2 for p in point)
        if not steps:
            lo, hi = ref.enclosure(t, source, rho)
        else:
            start = now()
            z = proposal(t, rho, steps)
            check = now()
            lo, hi = ref.bound_candidate(z, t, source, rho)
            # Preserve the reference's 10-place output target even near a tie.
            cells = -((-hi * 10**10) // 1) - (lo * 10**10) // 1
            retry = cells > 1 or lo <= limit < hi
            done = now()
            stats["propose"] += check - start
            stats["verify"] += done - check
            stats["attempts"] += 1
            if retry:
                restart = now()
                lo, hi = ref.enclosure(t, source, rho)
                stats["fallback"] += now() - restart
                stats["retries"] += 1
        candidates.append((lo, hi, point))
    lower, _, witness = max(candidates, key=lambda c: c[0])
    upper = max(c[1] for c in candidates)
    status = "VIOLATION" if lower > limit else "CERTIFIED" if upper <= limit else "UNRESOLVED"
    return status, (lower, upper), witness


def run(mode):
    start = now()
    stats = dict(propose=0, verify=0, fallback=0, attempts=0, retries=0)
    output = []
    fields = ("low_W", "high_W", "source_V", "phase_ohm", "rho", "limit_V")
    with (GRID / "cases.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            args = tuple(row[k] for k in fields)
            result = ref.certify(*args) if mode == "original" else reduced(args, int(mode), stats)
            status, (lo, hi), point = result
            if status != row["expected"]:
                raise ArithmeticError(f"{mode} {row['case']}: {status} differs from expected")
            output.append(f"{row['case']:21} {status:11} [{ref.decimal(lo)}, {ref.decimal(hi, up=True)}] V"
                          + (f"  witness W {', '.join(map(ref.watts, point))}"
                             if status == "VIOLATION" else ""))
    stats["total"] = now() - start
    if output != (GRID / "results.txt").read_text(encoding="utf-8").splitlines()[1:]:
        raise ArithmeticError(f"{mode}: printed bounds or witnesses differ")
    return stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--order", type=int, default=0, choices=range(24),
                        help="choose one of the 24 mode permutations")
    opts = parser.parse_args()
    modes = ["original", "0", "6", "10"]
    print("mode,total_ns,propose_ns,verify_ns,fallback_ns,retries,attempts")
    for mode in list(permutations(modes))[opts.order]:
        s = run(mode)
        print(mode, s["total"], s["propose"], s["verify"], s["fallback"],
              s["retries"], s["attempts"], sep=",")


if __name__ == "__main__":
    main()
