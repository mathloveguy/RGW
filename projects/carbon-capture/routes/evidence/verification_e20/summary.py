#!/usr/bin/env python3
"""Counts audit outcomes by note. Reads audit.csv, writes summary.csv (standard library only)."""
import csv, os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
OUTCOMES = ["confirmed", "confirmed in a secondary source", "confirmed with a difference",
            "not found", "contradicted", "source would not open", "search summary only"]

with open(os.path.join(HERE, "audit.csv"), newline="") as f:
    rows = list(csv.DictReader(f))
assert all(r["outcome"] in OUTCOMES for r in rows)
notes = list(dict.fromkeys(r["note"] for r in rows))
count = Counter((r["note"], r["outcome"]) for r in rows)
with open(os.path.join(HERE, "summary.csv"), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["note", "sampled"] + OUTCOMES)
    for n in notes + ["TOTAL"]:
        cells = [sum(count[m, o] for m in notes) if n == "TOTAL" else count[n, o] for o in OUTCOMES]
        w.writerow([n, sum(cells)] + cells)
        print(n, sum(cells), cells)
