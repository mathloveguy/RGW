"""Reproducer for EGRET-06: declare_ineq_p_contingency_branch_thermal_bounds references undefined con_set."""
import sys

import pyomo.environ as pe
from egret.model_library.transmission.branch import declare_ineq_p_contingency_branch_thermal_bounds


def main() -> int:
    con_set = [("c1", "l1")]
    m = pe.ConcreteModel()
    m.pfc = pe.Var(con_set)
    try:
        declare_ineq_p_contingency_branch_thermal_bounds(m, con_set, {"l1": 100.0})
    except Exception as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}")
        return 1
    print("PASS: declare_ineq_p_contingency_branch_thermal_bounds created constraint cleanly.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
