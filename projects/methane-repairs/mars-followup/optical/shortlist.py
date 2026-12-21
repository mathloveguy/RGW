"""Retrospective review budget for the two cases selected for later positives."""
import csv
from datetime import date
from pathlib import Path
import sys

from cases import CASES
from diagnostic import controls, rank


def review(rows, scores, sid, start, end, ref):
    days = [r for r in rows if r["case"] == sid and
            start <= (date.fromisoformat(r["day"])-CASES[sid][0]).days <= end]
    known = set(r["day"] for r in days if r["listed"] == "1")
    winners = {r["scene"]: r for r in days if r["day_best"] == "1"}
    eligible = {s: r for s, r in winners.items() if r["primary"] == "1"}
    usable = [dict(eligible[r["scene"]], **r) for r in scores
              if r["reference"] == ref and r["scene"] in eligible and
              r["score"] and len(controls(r)) >= 6]
    assert len(set(r["day"] for r in usable)) == len(usable)
    by_score = sorted(usable, key=lambda r: (-float(r["score"]), r["day"]))
    by_rank = sorted(usable, key=lambda r: (-rank(r), r["day"]))
    by_day = sorted(usable, key=lambda r: r["day"])
    def positions(items):
        return {r["day"]: i for i, r in enumerate(items, 1) if r["day"] in known}

    placed = positions(by_score)
    expectation = min(10, len(usable))*len(placed)/len(usable) if usable else 0
    print(sid, start, end, ref, "days, eligible, usable, known",
          len(winners), len(eligible), len(usable), len(known))
    print("  positions", sorted(placed.items()), "lost", sorted(known-placed.keys()))
    def count(items, n):
        return sum(pos <= n for pos in positions(items).values())

    print("  top 5, top 10, displaced rank 10, chronological 10, random expectation",
          count(by_score, 5), count(by_score, 10), count(by_rank, 10),
          count(by_day, 10), round(expectation, 3))
    if ref == "before":
        print("  top ten for review", *(r["day"] for r in by_score[:10]))
        # Chance that a random starting phase includes at least one labelled date.
        for early in (0, 5):
            tail = by_day[early:]
            m = len(tail)
            k = 10-early
            if m < k:
                continue
            hits = sum(any(by_day[i]["day"] in known for i in range(early)) or
                       any(tail[(start+j*m//k) % m]["day"] in known for j in range(k))
                       for start in range(m))
            print("  spaced, early quota", early, "phases with a known date", hits, "/", m)


if __name__ == "__main__":
    with Path(sys.argv[1]).open(newline="") as f:
        rows = list(csv.DictReader(f))
    with Path(sys.argv[2]).open(newline="") as f:
        scores = list(csv.DictReader(f))
    for ref in ("before", "both", "after"):
        for sid, start, end in (("TKM_S_053", 1, 365), ("LBY_S_101", 1, 365),
                                ("LBY_S_101", 366, 512)):
            review(rows, scores, sid, start, end, ref)
