#!/usr/bin/env python3
"""Standalone reproducer for PYPSAEUR-06: river water temperature crash.

Target: scripts/build_surface_water_heat_potentials/approximators/river_water_heat_approximator.py:112
Unpatched: exits 1 (AttributeError: 'DataArray' object has no attribute 'frequency').
Patched:   exits 0 (computes valid rolling river temperature).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

REPO = Path(
    os.environ.get(
        "PYPSAEUR_REPO", "/tmp/rgw_oss_3/pypsaeur-sector-heat/pypsa-eur"
    )
)


def main() -> int:
    sys.path.insert(0, str(REPO))
    from scripts.build_surface_water_heat_potentials.approximators.river_water_heat_approximator import (
        RiverWaterHeatApproximator,
    )

    t = pd.date_range("2020-01-01", periods=48, freq="h")
    ambient = xr.DataArray(
        np.full(len(t), 12.434),
        coords={"time": t},
        dims=["time"],
    )
    try:
        res = RiverWaterHeatApproximator._approximate_river_temperature(ambient)
    except Exception as exc:
        print(f"FAIL: raised {type(exc).__name__}: {exc} (PYPSAEUR-06)")
        return 1

    # At T_amb == k3 (12.434 °C), formula equals k1 + k2 / 2 = -0.957 + 14.106 = 13.149 °C
    expected = -0.957 + 28.212 / 2.0
    got = float(res.isel(time=-1))
    print(f"river temperature at T_amb=k3: got={got:.6f} °C expected={expected:.6f} °C")
    if not np.allclose(res.values, expected, rtol=1e-9):
        print("FAIL: unexpected river temperature value")
        return 1
    print("PASS: river temperature approximation runs without AttributeError")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
