#!/usr/bin/env python3
"""Compare Idaho planning-area peak labels and replay a fixed customer schedule.

Run with the pinned inputs in IDAHO_CLOCK.md once using --raw and --save.
No download or DuckDB needed for the included subset.
"""

import argparse, csv
from datetime import date
from pathlib import Path
from statistics import correlation, mean
from michigan_cems import write

ROOT = Path(__file__).resolve().parent
YEARS = range(2021, 2026)


def extract(raw, form1):
    import duckdb
    from michigan_peaks import source
    from idaho_714_shift import load

    pa = load(raw)
    t = duckdb.read_parquet(str(source(form1, "monthly_peaks_and_output_401b_duration.parquet")))
    cols = "start_date,month_axis,day_of_monthly_peak,hour_of_monthly_peak,monthly_peak_load"
    dates = (
        t.filter("entity_id='C000620' AND day_of_monthly_peak IS NOT NULL").project(cols).fetchall()
    )
    summary = {}
    for y, m, d, h, v in dates:
        month = {"June": 6, "July": 7, "August": 8}.get(m.split(":")[1].removesuffix("Member"))
        if not month:
            continue
        key = int(y[:4]), month
        assert summary.setdefault(key, (int(d), int(h), int(v))) == (d, h, v)
    assert len(summary) == 15
    for y in YEARS:
        for (day, h), mw in sorted(pa[y].items()):
            d, t, v = summary[y, day.month]
            assert mw == int(mw)
            yield dict(
                day=day.isoformat(), he714=h, mw=int(mw), form1_day=d, form1_hour=t, form1_mw=v
            )


def compare(data, ba):
    for y in YEARS:
        g = [r for r in data if r["day"].startswith(str(y))]
        x = {(r["day"], int(r["he714"])): int(r["mw"]) for r in g}
        assert len(x) == len(g) == 92 * 24
        offsets = set()
        for m in (6, 7, 8):
            keep = [r for r in g if int(r["day"][5:7]) == m]
            ((d, t, v),) = {
                (int(r["form1_day"]), int(r["form1_hour"]), int(r["form1_mw"])) for r in keep
            }
            best = max(int(r["mw"]) for r in keep)
            chron = [r for r in keep if int(r["mw"]) == best]
            assert best == v and len(chron) == 1 and int(chron[0]["day"][-2:]) == d
            offsets.add(t - int(chron[0]["he714"]))
        (lag,) = offsets
        print(y, "Form 1 minus Form 714 in hours", lag)
        for k in (-1, 0, 1):
            pairs = [
                (x[d, h] - x[d, h - 1], ba[d, h + k - 1] - ba[d, h + k - 2])
                for d, h in x
                if 3 <= h <= 23
            ]
            print(
                k,
                "change correlation, mean abs difference",
                round(correlation(*zip(*pairs)), 3),
                round(mean(abs(i - j) for i, j in pairs), 1),
            )
        # offset 0 treats HE19 as 18:00–19:00 on Boise summer clock. +1 treats MST literally.
        for tag, off in (("as_labeled", 0), ("fixed_mst", 1), ("form1", lag)):
            clock = [(h - 1 + off, d, v) for (d, h), v in x.items()]
            peak = max(x.values())
            for q in (50, 100):
                a = (q - 18) // 2
                b = (q - 12) // 2
                patterns = {
                    "6pm": [(18, q)],
                    "5pm": [(17, q)],
                    "4pm": [(16, q)],
                    "ba_split": [(15, a), (17, q - a)],
                    "joint_split": [(15, b), (17, q - b)],
                }
                for name, blocks in patterns.items():
                    delta = {
                        h: q * (10 <= h < 14) - sum(v for t, v in blocks if t <= h < t + 4)
                        for h in range(25)
                    }
                    assert sum(delta.values()) == 0 and all(delta[h] == 0 for h in (0, 24))
                    relief = peak - max(v + delta[h] for h, d, v in clock)
                    yield dict(
                        year=y,
                        clock=tag,
                        offset_h=off,
                        pattern=name,
                        mw=q,
                        peak=peak,
                        relief=relief,
                        gap16=peak - max(v for h, d, v in clock if h == 16),
                        gap20=peak - max(v for h, d, v in clock if h == 20),
                    )


