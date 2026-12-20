#!/usr/bin/env python3
"""Standalone reproducer for PYPSAEUR-05: PTES e_max_pu unclipped above 1.0.

Target: scripts/build_ptes_operations/ptes_temperature_approximator.py:104-108
Unpatched: exits 1 (e_max_pu = 1.1818 > 1.0 and overstates delta-T below T_min).
Patched:   exits 0 (0 <= e_max_pu <= 1 and return temp bounded at T_min).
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
    from scripts.build_ptes_operations.ptes_temperature_approximator import (
        PtesTemperatureApproximator,
    )

    t = pd.date_range("2050-01-01", periods=3, freq="h")
    # Case 1: T_fwd = 90 °C, T_ret = 25 °C < T_min = 35 °C -> 65/55 = 1.1818 unpatched
    # Case 2: T_fwd = 70 °C, T_ret = 25 °C < T_min = 35 °C -> 45/55 = 0.8182 vs 35/55 = 0.6364
    # Case 3: default-config DK 2050-scaled (30 yr at 1%/yr): 75*0.99^30 = 55.48, 39.91*0.99^30 = 29.52
    fwd = xr.DataArray([90.0, 70.0, 75.0 * 0.99**30], coords={"time": t}, dims=["time"])
    ret = xr.DataArray(
        [25.0, 25.0, (58.0 * 75.0 / 109.0) * 0.99**30],
        coords={"time": t},
        dims=["time"],
    )

    ptes = PtesTemperatureApproximator(
        forward_temperature=fwd,
        return_temperature=ret,
        max_ptes_top_temperature=90.0,
        min_ptes_bottom_temperature=35.0,
    )
    got = ptes.e_max_pu.values
    expected = np.array([1.0, (70.0 - 35.0) / 55.0, (75.0 * 0.99**30 - 35.0) / 55.0])

    for label, g, e in zip(
        ["T_fwd=90, T_ret=25", "T_fwd=70, T_ret=25", "DK 30yr scaled"], got, expected
    ):
        print(
            f"{label}: got={g:.6f} expected={e:.6f} (ratio={g / e:.4f}, {(g / e - 1) * 100:+.2f}%)"
        )

    if not np.allclose(got, expected, rtol=1e-6, atol=1e-9):
        print("FAIL: PTES e_max_pu exceeds 1.0 or ignores min_ptes_bottom_temperature (PYPSAEUR-05)")
        return 1
    print("PASS: PTES e_max_pu stays within [0, 1] and respects min_ptes_bottom_temperature")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
