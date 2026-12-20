"""Minimal reproducer for NatLabRockies/rdtools RDTOOLS-02.

Pinned commit: b5eb6e2d76f18b07fbb61bc3901c2a3b06612073

Root cause:
    In rdtools/availability.py:442, `AvailabilityAnalysis._calc_loss_system()`
    computes `start_minus_one = all_times[all_times.get_loc(start) - 1]`. When
    a dataset begins inside a full-system outage (`start == all_times[0]`,
    explicitly handled at lines 427-429), index `0 - 1 = -1` wraps around to
    `all_times[-1]`, taking the final cumulative meter reading as
    `energy_start`. This produces a large negative `energy_actual`, classifying
    the outage as `'unknown'` with `loss = NaN` (losing 2,488.5 Wh in this case).

Usage:
    DYLD_LIBRARY_PATH=<venv-rdtools>/lib/python3.12/site-packages/sklearn/.dylibs \
      python -B repro_rdtools_02_availability_start_wrap.py [--verify-fix]
"""

from __future__ import annotations

import argparse
import sys

import numpy as np
import pandas as pd
import pvlib

from rdtools.availability import AvailabilityAnalysis


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true")
    args = parser.parse_args()

    times = pd.date_range("2019-01-01", "2019-01-10 23:45", freq="15min", tz="US/Eastern")
    loc = pvlib.location.Location(40, -80, altitude=0)
    base = loc.get_clearsky(times, model="haurwitz")["ghi"]
    inv = pd.DataFrame({"inv1": base})
    meter_p = base.copy()
    meter_p.loc["2019-01-01"] = 0.0
    meter_e = meter_p.cumsum() / 4.0
    inv.loc["2019-01-01", "inv1"] = 0.0

    aa = AvailabilityAnalysis(meter_p, inv, meter_e, base)
    aa.run()
    row = aa.outage_info.iloc[0]
    print(
        f"outage[0]: start={row['start']}, energy_expected={row['energy_expected']:.2f}, "
        f"energy_start={row['energy_start']:.2f}, energy_end={row['energy_end']:.2f}, "
        f"type={row['type']!r}, loss={row['loss']}"
    )

    if args.verify_fix:
        assert np.isclose(row["energy_start"], 0.0, atol=1e-6)
        assert row["type"] == "real"
        assert np.isclose(row["loss"], row["energy_expected"], rtol=1e-4)
        print("RESULT: FIX VERIFIED")
    else:
        assert row["energy_start"] > 20000.0
        assert row["type"] == "unknown"
        assert np.isnan(row["loss"])
        print("RESULT: BUG CONFIRMED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
