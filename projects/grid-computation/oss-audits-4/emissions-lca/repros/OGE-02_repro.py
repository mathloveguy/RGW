"""Standalone reproducer for OGE-02 (singularity-energy/open-grid-emissions).

Pinned HEAD: ed4d7a0820752c70d5c62fb7af74696e6157c4fa (src/oge/emissions.py:138-140)
Bug: add_geothermal_emission_factors aggregates generator rows via
groupby("plant_id_eia", dropna=False).sum() without min_count=1, converting
all-NaN plant geothermal emission factors into 0.0 lb/MMBtu.

Run:
    PYTHONPATH=/tmp/rgw_oss_4/emissions-lca/open-grid-emissions/src \
      /tmp/rgw_oss_4/emissions-lca/venv_oge/bin/python -B \
      projects/grid-computation/oss-audits-4/emissions-lca/repros/OGE-02_repro.py

Exit code: 1 if buggy (unpatched), 0 if fixed (patched).
"""

import sys

import numpy as np
import pandas as pd
import oge.emissions as emissions


def main() -> int:
    orig_calc = emissions.calculate_geothermal_emission_factors
    emissions.calculate_geothermal_emission_factors = lambda year: pd.DataFrame(
        {
            "plant_id_eia": [999, 999],
            "generator_id": ["G1", "G2"],
            "plant_frac": [0.6, 0.4],
            "co2_lb_per_mmbtu": [np.nan, np.nan],
            "nox_lb_per_mmbtu": [np.nan, np.nan],
            "so2_lb_per_mmbtu": [np.nan, np.nan],
        }
    )
    try:
        df = pd.DataFrame({"plant_id_eia": [999], "energy_source_code": ["GEO"]})
        result = emissions.add_geothermal_emission_factors(
            df, 2025, include_co2=True, include_nox=True, include_so2=True
        )
    finally:
        emissions.calculate_geothermal_emission_factors = orig_calc

    failed = False
    for col in ["co2_lb_per_mmbtu", "nox_lb_per_mmbtu", "so2_lb_per_mmbtu"]:
        val = result.loc[0, col]
        print(f"{col}: {val!r} (expected NaN)")
        if not pd.isna(val):
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
