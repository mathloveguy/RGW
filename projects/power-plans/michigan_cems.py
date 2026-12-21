#!/usr/bin/env python3
"""Aggregate public CAMD hour-beginning records for dispatch checks in Michigan."""

import argparse
import csv
from collections import defaultdict
from datetime import date, datetime, timedelta
from hashlib import sha256
from math import fsum
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
TARGETS = {
    "1710": {str(i): "Campbell" for i in range(1, 4)},
    "1733": {str(i): "Monroe12" if i < 3 else "Monroe34" for i in range(1, 5)},
}
GROUPS = ("Campbell", "Monroe12", "Monroe34")
UNIT_COUNT = {"Campbell": 3, "Monroe12": 2, "Monroe34": 2}
METRIC = 0.90718474


HASHES = {
    "epacems-2021.zip": "2ed30cb12982b4cc118661c3ca8a60bc93073a84c40c004b730157ef94d31c4e",
    "epacems-2022.zip": "5b0cb296a3b7b7aee1f21ae63ea8ffef835ca1ea565eab7645da03373ca2676f",
    "epacems-2023.zip": "ac5fbc489f6b9fa174321ff179bc88dddf93f41585381ebb7eb3a6117b57374d",
    "epacems-2024.zip": "f1a4f2e3523c2e45b7ea027ce76574fc4af8ef87b4648a7310a88490f150f9d5",
    "epacems-2025.zip": "74f437d9f77da6a9941442cb817e427c9a884856397d7797b3ab1d8393a829f9",
    "epacems-2026.zip": "a8592dc6b8727597bba81d6ee45908fdb35efc0423248161f08ac3311b6c1914",
    "f923_2025.zip": "1bff7092a86f6678c069c986829da5a23104048fc1aafb65b0776e3c904284de",
    "f923_2026.zip": "1ae5c1916e59afd9af9f26725d5ea7f538f644cb72143f2ceef62ef2ad72c004",
}


def extract(folder, y):
    file = folder / f"epacems-{y}.zip"
    digest = sha256()
    with file.open("rb") as f:
        for b in iter(lambda: f.read(2**20), b""):
            digest.update(b)
    if digest.hexdigest() != HASHES[file.name]:
        raise ValueError(f"Review vintage of {file}")
    total = defaultdict(lambda: [0] * 4)
    seen = set()
    labels = set()
    with ZipFile(file) as z:
        for part in sorted(z.namelist()):
            with z.open(part) as f:
                hdr = next(csv.reader([next(f).decode()]))
                assert hdr[2:4] == ["Facility ID", "Unit ID"]
                day_i, hour_i, time_i, mw_i, co2_i = (
                    hdr.index(col)
                    for col in [
                        "Date",
                        "Hour",
                        "Operating Time",
                        "Gross Load (MW)",
                        "CO2 Mass (short tons)",
                    ]
                )
                for r in csv.reader(line.decode() for line in f if line.startswith(b'"MI",')):
                    if r[2] not in TARGETS:
                        continue
                    labels.add(tuple(r[1:4]))
                    site = TARGETS[r[2]].get(r[3])
                    if not site:
                        continue
                    day, h = r[day_i], int(r[hour_i])
                    key = day, h, r[2], r[3]
                    assert key not in seen
                    seen.add(key)
                    t, load, mass = float(r[time_i]), float(r[mw_i] or 0), float(r[co2_i] or 0)
                    assert 0 <= t <= 1 and h in range(24) and day.startswith(str(y))
                    g = total[day, h, site]
                    g[0] += 1
                    g[1] += round(t * load, 5)
                    g[2] += mass
                    g[3] += int(t > 0 and not (r[mw_i] and r[co2_i]))
    print(y, sorted(labels))
    for group in GROUPS:
        have = [k for k in total if k[2] == group]
        print(
            y,
            group,
            len(have),
            min(have),
            max(have),
            sum(total[k][0] != UNIT_COUNT[group] for k in have),
            "missing active",
            sum(total[k][3] for k in have),
        )
    return total


def compress(raw):
    hours = sorted(set(k[:2] for k in raw))
    for day, h in hours:
        assert all(raw[day, h, g][0] == UNIT_COUNT[g] and raw[day, h, g][3] == 0 for g in GROUPS)
        row = dict(date=day, hour=h)
        for g in GROUPS:
            row[g + "_gross_MWh"] = round(raw[day, h, g][1], 5)
            row[g + "_co2_short_t"] = round(raw[day, h, g][2], 5)
        yield row


def write(path, rows):
    rows = list(rows)
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def read(folder, year):
    with (folder / f"mi-{year}.csv").open() as f:
        return [
            {k: (x if k == "date" else int(x) if k == "hour" else float(x)) for k, x in row.items()}
            for row in csv.DictReader(f)
        ]


