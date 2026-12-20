#!/usr/bin/env python3
"""Reproducer for ppm_05: aggregate_units divides weighted Efficiency/Duration sum by total Capacity including NaN rows."""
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
from powerplantmatching.cleaning import aggregate_units

df = pd.DataFrame(
    {
        "Name": ["Plant Alpha", "Plant Alpha"],
        "Fueltype": ["Hydro", "Hydro"],
        "Technology": ["Pumped Storage", "Pumped Storage"],
        "Set": ["Store", "Store"],
        "Country": ["Germany", "Germany"],
        "Capacity": [100.0, 100.0],
        "Efficiency": [0.8, np.nan],
        "Duration": [10.0, np.nan],
        "Volume_Mm3": [np.nan, np.nan],
        "DamHeight_m": [np.nan, np.nan],
        "StorageCapacity_MWh": [np.nan, np.nan],
        "DateIn": [2000.0, 2005.0],
        "DateRetrofit": [np.nan, np.nan],
        "DateMothball": [np.nan, np.nan],
        "DateOut": [np.nan, np.nan],
        "lat": [50.0, 50.0],
        "lon": [8.0, 8.0],
        "EIC": [np.nan, np.nan],
        "projectID": ["p1", "p2"],
    }
)
dups = pd.DataFrame({"one": [0, 1], "two": [1, 0]})
with patch("powerplantmatching.cleaning.duke", return_value=dups):
    agg = aggregate_units(df, dataset_name="TEST", country_wise=False)

eff, dur = agg.loc[0, "Efficiency"], agg.loc[0, "Duration"]
print(f"Efficiency={eff} (expected 0.8), Duration={dur} (expected 10.0)")
if not (np.isclose(eff, 0.8) and np.isclose(dur, 10.0)):
    print("FAIL: NaN unit diluted capacity-weighted Efficiency/Duration by 50%")
    sys.exit(1)
print("PASS")
