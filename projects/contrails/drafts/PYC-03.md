<!-- DRAFT, not posted. Target: github.com/contrailcirrus/pycontrails/issues, bug report template, label "bug". -->

# Flight.clean_and_resample never takes its large-gap branch (np.max of an array ending in NaN)

**Description**

`clean_and_resample` should call `resample_and_fill` before `filter_altitude` if the flight has a gap over 300 s. It checks `np.max(seg_duration) > 300.0`. The last element of `segment_duration()` is always NaN, so the maximum is NaN and the check is always false.

Commit a6086116 (January 2024) replaced Python's `max(...)`, which ignored the trailing NaN, with `np.max(...)`.

**Details**

- Version: 0.67.1.dev20, commit 33e42429 (main on 25 December 2026)
- Module: core.flight
- OS: Ubuntu 24.04, Python 3.12.3, numpy 2.5.5, xarray 2026.12.0, pandas 3.1.2
- Reporter:

**Steps to Reproduce**

```python
import numpy as np
from pycontrails import Flight

t = np.arange(360) * 5.0
t = np.concatenate([t, t[-1] + 5400 + t])  # 5 s sampling with a 90-minute gap
fl = Flight(
    longitude=-60 + 0.0025 * t,
    latitude=np.full(t.size, 50.0),
    altitude_ft=np.where(np.arange(t.size) < 360, 34000.0, 36000.0),
    time=np.datetime64("2024-01-01", "ns") + (t * 1e9).astype("timedelta64[ns]"),
)
print(np.max(fl.segment_duration()), np.nanmax(fl.segment_duration()))
out = fl.clean_and_resample()
s = (out["time"] - fl["time"][0]) / np.timedelta64(1, "s")
print(np.unique(out.altitude_ft[(s > 2000) & (s < 7000)].round()))
```

Actual output:

```
nan 5400.0
[35059.]
```

Expected: the gap is filled first, as the docstring describes ("Large gaps in trajectories may be interpolated as step climbs"). With the fix, this flight is at 36,000 ft in the gap. Without it, the altitude filter treats the points on both sides of the gap as neighbours.

**Additional Notes**

Proposed fix: use `np.nanmax`. Unit tests pass, but none covers this branch; I can add one.

<details><summary>Patch</summary>

```diff
diff --git a/pycontrails/core/flight.py b/pycontrails/core/flight.py
index c6d10149..78dc6178 100644
--- a/pycontrails/core/flight.py
+++ b/pycontrails/core/flight.py
@@ -1125,7 +1125,7 @@ class Flight(GeoVectorDataset):
             )
 
         # If the flight has large gap(s), then call resample and fill, then filter altitude
-        max_gap = np.max(seg_duration)
+        max_gap = np.nanmax(seg_duration)
         if max_gap > 300.0:
             # Ignore warning in intermediate resample
             with warnings.catch_warnings():
```

</details>

It only matters for tracks with a median sampling period of 10 s or less (or `force_filter=True`), a gap over 5 minutes and a different altitude on each side. In that case:

- the whole gap is filled at a level that was never flown (about 35,060 ft for 34,000 to 36,000 ft);
- recorded altitudes next to the gap also move, by up to 1,060 ft in this example with 20 ft noise added, and by about 11,900 ft if the gap contains the climb from 10,000 to 35,000 ft.

The true altitude inside a gap is unknown, so the step climb is also an assumption.

This analysis was AI-assisted. A second AI session independently re-ran the reproducer and the proposed fix in a fresh clone. No domain expert has reviewed it. I can open a pull request if you agree with the approach.
