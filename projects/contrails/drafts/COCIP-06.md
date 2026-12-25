Title: `time_slice_statistics`: `n_contrail_waypoints_at_night` counts waypoints at `t_end`, not at night

(Template: Bug report. Label: bug. DRAFT, not posted.)

**Description**

In `cocip.output_formats.time_slice_statistics`, `n_contrail_waypoints_at_night` filters by `is_at_t_end` instead of `is_night_time`. It always equals `n_waypoints_with_persistent_contrails_at_t_end` and disagrees with the neighbouring `pct_contrail_waypoints_at_night`.

**Details**

- Version: 0.67.1.dev20 (commit 33e42429); also present in the 0.67.0 release
- Module: models.cocip.output_formats
- OS: Linux x86-64, Python 3.13.18
- Reporter: (to be filled in by the person who posts this)

**Steps to Reproduce**

1. Install pycontrails at the commit above.
2. Run this script (synthetic weather, no downloads):

```python
import warnings
import numpy as np, pandas as pd, xarray as xr
from pycontrails import Fleet, Flight, GeoVectorDataset, MetDataset
from pycontrails.models.cocip import Cocip
from pycontrails.models.cocipgrid import CocipGrid
from pycontrails.physics import thermo

warnings.filterwarnings("ignore")
attrs = dict(provider="ECMWF", dataset="ERA5", product="reanalysis")

def weather(sdr=0.0, cirrus=0.0):
    """Horizontally uniform, ice-supersaturated synthetic weather held in memory."""
    lev = np.array([100, 125, 150, 175, 200, 225, 250, 300, 350, 400.0])
    z = (1 - (lev / 1013.25) ** 0.190263) * 44330.8
    T = np.maximum(288.15 - 0.0065 * z, 216.0)
    prof = dict(
        air_temperature=T, specific_humidity=1.2 * thermo.q_sat_ice(T, lev * 100),
        eastward_wind=10 + 0.005 * (z - 10000), northward_wind=0 * z,
        lagrangian_tendency_of_air_pressure=0 * z,
        specific_cloud_ice_water_content=np.where(lev == 150, cirrus, 0.0), geopotential=9.80665 * z)
    lon, lat = np.arange(-60, 1, 2.0), np.arange(0, 61, 2.0)
    t = pd.date_range("2022-01-01", periods=16, freq="1h")
    dims, shape = ("longitude", "latitude", "level", "time"), (lon.size, lat.size, lev.size, t.size)
    co = dict(longitude=lon, latitude=lat, time=t)
    met = xr.Dataset({k: (dims, np.broadcast_to(v[:, None], shape).copy()) for k, v in prof.items()}, dict(level=lev, **co))
    rad = xr.Dataset(
        {k: (dims, np.full((lon.size, lat.size, 1, t.size), 3600 * v), {"units": "J m**-2"})
         for k, v in dict(top_net_solar_radiation=0.7 * sdr, top_net_thermal_radiation=-230.0).items()},
        dict(level=[-1.0], **co))
    return MetDataset(met, attrs=attrs), MetDataset(rad, attrs=attrs)

perf = dict(true_airspeed=230.0, engine_efficiency=0.33, fuel_flow=0.7, aircraft_mass=65000.0)
ac = dict(wingspan=35.8, aircraft_type="A320", n_engine=2)

def flight(start="2022-01-01T00:10", lat=45.0, alt=10668.0, fid="a"):
    df = pd.DataFrame(dict(longitude=np.linspace(-40, -30, 41), latitude=lat, altitude=alt,
                           time=pd.date_range(start, periods=41, freq="75s"), nvpm_ei_n=1e15, **perf))
    return Flight(df, flight_id=fid, **ac)

def point(nvpm_ei_n=1e15, **extra):
    v = GeoVectorDataset(longitude=[-40.0], latitude=[45.0], level=[240.0], time=[np.datetime64("2022-01-01")], attrs=ac)
    for k, x in dict(perf, nvpm_ei_n=nvpm_ei_n, **extra).items():
        v[k] = np.array([x])
    return v

p = dict(humidity_scaling=None, max_age=np.timedelta64(6, "h"), dt_integration=np.timedelta64(10, "m"))

from pycontrails.models.cocip.output_formats import time_slice_statistics

met, rad = weather(sdr=900.0)
cocip = Cocip(met, rad, process_emissions=False, verbose_outputs=True, **p)
fl = cocip.eval(flight(start="2022-01-01T09:00"))
t0, t1 = np.datetime64("2022-01-01T10:00"), np.datetime64("2022-01-01T14:00")
s = time_slice_statistics(t0, t1, GeoVectorDataset(fl.dataframe), GeoVectorDataset(cocip.contrail), humidity_scaling=None)
c = cocip.contrail.query("@t0 < time <= @t1")
print("reported", s["n_contrail_waypoints_at_night"], "at t_end", s["n_waypoints_with_persistent_contrails_at_t_end"],
      "actually at night", (c["sdr"] < 0.1).sum(), "pct %.1f" % s["pct_contrail_waypoints_at_night"], "of", len(c))
```

Actual:

```
reported 41 at t_end 41 actually at night 21 pct 2.1 of 984
```

Expected: the reported count equals the number at night (`sdr < 0.1`).

**Additional Notes**

**Proposed fix.** `len(contrails.filter(is_night_time))`. Only this diagnostic changes; no test value changes.

**Same function, seen while checking.** `contrails["pressure"] = units.m_to_pl(...)` is in hPa but is passed to `thermo.rho_d`, which expects Pa. `rho_air` and `plume_mass_per_m` are then 100 times too small, and so is `mean_contrail_ice_water_path`. Multiplying the pressure by 100 fixes it. No forcing output uses these values.

No existing report found in the changelog, git history or by web search; the issue tracker could not be queried directly.

**AI assistance.** This analysis, the reproducer and the proposed patch were produced with AI assistance (Claude). A second, separate AI session re-ran everything from a fresh clone and tried to refute it. No human domain expert has reviewed it yet.
