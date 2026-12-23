"""Compare year-end state gas leak inventories with PHMSA Part C. See README.md."""

import argparse
import csv
import sys
from hashlib import sha256
from io import TextIOWrapper
from zipfile import ZipFile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
YEARS = {"MA": range(2023, 2025), "NY": range(2021, 2026)}
PGE = 15007


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def verify_archive(path):
    expected = "7485cdf0b6343ff00d5e33a94c1a5128bcbb6a7c40fdfb177459e707c377be9b"
    require(sha256(Path(path).read_bytes()).hexdigest() == expected, "wrong PHMSA archive vintage")


def build(path):
    verify_archive(path)
    rows = []
    with ZipFile(path) as source:
        for year in YEARS["NY"]:
            with source.open(f"GD AR {year}.csv") as raw:
                for r in csv.DictReader(TextIOWrapper(raw, encoding="cp1252", newline="")):
                    if not any(r.values()):
                        continue
                    state, oid = r["STOP"], int(r["OPERATOR_ID"])
                    if year not in YEARS.get(state, ()) and not (
                        state == "CA" and oid == PGE and year >= 2023
                    ):
                        continue
                    require(int(r["REPORT_YEAR"]) == year, "report year")
                    rows.append((state, year, oid, int(r["REPORT_NUMBER"]), r["OPERATOR_NAME"],
                                 int(r["KNOWN_LEAKS"])))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["state", "year", "operator_id_phmsa", "report_id", "operator", "scheduled"])
    writer.writerows(sorted(rows))


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def classify(total, higher, scheduled):
    if scheduled == higher == total:
        return "both"
    if scheduled == higher:
        return "higher"
    if scheduled == total:
        return "all"
    return "neither"


def check():
    federal = {}
    full = Counter()
    for r in read("phmsa.csv"):
        region = r["state"], int(r["year"])
        key = *region, int(r["operator_id_phmsa"])
        scheduled = int(r["scheduled"])
        require(key not in federal and scheduled >= 0, f"duplicate or negative {key}")
        federal[key] = scheduled
        full[region] += scheduled
    for r in read("leaks.csv"):
        year, state = int(r["year"]), r["state"]
        if year in YEARS.get(state, ()):
            k = state, year, int(r["operator_id_phmsa"])
            require(federal[k] == int(r["waiting"]), f"older extract differs {k}")

    panel = defaultdict(dict)
    for state in YEARS:
        for r in read(state.lower() + "/state.csv"):
            year, oid, total = (int(r[c]) for c in ("year", "operator_id_phmsa", "all_grades"))
            if state == "MA":
                higher = int(r["grade1"]) + int(r["grade2"])
                require(higher + int(r["grade3_sei"]) + int(r["grade3_nonsei"]) == total,
                        f"grade sum {r}")
            else:
                higher = int(r["types_1_2a_2"])
            group = panel[state, year]
            require(oid not in group and 0 <= higher <= total, f"invalid state row {r}")
            group[oid] = (total, higher, federal[state, year, oid])

    print("State year utilities all higher matched other gap higher-only all-only both neither")
    expected = {(s, y) for s, years in YEARS.items() for y in years}
    require(set(panel) == expected, "missing year or state")
    for region, group in sorted(panel.items()):
        state, year = region
        first = panel[state, YEARS[state].start]
        require(len(group) == {"MA": 10, "NY": 11}[state] and group.keys() == first.keys(),
                f"changed utility membership {region}")
        total, higher, count = map(sum, zip(*group.values()))
        classes = Counter(classify(*row) for row in group.values())
        print(state, year, len(group), total, higher, count, full[region] - count, total - count,
              *(classes[k] for k in ("higher", "all", "both", "neither")))
        if year in (2024, 2025):
            print("  Other federal reports with positive counts:",
                  {oid: v for (s, y, oid), v in federal.items()
                   if (s, y) == region and oid not in group and v})
    for state, years in YEARS.items():
        print(state, "all / higher / federal, by PHMSA operator ID")
        for oid in panel[state, years.start]:
            print(oid, *("/".join(map(str, panel[state, y][oid])) for y in years))
    print("PG&E federal 2023–25:", *(federal["CA", y, PGE] for y in range(2023, 2026)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extract", type=Path, help="PHMSA archive ZIP, emit the federal CSV")
    args = parser.parse_args()
    if args.extract:
        build(args.extract)
    else:
        check()
