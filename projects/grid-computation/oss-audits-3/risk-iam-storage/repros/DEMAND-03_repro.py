"""Reproducer for DEMAND-03: oemof/oemof-demand HeatBuilding.get_temperature_interval KeyError outside [-20, 40] C.

Target: oemof/oemof-demand @ fc05e6f2bec091d098ce8438252de3ac888aa1bd
File:   src/oemof/demand/bdew/heat_building.py:207-211

Run with:
  /tmp/rgw_oss_3/risk-iam-storage/venv-demand/bin/python DEMAND-03_repro.py [repo_path]
Exits 1 on unpatched code, 0 on patched code.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd


def main() -> int:
    repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_3/risk-iam-storage/oemof-demand")
    sys.path.insert(0, str(repo / "src"))

    from oemof.demand.bdew import HeatBuilding

    idx = pd.date_range("2025-01-01", periods=24, freq="h")
    failures = []
    for temp, expected_interval in [(-25.0, 1), (-21.0, 1), (40.5, 10), (45.0, 10)]:
        hb = HeatBuilding(
            idx, temperature=pd.Series(temp, index=idx), shlp_type="EFH",
            building_class=1, annual_heat_demand=10000, wind_class=0, holidays=[],
        )
        hb.df["temperature_geo"] = temp
        try:
            got = hb.get_temperature_interval()
        except Exception as exc:
            failures.append(f"T={temp} C raised {type(exc).__name__}: {exc}")
        else:
            if not np.all(got == expected_interval):
                failures.append(f"T={temp} C gave intervals={np.unique(got)}, expected [{expected_interval}]")

    if failures:
        for f in failures:
            print("FAIL:", f)
        return 1

    print("PASS: temperatures -25, -21, 40.5, 45 C clamp cleanly to boundary intervals 1 and 10.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
