<!-- DRAFT, 25 December 2026. Not posted. Target: https://github.com/dlr-pa/climaccf/issues. No duplicate found in the two open issues. -->

# PV computed from winds: north-south derivatives have the wrong sign and dx has no cos(latitude)

When the input has no potential vorticity, `get_pvu_det`/`get_pvu_ens` (`climaccf/calc_altrv_vars.py`) call MetPy with `dy = lat[0] - lat[1]`. `WeatherStore` flips latitudes to ascending order, so `dy` is negative and both du/dy (in the vorticity) and d(theta)/dy (in the tilting term) change sign. `dx` is computed without cos(latitude).

Against ERA5's own PV at 250 hPa: on the shipped sample, RMSE 2.12 PVU and correlation 0.72 now, 0.41 and 0.99 with the fix. On a separate ERA5 field (15 January 2020 12 UTC, 24-72 N, 0.5 degrees), 2.17 and 0.61 now, 0.57 and 0.98 with the fix. The effect on the water-vapour aCCF is a factor of 0.4-1.9 cell by cell (1st-99th percentile, sample data) with little bias in the mean; the merged aCCF changes by a few percent. Inputs that include `pv` are not affected.

## Reproducer

```python
import numpy as np, xarray as xr
from climaccf.calc_altrv_vars import get_pvu_det

lat, lon, lev = np.arange(40.0, 60.1, 0.5), np.arange(0.0, 20.1, 0.5), np.array([200.0, 250.0, 300.0])
shape, dims = (1, 3, lat.size, lon.size), ("time", "level", "latitude", "longitude")
theta = np.array([350.0, 335.0, 325.0])
t = (theta * (lev / 1000.0) ** 0.2857)[None, :, None, None] * np.ones(shape)
y = np.deg2rad(lat) * 6371000.0
u = 5e-5 * (y - y[20])[None, None, :, None] * np.ones(shape)   # du/dy = +5e-5 1/s, v = 0
ds = xr.Dataset({"t": (dims, t), "u": (dims, u), "v": (dims, 0 * u)},
                {"time": [0], "level": lev, "latitude": lat, "longitude": lon})   # ascending, as WeatherStore gives
f = 2 * 7.292e-5 * np.sin(np.deg2rad(50.0))
dthdp = (theta[2] - theta[0]) / ((lev[2] - lev[0]) * 100)
print("CLIMaCCF:", get_pvu_det(ds)[0, 0, 1, 20, 20] * 1e6, "PVU")
print("expected:", -9.80665 * (f - 5e-5) * dthdp * 1e6, "PVU")
```

**Expected:** the last two numbers agree (about 1.51 PVU).

**Actual:** `CLIMaCCF: 3.97 PVU`, `expected: 1.51 PVU`.

## Proposed fix

Signed spacings in index order, with `dx` scaled by cos(latitude). This still omits the curvature term `u tan(lat) / a` of the vorticity, because MetPy applies no map factors when `dx`/`dy` are passed directly.

```diff
diff --git a/climaccf/calc_altrv_vars.py b/climaccf/calc_altrv_vars.py
index 52e0734..e257153 100644
--- a/climaccf/calc_altrv_vars.py
+++ b/climaccf/calc_altrv_vars.py
@@ -50,8 +50,10 @@ def get_pvu_ens(ds):
         lon = np.ones(shape_gridlat) * ds['u'].longitude.values
 
         R = 6371000  # disregard h
-        dx = (lon[0, 1] - lon[0, 0]) * np.pi / 180 * R * units.meter
-        dy = (lat[0, 0] - lat[1, 0]) * np.pi / 180 * R * units.meter
+        # signed spacings in index order; dx shrinks with latitude
+        dx = np.diff(lon, axis=1) * np.pi / 180 * R * np.cos(np.deg2rad(lat[:, 1:]))
+        dx = np.broadcast_to(dx, (3,) + dx.shape) * units.meter
+        dy = (lat[1, 0] - lat[0, 0]) * np.pi / 180 * R * units.meter
 
         for i in range(0, len(ds['time'].values)):
             for j in range(0, len(ds['number'].values)):
@@ -115,8 +117,10 @@ def get_pvu_det(ds):
         lon = np.ones(shape_gridlat) * ds['u'].longitude.values
 
         R = 6371000  # disregard h
-        dx = (lon[0, 1] - lon[0, 0]) * np.pi / 180 * R * units.meter
-        dy = (lat[0, 0] - lat[1, 0]) * np.pi / 180 * R * units.meter
+        # signed spacings in index order; dx shrinks with latitude
+        dx = np.diff(lon, axis=1) * np.pi / 180 * R * np.cos(np.deg2rad(lat[:, 1:]))
+        dx = np.broadcast_to(dx, (3,) + dx.shape) * units.meter
+        dy = (lat[1, 0] - lat[0, 0]) * np.pi / 180 * R * units.meter
 
         for i in range(0, len(ds['time'].values)):
             PT_above_u = calc.potential_temperature(p_above_u, Tna[i, :, :] * units.kelvin)
```

## Environment

Linux, Python 3.13.18, climaccf 1.0 at commit 0184719, numpy 2.5.5, xarray 2024.10.0, MetPy 1.6.3.

*This analysis was AI-assisted. It was re-run independently in a second AI session, from a fresh clone and virtual environment. No domain expert has reviewed it.*
