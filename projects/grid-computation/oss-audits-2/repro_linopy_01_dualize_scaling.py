"""Minimal reproducer for PyPSA/linopy LINOPY-01: dualize() scaling corruption.

Pinned commit: 1736a3581ef6a1707907f4c124118b0b2a321fd4

Root cause:
    linopy.dualization.dualize() copies the primal model (m1 = m.copy()) while
    leaving variable, constraint, and objective scaling factors in place.
    _lift_bounds_to_constraints() then appends bound constraints with default
    scaling=1.0, _add_dual_feasibility_constraints() reads scaled matrices
    M.A and M.c, and _add_dual_objective() uses unscaled con.rhs. As a result,
    dual variables, objective values, and even active constraint sets are wrong.

Usage:
    python -B repro_linopy_01_dualize_scaling.py              # confirms bug on unpatched
    python -B repro_linopy_01_dualize_scaling.py --verify-fix # confirms fix on patched
"""

from __future__ import annotations

import argparse
import sys

import numpy as np

from linopy import Model


def _solve_obj(m: Model) -> float:
    m.solve(solver_name="highs", io_api="direct")
    assert m.termination_condition == "optimal", f"Unexpected status: {m.termination_condition}"
    return float(m.objective.value)


def run_case_strong_duality(sparse: bool) -> dict[str, float]:
    """min 2*x, x >= 5, var.scaling=10, con.scaling=100, obj.scaling=0.001."""
    m = Model(sparse=sparse)
    x = m.add_variables(lower=0.0, name="x", scaling=10.0)
    m.add_constraints(x >= 5.0, name="c", scaling=100.0)
    m.add_objective(2.0 * x, sense="min")
    m.objective.scaling = 0.001

    primal_obj = _solve_obj(m)
    primal_dual = float(m.constraints["c"].dual.item())
    md = m.dualize()
    dual_obj = _solve_obj(md)
    dual_var = float(md.variables["c"].solution.item())
    return {
        "primal_obj": primal_obj,
        "dual_obj": dual_obj,
        "primal_dual": primal_dual,
        "dual_var": dual_var,
        "ratio": primal_obj / dual_obj,
    }


def run_case_active_set_flip(sparse: bool) -> dict[str, float]:
    """min 7*x, 2 <= x <= 5 (var.scaling=10), x >= 3 (con.scaling=4), obj.scaling=0.01."""
    m = Model(sparse=sparse)
    x = m.add_variables(lower=2.0, upper=5.0, name="x", scaling=10.0)
    m.add_constraints(x >= 3.0, name="c", scaling=4.0)
    m.add_objective(7.0 * x, sense="min")
    m.objective.scaling = 0.01

    primal_obj = _solve_obj(m)
    primal_c_dual = float(m.constraints["c"].dual.item())
    md = m.dualize()
    dual_obj = _solve_obj(md)
    dual_c = float(md.variables["c"].solution.item())
    dual_lb = float(md.variables["x-bound-lower"].solution.item())
    return {
        "primal_obj": primal_obj,
        "dual_obj": dual_obj,
        "primal_c_dual": primal_c_dual,
        "dual_c": dual_c,
        "dual_lb": dual_lb,
        "ratio": primal_obj / dual_obj,
    }


def run_case_maximization(sparse: bool) -> dict[str, float]:
    """max 5*x, x <= 8, var.scaling=2, con.scaling=5, obj.scaling=0.1."""
    m = Model(sparse=sparse)
    x = m.add_variables(lower=0.0, name="x", scaling=2.0)
    m.add_constraints(x <= 8.0, name="c", scaling=5.0)
    m.add_objective(5.0 * x, sense="max")
    m.objective.scaling = 0.1

    primal_obj = _solve_obj(m)
    primal_dual = float(m.constraints["c"].dual.item())
    md = m.dualize()
    dual_obj = _solve_obj(md)
    dual_var = float(md.variables["c"].solution.item())
    return {
        "primal_obj": primal_obj,
        "dual_obj": dual_obj,
        "primal_dual": primal_dual,
        "dual_var": dual_var,
        "ratio": primal_obj / dual_obj,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true")
    args = parser.parse_args()

    for sparse in (False, True):
        r1 = run_case_strong_duality(sparse)
        r2 = run_case_active_set_flip(sparse)
        r3 = run_case_maximization(sparse)
        print(
            f"[sparse={sparse}] Case 1 (min scaling): "
            f"primal_obj={r1['primal_obj']:.6g}, dual_obj={r1['dual_obj']:.6g} "
            f"({r1['ratio']:.6g}x), primal_dual={r1['primal_dual']:.6g}, dual_var={r1['dual_var']:.6g}"
        )
        print(
            f"[sparse={sparse}] Case 2 (active-set flip): "
            f"primal_obj={r2['primal_obj']:.6g}, dual_obj={r2['dual_obj']:.6g} "
            f"({r2['ratio']:.6g}x), primal_c_dual={r2['primal_c_dual']:.6g}, "
            f"dual_c={r2['dual_c']:.6g}, dual_lb={r2['dual_lb']:.6g}"
        )
        print(
            f"[sparse={sparse}] Case 3 (max scaling): "
            f"primal_obj={r3['primal_obj']:.6g}, dual_obj={r3['dual_obj']:.6g} "
            f"({r3['ratio']:.6g}x), primal_dual={r3['primal_dual']:.6g}, dual_var={r3['dual_var']:.6g}"
        )

        if args.verify_fix:
            assert np.isclose(r1["primal_obj"], r1["dual_obj"], rtol=1e-6, atol=1e-6)
            assert np.isclose(r1["primal_dual"], r1["dual_var"], rtol=1e-6, atol=1e-6)
            assert np.isclose(r2["primal_obj"], r2["dual_obj"], rtol=1e-6, atol=1e-6)
            assert np.isclose(r2["primal_c_dual"], r2["dual_c"], rtol=1e-6, atol=1e-6)
            assert np.isclose(r2["dual_lb"], 0.0, atol=1e-6)
            assert np.isclose(r3["primal_obj"], r3["dual_obj"], rtol=1e-6, atol=1e-6)
            assert np.isclose(r3["primal_dual"], r3["dual_var"], rtol=1e-6, atol=1e-6)
        else:
            assert np.isclose(r1["ratio"], 100000.0, rtol=1e-4), f"Expected 1e5x mismatch, got {r1['ratio']}"
            assert np.isclose(r2["dual_c"], 0.0, atol=1e-9), f"Expected active-set flip dual_c=0, got {r2['dual_c']}"
            assert np.isclose(r2["dual_lb"], 0.07, atol=1e-9), f"Expected dual_lb=0.07, got {r2['dual_lb']}"
            assert np.isclose(r2["ratio"], 150.0, rtol=1e-4), f"Expected 150x mismatch, got {r2['ratio']}"
            assert np.isclose(r3["ratio"], 50.0, rtol=1e-4), f"Expected 50x mismatch, got {r3['ratio']}"

    mode = "FIX VERIFIED" if args.verify_fix else "BUG CONFIRMED"
    print(f"RESULT: {mode}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
