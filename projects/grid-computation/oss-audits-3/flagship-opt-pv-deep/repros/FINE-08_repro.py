"""Reproducer for FINE-08: PiecewiseLinearCostFunctionModel.getEconomicsPwlcf
checks `y > 0` instead of `y >= 0`, misallocating period-0 (startYear)
commissioning costs equally across all locations instead of proportionally
to actual commissioning.

Fails (exit 1) on unpatched HEAD; exits 0 once fixed.
"""
import sys
import numpy as np
import pandas as pd
import fine as fn


def main() -> int:
    esM = fn.EnergySystemModel(
        locations={"locA", "locB"},
        commodities={"fuel", "elec"},
        commodityUnitsDict={"fuel": "GW", "elec": "GW"},
        numberOfTimeSteps=2,
        hoursPerTimeStep=1,
        numberOfInvestmentPeriods=2,
        investmentPeriodInterval=1,
        startYear=2025,
        costUnit="EUR",
        lengthUnit="km",
        verboseLogLevel=2,
    )
    esM.add(fn.Source(esM=esM, name="FuelSrc", commodity="fuel", hasCapacityVariable=False))
    esM.add(
        fn.Conversion(
            esM=esM,
            name="Electrolyzer",
            physicalUnit="GW",
            commodityConversionFactors={"fuel": -1, "elec": 1},
            investPerCapacity=0.0,
            economicLifetime=10,
            technicalLifetime=10,
            interestRate=0.0,
            capacityMax=pd.Series({"locA": 10.0, "locB": 10.0}),
            pwlcfParameters={
                "etlParameters": {
                    "initCost": 100.0,
                    "learningRate": 0.1,
                    "initCapacity": 1.0,
                    "maxCapacity": 10.0,
                    "noSegments": 2,
                }
            },
        )
    )
    dem = {
        2025: pd.DataFrame({"locA": [2.0, 2.0], "locB": [0.0, 0.0]}),
        2026: pd.DataFrame({"locA": [2.0, 2.0], "locB": [3.0, 3.0]}),
    }
    esM.add(
        fn.Sink(
            esM=esM,
            name="Dem",
            commodity="elec",
            hasCapacityVariable=False,
            operationRateFix=dem,
        )
    )
    esM.optimize(timeSeriesAggregation=False, solver="highs")

    summ0 = esM.getOptimizationSummary("ConversionModel", ip=2025)
    comm0 = summ0.loc["Electrolyzer", "commissioning"].iloc[0]
    tac0 = summ0.loc["Electrolyzer", "TAC_ETL"].iloc[0]
    total_tac0 = float(tac0["locA"] + tac0["locB"])
    print(f"2025 commissioning: locA={comm0['locA']:.3f}, locB={comm0['locB']:.3f}")
    print(
        f"2025 TAC_ETL: locA={tac0['locA']:.6f}, locB={tac0['locB']:.6f} "
        f"(expected locA={total_tac0:.6f}, locB=0.000000)"
    )
    ok = (
        np.isclose(comm0["locA"], 2.0)
        and np.isclose(comm0["locB"], 0.0)
        and np.isclose(tac0["locA"], total_tac0, rtol=1e-6)
        and np.isclose(tac0["locB"], 0.0, atol=1e-6)
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
