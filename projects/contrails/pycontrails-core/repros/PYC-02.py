"""PYC-02: GFS top-of-atmosphere radiation is a 6-hour-bucket average but is used as instantaneous.

Builds GFS-like files in memory: reflected shortwave with a daily cycle, averaged from the last
bucket reset exactly as the NOAA index files describe it (0-1, 0-2, ..., 0-6, 6-7, ... "hour ave").
Runs them through the released GFS processing and the CoCiP radiation step, then interpolates at a
valid time as CoCiP does. Exit 1 if the result is not close to the true instantaneous flux.
"""

import sys
import tempfile
from datetime import datetime

import numpy as np
import xarray as xr

from pycontrails import DiskCacheStore
from pycontrails.datalib.gfs import GFSForecast
from pycontrails.models.cocip import cocip

cycle = np.datetime64("2026-03-20T00", "ns")
hour = np.timedelta64(3600, "s")
fine = np.arange(0, 24, 1 / 60) + 1 / 120  # hours, 1-minute midpoints


def truth(h: np.ndarray) -> np.ndarray:
    """Reflected shortwave (W/m2), sunrise at 06 UTC and maximum at 12 UTC."""
    return 350.0 * np.clip(np.sin(np.pi * (h - 6.0) / 12.0), 0.0, None)


steps = np.arange(1, 19)
bucket_mean = []
for s in steps:
    start = 6 * ((s - 1) // 6)
    bucket_mean.append(truth(fine[(fine > start) & (fine < s)]).mean())

data = np.array(bucket_mean, dtype="float32").reshape(1, -1, 1, 1) * np.ones((1, 1, 2, 2), "f4")
ds = xr.Dataset(
    {"suswrf": (("level", "time", "latitude", "longitude"), data)},
    coords={
        "level": [-1],
        "time": cycle + steps * hour,
        "latitude": [0.0, 1.0],
        "longitude": [0.0, 1.0],
    },
)

with tempfile.TemporaryDirectory() as tmp:
    gfs = GFSForecast(
        time=(datetime(2026, 3, 20, 1), datetime(2026, 3, 20, 18)),
        variables=["toa_upward_shortwave_flux"],
        forecast_time=datetime(2026, 3, 20, 0),
        cachestore=DiskCacheStore(tmp),
    )
    rad = cocip._process_rad(gfs._process_dataset(ds))

da = rad.data["toa_upward_shortwave_flux"].isel(longitude=0, latitude=0, level=0).load()
errors = []
print("UTC   used by CoCiP   true instantaneous   (W/m2)")
for h in range(7, 18):
    used = da.interp(time=cycle + h * hour).item()
    true = truth(np.array(h)).item()
    errors.append(abs(used - true))
    print(f"{h:02d}    {used:13.1f}   {true:18.1f}")

print(f"largest error {max(errors):.1f} W/m2, mean {np.mean(errors):.1f} W/m2")
if max(errors) > 10.0:
    print("DEFECT PRESENT: bucket averages are used as instantaneous fluxes")
    sys.exit(1)
print("OK")
