#!/usr/bin/env python3
"""Compare FERC Form 1 monthly peaks and the three common FERC 714 hourly years."""

import argparse
import calendar
import csv
from datetime import date, datetime
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from collections import Counter

ROOT = Path(__file__).resolve().parent
HASHES = {
    "f1_respondent_id.parquet": "e8ea660b2fd3231a3a6e34eedea3f54acf6906380f9e0f4300ec96b45e98d716",
    "f1_mthly_peak_otpt.parquet": "232871e0488f161a2fac86181c075b72a81c19c4f83ddb731d01401eed9f07d2",
    "monthly_peaks_and_output_401b_duration.parquet": "504a4b84d8f8036cb6a0d8c416fc6675763756ba6016e6015e8226efd63fad6c",
    "ferc714.zip": "a2797ab2fdc3900d14930ab2b6436d49a2522ededa9069208df75cc7fb9d2d67",
}
USERS = {"41": "CE", "44": "DTE", "C000191": "CE", "C000415": "DTE"}
OLD = {"147": "CE", "152": "DTE"}


def source(folder, name):
    f = folder / name
    assert sha256(f.read_bytes()).hexdigest() == HASHES[name]
    return f


def form1(folder):
    import pyarrow.parquet as pq

    names = pq.read_table(
        source(folder, "f1_respondent_id.parquet"), columns=["respondent_id", "respondent_name"]
    ).to_pylist()
    assert {
        r["respondent_id"]: r["respondent_name"].strip()
        for r in names
        if r["respondent_id"] in [41, 44]
    } == {41: "Consumers Energy Company", 44: "DTE Electric Company"}
    found = {}

    def add(k, y, m, d, h, v):
        site = USERS[str(k)]
        if v is None or d is None or v <= 0 or d == 0:
            return
        h = int(h)
        if h > 24:
            assert h % 100 == 0
            h = h // 100
        assert h in range(1, 25) and 0 < v < 30000 and (y, m, site) not in found
        found[y, m, site] = (date(y, m, int(d)).day, h, int(v))

    for r in pq.read_table(
        source(folder, "f1_mthly_peak_otpt.parquet"),
        filters=[("respondent_id", "in", [41, 44]), ("report_year", ">=", 2001)],
    ).to_pylist():
        if 29 <= r["row_number"] <= 40:
            add(
                r["respondent_id"],
                r["report_year"],
                r["row_number"] - 28,
                r["day_of_month"],
                r["hour"],
                r["megawatts"],
            )
    for r in pq.read_table(
        source(folder, "monthly_peaks_and_output_401b_duration.parquet"),
        filters=[("entity_id", "in", ["C000191", "C000415"])],
    ).to_pylist():
        if r["day_of_monthly_peak"] is None:
            continue
        y = int(str(r["start_date"])[:4])
        assert 2021 <= y <= 2025 and str(r["end_date"]) == f"{y}-12-31"
        m = list(calendar.month_name).index(r["month_axis"].split(":")[1].removesuffix("Member"))
        add(
            r["entity_id"],
            y,
            m,
            r["day_of_monthly_peak"],
            r["hour_of_monthly_peak"],
            r["monthly_peak_load"],
        )
    for y in range(2001, 2026):
        for m in range(1, 13):
            row = {"year": y, "month": m}
            for s in ("CE", "DTE"):
                row.update(
                    {
                        f"{s}_{k}": v
                        for k, v in zip(("day", "hour", "MW"), found.get((y, m, s), ("", "", "")))
                    }
                )
            yield row


