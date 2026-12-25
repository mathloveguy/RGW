"""ACCF-02: solar radiation with other time steps than the pressure-level data becomes 0 (night) silently.

Needs: climaccf. Exit 1 = defect present, 0 = fixed.
"""
import contextlib
import io
import sys

import numpy as np
import xarray as xr
from climaccf.weather_store import WeatherStore

lat, lon, lev = np.arange(40.0, 45.1, 0.5), np.arange(0.0, 5.1, 0.5), np.array([200.0, 250.0, 300.0])
t_pl = np.array(["2018-06-01T09", "2018-06-01T12", "2018-06-01T15"], dtype="datetime64[ns]")
t_hourly = np.arange("2018-06-01T09", "2018-06-01T16", dtype="datetime64[h]").astype("datetime64[ns]")

pl_shape = (t_pl.size, lev.size, lat.size, lon.size)
pl = xr.Dataset(
    {"t": (("time", "level", "latitude", "longitude"), np.full(pl_shape, 220.0), {"units": "K"}),
     "r": (("time", "level", "latitude", "longitude"), np.full(pl_shape, 110.0), {"units": "%"})},
    {"time": t_pl, "level": lev, "latitude": lat, "longitude": lon},
)


def day_share(times):
    shape = (times.size, lat.size, lon.size)
    dims = ("time", "latitude", "longitude")
    # full daylight, OLR 240 W/m2, hourly accumulation
    sur = xr.Dataset({"ssrd": (dims, np.full(shape, 2.0e6)), "ttr": (dims, np.full(shape, -240.0 * 3600))},
                     {"time": times, "latitude": lat, "longitude": lon})
    with contextlib.redirect_stdout(io.StringIO()):
        ds = WeatherStore(pl, sur, ll_resolution=0.5, forecast_step=1).get_xarray()
    return float((ds["ssrd"] > 1.0).mean()), float(ds["olr"].mean())


same, hourly = day_share(t_pl), day_share(t_hourly)
print(f"surface times = pressure-level times: daytime share {same[0]:.0%}, OLR {same[1]:.0f} W/m2")
print(f"hourly surface, 3-hourly levels:      daytime share {hourly[0]:.0%}, OLR {hourly[1]:.0f} W/m2 (expected 100 %)")

# night- and day-time contrail aCCF (V1.0) for this cell, K/km
night = 0.0151e-10 * (0.0073 * 10 ** (0.0107 * 220.0) - 1.03)
day = 0.0151e-10 * (-1.7 + 0.0088 * 240.0)
print(f"contrail aCCF of the cell: day {day:.2e}, night {night:.2e} K/km (x{night / day:.1f})")
sys.exit(1 if hourly[0] < 1 else 0)
