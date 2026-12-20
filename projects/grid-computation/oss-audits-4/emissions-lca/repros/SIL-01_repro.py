"""Standalone reproducer for SIL-01 (GranthamImperial/silicone).

Pinned HEAD: bdf982f527373558dc8f91a38dd1b7cee023b957
Location: src/silicone/database_crunchers/time_dep_ratio.py:211 vs 225
Bug: For x == 0 (e.g. net-zero CO2 in 2050), null-checking maps 0 -> "pos"
while multiplication maps 0 -> "neg". With a positive-only infiller DB, 0 * NaN
drops the 2050 row silently; with a negative-only DB, it raises ValueError.

Run:
    PYTHONPATH=/tmp/rgw_oss_4/emissions-lca/silicone/src \
      /tmp/rgw_oss_4/emissions-lca/venv_np2/bin/python -B \
      projects/grid-computation/oss-audits-4/emissions-lca/repros/SIL-01_repro.py

Exit code: 1 if buggy (unpatched), 0 if fixed (patched).
"""

import sys

import numpy as np
import pandas as pd
from pyam import IamDataFrame
from silicone.database_crunchers.time_dep_ratio import TimeDepRatio


def run_case(leader_sign: float) -> bool:
    label = "positive-only" if leader_sign > 0 else "negative-only"
    infiller = IamDataFrame(
        pd.DataFrame(
            [
                ["M", "S1", "World", "Emissions|CO2", "Mt CO2/yr", 10.0 * leader_sign, 10.0 * leader_sign],
                ["M", "S1", "World", "Emissions|CH4", "Mt CH4/yr", 2.0, 2.0],
            ],
            columns=["model", "scenario", "region", "variable", "unit", 2020, 2050],
        )
    )
    target = IamDataFrame(
        pd.DataFrame(
            [["M2", "NZ", "World", "Emissions|CO2", "Mt CO2/yr", 5.0 * leader_sign, 0.0]],
            columns=["model", "scenario", "region", "variable", "unit", 2020, 2050],
        )
    )
    try:
        res = TimeDepRatio(infiller).derive_relationship("Emissions|CH4", ["Emissions|CO2"])(target)
        ts = res.timeseries()
        has_2050 = 2050 in ts.columns
        val_2050 = float(ts[2050].iloc[0]) if has_2050 else None
        print(f"{label}: columns={list(ts.columns)}, 2050={val_2050} (expected 0.0)")
        return not (has_2050 and np.isclose(val_2050, 0.0) and np.isclose(ts[2020].iloc[0], 1.0))
    except Exception as exc:
        print(f"{label}: raised {type(exc).__name__}: {exc} (expected 2050=0.0)")
        return True


def main() -> int:
    bad_pos = run_case(1.0)
    bad_neg = run_case(-1.0)
    return 1 if (bad_pos or bad_neg) else 0


if __name__ == "__main__":
    sys.exit(main())
