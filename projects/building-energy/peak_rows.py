"""Check EIA-861 workbook totals by state and balancing authority for the 70 utilities."""

import argparse
import csv
import io
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from math import isclose
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
YEARS = range(2019, 2026)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def extract(folder, panel):
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["year", "utility_id_eia", "state", "ba", "row", "actual_total_mw"])
    missing, costs = Counter(), defaultdict(list)
    for y in YEARS:
        with ZipFile(folder / f"f861{y}.zip") as source:
            workbook = source.read(f"Demand_Response_{y}.xlsx")
        with ZipFile(io.BytesIO(workbook)) as book:
            meta = ET.fromstring(book.read("xl/workbook.xml"))
            require(meta.find("{*}sheets/{*}sheet").get("name") == "Demand Response_States", y)
            strings = ["".join(x.itertext()) for x in ET.fromstring(book.read("xl/sharedStrings.xml"))]
            sheet = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))

        def cell(c):
            v = c.findtext("{*}v")
            return strings[int(v)] if c.get("t") == "s" else v

        # Short Form occupies an extra column in the 2019 release.
        state, ba, start, total = ("E", "F", "V", "Z") if y == 2019 else ("D", "E", "U", "Y")
        for row in sheet.findall("{*}sheetData/{*}row"):
            n = int(row.get("r"))
            d = {c.get("r").rstrip("0123456789"): cell(c) for c in row}
            if n == 2:
                require(d[start].strip() == "Actual Peak Demand Savings (MW)", y)
            if n == 3:
                require([d[c] for c in ("B", state, ba, total)] ==
                        ["Utility Number", "State", "BA Code", "Total"], y)
            if n > 3 and d.get("A") == str(y) and int(d["B"]) in panel:
                out.writerow([y, d["B"], d[state], d[ba], n, d[total]])
                if y == 2025:
                    i = int(d["B"])
                    for col in ("AD", "AI"):  # incentives and other costs, thousand USD
                        if d[col] == ".":
                            missing[i] += 1
                        else:
                            costs[i].append(float(d[col]) / 1000)
    for i, row in panel.items():
        require(missing[i] == int(row["missing_cost_totals_2025"]), (i, "cost coverage"))
        v = row["cost_musd_2025"]
        require(abs(float(v) - sum(costs[i])) <= 0.050001 if costs[i] else v == "", (i, "cost"))
        if missing[i]:
            require(row["usd_per_kw_year"] == "", (i, "incomplete unit cost"))


def check(panel, pudl):
    actual = {}
    by_year = defaultdict(list)
    with (HERE / "peak_rows.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            i, y = int(row["utility_id_eia"]), int(row["year"])
            key = i, y, row["state"], row["ba"]
            require(key not in actual and i in panel and y in YEARS, key)
            v = row["actual_total_mw"]
            require(v != "", key)
            actual[key] = None if v == "." else float(v)
            by_year[i, y].append(actual[key])

    if pudl:
        from demand_response import load, published_rows
        d = load(pudl)
        subset = d[d.year.isin(YEARS) & d.utility_id_eia.isin(panel)]
        other = published_rows(subset).to_dict()
        require(other.keys() == actual.keys(), "PUDL and workbook keys differ")
        for k, v in actual.items():
            got = other[k]
            require(got != got if v is None else isclose(v, got, abs_tol=1e-6), (k, v, got))
        print("Matched PUDL and workbook rows", len(other))

    coverage, counts, screen = Counter(), Counter(), []
    for i, row in panel.items():
        statuses, totals, observed = [], [], []
        for y in YEARS:
            vals = by_year[i, y]
            require(vals, (i, y))
            data = [v for v in vals if v is not None]
            observed.extend(data)
            status = "absent" if not data else "complete" if len(vals) == len(data) else "partial"
            statuses.append(status)
            coverage[status] += 1
            totals.append(sum(data) if status == "complete" else None)
        require(statuses.count("absent") == int(row["years_blank"]), i)
        require(statuses.count("partial") == int(row["years_partial"]), i)
        require(statuses[-1] == row["coverage_2025"], i)
        for v, col in [(totals[-1], "actual_mw_2025"),
                       (max(x for x in totals if x is not None), "highest_actual_mw_2019_2025")]:
            require(row[col] == "" if v is None else abs(float(row[col]) - v) <= 0.050001, (i, col))
        if observed and max(observed) == 0:
            screen.append(i)
            counts.update(v for y in YEARS for v in by_year[i, y])
            print(i, *("missing" if v is None and s == "absent" else s if v is None else v
                       for v, s in zip(totals, statuses)))
    print(len(actual), "workbook rows", dict(coverage), "utility-years")
    print(len(screen), "utilities without a positive value", dict(counts), "workbook cells")
    require(len(actual) == 636 and len(screen) == 9 and counts == {None: 35, 0: 35}, "panel drift")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--extract", type=Path, help="directory of f861YYYY.zip files, output CSV")
    mode.add_argument("--pudl", type=Path, help="also compare a local PUDL parquet file")
    args = parser.parse_args()
    with (HERE / "demand_response.csv").open(newline="") as f:
        selected = {int(r["utility_id_eia"]): r for r in csv.DictReader(f)}
    require(len(selected) == 70, "panel size")
    if args.extract:
        extract(args.extract, selected)
    else:
        check(selected, args.pudl)
