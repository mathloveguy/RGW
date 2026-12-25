<!-- Unsent draft. Target: github.com/eurocontrol-asu/PyNeats/issues (no template). Search for duplicates first. -->

# Weather between the last grid longitude and 180° is missing on a global store, so CoCiP contrails stop there

**Description**

`_open_metdataset_from_zarr` (`src/pyneats/steps/weather/weather_store.py`, line 110) opens the store with `MetDataset(ds)`. In pycontrails, `wrap_longitude` is `False` by default. If the store is a global grid from -180° to 179.75°, any point between 179.75° E and 180° has no weather. CoCiP then drops waypoints there and ends each contrail that drifts into the strip, without a warning. The live reader in `weather_factory.py` (lines 343 to 354) does the same.

**Question first:** is the operational store global, and does it already include both -180° and 180°? If it is regional or already closed, results are not affected and this can be closed.

**Reproducer** (synthetic data, no BADA or DWD files)

```python
import tempfile
import numpy as np, pandas as pd, xarray as xr
from pyneats.steps.weather.weather_store import ZarrPaths, get_weather_from_zarr

lon = np.arange(-180.0, 180.0, 0.25)          # global grid, ends at 179.75
dims = ("longitude", "latitude", "level", "time")
coords = dict(zip(dims, (lon, np.arange(46.0, 57.0), np.array([200.0, 250.0, 300.0]),
                         pd.date_range("2025-07-09", periods=3, freq="6h"))))
ds = xr.Dataset({"air_temperature": (dims, np.full((lon.size, 11, 3, 3), 220.0))}, coords=coords)
with tempfile.TemporaryDirectory() as d:
    ds.to_zarr(f"{d}/met.zarr", consolidated=True)
    met = get_weather_from_zarr(ZarrPaths(f"{d}/met.zarr", f"{d}/met.zarr")).met()
    for x in (179.7, 179.9, -179.9):
        t = met["air_temperature"].interpolate(
            np.array([x]), np.array([51.0]), np.array([250.0]),
            np.array(["2025-07-09T03"], dtype="datetime64[ns]"))
        print(x, t)
```

Actual:

```
179.7 [220.]
179.9 [nan]
-179.9 [220.]
```

Expected: 220 at all three points.

**Effect in CoCiP.** We ran two identical flights in weather that is the same at every longitude, one across 180° and one across 0° twelve hours later, so that the sun is in the same relative place. They should agree.

| Flight | Energy forcing | Mean contrail age |
|---|---|---|
| Across 0° | 9.89e14 J | 11.9 h |
| Across 180° | 6.30e14 J (-36%) | 8.5 h |
| Across 180°, with the fix | 9.79e14 J (-1%) | 11.9 h |

This is one constructed case (25 m/s wind, humid everywhere), not an average. Flights within the EEA are far from 180°. It would matter for routes such as Europe to Japan over the Bering Sea.

**Proposed fix**

```diff
+# Repeat the first meridian at 180 degrees on a global grid
+def _close_longitude_circle(md: MetDataset) -> MetDataset:
+    lon = md.data["longitude"].to_numpy()
+    if lon.size < 2 or md.is_wrapped:
+        return md
+    is_global = lon[-1] - lon[0] + 1.5 * (lon[1] - lon[0]) >= 360.0
+    return md.wrap_longitude() if is_global else md
...
-    md = MetDataset(ds)
+    md = _close_longitude_circle(MetDataset(ds))
```

A regional grid is returned unchanged. The existing tests give the same result with and without the change (`dev`: 846 passed, 150 skipped for lack of BADA or weather data; `main`: 150 passed, 104 skipped). We did not measure memory use on a full-size store, and the live reader would need the same line.

**Environment:** `dev` at 681829f3 with pycontrails 0.65.0, and `main` at f7502fe6 with pycontrails 0.60.2. Python 3.12.3, numpy 2.5.5, xarray 2024.10.0, Ubuntu 24.04.

This analysis was AI-assisted. A second AI session re-ran the reproducer and the fix independently in a fresh clone. No domain expert has reviewed it. We can open a pull request if the store is global.
