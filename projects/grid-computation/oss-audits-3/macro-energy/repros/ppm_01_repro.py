#!/usr/bin/env python3
"""Reproducer for ppm_01: fill_missing_duration overwrites non-NaN durations."""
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

import numpy as np
import pandas as pd
from powerplantmatching.heuristics import fill_missing_duration

df = pd.DataFrame(
    {
        "Name": ["A", "B", "C"],
        "Set": ["Store", "Store", "Store"],
        "Fueltype": ["Hydro", "Hydro", "Hydro"],
        "Duration": [2.0, 10.0, np.nan],
        "Capacity": [100.0, 100.0, 100.0],
    }
)
out = fill_missing_duration(df)
print("Input durations: ", df["Duration"].tolist())
print("Output durations:", out["Duration"].tolist())
print("Expected:         [2.0, 10.0, 6.0]")
if out["Duration"].tolist() != [2.0, 10.0, 6.0] or not np.isnan(df.loc[2, "Duration"]):
    print("FAIL: non-NaN Duration values overwritten (or caller df mutated)")
    sys.exit(1)
print("PASS")
