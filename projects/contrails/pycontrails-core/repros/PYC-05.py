"""PYC-05: HumidityScalingByLevel applies its pressure factor along time on gridded data.

Compares the gridded result with the pointwise (Flight-style) result at the same coordinates.
Exit 1 if the gridded call fails or disagrees.
"""

import sys

import numpy as np
import xarray as xr

from pycontrails import GeoVectorDataset, MetDataset
from pycontrails.models.humidity_scaling import HumidityScalingByLevel

levels = np.array([200.0, 250.0, 300.0])
bad = False
for n_time in (1, 2, 3):
    shape = (4, 4, levels.size, n_time)
    dims = ("longitude", "latitude", "level", "time")
    ds = xr.Dataset(
        {
            "air_temperature": (dims, np.full(shape, 220.0)),
            "specific_humidity": (dims, np.full(shape, 5e-5)),
        },
        coords={
            "longitude": np.arange(4.0),
            "latitude": np.arange(4.0),
            "level": levels,
            "time": np.datetime64("2024-01-01", "ns") + np.arange(n_time) * np.timedelta64(1, "h"),
        },
    )
    met = MetDataset(ds)

    vector = GeoVectorDataset(
        longitude=np.zeros(3),
        latitude=np.zeros(3),
        level=levels,
        time=np.full(3, np.datetime64("2024-01-01", "ns")),
    )
    vector["air_temperature"] = np.full(3, 220.0)
    vector["specific_humidity"] = np.full(3, 5e-5)
    expected = HumidityScalingByLevel().eval(vector)["specific_humidity"]

    try:
        out = HumidityScalingByLevel().eval(met)
        q = out.data["specific_humidity"].transpose(*dims).values[0, 0, :, 0]
    except ValueError as exc:
        print(f"{n_time} time step(s): ValueError: {str(exc)[:90]}")
        bad = True
        continue
    ok = np.allclose(q, expected, rtol=1e-6)
    ratio = np.round(q / expected, 3)
    print(f"{n_time} time step(s): gridded / pointwise q at {levels} hPa = {ratio}")
    bad |= not ok

if bad:
    print("DEFECT PRESENT")
    sys.exit(1)
print("OK")
