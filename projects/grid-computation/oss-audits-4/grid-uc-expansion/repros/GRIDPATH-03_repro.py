"""Reproducer for GRIDPATH-03: fuel_prod raises a string literal on linked horizons."""
from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_4/grid-uc-expansion/gridpath")
sys.path.insert(0, str(REPO))

from gridpath.project.operations.operational_types.fuel_prod import (  # noqa: E402
    fuel_in_storage_tracking_rule,
)

mod = SimpleNamespace(
    balancing_type_project={"FP1": "day"},
    horizon={(1, "day"): 1},
    first_hrz_tmp={("day", 1): 1},
    boundary={("day", 1): "linked"},
)

try:
    fuel_in_storage_tracking_rule(mod, "FP1", 1)
    print("FAIL: expected NotImplementedError, got no exception")
    sys.exit(1)
except NotImplementedError as exc:
    print(f"PASS: raised NotImplementedError: {exc}")
except Exception as exc:
    print(f"FAIL: raised {type(exc).__name__} instead of NotImplementedError: {exc}")
    sys.exit(1)
