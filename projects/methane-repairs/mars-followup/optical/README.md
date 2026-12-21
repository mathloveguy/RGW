# Which dates deserve a second look?

**Do not close a case or limit review to the ten strongest spectral contrasts.** In two deliberately chosen examples with later detections, neither top-ten list included a single known first-year Sentinel-2 return. Keep an explicit inventory of missing observations, other sensors and dates reserved for later review. The [date-budget study](../BUDGET.md) tests a way to distribute a limited review across a backlog.

We reprocessed small optical windows from **1,146** public Sentinel-2 granules. These are many of the same satellite passes used by UNEP. This is a check on coverage and a simple triage rule. No new plume, emission rate, operating state or avoided release is inferred. It does not evaluate the operational MARS model.

A [separate Oman comparison](../SEPARATION.md) examines two locations in 74 images around the intervention and 35 from the earlier season. It is outside the five cases here.

## Two cases where later observations are known

Take no more than ten dates in each window. Rank the largest directional contrasts against the **pre-action reference only**, before using later labels for evaluation. Skip dates without a score. The denominators are dates on the chosen grid, not all satellite observations. A known date is any day with an exact linked Sentinel-2 product.

| Case and window | Acquired → screen → score | Known dates | Recovered in top ten | Positions by decreasing contrast |
|---|---:|---:|---:|---|
| [TKM_S_053](https://wedocs.unep.org/bitstreams/748a9bcc-ec49-4323-9cc6-1fc9c120a5b2/download), Aug 2025–Jul 2026 | 132 → 71 → 71 | 4 | 0 | 33, 35, 57, one excluded by screen |
| [LBY_S_101](https://wedocs.unep.org/bitstreams/8eebaf99-20fe-4f47-9b3b-66034408c1b9/download), 7 Jun 2025–6 Jun 2026 | 88 → 71 → 70 | 1 | 0 | 41 |
| Same Libyan source, 7 Jun–31 Oct 2026 | 36 → 32 → 32 | 6 | 4 | 1, 3, 5, 8, 18, 22 |

* **Turkmenistan.** The 14 July 2025 repair was followed by a Landsat record on 11 April 2026, 271 days later. The first six full months after July had 41 qualifying days out of 68. The next six had 30 of 64. On 12 May all 441 central pixels passed, yet only 7,477 of 10,201 passed in the full window. That removed the first Sentinel-2 observation even though Landsat saw the same date. The three remaining labelled dates were in June. The entire top ten was in October–December 2025. The [illustrated case](../CASE_CHECK.md) concerns several lines.
* **Libya.** The July 18 observation entered the archive 299 days later. There were no linked Sentinel-2 positives in the preceding year. The later six positives are outside a one-year review, with a fresh ten-date budget. This is a different Libyan source from Figure S13 of the MARS-S2L paper.
* **Alternatives.** Using a pooled or post-action background leaves the first-year top-ten counts at zero and the extension at four. Ranking by the fraction of displaced scores beaten recovers the Libyan first-year date with the earlier background. It still misses all four Turkmen dates. Ties favour earlier dates. Spacing ten dates across the scorable list with a random shift includes at least one labelled date on 30/71, 10/70 and 32/32 shifts, respectively. This tiny selected comparison cannot identify a best method.

## Three cases with many earlier labels

We first picked three cases with frequent earlier Sentinel-2 observations. The follow-up periods have no later Sentinel-2 positives under these source IDs in the frozen archive. The two return cases above were added separately to test how the approach could fail. Selection used known labels. The local design notes preceded the corresponding comparisons, with no external registration.

| Source and excluded dates | Granules | Earlier eligible / acquired dates | Earlier eligible / linked positive passes | Later eligible / acquired dates | Later days with seasonal match | Also similar wind |
|---|---:|---:|---:|---:|---:|---:|
| [DZA_S_012](https://wedocs.unep.org/server/api/core/bitstreams/81dc3a85-375f-4fdc-b405-540e1d985959/content), 15 Oct 2024 | 322 | 119/145 | 98/100 | 122/155 | 122 | 59 |
| [YEM_S_004](https://wedocs.unep.org/server/api/core/bitstreams/48c9c986-d316-4fa0-8210-5e32e647ed12/content#page=18), 11–13 Apr 2025 | 184 | 63/73 | 31/31 | 86/101 | 86 | 39 |
| [TKM_S_406](https://wedocs.unep.org/bitstreams/c844f45e-7bcb-4efc-a636-800724751ba5/download), 7 Mar 2026 | 146 | 63/87 | 22/24 | 46/59 | 24 | 12 |

Each window starts 365 days before the last excluded day and ends 365 days after it, capped at 31 October 2026. Yemen omits the full ambiguous interval after a [temporary shutdown](../../README.md). The Turkmen follow-up is shorter than a year. The two added sites use separate windows. TKM_S_053 uses July 2024 through June 2025 for the earlier period and omits all July 2025 as originally specified, despite subsequent recovery of an exact day. Its 294 granules include the excluded month. The 200 Libyan granules span 6 June 2024 to 31 October 2026, excluding 6 June 2025 from comparisons.

**Coverage.** Three of the four missed earlier passes had insufficient usable coverage across the 2 km window. The other had no usable central land pixels. Two Algerian MARS labels on another grid are outside the 155 linked passes. Relaxing local/whole thresholds to 70%/60% gives 258 later eligible location-days across the three cases, tightening to 100%/95% gives 247, versus 254 at 90%/80%. [Released Algerian labels](../LABELS.md) include 16 problematic images among 118 that passed this screen in 2024.

**Matching.** A later eligible day counts if its best product shares a relative orbit and falls within 30 circular calendar days of any eligible earlier labelled pass, mapping both dates to a leap year. This yields 232 days but at most 145 pairs without reusing either date. Requiring the same platform reduces these to 151 and 116. The last column uses the any-platform rule plus wind on *both* dates from the same ERA5 grid. Require speeds above 0.5 m/s, difference at most 1 m/s and headings within 45°. Only 110 days qualify. Median absolute discrepancies with listed wind speeds on linked earlier passes are 0.87, 0.97 and 0.77 m/s. None of these similarities establishes equal detectability.

## Why brightness and contrast are weak evidence

Use the 20 m pixel containing the archive source point. The primary screen requires sun elevation at least 20°, the centre pixel, at least 90% of 21 × 21 central pixels and 80% of 101 × 101 pixels to pass. A pixel passes if its scene class is vegetation or nonvegetated land (4 or 5) with B11 and B12 both above 0.04 after applying scale 0.0001 and offset −0.1. When no central pixels have the land classes, skip SWIR downloads. Blank whole-window counts then mean unmeasured.

Link by satellite, datatake timestamp, orbit and grid, allowing processing and baseline changes. Use one winner per product key and separately one per UTC day, preferring the mask pass, centre, inner and outer usable counts, whole land count, sun elevation and scene ID, in descending order. Dates with no acquisition have no record. For weather use the catalogued granule time rounded to the nearest hour UTC and 10 m wind from the nearest quarter-degree ERA5 grid point.

The exploratory score subtracts the same-orbit temporal median of log(B11/B12) at each pixel, excluding the target day. Require at least five valid reference days. Search 16 directions in 22.5° steps over 40–320 m. For forward distance d pixels, compare a strip of half-width 1.25 + 0.15d with two flanks each half as wide as the full central strip, leaving a half-pixel gap. Require 80% coverage in each region and 12 valid directions. Maximize strip mean minus the average of the two flank means. Repeat at eight offsets roughly 500 m away and require six scorable offsets. All these calculations are dimensionless. Overlapping regions and terrain differences limit the controls.

For an exploratory threshold use the nearest-rank 95th percentile of displaced maxima on earlier scorable day winners at the same location. Count strict exceedances. The table uses the pooled background, which includes later imagery and cannot be deployed in real time.

| Source | Linked earlier positive passes | Other earlier dates¹ | Later dates | Later displaced scores |
|---|---:|---:|---:|---:|
| Algeria | 36/98 | 4/19 | 7/120 | 47/957 |
| Yemen | 1/31 | 3/32 | 2/86 | 11/685 |
| Turkmenistan 406 | 12/22 | 1/40 | 1/45 | 8/360 |

¹ Excludes a day if another eligible product that day was a linked positive. Unlisted dates can contain undetected or unreported plumes. These fractions are not estimates of false-positive rates. Only 49 of 151 linked earlier positives exceed the cut. Thresholds from the later half of the earlier period catch 32/49, 2/11 and 0/1 in the first half. Repeat with period-specific reference images using the commands below. The listed wind and score heading differ by at most 45° on 73/97, 17/30 and 14/22 earlier passes with usable reported wind. Winds can enter the original screening.

This calculation uses reprocessed L2A surface reflectance. [Varon et al.](https://amt.copernicus.org/articles/14/2771/2021/) describe a methane retrieval using top-of-atmosphere data. The [UNEP protocol, pp. 23–25](https://wedocs.unep.org/server/api/core/bitstreams/5b3a6bcb-6572-4230-89f3-470b5b849d56/content#page=23) addresses background, artefacts, winds and expert review. Our scan lacks that validation. An independent AI reconstruction reproduced the original three cases' eligibility and matches from cached arrays, recomputed 18 pooled scores and checked 149 wind comparisons. This does not constitute independent physical validation.

## Recount offline

From this folder with Python 3.11 or later, use the committed [scene inventory](scenes.csv), [derived contrasts](scores.csv) and [weather subset](weather.csv). These commands need only the standard library.

```sh
python3 coverage.py scenes.csv weather.csv
python3 diagnostic.py scenes.csv scores.csv
python3 shortlist.py scenes.csv scores.csv
```

To reconstruct windows from [the dated archive](../README.md#reproduce), use a private, empty cache. Software used here was Python 3.14, numpy 2.4.4, pyproj 3.8.0, requests 2.33.1 and tifffile 2026.12.12. The catalog can change. Use one reader at a time. The three groups take several hours. The reader reuses completed files on resumption and stops on a rate limit. The output steps require unused filenames.

```sh
archive=/path/to/mars.zip
cache=$(mktemp -d)
python3 collect.py "$archive" "$cache" --site DZA_S_012 --site YEM_S_004 --site TKM_S_406
python3 collect.py "$archive" "$cache" --site TKM_S_053
python3 collect.py "$archive" "$cache" --site LBY_S_101
python3 screen.py "$archive" "$cache" "$cache/scenes.csv"
python3 contrast.py "$archive" "$cache" "$cache/scenes.csv" "$cache/scores.csv"
python3 wind.py "$archive" "$cache" "$cache/weather.csv"
```

**Contains modified Copernicus Sentinel data 2023–2026.** [Earth Search](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a) via [Element 84 on AWS](https://registry.opendata.aws/sentinel-2-l2a-cogs/) provides [Sentinel-2 L2A](https://sentiwiki.copernicus.eu/web/s2-products). Case selection, filtering, linkage and summaries adapt UNEP IMEO [MARS](https://methanedata.unep.org/dict-mars-plumes) under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

Wind data via [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api), [Zippenfenig](https://doi.org/10.5281/ZENODO.7970649), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), selected and matched by hour with derived differences. The free service has [noncommercial access terms](https://open-meteo.com/en/terms). Generated using modified Copernicus Climate Change Service information [ERA5, Hersbach et al.](https://doi.org/10.24381/cds.adbb2d47), accessed December 2026. Neither the European Commission nor ECMWF is responsible for use of this information.
