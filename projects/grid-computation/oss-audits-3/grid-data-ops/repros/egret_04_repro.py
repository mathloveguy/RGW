"""Reproducer for egret_04: KOW_production_costs_super_tight zero-ramp bug.

In egret/model_library/unit_commitment/production_costs.py:213 and 252,
when RU == 0 or RD == 0, the constraint returns:
    m.PowerGenerationPiecewisePoints[g, t][i] <= 0.
instead of:
    m.PiecewiseProduction[g, t, i] <= 0.

For i=0 (point 0.0), Pyomo receives literal True and raises ValueError;
for i>=1 (point > 0), it creates an infeasible numeric constraint.

Exits 1 on unpatched HEAD, 0 on patched HEAD.
"""

import copy
import json
import os
import sys

import egret
from egret.data.model_data import ModelData
from egret.models.unit_commitment import _get_uc_model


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
    md["system"]["time_keys"] = ["1", "2", "3", "4"]
    for load in md["elements"]["load"].values():
        load["p_load"]["values"] = load["p_load"]["values"][:4]
    for g, gd in md["elements"]["generator"].items():
        if gd.get("generator_type") == "thermal":
            gd["must_run"] = False
            gd["min_up_time"] = 1
            gd["min_down_time"] = 1
            gd["startup_cost"] = [[1, 100.0], [2, 200.0]]
            gd["initial_status"] = -1
            gd["initial_p_output"] = 0.0
            if g == "GEN1_0_t":
                gd["ramp_up_60min"] = 0.0
                gd["p_cost"] = {
                    "data_type": "cost_curve",
                    "cost_curve_type": "piecewise",
                    "values": [(150, 100), (300, 500), (455, 1200)],
                }
        elif gd.get("generator_type") == "renewable":
            gd["p_max"] = {"data_type": "time_series", "values": [0.0] * 4}
            gd["p_min"] = {"data_type": "time_series", "values": [0.0] * 4}

    try:
        m = _get_uc_model(
            ModelData(md),
            [
                "garver_3bin_vars",
                "garver_power_vars",
                "garver_power_avail_vars",
                "MLR_generation_limits",
                "damcikurt_ramping",
                "KOW_production_costs_super_tight",
                "rajan_takriti_UT_DT",
                "KOW_startup_costs",
                "copperplate_power_flow",
            ],
            relax_binaries=False,
        )
    except ValueError as exc:
        print(f"FAIL (unpatched): ValueError: {exc}")
        return 1

    expr0 = m.PiecewiseProductionLimits["GEN1_0_t", 1, 0].expr
    expr1 = m.PiecewiseProductionLimits["GEN1_0_t", 1, 1].expr
    print("i=0:", expr0, "| i=1:", expr1)
    assert "PiecewiseProduction[GEN1_0_t,1,0]" in str(expr0)
    assert "PiecewiseProduction[GEN1_0_t,1,1]" in str(expr1)
    print("PASS: KOW_production_costs_super_tight constrains PiecewiseProduction <= 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
