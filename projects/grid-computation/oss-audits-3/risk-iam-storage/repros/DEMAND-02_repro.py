"""Reproducer for DEMAND-02: oemof/oemof-demand HeatBuilding.weighted_temperature hardcodes hourly np.roll offsets.

Target: oemof/oemof-demand @ fc05e6f2bec091d098ce8438252de3ac888aa1bd
File:   src/oemof/demand/bdew/heat_building.py:116-137

Run with:
  /tmp/rgw_oss_3/risk-iam-storage/venv-demand/bin/python DEMAND-02_repro.py [repo_path]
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

    # 10-day temperature step: 0 C on Jan 1-5, 10 C on Jan 6-10
    expected_day6 = 10.0 / 1.875  # 5.333333 C all day on Jan 6

    idx_1h = pd.date_range("2025-01-01", periods=10 * 24, freq="h")
    temp_1h = pd.Series(np.where(idx_1h < "2025-01-06", 0.0, 10.0), index=idx_1h)
    hb_1h = HeatBuilding(
        idx_1h, temperature=temp_1h, shlp_type="EFH", building_class=1,
        annual_heat_demand=10000, ww_incl=True, wind_class=0, holidays=[],
    )
    p_1h = hb_1h.get_bdew_profile()
    day6_1h = float(p_1h.loc["2025-01-06"].sum())

    idx_15m = pd.date_range("2025-01-01", periods=10 * 96, freq="15min")
    temp_15m = pd.Series(np.where(idx_15m < "2025-01-06", 0.0, 10.0), index=idx_15m)
    hb_15m = HeatBuilding(
        idx_15m, temperature=temp_15m, shlp_type="EFH", building_class=1,
        annual_heat_demand=10000, ww_incl=True, wind_class=0, holidays=[],
    )
    p_15m = hb_15m.get_bdew_profile()
    wt_15m_day6 = hb_15m.weighted_temperature("geometric_series").loc["2025-01-06"]
    day6_15m = float(p_15m.loc["2025-01-06"].sum())

    max_temp_err = float(np.max(np.abs(wt_15m_day6.to_numpy() - expected_day6)))
    if max_temp_err > 1e-6:
        pct_energy_err = (day6_15m / day6_1h - 1.0) * 100.0
        print(
            f"FAIL: 15min day-6 weighted_temperature range=[{wt_15m_day6.min():.6f}, {wt_15m_day6.max():.6f}] C "
            f"(expected constant {expected_day6:.6f} C, max err={max_temp_err:+.6f} C); "
            f"day-6 heat demand={day6_15m:.2f} vs 1h={day6_1h:.2f} kWh ({pct_energy_err:+.1f}%)"
        )
        return 1

    print(
        f"PASS: 15min day-6 weighted_temperature constant {expected_day6:.6f} C "
        f"(max err={max_temp_err:.2e}); day-6 heat demand={day6_15m:.2f} vs 1h={day6_1h:.2f} kWh."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
