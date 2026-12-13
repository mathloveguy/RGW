"""Summarize CARB satellite plume events for oil and gas sources.

Usage: python3 projects/methane-repairs/calsmp.py

calsmp_oil_gas.csv was transcribed by hand from the Data Table page of CARB's
public CalSMP dashboard (Tableau Public, "Last Updated: December 11, 2026"),
filtered to Facility Type "Oil and Gas", all event statuses and all plume dates
(26 May 2025 to 11 November 2026). Source labels S01-S42 replace CARB's source
IDs in order of first appearance. The outcome column condenses each event's
note into one category.
"""
import csv
import os
from collections import Counter, defaultdict
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_END = date(2026, 11, 11)  # end of the dashboard's date filter

GROUPS = {
    "repair after notice": {"repaired", "repaired_out_of_service",
                            "below_threshold_repaired",
                            "temporary_repair_completed_monitored"},
    "repaired before notice": {"already_aware_repaired"},
    "no leak above threshold or permitted": {"no_exceedance", "no_exceedance_temporary",
                                             "below_threshold", "permitted_venting"},
    "temporary activity, no repair reported": {"temporary_deferring_repair",
                                               "temporary_not_monitored"},
    "open, CARB investigating the wider area": {"met_requirements_further_investigation"},
}
REPAIR = GROUPS["repair after notice"] | GROUPS["repaired before notice"]


def day(s):
    return date.fromisoformat(s)


def main():
    rows = list(csv.DictReader(open(os.path.join(HERE, "calsmp_oil_gas.csv"))))
    assert len(rows) == 55 and len({r["event_id"] for r in rows}) == 55
    outcome = Counter(r["outcome"] for r in rows)
    assert sum(outcome.values()) == sum(outcome[k] for g in GROUPS.values() for k in g)
    print(f"{len(rows)} events, {len({r['source'] for r in rows})} sources,"
          f" {min(r['plume_date'] for r in rows)} to {max(r['plume_date'] for r in rows)}")
    print("status", dict(Counter(r["status"] for r in rows)))
    for name, keys in GROUPS.items():
        print(f"  {sum(outcome[k] for k in keys):2d}  {name}")

    by = defaultdict(list)
    for r in rows:
        by[r["source"]].append((day(r["plume_date"]), r["outcome"]))
    print("sources with more than one event:")
    for s, ev in sorted(by.items()):
        if len(ev) > 1:
            ev.sort()
            gaps = [(b[0] - a[0]).days for a, b in zip(ev, ev[1:])]
            print(f"  {s}: {len(ev)} events, {ev[0][0]} to {ev[-1][0]}, gaps {gaps} days,"
                  f" outcomes {dict(Counter(o for _, o in ev))}")

    repaired = {s: min(d for d, o in ev if o in REPAIR)
                for s, ev in by.items() if any(o in REPAIR for _, o in ev)}
    later = {s: [(d - d0).days for d, _ in by[s] if d > d0] for s, d0 in repaired.items()}
    follow = sorted((DATA_END - d0).days for d0 in repaired.values())
    print(f"{len(repaired)} sources with a reported repair;"
          f" {sum(bool(v) for v in later.values())} had a later event,"
          f" after {sorted(min(v) for v in later.values() if v)} days")
    print(f"  days from first repaired event to the data end: {follow[0]}-{follow[-1]},"
          f" median {follow[len(follow) // 2]}")


if __name__ == "__main__":
    main()
