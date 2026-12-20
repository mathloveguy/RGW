"""Minimal reproducer for PyPSA/linopy LINOPY-03: dualize() aux-coord crash.

Pinned commit: 1736a3581ef6a1707907f4c124118b0b2a321fd4

Root cause:
    In linopy.dualization._add_dual_objective() (line 460), accumulating scalar
    terms via `dual_obj += (rhs_masked * dual_vars[name]).sum()` retains
    non-dimension auxiliary coordinates created by scalar `.sel()` (e.g., i='a'
    and i='b'). linopy's strict auxiliary-coordinate conflict check raises
    ValueError instead of constructing the dual LP.

Usage:
    python -B repro_linopy_03_dualize_aux_coords.py              # confirms bug on unpatched
    python -B repro_linopy_03_dualize_aux_coords.py --verify-fix # confirms fix on patched
"""

from __future__ import annotations

import argparse
import sys

import numpy as np
import pandas as pd

from linopy import Model


def run_case(sparse: bool) -> tuple[float, float | None, str | None]:
    m = Model(sparse=sparse)
    idx = pd.Index(["a", "b"], name="i")
    x = m.add_variables(lower=0.0, coords=[idx], name="x")
    m.add_constraints(x.sel(i="a") >= 2.0, name="c1")
    m.add_constraints(x.sel(i="b") >= 3.0, name="c2")
    m.add_objective(4.0 * x.sel(i="a").drop_vars("i") + 5.0 * x.sel(i="b").drop_vars("i"))
    m.solve(solver_name="highs", io_api="direct")
    primal_obj = float(m.objective.value)
    try:
        md = m.dualize()
        md.solve(solver_name="highs", io_api="direct")
        return primal_obj, float(md.objective.value), None
    except ValueError as exc:
        return primal_obj, None, str(exc)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true")
    args = parser.parse_args()

    for sparse in (False, True):
        primal_obj, dual_obj, err = run_case(sparse)
        print(f"[sparse={sparse}] primal_obj={primal_obj}, dual_obj={dual_obj}, err={err!r}")
        if args.verify_fix:
            assert err is None
            assert dual_obj is not None and np.isclose(primal_obj, dual_obj, atol=1e-6)
        else:
            assert err is not None and "Auxiliary coordinate 'i' has conflicting values" in err

    mode = "FIX VERIFIED" if args.verify_fix else "BUG CONFIRMED"
    print(f"RESULT: {mode}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
