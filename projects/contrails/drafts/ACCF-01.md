<!-- DRAFT, 25 December 2026. Not posted. Target: https://github.com/dlr-pa/climaccf/issues. No contribution guide found; README names support contacts. -->

# Relative humidity in % is used as a fraction when no grid cell exceeds 100 %

The documentation (Input, Table of parameters) asks for `r` in %. `WeatherStore` divides by 100 only when `np.max(A) > 100` (`climaccf/weather_store.py`, lines 277-279). If every cell of the input is at or below 100 %, the percentages are compared directly with `rhi_threshold` (0.9), so almost every cold cell becomes a persistent-contrail cell. The declared unit (`%` in ERA5 files) is not looked at. No message is printed about it.

This needs an input with no value above 100 %, so it mainly affects small or single-time files. On the sample shipped with the library, 12 June 2018 06 UTC, 35-45 N 0-10 E, has no cell at or above 90 %, yet 99.4 % of the box is flagged and the mean merged aCCF is 13 times that of the same box cut from a full-domain run.

## Reproducer

```python
import numpy as np, xarray as xr
from climaccf.contrail import get_pcfa
from climaccf.weather_store import WeatherStore

lat, lon, lev = np.arange(40.0, 45.1, 0.5), np.arange(0.0, 5.1, 0.5), np.array([200.0, 250.0, 300.0])
dims, shape = ("time", "level", "latitude", "longitude"), (1, 3, 11, 11)
ds = xr.Dataset({"t": (dims, np.full(shape, 220.0), {"units": "K"}),
                 "r": (dims, np.full(shape, 30.0), {"units": "%"})},   # dry air, 30 %
                {"time": [np.datetime64("2018-06-01T12")], "level": lev, "latitude": lat, "longitude": lon})
ws = WeatherStore(ds, None, ll_resolution=0.5, forecast_step=None)
cfg = {"PCFA": "PCFA-ISSR", "PCFA-ISSR": {"rhi_threshold": 0.9, "temp_threshold": 235}, "sep_ri_rw": False}
print(get_pcfa(ws.get_xarray(), False, cfg)[2].mean())   # share of persistent-contrail cells
```

**Expected:** `0.0` (air at 30 % is not ice-supersaturated).

**Actual:** `1.0` (every cell is flagged).

## Proposed fix

Use the declared unit, and fall back to the value range only when there is no unit. The threshold of 5 for undeclared units is a heuristic; maintainers may prefer to require the unit.

```diff
diff --git a/climaccf/weather_store.py b/climaccf/weather_store.py
index b033d2f..81fa7e4 100644
--- a/climaccf/weather_store.py
+++ b/climaccf/weather_store.py
@@ -275,7 +275,9 @@ class WeatherStore(WeatherStore_):
                 else:
                     A = self.decimate_4d(A)
             if tag_ == 'r':
-                if np.max(A) > 100:
+                # Use the declared unit; an undeclared value above 5 can only be a percentage.
+                units_r = str(dict_var_attrs.get('r', {}).get('units', '')).strip()
+                if units_r in ('%', 'percent') or np.nanmax(A) > 5:
                     A = A / 100
             self.values[tag_] = A
             if self.cfg['save_as_xr']:
```

## Environment

Linux, Python 3.13.18, climaccf 1.0 at commit 0184719, numpy 2.5.5, xarray 2024.10.0, MetPy 1.6.3.

*This analysis was AI-assisted. It was re-run independently in a second AI session, from a fresh clone and virtual environment. No domain expert has reviewed it.*
