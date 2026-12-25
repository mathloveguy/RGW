<!-- DRAFT, not posted. Target: github.com/contrailcirrus/pycontrails/issues, bug report template, label "bug". -->

# ERA5ModelLevel cache path omits product_type, ensemble_members and model_levels, so a different product can be returned silently

**Description**

`ERA5ModelLevel.create_cachepath` hashes only the time, pressure levels, variables and grid. Requests that differ in `product_type`, `ensemble_members` or `model_levels` share one cache file. The second request finds the file, skips the download and returns the wrong data. The metadata still says `product: ensemble`. The docstring says that the path "uniquely defines a cached data file with class parameters", and the pressure-level `ERA5` class does include `product_type`.

`HRESModelLevel.create_cachepath` omits `model_levels` in the same way.

**Details**

- Version: 0.67.1.dev20, commit 33e42429 (main on 25 December 2026)
- Module: datalib.ecmwf
- OS: Ubuntu 24.04, Python 3.12.3, numpy 2.5.5, xarray 2026.12.0, pandas 3.1.2
- Reporter:

**Steps to Reproduce**

```python
from pycontrails import DiskCacheStore
from pycontrails.datalib.ecmwf import ERA5ModelLevel

kw = dict(
    time="2024-01-01",
    variables=["t"],
    pressure_levels=[250, 300],
    grid=1.0,
    cachestore=DiskCacheStore("cache-demo"),
)
for extra in (
    {},
    {"product_type": "ensemble_members", "ensemble_members": [1]},
    {"product_type": "ensemble_members", "ensemble_members": [2]},
    {"model_levels": list(range(70, 91))},
):
    era5 = ERA5ModelLevel(**kw, **extra)
    print(era5.create_cachepath(era5.timesteps[0]))
```

Actual output:

```
cache-demo/era5ml-f1bf72c8b2636dad481ba8eb5206a775.nc
cache-demo/era5ml-f1bf72c8b2636dad481ba8eb5206a775.nc
cache-demo/era5ml-f1bf72c8b2636dad481ba8eb5206a775.nc
cache-demo/era5ml-f1bf72c8b2636dad481ba8eb5206a775.nc
```

Expected: four different paths.

**Additional Notes**

Proposed fix: add the product type, members and model levels to the hashed string when they differ from the defaults. Existing cache files for default reanalysis requests stay valid. Existing ensemble files are downloaded again, which is intended because their content is uncertain. Unit tests pass.

<details><summary>Patch</summary>

```diff
diff --git a/pycontrails/datalib/ecmwf/era5_model_level.py b/pycontrails/datalib/ecmwf/era5_model_level.py
index 66592cd0..ea4abcc8 100644
--- a/pycontrails/datalib/ecmwf/era5_model_level.py
+++ b/pycontrails/datalib/ecmwf/era5_model_level.py
@@ -268,6 +268,12 @@ class ERA5ModelLevel(ECMWFAPI):
             f"{'.'.join(sorted(self.variable_shortnames))}-"
             f"{self.grid}"
         )
+        # Only include non-default parameters to keep existing cached data valid
+        if self.product_type != "reanalysis":
+            members = ".".join(str(m) for m in sorted(self.ensemble_members or []))
+            string += f"-{self.product_type}-{members}"
+        if sorted(self.model_levels) != list(range(1, 138)):
+            string += f"-ml{'.'.join(str(level) for level in sorted(self.model_levels))}"
 
         name = hashlib.md5(string.encode()).hexdigest()
         cache_path = f"era5ml-{name}.nc"
diff --git a/pycontrails/datalib/ecmwf/hres_model_level.py b/pycontrails/datalib/ecmwf/hres_model_level.py
index 25d35f5c..18e759b0 100644
--- a/pycontrails/datalib/ecmwf/hres_model_level.py
+++ b/pycontrails/datalib/ecmwf/hres_model_level.py
@@ -311,6 +311,9 @@ class HRESModelLevel(ECMWFAPI):
             f"{'.'.join(sorted(self.variable_shortnames))}-"
             f"{self.grid}"
         )
+        # Only include non-default parameters to keep existing cached data valid
+        if sorted(self.model_levels) != list(range(1, 138)):
+            string += f"-ml{'.'.join(str(level) for level in sorted(self.model_levels))}"
 
         name = hashlib.md5(string.encode()).hexdigest()
         cache_path = f"hresml-{name}.nc"
```

</details>

Who is affected: someone who loads ensemble members one at a time with the same cache folder gets the first member each time, so the ensemble spread is zero. Reanalysis and ensemble requests collide only if they use the same grid; the defaults differ (0.25 and 0.5). Default reanalysis use is not affected. I checked the cache behaviour with synthetic files, not with live CDS downloads.

This analysis was AI-assisted. A second AI session independently re-ran the reproducer and the proposed fix in a fresh clone. No domain expert has reviewed it. I can open a pull request if you agree with the approach.
