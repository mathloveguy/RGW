"""Standalone reproducer for PRIMAP-02.

DataArrayConversionAccessor._fill_category hardcodes "category (IPCC2006)"
instead of new_dim when a conversion rule has multiple target categories.

Exits 1 on unpatched HEAD, 0 when fixed.
"""

from __future__ import annotations

import sys

import climate_categories as cc
import numpy as np
import xarray as xr

import primap2  # noqa: F401
from primap2.tests.test_convert import get_test_data_filepath


def main() -> int:
    cat_a = cc.from_yaml(get_test_data_filepath("simple_categorisation_a.yaml"))
    cat_b = cc.from_yaml(get_test_data_filepath("simple_categorisation_b.yaml"))
    cats = {"A": cat_a, "B": cat_b}
    conv = cc.Conversion.from_csv(
        get_test_data_filepath("test_create_category_name_conversion.csv"), cats=cats
    )
    da = xr.DataArray(
        [[1.0, 2.0, 3.0, 4.0]],
        dims=["time", "category (A)"],
        coords={
            "time": np.array(["2000"], dtype="datetime64[ns]"),
            "category (A)": list(cat_a.keys()),
        },
        name="CO2",
    ).pint.quantify("Gg / yr")

    try:
        out = da.pr.convert(dim="category (A)", conversion=conv)
        print("OK, converted dims:", out.dims, "categories:", list(out.indexes["category (B)"]))
        return 0
    except KeyError as exc:
        print(f"CRASH: KeyError: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
