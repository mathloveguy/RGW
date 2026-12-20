"""Reproducer for egret_03: pochet_wolsey_startup_costs unscaled lags/T0State.

In egret/model_library/unit_commitment/startup_costs.py:
- Lines 742 and 757 use raw m.UnitOnT0State[g] (in hours) without dividing by
  m.TimePeriodLengthHours (compare MLR_startup_costs line 201).
- Line 831 compares (t - tp) (in time periods) against unscaled m.StartupLags[g]
  (in hours) instead of m.ScaledStartupLags[g].

For 30-minute intervals with startup_cost = [[0.5, 100], [1.5, 500]]:
- ScaledStartupLags = [1, 3] periods, StartupLags = [0.5, 1.5] hours.
- With initial_status = -1 hour (-2 periods), a startup at t=1 has elapsed
  off-time 2 periods (1.0 h < 1.5 h) -> must cost $100 (hot start).
- Unpatched uses tp = 1 + (-1) = 0 (t-tp = 1) and checks 0.5 <= t-tp < 1.5,
  and for an in-horizon 2-period shutdown (tp=2 -> t=4, 1.0 h off) it fails
  0.5 <= 2 < 1.5 and charges $500 instead of $100 (5x startup cost distortion).

Exits 1 on unpatched HEAD, 0 on patched HEAD.
"""

import copy
import json
import os
import sys

import egret
from egret.data.model_data import ModelData
from egret.models.unit_commitment import _get_uc_model
from pyomo.core.expr.visitor import identify_variables


def main() -> int:
    inst = os.path.join(
        os.path.dirname(egret.__file__),
        "models",
        "tests",
        "uc_test_instances",
        "tiny_uc_1.json",
    )
    base = json.load(open(inst, "r"))
    md = copy.deepcopy(base)
    md["system"]["time_period_length_minutes"] = 30
    md["system"]["time_keys"] = [str(i) for i in range(1, 9)]
    for load in md["elements"]["load"].values():
        load["p_load"]["values"] = load["p_load"]["values"][:8]
    for gd in md["elements"]["generator"].values():
        if gd.get("generator_type") == "thermal":
            gd["must_run"] = False
            gd["startup_cost"] = [[0.5, 100.0], [1.5, 500.0]]
            gd["initial_status"] = -1
            gd["initial_p_output"] = 0.0
            gd["min_up_time"] = 0.5
            gd["min_down_time"] = 0.5
        elif gd.get("generator_type") == "renewable":
            gd["p_max"] = {"data_type": "time_series", "values": [0.0] * 8}
            gd["p_min"] = {"data_type": "time_series", "values": [0.0] * 8}

    m = _get_uc_model(
        ModelData(md),
        [
            "garver_3bin_vars",
            "garver_power_vars",
            "garver_power_avail_vars",
            "MLR_generation_limits",
            "damcikurt_ramping",
            "KOW_production_costs",
            "rajan_takriti_UT_DT",
            "pochet_wolsey_startup_costs",
            "copperplate_power_flow",
        ],
        relax_binaries=False,
    )

    sd_tps = sorted(m.ShutdownTimePeriods["GEN1_0_t"])
    expr_t4 = m.ComputeStartupCost["GEN1_0_t", 4].expr
    hot_arcs = sorted(
        (v.index()[1], v.index()[2])
        for v in identify_variables(expr_t4)
        if v.parent_component().name == "ShutdownStartupIndicator"
    )
    print(f"ShutdownTimePeriods (initial_status=-1h, 30min): {sd_tps}")
    print(f"t=4 hot-start arcs in ComputeStartupCost: {hot_arcs}")
    if sd_tps[0] != -1 or (2, 4) not in hot_arcs:
        print(
            "FAIL (unpatched): expected initial tp=-1 and hot arc (2, 4) "
            "(2 periods = 1.0 h < 1.5 h cold lag; 5x startup cost distortion)"
        )
        return 1

    print("PASS: pochet_wolsey_startup_costs scales T0State and startup lags")
    return 0


if __name__ == "__main__":
    sys.exit(main())
