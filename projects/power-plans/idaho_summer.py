#!/usr/bin/env python3
"""Hourly Idaho summer shift screen. Use local clock time after converting EIA's hour ending."""

import argparse
import csv
from datetime import date, datetime, timedelta
from hashlib import sha256
from pathlib import Path
from zoneinfo import ZoneInfo

from michigan_cems import write
from tva_hours import EPOCH
from tva_observed import rows

ROOT = Path(__file__).resolve().parent
URL = "https://www.eia.gov/electricity/gridmonitor/knownissues/xls/IPCO.xlsx"
HASH = "6f55e022baa4e70004c3f1acce1180bc70f19f0d946c7d969457a79dc81982d3"
BOISE = ZoneInfo("America/Boise")
PACIFIC = ZoneInfo("America/Los_Angeles")
HEADER = dict(
    A="BA",
    B="UTC time",
    C="Local date",
    D="Hour",
    F="Time zone",
    H="Demand forecast",
    I="Demand",
    O="Adjusted demand",
    BE="Adjusted SUN Gen",
    BG="Adjusted WND Gen",
)
YEARS = range(2021, 2027)


def extract(book):
    if sha256(book.read_bytes()).hexdigest() != HASH:
        raise ValueError("Review updated IPCO workbook")
    it = rows(book, set(HEADER))
    assert next(it) == HEADER
    for r in it:
        if not r:
            continue
        utc = (EPOCH + timedelta(hours=round(float(r["B"]) * 24) - 1)).replace(
            tzinfo=ZoneInfo("UTC")
        )
        local = utc.astimezone(BOISE)
        if local.year not in YEARS or local.month not in (6, 7, 8):
            continue
        pt = utc.astimezone(PACIFIC)
        assert (
            r["A"] == "IPCO"
            and r["F"] == "Pacific"
            and pt.hour + 1 == int(r["D"])
            and pt.date() == EPOCH.date() + timedelta(days=int(float(r["C"])))
        ), (utc, r)
        yield dict(
            date=local.date().isoformat(),
            hour_mt=local.hour,
            reported_mw=r.get("I", ""),
            demand=int(r["O"]),
            solar=int(r["BE"]),
            wind=int(r["BG"]),
            forecast=r.get("H", ""),
        )


