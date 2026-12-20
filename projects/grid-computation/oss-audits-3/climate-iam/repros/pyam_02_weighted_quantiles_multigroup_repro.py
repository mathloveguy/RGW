"""Reproducer for PYAM-02: compute.quantiles(weights=...) fails across multiple groups.

At pyam/compute.py:135-148:
    w = df["weight"]
    ...
    for idx, q in itertools.product(idxs, quantiles):
        data = pd.Series(
            wquantiles.quantile(df.loc[idx].values.T, w.values, q), ...
        )
`w.values` spans the entire DataFrame across all (region, variable, unit)
groups instead of being subset to the current group `idx`. Whenever there is
more than one region (or unit), wquantiles.quantile() raises TypeError (or
would silently mis-weight if total length matched a reshaped slice).
"""

import numpy as np
import pandas as pd

import pyam


def main() -> None:
    df = pd.DataFrame(
        [
            ["m1", "s1", "R1", "Emissions|CO2", "Mt CO2/yr", 10.0],
            ["m2", "s1", "R1", "Emissions|CO2", "Mt CO2/yr", 20.0],
            ["m1", "s1", "R2", "Emissions|CO2", "Mt CO2/yr", 100.0],
            ["m2", "s1", "R2", "Emissions|CO2", "Mt CO2/yr", 200.0],
        ],
        columns=["model", "scenario", "region", "variable", "unit", 2020],
    )
    iam = pyam.IamDataFrame(df)
    weights = pd.Series(
        [1.0, 9.0],
        index=pd.MultiIndex.from_tuples(
            [("m1", "s1"), ("m2", "s1")], names=["model", "scenario"]
        ),
        name="weight",
    )
    obs = iam.compute.quantiles([0.5], weights=weights)
    r1 = float(obs.filter(region="R1").data["value"].iloc[0])
    r2 = float(obs.filter(region="R2").data["value"].iloc[0])
    print(f"Weighted median R1={r1:.4f}, R2={r2:.4f}")
    assert r1 > 15.0 and r2 > 150.0, f"Unexpected weighted medians: R1={r1}, R2={r2}"

    # Also test unequal model coverage per region (R1 has m1+m2, R2 has only m1)
    iam_uneq = pyam.IamDataFrame(df.iloc[:3].copy())
    obs_uneq = iam_uneq.compute.quantiles([0.5], weights=weights)
    r2_u = float(obs_uneq.filter(region="R2").data["value"].iloc[0])
    assert np.isclose(r2_u, 100.0), f"Expected R2=100.0, got {r2_u}"
    print(f"Unequal-coverage weighted median R2={r2_u:.4f}")
    print("PASS: compute.quantiles(weights=...) works across multiple groups.")


if __name__ == "__main__":
    main()
