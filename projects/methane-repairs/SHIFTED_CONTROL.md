# P-BLIND · How many repeat plumes could belong to neighbors?

**The Permian record cannot by itself determine the overlap.** With a 2 km radius, 77 of 474 first detections had a plume nearby on the next clear pass more than a week later. Only 15 had multiple plume records. If each record has a single origin, **31 or more** of the 474 passes would need at least one unrelated record to rule out even 11.73 days under the original half-detection, 45-day model. The observed records do not label those 31 passes.

## A bound from record counts

Call a record local if it came from the original source. All other records are background. Let *Y* count passes with any record, *M* those with two or more, *B* those with background and *A* those with a local record. Then

$$Y-B \le A \le Y-B+\min(B,M).$$

Every hit without background is local. A hit with both origins requires at least two records. Both endpoints are attainable given only these counts. Assign all records on each background pass to background for the lower endpoint. For the upper endpoint, use as many multiple-record passes as possible for both origins, then allocate any remaining background passes among singletons. The same inequalities hold for probabilities.

For the 474 passes, *Y* = 77 and *M* = 15. At *B* = 30 the largest feasible *A* is 62 and 90 × 62/474 = 11.77 days. At *B* = 31 it is 61 and the corresponding value is 11.58 days. Subtracting background alone uses the **lower** endpoint of the local hit count. A blended plume record representing both origins would break the multiplicity argument. With no lower bound on *B*, the upper value stays at 90 × 77/474 = 14.62 days.

These are plug-in calculations. The [duration lemma](DURATION.md#1-a-cap-from-the-pass-record) also requires a lower bound on the probability of a **local public record** when the source is emitting at or above POD50. The factor 90 assumes that probability is at least one half and the observed gap rate covers an entire window averaging 45 days. [Blind release data](BLIND_TEST.md) do not establish that floor. Sampling variation, nonrandom targeting and transfer to repaired leaks remain unresolved.

## Measuring a background proxy

I reproduced [the December catalog calculation](DURATION.md#63-plume-drift--grouping-radius-curve-502000-m-with-shifted-controls). It compared 76/474 hits assigned by greedy clustering with 8.5% of random 5 km shifts having **any** record in range. A real pass could lose a plume to another anchor, while a shifted point could count that same plume. Shifts outside the clear image also counted in the denominator.

For each radius, retain the original clusters and next clear dates. Count any same-day sector 1B2 record within the radius at both the original and shifted centers. Compare a shift only while it lies in a clear scene that also contains the original center. The control is the fraction of covered directions with a hit, averaged equally over anchors. Scene-level cloud remains an imperfect indicator of local visibility.

| Radius | Any nearby / passes | Multiple | 5 km control | Possible local share if background equals control | Conditional upper days |
|---:|---:|---:|---:|---:|---:|
| 150 m | 73 / 699 | 1 | 0.041% | 10.40–10.44% | 9.40 |
| 500 m | 73 / 630 | 7 | 0.596% | 10.99–11.59% | 10.43 |
| 1 km | 72 / 580 | 11 | 2.441% | 9.97–11.87% | 10.68 |
| 2 km | 77 / 474 | 15 | 9.251% | 6.99–10.16% | 9.14 |

At 2 km, on average **83.92%** of the 5 km circle lies in a common clear footprint. The unrestricted angular control is 8.22%. Restricting to covered directions gives 9.25%. Excluding any anchor whose shifted search disk could cross the basin box gives 9.27% on 473 passes.

The needed background share exceeds 6.3782% under this model. Moving the shift to 7.5, 10, 15 and 20 km gives 9.21%, 8.71%, 8.07% and 6.87%, respectively. At 20 km only 39% of directions remain covered on average. The proximity to the threshold and spatial differences in infrastructure limit what these controls can show. A shifted hit rate is not a measured lower bound at the original sites.

## Check

[Script](shifted_control.py) · [Aggregate results](shifted_control.csv). Use Python 3.11 or later. Run the first command from this folder for the arithmetic and geometric test cases. The second rebuilds all 44 rows from the two cached 20 December files, permian_scenes.json and permian_plumes.json. Pass --write-csv to print a new table for a different catalog vintage.

~~~sh
python3 shifted_control.py
python3 shifted_control.py --data-dir ../../workspace/agy/swarm_methane/us_stac
~~~

For a fresh archive follow [the public input specification](recurrence.py) for the Permian box (−104.6, 31.0, −101.5, 33.2). [Carbon Mapper](https://carbonmapper.org/data) Tanager data are used for non-commercial research. The script pins the historical input hashes, keeps the latest collection per ID and uses the [same cluster code](duration_catalog.py). Every shifted center is evaluated in the local plane at the original latitude. Circle intersections with footprint edges and plume search disks divide the azimuths into arcs. Coverage and hit status are constant inside each arc. A separate direct check at 32,768 evenly spaced angles per anchor reproduced the mean conditional controls at 150 m and 2 km to within 0.00005 percentage points.

AI analysis, 22 December 2026. No independent human review or measured repair effect. The next useful evidence is source attribution on repeated, multiple-record passes, especially evidence on mixed plumes and the background share on single-record passes.
