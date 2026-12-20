"""Standalone reproducer for FINE-03: ConversionDynamic cyclic min up/down time off-by-one.

Pinned repo: FZJ-IEK3-VSA/FINE @ develop a383de9c9229f20b4643fcec9320c8f6a18e9a09
Location: fine/subclasses/conversionDynamic.py:453

In `minimumTimeConstraints`, when `t < timeMinTimeSteps` and
`useTemporalCyclicConstraints=True`, `fromTimeStepPrevious` is computed as
`numberOfTimeSteps - (timeMinTimeSteps - t)`, which yields `timeMinTimeSteps`
terms in the startup/shutdown sum instead of `timeMinTimeSteps - 1` terms.
This forces `L + 1` consecutive ON/OFF steps whenever a run wraps past `t = 0`.
"""
import sys
import pandas as pd
import pyomo.environ as pyo
import fine as fn


def main() -> int:
    n_steps = 10
    min_up = 3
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
    # Force unit OFF at t=1 by setting max op rate to 0 at t=1; allow full output elsewhere.
    # A 3-hour run t=8,9,0 (cost 3*1=3 EUR) is feasible for upTimeMin=3,
    # but cyclic off-by-one forces start[8] <= op_bin[1], banning t=8,9,0 and forcing backup (cost 100 EUR)!
    op_max = pd.DataFrame({"A": [1.0, 0.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]})
    demand = pd.DataFrame({"A": [10.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 10.0, 10.0]})
    esM.add(
        fn.Sink(
            esM=esM,
            name="el_load",
            commodity="el",
            hasCapacityVariable=False,
            operationRateFix=demand,
        )
    )
    esM.add(
        fn.Sink(
            esM=esM,
            name="el_curtail",
            commodity="el",
            hasCapacityVariable=False,
        )
    )
    esM.add(
        fn.Source(
            esM=esM,
            name="backup",
            commodity="el",
            hasCapacityVariable=False,
            opexPerOperation=100.0,
        )
    )
    esM.add(
        fn.ConversionDynamic(
            esM=esM,
            name="gt",
            physicalUnit="MW",
            commodityConversionFactors={"gas": -1, "el": 1},
            hasCapacityVariable=True,
            capacityFix=pd.Series({"A": 100.0}),
            partLoadMin=0.1,
            bigM=100.0,
            operationRateMax=op_max,
            upTimeMin=min_up,
            useTemporalCyclicConstraints=True,
            opexPerOperation=1.0,
        )
    )
    esM.declareOptimizationProblem()
    c_t1 = str(esM.pyM.ConstrupTimeMin2_conv_dyn[("A", "gt", 0, 0, 1)].expr)
    c_t5 = str(esM.pyM.ConstrupTimeMin2_conv_dyn[("A", "gt", 0, 0, 5)].expr)
    print(f"t=1 (wrapped) constraint: {c_t1}")
    print(f"t=5 (normal)  constraint: {c_t5}")
    has_bad_term = "startVariable_conv_dyn[A,gt,0,0,8]" in c_t1

    if hasattr(esM.pyM, "dual"):
        esM.pyM.del_component("dual")
    solver = pyo.SolverFactory("appsi_highs")
    solver.solve(esM.pyM)
    obj = pyo.value(esM.pyM.Obj)
    op_bin = [round(pyo.value(esM.pyM.op_bin_conv_dyn[("A", "gt", 0, 0, t)])) for t in range(n_steps)]
    print(f"op_bin={op_bin}, objective={obj:.2f} EUR (expected 26280.00 EUR annualized for 3h gt run t=8,9,0)")
    if has_bad_term:
        print("FAIL: wrapped constraint includes start[8] (L=3 terms instead of L-1=2), forcing L+1=4h minimum up-time across t=0.")
        return 1
    print("PASS: wrapped constraint sums L-1=2 startup terms matching non-wrapped constraints.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
