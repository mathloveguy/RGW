# Was KAZ_S_136 observable before its next reported plume?

**The 176-day gap contains only one candidate overpass in the two hyperspectral collections checked.** [UNEP reports](https://wedocs.unep.org/server/api/core/bitstreams/54598be9-f057-4efc-ba66-79e5b9b4f112/content#page=1) gas rerouting on 26 November 2025 and renewed emissions on 21 May 2026. The first EnMAP footprint after rerouting was on 21 May itself, when MARS lists 590 kg CH₄/h. Between those dates the only EMIT footprint was on 21 April. Whether methane was observable then remains unresolved.

The April granule reports 96% cloud cover. Cloud percentage describes an entire scene. Both earlier EMIT plumes in MARS match granules reporting **77% cloud**. A 25% scene cutoff would discard both known positives. Check the April source pixel and downwind area for valid enhancement, uncertainty, sensitivity and cloud masks before treating it as a usable observation. The anonymous EMIT enhancement request returned HTTP 401. EnMAP cloud-mask and shortwave infrared links led to sign-in. No pixel-level methane retrieval was attempted.

### What the counts cover

* [NASA EMIT methane enhancement V002](https://data.nasa.gov/dataset/emit-l2b-methane-enhancement-data-60-m-v002) and [DLR EnMAP HSI L2A](https://web.geoservice.dlr.de/web/datasets/enmap) returned four and nine intersecting footprints respectively from 20 September 2025 through 20 November 2026 UTC. We checked polygons at the public MARS source point and matched all four positive MARS tiles by sensor, date and acquisition identifiers across processing levels. Two EnMAP segments overlap on 29 October 2025.
* In the [timeline](coverage.csv), `|` separates overlapping scenes’ cloud percentages. A blank `mars_kg_h` means no positive entry for that sensor and date under this ID. Neither missing coverage nor a missing positive entry establishes zero emissions. The catalogs cannot tell us which images UNEP reviewed.
* We also screened an optical catalog. [Sentinel-2 C1 L2A](https://registry.opendata.aws/sentinel-2-l2a-cogs/) covered the point in 82 granules on 74 dates from 27 November through 20 May, with at least one tile under 25% cloud on 17 dates. A public scene classification mask was downloadable. These counts say little about sensitivity to 590 kg/h. The [MARS-S2L study](https://arxiv.org/html/2511.21777v2) estimates 90% detection at 2,460 kg/h for Sentinel-2 in its 2024 sample, with substantial variation by basin. Its labeled data end in 2024.

### Reproduce

Use the [same MARS ZIP](../README.md) and a fresh local cache outside the repository. [The script](kaz_coverage.py) uses Python 3 and curl. It downloads public catalog metadata only, reports Sentinel-2 totals separately and keeps spatial data in the local cache. Live catalogs can change.

```sh
cache=$(mktemp -d)
python3 -B kaz_coverage.py /path/to/mars.zip "$cache" > "$cache/coverage.csv"
diff -u coverage.csv "$cache/coverage.csv"
```

Checked 21 December 2026. The timeline combines satellite metadata with selected and grouped UNEP International Methane Emissions Observatory [MARS data](https://methanedata.unep.org/download-dataset) under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). AI-assisted catalog check without field verification.
