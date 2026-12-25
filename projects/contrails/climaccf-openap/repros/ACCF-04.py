"""ACCF-04: creating pycontrails' ACCF divides the caller's relative humidity by 100 in place, every time.

Needs: pycontrails (climaccf is not needed). Exit 1 = defect present, 0 = fixed.
"""
import sys

import numpy as np
import pandas as pd
import xarray as xr
from pycontrails import MetDataset
from pycontrails.models.accf import ACCF

shape = (3, 3, 2, 2)
units = {
    "air_temperature": (220.0, "K"), "specific_humidity": (8e-5, "kg kg**-1"),
    "potential_vorticity": (1e-6, "K m**2 kg**-1 s**-1"), "geopotential": (1.0e5, "m**2 s**-2"),
    "relative_humidity": (120.0, "%"), "northward_wind": (0.0, "m s**-1"), "eastward_wind": (10.0, "m s**-1"),
}
dims = ("longitude", "latitude", "level", "time")
met = MetDataset(xr.Dataset(
    {k: (dims, np.full(shape, v), {"units": u}) for k, (v, u) in units.items()},
    {"longitude": [0.0, 1.0, 2.0], "latitude": [40.0, 41.0, 42.0], "level": [250.0, 300.0],
     "time": pd.to_datetime(["2018-06-01T00", "2018-06-01T01"])},
))

seen = []
for n in (1, 2):
    model = ACCF(met)
    seen.append(float(model.met.data["relative_humidity"].max()))
    rh = met.data["relative_humidity"]
    print(f"after ACCF no. {n}: model uses RH {seen[-1]:g} (expected 1.2); "
          f"caller's met holds {float(rh.max()):g} {rh.attrs['units']} (expected 120 %)")
print("persistent-contrail threshold is RH >= 0.9: model 2 finds no contrails" if seen[1] < 0.9 else "both models agree")
sys.exit(0 if np.allclose(seen, 1.2) and np.isclose(float(met.data["relative_humidity"].max()), 120.0) else 1)
