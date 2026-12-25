Title: `contrail_contrail_overlapping`: `ef` includes only about half of the overlap effect, and `rf_*_enhancement_factor` is dropped

(Template: Bug report. Label: bug. DRAFT, not posted.)

**Description**

With the experimental `contrail_contrail_overlapping=True`:

1. `calc_timestep_contrail_evolution` computes `ef` from `rf_net` at both ends of the step, *before* `_contrail_contrail_overlapping` replaces `rf_net`. The start of each step uses overlap-corrected forcing and the end uses uncorrected forcing, so the reported `ef` is not consistent with the reported `rf_net`.
2. The replacement RF is computed without `rf_sw_enhancement_factor` and `rf_lw_enhancement_factor`, so these parameters have no effect on evolved contrails.

**Details**

- Version: 0.67.1.dev20 (commit 33e42429); also present in the 0.67.0 release
- Module: models.cocip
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

def run(**kw):
    met, rad = weather()
    fleet = Fleet.from_seq([flight(lat=45 + 0.02 * i, alt=10068 + 300 * (i % 3), fid=str(i)) for i in range(6)])
    cocip = Cocip(met, rad, process_emissions=False, **p, **kw)
    cocip.eval(fleet)
    return cocip.contrail.sort_values(["flight_id", "waypoint", "time"])

def ef_from_rf(c):
    """Recompute EF from the reported rf_net, width and segment_length."""
    g = c.groupby(["flight_id", "waypoint"])
    ef = 0.5 * (g["rf_net"].shift() * g["width"].shift() + c["rf_net"] * c["width"])
    ef *= c["segment_length"] * g["time"].diff().dt.total_seconds()
    ok = ef.notna() & (c["ef"] != 0)
    return c["ef"][ok].sum(), ef[ok].sum()

(a0, b0), (a1, b1) = ef_from_rf(run()), ef_from_rf(run(contrail_contrail_overlapping=True))
print("overlap effect on EF: reported %.2f %%, from rf_net %.2f %%" % (100 * (a1 / a0 - 1), 100 * (b1 / b0 - 1)))
x = run(contrail_contrail_overlapping=True)["rf_lw"].sum()
y = run(contrail_contrail_overlapping=True, rf_lw_enhancement_factor=1.5)["rf_lw"].sum()
print("rf_lw ratio with rf_lw_enhancement_factor=1.5: %.3f" % (y / x))
```

Actual:

```
overlap effect on EF: reported -1.51 %, from rf_net -3.01 %
rf_lw ratio with rf_lw_enhancement_factor=1.5: 1.000
```

Expected: the two percentages agree (they do without overlap), and the ratio is 1.5.

**Additional Notes**

**Scope.** Only runs with `contrail_contrail_overlapping=True`. The overlap result in Teoh et al. (2024) should not be affected: its supplement (S4.3) describes post-processing waypoint outputs into net RF, not using `ef`.

**Proposed fix.** Multiply the overlap RF by the enhancement factors, and after replacing `rf_net`, correct `ef` (and `atr20`, `global_yearly_mean_rf`) for the change in `rf_net` at the end of the step. This changes one pinned value: `test_cocip_contrail_contrail_overlapping[True]` goes from 621500.1e8 to 621498.1e8 J (no overlap: 621502.1e8 J, so the overlap effect doubles from 2.0e8 to 4.0e8 J). The RF of a contrail at formation still has no overlap correction.

If `ef` was left uncorrected on purpose, a sentence in the parameter docs would resolve this. No existing report found in the changelog, git history or by web search; the issue tracker could not be queried directly.

**AI assistance.** This analysis, the reproducer and the proposed patch were produced with AI assistance (Claude). A second, separate AI session re-ran everything from a fresh clone and tried to refute it. No human domain expert has reviewed it yet.
