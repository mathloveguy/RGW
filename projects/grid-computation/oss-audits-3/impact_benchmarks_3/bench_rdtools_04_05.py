#!/usr/bin/env python3
"""Full-year 8,760 h utility PV benchmark for RDTOOLS-04 & RDTOOLS-05.

- RDTOOLS-04: 8,760 h synthetic utility PV normalized energy & insolation (seed=42)
  sweeping intermittent inverter/cloud NaN dropout rates (5%, 10%, 20%, 30%) on
  daily/weekly/monthly aggregation_insol() and implied annual degradation bias (%/yr)
  over a 5-year plant record with a true -0.50%/yr degradation trend + increasing NaNs
  (e.g., aging telemetry dropouts).
- RDTOOLS-05: 3-year daily utility PV performance metric (low-soiling site) through
  CODSAnalysis.run_bootstrap() showing the 100x understatement of soiling_loss[2].
"""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", required=True)
    args = ap.parse_args()

    sys.path.insert(0, str(Path(args.repo)))
    from rdtools import soiling
    from rdtools.aggregation import aggregation_insol

    rng = np.random.default_rng(42)

    # --- RDTOOLS-04: 1-year hourly utility PV + 5-year aging telemetry trend ---
    idx_1y = pd.date_range("2025-01-01", periods=8760, freq="h")
    doy = np.arange(8760) / 24.0
    hr = np.arange(8760) % 24
    diurnal = np.maximum(0.0, np.sin(np.pi * (hr - 6) / 12.0))
    seasonal = 0.35 + 0.65 * np.maximum(0.0, np.sin(np.pi * (doy - 10) / 365.0))
    insol_1y = pd.Series(950.0 * diurnal * seasonal, index=idx_1y)
    # Daytime only valid normalization around 1.00 +/- 0.015
    enorm_clean = pd.Series(1.0 + rng.normal(0.0, 0.015, 8760), index=idx_1y)
    day_mask = insol_1y.values > 20.0

    dropouts = {}
    for rate in [0.05, 0.10, 0.20, 0.30]:
        en = enorm_clean.copy()
        drop = day_mask & (rng.random(8760) < rate)
        en.iloc[np.flatnonzero(drop)] = np.nan
        daily = aggregation_insol(en, insol_1y, frequency="D")
        monthly = aggregation_insol(en, insol_1y, frequency="ME")
        dropouts[f"{int(rate*100)}pct"] = {
            "dropped_day_hours": int(drop.sum()),
            "daily_mean": float(daily.mean()),
            "daily_bias_pct": float((daily.mean() - 1.0) * 100.0),
            "monthly_mean": float(monthly.mean()),
            "monthly_bias_pct": float((monthly.mean() - 1.0) * 100.0),
        }

    # 5-year plant with true -0.50%/yr degradation & telemetry outage rising 2% -> 14%
    idx_5y = pd.date_range("2021-01-01", periods=5 * 365 * 24, freq="h")
    yrs = np.arange(len(idx_5y)) / (365.0 * 24.0)
    hr5 = np.arange(len(idx_5y)) % 24
    doy5 = (np.arange(len(idx_5y)) / 24.0) % 365.0
    insol_5y = pd.Series(
        950.0 * np.maximum(0.0, np.sin(np.pi * (hr5 - 6) / 12.0)) * (0.35 + 0.65 * np.maximum(0.0, np.sin(np.pi * (doy5 - 10) / 365.0))),
        index=idx_5y,
    )
    en_5y = pd.Series(1.0 - 0.005 * yrs + rng.normal(0.0, 0.01, len(idx_5y)), index=idx_5y)
    drop_prob = 0.02 + 0.03 * np.floor(yrs)  # 2%, 5%, 8%, 11%, 14%
    drop5 = (insol_5y.values > 20.0) & (rng.random(len(idx_5y)) < drop_prob)
    en_5y.iloc[np.flatnonzero(drop5)] = np.nan
    m5 = aggregation_insol(en_5y, insol_5y, frequency="ME")
    t_yr = np.arange(len(m5)) / 12.0
    slope_pct_yr = float(np.polyfit(t_yr, m5.values, 1)[0] * 100.0)

    # --- RDTOOLS-05: 3-year daily utility PV CODS low-soiling upper bound ---
    dates = pd.date_range("2022-01-01", periods=365 * 3, freq="D")
    pm = pd.Series(1.0 + rng.normal(0.0, 0.02, len(dates)), index=dates)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        cods = soiling.CODSAnalysis(pm)
        df_out, _deg, sl_out = cods.run_bootstrap(reps=16, cleaning_sensitivity_alternatives=(0.5, 0.6))

    # 100 MW utility PV plant (~190 GWh/yr) energy value of soiling_loss[2] bound
    aep_gwh = 190.0
    out = {
        "label": args.label,
        "rdtools_04": {
            "dropouts_1y": dropouts,
            "true_deg_pct_yr": -0.50,
            "estimated_deg_5y_pct_yr": slope_pct_yr,
            "deg_bias_pct_yr": slope_pct_yr - (-0.50),
        },
        "rdtools_05": {
            "small_soiling_signal": bool(cods.small_soiling_signal),
            "soiling_loss_p50_p95": [float(sl_out[0]), float(sl_out[1]), float(sl_out[2])],
            "expected_upper_pct": float((1.0 - df_out["soiling_ratio"]).mean() * 100.0),
            "implied_100MW_upper_GWh_yr": float(sl_out[2] / 100.0 * aep_gwh),
        },
    }
    Path(args.out).write_text(json.dumps(out, indent=2))
    print(f"Wrote {args.out}: RDTOOLS-04 10%={dropouts['10pct']['daily_bias_pct']:+.2f}%, 5y_deg={slope_pct_yr:.3f}%/yr; RDTOOLS-05 sl[2]={sl_out[2]:.6f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
