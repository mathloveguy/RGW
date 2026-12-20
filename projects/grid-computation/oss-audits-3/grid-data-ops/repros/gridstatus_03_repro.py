"""Reproducer for gridstatus_03: CAISO 7-day RTM forecast collapses DST fall-back.

In gridstatus/caiso/caiso.py:671-675, _parse_rtm_forecast_7day_csv calls
tz_localize(self.default_timezone, ambiguous=True, nonexistent="shift_forward")
unconditionally. On DST fall-back days, repeated 01:xx wall-clock timestamps
collapse onto PDT (-07:00), creating duplicate Interval Start/Interval End
timestamps and losing the PST (-08:00) hour.

Exits 1 on unpatched HEAD, 0 on patched HEAD.
"""

import sys

import pandas as pd
from gridstatus.caiso.caiso import CAISO


def main() -> int:
    times = [
        "11/01/2026 00:55",
        "11/01/2026 01:00",
        "11/01/2026 01:05",
        "11/01/2026 01:55",
        "11/01/2026 01:00",
        "11/01/2026 01:05",
        "11/01/2026 01:55",
        "11/01/2026 02:00",
    ]
    n = len(times)
    df = pd.DataFrame(
        {
            "Time": times,
            "Day-ahead demand forecast": [100.0 + i * 10.0 for i in range(n)],
            "Day-ahead net demand forecast": [80.0] * n,
            "Resource adequacy capacity forecast": [200.0] * n,
            "Net resource adequacy capacity forecast": [180.0] * n,
            "Reserve requirement": [20.0] * n,
            "Reserve requirement forecast": [20.0] * n,
            "Resource adequacy credits": [0.0] * n,
            "Demand": [100.0] * n,
            "Net Demand": [80.0] * n,
        }
    )
    out = CAISO()._parse_rtm_forecast_7day_csv(
        df, pd.Timestamp("2026-11-01", tz="US/Pacific")
    )
    dups = int(out["Interval End"].duplicated().sum())
    print(out[["Interval Start", "Interval End", "Day Ahead Demand Forecast"]].to_string())
    if dups > 0:
        print(f"FAIL (unpatched): {dups} duplicate Interval End timestamps on DST fall-back")
        return 1

    assert out["Interval End"].iloc[2] == pd.Timestamp("2026-11-01 01:05-07:00")
    assert out["Interval End"].iloc[5] == pd.Timestamp("2026-11-01 01:05-08:00")
    print("PASS: DST fall-back timestamps stay distinct across PDT and PST")
    return 0


if __name__ == "__main__":
    sys.exit(main())
