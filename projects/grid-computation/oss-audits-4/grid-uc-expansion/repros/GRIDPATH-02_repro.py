"""Reproducer for GRIDPATH-02: gen_hydro_water total ramp constraints multiply MW by hrs_in_tmp."""
from __future__ import annotations

import sys
from pathlib import Path

import pyomo.environ as pyo

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_4/grid-uc-expansion/gridpath")
sys.path.insert(0, str(REPO))

from gridpath.project.operations.operational_types.gen_hydro_water import (  # noqa: E402
    total_ramp_down_constraint_rule,
    total_ramp_up_constraint_rule,
)

m = pyo.ConcreteModel()
m.G = pyo.Set(initialize=["H1"])
m.T = pyo.Set(initialize=[1, 2])
m.TMPS_BY_BLN_TYPE_HRZ = {("day", 1): [1, 2]}
m.hrs_in_tmp = {1: 4.0, 2: 0.25}  # 4 h block and 15 min block
m.gen_hydro_water_total_ramp_up_limit_mw = {("H1", "day", 1): 100.0}
m.gen_hydro_water_total_ramp_down_limit_mw = {("H1", "day", 1): 100.0}

# Ramp_Up_MW is defined in MW (Power[t] - Power[prev]), not MW/h:
#   t1 ramps 30 MW (4 h block), t2 ramps 40 MW (0.25 h block) -> total = 70 MW (<= 100 MW).
# Multiplying by hrs_in_tmp gives 30*4 + 40*0.25 = 130.0 (> 100.0 -> falsely infeasible!).
m.GenHydroWater_Ramp_Up_MW = pyo.Var(m.G, m.T, initialize={("H1", 1): 30.0, ("H1", 2): 40.0})
m.GenHydroWater_Ramp_Down_MW = pyo.Var(m.G, m.T, initialize={("H1", 1): 30.0, ("H1", 2): 40.0})

up_expr = total_ramp_up_constraint_rule(m, "H1", "day", 1)
dn_expr = total_ramp_down_constraint_rule(m, "H1", "day", 1)
up_lhs = pyo.value(up_expr.args[0])
dn_lhs = pyo.value(dn_expr.args[0])
up_ok = bool(pyo.value(up_expr))
dn_ok = bool(pyo.value(dn_expr))

print(f"total_ramp_up LHS:   {up_lhs} (expected 70.0 MW, limit 100.0 MW, feasible={up_ok})")
print(f"total_ramp_down LHS: {dn_lhs} (expected 70.0 MW, limit 100.0 MW, feasible={dn_ok})")

if abs(up_lhs - 70.0) > 1e-9 or abs(dn_lhs - 70.0) > 1e-9 or not (up_ok and dn_ok):
    print("FAIL: total_ramp_up/down constraint scales MW deltas by hrs_in_tmp")
    sys.exit(1)
print("PASS: total_ramp_up/down constraint sums MW deltas directly")
