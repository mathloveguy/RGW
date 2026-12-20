"""Standalone reproducer for FINE-02: TSA SoC bounds index calendar pInter instead of periodsOrder[ip][pInter].

Pinned repo: FZJ-IEK3-VSA/FINE @ develop a383de9c9229f20b4643fcec9320c8f6a18e9a09
Location: fine/storage.py:1471, 1488, 1537, 1554, 1566, 1580

`operationModeSOCwithTSA` and `minSOCwithTSAprecise` index
`processedStateOfChargeMax[ip][loc]` / `processedStateOfChargeMin[ip][loc]` using
calendar period `pInter` instead of typical period `esM.periodsOrder[ip][pInter]`.
With `n_clusters < n_periods`, this crashes with `KeyError`. Even when
`pInter < n_clusters`, it silently enforces the wrong typical period's SoC bound.
"""
import sys
import numpy as np
import pandas as pd
import fine as fn


def main() -> int:
    # Case 1: n_clusters=1 over 2 periods (48h) -> KeyError: (1, 0)
    esM = fn.EnergySystemModel(
        locations={"A"},
        commodities={"el"},
        numberOfTimeSteps=48,
        hoursPerTimeStep=1,
        commodityUnitsDict={"el": "MW"},
        costUnit="EUR",
        lengthUnit="km",
        verboseLogLevel=2,
    )
    esM.add(
        fn.Source(
            esM=esM,
            name="src",
            commodity="el",
            hasCapacityVariable=True,
            opexPerOperation=1.0,
        )
    )
    demand = pd.DataFrame({"A": [10.0 + (i % 24) for i in range(48)]})
    esM.add(
        fn.Sink(
            esM=esM,
            name="load",
            commodity="el",
            hasCapacityVariable=False,
            operationRateFix=demand,
        )
    )
    soc_min = pd.DataFrame({"A": np.full(48, 0.2)})
    soc_max = pd.DataFrame({"A": np.full(48, 0.9)})
    esM.add(
        fn.Storage(
            esM=esM,
            name="bat",
            commodity="el",
            hasCapacityVariable=True,
            capacityFix=pd.Series({"A": 100.0}),
            doPreciseTsaModeling=True,
            stateOfChargeMin=soc_min,
            stateOfChargeMax=soc_max,
        )
    )
    esM.aggregateTemporally(n_clusters=1, period_duration=24, segments=None)
    print(f"periodsOrder={esM.periodsOrder}")
    try:
        esM.declareOptimizationProblem(timeSeriesAggregation=True)
        print("PASS: declareOptimizationProblem succeeded with n_clusters=1 over 2 periods.")
        return 0
    except KeyError as exc:
        print(f"FAIL: KeyError raised during declareOptimizationProblem: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
