"""Reproducer for EGRET-05: declare_eq_contingency_branch_power_ptdf_approx checks m.pf and indexes 1D."""
import sys

import pyomo.environ as pe
from egret.model_library.transmission.branch import declare_eq_contingency_branch_power_ptdf_approx


class DummyPTDF:
    def get_contingency_branch_const(self, c, b):
        return 0.0

    def get_contingency_branch_ptdf_abs_max(self, c, b):
        return 1.0

    def get_contingency_branch_ptdf_iterator(self, c, b):
        return iter([("b1", 0.5), ("b2", -0.5)])


def main() -> int:
    con_set = [("c1", "l1")]
    for is_var in (True, False):
        m = pe.ConcreteModel()
        m.p_nw = pe.Var(["b1", "b2"], initialize=0.0)
        if is_var:
            m.pfc = pe.Var(con_set)
        else:
            m.pfc = pe.Expression(con_set)
        try:
            declare_eq_contingency_branch_power_ptdf_approx(m, con_set, DummyPTDF())
        except Exception as exc:
            print(f"FAIL (is_var={is_var}): {type(exc).__name__}: {exc}")
            return 1
    print("PASS: declare_eq_contingency_branch_power_ptdf_approx succeeded for both Var and Expression m.pfc.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
