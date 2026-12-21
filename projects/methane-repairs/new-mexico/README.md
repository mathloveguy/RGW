# Do New Mexico release reports cluster on methane plume dates?

**21 December 2026 · Permian Basin.** Yes, especially on the day of detection. Use that date to prioritize operator log checks. A nearby report alone cannot identify the emitting equipment or confirm that a repair worked.

The [original comparison](../RECORDS.md) shifted locations roughly 3 km, often away from facilities. Here each first-detection point stays fixed. We shift the date by one, two, three and four weeks in each direction, keeping weekday fixed. We require all nine windows to fit the report period. This leaves 185 sources first seen on 31 dates from 4 October 2024 to 22 May 2026.

| Reports within 250 m | First detection | Mean across eight shifts | Difference in percentage points, 95% bootstrap range |
|---|---:|---:|---:|
| Gas within ±3 days | 24 | 16.00 | +4.32 (+0.07 to +8.46) |
| Gas on the same day | 20 | 7.13 | +6.96 (+2.32 to +12.06) |
| Flared gas within ±3 days | 18 | 13.88 | +2.23 (−1.32 to +5.50) |
| Flared gas on the same day | 14 | 5.63 | +4.53 (+0.89 to +8.24) |
| Gas on the same day, C129 only | 19 | 6.25 | +6.89 (+2.48 to +11.71) |

[All shifts](shifted.csv) count each source once per window. Restricting each report to its nearest eligible point leaves 19 same-day gas matches versus 6.75. Within ±3 days the fixed-location ratio is 1.5, far below the earlier spatial ratio of 24 at 250 m. The flaring-only result depends on window width.

A [second comparison](quiet.csv) uses actual clear passes at the same points without a detected plume at least seven days from first detection. For 118 sources with a clear first detection and such a comparison, 11 had a same-day gas report. Summing each source’s average report frequency across its comparison passes (483 total) gives 2.63. The ±3-day difference was +6.09 points. Before-only and after-only comparisons each include zero in their bootstrap range and use different subsets.

### What the records mean

* [Public New Mexico OCD records via FracTracker](https://services.arcgis.com/jDGuO8tYggdCCnUJ/arcgis/rest/services/New_Mexico_Gaseous_Oil_and_Gas_Releases/FeatureServer/0) cover 1 August 2024 to 29 June 2026 in the query. Of 65,901 rows, 62,094 are labeled C129, 3,548 OCD Spills and 259 C141. Gas means `Spill_Material` of Flared Gas (64,749) or Natural Gas (903). The gas series excludes 249 carbon dioxide rows. An incident date can precede filing. Late reports and incomplete coverage remain possible.
* [OCD’s C-129 guidance, Q1](https://www.emnrd.nm.gov/ocd/wp-content/uploads/sites/6/5-21-21NOTICEWasteRuleC129NGMPFinalForms.pdf#page=2) describes volume and duration or malfunction thresholds and daily reporting for continuous operations. Several reports may cover one episode. An [amended filing](https://ocdimage.emnrd.nm.gov/Imaging/FileStore/santafe/nf/20250630/nAPP2518138023_06_30_2025_10_44_54.pdf) shows a 00:01–23:59 span but only 18 cumulative hours. This example illustrates the timing problem without linking it to any plume. Only six points had maintenance-coded gas reports within ±3 days, counting scheduled, emergency and general maintenance. Those causes do not establish a completed repair, and a flared volume alone cannot measure unburned methane. For confirmation, check [incident files](https://ocdimage.emnrd.nm.gov/imaging/IncidentFileCriteria.aspx) for amendments and seek operating state, flare status and corrective actions at overpass time.
* For [Tanager STAC](https://api.carbonmapper.org/api/v1/stac/) we use the [20 December refresh](../DURATION.md), which expanded the scored Permian sample from 700 to 755. We group sector 1B2 chronologically within 150 m of the nearest first plume and require a later pass through 11 November 2026 with scene cloud below 25%. The [full overlap](observed.csv) has 202 first detections on 34 days from 4 October 2024 to 23 June 2026, versus 181 sources in the earlier snapshot. One of the 24 sources with a gas report within ±3 days recurred on the next clear pass, versus 24 of the other 178.
* Uncertainty uses 10,000 bootstrap draws of first dates with all their sources together. The denominator is the resampled source count. These exploratory ranges omit dependence across dates, targeting, unknown reporting delays and multiple comparisons. Selection requires a detection and follow-up. Quiet passes may miss emissions. No effect of notification, repair or avoided mass is estimated.

### Reproduce

Run from here with Python 3 and curl. The analysis used the 20 December catalog cache and 21 December incident extract. The public download skips existing inputs. Live revisions may change results.

```sh
work=$(mktemp -d)
python3 -B fetch.py "$work"
python3 -B timing.py "$work" "$work/nm_permian_releases.json" "$work/results"
```

[Snapshot hashes](inputs.sha256) cover the compact source extracts only. Data by Carbon Mapper® under [non-commercial terms and attribution requirements](https://carbonmapper.org/terms), which also apply to derived data. AI-assisted check without independent review.
