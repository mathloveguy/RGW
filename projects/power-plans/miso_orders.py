#!/usr/bin/env python3
"""Six coal units under three MISO emergency orders. Match winter hours to EST."""

import argparse
import csv
from collections import defaultdict
from datetime import datetime, timedelta
from hashlib import sha256
from math import fsum
from pathlib import Path
from zipfile import ZipFile

from michigan_cems import ROOT, HASHES, METRIC, write

CODES = {("1710", str(i)): f"campbell{i}" for i in range(1, 4)}
CODES.update({("6085", "17"): "schahfer17", ("6085", "18"): "schahfer18", ("1012", "2"): "culley2"})
UNITS = tuple(CODES.values())
START = datetime(2026, 1, 20)
END = datetime(2026, 2, 11)


def extract(folder):
    from coal_history import netrows

    net = {}
    monthly = defaultdict(list)
    hourly = defaultdict(dict)
    src = folder / "f923_2026.zip"
    assert sha256(src.read_bytes()).hexdigest() == HASHES[src.name]
    for row in netrows(src):
        if row.get("A") == "Plant Id":
            assert row["N"].endswith("January") and row["V"].endswith("September")
        unit = CODES.get((row.get("A"), row.get("L")))
        if unit is None:
            continue
        for m, c in enumerate("NOPQRSTUV", 1):
            assert (m, unit) not in net
            net[m, unit] = int(row[c])
    src = folder / "epacems-2026.zip"
    assert sha256(src.read_bytes()).hexdigest() == HASHES[src.name]
    gross_count = 0
    with ZipFile(src) as z:
        for member in sorted(z.namelist()):
            with z.open(member) as f:
                hdr = next(csv.reader([next(f).decode()]))
                assert [hdr[i] for i in (2, 3, 6, 7, 8, 9, 15)] == [
                    "Facility ID",
                    "Unit ID",
                    "Date",
                    "Hour",
                    "Operating Time",
                    "Gross Load (MW)",
                    "CO2 Mass (short tons)",
                ]
                for line in csv.reader(l.decode() for l in f if l.startswith((b'"MI",', b'"IN",'))):
                    unit = CODES.get((line[2], line[3]))
                    if unit is None:
                        continue
                    time = datetime.fromisoformat(line[6]) + timedelta(hours=int(line[7]))
                    t = float(line[8])
                    assert 0 <= t <= 1 and (not t or line[9] and line[15])
                    amount = round(t * float(line[9] or 0), 5)
                    co2 = float(line[15] or 0)
                    monthly[time.month, unit].append((time, amount, co2))
                    # Winter only. Indiana's Jasper and Warrick counties are on CST.
                    event = time + timedelta(hours=int(line[0] == "IN"))
                    if START <= event < END:
                        assert unit not in hourly[event]
                        hourly[event][unit] = [amount, co2]
                    gross_count += 1
    assert gross_count == 6 * 273 * 24 and len(net) == len(monthly) == 54
    months = []
    for key, rows in sorted(monthly.items()):
        m, u = key
        assert (
            len(set(t for t, a, c in rows))
            == len(rows)
            == 24 * ((datetime(2026, m + 1, 1) - datetime(2026, m, 1)).days)
        )
        months.append(
            dict(
                month=m,
                unit=u,
                net_MWh=net[key],
                gross_MWh=round(fsum(a for t, a, c in rows), 5),
                co2_short_t=round(fsum(c for t, a, c in rows), 5),
                gross_positive_hours=sum(a > 0 for t, a, c in rows),
            )
        )
    events = []
    assert len(hourly) == (END - START).days * 24
    for dt, values in sorted(hourly.items()):
        assert set(values) == set(UNITS)
        events.append(
            dict(
                EST_HB=dt.isoformat(timespec="hours"),
                **{unit: values[unit][0] for unit in UNITS},
                co2_short_t=round(fsum(c for _, c in values.values()), 5),
            )
        )
    return months, events


def read(path):
    with path.open() as f:
        return [
            {k: x if k in ("EST_HB", "unit") else float(x) for k, x in row.items()}
            for row in csv.DictReader(f)
        ]


def total(h):
    return sum(h[u] for u in UNITS)


def describe(months, events):
    for u in list(UNITS) + ["all"]:
        records = [r for r in months if r["unit"] == u or u == "all"]
        print(
            u,
            "net MWh, gross MWh, metric tonnes CO2",
            round(sum(r["net_MWh"] for r in records)),
            round(fsum(r["gross_MWh"] for r in records), 2),
            round(METRIC * fsum(r["co2_short_t"] for r in records), 2),
        )
    for a, b in [("01-20", "02-10"), ("01-23", "02-01"), ("01-24", "01-24"), ("02-08", "02-08")]:
        r = [h for h in events if a <= h["EST_HB"][5:10] <= b]
        print(
            a,
            b,
            len(r),
            "gross extrema",
            min((total(h), h["EST_HB"]) for h in r),
            max((total(h), h["EST_HB"]) for h in r),
            "unit ranges",
            [(min(h[u] for h in r), max(h[u] for h in r)) for u in UNITS],
        )
        print(
            "mean, energy and metric tonnes",
            round(fsum(map(total, r)) / len(r), 3),
            round(fsum(map(total, r)), 3),
            round(METRIC * fsum(h["co2_short_t"] for h in r), 3),
        )
    jan = [r for r in events if r["EST_HB"].startswith("2026-01-24")]
    assert len(jan) == 24
    print("MISO Step 2c, every touched hour (include first minute at 06:00).")
    for start, end in [(6, 12), (17, 21)]:
        for name, fn in [
            ("Campbell", lambda h: sum(h[u] for u in UNITS[:3])),
            ("three orders", total),
        ]:
            x = list(map(fn, jan[start:end]))
            print(
                start,
                end,
                name,
                "gross hourly MWh",
                x,
                "sum",
                sum(x),
                "4h power floor",
                max(sum(x) / 4, max(x)),
            )
    print("January 24 gross MWh", list(map(total, jan)))
    # Diagnostic only. Preserve each calendar month's net-to-gross ratio for
    # operating units, spread idle station use evenly. Indiana dates use CST.
    from calendar import monthrange

    def approx(h):
        est = datetime.fromisoformat(h["EST_HB"])
        value = 0
        for u in UNITS:
            local = est - timedelta(hours=int(not u.startswith("campbell")))
            m = local.month
            (q,) = [q for q in months if q["unit"] == u and q["month"] == m]
            net = q["net_MWh"]
            gross = q["gross_MWh"]
            value += h[u] * net / gross if gross else net / (24 * monthrange(2026, m)[1])
        return value

    print("Monthly ratio proxy for net output. Peak MW and hour, minimum.")
    for group in [events, jan, [r for r in events if r["EST_HB"].startswith("2026-02-08")]]:
        x = [(round(approx(h), 2), h["EST_HB"]) for h in group]
        print(max(x), min(x))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sources", type=Path)
    ap.add_argument("--save", type=Path)
    args = ap.parse_args()
    names = ["miso_order_months.csv", "miso_order_hours.csv"]
    data = extract(args.sources) if args.sources else [read(ROOT / f) for f in names]
    describe(*data)
    if args.save:
        for fn, rows in zip(names, data):
            write(args.save / fn, rows)
