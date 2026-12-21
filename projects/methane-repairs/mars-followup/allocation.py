"""How much can a realised five-plus-five review differ from its expectation?"""
from collections import Counter
from datetime import date
from fractions import Fraction
from math import prod
from pathlib import Path
import sys

from budget import population
from review_dates import offsets


def phases(days):
    first = min((t for t, images in days.items() if any(images)), default=None)
    if not first or first >= max(days):
        return
    dates = sorted(t for t in days if t > first)
    n = len(dates)
    positives = {j for j, t in enumerate(dates) if any(days[t])}
    late = {j for j in positives if (date.fromisoformat(dates[j])-date.fromisoformat(first)).days > 90}
    fixed = set(range(min(10, n)))
    base = (int(bool(fixed & positives)), int(bool(fixed & late)))
    if n <= 10:
        return base, Counter({base: 1})
    result = Counter()
    for shift in range(n-5):
        chosen = set(range(5)) | {5+(shift+j) % (n-5) for j in offsets(n-5, 5)}
        result[int(bool(chosen & positives)), int(bool(chosen & late))] += 1
    return base, result


def summarize(blocks):
    # Each outcome pair counts locations, with the second coordinate a subset of the first.
    counts = Counter({(0, 0): 1})
    losses, gains = [Fraction(0), Fraction(0)], [Fraction(0), Fraction(0)]
    baseline = [0, 0]
    for base, law in blocks:
        for i in range(2):
            baseline[i] += base[i]
            changed = Fraction(sum(m for h, m in law.items() if h[i] != base[i]), sum(law.values()))
            (losses if base[i] else gains)[i] += changed
        replacement = Counter()
        for (u, v), weight in counts.items():
            for (x, y), mult in law.items():
                replacement[u+x, v+y] += weight*mult
        counts = replacement
    total = prod(sum(law.values()) for _, law in blocks)
    assert sum(counts.values()) == total
    print(len(blocks), "eligible locations")
    for i, label in enumerate(("any", "late")):
        marginal = Counter()
        for outcome, weight in counts.items():
            marginal[outcome[i]] += weight
        expected = sum(x*y for x, y in marginal.items())/total
        def quantile(p):
            cumulative = 0
            for outcome in sorted(marginal):
                cumulative += marginal[outcome]
                if cumulative*100 >= p*total:
                    return outcome
        print(label, "first ten", baseline[i], "losses, gains, mean",
              *[round(float(x), 4) for x in (losses[i], gains[i], expected)],
              "5th/50th/95th percentiles", [quantile(q) for q in (5, 50, 95)])
    success = sum(w for (x, y), w in counts.items() if x >= baseline[0] and y > baseline[1])
    print("P(at least as many repeats and more late repeats)", round(success/total, 5))


if __name__ == "__main__":
    for year in ("2024", "2023"):
        pop = population(Path(sys.argv[2]), Path(sys.argv[1]), year)
        summarize([result for days, _ in pop if (result := phases(days))])
