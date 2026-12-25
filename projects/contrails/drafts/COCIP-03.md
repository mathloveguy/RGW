Title: `DryAdvection` computes plume-normal wind shear with sine and cosine swapped

(Template: Bug report. Label: bug. DRAFT, not posted.)

**Description**

In `dry_advection._calc_geometry`, `cos_a, sin_a = geo.azimuth_to_direction(azimuth, latitude)` unpacks in the wrong order: the function returns `(sin_a, cos_a)`. The shear used to widen the plume is therefore close to the shear *along* the axis (up to sign). In addition, `azimuth_to_direction` returns the direction in longitude-latitude degrees (`cos(lat) / tan(az)`), while the shear is in m/s per m, so swapping the names alone is only right at the equator or for azimuths that are multiples of 90°.

**Details**

- Version: 0.67.1.dev20 (commit 33e42429); also present in the 0.67.0 release
- Module: models.dry_advection
- OS: Linux x86-64, Python 3.13.18
- Reporter: (to be filled in by the person who posts this)

**Steps to Reproduce**

1. Install pycontrails at the commit above.
2. Run this script (synthetic weather, no downloads):

```python
import numpy as np, xarray as xr
from pycontrails import GeoVectorDataset, MetDataset
from pycontrails.models.dry_advection import DryAdvection

lev = np.array([150, 200, 250, 300, 350.0])
z = (1 - (lev / 1013.25) ** 0.190263) * 44330.8
co = dict(longitude=np.arange(-60, 1, 5.0), latitude=np.arange(20, 71, 5.0), level=lev,
          time=np.arange("2022-01-01T00", "2022-01-01T09", dtype="datetime64[h]").astype("datetime64[ns]"))
shape = tuple(len(v) for v in co.values())
f = lambda v: (tuple(co), np.broadcast_to(v[:, None], shape).copy())
met = MetDataset(xr.Dataset(dict(
    air_temperature=f(np.maximum(288.15 - 0.0065 * z, 216)), eastward_wind=f(0.005 * (z - 10000)),  # du/dz = 5 m/s per km
    northward_wind=f(0 * z), lagrangian_tendency_of_air_pressure=f(0 * z)), co))
for az in (90.0, 0.0, 60.0):
    src = GeoVectorDataset(longitude=[-40.0], latitude=[45.0], level=[240.0], time=[np.datetime64("2022-01-01")])
    df = DryAdvection(met, azimuth=az, max_age=np.timedelta64(6, "h"), dt_integration=np.timedelta64(5, "m"),
                      verbose_outputs=True).eval(src).dataframe
    r = (df["dsn_dz"] / df["ds_dz"]).dropna().iloc[0]
    print("azimuth %3.0f: normal/total shear %+.3f (expected %+.3f), width after 6 h %.1f km"
          % (az, r, -np.cos(np.radians(az)), df["width"].iloc[-1] / 1000))
```

Actual:

```
azimuth  90: normal/total shear -1.000 (expected -0.000), width after 6 h 32.5 km
azimuth   0: normal/total shear -0.000 (expected -1.000), width after 6 h 4.6 km
azimuth  60: normal/total shear -0.926 (expected -0.500), width after 6 h 30.1 km
```

Expected: an eastward plume (azimuth 90) in purely eastward shear is not widened by shear; a northward plume (azimuth 0) is.

**Additional Notes**

**Cross-checks.** Following two parcels advected by a linear shear gives the "expected" values. So do `geo.segment_angle` plus `wind_shear_normal` (what `Cocip` uses) and `apcemm.utils.normal_wind_shear`.

**Scope.** `DryAdvection` with `azimuth`, `width` and `depth` set, which is the default; plume width, depth-related geometry and anything derived from them. Advected positions and pointwise mode are not affected. `Cocip`, `CocipGrid` and the APCEMM wind shear do not use this line. Present since v0.46.0.

**Proposed fix.**

```python
azimuth_rad = units.degrees_to_radians(azimuth)
sin_a, cos_a = np.cos(azimuth_rad), np.sin(azimuth_rad)  # angle a is counterclockwise from east
```

This changes pinned values in `test_dry_advection`: mean width 1018.5 → 763.6 m for azimuth 0/180, and 763.9 → 1026.3 m for 90/270. The near-exchange is what a sine/cosine swap predicts. The old values are regression pins, not independent results.

No existing report found in the changelog, git history or by web search; the issue tracker could not be queried directly.

**AI assistance.** This analysis, the reproducer and the proposed patch were produced with AI assistance (Claude). A second, separate AI session re-ran everything from a fresh clone and tried to refute it. No human domain expert has reviewed it yet.
