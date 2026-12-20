"""Reproducer for GRIDEM-03: workflows._update_dataset computes n_new after merging df_new into df_hist."""
from __future__ import annotations

import logging
import sys
import tempfile
from pathlib import Path

import pandas as pd

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_4/mv-grid-emissions/gridemissions")
sys.path.insert(0, str(REPO / "src"))

from gridemissions.workflows import _update_dataset  # noqa: E402

messages: list[str] = []


class _ListHandler(logging.Handler):
    def emit(self, record: logging.LogRecord) -> None:
        messages.append(record.getMessage())


logger = logging.getLogger("gridemissions.workflows")
logger.setLevel(logging.DEBUG)
handler = _ListHandler()
logger.addHandler(handler)

with tempfile.TemporaryDirectory() as td:
    tmp = Path(td)
    hist_dir = tmp / "hist"
    new_dir = tmp / "new"
    hist_dir.mkdir()
    new_dir.mkdir()
    # 1 existing row (00:00) in hist; 1 updated row (00:00) + 2 new rows (01:00, 02:00) in new
    pd.DataFrame({"E_A_D": [10.0]}, index=pd.to_datetime(["2023-01-01 00:00"])).to_csv(
        hist_dir / "data_elec.csv"
    )
    pd.DataFrame(
        {"E_A_D": [11.0, 20.0, 30.0]},
        index=pd.to_datetime(["2023-01-01 00:00", "2023-01-01 01:00", "2023-01-01 02:00"]),
    ).to_csv(new_dir / "data_elec.csv")

    _update_dataset("data_elec.csv", hist_dir, new_dir, pd.Timestamp("2023-01-01 00:00"))

summary = next((m for m in messages if m.startswith("Added:")), "")
print(f"Logged: {summary!r} (expected 'Added: 2 / Updated: 1')")
if summary != "Added: 2 / Updated: 1":
    print("FAIL: _update_dataset computed n_new after df_new was concatenated into df_hist")
    sys.exit(1)
print("PASS: _update_dataset logs exact added and updated row counts")
