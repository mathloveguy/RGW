"""Reproducer for egret_02: damcikurt_ramping_2period indexes UnitStart[g, i].

In egret/model_library/unit_commitment/ramping_limits.py:211,
two_period_ramp_up_rule references m.UnitStart[g, i] instead of
m.UnitStart[g, t+i] (compare two_period_ramp_down_rule at line 222 which uses
m.UnitStop[g, t+i]).

For t=3 and j=2, the constraint inspects UnitStart[1] and UnitStart[2]
instead of UnitStart[4] and UnitStart[5], allowing illegal ramp jumps or
forbidding valid startups.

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
    md["system"]["time_keys"] = ["1", "2", "3", "4", "5", "6"]
    for load in md["elements"]["load"].values():
        load["p_load"]["values"] = load["p_load"]["values"][:6]
    for gd in md["elements"]["generator"].values():
        if gd.get("generator_type") == "thermal":
            gd["must_run"] = False
            gd["ramp_up_60min"] = 60.0
            gd["ramp_down_60min"] = 60.0
            if gd["p_max"] >= 320.0:
                gd["startup_capacity"] = 320.0
                gd["shutdown_capacity"] = 320.0
            else:
                gd["startup_capacity"] = gd["p_min"]
                gd["shutdown_capacity"] = gd["p_min"]
        elif gd.get("generator_type") == "renewable":
            gd["p_max"] = {"data_type": "time_series", "values": [0.0] * 6}
            gd["p_min"] = {"data_type": "time_series", "values": [0.0] * 6}

    m = _get_uc_model(
        ModelData(md),
        [
            "garver_3bin_vars",
            "garver_power_vars",
            "garver_power_avail_vars",
            "MLR_generation_limits",
            "damcikurt_ramping_2period",
            "KOW_production_costs",
            "rajan_takriti_UT_DT",
            "KOW_startup_costs",
            "copperplate_power_flow",
        ],
        relax_binaries=False,
    )

    c = m.EnforceTwoPeriodRampUpRule["GEN1_0_t", 3]
    start_vars = sorted(
        v.index()[1]
        for v in identify_variables(c.expr)
        if v.parent_component().name == "UnitStart"
    )
    print(f"t=3 EnforceTwoPeriodRampUpRule UnitStart indices: {start_vars}")
    if start_vars != [4, 5]:
        print("FAIL (unpatched): expected [4, 5] (t+1..t+j), got", start_vars)
        return 1

    # Also verify a feasible trajectory starting at t=4 (UnitStart[4]=1, UnitStart[1]=UnitStart[2]=0)
    # is rejected unpatched? Check RHS: with UnitOn[5]=1, P[3]=0, UnitStart[4]=1,
    # MaxP[5] can be SU(320)-Pmin(150)+RU(60) = 230 above Pmin.
    # Unpatched gives 2*60*1 + 0 = 120 < 230 (110 MW artificial restriction!).
    print("PASS: two_period_ramp_up_rule references UnitStart[g, t+i]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
