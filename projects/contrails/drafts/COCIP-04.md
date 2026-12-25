Title: `CocipGrid` still uses the old 1e12 lean-burn threshold with `vpm_activation`

(Template: Bug report. Label: bug. DRAFT, not posted.)

**Description**

v0.66.0 lowered the `nvpm_ei_n` threshold that separates lean-burn from rich-burn vPM properties from 1e12 to 1e11 in `Cocip`. The same threshold in `cocipgrid.cocip_grid.find_initial_persistent_contrails` is still `1.0e12`, so the two models disagree for `nvpm_ei_n` between 1e11 and 1e12.

**Details**

- Version: 0.67.1.dev20 (commit 33e42429); also present in the 0.67.0 release
- Module: models.cocipgrid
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

from pycontrails.models.cocip import CocipParams

rich = CocipParams().particles_rich_burn
for ei in (5e10, 5e11, 2e12):
    ef = []
    for kw in ({}, dict(particles_lean_burn=rich)):
        met, rad = weather()
        out = CocipGrid(met, rad, vpm_activation=True, show_progress=False, **p, **kw).eval(point(nvpm_ei_n=ei))
        ef.append(float(out["ef_per_m"][0]))
    print("nvpm_ei_n %.0e: EF / EF with rich-burn particles = %.3f" % (ei, ef[0] / ef[1]))
```

Actual:

```
nvpm_ei_n 5e+10: EF / EF with rich-burn particles = 1.626
nvpm_ei_n 5e+11: EF / EF with rich-burn particles = 1.627
nvpm_ei_n 2e+12: EF / EF with rich-burn particles = 1.000
```

Expected: 1.000 at 5e11, as in `Cocip`.

**Additional Notes**

**How much it matters.** Very little. `vpm_activation` is off by default, and by the 0.66.0 changelog the lowest conventional rich-burn values are around 1e12 at idle and descent. This is a consistency fix.

**Proposed fix.** Change the constant in `cocip_grid.py` to `1.0e11`, or share one constant between the two models. No test value changes.

No existing report found in the changelog, git history or by web search; the issue tracker could not be queried directly.

**AI assistance.** This analysis, the reproducer and the proposed patch were produced with AI assistance (Claude). A second, separate AI session re-ran everything from a fresh clone and tried to refute it. No human domain expert has reviewed it yet.
