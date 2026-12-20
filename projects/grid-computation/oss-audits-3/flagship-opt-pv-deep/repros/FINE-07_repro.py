"""Reproducer for FINE-07: ConversionModel.interPeriodRamping links typical
periods in cluster-ID order (p - 1 -> p) instead of chronological
esM.periodsOrder[ip].

Fails (exit 1) on unpatched HEAD; exits 0 once fixed.
"""
import sys
import warnings
import pandas as pd
import pyomo.environ as pyo
import fine as fn


def main() -> int:
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    esM = fn.EnergySystemModel(
        locations={"loc1"},
        commodities={"fuel", "elec"},
        commodityUnitsDict={"fuel": "GW", "elec": "GW"},
        numberOfTimeSteps=6,
        hoursPerTimeStep=1,
        costUnit="EUR",
        lengthUnit="km",
        verboseLogLevel=2,
    )
    esM.add(fn.Source(esM=esM, name="FuelSrc", commodity="fuel", hasCapacityVariable=False))
    esM.add(
        fn.Conversion(
            esM=esM,
            name="Gen",
            physicalUnit="GW",
            commodityConversionFactors={"fuel": -1, "elec": 1},
            capacityFix=pd.Series({"loc1": 10.0}),
            rampUpMax=0.1,
            rampDownMax=0.1,
            useTemporalCyclicConstraints=False,
        )
    )
    esM.add(
        fn.Sink(
            esM=esM,
            name="Demand",
            commodity="elec",
            hasCapacityVariable=False,
            operationRateFix=pd.DataFrame({"loc1": [0.0, 0.0, 1.0, 1.0, 10.0, 10.0]}),
        )
    )
    esM.add(fn.Source(esM=esM, name="Slack", commodity="elec", hasCapacityVariable=False, opexPerOperation=1000.0))
    esM.add(fn.Sink(esM=esM, name="Curtail", commodity="elec", hasCapacityVariable=False, opexPerOperation=1000.0))

    esM.aggregateTemporally(numberOfTypicalPeriods=3, numberOfTimeStepsPerPeriod=2)
    esM.periodsOrder = {0: [0, 2, 1]}
    esM.declareOptimizationProblem(timeSeriesAggregation=True)

    pyM = esM.pyM
    con = pyM.ConstrInterPeriod_rampUpMax_conv
    actual_pairs = set()
    for k in con:
        expr_str = str(con[k].expr)
        # Extract (p_prev, p_curr) from variable references in the constraint
        from pyomo.repn import generate_standard_repn
        repn = generate_standard_repn(con[k].body)
        p_prev = p_curr = None
        for v, coef in zip(repn.linear_vars, repn.linear_coefs):
            if v.parent_component().name == "op_conv":
                idx = v.index()
                if coef == -1:
                    p_prev = idx[3]
                elif coef == 1:
                    p_curr = idx[3]
        actual_pairs.add((p_prev, p_curr))

    expected_pairs = {(0, 2), (2, 1)}
    print(f"periodsOrder[0]={esM.periodsOrder[0]} actual_transitions={sorted(actual_pairs)} expected={sorted(expected_pairs)}")
    return 0 if actual_pairs == expected_pairs else 1


if __name__ == "__main__":
    sys.exit(main())
