<!-- DRAFT, 25 December 2026. Not posted. Target: https://github.com/dlr-pa/climaccf/issues. pycontrails issue 289 reports a possibly related symptom; the link is not established. -->

# Solar radiation is silently zero (night) or mis-paired when surface and pressure-level time axes differ

`extend_ssrd_pl_4d` and `_5d` (`climaccf/processing_surf_vars.py`) copy `ssrd`/`tisr` by array position inside `try: ... except: pass`. Unlike OLR, the time stamps are not matched:

| Surface times vs. pressure-level times [09, 12] | Result |
| --- | --- |
| more steps (hourly 09-12) | copy fails, `ssrd` stays 0, all cells are night |
| same number, shifted (10, 13) | hour 10 is used for 09 and hour 13 for 12 |
| a single step (09) | 09 is broadcast to all times |

The contrail aCCF then uses the night formula in daylight. On the shipped sample, adding one day to the surface file lowers the day-time share from 95 % to 0 % and multiplies the mean contrail aCCF by 1.9. The same happens through `pycontrails.models.accf.ACCF` with 3-hourly levels and hourly radiation.

## Reproducer

```python
import numpy as np, xarray as xr
from climaccf.weather_store import WeatherStore

lat, lon, lev = np.arange(40.0, 45.1, 0.5), np.arange(0.0, 5.1, 0.5), np.array([200.0, 250.0, 300.0])
t_pl = np.array(["2018-06-01T09", "2018-06-01T12"], dtype="datetime64[ns]")
t_sur = np.arange("2018-06-01T09", "2018-06-01T13", dtype="datetime64[h]").astype("datetime64[ns]")   # hourly
d4, d3 = ("time", "level", "latitude", "longitude"), ("time", "latitude", "longitude")
pl = xr.Dataset({"t": (d4, np.full((2, 3, 11, 11), 220.0)), "r": (d4, np.full((2, 3, 11, 11), 110.0), {"units": "%"})},
                {"time": t_pl, "level": lev, "latitude": lat, "longitude": lon})
sur = xr.Dataset({"ssrd": (d3, np.full((4, 11, 11), 2.0e6)), "ttr": (d3, np.full((4, 11, 11), -864000.0))},
                 {"time": t_sur, "latitude": lat, "longitude": lon})
ds = WeatherStore(pl, sur, ll_resolution=0.5, forecast_step=1).get_xarray()
print("share of cells with sunlight:", float((ds["ssrd"] > 1).mean()))
```

**Expected:** `share of cells with sunlight: 1.0`

**Actual:** `share of cells with sunlight: 0.0`

## Proposed fix

Select by time stamp and raise if a time is missing. Raising changes behaviour for inputs that run today. OLR for a missing time is also left at zero silently (`get_olr_4d`); the patch does not change that.

```diff
diff --git a/climaccf/processing_surf_vars.py b/climaccf/processing_surf_vars.py
index 580b78e..1ef28ad 100644
--- a/climaccf/processing_surf_vars.py
+++ b/climaccf/processing_surf_vars.py
@@ -32,18 +32,26 @@ def extend_olr_pl_4d(sur_var, pl_var, index, fore_step):
 
 
 
+def select_ssrd(sur_var, pl_var):
+    """ Returns the solar radiation at the times of the pressure level data, as is done for OLR.
+    """
+    for pvn in ['tisr', 'var169', 'ssrd']:
+        if pvn in sur_var:
+            missing = np.setdiff1d(pl_var['time'].values, sur_var['time'].values)
+            if missing.size:
+                raise ValueError("Solar radiation ({}) is not available at: {}".format(pvn, missing))
+            return sur_var[pvn].sel(time=pl_var['time'].values).values
+    raise KeyError("The surface dataset contains none of: ssrd, var169, tisr")
+
+
 def extend_ssrd_pl_5d(sur_var, pl_var):
     """ 
     """
     arr = np.zeros(pl_var.t.values.shape)
     n_l = len(pl_var.level.values)
-    potential_var_names = ['ssrd','var169', 'tisr'] 
-    for pvn in potential_var_names:
-        try:
-            for i_l in range(n_l):
-                arr[:, :, i_l, :, :] = sur_var[pvn].values[:, :, :, :]
-        except:
-            pass
+    ssrd = select_ssrd(sur_var, pl_var)
+    for i_l in range(n_l):
+        arr[:, :, i_l, :, :] = ssrd
     return arr
 
 def extend_ssrd_pl_4d(sur_var, pl_var):
@@ -51,13 +59,9 @@ def extend_ssrd_pl_4d(sur_var, pl_var):
     """
     arr = np.zeros(pl_var.t.values.shape)
     n_l = len(pl_var.level.values)
-    potential_var_names = ['ssrd','var169', 'tisr'] 
-    for pvn in potential_var_names:
-        try:
-            for i_l in range(n_l):
-                arr[:, i_l, :, :] = sur_var[pvn].values[:, :, :]
-        except:
-            pass           
+    ssrd = select_ssrd(sur_var, pl_var)
+    for i_l in range(n_l):
+        arr[:, i_l, :, :] = ssrd
     return arr
```

## Environment

Linux, Python 3.13.18, climaccf 1.0 at commit 0184719, numpy 2.5.5, xarray 2024.10.0, MetPy 1.6.3.

*This analysis was AI-assisted. It was re-run independently in a second AI session, from a fresh clone and virtual environment. No domain expert has reviewed it.*
