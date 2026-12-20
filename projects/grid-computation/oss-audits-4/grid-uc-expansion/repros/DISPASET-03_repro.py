"""Reproducer for DISPASET-03: group_plants uses (Sector1 != np.nan).all(), dropping NaN rows and ignoring Sector2."""
from __future__ import annotations

import sys
import types
from pathlib import Path

import numpy as np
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

from dispaset.preprocessing.utils import group_plants  # noqa: E402


def _make_plants(sector1: list, sector2: list) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "index": [0, 1],
            "Unit": ["U1", "U2"],
            "Zone": ["Z1", "Z1"],
            "Technology": ["GTUR", "GTUR"],
            "Fuel": ["GAS", "GAS"],
            "CHPType": ["", ""],
            "Sector1": sector1,
            "Sector2": sector2,
            "PowerCapacity": [100.0, 200.0],
            "Nunits": [1.0, 1.0],
            "PartLoadMin": [0.2, 0.2],
            "StartUpCost": [0.0, 0.0],
            "NoLoadCost": [0.0, 0.0],
        },
        index=[0, 1],
    )


# Case A: non-sector-coupled fleet where Sector1 is NaN -> buggy code drops ALL capacity!
plants_nan = _make_plants([np.nan, np.nan], [np.nan, np.nan])
merged_nan = group_plants(plants_nan, method="Standard")
cap_nan = float(merged_nan["PowerCapacity"].sum())

# Case B: two units sharing Sector1 but connected to DIFFERENT Sector2 zones -> must stay separate!
plants_s2 = _make_plants(["Z1_h2", "Z1_h2"], ["Z1_th_a", "Z1_th_b"])
merged_s2 = group_plants(plants_s2, method="Standard")
n_s2 = len(merged_s2)

print(f"Case A (Sector1=NaN): total capacity = {cap_nan} MW (expected 300.0 MW), rows={len(merged_nan)}")
print(f"Case B (distinct Sector2): merged rows = {n_s2} (expected 2)")

if abs(cap_nan - 300.0) > 1e-9 or n_s2 != 2:
    print("FAIL: group_plants dropped NaN-Sector1 plants and/or merged distinct Sector2 plants")
    sys.exit(1)
print("PASS: group_plants preserves NaN-Sector1 capacity and separates distinct Sector2 zones")
