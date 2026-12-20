"""Reproducer for OEMOF-07: generic_integral_limit / emission_limit omit om.tsam_weighting[t]."""
import sys

import pandas as pd
from oemof import solph


def main() -> int:
    tindex = pd.date_range("2022-01-01", periods=4, freq="h")
    es = solph.EnergySystem(
        timeindex=tindex,
        tsa_parameters={"timesteps_per_period": 2, "order": [1, 1, 1, 0]},
        infer_last_interval=True,
    )
    bel = solph.Bus(label="electricity")
    src = solph.components.Source(
        label="gas",
        outputs={
            bel: solph.Flow(
                nominal_capacity=100,
                variable_costs=-1.0,
                custom_properties={"emission_factor": 1.0},
            )
        },
    )
    snk = solph.components.Sink(label="demand", inputs={bel: solph.Flow()})
    es.add(bel, src, snk)
    om = solph.Model(es)
    cap = 40.0
    solph.constraints.emission_limit(om, limit=cap)
    om.solve(solver="highs")

    weighted = sum(
        om.flow[src, bel, t].value * om.timeincrement[t] * om.tsam_weighting[t]
        for t in om.TIMESTEPS
    )
    unweighted = sum(
        om.flow[src, bel, t].value * om.timeincrement[t]
        for t in om.TIMESTEPS
    )
    print(f"limit={cap:.2f}, unweighted={unweighted:.2f}, true_weighted={weighted:.2f}, ratio={weighted / cap:.2f}x")
    if weighted > cap + 1e-6:
        print("FAIL: emission_limit violated TSAM-weighted cap.")
        return 1
    print("PASS: emission_limit respected TSAM-weighted cap.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
