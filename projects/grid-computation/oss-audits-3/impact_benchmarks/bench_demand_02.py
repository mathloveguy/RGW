#!/usr/bin/env python3
"""Full-year 15-min (35,040 step) BDEW space-heat benchmark for DEMAND-02.

Generates a deterministic German-like annual outdoor temperature profile
(seasonal sinusoid + diurnal swing + realistic winter cold snaps / warm fronts,
clamped inside [-10, 30] C) and compares `HeatBuilding.get_bdew_profile()` at
15-min vs 1-h resolution for both EFH (residential) and GHD (commercial).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def synth_temp(idx: pd.DatetimeIndex, seed: int = 42) -> pd.Series:
    # Build on 1h first, then interpolate to 15min so both resolutions represent the same weather year.
    idx_1h = pd.date_range("2025-01-01", periods=8760, freq="h")
    t_h = np.arange(8760, dtype=float)
    rng = np.random.default_rng(seed)
    seasonal = 10.0 - 9.5 * np.cos(2 * np.pi * (t_h / 24.0 - 15.0) / 365.0)
    diurnal = 3.5 * np.sin(2 * np.pi * (t_h - 8.0) / 24.0)
    # Synoptic fronts (AR(1) daily anomalies, +/- 8 C swings).
    syn_d = np.zeros(365)
    for d in range(1, 365):
        syn_d[d] = 0.72 * syn_d[d - 1] + 2.8 * rng.normal()
    syn_h = np.repeat(syn_d, 24)
    temp_1h = pd.Series(np.clip(seasonal + diurnal + syn_h, -10.0, 30.0), index=idx_1h)
    if len(idx) == 8760:
        return temp_1h
    return temp_1h.reindex(idx).interpolate(method="linear").bfill().ffill()


def run_benchmark(repo: Path) -> dict:
    sys.path.insert(0, str(repo / "src"))
    from oemof.demand.bdew import HeatBuilding

    idx_1h = pd.date_range("2025-01-01", periods=8760, freq="h")
    idx_15m = pd.date_range("2025-01-01", periods=35040, freq="15min")
    t_1h = synth_temp(idx_1h)
    t_15m = synth_temp(idx_15m)

    out = {}
    for shlp, bcls, demand_kwh in (("EFH", 1, 1_000_000.0), ("GHD", 0, 1_000_000.0)):
        # 1h reference (in kWh/h -> hourly energy sum = annual_heat_demand)
        hb_1h = HeatBuilding(
            idx_1h, temperature=t_1h, shlp_type=shlp, building_class=bcls,
            annual_heat_demand=demand_kwh, ww_incl=True, wind_class=0, holidays=[],
        )
        p_1h = hb_1h.get_bdew_profile()
        d_1h = p_1h.resample("D").sum()

        hb_15m = HeatBuilding(
            idx_15m, temperature=t_15m, shlp_type=shlp, building_class=bcls,
            annual_heat_demand=demand_kwh, ww_incl=True, wind_class=0, holidays=[],
        )
        # Convert 15-min kWh values (get_bdew_profile returns kWh/step in oemof-demand? Check by dividing/comparing sum!)
        p_15m = hb_15m.get_bdew_profile()
        # Normalize to same kWh/day scale via daily sums
        d_15m = p_15m.resample("D").sum()
        scale_1h = float(d_1h.sum())
        scale_15m = float(d_15m.sum())
        d_15m_norm = d_15m * (scale_1h / scale_15m)
        p_15m_hourly_equiv = p_15m.resample("h").sum() * (scale_1h / scale_15m)

        rel_day_err = ((d_15m_norm - d_1h) / d_1h.replace(0, np.nan)).dropna() * 100.0
        winter_mask = pd.Series(d_1h.index.month.isin([1, 2, 12]), index=d_1h.index)
        wt_1h = hb_1h.weighted_temperature("geometric_series").resample("D").mean()
        wt_15m = hb_15m.weighted_temperature("geometric_series").resample("D").mean()

        out[shlp] = {
            "raw_annual_sum_1h": scale_1h,
            "raw_annual_sum_15m": scale_15m,
            "annual_err_pct": 100.0 * (scale_15m / scale_1h - 1.0) if scale_1h else 0.0,
            "max_abs_daily_temp_err_c": float((wt_15m - wt_1h).abs().max()),
            "mae_daily_temp_err_c": float((wt_15m - wt_1h).abs().mean()),
            "max_abs_daily_demand_err_pct": float(rel_day_err.abs().max()),
            "p95_abs_daily_demand_err_pct": float(rel_day_err.abs().quantile(0.95)),
            "winter_mae_daily_err_pct": float(rel_day_err[winter_mask.reindex(rel_day_err.index, fill_value=False)].abs().mean()),
            "peak_hourly_kw_1h": float(p_1h.max()),
            "peak_hourly_kw_15m_norm": float(p_15m_hourly_equiv.max()),
            "peak_err_pct": 100.0 * (float(p_15m_hourly_equiv.max()) / float(p_1h.max()) - 1.0),
        }
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    text = json.dumps(run_benchmark(args.repo), indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