def form714(folder, data):
    demand = {}
    with ZipFile(source(folder, "ferc714.zip")) as z:
        ids = list(
            csv.reader(
                l.decode("latin1")
                for l in z.open("Respondent IDs.csv")
                if l.startswith((b"147,", b"152,"))
            )
        )
        assert sorted(r[1].strip() for r in ids) == [
            "Consumers Energy Company",
            "Detroit Edison Company",
        ]
        name = "Part 3 Schedule 2 - Planning Area Hourly Demand.csv"
        with z.open(name) as f:
            header = next(csv.reader([next(f).decode()]))
            assert header[7:32] == [f"hour{h:02}" for h in range(1, 26)]
            for r in csv.reader(l.decode("latin1") for l in f if l.startswith((b"147,", b"152,"))):
                day = datetime.strptime(r[5].split()[0], "%m/%d/%Y").date()
                assert day.year == int(r[1]) and r[6] == "EST"
                series = list(map(float, r[7:31]))
                assert len(series) == 24
                key = day, OLD[r[0]]
                assert key not in demand
                demand[key] = series
    print("714 days per utility", Counter((s, d.year) for d, s in demand))
    print("714 nonpositive, hour 25 excluded", sum(v <= 0 for row in demand.values() for v in row))
    for r in data:
        y, m = r["year"], r["month"]
        if y not in (2006, 2007, 2008) or m not in (6, 7, 8):
            continue
        keys = [
            (date(y, m, d), h)
            for d in range(1, calendar.monthrange(y, m)[1] + 1)
            for h in range(24)
        ]
        vals = [[demand[d, s][h] for d, h in keys] for s in ("CE", "DTE")]
        assert min(map(min, vals)) > 0
        ma, mb = map(max, vals)
        max_combined = max(a + b for a, b in zip(*vals))
        summary = {
            "year": y,
            "month": m,
            "max_joint_MW": int(max_combined),
            "sum_peaks_MW": int(ma + mb),
        }
        for series, s in zip(vals, ("CE", "DTE")):
            day, h = keys[series.index(max(series))]
            summary.update({s + "_day": day.day, s + "_HE": h + 1, s + "_MW": int(max(series))})
        # Evaluate a pair of separate top-1% hours and July evening loads.
        n = round(len(keys) * 0.01)
        tops = [set(sorted(range(len(keys)), key=lambda k: (-a[k], k))[:n]) for a in vals]
        summary["same_top_hours"] = len(set.intersection(*tops))
        summary["top_hours_per_area"] = n
        summary["max_joint_HE20_22_MW"] = int(
            max(a + b for (_, h), a, b in zip(keys, *vals) if 19 <= h <= 21)
        )
        yield summary


def report(data, history):
    print("Paired months, same date, same date and within one reported hour, same date and hour")
    for start, end in [(2001, 2020), (2021, 2025), (2001, 2025)]:
        for category, months in (("annual", range(1, 13)), ("JJA", (6, 7, 8)), ("July", [7])):
            rows = [
                r
                for r in data
                if start <= r["year"] <= end
                and r["month"] in months
                and r["CE_day"]
                and r["DTE_day"]
            ]
            delta = [abs(r["CE_hour"] - r["DTE_hour"]) for r in rows if r["CE_day"] == r["DTE_day"]]
            print(
                start,
                end,
                category,
                len(rows),
                len(delta),
                sum(k <= 1 for k in delta),
                delta.count(0),
            )
    match = 0
    for v in history:
        f = next(r for r in data if r["year"] == v["year"] and r["month"] == v["month"])
        for s in ("CE", "DTE"):
            match += v[s + "_day"] == f[s + "_day"]
    print("714 dates matching Form 1 (of 18)", match)
    print(
        "top 1% overlap",
        sum(r["same_top_hours"] for r in history),
        "of",
        sum(r["top_hours_per_area"] for r in history),
    )
    loss = [
        (r["sum_peaks_MW"] - r["max_joint_MW"], 100 * (1 - r["max_joint_MW"] / r["sum_peaks_MW"]))
        for r in history
    ]
    print("sum of individual maxima less coincident peak (MW,% range)", min(loss), max(loss))


def load(file):
    with file.open() as f:
        return [{k: int(v) if v else "" for k, v in r.items()} for r in csv.DictReader(f)]


def write(file, data):
    with file.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=data[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path)
    parser.add_argument("--save", type=Path)
    opts = parser.parse_args()
    f1 = "michigan_peaks.csv"
    f714 = "michigan_hourly_peaks.csv"
    observations = list(form1(opts.sources)) if opts.sources else load(ROOT / f1)
    hours = list(form714(opts.sources, observations)) if opts.sources else load(ROOT / f714)
    report(observations, hours)
    if opts.save:
        write(opts.save / f1, observations)
        write(opts.save / f714, hours)
