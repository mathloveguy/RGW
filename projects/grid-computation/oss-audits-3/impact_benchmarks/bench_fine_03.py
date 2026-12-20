#!/usr/bin/env python3
"""Horizon-scaling cyclic min-up-time benchmark for FINE-03.

Tests whether the `+33.3%` cyclic off-by-one cost distortion found on `N=10`
persists or decays across realistic dispatch horizons:
- `N=24` (single typical day cluster, very common in TSA-clustered FINE runs!)
- `N=168` (1 week)
- `N=720` (1 month)
with a CCGT (`upTimeMin=4`, `partLoadMin=0.3`) forced offline right after `t=0`
(`t=1` maintenance/low-residual window) plus demand spikes spanning `t = N-3..0`.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pyomo.environ as pyo


def solve_horizon(n_steps: int, min_up: int = 4) -> dict:
    import fine as fn

    esM = fn.EnergySystemModel(
        locations={"A"},
        commodities={"gas", "el"},
        numberOfTimeSteps=n_steps,
        hoursPerTimeStep=1,
        commodityUnitsDict={"gas": "MW", "el": "MW"},
        costUnit="EUR",
        lengthUnit="km",
        verboseLogLevel=2,
    )
    esM.add(fn.Source(esM=esM, name="gas_src", commodity="gas", hasCapacityVariable=True))
    # Demand profile: cyclic overnight-to-morning ramp spanning t = N-(min_up-1) .. 0,
    # plus regular daytime peaks throughout the horizon so we measure % of realistic total cost!
    t = np.arange(n_steps)
    dem = 30.0 + 30.0 * np.maximum(0.0, np.sin(2 * np.pi * (t - 7) / 24.0))
    # Force an offline maintenance/curtailment hour at t=1 and right before the
    # wrap-boundary startup at t = N - (min_up - 1) so the L-hour cyclic run is exercised.
    dem[0] = 60.0
    dem[1] = 0.0
    dem[n_steps - min_up] = 0.0
    for k in range(1, min_up):
        dem[n_steps - k] = 60.0
    op_max = np.ones(n_steps)
    op_max[1] = 0.0  # unit must be OFF at t=1 (e.g., outage or zero-price VRE surplus)
    op_max[n_steps - min_up] = 0.0  # unit starts fresh at t = N - (min_up - 1)

    esM.add(fn.Sink(esM=esM, name="el_load", commodity="el", hasCapacityVariable=False,
                    operationRateFix=pd.DataFrame({"A": dem})))
    esM.add(fn.Sink(esM=esM, name="el_curtail", commodity="el", hasCapacityVariable=False))
    esM.add(fn.Source(esM=esM, name="backup", commodity="el", hasCapacityVariable=False,
                      opexPerOperation=200.0))  # expensive peaker
    esM.add(fn.ConversionDynamic(
        esM=esM, name="ccgt", physicalUnit="MW",
        commodityConversionFactors={"gas": -1, "el": 1},
        hasCapacityVariable=True, capacityFix=pd.Series({"A": 100.0}),
        partLoadMin=0.3, bigM=100.0,
        operationRateMax=pd.DataFrame({"A": op_max}),
        upTimeMin=min_up,
        useTemporalCyclicConstraints=True,
        opexPerOperation=60.0,
    ))
    esM.declareOptimizationProblem()
    if hasattr(esM.pyM, "dual"):
        esM.pyM.del_component("dual")
    solver = pyo.SolverFactory("appsi_highs")
    solver.solve(esM.pyM)
    obj = float(pyo.value(esM.pyM.Obj))
    # Sum CCGT vs backup dispatch MWh
    ccgt_mwh = sum(float(pyo.value(esM.pyM.op_conv_dyn[("A", "ccgt", 0, 0, tt)])) for tt in range(n_steps))
    backup_mwh = sum(float(pyo.value(esM.pyM.op_srcSnk[("A", "backup", 0, 0, tt)])) for tt in range(n_steps))
    return {
        "n_steps": n_steps,
        "min_up": min_up,
        "annualized_obj_eur": obj,
        "ccgt_mwh": ccgt_mwh,
        "backup_mwh": backup_mwh,
        "demand_mwh": float(dem.sum()),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    res = {f"N_{n}": solve_horizon(n) for n in (24, 168, 720)}
    text = json.dumps(res, indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
