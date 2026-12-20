#!/usr/bin/env python3
"""Reproducer for ppm_03: gross_to_net_factors crashes on DataFrame reference and ignores aggfunc."""
import sys, types


class _AnyMod(types.ModuleType):
    __path__ = []

    def __getattr__(self, k):
        if k.startswith("__"):
            raise AttributeError(k)
        return type(k, (), {})


for _m in [
    "entsoe", "entsoe.entsoe", "matplotlib", "matplotlib.pyplot",
    "matplotlib.lines", "matplotlib.patches", "matplotlib.cm",
    "matplotlib.colors", "matplotlib.legend_handler", "matplotlib.gridspec",
    "matplotlib.axes", "matplotlib.ticker", "cycler", "seaborn",
    "plotly", "plotly.express", "plotly.graph_objects",
]:
    sys.modules.setdefault(_m, _AnyMod(_m))
sys.modules["matplotlib"].rcParams = {}
sys.modules["cycler"].cycler = lambda **k: None

from unittest.mock import patch
import numpy as np
import pandas as pd
from powerplantmatching.heuristics import gross_to_net_factors

ref = pd.DataFrame(
    {
        "capacity_gross_uba": [100.0, 100.0, 100.0],
        "capacity_net_bnetza": [90.0, 90.0, 30.0],
        "energy_source_level_2": ["Hard Coal", "Hard Coal", "Hard Coal"],
        "energy_source": ["Hard Coal", "Hard Coal", "Hard Coal"],
        "technology": ["Steam Turbine", "Steam Turbine", "Steam Turbine"],
    }
)
key = ("Hard Coal", "Steam Turbine")
try:
    med = gross_to_net_factors(reference=ref, aggfunc="median")
    print(f"Direct DataFrame median: {med.loc[key]:.6f} (expected 0.900000)")
except Exception as exc:
    with patch("powerplantmatching.data.OPSD", return_value={"DE": ref}):
        med_opsd = gross_to_net_factors(reference="opsd", aggfunc="median")
    print(f"FAIL: direct DataFrame raised {type(exc).__name__}: {exc}")
    print(f"FAIL: aggfunc='median' via opsd returned {med_opsd.loc[key]:.6f} (mean=0.7, expected median=0.9)")
    sys.exit(1)

if not np.isclose(med.loc[key], 0.9):
    print(f"FAIL: expected median 0.9, got {med.loc[key]}")
    sys.exit(1)
print("PASS")
