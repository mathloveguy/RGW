# What can another methane detection tell us?

**Other detections identify images worth reviewing.** Of the [34 published cases](../README.md) through October 2025 with twelve elapsed months by 31 October 2026, 33 had at least one satellite product covering the case point and a reported plume elsewhere. Only 25 had this evidence in both half-years. A footprint says nothing about cloud, wind, detection threshold, production or whether UNEP reviewed the target pixel. A missing entry cannot establish cessation.

## Does a nearby plume belong to the case?

Use the exact MARS ID for the primary count. Across months 1–12 after the listed month, adding any other assigned ID within 100, 150, 250 or 1,000 m changes **7 of 34** positives to **7, 9, 10 or 13**. All 25,521 rows with a source ID repeat their assigned source coordinates. They cannot independently locate equipment or prove reassignment. Distances use a sphere of radius 6,371,008.8 m across all sensors with assigned IDs.

* The 150 m rule adds YEM_S_004 via a pipeline detection 131 m away on 8 December 2025 and ARG_S_036 via **another published case**, ARG_S_014, 116 m away. The 250 m rule adds OMN_S_016.
* TKM_S_053 already has eight positive days. A different ID 149.6 m away adds two sensors on one day, 23 July 2026. DZA_S_012 and LBY_S_101 have no other positive ID within 1 km in year one. TKM_S_406 also has none from April 2026 to the archive cutoff on 20 November 2026. We exclude this partial case from all totals.
* [UNEP's Nigeria brief, pp. 1–2](https://wedocs.unep.org/bitstreams/4a721488-ccfd-4578-a0a2-65aee46d5f61/download) shows three pre-repair EMIT dates. Only 23 December 2023 matches NGA_S_006. The 20 April and 22 June 2024 rows sit under two different compressor IDs 282 and 380 m away. A separate positive confirms image coverage on 22 August, UNEP's quiet date. The repaired joint cannot be linked to later plumes from these records alone.

## Which images can we recover?

For each case, exclude every UTC day with a case plume. Seek other MARS positives at least 1 km away. Require the exact product name, matching UTC date and a catalogue polygon containing both assigned points. Search bounds were 170 km for [Sentinel-2](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l1c), 290 for [Landsat](https://landsatlook.usgs.gov/stac-server/collections/landsat-c2l1), 120 for [EMIT](https://cmr.earthdata.nasa.gov/search/site/docs/search/api.html) and 60 for [EnMAP](https://geoservice.dlr.de/web/datasets/enmap_l1b_hsi).

The [results](results.csv) give **397 case–product pairs, 394 case–sensor–time combinations and 375 case-days**. Sentinel-2 products can [share a datatake time](https://sentiwiki.copernicus.eu/web/s2-products). DZA_S_012 has two product discriminators on 17 April 2025. YEM_S_003 has two tiles each on 9 August 2025 and 21 January 2026. Other sensors, unmatched products and passes without another reported positive are outside this screen.

Allowing alternative processing of the same acquisition yields 466 days. This accepts a unique matching Sentinel-2 datatake, platform, level, orbit and tile, EnMAP datatake, time and tile, or [Landsat L2SP Tier 1](https://earth-search.aws.element84.com/v1/collections/landsat-c2-l2) spacecraft, path, row and date. [USGS replaces real-time products](https://www.usgs.gov/landsat-missions/landsat-collection-2-level-1-data).

## Reproduce

Use Python 3.9+ from this directory. The first run joins the [21 December 2026 ZIP](../README.md#reproduce) to [frozen polygon matches](products.csv) by case and the first 16 hexadecimal digits of SHA-256 of the MARS product name. The optional second run uses curl and [live metadata](catalogs.py). Keep its cache outside the repository. Catalogues and the [public ZIP](https://methanedata.unep.org/download-dataset) change.

```sh
cache=$(mktemp -d)
python3 -B overlap.py /path/to/mars.zip > "$cache/results.csv"
diff -u results.csv "$cache/results.csv"
python3 -B overlap.py /path/to/mars.zip --catalog-cache "$cache" > "$cache/live.csv"
diff -u products.csv "$cache/products.csv"
```

Filter `year_complete=1` for the panel. Blank distance means no other in-window detection within 1 km. `same_label_m1_6` counts first-half footprint days matching the first later positive's satellite label and is blank without a later positive. The six-month columns count footprints. Only `exact_id_days` counts case positives.

AI-assisted comparison. These tables filter and aggregate UNEP International Methane Emissions Observatory [MARS data](https://methanedata.unep.org/dict-mars-plumes) under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). No field verification.
