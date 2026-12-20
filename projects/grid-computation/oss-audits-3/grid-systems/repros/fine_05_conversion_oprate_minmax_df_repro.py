"""Standalone reproducer for FINE-05: Conversion crashes when operationRateMin and operationRateMax are DataFrames.

Pinned repo: FZJ-IEK3-VSA/FINE @ develop a383de9c9229f20b4643fcec9320c8f6a18e9a09
Location: fine/conversion.py:349

`if not (operationRateMax >= operationRateMin).all():` produces a pandas Series
when both inputs are DataFrames, raising `ValueError: The truth value of a Series is ambiguous`.
"""
import sys
import pandas as pd
import fine as fn


def main() -> int:
    esM = fn.EnergySystemModel(
        locations={"A"},
        commodities={"gas", "el"},
        numberOfTimeSteps=4,
        hoursPerTimeStep=1,
        commodityUnitsDict={"gas": "MW", "el": "MW"},
        costUnit="EUR",
        lengthUnit="km",
        verboseLogLevel=2,
    )
    op_min = pd.DataFrame({"A": [0.1, 0.2, 0.2, 0.1]})
    op_max = pd.DataFrame({"A": [1.0, 0.8, 0.9, 1.0]})
    try:
        fn.Conversion(
            esM=esM,
            name="gt",
            physicalUnit="MW",
            commodityConversionFactors={"gas": -2, "el": 1},
            hasCapacityVariable=True,
            capacityFix=pd.Series({"A": 100.0}),
            operationRateMin=op_min,
            operationRateMax=op_max,
        )
        print("PASS: Conversion accepted valid DataFrame operationRateMin <= operationRateMax.")
        return 0
    except ValueError as exc:
        print(f"FAIL: ValueError raised on valid DataFrame bounds: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
