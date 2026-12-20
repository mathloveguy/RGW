"""Standalone reproducer for SDT-02: model_soiling broken random_seed check and replace='False' string.

Expected on unpatched NatLabRockies/solar-data-tools main @ e1cd896e6bd86f2fb12bd4c588af4f3a64103e92: exit 1.
Expected after applying patches/SDT-02.patch: exit 0.
"""

import sys
from unittest.mock import patch
import numpy as np
from solardatatools import model_soiling


def main() -> int:
    failed = False

    df1 = model_soiling.simulate_PV_time_series(
        "2020-01-01", "2020-04-10", nr_of_cleaning_events=50, random_seed=42
    )
    df2 = model_soiling.simulate_PV_time_series(
        "2020-01-01", "2020-04-10", nr_of_cleaning_events=50, random_seed=42
    )
    repro_ok = bool(np.allclose(df1["daily_norm"], df2["daily_norm"]))
    print(f"simulate_PV_time_series(random_seed=42) reproducible: {repro_ok}")
    if not repro_ok:
        failed = True

    real_choice = np.random.choice
    replaces = []

    def _spy_choice(*args, **kwargs):
        replaces.append(kwargs.get("replace"))
        return real_choice(*args, **kwargs)

    with patch("solardatatools.model_soiling.np.random.choice", side_effect=_spy_choice):
        model_soiling.simulate_PV_time_series(
            "2020-01-01", "2020-04-10", nr_of_cleaning_events=50, random_seed=42
        )
        dfs = model_soiling.simulate_PV_time_series_seasonal_soiling(
            "2020-01-01", "2020-12-31", nr_of_cleaning_events=100, random_seed=42
        )

    print(f"np.random.choice replace kwargs: {replaces} (expected [False, False])")
    if replaces != [False, False]:
        failed = True

    n_unique = int(dfs["cleaning_events"].sum())
    print(f"simulate_PV_time_series_seasonal_soiling unique cleaning_events: {n_unique} (expected 100)")
    if n_unique != 100:
        failed = True

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
