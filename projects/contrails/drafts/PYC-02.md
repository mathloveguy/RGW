<!-- DRAFT, not posted. Target: github.com/contrailcirrus/pycontrails/issues, bug report template, label "bug". -->

# GFSForecast: TOA radiation is an average since the last 6-hour reset, but CoCiP uses it as instantaneous

**Description**

GFS `USWRF` and `ULWRF` at the top of the atmosphere are averages since the last 6-hour reset, not values at the valid time. The NOAA index files say so: "0-3 hour ave fcst" at f003, "0-6" at f006, "6-7" at f007, "6-12" at f012 and "120-123" at f123 ([example](https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.20260620/06/atmos/gfs.t06z.pgrb2.0p25.f012.idx)). The GRIB messages also carry `stepType = avg`.

`GFSForecast` returns them stamped at the end of the averaging period, without conversion. `cocip._process_rad` returns early for non-ECMWF providers, so CoCiP compares an average centred up to 3 hours earlier with the solar radiation at the current time. ECMWF and ICON radiation is already converted and shifted to the middle of its period.

**Details**

- Version: 0.67.1.dev20, commit 33e42429 (main on 25 December 2026)
- Module: datalib.gfs, models.cocip
- OS: Ubuntu 24.04, Python 3.12.3, numpy 2.5.5, xarray 2026.12.0, pandas 3.1.2
- Reporter:

**Steps to Reproduce**

```python
import cfgrib, xarray as xr
from pycontrails import DiskCacheStore
from pycontrails.datalib.gfs import GFSForecast

gfs = GFSForecast(
    ("2026-06-20 05", "2026-06-20 08"),
    variables=["toa_upward_shortwave_flux"],
    forecast_time="2026-06-20 00",
    cachestore=DiskCacheStore("gfs-demo"),
)
da = gfs.open_metdataset().data["toa_upward_shortwave_flux"]
print("GRIB stepType:", da.attrs["GRIB_stepType"])
print("time stamps:  ", da["time"].values.astype("datetime64[h]"))
print("time attrs:   ", da["time"].attrs)
s = da.sel(longitude=0, latitude=50).values.ravel()
print("as returned   ", s.round(0))
print("true 5-6 h mean from the 0-5 and 0-6 h averages:", round(6 * s[1] - 5 * s[0]))
```

Actual output:

```
GRIB stepType: avg
time stamps:   ['2026-06-20T05' '2026-06-20T06' '2026-06-20T07' '2026-06-20T08']
time attrs:    {'standard_name': 'time', 'long_name': 'time'}
as returned    [  6.  23. 195. 187.]
true 5-6 h mean from the 0-5 and 0-6 h averages: 106
```

Expected: the value at 06 UTC reflects sunlight at about that time (106 W/m² for 05-06 UTC at 50°N, 0°E). The returned value is the 00-06 UTC average, 23 W/m². The jump to 195 W/m² at 07 UTC comes from the reset.

**Additional Notes**

Proposed fix: recover the mean over each interval by differencing within a 6-hour block, stamp it at the middle of the interval and set `shift_radiation_time`, as `ICON` does. The patch does this when only radiation variables are requested, as in the GFS notebook, and warns otherwise. Unit tests pass.

<details><summary>Patch</summary>

