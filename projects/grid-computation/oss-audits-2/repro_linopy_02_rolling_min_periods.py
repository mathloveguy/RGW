"""Minimal reproducer for PyPSA/linopy LINOPY-02: rolling() ignores min_periods.

Pinned commit: 1736a3581ef6a1707907f4c124118b0b2a321fd4

Root cause:
    LinearExpressionRolling.sum() (linopy/expressions.py:938-951) calls
    DatasetRolling.construct("_rolling_term") without masking windows that have
    fewer than min_periods valid observations, in both dense and CSR sparse paths.
    A 3-hour rolling lower bound x.rolling(t=3, min_periods=3).sum() >= 25 with
    0 <= x <= 10 turns a feasible LP into an infeasible LP because t=0 (1 term)
    and t=1 (2 terms) cannot reach 25.

Note:
    When min_periods is omitted (None), existing upstream test
    test_linear_expression_rolling_with_const asserts partial startup windows, so
    the patch enforces min_periods when explicitly supplied.

Usage:
    python -B repro_linopy_02_rolling_min_periods.py              # confirms bug on unpatched
    python -B repro_linopy_02_rolling_min_periods.py --verify-fix # confirms fix on patched
"""

from __future__ import annotations

import argparse
import sys

import numpy as np
import pandas as pd

from linopy import Model


def run_case(sparse: bool) -> tuple[list[float], list[bool], str, float | None]:
    m = Model(sparse=sparse)
    t = pd.RangeIndex(4, name="t")
    x = m.add_variables(lower=0.0, upper=10.0, coords=[t], name="x")
    rolled = (1.0 * x + 15.0).rolling(t=3, min_periods=3).sum()
    consts = [float(v) for v in rolled.const.values]
    has_terms = [bool(v) for v in rolled.has_terms.values]

    m.add_constraints(x.rolling(t=3, min_periods=3).sum() >= 25.0, name="roll_lb")
    m.add_objective(x.sum(), sense="min")
    m.solve(solver_name="highs", io_api="direct")
    status = str(m.termination_condition)
    obj = float(m.objective.value) if status == "optimal" else None
    return consts, has_terms, status, obj


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true")
    args = parser.parse_args()

    for sparse in (False, True):
        consts, has_terms, status, obj = run_case(sparse)
        print(
            f"[sparse={sparse}] consts={consts}, has_terms={has_terms}, "
            f"status={status}, obj={obj}"
        )
        if args.verify_fix:
            assert np.isnan(consts[0]) and np.isnan(consts[1])
            np.testing.assert_allclose(consts[2:], [45.0, 45.0])
            assert has_terms == [False, False, True, True]
            assert status == "optimal"
            assert obj is not None and np.isclose(obj, 30.0, atol=1e-6)
        else:
            np.testing.assert_allclose(consts, [15.0, 30.0, 45.0, 45.0])
            assert has_terms == [True, True, True, True]
            assert status == "infeasible"

    mode = "FIX VERIFIED" if args.verify_fix else "BUG CONFIRMED"
    print(f"RESULT: {mode}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
