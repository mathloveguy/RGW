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


# Second batch (1 Jan 2027): audit2.csv -> summary2.csv; batch 1 above is unchanged.
VERDICTS = ["matches", "differs", "different meaning", "could not open"]
with open(os.path.join(HERE, "audit2.csv"), newline="") as f:
    rows2 = list(csv.DictReader(f))
assert all(r["verdict"] in VERDICTS for r in rows2)
notes2 = list(dict.fromkeys(r["note"] for r in rows2))
count2 = Counter((r["note"], r["verdict"]) for r in rows2)
with open(os.path.join(HERE, "summary2.csv"), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["note", "checked"] + VERDICTS)
    for n in notes2 + ["TOTAL"]:
        cells = [sum(count2[m, v] for m in notes2) if n == "TOTAL" else count2[n, v] for v in VERDICTS]
        w.writerow([n, sum(cells)] + cells)
        print(n, sum(cells), cells)
