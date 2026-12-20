"""Reproducer for otoole_02: discount_factor mutates input DataFrame in place.

In src/otoole/results/result_package.py:1219, discount_factor assigns
`discount_rate["YEAR"] = [years] * len(discount_rate)` directly on the
caller's DataFrame, permanently polluting ResultsPackage._package["DiscountRate"].

Exits 1 on unpatched HEAD, 0 on patched HEAD.
"""

import sys

import pandas as pd
from otoole.results.result_package import discount_factor


def main() -> int:
    dr = pd.DataFrame(
        {"REGION": ["R1", "R2"], "VALUE": [0.05, 0.10]}
    ).set_index("REGION")
    cols_before = list(dr.columns)
    discount_factor(["R1", "R2"], [2020, 2021], dr, 0.0)
    cols_after = list(dr.columns)
    print(f"DiscountRate columns before={cols_before} after={cols_after}")
    if cols_after != cols_before:
        print("FAIL (unpatched): caller discount_rate DataFrame mutated in place")
        return 1
    print("PASS: discount_factor leaves caller DataFrame untouched")
    return 0


if __name__ == "__main__":
    sys.exit(main())
