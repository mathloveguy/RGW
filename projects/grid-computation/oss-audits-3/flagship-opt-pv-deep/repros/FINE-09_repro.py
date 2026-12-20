"""Reproducer for FINE-09: PiecewiseLinearCostFunctionModel.getEconomicsPwlcf
reports invest_ETL/invest_EOS using the stale `annuity` loop variable from the
final (moduleName, commisYear) iteration instead of each module/period annuity.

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
    summ1 = esM.getOptimizationSummary("ConversionModel", ip=2026)
    tac0_total = float(summ0.loc["Electrolyzer", "TAC_ETL"].iloc[0].sum())
    inv0_total = float(summ0.loc["Electrolyzer", "invest_ETL"].iloc[0].sum())
    inv1_total = float(summ1.loc["Electrolyzer", "invest_ETL"].iloc[0].sum())
    expected_inv0 = tac0_total * 10.0  # interestRate=0, economicLifetime=10
    print(
        f"2025 invest_ETL={inv0_total:.6f} (expected {expected_inv0:.6f}), "
        f"2026 invest_ETL={inv1_total:.6f}"
    )
    return 0 if np.isclose(inv0_total, expected_inv0, rtol=1e-5) else 1


if __name__ == "__main__":
    sys.exit(main())
