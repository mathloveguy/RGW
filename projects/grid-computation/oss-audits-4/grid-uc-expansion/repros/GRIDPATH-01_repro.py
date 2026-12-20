"""Reproducer for GRIDPATH-01: get_weighted_availability_adjustment checks last-loop hybrid_stor."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_4/grid-uc-expansion/gridpath")
sys.path.insert(0, str(REPO))

from ra_toolkit.project.availability.outages.create_availability_iteration_input_csvs import (  # noqa: E402
    get_weighted_availability_adjustment,
)

# Unit A has hybrid_stor=1 (simulated), Unit B (last row) has hybrid_stor=0.
# Because line 677 checks the loop variable `hybrid_stor` instead of
# `project_hyb_stor_outage_adjustment`, Unit A's storage outage array is discarded.
project_df = pd.DataFrame(
    [
        {
            "project": "HYB",
            "unit": "A_hyb",
            "n_units": 1,
            "unit_weight": 1.0,
            "unit_fo_model": "Derate",
            "unit_mttr": 1.0,
            "hybrid_stor": 1,
        },
        {
            "project": "HYB",
            "unit": "B_gen_only",
            "n_units": 1,
            "unit_weight": 0.0,
            "unit_fo_model": "Derate",
            "unit_mttr": 1.0,
            "hybrid_stor": 0,
        },
    ]
)

unit_for_arrays = {
    "A_hyb": np.full((4, 1), 0.1),
    "B_gen_only": np.full((4, 1), 0.2),
}

adj, hyb_stor_adj = get_weighted_availability_adjustment(
    project_df=project_df,
    tmps=[1, 2, 3, 4],
    unit_for_arrays=unit_for_arrays,
    user_provided_seeding=False,
    project_iteration_seed=None,
    max_integer_for_unit_outage_seeding=None,
    hyb_stor_seed_unit_increment=None,
)

print("adj:         ", adj.tolist())
print("hyb_stor_adj:", None if hyb_stor_adj is None else hyb_stor_adj.tolist(), "expected [0.9, 0.9, 0.9, 0.9]")

if hyb_stor_adj is None or not np.allclose(hyb_stor_adj, 0.9):
    print("FAIL: hybrid storage outage availability was silently discarded")
    sys.exit(1)
print("PASS: hybrid storage outage availability preserved regardless of unit ordering")
