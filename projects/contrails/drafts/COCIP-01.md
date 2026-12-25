Title: `tau_cirrus` misses cirrus above `met_level_buffer` when `met` is not dask-backed

(Template: Bug report. Label: bug. DRAFT, not posted.)

**Description**

`tau_cirrus` is the optical depth of cirrus *above* the contrail (τc in Schumann 2012, section 2), computed as a cumulative sum from the top of the `met` domain. With `compute_tau_cirrus_in_model_init="auto"` (default) and `met` that is not dask-backed, `Cocip` and `CocipGrid` first downselect levels to the source ± `met_level_buffer` (40 hPa) and only then compute the sum. Cirrus above the slab is dropped, so the same weather gives different results depending on how it was opened.

Dask-backed `met` (`open_metdataset()` from the datalibs, `xr.open_mfdataset`, `xr.open_zarr` with default chunks) is **not** affected. Affected: `met.data.load()`, `xr.open_dataset(...)` without `chunks`, `xr.open_zarr(..., chunks=None)`, if the data has levels above the slab.

**Details**

- Version: 0.67.1.dev20 (commit 33e42429); also present in the 0.67.0 release
- Module: models.cocip, models.cocipgrid, models.tau_cirrus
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

for init in ("auto", True):
    met, rad = weather(cirrus=5e-5)  # cirrus at 150 hPa, flight near 238 hPa
    cocip = Cocip(met, rad, process_emissions=False, compute_tau_cirrus_in_model_init=init, **p)
    fl = cocip.eval(flight())
    print(init, "mean tau_cirrus %.3f" % cocip.contrail["tau_cirrus"].mean(), "EF %.3e J" % np.nansum(fl["ef"]))
```

Actual:

```
auto mean tau_cirrus 0.000 EF 1.182e+15 J
True mean tau_cirrus 0.580 EF 1.125e+15 J
```

Expected: the same `tau_cirrus` and EF in both rows.

**Additional Notes**

**How much it matters.** Little in most conditions; the case above is deliberately thick cirrus. With `CocipGrid` on ERA5 pressure levels (two dates, 1° source grid, FL310–FL410 run one level at a time), the default changed total net EF by +0.06 % to +0.3 %, by +0.2 % to +1.0 % within 20°S–20°N, and by about 0.02 % or less at 30–60°N in January. Single levels in the tropics reached +0.8 % to +3.4 % (FL390). This is a small sample, not a fleet estimate.

**Workaround.** `compute_tau_cirrus_in_model_init=True` (already used in `tests/benchmark/run_benchmark.py`).

**Proposed fix.** Downselect longitude, latitude and time first, compute `tau_cirrus` on all available levels, then downselect levels. This keeps most of the memory saving of v0.47.1 (which moved the computation after downselection). With this patch both rows agree and the existing unit tests pass unchanged. A cheaper alternative is to document the caveat next to `compute_tau_cirrus_in_model_init`. I can open a PR for either.

I looked for an existing report in the changelog, the git history and by web search and found none, but could not query the issue tracker directly.

**AI assistance.** This analysis, the reproducer and the proposed patch were produced with AI assistance (Claude). A second, separate AI session re-ran everything from a fresh clone and tried to refute it. No human domain expert has reviewed it yet.
