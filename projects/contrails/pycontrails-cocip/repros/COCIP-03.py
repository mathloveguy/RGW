"""COCIP-03: DryAdvection uses the wind shear along the plume instead of across it.

Standalone: synthetic weather, no downloads. Needs an installed pycontrails (pinned commit in
../FINDINGS.md). Exit 1 while the defect is present, 0 after ../patches/COCIP-03.patch.
"""

import sys
import warnings

import numpy as np
import pandas as pd
import xarray as xr

warnings.filterwarnings("ignore")
from pycontrails import Flight, GeoVectorDataset, MetDataset
from pycontrails.physics import thermo


def make(rhi=1.2, ci=None, sdr=0.0, du=5.0, dv=0.0, lat0=30):
    """Uniform ERA5-like met/rad: RHi `rhi`, cloud ice `ci` {hPa: kg/kg}, wind shear du, dv in m/s per km."""
    lon, lat = np.arange(-60.0, 1.0, 2.0), np.arange(lat0, 60.1, 2.0)
    lev = np.array([100, 125, 150, 175, 200, 225, 250, 300, 350, 400], float)
    t = pd.date_range("2022-01-01T00", periods=16, freq="1h")
    shape = (lon.size, lat.size, lev.size, t.size)
    z = (1 - (lev / 1013.25) ** 0.190263) * 44330.8
    T = np.maximum(288.15 - 0.0065 * z, 216.0)
    ciwc = np.array([(ci or {}).get(int(p), 0.0) for p in lev])
    x = (z - 10000) / 1000
    prof = {
        "air_temperature": T,
        "specific_humidity": rhi * thermo.q_sat_ice(T, lev * 100.0),
        "eastward_wind": 10 + du * x,
        "northward_wind": dv * x,
        "lagrangian_tendency_of_air_pressure": 0 * z,
        "specific_cloud_ice_water_content": ciwc,
        "geopotential": z * 9.80665,
    }
    dim, attrs = (
        ("longitude", "latitude", "level", "time"),
        dict(provider="ECMWF", dataset="ERA5", product="reanalysis"),
    )
    co = dict(longitude=lon, latitude=lat, level=lev, time=t)
    met = MetDataset(
        xr.Dataset({k: (dim, np.broadcast_to(v[None, None, :, None], shape).copy()) for k, v in prof.items()}, co),
        attrs=attrs,
    )
    flux = {"top_net_solar_radiation": 0.7 * sdr, "top_net_thermal_radiation": -230.0}
    rad = MetDataset(
        xr.Dataset(
            {
                k: (dim, np.full((lon.size, lat.size, 1, t.size), v * 3600.0), {"units": "J m**-2"})
                for k, v in flux.items()
            },
            {**co, "level": [-1.0]},
        ),
        attrs=attrs,
    )
    return met, rad


def flight(alt=10668.0, lat=45.0, t0="2022-01-01T01:00", fid="a", n=41, ei=1e15, lon0=-40.0, dt=0):
    df = pd.DataFrame(
        dict(
            longitude=np.linspace(lon0, lon0 + 10, n),
            latitude=lat,
            altitude=alt,
            time=pd.date_range(t0, periods=n, freq="75s") + pd.Timedelta(dt, "s"),
            true_airspeed=230.0,
            engine_efficiency=0.33,
            fuel_flow=0.7,
            aircraft_mass=65000.0,
            nvpm_ei_n=ei,
        )
    )
    return Flight(df, flight_id=fid, wingspan=35.8, aircraft_type="A320", n_engine=2)


P = dict(
    process_emissions=False,
    humidity_scaling=None,
    max_age=np.timedelta64(6, "h"),
    dt_integration=np.timedelta64(10, "m"),
)


def grid_source(mds, ei=1e15):
    v = mds.to_vector()
    v = GeoVectorDataset(v.dataframe[["longitude", "latitude", "level", "time"]])
    for k, x in dict(
        nvpm_ei_n=ei, true_airspeed=230.0, engine_efficiency=0.33, fuel_flow=0.7, aircraft_mass=65000.0
    ).items():
        v[k] = np.full(v.size, x)
    v.attrs.update(wingspan=35.8, aircraft_type="A320", n_engine=2)
    return v


from pycontrails.models.dry_advection import DryAdvection


def run(az, lat, du, dv, hours=6):
    met, _ = make(du=du, dv=dv)
    v = GeoVectorDataset(longitude=[-40.0], latitude=[lat], level=[240.0], time=[np.datetime64("2022-01-01T00")])
    out = (
        DryAdvection(
            met,
            azimuth=az,
            max_age=np.timedelta64(hours, "h"),
            dt_integration=np.timedelta64(5, "m"),
            verbose_outputs=True,
        )
        .eval(v)
        .dataframe
    )
    first = out[out["dsn_dz"].notna()].iloc[0]
    return first["dsn_dz"] / first["ds_dz"], out["width"].iloc[-1], out["depth"].iloc[-1]


bad = False
print("shear normal to plume / total shear; expected = dv*sin(az) - du*cos(az)")
for az, lat, du, dv in (
    (90.0, 45.0, 5.0, 0.0),
    (90.0, 45.0, 0.0, 5.0),
    (0.0, 45.0, 5.0, 0.0),
    (45.0, 45.0, 5.0, 0.0),
    (60.0, 50.0, 5.0, 0.0),
):
    ratio, w, d = run(az, lat, du, dv)
    a = np.radians(az)
    exp = (dv * np.sin(a) - du * np.cos(a)) / np.hypot(du, dv)
    print(
        f"az={az:4.0f} lat={lat:.0f} du/dz={du} dv/dz={dv} m/s/km: model {ratio:+.3f} expected {exp:+.3f} | width after 6 h {w / 1000:.2f} km, depth {d:.0f} m"
    )
    bad |= abs(ratio - exp) > 0.02
sys.exit(int(bad))
