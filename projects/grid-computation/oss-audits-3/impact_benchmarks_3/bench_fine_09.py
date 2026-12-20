#!/usr/bin/env python3
"""Multi-period electrolyzer ETL benchmark for FINE-09.

Runs FZJ-IEK3-VSA/FINE's PiecewiseLinearCostFunctionModel across a 5-period
(2020..2060, 10-yr interval) build-out. Note: Sink(operationRateFix=dem) is
energy per 2,190 h timestep (GWh), so dem = 1..16 builds 1.37 MW (3/2190 GW)
active in 2020 rising to 18.26 MW (40/2190 GW) active in 2060 (28.77 MW
cumulative across 20-yr vintages; stays inside Segment 1 with constant slope
at 12% learning rate, 1,000 MEUR/GW initCost, 5% interest rate, 3 regions),
quantifying invest_ETL / TAC_ETL / NPV reporting bias from the stale
final-period `annuity` loop scalar.
"""

from __future__ import annotations

import argparse
import json
import sys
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
    import fine as fn

    esM = fn.EnergySystemModel(
        locations={"North", "Central", "South"},
        commodities={"elec", "h2"},
        commodityUnitsDict={"elec": "GW", "h2": "GW"},
        numberOfTimeSteps=4,
        hoursPerTimeStep=2190,
        numberOfInvestmentPeriods=5,
        investmentPeriodInterval=10,
        startYear=2020,
        costUnit="MEUR",
        lengthUnit="km",
        verboseLogLevel=2,
    )
    esM.add(fn.Source(esM=esM, name="Grid", commodity="elec", hasCapacityVariable=False, opexPerOperation=0.05))
    esM.add(
        fn.Conversion(
            esM=esM,
            name="Electrolyzer",
            physicalUnit="GW",
            commodityConversionFactors={"elec": -1.43, "h2": 1.0},
            investPerCapacity=0.0,
            economicLifetime=20,
            technicalLifetime=20,
            interestRate=0.05,
            capacityMax=pd.Series({"North": 25.0, "Central": 20.0, "South": 25.0}),
            pwlcfParameters={
                "etlParameters": {
                    "initCost": 1000.0,  # MEUR/GW (1000 EUR/kW)
                    "learningRate": 0.12,
                    "initCapacity": 1.0,
                    "maxCapacity": 60.0,
                    "noSegments": 4,
                }
            },
        )
    )
    dem = {
        2020: pd.DataFrame({"North": [1.0]*4, "Central": [1.0]*4, "South": [1.0]*4}),
        2030: pd.DataFrame({"North": [4.0]*4, "Central": [3.0]*4, "South": [3.0]*4}),
        2040: pd.DataFrame({"North": [8.0]*4, "Central": [6.0]*4, "South": [6.0]*4}),
        2050: pd.DataFrame({"North": [12.0]*4, "Central": [9.0]*4, "South": [9.0]*4}),
        2060: pd.DataFrame({"North": [16.0]*4, "Central": [12.0]*4, "South": [12.0]*4}),
    }
    esM.add(fn.Sink(esM=esM, name="H2Dem", commodity="h2", hasCapacityVariable=False, operationRateFix=dem))
    esM.optimize(timeSeriesAggregation=False, solver="highs")

    periods = [2020, 2030, 2040, 2050, 2060]
    per_period = {}
    tot_inv_etl = 0.0
    tot_tac_etl = 0.0
    for ip in periods:
        s = esM.getOptimizationSummary("ConversionModel", ip=ip)
        inv = float(s.loc["Electrolyzer", "invest_ETL"].iloc[0].sum())
        tac = float(s.loc["Electrolyzer", "TAC_ETL"].iloc[0].sum())
        npv_c = float(s.loc["Electrolyzer", "NPVcontribution_ETL"].iloc[0].sum())
        per_period[str(ip)] = {"invest_ETL_MEUR": inv, "TAC_ETL_MEUR_yr": tac, "NPV_ETL_MEUR": npv_c}
        tot_inv_etl += inv
        tot_tac_etl += tac

    # Exact CRF for r=0.05, n=20 -> a = r/(1-(1+r)^-n) = 0.0802426; check implied invest_ETL from TAC_ETL
    crf = 0.05 / (1.0 - (1.05) ** -20)
    out = {
        "label": args.label,
        "objective_MEUR": float(esM.pyM.Obj()),
        "crf_r5_n20": crf,
        "total_invest_ETL_MEUR": tot_inv_etl,
        "total_TAC_ETL_MEUR_yr": tot_tac_etl,
        "periods": per_period,
        "also_check_total_NPV_ETL_MEUR": float(sum(v["NPV_ETL_MEUR"] for v in per_period.values())),
    }
    Path(args.out).write_text(json.dumps(out, indent=2))
    print(f"Wrote {args.out}: obj={out['objective_MEUR']:.2f}, tot_inv_ETL={tot_inv_etl:.2f}, tot_NPV_ETL={out['also_check_total_NPV_ETL_MEUR']:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
