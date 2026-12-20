"""Reproducer for GRIDEM-02: GraphData.check_generation_by_source omits region=region in has_field(['NG'])."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_4/mv-grid-emissions/gridemissions")
sys.path.insert(0, str(REPO / "src"))

from gridemissions.load import GraphData  # noqa: E402

# Region A has fuel generation (COL) over 2 hours but NO total NG; Region B has NG.
df = pd.DataFrame(
    {
        "E_A_COL": [50.0, 60.0],
        "E_B_NG": [100.0, 110.0],
    },
    index=pd.to_datetime(["2023-01-01 00:00:00", "2023-01-01 01:00:00"]),
)
gd = GraphData(df)
try:
    res = gd.check_generation_by_source("A")
    print(f"gd.check_generation_by_source('A') returned {res!r} (expected True / skip)")
except Exception as exc:
    print(f"FAIL: raised {type(exc).__name__}: {exc}")
    sys.exit(1)

if res is not True:
    print("FAIL: expected True when region lacks NG column")
    sys.exit(1)
print("PASS: check_generation_by_source skips cleanly when region lacks NG")
