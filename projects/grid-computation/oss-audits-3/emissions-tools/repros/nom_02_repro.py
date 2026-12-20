"""Standalone reproducer for NOM-02.

DataValidator.apply unconditionally executes
pd.concat(output_list).to_excel(self.output_path, index=False) when
self.output_path is set, crashing with ValueError: No objects to concatenate
whenever zero rows fail validation.

Exits 1 on unpatched HEAD, 0 when fixed.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import pandas as pd
import pyam

from nomenclature.processor.data_validator import (
    DataValidationBounds,
    DataValidationItem,
    DataValidator,
)


def main() -> int:
    df = pyam.IamDataFrame(
        pd.DataFrame(
            {
                "model": ["m1"],
                "scenario": ["s1"],
                "region": ["World"],
                "variable": ["Primary Energy"],
                "unit": ["EJ/yr"],
                "2020": [10.0],
            }
        )
    )
    with tempfile.TemporaryDirectory() as td:
        out_path = Path(td) / "validation_failures.xlsx"
        dv = DataValidator(
            file="inline",
            output_path=out_path,
            criteria_items=[
                DataValidationItem(
                    variable=["Primary Energy"],
                    validation=[DataValidationBounds(lower_bound=0.0, upper_bound=20.0)],
                )
            ],
        )
        try:
            dv.apply(df)
            print("OK: passing validation with output_path completed without crashing.")
            return 0
        except ValueError as exc:
            print(f"CRASH: ValueError: {exc}")
            return 1


if __name__ == "__main__":
    sys.exit(main())