def net(folder):
    from coal_history import netrows

    by_month = defaultdict(dict)
    for year in (2025, 2026):
        filename = f"f923_{year}.zip"
        assert sha256((folder / filename).read_bytes()).hexdigest() == HASHES[filename]
        for j, r in enumerate(netrows(folder / filename)):
            if r.get("A") == "Plant Id":
                cols = [
                    k for k, v in r.items() if v.startswith("Net Generation") and "Year" not in v
                ]
                assert len(cols) == 12 and r[cols[0]].endswith("January")
            if r.get("A") != "1710":
                continue
            unit = int(r["L"])
            assert r["C"] == "J H Campbell" and unit in (1, 2, 3)
            for i, col in enumerate(cols, 1):
                if year == 2026 and i > 9:
                    assert r.get(col, ".") == "."
                    continue
                key = f"{year}-{i:02d}"
                assert unit not in by_month[key]
                # Include negative station-use records at idle units.
                by_month[key][unit] = int(r[col])
    assert len(by_month) == 21
    for month, d in sorted(by_month.items()):
        yield dict(month=month, unit1=d[1], unit2=d[2], unit3=d[3], plant_net_MWh=sum(d.values()))


def july():
    ans = []
    with (ROOT / "michigan_peaks.csv").open() as f:
        for r in csv.DictReader(f):
            if int(r["year"]) >= 2021 and r["month"] == "7":
                assert r["CE_day"] == r["DTE_day"]
                ans.append(f"{r['year']}-07-{int(r['CE_day']):02d}")
    assert len(ans) == 5
    return ans


def from_hours(folder):
    dates = july()
    daily, examples = [], []
    for y in range(2021, 2027):
        rows = read(folder, y)
        first = date(y, 1, 1)
        stop = date(2026, 10, 1) if y == 2026 else date(y + 1, 1, 1)
        assert len(rows) == 24 * (stop - first).days
        for i in range(0, len(rows), 24):
            ds = (first + timedelta(days=i // 24)).isoformat()
            day = rows[i : i + 24]
            assert all(r["date"] == ds and r["hour"] == j for j, r in enumerate(day))
            if ds in dates or ds == "2026-01-24":
                examples.extend(day)
            if y < 2025:
                continue
            power = [r["Campbell_gross_MWh"] for r in day]
            co2 = [r["Campbell_co2_short_t"] for r in day]
            daily.append(
                dict(
                    date=ds,
                    hours_positive=sum(x > 0 for x in power),
                    gross_MWh=round(fsum(power), 5),
                    co2_short_t=round(fsum(co2), 5),
                    min_hour=min(power),
                    max_hour=max(power),
                )
            )
    return daily, examples


def stored(path):
    with path.open() as f:
        return [
            {k: x if k in ("month", "date") else float(x) for k, x in r.items()}
            for r in csv.DictReader(f)
        ]


def report(days, examples, nets):
    def window(a, b):
        rows = [r for r in days if a <= r["date"] <= b]
        gross = fsum(r["gross_MWh"] for r in rows)
        tonnes = fsum(r["co2_short_t"] for r in rows) * METRIC
        duration = sum(r["hours_positive"] for r in rows)
        print(a, b, len(rows), int(duration), round(gross, 3), round(tonnes, 3))
        return rows

    print("Campbell dates, days, positive gross hours, gross MWh, direct metric t CO2")
    window("2025-05-23", "2026-09-30")
    window("2025-06-01", "2026-09-30")
    window("2026-01-23", "2026-02-01")
    window("2026-01-23", "2026-02-06")
    window("2026-01-24", "2026-01-24")
    window("2026-01-01", "2026-07-31")
    ytd = window("2026-01-01", "2026-09-30")
    for start, stop in [("2025-06", "2026-09"), ("2026-01", "2026-07"), ("2026-01", "2026-09")]:
        rows = [r for r in nets if start <= r["month"] <= stop]
        print(
            start,
            stop,
            "net MWh by unit and plant",
            *(int(sum(r[k] for r in rows)) for k in ("unit1", "unit2", "unit3", "plant_net_MWh")),
        )
    for k in ["gross_MWh", "co2_short_t"]:
        x = sorted((r[k] for r in ytd), reverse=True)
        for n in [10, 30, 60, 90]:
            print(
                k,
                "outside any",
                n,
                "days at least",
                round(fsum(x[n:]), 2),
                "or",
                round(100 * fsum(x[n:]) / fsum(x), 3),
                "%",
            )
    print("Mean gross MW for the three hours beginning 19–21 local standard time, then 18–20")
    for day in july():
        hours = [r for r in examples if r["date"] == day]
        assert len(hours) == 24
        for start in (19, 18):
            print(
                day,
                start,
                *(
                    round(fsum(r[g + "_gross_MWh"] for r in hours[start : start + 3]) / 3, 1)
                    for g in GROUPS
                ),
            )
    jan = [r["Campbell_gross_MWh"] for r in examples if r["date"] == "2026-01-24"]
    assert len(jan) == 24
    print("January 24 HB 0–23 gross MWh", jan)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sources", type=Path, help="Public archives, also used for hourly scratch files"
    )
    parser.add_argument(
        "--reuse-hours", action="store_true", help="Use existing scratch mi-YYYY.csv files"
    )
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()
    filenames = ["campbell_daily.csv", "michigan_example_hours.csv", "campbell_net.csv"]
    if args.sources:
        if not args.reuse_hours:
            for year in range(2021, 2027):
                write(args.sources / f"mi-{year}.csv", compress(extract(args.sources, year)))
        daily, hours = from_hours(args.sources)
        results = daily, hours, list(net(args.sources))
    else:
        results = [stored(ROOT / f) for f in filenames]
    report(*results)
    if args.save:
        for fn, rows in zip(filenames, results):
            write(args.save / fn, rows)