```diff
diff --git a/pycontrails/datalib/gfs/gfs.py b/pycontrails/datalib/gfs/gfs.py
index 53cf0a45..827c394c 100644
--- a/pycontrails/datalib/gfs/gfs.py
+++ b/pycontrails/datalib/gfs/gfs.py
@@ -65,6 +65,9 @@ _IDX_NAMES = {
 #: Level in the ``.idx`` file for each single-level type
 _IDX_LEVELS: dict[str | None, str] = {"surface": "surface", "nominalTop": "top of atmosphere"}
 
+#: Variables provided as an average over the current 6-hour bucket
+_TOA_RADIATION = (TOAUpwardShortwaveRadiation, TOAUpwardLongwaveRadiation)
+
 #: Number of timesteps downloaded concurrently
 _MAX_WORKERS = 4
 
@@ -683,6 +686,16 @@ class GFSForecast(metsource.MetDataSource):
         else:
             ds = ds.sel(level=self.pressure_levels)
 
+        # Top of atmosphere fluxes are averages over a 6-hour bucket, not instantaneous values
+        if any(v in _TOA_RADIATION for v in self.variables):
+            if all(v in _TOA_RADIATION for v in self.variables):
+                ds = _deaverage_radiation(ds, self.forecast_time)
+            else:
+                warnings.warn(
+                    "GFS radiation is averaged from the start of a 6-hour bucket. The averages "
+                    "are only converted when radiation variables are requested on their own."
+                )
+
         # harmonize variable names
         ds = met.standardize_variables(ds, self.variables)
 
@@ -692,6 +705,41 @@ class GFSForecast(metsource.MetDataSource):
         return met.MetDataset(ds, **kwargs)
 
 
+def _deaverage_radiation(ds: xr.Dataset, forecast_time: datetime) -> xr.Dataset:
+    """Convert GFS bucket averages to interval means stamped at the interval midpoint.
+
+    At forecast step ``s``, GFS radiation is the average since the last bucket reset, which
+    occurs every 6 hours (steps 0-1, 0-2, ..., 0-6, 6-7, ...). The mean over the interval since
+    the previous available step in the same bucket is recovered by differencing. If the previous
+    step is not in the same bucket, the average already covers the interval of interest.
+
+    As with ECMWF radiation, the last midpoint precedes the last requested time.
+    """
+    step = (ds["time"].values - np.datetime64(forecast_time, "ns")) / np.timedelta64(1, "h")
+    bucket = 6.0 * np.floor((step - 1e-6) / 6.0).clip(min=0.0)
+    start = bucket.copy()
+    same_bucket = bucket[1:] == bucket[:-1]
+    start[1:][same_bucket] = step[:-1][same_bucket]
+    start[step == 0.0] = 0.0  # radiation is nan at step 0
+
+    def to_da(arr: np.ndarray) -> xr.DataArray:
+        return xr.DataArray(arr.astype(np.float32), dims="time", coords={"time": ds["time"]})
+
+    total = ds * to_da(step - bucket)
+    # The accumulated flux is 0 at the start of a bucket, and also for the (nan) step 0
+    previous = total.shift(time=1).where(to_da(start - bucket) > 0.0, 0.0)
+    out = (total - previous) / to_da(np.where(step == 0.0, np.nan, step - start))
+    out = out.clip(min=0.0)  # differencing packed GRIB values can give values just below 0
+    for name in ds.data_vars:
+        out[name] = out[name].transpose(*ds[name].dims).assign_attrs(ds[name].attrs)
+
+    midpoint = np.round((step + start) / 2.0 * 3600.0).astype("timedelta64[s]")
+    time_attrs = {**ds["time"].attrs, "shift_radiation_time": "variable"}
+    out = out.assign_coords(time=np.datetime64(forecast_time, "ns") + midpoint)
+    out["time"].attrs.update(time_attrs)
+    return out.assign_attrs(ds.attrs)
+
+
 def _progress[T](iterable: collections.abc.Iterable[T], total: int) -> collections.abc.Iterable[T]:
     """Wrap ``iterable`` in a tqdm progress bar."""
     try:
```

</details>

Effect with CoCiP's own forcing routine, for a contrail of optical depth 0.2 placed everywhere, forecast hours 1-18 of three runs (20 June, 22 September and 20 December 2026): global mean shortwave forcing is 22-25% too strong and net forcing 18-22% too low, with the wrong sign over about 12% of the area. In full CoCiP runs with 600 synthetic flights per day (30-60°N), total energy forcing was 19%, 34% and 82% too low on the three days. The error mostly occurs in the local morning, when the average includes night hours.

A limit of the patch: if the first requested step is in the middle of a 6-hour block, its value is the average since the block began. Requesting one step earlier avoids this. You may prefer to fetch the earlier step inside `GFSForecast`.

This analysis was AI-assisted. A second AI session independently re-ran the reproducer and the proposed fix in a fresh clone. No domain expert has reviewed it. I can open a pull request if you agree with the approach.
