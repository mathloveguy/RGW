"""NEATS-02: weather is opened without closing the longitude circle.

pyNEATS opens its zarr weather with ``MetDataset(ds)``. On a global grid that
ends at 179.75 E, every point between 179.75 E and 180 E is then outside the
data. Contrails that drift into this strip stop there.

Test: one flight crosses 180 degrees, a second identical flight crosses
0 degrees 12 hours later. The made-up weather is the same at every longitude,
and the sun is in the same place relative to both flights, so CoCiP should
give both the same energy forcing.

Exit 1 with the defect, 0 after the patch.
Run: python NEATS-02.py  (in a pyNEATS environment)
"""
from __future__ import annotations

import sys
import tempfile
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

warnings.filterwarnings("ignore")

from pycontrails import Flight  # noqa: E402
from pycontrails.physics import thermo, units  # noqa: E402

import pyneats.steps.weather.weather_store as ws  # noqa: E402
from pyneats.core.neats_default_parameters import DEFAULT_COCIP_KWARGS  # noqa: E402
from pyneats.steps.climate_functions.cocip import Cocip  # noqa: E402

U_WIND = 25.0  # m/s, eastward
RHI = 1.2


def write_weather(folder: Path) -> tuple[str, str]:
    lon = np.arange(-180.0, 180.0, 0.25)
    lat = np.arange(46.0, 56.1, 1.0)
    level = np.array([140.0, 175.0, 200.0, 225.0, 250.0, 275.0, 300.0, 350.0, 400.0])
    time = pd.date_range("2025-07-09T00", "2025-07-11T00", freq="6h")
    dims = ("longitude", "latitude", "level", "time")
    shape = (lon.size, lat.size, level.size, time.size)
    coords = dict(zip(dims, (lon, lat, level, time), strict=True))
    prof = (1, 1, level.size, 1)

    p = level * 100.0
    temp = units.m_to_T_isa(units.pl_to_m(level)) - 4.0
    q = RHI * thermo.q_sat_ice(temp, p)
    q[level < 200] *= 0.3
    q[level > 275] *= 0.3
    fields = {
        "air_temperature": temp,
        "specific_humidity": q,
        "eastward_wind": U_WIND + (250.0 - level) * 0.02,
        "northward_wind": np.zeros_like(level),
        "lagrangian_tendency_of_air_pressure": np.full(level.size, 0.02),
        "specific_cloud_ice_water_content": np.zeros_like(level),
    }
    met = xr.Dataset(
        {k: (dims, np.broadcast_to(v.reshape(prof), shape).copy()) for k, v in fields.items()},
        coords=coords,
    )
    # Reflected and outgoing fluxes that follow the local sun
    from pycontrails.physics import geo

    lo, la, ti = np.meshgrid(lon, lat, time.values, indexing="ij")
    sdr = geo.solar_direct_radiation(lo.ravel(), la.ravel(), ti.ravel(), threshold_cos_sza=0.01)
    net = (0.7 * sdr).reshape(lon.size, lat.size, 1, time.size)
    rcoords = {**coords, "level": [-1.0]}
    rad = xr.Dataset(
        {
            "toa_net_downward_shortwave_flux": (dims, net),
            "toa_outgoing_longwave_flux": (dims, np.full_like(net, 240.0)),
        },
        coords=rcoords,
    )
    a, b = str(folder / "met.zarr"), str(folder / "rad.zarr")
    met.to_zarr(a, consolidated=True)
    rad.to_zarr(b, consolidated=True)
    return a, b


def flight(lon0: float, start: str, fid: str) -> Flight:
    n = 121
    lon = lon0 + np.linspace(-14.0, 14.0, n)
    ff = 1.8  # kg/s, two engines
    data = pd.DataFrame(
        {
            "longitude": (lon + 180.0) % 360.0 - 180.0,
            "latitude": np.full(n, 51.0),
            "altitude": np.full(n, 10600.0),
            "time": pd.date_range(start, periods=n, freq="1min"),
            "true_airspeed": np.full(n, 245.0),
            "fuel_flow": np.full(n, ff),
            "engine_efficiency": np.full(n, 0.33),
            "aircraft_mass": np.full(n, 180e3),
            "thrust": np.full(n, 1e5),
            "nvpm_ei_n": np.full(n, 1e15),
        }
    )
    return Flight(data, flight_id=fid, aircraft_type="A333", wingspan=60.3, n_engine=2)


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        zp = ws.ZarrPaths(*write_weather(Path(tmp)))
        wx = ws.get_weather_from_zarr(zp)
        model = Cocip(met=wx.met(), rad=wx.rad(), **DEFAULT_COCIP_KWARGS)
        res = {}
        # Local solar time is the same: 180 E at 12 UTC = 0 E at 00 UTC next day
        for name, lon0, start in (
            ("crosses 180", 180.0, "2025-07-09T06:00"),
            ("crosses 0", 0.0, "2025-07-09T18:00"),
        ):
            out = model.eval(flight(lon0, start, name))
            age = out["contrail_age"] / np.timedelta64(1, "h")
            res[name] = np.nansum(out["ef"])
            print(
                f"{name:12s} EF = {res[name]: .3e} J, NaN waypoints for specific "
                f"humidity: {int(np.isnan(out['specific_humidity']).sum())}, "
                f"mean contrail age {np.nanmean(age):.2f} h"
            )
        ws.clear_dataset_cache()
    ratio = res["crosses 180"] / res["crosses 0"]
    print(f"ratio = {ratio:.3f} (expected 1.0)")
    ok = abs(ratio - 1) < 0.03
    print("no defect" if ok else "DEFECT: contrails are cut at 179.75 E")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
