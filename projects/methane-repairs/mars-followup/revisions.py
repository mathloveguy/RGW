"""Compare plume IDs and fixed-window indicators across two dated MARS exports."""
from argparse import ArgumentParser
from csv import DictReader
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from followup import read_archive, rows
from timing import audit, BASE, ZIP_SHA


def records(path):
    with ZipFile(path) as z:
        data = {}
        for r in rows(z, "plumes"):
            key = r["id_plume"]
            if not key or key in data:
                raise ValueError("Check missing or duplicated plume ID")
            data[key] = r
        return data


def limited(r):
    return {k: r[k] for k in ("source_id", "plume_date_utc", "insert_date", "notified") if k in r}


def compare(old, new, cases):
    # Select after joining so reassignments across the panel boundary stay visible.
    for key in sorted(old.keys() | new.keys()):
        earlier, later = old.get(key, {}), new.get(key, {})
        a, b = earlier.get("source_id"), later.get("source_id")
        if (a not in cases and b not in cases) or earlier == later:
            continue
        if not earlier or not later:
            state = "added" if later else "absent"
            fields = []
        else:
            state = "reassigned" if a != b else "revised"
            fields = sorted(k for k in earlier.keys() | later.keys() if earlier.get(k) != later.get(k))
        yield dict(id_plume=key, state=state, fields=fields, old=limited(earlier), new=limited(later))


def table(file):
    with (BASE/file).open(newline="") as h:
        return {r["source_id"]: r for r in DictReader(h)}


def main(before, after):
    if sha256(before.read_bytes()).hexdigest() != ZIP_SHA:
        raise ValueError("Provide the frozen 21 December 2026 archive as the first argument.")
    cases = table("cases.csv")
    known = table("actions.csv")
    for path in (before, after):
        print(path.name, sha256(path.read_bytes()).hexdigest(), file=sys.stderr)
    # Record changes before checking for any unresolved source IDs.
    for change in compare(records(before), records(after), cases):
        print(json.dumps(change, sort_keys=True))
    with ZipFile(after) as z:
        _, plumes = read_archive(z, cases)
    for sid, old in table("timing.csv").items():
        result = audit(sid, cases[sid]["case_month"], plumes[sid], known.get(sid))
        changed = {k: [old[k], v] for k, v in result.items()
                   if old[k] != ("" if v is None else str(v))}
        if changed:
            print(json.dumps(dict(source_id=sid, timing_changes=changed), default=str))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("later", type=Path)
    args = parser.parse_args()
    main(args.original, args.later)
