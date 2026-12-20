"""Standalone reproducer for XCLIM-01: wind_power_potential converts NaN to 0.0.

Repo: Ouranosinc/xclim @ 856b29603c25e5a21f5eb323f9c7afcb3396dc6f
File: src/xclim/compute/converters.py:3137-3146 (_wind_power_factor)
"""

from __future__ import annotations

import sys

import numpy as np
import xarray as xr
from xclim.compute.converters import wind_power_potential as wind_power_potential_compute
from xclim.indicators.convert import wind_power_potential as wind_power_potential_indicator


def main() -> int:
    ws = xr.DataArray(
        np.array([0.0, 8.0, np.nan, 15.0], dtype=np.float64),
        dims=["time"],
        coords={"time": [0, 1, 2, 3]},
        attrs={"units": "m/s"},
    )

    out_compute = wind_power_potential_compute(ws)
    out_indicator = wind_power_potential_indicator(ws)
    ind_da = (
        out_indicator["wind_power_potential"]
        if isinstance(out_indicator, xr.Dataset)
        else out_indicator
    )

    expected = np.array(
        [0.0, (8.0**3 - 3.5**3) / (13.0**3 - 3.5**3), np.nan, 1.0],
        dtype=np.float64,
    )
    print(f"compute   values: {out_compute.values!r}")
    print(f"indicator values: {ind_da.values!r}")
    print(f"expected  values: {expected!r}")

    ok_compute = np.allclose(out_compute.values, expected, equal_nan=True)
    ok_indicator = np.allclose(ind_da.values, expected, equal_nan=True)
    if ok_compute and ok_indicator:
        print("PASS: NaN preserved in both compute and indicator wind_power_potential.")
        return 0

    print("FAIL: NaN wind_speed silently mapped to 0.0 (or wrong value).")
    return 1


if __name__ == "__main__":
    sys.exit(main())
