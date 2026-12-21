"""Idaho Power 2021–25 planning-area peak replay.

Run python3 idaho_714_shift.py LOCAL_DIR with duckdb installed.
Download each named Parquet file from BASE into LOCAL_DIR. No network calls.
Form 714 Part III, schedules 1 and 2 only. Hours 01–24 are hour-ending.
Positive numbers are MW of summer peak relief. This is a load-shape check.
"""

from collections import defaultdict
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
import sys

BASE = "https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/stable/ferc714_xbrl/"
STEM = "planning_area_hourly_demand_and_forecast_summer_and_winter_peak_demand_and_annual_net_energy_for_load"
ENTITY = "C000620"
YEARS = range(2021, 2026)


def load(folder):
    import duckdb

    def table(name, digest):
        path = folder / (name + ".parquet")
        if not path.is_file():
            raise FileNotFoundError(f"Download {BASE}{path.name} into {folder}")
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Review changed source {path}")
        return duckdb.read_parquet(str(path)).filter(f"entity_id='{ENTITY}'")

    raw = table(
        STEM + "_03_2_instant", "cdda4e00d0e3ea733fd0c9f674fb9d381aba5d8c32c0ee51f9a9448edbb43012"
    )
    zones = table(
        STEM + "_03_2_duration", "b795a59fa9bd45eee3d64b418010d7ed0b9dfe44742613377aeb945f283d6a5f"
    )
    comp = table(
        "electric_utilities_that_compose_the_planning_area_03_1_duration",
        "1cec83d77a7e77d259a51dcddbf1c9ed49e5db20dbe0753d2271e0270babc31a",
    )
    annual = comp.project(
        "filing_name,start_date,electric_utility_name,electric_utility_coincident_peak_demand_summer"
    ).fetchall()
    assert len(annual) == 5 and {r[2] for r in annual} == {"Idaho Power Company"}
    filing = {int(start[:4]): f for f, start, _, _ in annual}
    peaks = {int(start[:4]): mw for _, start, _, mw in annual}
    assert set(peaks) == set(YEARS)
    zone = {
        (f, day): tz for f, day, tz in zones.project("filing_name,start_date,time_zone").fetchall()
    }
    data = defaultdict(dict)
    for f, stamp, mw in raw.project(
        "filing_name,date,planning_area_hourly_demand_megawatts"
    ).fetchall():
        day = date.fromisoformat(stamp[:10])
        if day.month not in (6, 7, 8):
            continue
        assert stamp[13:] == ":00:00" and zone[f, stamp[:10]] == "MST"
        h = int(stamp[11:13])
        assert filing[day.year] == f and mw > 0 and (day, h) not in data[day.year]
        data[day.year][day, h] = mw
    for year in YEARS:
        expected = {
            (date(year, 6, 1) + timedelta(days=i), h) for i in range(92) for h in range(1, 25)
        }
        assert data[year].keys() == expected and max(data[year].values()) == peaks[year]
    assert data[2024][date(2024, 7, 22), 19] == peaks[2024] == 3793
    return data


def shift(values, amount, start, recovery=10, days=None):
    """Move a 4 h block to earlier that day. Fixed 10–14 unless stated."""
    assert recovery + 4 <= start and start + 4 <= 24
    before = max(values.values())

    def change(day, h):
        if days is not None and day not in days:
            return 0
        return amount * ((recovery < h <= recovery + 4) - (start < h <= start + 4))

    shifted = {k: mw + change(*k) for k, mw in values.items()}
    assert sum(shifted.values()) == sum(values.values()) and min(shifted.values()) > 0
    binding = max(sorted(shifted), key=shifted.get)
    return int(before - shifted[binding]), binding


def eligible(day):
    # Summer subset of Idaho Power Schedule 82. Labor Day falls outside June–August.
    fourth = date(day.year, 7, 4)
    observed = fourth + timedelta(days={5: -1, 6: 1}.get(fourth.weekday(), 0))
    return date(day.year, 6, 15) <= day and day.weekday() < 5 and day != observed


def calls(previous, current):
    # One exploratory trigger. No dependence on a later hour or later day this summer.
    # HE08 on the filed clock is 09:00 MDT if the MST metadata is literal.
    # Moving production into 10–14 MDT would need a separate early scheduling agreement.
    prior = sorted(
        (v for (day, h), v in previous.items() if h == 8 and eligible(day)), reverse=True
    )
    trigger = prior[14]  # 15 full four-hour calls fit in 60 hours
    selected = []
    for day in sorted({d for d, h in current if eligible(d)}):
        if len(selected) == 15:
            break
        same_week = sum(d.isocalendar().week == day.isocalendar().week for d in selected)
        if same_week < 4 and current[day, 8] >= trigger:
            selected.append(day)
    return int(trigger), selected


def main(folder):
    data = load(folder)
    print("Hour-ending labels as filed in MST. Recovery 10–14 except both-earlier 09–13.")
    print("If taken literally, 15, 16, 17 MST correspond to 16, 17, 18 MDT.")
    print(
        "Year | MW | baseline | 18–22 | 17–21 | 16–20 | 15–19 | both-earlier 17–21 | both-earlier 16–20 | both-earlier 15–19"
    )
    for year in YEARS:
        values = data[year]
        for mw in (50, 100):
            tests = [(18, 10), (17, 10), (16, 10), (15, 10), (17, 9), (16, 9), (15, 9)]
            reductions = [shift(values, mw, start, rebound)[0] for start, rebound in tests]
            print(year, mw, int(max(values.values())), *reductions, sep=" | ")
    print("Hindsight minimum calls for full 50 MW relief at 16–20 with 10–14 recovery")
    for year in YEARS:
        values = data[year]
        # Every day initially above the target must be called. Check that they suffice.
        days = sorted({d for (d, h), mw in values.items() if mw > max(values.values()) - 50})
        gain, _ = shift(values, 50, 16, days=set(days))
        assert gain == 50 and len(days) <= 15
        assert all(d.weekday() < 5 and d >= date(year, 6, 15) for d in days)
        assert max(sum(0 <= (d - e).days < 7 for e in days) for d in days) <= 4
        before = max(values, key=values.get)
        orig_after = shift(values, 50, 18)[1]
        print(
            year,
            f"peak {before[0]} HE{before[1]}, after 18–22 shift {orig_after[0]} HE{orig_after[1]}",
            ", ".join(d.strftime("%b %d") for d in days),
            sep=" | ",
        )

    print("50 MW morning trigger, capped at 4 calls/week and 15 for June–August.")
    print("Filed-clock relief uses recovery 09–13. Parentheses use 10–14.")
    print("Year | prior HE08 threshold | hours | 15–19 | 16–20 | 17–21 | 18–22 | call dates")
    for year in list(YEARS)[1:]:
        trigger, days = calls(data[year - 1], data[year])
        gains = []
        for start in (15, 16, 17, 18):
            a, b = [shift(data[year], 50, start, rebound, set(days))[0] for rebound in (9, 10)]
            gains.append(f"{a} ({b})")
        print(
            year,
            trigger,
            len(days) * 4,
            *gains,
            ", ".join(d.strftime("%b %d") for d in days),
            sep=" | ",
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
