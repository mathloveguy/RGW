"""ACCF-01: relative humidity in % is taken as a fraction when no grid cell exceeds 100 %.

Needs: climaccf (dlr-pa/climaccf). Exit 1 = defect present, 0 = fixed.
"""
import contextlib
import io
import sys

import numpy as np
import xarray as xr
from climaccf.contrail import get_pcfa
from climaccf.weather_store import WeatherStore

lat, lon, lev = np.arange(40.0, 45.1, 0.5), np.arange(0.0, 5.1, 0.5), np.array([200.0, 250.0, 300.0])
shape = (1, lev.size, lat.size, lon.size)


def share_persistent(rh_percent):
    """Share of cells flagged as persistent-contrail area for a uniform field plus one marker cell."""
    r = np.full(shape, 30.0)  # dry air, 30 %
    r[0, 1, 5, 5] = rh_percent
    dims = ("time", "level", "latitude", "longitude")
    ds = xr.Dataset(
        {"t": (dims, np.full(shape, 220.0), {"units": "K"}), "r": (dims, r, {"units": "%"})},
        {"time": [np.datetime64("2018-06-01T12")], "level": lev, "latitude": lat, "longitude": lon},
    )
    with contextlib.redirect_stdout(io.StringIO()):
        ws = WeatherStore(ds, None, ll_resolution=0.5, forecast_step=None)
        cfg = {"PCFA": "PCFA-ISSR", "PCFA-ISSR": {"rhi_threshold": 0.9, "temp_threshold": 235}, "sep_ri_rw": False}
        pcfa = get_pcfa(ws.get_xarray(), False, cfg)[2]
    return float(pcfa.mean())


wet, dry = share_persistent(101.0), share_persistent(80.0)
print(f"max RH 101 %: {wet:.1%} of cells persistent (expected {1 / np.prod(shape):.1%})")
print(f"max RH  80 %: {dry:.1%} of cells persistent (expected 0 %)")
sys.exit(1 if dry > 0 else 0)
