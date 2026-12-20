"""Reproducer for LINOPY-05: Slopes._breakpoints_from_slopes stringifies
non-string (e.g. integer) entity coordinate labels, breaking
add_piecewise_formulation coordinate alignment.

Fails (exit 1) on unpatched HEAD; exits 0 once fixed.
"""
import sys
import warnings
import pandas as pd
import linopy


def main() -> int:
    warnings.filterwarnings("ignore", category=linopy.EvolvingAPIWarning)
    m = linopy.Model()
    idx = pd.Index([1, 2], name="unit")
    x = m.add_variables(lower=0, upper=10, coords=[idx], name="x")
    y = m.add_variables(lower=0, upper=100, coords=[idx], name="y")
    xp = linopy.breakpoints(
        pd.DataFrame([[0, 5, 10], [0, 4, 10]], index=idx), dim="unit"
    )
    sl = linopy.Slopes(
        pd.DataFrame([[1, 2], [2, 3]], index=idx), y0={1: 0.0, 2: 1.0}, dim="unit"
    )
    try:
        m.add_piecewise_formulation((x, xp), (y, sl))
    except Exception as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}")
        return 1
    m.add_constraints(x == pd.Series([5.0, 4.0], index=idx), name="pin_x")
    m.add_objective(y.sum())
    m.solve("highs", output_flag=False)
    vals = y.solution.values.tolist()
    print(f"OK: y={vals} (expected [5.0, 9.0])")
    return 0 if vals == [5.0, 9.0] else 1


if __name__ == "__main__":
    sys.exit(main())
