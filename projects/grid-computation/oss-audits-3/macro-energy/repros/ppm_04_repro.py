#!/usr/bin/env python3
"""Reproducer for ppm_04: to_pypsa_network understates StorageUnit.max_hours when Duration has NaN."""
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
from powerplantmatching.export import to_pypsa_network


class _DummyNetwork:
    def __init__(self):
        self.buses = pd.DataFrame({"x": [10.0], "y": [50.0]}, index=["b1"])
        self.imported = {}

    def import_components_from_dataframe(self, df, component):
        self.imported[component] = df


df = pd.DataFrame(
    {
        "Name": ["S1", "S2", "S3", "S4"],
        "Set": ["Store", "Store", "Store", "Store"],
        "Fueltype": ["Hydro", "Hydro", "Battery", "Battery"],
        "Capacity": [100.0, 100.0, 50.0, 50.0],
        "Duration": [10.0, np.nan, np.nan, np.nan],
        "lon": [10.0, 10.0, 10.0, 10.0],
        "lat": [50.0, 50.0, 50.0, 50.0],
    }
)
net = _DummyNetwork()
to_pypsa_network(df, net)
su = net.imported["StorageUnit"]
mh_hydro = su.loc["b1 hydro", "max_hours"]
mh_batt = su.loc["b1 battery", "max_hours"]
print(f"Hydro max_hours={mh_hydro} (expected 10.0), Battery max_hours={mh_batt} (expected NaN)")
if not np.isclose(mh_hydro, 10.0) or not np.isnan(mh_batt):
    print("FAIL: NaN Duration included in capacity denominator (50% energy loss on hydro, 0.0h on battery)")
    sys.exit(1)
print("PASS")
