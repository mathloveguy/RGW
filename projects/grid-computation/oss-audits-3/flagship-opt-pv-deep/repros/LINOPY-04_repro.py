"""Reproducer for LINOPY-04: persistent in-place updates ignore variable,
constraint, and objective scaling factors.

Fails (exit 1) on unpatched HEAD; exits 0 once fixed.
"""
import sys
import numpy as np
import linopy
from linopy.solvers import Solver


def check_var_lower_scaling() -> bool:
    m = linopy.Model()
    x = m.add_variables(lower=0.0, upper=10.0, name="x")
    x.solver_scaling.values = 100.0
    m.add_constraints(x >= 2.0, name="c1")
    m.add_objective(3.0 * x)
    s = Solver.from_name("highs", io_api="direct", track_updates=True, options={"output_flag": False})
    s.solve(m, assign=True)
    m.variables["x"].lower.values = 4.0
    r = s.solve(m, assign=True)
    ok = (
        r.status.is_ok
        and np.isclose(m.variables["x"].solution.item(), 4.0)
        and np.isclose(r.solution.objective, 12.0)
    )
    print(f"[var_lower] status={r.status.termination_condition.value} obj={r.solution.objective} (expected 12.0, x=4.0) ok={ok}")
    return ok


def check_var_coef_scaling() -> bool:
    m = linopy.Model()
    a = m.add_variables(lower=0.0, upper=10.0, name="a")
    a.solver_scaling.values = 100.0
    m.add_constraints(2.0 * a >= 10.0, name="c1")
    m.add_objective(1.0 * a)
    s = Solver.from_name("highs", io_api="direct", track_updates=True, options={"output_flag": False})
    s.solve(m, assign=True)
    m.constraints["c1"].update(lhs=4.0 * a, rhs=10.0)
    r = s.solve(m, assign=True)
    val = m.variables["a"].solution.item() if r.status.is_ok else float("nan")
    ok = np.isclose(val, 2.5) and np.isclose(r.solution.objective, 2.5)
    print(f"[var_coef]  a={val} obj={r.solution.objective} (expected a=2.5, obj=2.5) ok={ok}")
    return ok


def check_con_scaling() -> bool:
    m = linopy.Model()
    y = m.add_variables(lower=0.0, upper=10.0, name="y")
    m.add_constraints(y >= 2.0, name="c1", scaling=10.0)
    m.add_objective(3.0 * y)
    s = Solver.from_name("highs", io_api="direct", track_updates=True, options={"output_flag": False})
    s.solve(m, assign=True)
    m.constraints["c1"].update(rhs=5.0)
    r = s.solve(m, assign=True)
    val = m.variables["y"].solution.item() if r.status.is_ok else float("nan")
    ok = np.isclose(val, 5.0) and np.isclose(r.solution.objective, 15.0)
    print(f"[con_rhs]   y={val} obj={r.solution.objective} (expected y=5.0, obj=15.0) ok={ok}")
    return ok


def check_obj_scaling() -> bool:
    m = linopy.Model()
    z = m.add_variables(lower=0.0, upper=10.0, name="z")
    m.add_constraints(z >= 2.0, name="c1")
    m.add_objective(3.0 * z)
    m.objective.scaling = 100.0
    s = Solver.from_name("highs", io_api="direct", track_updates=True, options={"output_flag": False})
    s.solve(m, assign=True)
    m.objective.expression = 5.0 * z
    r = s.solve(m, assign=True)
    ok = np.isclose(r.solution.objective, 1000.0) and np.isclose(m.objective.value, 10.0)
    print(f"[obj_scale] raw_obj={r.solution.objective} model_obj={m.objective.value} (expected raw=1000.0, model=10.0) ok={ok}")
    return ok


def main() -> int:
    results = [
        check_var_lower_scaling(),
        check_var_coef_scaling(),
        check_con_scaling(),
        check_obj_scaling(),
    ]
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
