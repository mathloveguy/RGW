"""Compare five early and five spaced reviews against other fixed ten-day allocations."""
from datetime import date
from math import fsum
from pathlib import Path
import sys

from budget import population, probabilities
from reconcile import read


def compare(block, ranks):
    n = len(block)
    h = min(5, n)
    if n <= 10:
        return [int(bool(ranks))]*5, [sum(block)]*5
    tail = {j-h for j in ranks if j >= h}
    split = 1 if len(tail) < len(ranks) else probabilities(n-h, tail, 5)[3]
    hits = [*probabilities(n, ranks, 10), split]
    work = [sum(block[:10]), sum(block[-10:]), 10*sum(block)/n, 10*sum(block)/n,
            sum(block[:h])+5*sum(block[h:])/(n-h)]
    return hits, work


def tabulate(source):
    outcomes = []
    for days, _ in source:
        first = min((t for t, images in days.items() if any(images)), default=None)
        if not first or first >= max(days):
            continue
        dates = sorted(t for t in days if t > first)
        sizes = [len(days[t]) for t in dates]
        marked = {j for j, t in enumerate(dates) if any(days[t])}
        late = {j for j in marked if (date.fromisoformat(dates[j])-date.fromisoformat(first)).days > 90}
        hits, work = compare(sizes, marked)
        other, _ = compare(sizes, late)
        outcomes.append((work, hits, other, bool(marked), bool(late)))
    print("First ten, last ten, simple random, spaced, five + five")
    def sums(items):
        return [round(fsum(col), 3) for col in zip(*items)]

    print("Images", len(outcomes), sums(r[0] for r in outcomes))
    print("Any repeat", sum(r[3] for r in outcomes), sums(r[1] for r in outcomes))
    print("After 90 d", sum(r[4] for r in outcomes), sums(r[2] for r in outcomes))
    lost = [r for r in outcomes if not r[1][0] and r[4]]
    print("Late positives where the first ten find nothing", len(lost), sums(r[2] for r in lost))


if __name__ == "__main__":
    groups = {}
    for year in ("2024", "2023"):
        pop = population(Path(sys.argv[2]), Path(sys.argv[1]), year)
        print(year, len(pop), "locations", sum(len(d) for d, _ in pop), "dates")
        tabulate(pop)
        groups[year] = {i["id_location"] for i in read(Path(sys.argv[2]), "all")
                        if i["sector"] == "Oil and Gas" and i["observability"] == "clear"
                        and i["tile_date"][:4] == year and i["split_name"] != "Not Used"}
    print("Shared locations", len(groups["2024"] & groups["2023"]))
