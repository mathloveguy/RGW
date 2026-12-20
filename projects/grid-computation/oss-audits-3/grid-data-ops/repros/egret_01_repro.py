"""Reproducer for egret_01: MLR_startup_costs crashes with garver_2bin_vars.

In egret/model_library/unit_commitment/startup_costs.py:
- Line 208 builds [m.UnitStart[g, t-i] for i in range(this_lag, next_lag)]
  without guarding t >= next_lag, raising KeyError on negative time indices.
- Line 217 calls linear_coefs.apppend(-1.) (typo for append), raising
  AttributeError whenever t > next_lag.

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
        elif gd.get("generator_type") == "renewable":
            gd["p_max"] = {"data_type": "time_series", "values": [0.0] * 4}
            gd["p_min"] = {"data_type": "time_series", "values": [0.0] * 4}

    try:
        m = _get_uc_model(
            ModelData(md),
            [
                "garver_2bin_vars",
                "garver_power_vars",
                "garver_power_avail_vars",
                "MLR_generation_limits",
                "damcikurt_ramping",
                "KOW_production_costs",
                "rajan_takriti_UT_DT_2bin",
                "MLR_startup_costs",
                "copperplate_power_flow",
            ],
            relax_binaries=False,
        )
    except (AttributeError, KeyError) as exc:
        print(f"FAIL (unpatched): {type(exc).__name__}: {exc}")
        return 1

    # Confirm constraint built cleanly for t == next_lag and t > next_lag
    assert ("GEN1_0_t", 1, 2) in m.delta_ineq
    assert ("GEN1_0_t", 1, 3) in m.delta_ineq
    assert ("GEN1_0_t", 1, 1) not in m.delta_ineq
    print("PASS: MLR_startup_costs built cleanly with garver_2bin_vars")
    return 0


if __name__ == "__main__":
    sys.exit(main())
