Title: `CocipGrid`: per-point `sedimentation_impact_factor` and `wind_shear_enhancement_exponent` only apply to the first step

(Template: Bug report. Label: bug. DRAFT, not posted.)

**Description**

`_get_uncertainty_params` carries `sedimentation_impact_factor` and `wind_shear_enhancement_exponent` from the source through every evolution step, and `find_initial_persistent_contrails` uses the per-point values. `calc_evolve_one_step` then reads `params[...]` instead, so after formation the per-point values are silently ignored.

These two overrides are not listed in the `CocipGrid.eval` docstring, so this may be unsupported use. In that case removing the partial support, or raising, would be clearer.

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

def ef(src=None, **kw):
    met, rad = weather()
    return float(CocipGrid(met, rad, show_progress=False, **p, **kw).eval(point(**(src or {})))["ef_per_m"][0])

base = ef()
for v in (0.1, 1.0):
    k = dict(sedimentation_impact_factor=v)
    print(k, "on source: %+.2f %%, as model parameter: %+.2f %%" % (100 * (ef(k) / base - 1), 100 * (ef(**k) / base - 1)))
```

Actual (change in `ef_per_m` relative to the default 0.5):

```
{'sedimentation_impact_factor': 0.1} on source: -0.05 %, as model parameter: +12.71 %
{'sedimentation_impact_factor': 1.0} on source: +0.06 %, as model parameter: -13.85 %
```

Expected: the same change whichever way the value is supplied.

**Additional Notes**

**Proposed fix.** In `calc_evolve_one_step`, use `curr_contrail.get(key, params[key])` for these two parameters, as `find_initial_persistent_contrails` does. No test value changes. Related: `effective_vertical_resolution` and `turbulent_vertical_velocity_scale` are also looked up per point in the first step but are not in `_get_uncertainty_params`.

No existing report found in the changelog, git history or by web search; the issue tracker could not be queried directly.

**AI assistance.** This analysis, the reproducer and the proposed patch were produced with AI assistance (Claude). A second, separate AI session re-ran everything from a fresh clone and tried to refute it. No human domain expert has reviewed it yet.
