"""Reproducer for otoole_01: capital_recovery_factor crashes on REGION-only DR.

In src/otoole/results/result_package.py:1129, when DiscountRateIdv lacks a
TECHNOLOGY index level (e.g., CapitalInvestment fallback to DiscountRate),
`crf[:] = values` raises ValueError for len(regions) >= 2 and
len(technologies) >= 2.

Exits 1 on unpatched HEAD, 0 on patched HEAD.
"""

import sys

import pandas as pd
from otoole.results.result_package import capital_recovery_factor


def main() -> int:
    dr = pd.DataFrame(
        {"REGION": ["R1", "R2"], "VALUE": [0.05, 0.10]}
    ).set_index("REGION")
    op_life = pd.DataFrame(
        {
            "REGION": ["R1", "R1", "R2", "R2"],
            "TECHNOLOGY": ["T1", "T2", "T1", "T2"],
            "VALUE": [10.0, 20.0, 10.0, 20.0],
        }
    ).set_index(["REGION", "TECHNOLOGY"])

    try:
        actual = capital_recovery_factor(["R1", "R2"], ["T1", "T2"], dr, op_life)
    except ValueError as exc:
        print(f"FAIL (unpatched): ValueError: {exc}")
        return 1

    # Hand-computed (1 - (1+r)^-1) / (1 - (1+r)^-L)
    for (r, t), row in actual.iterrows():
        rate = 1.0 + dr.loc[r, "VALUE"]
        life = op_life.loc[(r, t), "VALUE"]
        expected = (1.0 - rate ** (-1.0)) / (1.0 - rate ** (-life))
        assert abs(row["VALUE"] - expected) < 1e-12, (r, t, row["VALUE"], expected)

    print("PASS: capital_recovery_factor handles multi-region, multi-tech fallback")
    return 0


if __name__ == "__main__":
    sys.exit(main())
