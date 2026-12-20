#!/usr/bin/env python3
"""20-year grid-battery degradation benchmark for BLAST-03.

Calls `assemble_one_year_input()` on a full 365-day (8,760 h) deterministic
PV+storage grid-cycling SOC and ambient-temperature profile, then runs
BLAST-Lite's default LFP and NMC degradation models for 20 years to measure
end-of-life SOH (%) and 80%-SOH replacement-year shifts from dropping 5 days/yr.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


def synth_year(seed: int = 42) -> tuple[pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    t_hr = np.arange(0, 365 * 24, dtype=float)
    t_s = t_hr * 3600.0
    # 1 full diurnal cycle/day (0.10 <-> 0.90) with realistic seasonal variation.
    soc = 0.50 - 0.40 * np.cos(2 * np.pi * (t_hr - 2.0) / 24.0) + 0.03 * rng.normal(size=len(t_hr))
    soc = np.clip(soc, 0.05, 0.98)
    # Continental climate temperature (15 C mean +/- 11 C seasonal +/- 4 C diurnal).
    temp_c = 15.0 - 11.0 * np.cos(2 * np.pi * (t_hr / 24.0 - 15.0) / 365.0) + 4.0 * np.sin(2 * np.pi * (t_hr - 8.0) / 24.0)
    return (
        pd.DataFrame({"Time_s": t_s, "SOC": soc}),
        pd.DataFrame({"Time_s": t_s, "Temperature_C": temp_c}),
    )


def run_benchmark() -> dict:
    from blast.models.lfp_gr_250AhPrismatic_2019 import Lfp_Gr_250AhPrismatic
    from blast.models.nmc111_gr_Kokam75Ah_2017 import Nmc111_Gr_Kokam75Ah_Battery
    from blast.utils.functions import assemble_one_year_input

    soc_df, clim_df = synth_year()
    one_yr = assemble_one_year_input(soc_df, clim_df, time_interval=3600)
    n_rows = int(len(one_yr))
    # Tile assembled annual input to 20 years (preserving actual row count per year).
    years = 20
    dt = 3600.0
    t_20 = np.arange(n_rows * years, dtype=float) * dt
    sim_df = pd.DataFrame(
        {
            "Time_s": t_20,
            "SOC": np.tile(one_yr["SOC"].to_numpy(), years),
            "Temperature_C": np.tile(one_yr["Temperature_C"].to_numpy(), years),
        }
    )

    out = {"rows_per_year": n_rows, "days_per_year": n_rows / 24.0, "total_years_nominal": years, "cells": {}}
    for name, cls in (("LFP_250Ah", Lfp_Gr_250AhPrismatic), ("NMC111_75Ah", Nmc111_Gr_Kokam75Ah_Battery)):
        cell = cls()
        cell.simulate_battery_life(sim_df, is_constant_input=False)
        q = np.asarray(cell.outputs["q"], dtype=float)
        ts_yr = np.asarray(cell.stressors["t_days"], dtype=float) / 365.0
        below = np.where(q <= 0.80)[0]
        eol_yr = float(ts_yr[below[0]]) if len(below) else None
        out["cells"][name] = {
            "soh_final": float(q[-1]),
            "fade_pct": float((1.0 - q[-1]) * 100.0),
            "eol_80pct_year": eol_yr,
            "simulated_calendar_years": float(ts_yr[-1]),
            "final_efc": float(cell.stressors["efc"][-1]),
        }
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    text = json.dumps(run_benchmark(), indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
