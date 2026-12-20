"""Reproducer for PYAM-01: convert_unit() corrupts HFC4310mee / HFC43-10mee units.

At pyam/units.py:36-41:
    _current, _to = (
        i.replace("-equiv", "")
        .replace("HFC43-10", "HFC4310")
        .replace("HFC4310", "HFC4310mee")
        for i in [current, to]
    )
When unit already uses 'HFC4310mee' (the GCAGES/Kyoto synonym accepted in
pyam/emissions.py:40,52), the second .replace() produces 'HFC4310meemee',
raising DimensionalityError in both convert_unit() and aggregate_kyoto_ghg().
Similarly, 'kt HFC43-10mee/yr' would be missed by a negative-lookahead regex
`HFC43-?10(?!mee)` and fail with DefinitionSyntaxError.
"""

import numpy as np
import pandas as pd

import pyam


def main() -> None:
    df = pd.DataFrame(
        [
            ["m", "s", "World", "Emissions|CO2", "Mt CO2/yr", 10.0],
            ["m", "s", "World", "Emissions|CH4", "Mt CH4/yr", 1.0],
            ["m", "s", "World", "Emissions|N2O", "Mt N2O/yr", 0.1],
            ["m", "s", "World", "Emissions|HFC|HFC4310mee", "kt HFC4310mee/yr", 1.0],
        ],
        columns=["model", "scenario", "region", "variable", "unit", 2020],
    )
    iam = pyam.IamDataFrame(df)
    converted = iam.filter(variable="Emissions|HFC*").convert_unit(
        "kt HFC4310mee/yr", "Mt CO2e/yr", context="AR6GWP100"
    )
    val = float(converted.data["value"].iloc[0])
    print(f"1 kt HFC4310mee/yr -> {val:.6f} Mt CO2e/yr (AR6GWP100)")

    # Verify all 4 notations convert cleanly to 1.6 Mt CO2e/yr
    for notation in ("HFC43-10", "HFC4310", "HFC4310mee", "HFC43-10mee"):
        u = f"kt {notation}/yr"
        d = pyam.IamDataFrame(
            pd.DataFrame(
                [["m", "s", "World", "Emissions|HFC|HFC43-10", u, 1.0]],
                columns=["model", "scenario", "region", "variable", "unit", 2020],
            )
        )
        v = float(
            d.convert_unit(u, "Mt CO2e/yr", context="AR6GWP100").data["value"].iloc[0]
        )
        print(f"  {u:20s} -> {v:.6f} Mt CO2e/yr")
        assert np.isclose(v, 1.6), f"{u}: expected 1.6, got {v}"

    agg = iam.aggregate_kyoto_ghg(metric="AR6GWP100")
    total = float(agg.data["value"].iloc[0])
    # AR6GWP100: CO2=1, CH4=27.9, N2O=273, HFC4310mee=1600 (1 kt = 1.6 Mt CO2e)
    print(f"aggregate_kyoto_ghg(AR6GWP100) = {total:.6f} Mt CO2e/yr")
    assert np.isclose(total, 66.8), f"Unexpected Kyoto GHG sum: {total}"
    print("PASS: all 4 HFC4310mee notations and Kyoto GHG aggregation succeeded.")


if __name__ == "__main__":
    main()
