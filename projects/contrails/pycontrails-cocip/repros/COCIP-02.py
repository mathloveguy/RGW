"""COCIP-02: with contrail-contrail overlap, `ef` is inconsistent with `rf_net`, and RF scaling is lost.

Standalone: synthetic weather, no downloads. Needs an installed pycontrails (pinned commit in
../FINDINGS.md). Exit 1 while the defect is present, 0 after ../patches/COCIP-02.patch.
"""

import sys
import warnings

import numpy as np
import pandas as pd
import xarray as xr

warnings.filterwarnings("ignore")
from pycontrails import Fleet, Flight, GeoVectorDataset, MetDataset
from pycontrails.physics import thermo
from pycontrails.models.cocip import Cocip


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


def run(overlap, n=6, day=False, **kw):
    """n flights on nearly the same track, 300 m apart in height and 60 s apart in time."""
    met, rad = make(sdr=900.0 if day else 0.0)
    fl = Fleet.from_seq(
        [
            flight(
                alt=10068.0 + 300 * (i % 3),
                lat=45.0 + 0.02 * i,
                dt=60 * i,
                fid=str(i),
                t0="2022-01-01T09:00" if day else "2022-01-01T00:10",
            )
            for i in range(n)
        ]
    )
    c = Cocip(met, rad, contrail_contrail_overlapping=overlap, **P, **kw)
    c.eval(fl)
    return c.contrail


def ef_from_rf(ct):
    """Reported EF and EF recomputed from the reported rf_net, width, length for steps after the first."""
    ct = ct.sort_values(["flight_id", "waypoint", "time"])
    g = ct.groupby(["flight_id", "waypoint"])
    fl0, dt = g["rf_net"].shift() * g["width"].shift(), g["time"].diff().dt.total_seconds()
    ef = 0.5 * (fl0 + ct["rf_net"] * ct["width"]) * ct["segment_length"] * dt
    ok = ef.notna() & (ct["ef"] != 0)
    return ct["ef"][ok].sum(), ef[ok].sum()


bad = False
for day in (False, True):
    off, on = run(False, day=day), run(True, day=day)
    a0, b0 = ef_from_rf(off)
    a, b = ef_from_rf(on)
    print(f"day={day}: no overlap EF {a0:.4g} (from rf_net {b0:.4g}); overlap EF {a:.4g}, from reported rf_net {b:.4g}")
    print(f"   overlap effect on EF: reported {100 * (a / a0 - 1):+.2f}%, implied by rf_net {100 * (b / b0 - 1):+.2f}%")
    bad |= abs(b0 / a0 - 1) > 1e-6 or abs(a / b - 1) > 1e-6
x, y = run(True), run(True, rf_lw_enhancement_factor=1.5)
r = y["rf_lw"].sum() / x["rf_lw"].sum()
print(f"rf_lw_enhancement_factor=1.5 with overlap multiplies rf_lw by {r:.3f} (1.5 expected)")
bad |= abs(r - 1.5) > 1e-6
sys.exit(int(bad))
