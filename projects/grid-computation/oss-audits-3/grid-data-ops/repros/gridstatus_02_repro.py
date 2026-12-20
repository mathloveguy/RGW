"""Reproducer for gridstatus_02: ERCOT post-settlements swaps fall-back DST hours.

In gridstatus/ercot.py:1208-1246, _process_post_settlements_load_data strips
the " DST" suffix from the second repeated 02:00 row, localizes both to CST
(01:00-06:00 start), and then subtracts 1 hour from duplicate_indices[1]
(the second, CST row) instead of duplicate_indices[0] (the first, CDT row).
This silently swaps the two repeated 1-2 AM hourly load values on DST fall-back
days.

Exits 1 on unpatched HEAD, 0 on patched HEAD.
"""

import sys

import pandas as pd
from gridstatus.ercot import Ercot


def main() -> int:
    cols = ["COAST", "EAST", "FWEST", "NORTH", "NCENT", "SOUTH", "SCENT", "WEST", "ERCOT"]
    rows = [
        ("11/01/2026 01:00", 100.0),      # 00:00-05:00 -> 01:00-05:00 (800)
        ("11/01/2026 02:00", 200.0),      # 1st 1-2 AM CDT: 01:00-05:00 (1600)
        ("11/01/2026 02:00 DST", 300.0),  # 2nd 1-2 AM CST: 01:00-06:00 (2400)
        ("11/01/2026 03:00", 400.0),      # 02:00-06:00 -> 03:00-06:00 (3200)
    ]
    df = pd.DataFrame([[ts] + [v] * 8 + [v * 8] for ts, v in rows], columns=["Hour Ending"] + cols)
    out = Ercot()._process_post_settlements_load_data(df)
    ercot_vals = out["ERCOT"].tolist()
    print(out[["Interval Start", "Interval End", "ERCOT"]].to_string())
    if ercot_vals != [800.0, 1600.0, 2400.0, 3200.0]:
        print(f"FAIL (unpatched): expected [800, 1600, 2400, 3200] (CDT before CST), got {ercot_vals}")
        return 1
    assert out.loc[1, "Interval Start"] == pd.Timestamp("2026-11-01 01:00-05:00")
    assert out.loc[2, "Interval Start"] == pd.Timestamp("2026-11-01 01:00-06:00")
    print("PASS: fall-back DST hours preserved in chronological CDT -> CST order")
    return 0


if __name__ == "__main__":
    sys.exit(main())