def screen(data):
    expected = [
        ((date(y, 6, 1) + timedelta(days=i)).isoformat(), h)
        for y in YEARS
        for i in range(92)
        for h in range(24)
    ]
    assert [(r["date"], int(r["hour_mt"])) for r in data] == expected
    assert all(int(r["reported_mw"]) == int(r["demand"]) for r in data)
    for y in YEARS:
        local = [r for r in data if r["date"].startswith(str(y))]
        for k in ("demand", "less_sun_wind"):
            hourly = [
                (
                    int(r["demand"]) - (int(r["wind"]) + int(r["solar"]) if k != "demand" else 0),
                    int(r["hour_mt"]),
                    r["date"],
                )
                for r in local
            ]
            peak, ph, day = max(hourly)
            high = [max(x for x, h, d in hourly if h == t) for t in range(24)]
            # If several hours tie, the level is unique. The time reported is just one witness.
            top20 = sorted(hourly, reverse=True)[:20]
            if y == 2026 and k == "demand":
                assert (day, ph) == ("2026-07-20", 17)
            for q in (50, 100):
                a = (q - 18) // 2
                for tag, blocks in (
                    ("6pm", [(18, q)]),
                    ("4pm", [(16, q)]),
                    ("5pm", [(17, q)]),
                    ("split", [(15, a), (17, q - a)]),
                    ("split_round", [(15, 2 * q // 5), (17, 3 * q // 5)]),
                ):
                    delta = [
                        q * (10 <= h < 14) - sum(b for t, b in blocks if t <= h < t + 4)
                        for h in range(24)
                    ]
                    assert sum(delta) == 0 and sum(max(0, v) for v in delta) == q * 4
                    post = max(x + v for x, v in zip(high, delta))
                    worst20 = sum(x for x, h, d in top20) - sum(
                        sorted((x + delta[h] for x, h, d in hourly), reverse=True)[:20]
                    )
                    yield dict(
                        year=y,
                        metric=k,
                        mw=q,
                        pattern=tag,
                        peak=peak,
                        peak_date=day,
                        peak_start=ph,
                        gap_16=peak - high[16],
                        gap_20=peak - high[20],
                        relief_mw=peak - post,
                        top20_mean_relief=worst20 / 20,
                    )


def report(out):
    for q in (50, 100):
        for tag in ("6pm", "4pm", "5pm", "split", "split_round"):
            rows = [r for r in out if r["mw"] == q and r["pattern"] == tag]
            print(
                q,
                tag,
                "relief per summer (demand, less solar & wind)",
                [r["relief_mw"] for r in rows],
                "mean of top-20 changes",
                *[
                    round(sum(r["top20_mean_relief"] for r in rows[i::2]) / len(YEARS), 2)
                    for i in (0, 1)
                ],
            )
            if tag == "split":
                a = min(r["gap_16"] for r in rows)
                b = min(r["gap_20"] for r in rows)
                assert (a, b) == (18, 0)
                # A 4-hour time block can't cover hours beginning at 16 and 20 together.
                assert min(r["relief_mw"] for r in rows) == (q + a + b) / 2
                print("16:00 and 20:00 upper bound attained", (q + a + b) / 2)
    print("6pm vs split at 100 MW")
    for r in out:
        if r["pattern"] == "split" and r["mw"] == 100:
            print(*r.values())


def events(data):
    # Compare dates needed with hindsight to an advance trigger.
    from collections import defaultdict

    paths = defaultdict(list)
    for r in data:
        paths[r["date"]].append(r)
    f = {d: max(int(r["forecast"]) for r in g[15:21]) for d, g in paths.items()}
    for year in YEARS:
        days = [d for d in paths if d.startswith(str(year))]
        obs = [
            (
                r["date"],
                int(r["hour_mt"]),
                int(r["demand"]),
                int(r["demand"]) - int(r["wind"]) - int(r["solar"]),
            )
            for d in days
            for r in paths[d]
        ]
        peaks = [max(t[j] for t in obs) for j in [2, 3]]
        if year == 2023:
            assert [(t[2], t[3]) for t in obs if t[:2] == ("2023-07-20", 16)][0][0] == peaks[0] - 18
            assert next(t[3] for t in obs if t[:2] == ("2023-07-20", 20)) == peaks[1]
        cutoff = None
        active = []
        if year >= 2024:
            hist = sorted(v for d, v in f.items() if year - 3 <= int(d[:4]) < year)
            assert len(hist) == 276
            cutoff = hist[248]  # nearest-rank 90th percentile
            for d in days:
                if date.fromisoformat(d).day < 15 and d[5:7] == "06":
                    continue
                week_ago = (date.fromisoformat(d) - timedelta(days=6)).isoformat()
                if f[d] >= cutoff and len(active) < 15 and sum(k >= week_ago for k in active) < 4:
                    active.append(d)
        for q in (50, 100):
            a = (q - 18) // 2
            floor = (q + 18) // 2
            critical = sorted(
                {r[0] for r in obs if any(r[j] > peaks[j - 2] - floor for j in [2, 3])}
            )

            def relief(call):
                def delta(d, h):
                    if d not in call:
                        return 0
                    return q * (10 <= h < 14) - a * (15 <= h < 19) - (q - a) * (17 <= h < 21)

                return [peaks[j - 2] - max(r[j] + delta(*r[:2]) for r in obs) for j in [2, 3]]

            assert min(relief(critical)) >= floor
            weekdays = [d for d in critical if date.fromisoformat(d).weekday() < 5]
            print(
                year,
                q,
                "required dates",
                critical,
                "weekdays only",
                relief(weekdays),
                "threshold",
                cutoff,
                "calls, misses and reduction",
                len(active),
                sorted(set(critical) - set(active)),
                relief(active) if cutoff else "",
            )
            for d in days:
                yield dict(
                    date=d,
                    mw=q,
                    forecast_peak=f[d],
                    required=int(d in critical),
                    threshold=cutoff or "",
                    called=int(d in active) if cutoff else "",
                )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--book", type=Path)
    ap.add_argument("--save", type=Path)
    args = ap.parse_args()
    if args.book:
        if not args.save:
            ap.error("Provide --save with --book")
        data = list(extract(args.book))
        args.save.mkdir(exist_ok=True, parents=True)
        write(args.save / "idaho_summer.csv", data)
    else:
        with (ROOT / "idaho_summer.csv").open() as f:
            data = list(csv.DictReader(f))
    out = list(screen(data))
    report(out)
    daily = list(events(data))
    if args.save:
        args.save.mkdir(exist_ok=True, parents=True)
        write(args.save / "idaho_shift.csv", out)
        write(args.save / "idaho_events.csv", daily)
