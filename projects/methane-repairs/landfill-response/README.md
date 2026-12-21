# Did the June landfill repair hold?

**The first later public footprint in this search was 73 days after the reported repair.** It showed two plume origins, 306 and 350 metres from the June origin. One was just 10 metres from a different origin seen before June. An aircraft subsequently saw a plume 124 metres from the June point. A single status for the whole facility would obscure those differences. Look for the surface readings and blower operating conditions tied to the original finding.

That distinction matters now. California is [reviewing two notification forms until 29 December 2026](https://ww2.arb.ca.gov/resources/documents/draft-templates-2027-lmr-reports). [The form review and worked example](FORMS.md) identify a conflicting reporting date and a way to trace a later exceedance without erasing the first passing result.

## One dated intervention

[CARB's October 2025 presentation, slides 12 and 18](https://ww2.arb.ca.gov/sites/default/files/barcu/board/books/2025/102325/25-7-4pres.pdf#page=18) describes a **voluntary** case. CARB recorded a June 9 observation, June 12 notification, inspection and replacement of blower belts on June 13, and a June 18 response. The agency attributes the problem to insufficient vacuum at intermediate cover. The slide provides no subsequent ground reading. The 2027 requirements are prospective.

The Carbon Mapper Tanager export contains **one** California solid-waste plume on June 9, 2025. Its image is consistent with slide 18. The slide does not give a plume ID. The match is a candidate. The comparisons below are conditional on this match.

| Public footprint containing the June point | Days from June 13 | Scene cloud | Solid-waste origins within 500 m, distances from June point |
|---|---:|---:|---|
| Tanager, March 10, 2025 | −95 | 25% | 84, 304 m |
| Tanager, June 9 | −4 | 0% | 0 m |
| Tanager, August 25 | +73 | 1% | 306, 350 m |
| AVIRIS-3, September 16 | +95 | 0% | 124, 322, 332 m |
| EMIT, September 30 and October 4 | +109, +113 | 25% each | No 6A entries |
| Tanager, October 20 | +129 | 3% | 210, 328 m |
| Tanager, January 10, 2026 | +211 | 50% | 258 m |
| Tanager, January 31 | +232 | 25% | 329 m |
| Tanager, October 20 | +494 | 25% | 111 m |

The table includes selected earlier observations and **all** later footprints in the two queried virtual collections through November 2026. A September 6 Tanager image returned by the bounding-box search misses the June point on the actual polygon. We use the plume origin fields, since a plume can extend well beyond its origin.

On the two later Tanager dates below [Carbon Mapper’s strict 25% scene-cloud screen](https://carbonmapper.org/articles/product-guide), a 150 m circle scores **0/2** and a 500 m circle **2/2**. Including the aircraft adds one positive date at both distances. With every Tanager footprint the comparison is **1/5 versus 5/5**. Positive detections in partly cloudy scenes still convey information. A scene-wide percentage cannot certify visibility at a particular point.

A shift by 124 m could fall inside or outside a 600 ft square depending on orientation, even before geolocation error. A later positive elsewhere could reflect ongoing emissions from another location. A site-wide change to vacuum could also affect multiple locations. Without operating logs, inspection records, recheck conditions and a baseline for what would have happened otherwise, neither avoided mass nor an equipment-level recurrence rate can be inferred.

## Why merging by facility and day loses evidence

[Section 95469(b)(2), pp. 30–31](https://ww2.arb.ca.gov/sites/default/files/barcu/regact/2025/LMR/final%20reg%20ord%20att_a-1.pdf#page=31) sets out the standard search area at a controlled facility. A 600 ft square has a diagonal of 258.63 m. If **two reported origins are more than 360 m apart**, and each point may move by 50 m, then even the closest possible pair is over 260 m apart. No single such square, at any rotation or centre, can contain both. This sufficient condition ignores exclusions. It uses the diagonal to allow *more* freedom than centring the square on one notified point. The 50 m allowance is a scenario motivated by [Tanager’s final-orbit CE90 specification](https://carbonmapper.org/articles/product-guide), not a hard error bound. No independence assumption is needed for the geometric implication.

We grouped California sector 6A records from the same production Tanager scene by the single [EPA LMOP](https://www.epa.gov/lmop/landfill-technical-data) point within 2 km. That point also had to show landfill gas collection. This is a proxy for testing how a linkage rule behaves. It does not establish boundaries, regulatory coverage, eligibility of a sensor or whether CARB issued a notice. Other sites can be missing from the registry.

Of 242 origins, 44 were from first light. Of the other 198, one had no point within 2 km, five had multiple candidates, and 13 lacked a positive collection flag. The remaining **179 origins** form **121 site and scene combinations** at 27 reference points. Of the 47 combinations with multiple origins, **33** contain a pair over 360 m apart. Fourteen reference points contribute those 33 cases. One scene has four mutually separated origins near the same reference point.

| Selection | Combinations | With a pair over 260 m | Over 360 m | Over 460 m |
|---|---:|---:|---:|---:|
| Production, unique point within 2 km | 121 | 42 | 33 | 24 |
| Nearest within 1.7 km and second beyond 2.3 km | 118 | 41 | 32 | 23 |
| Nearest within 1 km and second beyond 2 km | 75 | 18 | 12 | 7 |
| Include first light in the 2 km selection | 144 | 48 | 38 | 26 |

Use the counts as stress cases for retaining separate notification IDs. They are conditional on detected plumes and repeat sampling. They cannot estimate how often an inspection misses a leak. The rule already requires looking for multiple findings. A facility and date alone cannot identify which one was addressed.

## Reproduce

Data by [Carbon Mapper®](https://carbonmapper.org/data), for non-commercial research, including Tanager observations from Planet Labs, AVIRIS-3 and EMIT from NASA JPL. No source imagery, facility names or coordinates are redistributed. Code requires Python, NumPy and SciPy via the project's readers. The optional image comparison uses Poppler and Pillow.

1. Save the [Tanager methane export](https://api.carbonmapper.org/api/v1/catalog/plume-csv?plume_gas=CH4&instrument=tan&limit=50000) as `tan.csv` and the [September 2024 EPA LMOP workbook](https://www.epa.gov/system/files/documents/2024-09/landfilllmopdata.xlsx) as `lmop.xlsx`. Run the commands below here with a fresh cache outside the repository.
2. [footprints.py](footprints.py) uses the 20 December snapshot through 18 November 2026 and 282 California reference points, 156 marked for collection. It measures straight-line distances in WGS84 Earth-centred coordinates at zero height, a lower bound on surface distance. It enumerates the largest set of mutually separated points per group.
3. [june.py](june.py) queries [Carbon Mapper STAC](https://api.carbonmapper.org/api/v1/stac/) for `l2b-ch4` footprints and `l4a-ch4` plumes in a box extending 0.03° each way from the candidate, bounds rounded to 0.001°. It reads 41 scene polygons and 17 plume records, joins by scene ID and checks all 11 Tanager origins within 500 m against the CSV. Reuse the cache by omitting `--fetch`. Missing releases and revisions are possible.
4. Save [CARB's slides](https://ww2.arb.ca.gov/sites/default/files/barcu/board/books/2025/102325/25-7-4pres.pdf) as `carb.pdf`. [image_check.py](image_check.py) aligns the bright cores of the plume preview and the slide's right panel using the roughly eight-pixel display cells. Blue regions overlap at 664 of 916 sample positions in their union and 84 of 106 using a brighter cut. The outline differs. This is corroboration of a visual resemblance, with no claim of unique image identification.

```sh
python3 footprints.py tan.csv lmop.xlsx
python3 june.py tan.csv /tmp/landfill-case --fetch
python3 image_check.py carb.pdf /tmp/landfill-case/plume.png
```

| Snapshot | SHA-256 |
|---|---|
| Tanager CSV | `b32c273ae77c266d4686425298cff5c9177dcbb6d78602ca287308ea48ca7dce` |
| EPA LMOP | `2fc1d72ca9c022fb3ce9225f3b4ae5466b0b9c28b7d7efe7a10d2ac1415a0aa6` |
| CARB slides | `bb9a39b6c99f831ba639926996a3343784126242adc3120324395d7c2579a2de` |
| Plume PNG | `9f59b2222e184e85c5cec2fd38e01634b9c35331a22a906001f593c08089507e` |
| June script's sorted footprint and origin fingerprint | `2fc02c2fed53f58a9b400dae86d4e454623e139466ed09c49f30617c51176df3` |

Next, look for a published matching event identifier and dated measurements of vacuum, cover emissions and operating state during follow-up. Inspect the finalized templates for how they preserve the first successful measurement and any recurrence.
