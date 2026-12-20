"""Minimal reproducer for NatLabRockies/rdtools RDTOOLS-03.

Pinned commit: b5eb6e2d76f18b07fbb61bc3901c2a3b06612073

Root cause:
    In rdtools/availability.py:553-555, `AvailabilityAnalysis._combine_losses()`
    computes `actual_production = resampled_cumulative.last() - resampled_cumulative.first()`.
    Because `energy_cumulative` is right-labeled, the cumulative meter reading
    at the start of each rollup period after the first is the previous period's
    `last()`, not the current period's `first()`. Subtracting `.first()` omits
    the production of the first interval in every subsequent rollup period (for
    daily data with monthly rollup, 1 full day = 3.2%-3.6% of each month).

Usage:
    DYLD_LIBRARY_PATH=<venv-rdtools>/lib/python3.12/site-packages/sklearn/.dylibs \
      python -B repro_rdtools_03_availability_rollup_first.py [--verify-fix]
"""

from __future__ import annotations

import argparse
import sys

import numpy as np
import pandas as pd

from rdtools.availability import AvailabilityAnalysis


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true")
    args = parser.parse_args()

    times = pd.date_range("2019-01-01 00:00", "2019-03-31 23:00", freq="D")
    p = pd.Series(100.0, index=times)
    e = p.cumsum() * 24.0
    inv = pd.DataFrame({"inv1": p})

    aa = AvailabilityAnalysis(p, inv, e, p)
    aa.run(rollup_period="ME")
    actual = aa.results["actual_production"].values
    print(f"monthly actual_production={actual.tolist()} (Feb true=67200, Mar true=74400)")

    if args.verify_fix:
        # Period 0 has no prior period reading in series, so fallback to .first() (72000).
        np.testing.assert_allclose(actual, [72000.0, 67200.0, 74400.0], atol=1e-6)
        print("RESULT: FIX VERIFIED")
    else:
        np.testing.assert_allclose(actual, [72000.0, 64800.0, 72000.0], atol=1e-6)
        print("RESULT: BUG CONFIRMED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
