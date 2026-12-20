"""Standalone reproducer for FINE-01: socOffsetUp / socOffsetDown silently ignored.

Pinned repo: FZJ-IEK3-VSA/FINE @ develop a383de9c9229f20b4643fcec9320c8f6a18e9a09
Location: fine/storage.py:1007-1014, 1025-1034, 1175-1184

`stateOfChargeOffsetUp_` and `stateOfChargeOffsetDown_` are indexed by 4-tuples
`(loc, compName, ip, period)`, whereas `cyclicState` (non-TSA and TSA) and
`connectInterSOC` check 3-tuple keys `(loc, compName, 0|tLast|pInter)`.
As a result, the offset variables never enter any constraint and stay 0.
"""
import sys
import pandas as pd
import pyomo.environ as pyo
import fine as fn


def build_model(time_series_aggregation: bool = False):
    n_steps = 8 if time_series_aggregation else 4
    esM = fn.EnergySystemModel(
        locations={"A"},
        commodities={"el"},
        numberOfTimeSteps=n_steps,
        hoursPerTimeStep=1,
        commodityUnitsDict={"el": "MW"},
        costUnit="EUR",
        lengthUnit="km",
        verboseLogLevel=2,
    )
    if not time_series_aggregation:
        # Step 0 needs 20 MW (no supply -> forces unmet gap unless storage can start full via socOffsetDown/Up)
        # Step 1-3: supply available at cost 10 EUR/MWh, zero demand -> excess can be stored or discarded
        supply_cap = pd.DataFrame({"A": [0.0, 100.0, 100.0, 100.0]})
        demand = pd.DataFrame({"A": [10.0, 0.0, 0.0, 0.0]})
    else:
        supply_cap = pd.DataFrame({"A": [0.0, 100.0, 100.0, 100.0, 0.0, 100.0, 100.0, 100.0]})
        demand = pd.DataFrame({"A": [10.0, 0.0, 0.0, 0.0, 10.0, 0.0, 0.0, 0.0]})

    esM.add(
        fn.Source(
            esM=esM,
            name="cheap_src",
            commodity="el",
            hasCapacityVariable=False,
            operationRateMax=supply_cap,
            opexPerOperation=1.0,
        )
    )
    esM.add(
        fn.Source(
            esM=esM,
            name="backup_src",
            commodity="el",
            hasCapacityVariable=False,
            opexPerOperation=1000.0,
        )
    )
    esM.add(
        fn.Sink(
            esM=esM,
            name="load",
            commodity="el",
            hasCapacityVariable=False,
            operationRateFix=demand,
        )
    )
    # Charging is expensive / impossible to keep up net cyclically only if socOffsetUp lets SOC[0] > SOC[T].
    # With chargeEfficiency=1, dischargeEfficiency=1, if we allow socOffsetUp=0.1 EUR/MWh and charge_src costs 1000,
    # a working offset should make SOC[0] - SOC[T] = 10 MWh at cost 1.0 EUR instead of charging 10 MWh at cost 10.0 EUR!
    esM.add(
        fn.Storage(
            esM=esM,
            name="bat",
            commodity="el",
            hasCapacityVariable=True,
            capacityFix=pd.Series({"A": 50.0}),
            chargeEfficiency=1.0,
            dischargeEfficiency=1.0,
            socOffsetUp=0.1,
            socOffsetDown=0.1,
        )
    )
    if time_series_aggregation:
        esM.aggregateTemporally(n_clusters=1, period_duration=4, segments=None)
    esM.declareOptimizationProblem(timeSeriesAggregation=time_series_aggregation)
    return esM


def main() -> int:
    failed = False
    for use_tsa in (False, True):
        esM = build_model(time_series_aggregation=use_tsa)
        constr_expr = str(esM.pyM.ConstrCyclicState_stor[("A", "bat", 0, 0)].expr)
        has_offset_term = "stateOfChargeOffset" in constr_expr
        offset_up_keys = list(esM.pyM.stateOfChargeOffsetUp_stor.keys())
        print(f"[TSA={use_tsa}] offsetUp keys={offset_up_keys}")
        print(f"[TSA={use_tsa}] ConstrCyclicState_stor: {constr_expr}")

        solver = pyo.SolverFactory("appsi_highs")
        solver.solve(esM.pyM)
        obj = pyo.value(esM.pyM.Obj)
        offset_vals = {
            k: pyo.value(esM.pyM.stateOfChargeOffsetUp_stor[k])
            for k in offset_up_keys
        }
        print(f"[TSA={use_tsa}] objective={obj:.2f} EUR, offsetUp values={offset_vals}")
        if not has_offset_term:
            print(f"[TSA={use_tsa}] FAIL: socOffsetUp/Down missing from cyclic state constraint (obj={obj:.2f} vs expected 1.00 EUR with offset).")
            failed = True
        else:
            print(f"[TSA={use_tsa}] PASS: offset variable present in constraint.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
