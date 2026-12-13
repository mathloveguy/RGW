"""Check all mode permutations, then report within-study paired comparisons."""
import argparse
import csv
import random
import subprocess
import sys
import time
from itertools import permutations
from pathlib import Path
from statistics import median, quantiles

SETTINGS = {
    "trial": {"original": (0, 0), "0": (0, 0), "6": (53, 24), "10": (53, 1)},
    "single": {"rotations": (53, 1), "single": (14, 1), "verdict10": (14, 1), "verdict6": (14, 3)},
}


def summarize(label, rows):
    expected = SETTINGS[label]
    orders = set()
    trials = []
    for number in range(24):
        batch = [r for r in rows if int(r["trial"]) == number]
        if [int(r["slot"]) for r in batch] != list(range(4)):
            raise ValueError("Missing or out-of-order slot")
        orders.add(tuple(r["mode"] for r in batch))
        trials.append({r["mode"]: int(r["total_ns"]) for r in batch})
        for r in batch:
            if (int(r["attempts"]), int(r["retries"])) != expected[r["mode"]]:
                raise ValueError("Changed retry count")
            times = [int(r[k] or 0) for k in ("propose_ns", "verify_ns", "fallback_ns")]
            if min(times) < 0 or sum(times) >= int(r["total_ns"]):
                raise ValueError("Inconsistent times")
    if len(rows) != 96 or orders != set(permutations(expected)):
        raise ValueError("Incomplete cross-order comparison")
    for mode in expected:
        ms = [trial[mode]/1e6 for trial in trials]
        q1, med, q3 = quantiles(ms, n=4, method="inclusive")
        print(f"{mode:11} {med:6.3f} ms, middle half [{q1:.3f}, {q3:.3f}]")
        if mode in ("6", "10"):
            for col in ("propose_ns", "verify_ns", "fallback_ns"):
                share = median(int(r[col])/int(r["total_ns"]) for r in rows if r["mode"] == mode)
                print(f"  {col:12} {share:.1%}")
    pairs = (("original", "10"), ("0", "10"), ("6", "10")) if label == "trial" else (
             ("rotations", "single"), ("single", "verdict10"), ("verdict6", "verdict10"))
    for a, b in pairs:
        ratio = median(t[a]/t[b] for t in trials)
        print(f"{a}/{b}: median paired time ratio {ratio:.3f}, "
              f"{b} faster in {sum(t[a]>t[b] for t in trials)}/24")


HERE = Path(__file__).resolve().parent


def measure(study, pause):
    """Run one study sequentially in fresh Python processes and return the rows."""
    program, seed = (("benchmark.py", 20261213) if study == "trial" else ("single.py", 20261214))
    orders = list(range(24))
    random.Random(seed).shuffle(orders)
    for trial, order in enumerate(orders):
        if trial and pause:
            time.sleep(pause)
        data = subprocess.check_output(
            [sys.executable, "-B", str(HERE/program), "--order", str(order)], text=True)
        for index, row in enumerate(csv.DictReader(data.splitlines())):
            yield {"study": study, "trial": trial, "slot": index, **row}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--measure", action="store_true", help="emit new CSV to stdout")
    parser.add_argument("--pause", type=float, default=0, help="rest seconds between trials")
    parser.add_argument("input", type=Path, nargs="?", default=HERE/"timings.csv")
    args = parser.parse_args()
    if args.measure:
        fields = ("study", "trial", "slot", "mode", "total_ns", "propose_ns",
                  "verify_ns", "fallback_ns", "attempts", "retries")
        writer = csv.DictWriter(sys.stdout, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for study in SETTINGS:
            writer.writerows(measure(study, args.pause))
    else:
        with args.input.open(newline="") as f:
            data = list(csv.DictReader(f))
        if len(data) != 192:
            raise ValueError("Expected two studies with 24 orders each")
        for study in SETTINGS:
            summarize(study, [r for r in data if r["study"] == study])