def morning(records, previous, output):
    # This retrospective test calls separately scheduled groups, once per group per day.
    from idaho_714_shift import calls

    pa = {
        year: {
            (date.fromisoformat(r["day"]), int(r["he714"])): int(r["mw"])
            for r in records
            if r["day"].startswith(str(year))
        }
        for year in YEARS
    }
    for y in range(2022, 2026):
        trigger, dates = calls(pa[y - 1], pa[y])
        dates = set(dates)
        assert len(dates) <= 15
        off = next(r["offset_h"] for r in output if r["clock"] == "form1" and r["year"] == y)
        season = [r for r in previous if r["date"].startswith(str(y))]
        for q in (50, 100):
            b = (q - 12) // 2

            def delta(day, h):
                if day not in dates:
                    return 0
                return q * (10 <= h < 14) - b * (15 <= h < 19) - (q - b) * (17 <= h < 21)

            def change(pairs):
                assert sum(d for x, d in pairs) == 0
                return max(x for x, d in pairs) - max(x + d for x, d in pairs)

            area = change([(v, delta(day, h - 1 + off)) for (day, h), v in pa[y].items()])
            broad = []
            for n in [0, 1]:
                broad.append(
                    change(
                        [
                            (
                                int(r["demand"]) - n * (int(r["solar"]) + int(r["wind"])),
                                delta(date.fromisoformat(r["date"]), int(r["hour_mt"])),
                            )
                            for r in season
                        ]
                    )
                )
            print(y, q, "trigger", trigger, "calls", len(dates), "relief", area, *broad)
            yield dict(
                year=y,
                mw=q,
                trigger=trigger,
                days=len(dates),
                pa_relief=area,
                ba_relief=broad[0],
                residual_relief=broad[1],
                called=" ".join(d.isoformat() for d in sorted(dates)),
            )


def replay(records):
    with (ROOT / "idaho_summer.csv").open() as f:
        previous = list(csv.DictReader(f))
    ba = {(r["date"], int(r["hour_mt"])): int(r["demand"]) for r in previous}
    output = list(compare(records, ba))
    for q in [50, 100]:
        for tag in ("as_labeled", "fixed_mst", "form1"):
            for pattern in ("6pm", "5pm", "4pm", "ba_split", "joint_split"):
                rows = [
                    r
                    for r in output
                    if r["pattern"] == pattern and r["mw"] == q and r["clock"] == tag
                ]
                print(q, tag, pattern, [r["relief"] for r in rows])
                if pattern == "joint_split":
                    print("16,20 gaps", [(r["gap16"], r["gap20"]) for r in rows])
        share = (q - 12) // 2
        for y in range(2021, 2027):
            for n in [0, 1]:
                values = [
                    (int(r["hour_mt"]), int(r["demand"]) - n * (int(r["solar"]) + int(r["wind"])))
                    for r in previous
                    if int(r["date"][:4]) == y
                ]
                before = max(v for h, v in values)
                after = max(
                    v + q * (10 <= h < 14) - share * (15 <= h < 19) - (q - share) * (17 <= h < 21)
                    for h, v in values
                )
                print("BA joint", q, y, n, before - after)
    return output, list(morning(records, previous, output))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw", type=Path)
    ap.add_argument("--form1", type=Path)
    ap.add_argument("--save", type=Path)
    args = ap.parse_args()
    if args.raw:
        if not (args.form1 and args.save):
            ap.error("Specify --form1 and --save")
        records = list(extract(args.raw, args.form1))
        args.save.mkdir(exist_ok=True, parents=True)
        write(args.save / "idaho_planning.csv", records)
    else:
        with (ROOT / "idaho_planning.csv").open() as f:
            records = list(csv.DictReader(f))
    result, calls_out = replay(records)
    if args.save:
        args.save.mkdir(exist_ok=True, parents=True)
        write(args.save / "idaho_clock.csv", result)
        write(args.save / "idaho_calls.csv", calls_out)
