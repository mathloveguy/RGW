#!/usr/bin/env python3
"""Compare the heat input at Jim Bridger 1 and 2 to a two-owner reservation benchmark."""

import argparse
import csv
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from math import fsum
from pathlib import Path
from zoneinfo import ZoneInfo

from bridger_units import hours
from michigan_cems import write

ROOT = Path(__file__).resolve().parent
MST = timezone(timedelta(hours=-7))
CCT = ZoneInfo("America/Chicago")
FIRM = 178000.0
POOL = 267000.0
HR = 10.7835
UNIT = 349.0


def start(day):
    return (
        datetime.combine(day, datetime.min.time(), CCT)
        .replace(hour=9)
        .astimezone(MST)
        .replace(tzinfo=None)
    )


def group(dt):
    return (dt.replace(tzinfo=MST).astimezone(CCT) - timedelta(hours=9)).date()


def extract(data):
    pairs = defaultdict(dict)
    for dt, u, t, m, c, heat, fuel, no, miss in data:
        if u > 2:
            continue
        assert fuel == "Pipeline Natural Gas"
        day = group(dt)
        assert (dt, u) not in pairs[day]
        pairs[day][dt, u] = heat
    for day, g in sorted(pairs.items()):
        if day < date(2024, 1, 1) or day >= date(2026, 9, 30):
            continue
        begin = start(day)
        length = int((start(day + timedelta(days=1)) - begin).total_seconds() / 3600)
        assert length in (23, 24, 25) and len(g) == length * 2
        values = [
            round(fsum(g[begin + timedelta(hours=h), u] for h in range(length)), 3) for u in (1, 2)
        ]
        yield dict(day=day.isoformat(), hours=length, heat1_mmbtu=values[0], heat2_mmbtu=values[1])


def fuel(r):
    return float(r["heat1_mmbtu"]) + float(r["heat2_mmbtu"])


def remaining(r):
    # Preserve the 2:1 contract split and assume the same split for combustion.
    return max(0, FIRM - 2 * fuel(r) / 3)


def report(rows):
    assert len(rows) == (date(2026, 9, 30) - date(2024, 1, 1)).days
    for y in ("2024", "2025", "2026"):
        yr = [r for r in rows if r["day"].startswith(y) and int(r["hours"]) == 24]
        for tag, g in [
            ("all", yr),
            ("Jun-Sep29" if y == "2026" else "Jun-Dec", [r for r in yr if int(r["day"][5:7]) >= 6]),
        ]:
            top = max(g, key=fuel)
            calls = [r for r in g if remaining(r) < UNIT * HR * 24]
            print(
                y,
                tag,
                "days",
                len(g),
                "peak",
                top["day"],
                round(fuel(top), 3),
                ">=90%, >100%",
                sum(fuel(r) >= 0.9 * POOL for r in g),
                sum(fuel(r) > POOL for r in g),
                "days with <349 MW continuous headroom",
                len(calls),
                "min 24h average MW left",
                round(remaining(top) / 24 / HR, 3),
            )
    with (ROOT / "bridger_units.csv").open() as f:
        units = list(csv.DictReader(f))
    for u in (1, 2):
        seq = [r for r in units if int(r["unit"]) == u and int(r["year"]) >= 2024]
        rolling = [
            (
                round(fsum(float(a["heat_mmbtu"]) for a in seq[t - 11 : t + 1]), 3),
                seq[t]["year"],
                seq[t]["month"],
            )
            for t in range(11, len(seq))
        ]
        print("Unit", u, "largest rolling heat, ending year and month", max(rolling))
    print("Full unit 3 Dth/day as PacifiCorp share", UNIT * 24 * HR)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path)
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()
    if args.sources:
        if not args.save:
            parser.error("Use --save with --sources")
        rows = list(extract(h for y in range(2024, 2027) for h in hours(args.sources, y)))
        args.save.mkdir(exist_ok=True, parents=True)
        write(args.save / "bridger_daily.csv", rows)
    else:
        with (ROOT / "bridger_daily.csv").open() as f:
            rows = list(csv.DictReader(f))
    report(rows)
