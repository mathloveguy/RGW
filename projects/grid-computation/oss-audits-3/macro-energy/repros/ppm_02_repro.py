#!/usr/bin/env python3
"""Reproducer for ppm_02: aggregate_VRE_by_commissioning_year(agg_geo_by='wm') crashes on pandas >= 1.0."""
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
from powerplantmatching.heuristics import aggregate_VRE_by_commissioning_year

df = pd.DataFrame(
    {
        "Country": ["DE", "DE", "DE"],
        "DateIn": [2020.0, 2020.0, 2020.0],
        "DateRetrofit": [2020.0, 2020.0, 2020.0],
        "Fueltype": ["Wind", "Wind", "Wind"],
        "Technology": ["Onshore", "Onshore", "Onshore"],
        "Capacity": [10.0, 30.0, 50.0],
        "lat": [50.0, 54.0, np.nan],
        "lon": [8.0, 12.0, np.nan],
    }
)
try:
    out = aggregate_VRE_by_commissioning_year(df, agg_geo_by="wm")
except Exception as exc:
    print(f"FAIL: {type(exc).__name__}: {exc}")
    sys.exit(1)

lat, lon, cap = out.loc[0, "lat"], out.loc[0, "lon"], out.loc[0, "Capacity"]
print(f"Output: Capacity={cap}, lat={lat}, lon={lon} (expected 90.0, 53.0, 11.0)")
if not (np.isclose(cap, 90.0) and np.isclose(lat, 53.0) and np.isclose(lon, 11.0)):
    print("FAIL: wrong weighted mean coordinates")
    sys.exit(1)
print("PASS")
