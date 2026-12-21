"""Recount exploratory scores. No raw imagery or network access needed."""
import csv
from collections import Counter
from datetime import timedelta
import math
from pathlib import Path
from statistics import median
import sys

from cases import CASES, dates


def controls(r):
    return [float(r[f"offset_{i}"]) for i in range(1, 9) if r[f"offset_{i}"]]


def rank(r):
    return sum(float(r["score"]) > x for x in controls(r))/len(controls(r))


def threshold(block):
    values = sorted(x for r in block for x in controls(r))
    if len(values) < 40:
        return None
    return values[math.ceil(.95*len(values))-1]


def hit(block, cut):
    return (sum(float(r["score"]) > cut for r in block) if cut is not None else None,
            len(block))


def report(sid, ref, scores):
    items = [r for r in scores if r["case"] == sid and r["reference"] == ref]
    valid = [r for r in items if r["score"] and len(controls(r)) >= 6]
    before = [r for r in valid if r["period"] == "before"]
    after = [r for r in valid if r["period"] == "after"]
    pre_days = [r for r in before if r["day_best"] == "1"]
    post_days = [r for r in after if r["day_best"] == "1"]
    known = [r for r in before if r["listed"] == "1"]
    later = [r for r in after if r["listed"] == "1"]
    unlisted = [r for r in pre_days if r["listed"] == "0"]
    listed_days = {r["day"] for r in items if r["listed"] == "1"}
    unlisted_dates = [r for r in unlisted if r["day"] not in listed_days]
    cut = threshold(pre_days)
    split = (dates(sid)[0] + timedelta(days=182)).isoformat()
    early = [r for r in known if r["day"] < split]
    late_cut = threshold([r for r in pre_days if r["day"] >= split])
    offsets = [x for r in post_days for x in controls(r)]
    above = sum(x > cut for x in offsets) if cut is not None else None
    n_wind = [float(r["wind_error_deg"]) for r in known if r["wind_error_deg"]]
    print(sid, ref, "scorable/eligible passes", len(valid), len(items),
          "threshold", cut, "pre positive", hit(known, cut), "pre unlisted", hit(unlisted, cut),
          "post days", hit(post_days, cut), "post positive", hit(later, cut))
    print(" early positives at later threshold", hit(early, late_cut),
          "post offsets", above, "/", len(offsets),
          "wind within 45 deg", sum(d <= 45 for d in n_wind), "/", len(n_wind))
    print(" median fraction of displaced scores beaten, pre positive / unlisted / post",
          *[round(median(rank(r) for r in part), 3) if part else None
            for part in (known, unlisted, post_days)])
    if ref == "both":
        print(" unlisted after excluding eligible positive dates", hit(unlisted_dates, cut))
        print(" dropped positive passes before/after",
              dict(Counter(r["period"] for r in items
                           if r["listed"] == "1" and (not r["score"] or len(controls(r)) < 6))))


if __name__ == "__main__":
    with Path(sys.argv[1]).open(newline="") as handle:
        ledger = {r["scene"]: r for r in csv.DictReader(handle)
                  if r["primary"] == r["pass_best"] == "1" and r["period"] != "exclude"}
    with Path(sys.argv[2]).open(newline="") as handle:
        scores = [dict(ledger[r["scene"]], **r) for r in csv.DictReader(handle)]
    for ref in ("both", "before", "after"):
        assert Counter(r["scene"] for r in scores if r["reference"] == ref) == Counter(ledger.keys())
        for sid in CASES:
            report(sid, ref, scores)
