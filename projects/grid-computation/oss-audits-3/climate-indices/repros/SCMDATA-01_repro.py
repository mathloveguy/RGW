"""Standalone reproducer for SCMDATA-01: linear_regression_intercept(unit=None) reports gradient units."""

import sys

from scmdata import ScmRun


def main() -> int:
    run = ScmRun(
        [[1.0], [2.0], [3.0]],
        index=[2000, 2001, 2002],
        columns={
            "model": ["m"],
            "scenario": ["s"],
            "region": ["World"],
            "variable": ["Temperature"],
            "unit": ["K"],
        },
    )
    res = run.linear_regression_intercept()
    got_unit = res["unit"].iloc[0]
    got_val = float(res["intercept"].iloc[0])
    print(f"intercept={got_val:.6f}, unit={got_unit!r} (expected 'kelvin')")
    if got_unit != "kelvin":
        print("FAIL: linear_regression_intercept(unit=None) returned gradient unit instead of intercept unit")
        return 1
    print("PASS: intercept unit matches expected 'kelvin'")
    return 0


if __name__ == "__main__":
    sys.exit(main())
