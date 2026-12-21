"""Retrospective coverage under date budgets. No model training or Monte Carlo."""
from collections import Counter, defaultdict
from csv import DictReader, writer
from math import comb, fsum
from pathlib import Path
import sys
from zipfile import ZipFile

from labels import HERE, check, day, distance, labelled, rows, usable, ZIP_SHA
from reconcile import read
from review_dates import offsets

POLICIES = ("first", "last", "uniform", "spaced")


def probabilities(n, positive, budget):
    k = min(n, budget)
    if not 1 <= k <= n or not positive <= set(range(n)):
        raise ValueError("Expected nonempty observation days, zero-based ranks, positive budget")
    all_offsets = offsets(n, k)
    successful = {(i-j) % n for i in positive for j in all_offsets}
    uniform = (comb(n, k)-comb(n-len(positive), k))/comb(n, k)
    return (int(any(i < k for i in positive)), int(any(i >= n-k for i in positive)),
            uniform, len(successful)/n)


def record(days, budget, separate):
    block = [v for _, v in sorted(days.items())]
    n, k = len(block), min(budget, len(block))
    ranks = {i for i, d in enumerate(block) if any(d)}
    all_images = sum(map(len, block))
    # A reviewed day includes every image at that location on that UTC date.
    work = (sum(map(len, block[:k])), sum(map(len, block[-k:])),
            k*all_images/n, k*all_images/n)
    return dict(away=separate, exhaustive=k == n, m=len(ranks), n=n, images=all_images, k=k,
                hit=probabilities(n, ranks, budget), work=work)


def population(folder, archive, year="2024"):
    split = {"2024": "test_2023", "2023": "train_2023"}[year]
    check(archive, ZIP_SHA)
    with (HERE/"cases.csv").open(newline="") as h:
        cases = {r["source_id"] for r in DictReader(h)}
    with ZipFile(archive) as z:
        points = [r for r in rows(z, "sources") if r["source_id"] in cases]
    assert len(points) == len(cases) == 45
    blocks = defaultdict(lambda: defaultdict(list))
    locations = {}
    for i in read(folder, "all"):
        if (day(i)[:4] != year or i["split_name"] != split
                or i["sector"] != "Oil and Gas" or not usable(i)):
            continue
        key = i["id_location"]
        blocks[key][day(i)].append(labelled(i))
        locations[key] = i
    return [(days, all(distance(locations[key], p) > 500 for p in points))
            for key, days in blocks.items()]


def report(pop):
    out = writer(sys.stdout, lineterminator="\n")
    out.writerow(["budget", "group", "locations", "available_days", "available_images", "review_days",
                  "positive_locations", "positive_days"] +
                 [p+"_hits" for p in POLICIES] + [p+"_images" for p in POLICIES])
    for budget in (5, 10, 20):
        pool = [record(days, budget, separate) for days, separate in pop]
        # Secondary analysis after seeing the early/late split. Start the next day
        # after the first labelled date, leaving its image out of the budget.
        follow = []
        for days, away in pop:
            first = min((t for t, group in days.items() if any(group)), default=None)
            if first and first < max(days):
                follow.append(record({t: v for t, v in days.items() if t > first}, budget, away))
        for label, selected in (
                ("all", pool), ("outside_500m", [r for r in pool if r["away"]]),
                ("after_first", follow),
                ("after_first_sampled", [r for r in follow if not r["exhaustive"]]),
                ("after_first_long", [r for r in follow if r["n"] >= 40]),
                ("fully_reviewed", [r for r in pool if r["exhaustive"]]),
                ("sampled", [r for r in pool if not r["exhaustive"]]),
                ("one_positive_day", [r for r in pool if r["m"] == 1]),
                ("two_or_three", [r for r in pool if 2 <= r["m"] <= 3]),
                ("four_or_more", [r for r in pool if r["m"] >= 4])):
            total = lambda name: sum(r[name] for r in selected)
            estimates = [round(fsum(r[field][j] for r in selected), 4)
                         for field in ("hit", "work") for j in range(len(POLICIES))]
            out.writerow([budget, label, len(selected), total("n"), total("images"), total("k"),
                          sum(r["m"] > 0 for r in selected), total("m"), *estimates])
        if budget == 10:
            print("spaced compared to uniform per location",
                  Counter("win" if x[3] > x[2] else "loss" if x[3] < x[2] else "tie"
                          for x in (r["hit"] for r in pool)), file=sys.stderr)


if __name__ == "__main__":
    report(population(Path(sys.argv[2]), Path(sys.argv[1])))
