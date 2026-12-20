"""Reproducer for GRIDEM-01: GraphData.has_field checks the full field list instead of each loop element."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_4/mv-grid-emissions/gridemissions")
sys.path.insert(0, str(REPO / "src"))

from gridemissions.load import GraphData  # noqa: E402

# Region A has demand (D) only — missing TI and NG. Region B has D, NG, TI.
df = pd.DataFrame(
    {
        "E_A_D": [100.0],
        "E_B_D": [100.0],
        "E_B_NG": [100.0],
        "E_B_TI": [0.0],
    },
    index=pd.to_datetime(["2023-01-01 00:00:00"]),
)
gd = GraphData(df)
got = gd.has_field(["TI", "D", "NG"], region="A")
print(f"gd.has_field(['TI', 'D', 'NG'], region='A') = {got!r} (expected False)")

if got is not False:
    print("FAIL: GraphData.has_field passed field=field instead of field=f to get_cols()")
    sys.exit(1)
print("PASS: GraphData.has_field checks each requested field individually")
