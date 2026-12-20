"""Standalone reproducer for XCLIM-02: wind_power_potential declares undefined [air_density] unit dimension.

Repo: Ouranosinc/xclim @ 856b29603c25e5a21f5eb323f9c7afcb3396dc6f
File: src/xclim/compute/converters.py:3040-3046 (wind_power_potential)
"""

from __future__ import annotations

import sys

import numpy as np
import xarray as xr
from xclim.compute.converters import wind_power_potential as wind_power_potential_compute
from xclim.indicators.convert import wind_power_potential as wind_power_potential_indicator


def main() -> int:
    ws = xr.DataArray(
        np.array([0.0, 8.0, 15.0], dtype=np.float64),
        dims=["time"],
        coords={"time": [0, 1, 2]},
        attrs={"units": "m/s"},
    )
    rho = xr.DataArray(
        np.array([1.225, 1.225, 1.225], dtype=np.float64),
        dims=["time"],
        coords={"time": [0, 1, 2]},
        attrs={"units": "kg/m^3"},
    )

    errors: list[str] = []
    out_compute = None
    out_indicator = None

    try:
        out_compute = wind_power_potential_compute(ws, air_density=rho)
        print(f"compute   values: {out_compute.values!r}")
    except Exception as exc:
        msg = f"compute raised {type(exc).__name__}: {exc}"
        print(msg)
        errors.append(msg)

    try:
        out_indicator = wind_power_potential_indicator(ws, air_density=rho)
        ind_da = (
            out_indicator["wind_power_potential"]
            if isinstance(out_indicator, xr.Dataset)
            else out_indicator
        )
        print(f"indicator values: {ind_da.values!r}")
    except Exception as exc:
        msg = f"indicator raised {type(exc).__name__}: {exc}"
        print(msg)
        errors.append(msg)
        ind_da = None

    if errors:
        print("FAIL: wind_power_potential crashes whenever air_density is supplied.")
        return 1

    expected = wind_power_potential_compute(ws).values
    print(f"expected  values (std 1.225 kg/m^3): {expected!r}")
    if (
        out_compute is not None
        and ind_da is not None
        and np.allclose(out_compute.values, expected, equal_nan=True)
        and np.allclose(ind_da.values, expected, equal_nan=True)
    ):
        print("PASS: air_density='kg/m^3' accepted and matches standard-density output.")
        return 0

    print("FAIL: air_density output differs from standard-density reference.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
