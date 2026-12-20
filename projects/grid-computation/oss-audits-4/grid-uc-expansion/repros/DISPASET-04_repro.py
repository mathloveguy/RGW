"""Reproducer for DISPASET-04: check_chp uses impossible chained comparisons (0 > x > 10 and 0 > x > 1)."""
from __future__ import annotations

import sys
import types
from pathlib import Path

import pandas as pd

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_4/grid-uc-expansion/Dispa-SET")
sys.path.insert(0, str(REPO))

g = types.ModuleType("gams")
gc = types.ModuleType("gams.core")
gdx = types.ModuleType("gams.core.gdx")
g.core = gc
gc.gdx = gdx
sys.modules.setdefault("gams", g)
sys.modules.setdefault("gams.core", gc)
sys.modules.setdefault("gams.core.gdx", gdx)

from dispaset.common import DispaSETValidationError  # noqa: E402
from dispaset.preprocessing.data_check import check_chp  # noqa: E402

cases = [
    ("negative CHPPowerToHeat (-0.5, p2h)", "p2h", -0.5, 0.15),
    ("excessive CHPPowerToHeat (15.0)", "extraction", 15.0, 0.15),
    ("negative CHPPowerLossFactor (-0.2)", "extraction", 0.8, -0.2),
    ("excessive CHPPowerLossFactor (1.5)", "extraction", 0.8, 1.5),
]

failures = []
for label, chp_type, p2h, plf in cases:
    plants = pd.DataFrame(
        {
            "Unit": ["CHP1"],
            "PowerCapacity": [100.0],
            "CHPType": [chp_type],
            "CHPMaxHeat": [50.0],
            "CHPPowerToHeat": [p2h],
            "CHPPowerLossFactor": [plf],
            "Efficiency": [0.5],
        },
        index=["CHP1"],
    )
    try:
        check_chp({}, plants)
        print(f"MISSED: {label} passed validation without raising DispaSETValidationError")
        failures.append(label)
    except DispaSETValidationError as exc:
        print(f"CAUGHT: {label} -> {exc}")

if failures:
    print(f"FAIL: check_chp silently accepted {len(failures)} invalid CHP parameter case(s)")
    sys.exit(1)
print("PASS: check_chp rejects all out-of-range CHPPowerToHeat and CHPPowerLossFactor inputs")
