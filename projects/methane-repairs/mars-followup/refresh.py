"""Can one late refresh recover a calendar year's records in a different population?"""
import csv
from collections import Counter, defaultdict
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile

from followup import rows, utc
from timing import ZIP_SHA

BASE = Path(__file__).resolve().parent
START = date(2024, 12, 31)
END = date(2025, 12, 31)


def population(path):
    if sha256(path.read_bytes()).hexdigest() != ZIP_SHA:
        raise ValueError("Check archive version before re-running")
    with (BASE / "cases.csv").open(newline="") as f:
        omitted = {r["source_id"] for r in csv.DictReader(f)}
    seen = set()
    support = defaultdict(set)
    year = []
    with ZipFile(path) as archive:
        for r in rows(archive, "plumes"):
            sid = r["source_id"]
            if not sid or sid in omitted or r["sector"] != "Oil and Gas":
                continue
            when, entry = (utc(r[k]).date() for k in ("plume_date_utc", "insert_date"))
            if when > entry or not r["id_plume"] or r["id_plume"] in seen:
                raise ValueError("Verify entry dates and unique plume IDs")
            seen.add(r["id_plume"])
            if entry <= START:
                support[sid].add(when)
            if START < when <= END:
                assert r["notified"] in ("True", "False")
                year.append((sid, when, entry, r["notified"] == "True"))
    return support, [r for r in year if r[0] in support]


def summary(data, label, cohort, out):
    final_ids = {s for s, d, e, flag in data}
    final_days = {(s, d) for s, d, e, flag in data}
    for lag in (0, 30, 60, 90, 180, None):
        sample = [r for r in data if lag is None or r[2] <= END+timedelta(days=lag)]
        ids = {s for s, d, e, flag in sample}
        days = {(s, d) for s, d, e, flag in sample}
        out.writerow([label, cohort, lag if lag is not None else "snapshot",
                      len(ids), len(final_ids-ids), len(days), len(final_days-days),
                      len(sample), len(data)-len(sample)])
    late = final_ids - {s for s, d, e, f in data if e <= END+timedelta(days=60)}
    first = {s: min(e for sid, d, e, f in data if sid == s) for s in late}
    print(label, "first later entry counts by month",
          sorted(Counter(str(t)[:7] for t in first.values()).items()), file=sys.stderr)
    if late:
        first_days = [min(d for sid, d, e, f in data if sid == s) for s in late]
        print(label, "first-observation range", min(first_days), max(first_days),
              "of", len(late), "last entry", max(first.values()), file=sys.stderr)


if __name__ == "__main__":
    support, year = population(Path(sys.argv[1]))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["observation_filter", "prior_ids", "days_after_2025",
                     "ids", "ids_pending", "source_days", "source_days_pending",
                     "records", "records_pending"])
    summary(year, "all", len(support), writer)
    summary([r for r in year if r[3]], "now_flagged_notified", len(support), writer)
