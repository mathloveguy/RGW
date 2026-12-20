"""Standalone reproducer for SIL-02 (GranthamImperial/silicone).

Pinned HEAD: bdf982f527373558dc8f91a38dd1b7cee023b957
Location: src/silicone/database_crunchers/rms_closest.py:256-273, 298-311
Bug: _filter_for_overlap uses value_counts() == len(leaders) without counting
distinct variables, so a scenario with 2 regions of CO2 and 0 rows of CH4 passes
filtering; _select_closest then uses fill_value=0, assigning 0 error to missing
CH4 and selecting follower=999.0 over the complete closer scenario (1.0).

Run:
    PYTHONPATH=/tmp/rgw_oss_4/emissions-lca/silicone/src \
      /tmp/rgw_oss_4/emissions-lca/venv_np2/bin/python -B \
      projects/grid-computation/oss-audits-4/emissions-lca/repros/SIL-02_repro.py

Exit code: 1 if buggy (unpatched), 0 if fixed (patched).
"""

import sys

import numpy as np
import pandas as pd
from pyam import IamDataFrame
from silicone.database_crunchers.rms_closest import RMSClosest


def main() -> int:
    db = IamDataFrame(
        pd.DataFrame(
            [
                ["M", "CompleteGood", "R1", "Emissions|CO2", "Mt CO2/yr", 10.0],
                ["M", "CompleteGood", "R1", "Emissions|CH4", "Mt CH4/yr", 90.0],
                ["M", "CompleteGood", "R1", "Emissions|N2O", "kt N2O/yr", 1.0],
                ["M", "MissingCH4", "R1", "Emissions|CO2", "Mt CO2/yr", 10.0],
                ["M", "MissingCH4", "R2", "Emissions|CO2", "Mt CO2/yr", 10.0],
                ["M", "MissingCH4", "R1", "Emissions|N2O", "kt N2O/yr", 999.0],
            ],
            columns=["model", "scenario", "region", "variable", "unit", 2020],
        )
    )
    target = IamDataFrame(
        pd.DataFrame(
            [
                ["T", "S", "R1", "Emissions|CO2", "Mt CO2/yr", 10.0],
                ["T", "S", "R1", "Emissions|CH4", "Mt CH4/yr", 100.0],
            ],
            columns=["model", "scenario", "region", "variable", "unit", 2020],
        )
    )
    res = RMSClosest(db).derive_relationship("Emissions|N2O", ["Emissions|CO2", "Emissions|CH4"])(target)
    selected = float(res.timeseries()[2020].iloc[0])
    print(f"selected N2O={selected:.1f} kt N2O/yr (expected 1.0, ratio={selected / 1.0:.1f}x)")
    return 0 if np.isclose(selected, 1.0) else 1


if __name__ == "__main__":
    sys.exit(main())
