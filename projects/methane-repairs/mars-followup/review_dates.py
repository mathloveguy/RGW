"""Choose up to ten review dates per location in a frozen post-trigger inventory."""
from argparse import ArgumentParser
from collections import defaultdict
from csv import DictReader, writer
from datetime import date
from pathlib import Path
from random import Random
import sys


def offsets(n, k):
    if not 1 <= k <= n:
        raise ValueError("Need 1 <= k <= number of available dates")
    return tuple(j*n//k for j in range(k))


def choose(n, rng, early):
    if n <= 10:
        return {i: "all" for i in range(n)}
    selected = {i: "early" for i in range(early)}
    if early == 10:
        return selected
    m = n-early
    shift = rng.randrange(m)
    for offset in offsets(m, 10-early):
        selected[early+(shift+offset) % m] = "spaced"
    return selected


def sample(stream, rng, early):
    grouped = defaultdict(lambda: defaultdict(set))
    for r in DictReader(stream):
        loc, scene, day = (r[k].strip() for k in ("location", "scene", "day"))
        if not loc or not scene or date.fromisoformat(day).isoformat() != day:
            raise ValueError("Use nonempty location and scene IDs, plus UTC YYYY-MM-DD dates")
        if scene in grouped[loc][day]:
            raise ValueError("Duplicate location, day and scene")
        grouped[loc][day].add(scene)
    if not grouped:
        raise ValueError("No available dates")
    for loc in sorted(grouped):
        days = sorted(grouped[loc])
        for j, tag in sorted(choose(len(days), rng, early).items()):
            t = days[j]
            for scene in sorted(grouped[loc][t]):
                yield loc, t, scene, tag


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--seed", type=int, required=True, help="Record once before looking at labels.")
    parser.add_argument("--early", type=int, choices=(0, 5, 10), default=5)
    args = parser.parse_args()
    with args.inventory.open(newline="", encoding="utf-8-sig") as f:
        out = writer(sys.stdout, lineterminator="\n")
        out.writerow(["location", "day", "scene", "selection"])
        out.writerows(sample(f, Random(args.seed), args.early))
