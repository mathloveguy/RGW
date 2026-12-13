"""Measure R10's single-corner rule, retaining the reference's uncertainty policy."""
import argparse
import csv
from itertools import permutations
from time import perf_counter_ns as now

from benchmark import GRID, proposal, ref, run

MODES = ("rotations", "single", "verdict10", "verdict6")


def one(mode):
    if mode == "rotations":
        s = run("10")
        return s["total"], s["attempts"], s["retries"]
    full = mode == "single"
    steps = 6 if mode == "verdict6" else 10
    start = now()
    retries = 0
    output = []
    fields = ("low_W", "high_W", "source_V", "phase_ohm", "rho", "limit_V")
    with (GRID / "cases.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            low, high, source, r, rho, limit = ref.check_inputs(*(row[k] for k in fields))
            # Common interval, exact balanced source, equal phases. See FRONTIER.md.
            point = (low, low, high)
            t = tuple(p*r/source**2 for p in point)
            candidate = proposal(t, rho, steps)
            lo, hi = ref.bound_candidate(candidate, t, source, rho)
            if lo <= limit < hi or (full and -((-hi*10**10)//1)-(lo*10**10)//1 > 1):
                lo, hi = ref.enclosure(t, source, rho)
                retries += 1
            status = "VIOLATION" if lo > limit else "CERTIFIED" if hi <= limit else "UNRESOLVED"
            if status != row["expected"]:
                raise ArithmeticError(f"Check {row['case']}, {mode}")
            line = f"{row['case']:21} {status:11}"
            if full:
                line += f" [{ref.decimal(lo)}, {ref.decimal(hi, up=True)}] V"
            if status == "VIOLATION":
                line += f"  witness W {', '.join(map(ref.watts, point))}"
            output.append(line)
    elapsed = now()-start
    expected = (GRID / "results.txt").read_text(encoding="utf-8").splitlines()[1:]
    if not full:
        expected = [s.split(" [")[0]+s.split("] V")[1] for s in expected]
    if output != expected:
        raise ArithmeticError(f"Check displayed results, {mode}")
    return elapsed, len(output), retries


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--order", type=int, choices=range(24), default=0)
    order = parser.parse_args().order
    print("mode,total_ns,attempts,retries")
    for name in list(permutations(MODES))[order]:
        print(name, *one(name), sep=",")
