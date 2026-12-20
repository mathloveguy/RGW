#!/usr/bin/env python3
"""Multi-period regional-grid RPS reporting benchmark for SWITCH-04.

Tests `switch_model.policies.rps_simple.post_solve` on a realistic 3-period,
3-zone utility system (2025/2035/2045, 50-65 TWh/yr load, 40%/70%/95% RPS
targets) to quantify exact `rps_energy.csv` distortion (`TotalSalesInPeriodGWh`
exported in MWh = 1,000x too large) and implied reported RPS share!
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import tempfile
from pathlib import Path

from pyomo.environ import ConcreteModel, Param, Set


def run_benchmark() -> dict:
    import switch_model.policies.rps_simple as rps_simple

    periods = [2025, 2035, 2045]
    zones = ["North", "Central", "South"]
    # TWh/yr -> MWh/yr (realistic ~50-65 TWh regional grid)
    zone_dem_mwh = {
        ("North", 2025): 18_000_000.0, ("Central", 2025): 20_000_000.0, ("South", 2025): 12_000_000.0,
        ("North", 2035): 21_000_000.0, ("Central", 2035): 23_000_000.0, ("South", 2035): 14_000_000.0,
        ("North", 2045): 24_000_000.0, ("Central", 2045): 26_000_000.0, ("South", 2045): 15_000_000.0,
    }
    rps_nonfuel_mwh = {2025: 20_000_000.0, 2035: 40_600_000.0, 2045: 61_750_000.0}
    rps_fuel_mwh = {2025: 0.0, 2035: 0.0, 2045: 0.0}
    # 100% generation == demand (balanced)
    m = ConcreteModel()
    m.PERIODS = Set(initialize=periods)
    m.RPS_PERIODS = Set(initialize=periods)
    m.LOAD_ZONES = Set(initialize=zones)
    m.GENERATION_PROJECTS = Set(initialize=["Thermal", "Wind", "Solar"])
    m.TIMEPOINTS = Set(initialize=[1, 2, 3])
    m.TPS_FOR_GEN_IN_PERIOD = Set(
        m.GENERATION_PROJECTS, m.PERIODS, initialize=lambda m, g, p: [periods.index(p) + 1]
    )
    m.tp_weight = Param(m.TIMEPOINTS, initialize={1: 8760.0, 2: 8760.0, 3: 8760.0})
    # Equal total gen to period demand in MWh
    dem_tot = {p: sum(zone_dem_mwh[(z, p)] for z in zones) for p in periods}
    m.DispatchGen = Param(
        m.GENERATION_PROJECTS, m.TIMEPOINTS,
        initialize=lambda m, g, t: (dem_tot[periods[t - 1]] / 8760.0) / 3.0,
    )
    m.RPSFuelEnergy = Param(m.RPS_PERIODS, initialize=rps_fuel_mwh)
    m.RPSNonFuelEnergy = Param(m.RPS_PERIODS, initialize=rps_nonfuel_mwh)
    m.zone_total_demand_in_period_mwh = Param(m.LOAD_ZONES, m.PERIODS, initialize=zone_dem_mwh)

    class _Opts:
        sorted_output = True

    m.options = _Opts()
    with tempfile.TemporaryDirectory() as tmp:
        rps_simple.post_solve(m, tmp)
        with open(os.path.join(tmp, "rps_energy.csv")) as fh:
            rows = list(csv.DictReader(fh))

    out = {}
    for row in rows:
        p = int(row["PERIOD"])
        sales_rep = float(row["TotalSalesInPeriodGWh"])
        gen_rep = float(row["TotalGenerationInPeriodGWh"])
        rps_rep = float(row["RPSNonFuelEnergyGWh"])
        out[str(p)] = {
            "reported_sales_gwh": sales_rep,
            "expected_sales_gwh": dem_tot[p] / 1000.0,
            "sales_ratio": sales_rep / (dem_tot[p] / 1000.0),
            "reported_gen_gwh": gen_rep,
            "reported_rps_share_of_sales_pct": 100.0 * rps_rep / sales_rep,
            "expected_rps_share_of_sales_pct": 100.0 * rps_rep / (dem_tot[p] / 1000.0),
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
