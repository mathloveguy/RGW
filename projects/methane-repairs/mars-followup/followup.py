"""Reconcile UNEP MARS mitigation case months with the public source and plume ZIP."""

import csv
import hashlib
import re
import sys
from collections import defaultdict
from datetime import date, datetime
from io import TextIOWrapper
from pathlib import Path
from typing import NamedTuple
from zipfile import ZipFile


class Plume(NamedTuple):
    time: datetime
    plume_id: str
    satellite: str
    notified: bool
    insert_date: datetime


def month(value):
    """Convert YYYY-MM to a serial calendar month."""
    d = date.fromisoformat(value + "-01")
    if d.isoformat()[:7] != value:
        raise ValueError(f"Invalid month {value!r}")
    return d.year * 12 + d.month


# Fixed eligibility date. The November 2026 observation month is incomplete.
END = month("2026-10")


def utc(value):
    # The dictionary specifies UTC for timestamps with no offset.
    if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|\+00:00)?", value or ""):
        raise ValueError(f"Missing or invalid UTC timestamp {value!r}")
    return datetime.fromisoformat(value.replace("Z", "+00:00")).replace(tzinfo=None)


def rows(archive, table):
    with archive.open(f"unep_methanedata_detected_{table}.csv") as f:
        yield from csv.DictReader(TextIOWrapper(f, encoding="utf-8-sig", newline=""))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read_archive(archive, cases):
    sources, plumes = {}, defaultdict(list)
    seen, latest = set(), datetime.min
    for r in rows(archive, "sources"):
        key = r["source_id"]
        if key in cases:
            check(key not in sources, f"Duplicate source {key}")
            sources[key] = r
    check(sources.keys() == cases.keys(), f"Missing sources {cases.keys() - sources.keys()}")
    for r in rows(archive, "plumes"):
        obs = utc(r["plume_date_utc"])
        latest = max(latest, obs)
        pid, key = r["id_plume"], r["source_id"]
        check(pid and pid not in seen, f"Missing or duplicate plume ID {pid!r}")
        seen.add(pid)
        if key in cases:
            check(r["notified"] in {"True", "False"}, f"Invalid notification flag for {pid}")
            check(r["satellite"], f"Missing satellite for {pid}")
            inserted = utc(r["insert_date"])
            check(inserted >= obs, f"insert_date predates observation for {pid}")
            plumes[key].append(Plume(obs, pid, r["satellite"], r["notified"] == "True", inserted))
    print(f"{len(seen)} archive plumes, latest observation {latest.isoformat()} UTC", file=sys.stderr)
    check(month(latest.date().isoformat()[:7]) > END, "Archive ends too early for the fixed window")
    for key, s in sources.items():
        ps = plumes[key]
        check(ps and len(ps) == int(s["n_plumes_detected"]), f"Plume count mismatch for {key}")
        last = utc(s["last_plume_date"])
        latest_ids = {p.plume_id for p in ps if p.time == last}
        check(max(p.time for p in ps) == last and s["id_last_plume"] in latest_ids,
              f"Latest plume mismatch for {key}")
    return sources, plumes


def summarize(key, case, source, ps):
    base = month(case)

    def gap(timestamp):
        return timestamp.year * 12 + timestamp.month - base

    previous = {p.satellite for p in ps if gap(p.time) <= 0}
    check(previous, f"No observation in or before the case month for {key}")
    later = [p for p in ps if gap(p.time) > 0]
    days = sorted({p.time.date() for p in later})
    result = dict(source_id=key, case_month=case, total_rows=len(ps),
                  later_rows=len(later), later_days=len(days),
                  first_later=days[0] if days else "", last_later=days[-1] if days else "",
                  later_notified_rows=sum(p.notified for p in later),
                  status=source["emission_status"], operator_feedback=source["feedback_operator"])
    year = [p for p in later if gap(p.time) <= 12]
    measures = dict(days_m1_6=len({p.time.date() for p in year if gap(p.time) <= 6}),
                    days_m1_12=len({p.time.date() for p in year}), rows_m1_12=len(year),
                    notified_m1_12=int(any(p.notified for p in year)),
                    same_label_m1_12=int(any(p.satellite in previous for p in year)),
                    insert_date_m1_12=int(any(gap(p.insert_date) <= 12 for p in year)))
    result.update({name: value if base + 12 <= END else "" for name, value in measures.items()})
    return result


def main(path):
    cases = {}
    with Path(__file__).with_name("cases.csv").open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            key = r["source_id"]
            check(key not in cases and re.fullmatch(r"[A-Z]{3}_S_\d{3}", key), f"Bad source ID {key}")
            month(r["case_month"])
            cases[key] = r["case_month"]
    check(len(cases) == 45, "Expected 45 unique cases in the frozen index")
    print("Archive SHA-256", hashlib.sha256(path.read_bytes()).hexdigest(), file=sys.stderr)
    with ZipFile(path) as archive:
        sources, plumes = read_archive(archive, cases)
    results = [summarize(k, m, sources[k], plumes[k]) for k, m in cases.items()]
    writer = csv.DictWriter(sys.stdout, fieldnames=list(results[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(results)
    eligible = [r for r in results if r["days_m1_12"] != ""]
    print(f"{len(results)} cases, {len(eligible)} eligible for the 12-month comparison", file=sys.stderr)
    for field in ("total_rows", "later_rows", "later_days", "later_notified_rows", "days_m1_6",
                  "days_m1_12", "rows_m1_12", "notified_m1_12", "same_label_m1_12", "insert_date_m1_12"):
        values = [r[field] for r in results if r[field] != ""]
        print(f"{field}: {sum(values)}, positive IDs {sum(v > 0 for v in values)}", file=sys.stderr)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 followup.py PATH_TO_MARS_ZIP")
    main(Path(sys.argv[1]))
