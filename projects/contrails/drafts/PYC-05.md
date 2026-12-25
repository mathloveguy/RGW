<!-- DRAFT, not posted. Target: github.com/contrailcirrus/pycontrails/issues, bug report template, label "bug". -->

# HumidityScalingByLevel fails, or scales along the wrong dimension, on gridded data

**Description**

In `HumidityScalingByLevel.scale`, `np.interp(level, ...)` returns a plain NumPy array even when `level` is a `DataArray` along the pressure dimension. The division then lines the factors up with the last dimension of `specific_humidity`, which is time.

**Details**

- Version: 0.67.1.dev20, commit 33e42429 (main on 25 December 2026)
- Module: models.humidity_scaling
- OS: Ubuntu 24.04, Python 3.12.3, numpy 2.5.5, xarray 2026.12.0, pandas 3.1.2
- Reporter:

**Steps to Reproduce**

```python
import numpy as np
import xarray as xr
from pycontrails import MetDataset
from pycontrails.models.humidity_scaling import HumidityScalingByLevel

for n_time in (2, 3):
    dims = ("longitude", "latitude", "level", "time")
    shape = (4, 4, 3, n_time)
    met = MetDataset(
        xr.Dataset(
            {
                "air_temperature": (dims, np.full(shape, 220.0)),
                "specific_humidity": (dims, np.full(shape, 5e-5)),
            },
            coords={
                "longitude": np.arange(4.0),
                "latitude": np.arange(4.0),
                "level": [200.0, 250.0, 300.0],
                "time": np.datetime64("2024-01-01", "ns")
                + np.arange(n_time) * np.timedelta64(1, "h"),
            },
        )
    )
    try:
        q = HumidityScalingByLevel().eval(met).data["specific_humidity"]
        print(q.isel(longitude=0, latitude=0).transpose("level", "time").values)
    except ValueError as exc:
        print(type(exc).__name__, exc)
```

Actual output:

```
ValueError operands could not be broadcast together with shapes (4,4,3,2) (3,) 
[[5.00000000e-05 5.27659125e-05 5.97432682e-05]
 [5.00000000e-05 5.27659125e-05 5.97432682e-05]
 [5.00000000e-05 5.27659125e-05 5.97432682e-05]]
```

Expected: humidity varies along the rows (200, 250 and 300 hPa) and is constant in time.

**Additional Notes**

Proposed fix: give the interpolated factors the dimensions of `level` again. Unit tests pass; none covers this class on a `MetDataset`.

<details><summary>Patch</summary>

```diff
diff --git a/pycontrails/models/humidity_scaling/humidity_scaling.py b/pycontrails/models/humidity_scaling/humidity_scaling.py
index 2ae9e7b4..600a41aa 100644
--- a/pycontrails/models/humidity_scaling/humidity_scaling.py
+++ b/pycontrails/models/humidity_scaling/humidity_scaling.py
@@ -628,6 +628,9 @@ class HumidityScalingByLevel(HumidityScaling):
         level = air_pressure / 100.0
         fp = [rhi_adj_stratosphere, rhi_adj_mid_troposphere]
         rhi_adj = np.interp(level, xp=xp, fp=fp)
+        if isinstance(level, xr.DataArray):
+            # np.interp drops the dimensions needed for broadcasting
+            rhi_adj = level.copy(data=rhi_adj.astype(specific_humidity.dtype))
 
         q = specific_humidity / rhi_adj
         rhi = thermo.rhi(q, air_temperature, air_pressure)
```

</details>

In most cases this is an error message, not a wrong result. It is silent only if the number of pressure levels equals the number of time steps; the error is then at most 20% with the default parameters. Grid models that scale humidity themselves are affected, for example `ISSR(met=..., humidity_scaling=HumidityScalingByLevel())`. Use along a flight (`GeoVectorDataset`), including `Cocip` on flights, is correct.

This analysis was AI-assisted. A second AI session independently re-ran the reproducer and the proposed fix in a fresh clone. No domain expert has reviewed it. I can open a pull request if you agree with the approach.
