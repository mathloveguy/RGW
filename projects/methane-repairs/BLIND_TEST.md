# P-BLIND · Does a Tanager detection imply a public plume record?

**None of the 31 Carbon Mapper detections in the 2025 blind test had a public Tanager methane plume within 5 km on the same day.** Fifteen had a clear public scene and a metered release at or above its reported 50% detection rate (POD50). The experiment establishes detections under the test protocol. It leaves the probability of a public match at a working facility unknown.

## Two outcomes for the same releases

[Reuland et al., Nature](https://www.nature.com/articles/s41586-026-11115-0) report 45 Carbon Mapper opportunities on Tanager-1 in phases 1–4. The [Figure 2 source data](https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-026-11115-0/MediaObjects/41586_2026_11115_MOESM5_ESM.xlsx) give 31 true positives, five true negatives, five cloudy cases and four with no tasking or imagery. The [Figure 1 source data](https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-026-11115-0/MediaObjects/41586_2026_11115_MOESM4_ESM.xlsx) identify those 31 positives. Restrict to team CarbonMapper so a second team's assessments of the same releases add no trials.

The 31 mean rates match [Frances Reuland et al., Stanford Digital Repository, v20](https://purl.stanford.edu/qh001qt3946) to within 10⁻⁹ kg/h. They span 49.55–1,007.99 kg/h. Counts by phase are 6, 10, 9 and 6, also found in [supplementary table S5](https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-026-11115-0/MediaObjects/41586_2026_11115_MOESM1_ESM.pdf).

| Selection among the 31 reported detections | Releases | Public matches |
|---|---:|---:|
| Public L2B scene contains release point on the UTC date | 26 | 0 |
| Also under 25% scene cloud | 17 | 0 |
| Clear, mean ≥ POD50 | 15 | 0 |
| Clear, lower 95% confidence endpoint ≥ POD50 | 14 | 0 |
| Clear, mean ≥ 2 × POD50 | 11 | 0 |
| Clear, mean ≥ 5 × POD50 | 7 | 0 |

The 26 scene timestamps differ from the Stanford test times by −31 to +97 seconds. Five releases have no matching public scene. Those five add no evidence about performance **given** a scene. These rows select on a reported detection, so none estimates detection probability.

The check covered the [public plume CSV](https://api.carbonmapper.org/api/v1/catalog/plume-csv?plume_gas=CH4&instrument=tan&limit=50000) across all sectors, regardless of quantification. It contained 20,483 Tanager methane records, 8,643 in 2025 across all 12 months. A separate query of the [same provider's STAC catalog](https://api.carbonmapper.org/api/v1/stac/search) for all eight L4A collections gave the same nearest plume for the year, 9.219 km away in a 16 December test scene. A missing observation can arise at several stages, including the choice of which releases enter a public product. The records do not establish why these releases were absent. A research release may be treated differently from an operating site.

## What changes in the duration argument

In [Lemma 1](DURATION.md#1-a-cap-from-the-pass-record), let *d* be a lower bound on the probability of a published, correctly matched record on a covered pass at or above POD50. If the field detection probability is at least *p* and the conditional probability of publication and matching given detection is at least *b*, their product *pb* suffices. No independence between those steps is needed. Using *d* = 0.5 from *p* = 0.5 alone leaves the second step unjustified.

The 45-day calculation gives at most min(45, 45R/d) days under the timing and transfer assumptions of the [duration study](DURATION.md). To allow a value *T*, the assumed floor must satisfy *d* ≤ 45R/T. The two columns use the longest and shortest 20-year equivalents of the 18,000-car figure, 14.67 and 11.73 days. Each rate is applied to the whole window as a scenario.

| Rate used for R | All equivalents fit through d | No equivalent fits above d |
|---|---:|---:|
| Original first detections after a week, 68/644 | 0.324 | 0.405 |
| 20 December first detections after a week, 69/699 | 0.303 | 0.379 |
| Same, upper endpoint of the 95% binomial interval | 0.378 | 0.473 |
| 20 December all detection days, 22–60 day gap, 34/181 | 0.576 | 0.721 |

At the later 8–21 day all-detection rate (17/103), concluding that a majority are below POD50 requires *d* > 0.330 at the point estimate and > 0.502 at the upper endpoint. The 8–21 day bin also extends well past a 7–11 day notice. None of these thresholds measures what would have happened to a particular repaired leak. [Spatial matching](SHIFTED_CONTROL.md) adds a separate uncertainty.

## Reproduce

Run from this folder with Python 3.11 or later. The first command checks the [derived indicators](blind_test.csv) and recomputes the thresholds. The second reads original files from a separate directory, downloading missing files with curl. Omit --fetch to work offline.

~~~sh
python3 blind_test.py
python3 blind_test.py --raw /tmp/rgw-blind --fetch
~~~

[Code](blind_test.py) · [Public data reader](tanager_public.py). The script checks the two workbook hashes, verifies all 39 Stanford phase 1–4 Tanager summary files against the repository metadata, and compares all release flags. It queries 2025 over ±0.03° for scenes and ±0.12° for plumes, keeps the latest version of each ID and tests the actual scene polygon. A blank means no matched scene. The plume CSV SHA-256 on 22 December 2026 was `c7b270ddcd6499700cbf28cb0cd01220426581be49828dfd3e5726999781b1e4`. Live records can change.

Derived from [Carbon Mapper](https://carbonmapper.org/data) for non-commercial research and from the [Stanford dataset](https://doi.org/10.25740/qh001qt3946) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The joins and classifications are AI analysis without independent human review. The next useful check needs observations of ordinary operating sites with independently known emission state and a record of eligibility for public release.
