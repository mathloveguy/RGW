"""Reproducer for gridstatus_01: ERCOT post-settlements tz_convert TypeError.

In gridstatus/ercot.py:1180-1184, _process_post_settlements_load_data passes
`ambiguous=True, nonexistent="shift_forward"` to `.dt.tz_convert(...)`.
pandas raises TypeError because tz_convert does not accept those arguments.

Exits 1 on unpatched HEAD, 0 on patched HEAD.
"""

import sys

import pandas as pd
from gridstatus.ercot import Ercot


def main() -> int:
    cols = ["COAST", "EAST", "FWEST", "NORTH", "NCENT", "SOUTH", "SCENT", "WEST", "ERCOT"]
    df = pd.DataFrame(
        [[ts] + [100.0] * 8 + [800.0] for ts in pd.date_range("2026-07-01 01:00", periods=3, freq="h", tz="UTC")],
        columns=["Hour Ending"] + cols,
    )
    ercot = Ercot()
    try:
        out = ercot._process_post_settlements_load_data(df)
    except TypeError as exc:
        print(f"FAIL (unpatched): TypeError: {exc}")
        return 1

    assert str(out["Interval End"].dt.tz) == "US/Central"
    assert (out["Interval End"] - out["Interval Start"] == pd.Timedelta(hours=1)).all()
    print("PASS: tz-aware Interval End converted cleanly to US/Central")
    return 0


if __name__ == "__main__":
    sys.exit(main())
