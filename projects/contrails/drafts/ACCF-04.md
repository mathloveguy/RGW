<!-- DRAFT, 25 December 2026. Not posted. Target: https://github.com/contrailcirrus/pycontrails/issues. CONTRIBUTING.md: report bugs as Issues; PRs welcome, `make test`. -->

# `ACCF.__init__` divides the caller's relative humidity by 100 in place

`pycontrails/models/accf.py` does `met.data["relative_humidity"] /= 100.0`. `standardize_variables` returns a shallow copy, so for in-memory (numpy) data the caller's array is changed while its label stays `%`. Every further `ACCF` built from the same `met` divides again. Lazily loaded (dask) data are not affected.

On a test flight (ERA5 sample shipped with CLIMaCCF, 11 June 2018), 64 % of waypoints are in persistent-contrail areas with the first model and 0 % with the second and third.

## Reproducer

```python
import numpy as np, pandas as pd, xarray as xr
from pycontrails import MetDataset
from pycontrails.models.accf import ACCF

values = {"air_temperature": (220.0, "K"), "specific_humidity": (8e-5, "kg kg**-1"),
          "potential_vorticity": (1e-6, "K m**2 kg**-1 s**-1"), "geopotential": (1e5, "m**2 s**-2"),
          "relative_humidity": (120.0, "%"), "northward_wind": (0.0, "m s**-1"), "eastward_wind": (10.0, "m s**-1")}
dims = ("longitude", "latitude", "level", "time")
met = MetDataset(xr.Dataset(
    {k: (dims, np.full((3, 3, 2, 2), v), {"units": u}) for k, (v, u) in values.items()},
    {"longitude": [0.0, 1.0, 2.0], "latitude": [40.0, 41.0, 42.0], "level": [250.0, 300.0],
     "time": pd.to_datetime(["2018-06-01T00", "2018-06-01T01"])}))
for n in (1, 2):
    model = ACCF(met)
    print(f"ACCF no. {n}: model RH {float(model.met.data['relative_humidity'].max()):g}, "
          f"caller's RH {float(met.data['relative_humidity'].max()):g} {met.data['relative_humidity'].attrs['units']}")
```

**Expected:** both models use 1.2 and the caller's data stay at 120 %.

**Actual:** the second model uses 0.012 and the caller's data read `0.012 %`.

## Proposed fix

Assign a new array instead of dividing in place. `tests/unit/test_accf.py` passes with the change (6 tests). A regression test could build two `ACCF` objects from one in-memory `met`.

```diff
diff --git a/pycontrails/models/accf.py b/pycontrails/models/accf.py
index c4f87eef..1abfb8e0 100644
--- a/pycontrails/models/accf.py
+++ b/pycontrails/models/accf.py
@@ -173,9 +173,10 @@ class ACCF(Model):
         met = met.standardize_variables(variables)
 
         # If relative humidity is in percentage, convert to a proportion
-        if met["relative_humidity"].attrs.get("units") == "%":
-            met.data["relative_humidity"] /= 100.0
-            met.data["relative_humidity"].attrs["units"] = "1"
+        # Do not divide in place: the underlying array is shared with the caller's met
+        rh = met.data["relative_humidity"]
+        if rh.attrs.get("units") == "%":
+            met.data["relative_humidity"] = (rh / 100.0).assign_attrs({**rh.attrs, "units": "1"})
 
         # Ignore humidity scaling warning
         with warnings.catch_warnings():
```

## Environment

Linux, Python 3.13.18, pycontrails main at commit 33e42429 (0.67.1.dev20), numpy 2.5.5, xarray 2024.10.0.

*This analysis was AI-assisted. It was re-run independently in a second AI session, from a fresh clone and virtual environment. No domain expert has reviewed it.*
