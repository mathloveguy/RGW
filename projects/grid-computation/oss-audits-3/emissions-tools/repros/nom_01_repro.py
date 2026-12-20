"""Standalone reproducer for NOM-01.

DataValidationValue.tolerance computes self.value * self.rtol + self.atol
without abs(self.value). For negative values (e.g. net-negative CO2/CDR),
tolerance becomes negative and upper_bound < lower_bound, causing exact
matches to fail validation.

Exits 1 on unpatched HEAD, 0 when fixed.
"""

from __future__ import annotations

import sys

import pandas as pd
import pyam

from nomenclature.processor.data_validator import (
    DataValidationError,
    DataValidationItem,
    DataValidationValue,
    DataValidator,
)


def main() -> int:
    crit = DataValidationValue(value=-100.0, rtol=0.1)
    print(
        f"value={crit.value}, rtol={crit.rtol}, tolerance={crit.tolerance}, "
        f"lower_bound={crit.lower_bound}, upper_bound={crit.upper_bound}"
    )

    df = pyam.IamDataFrame(
        pd.DataFrame(
            {
                "model": ["m1"],
                "scenario": ["s1"],
                "region": ["World"],
                "variable": ["Emissions|CO2|AFOLU"],
                "unit": ["Mt CO2/yr"],
                "2050": [-100.0],
            }
        )
    )
    dv = DataValidator(
        file="inline",
        criteria_items=[
            DataValidationItem(
                variable=["Emissions|CO2|AFOLU"],
                year=[2050],
                validation=[crit],
            )
        ],
    )

    failures: list[str] = []
    if crit.tolerance < 0 or crit.lower_bound > crit.upper_bound:
        failures.append(
            f"inverted bounds: lower_bound={crit.lower_bound} > upper_bound={crit.upper_bound}"
        )
    try:
        dv.apply(df)
        print("OK: exact match -100.0 passed DataValidator.apply()")
    except DataValidationError as exc:
        failures.append(f"exact match -100.0 failed DataValidator.apply(): {exc}")
        print(failures[-1])

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
