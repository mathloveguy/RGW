"""Standalone reproducer for GSEE-01 (renewables-ninja/gsee).

Pinned HEAD: b2988a12fa5c85195e4fe723dc3eaadf77eee75e
Location: src/gsee/core/solarposition.py:384-396
Bug: sun_angles() broadcasts and indexes `altitude` by `idx_site` for partial
sunrise/sunset timesteps, but passes `pressure`, `temperature`, and
`atmos_refract` raw. Per-site (S,) arrays crash with ValueError.

Run:
    PYTHONPATH=/tmp/rgw_oss_4/solar-tea-buildings/gsee/src \
      /tmp/rgw_oss_4/solar-tea-buildings/venv/bin/python -B \
      projects/grid-computation/oss-audits-4/solar-tea-buildings/repros/GSEE-01_repro.py

Exit code: 1 if buggy (unpatched), 0 if fixed (patched).
"""

import sys

import numpy as np
import pandas as pd
from gsee.core import solarposition


def main() -> int:
    times = pd.date_range("2025-06-21 00:00", periods=24, freq="h", tz="UTC")
    pressure = np.array([101325.0, 90000.0])
    temperature = np.array([15.0, 5.0])
    atmos_refract = np.array([0.5667, 0.50])
    try:
        res = solarposition.sun_angles(
            times,
            lat=[40.0, 50.0],
            lon=[0.0, 10.0],
            pressure=pressure,
            temperature=temperature,
            atmos_refract=atmos_refract,
        )
        s0 = solarposition.sun_angles(
            times, lat=40.0, lon=0.0, pressure=pressure[0], temperature=temperature[0], atmos_refract=atmos_refract[0]
        )
        s1 = solarposition.sun_angles(
            times, lat=50.0, lon=10.0, pressure=pressure[1], temperature=temperature[1], atmos_refract=atmos_refract[1]
        )
        ok = np.allclose(res["apparent_elevation"][:, 0], s0["apparent_elevation"][:, 0]) and np.allclose(
            res["apparent_elevation"][:, 1], s1["apparent_elevation"][:, 0]
        )
        print(f"multi-site atmospheric arrays match single-site: {ok}")
        return 0 if ok else 1
    except Exception as exc:
        print(f"FAILED: {type(exc).__name__}: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
