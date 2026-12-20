#!/usr/bin/env python3
"""Realistic full-year benchmark for PYPSAEUR-05 (PTES e_max_pu unclipped).

Uses PyPSA/pypsa-eur's own scaling, extrapolation, CentralHeatingTemperatureApproximator,
and PtesTemperatureApproximator on a deterministic 8,760 h synthetic temperate-Europe
ambient temperature trace (seed=42) for default-config 2023 -> 2050 (27 yr, 1%/yr).
"""

from __future__ import annotations

import argparse
import json
import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr


def _load_modules(repo: Path):
    for name in [
        "scripts.build_ptes_operations.ptes_temperature_approximator",
        "scripts.build_central_heating_temperature_profiles.central_heating_temperature_approximator",
        "scripts.build_central_heating_temperature_profiles.run",
    ]:
        sys.modules.pop(name, None)

    helpers = types.ModuleType("scripts._helpers")
    helpers.get_snapshots = lambda *_a, **_kw: None
    helpers.set_scenario_config = lambda *_a, **_kw: None
    saved_h = sys.modules.get("scripts._helpers")
    sys.modules["scripts._helpers"] = helpers

    # Stub geopandas only if absent in minimal venv
    saved_gpd = None
    if "geopandas" not in sys.modules:
        try:
            __import__("geopandas")
        except ModuleNotFoundError:
            saved_gpd = None
            sys.modules["geopandas"] = types.ModuleType("geopandas")

    sys.path.insert(0, str(repo))
    from scripts.build_central_heating_temperature_profiles.central_heating_temperature_approximator import (
        CentralHeatingTemperatureApproximator,
    )
    from scripts.build_central_heating_temperature_profiles.run import (
        extrapolate_missing_supply_temperatures_by_country,
        scale_temperature_to_investment_year,
    )
    from scripts.build_ptes_operations.ptes_temperature_approximator import (
        PtesTemperatureApproximator,
    )

    if saved_h is None:
        sys.modules.pop("scripts._helpers", None)
    else:
        sys.modules["scripts._helpers"] = saved_h
    return (
        CentralHeatingTemperatureApproximator,
        extrapolate_missing_supply_temperatures_by_country,
        scale_temperature_to_investment_year,
        PtesTemperatureApproximator,
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", required=True)
    args = ap.parse_args()

    CHTA, extrap, scale_yr, PtesTA = _load_modules(Path(args.repo))

    rng = np.random.default_rng(42)
    t = pd.date_range("2023-01-01", periods=8760, freq="h")
    doy = np.arange(8760) / 24.0
    # Synthetic Danish/Northern-EU ambient trace: 9.0 C mean, seasonal +/-9 C, diurnal +/-3 C, AR(1) noise
    noise = np.zeros(8760)
    for i in range(1, 8760):
        noise[i] = 0.96 * noise[i - 1] + rng.normal(0, 0.7)
    t_amb_vals = 9.0 - 9.0 * np.cos(2 * np.pi * (doy - 15) / 365.0) - 3.0 * np.cos(2 * np.pi * doy) + noise

    # Default config.default.yaml:726-749 values
    max_fwd_base = {"FR": 110.0, "DK": 75.0, "DE": 109.0, "CZ": 130.0, "FI": 115.0, "PL": 130.0, "SE": 102.0, "IT": 90.0}
    min_fwd_base = {"DE": 82.0}
    ret_base = {"DE": 58.0}
    rate = 0.01
    current_year, horizon = 2023, 2050
    max_top, min_bot = 90.0, 35.0

    # scale first then extrapolate (matching run.py:185-219)
    max_fwd = scale_yr(max_fwd_base, rate, horizon, current_year)
    min_fwd = extrap(max_fwd, scale_yr(min_fwd_base, rate, horizon, current_year))
    ret_yr = extrap(max_fwd, scale_yr(ret_base, rate, horizon, current_year))

    results = {"label": args.label, "horizon": horizon, "base_year": current_year, "reduction_rate": rate, "countries": {}}

    for ct in ["DK", "IT", "SE", "DE", "FR"]:
        amb = xr.DataArray(t_amb_vals, coords={"time": t}, dims=["time"])
        dh = CHTA(
            ambient_temperature=amb,
            max_forward_temperature=xr.DataArray(max_fwd[ct]),
            min_forward_temperature=xr.DataArray(min_fwd[ct]),
            fixed_return_temperature=xr.DataArray(ret_yr[ct]),
            lower_threshold_ambient_temperature=0.0,
            upper_threshold_ambient_temperature=10.0,
            rolling_window_ambient_temperature=72,
        )
        fwd = dh.forward_temperature
        ret = xr.DataArray(np.full(8760, ret_yr[ct]), coords={"time": t}, dims=["time"])
        ptes = PtesTA(fwd, ret, max_ptes_top_temperature=max_top, min_ptes_bottom_temperature=min_bot)
        emax = ptes.e_max_pu.values
        # Also report hours > 1.0 and mean/max capacity overstatement on 0.1 / 1.0 / 10.0 GWh_th stores
        results["countries"][ct] = {
            "T_fwd_min_C": float(fwd.min()),
            "T_fwd_max_C": float(fwd.max()),
            "T_ret_C": float(ret_yr[ct]),
            "e_max_pu_mean": float(emax.mean()),
            "e_max_pu_min": float(emax.min()),
            "e_max_pu_max": float(emax.max()),
            "hours_gt_1": int((emax > 1.0 + 1e-12).sum()),
            "mean_GWh_on_1GWh_store": float(emax.mean() * 1.0),
            "mean_GWh_on_10GWh_store": float(emax.mean() * 10.0),
        }

    # 4th-generation low-temp DH stress test: T_fwd swings 55..85 C, T_ret=25 C, max_top=80 C, min_bot=35 C
    fwd_4g = xr.DataArray(
        70.0 - 15.0 * np.cos(2 * np.pi * (doy - 15) / 365.0) + 10.0 * (t_amb_vals < 0.0),
        coords={"time": t},
        dims=["time"],
    )
    ret_4g = xr.DataArray(np.full(8760, 25.0), coords={"time": t}, dims=["time"])
    ptes_4g = PtesTA(fwd_4g, ret_4g, max_ptes_top_temperature=80.0, min_ptes_bottom_temperature=35.0)
    em4 = ptes_4g.e_max_pu.values
    results["low_temp_4g_dh"] = {
        "max_top_C": 80.0,
        "min_bot_C": 35.0,
        "T_ret_C": 25.0,
        "e_max_pu_mean": float(em4.mean()),
        "e_max_pu_max": float(em4.max()),
        "hours_gt_1": int((em4 > 1.0 + 1e-12).sum()),
        "mean_GWh_on_10GWh_store": float(em4.mean() * 10.0),
    }

    Path(args.out).write_text(json.dumps(results, indent=2))
    print(f"Wrote {args.out}: DK mean={results['countries']['DK']['e_max_pu_mean']:.6f} T_ret={results['countries']['DK']['T_ret_C']:.2f}C; 4G max={results['low_temp_4g_dh']['e_max_pu_max']:.6f} hrs>1={results['low_temp_4g_dh']['hours_gt_1']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
