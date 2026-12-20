"""Reproducer for EEW-01: pipeline._upsample truncates trailing slots of the final hour for sum variables."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_4/mv-grid-emissions/eeweather")
sys.path.insert(0, str(REPO))

from eeweather.sources.pipeline import resample_by_vocabulary  # noqa: E402

idx = pd.date_range("2023-01-01 00:00", "2023-01-01 02:00", freq="h", tz="UTC")
df = pd.DataFrame({"precipitation": [4.0, 8.0, 12.0]}, index=idx)
expected_total = float(df["precipitation"].sum())  # 24.0 mm

bad = []
for freq in ("30min", "15min"):
    offset = pd.tseries.frequencies.to_offset(freq)
    up = resample_by_vocabulary(df, offset)
    got_total = float(up["precipitation"].sum())
    loss = expected_total - got_total
    print(f"freq={freq}: rows={len(up)}, total={got_total:.4f} mm vs expected={expected_total:.4f} mm (loss={loss:.4f} mm)")
    if not np.isclose(got_total, expected_total, rtol=1e-9):
        bad.append(freq)

if bad:
    print(f"FAIL: _upsample dropped trailing sub-hourly slots of the final hour for: {bad}")
    sys.exit(1)
print("PASS: accumulation total conserved across sub-hourly upsampling")
