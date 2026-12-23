# P-DAIRY · Do revised scene boundaries change the result?

**All 44 detections remain.** Using the latest product for each satellite scene gives 1,227 clear dairy observations at 573 sites. The date- and herd-adjusted detection ratio changes from 0.3699 to 0.3692. The evidence for fewer detections depends more on how dairies are paired than on this correction.

## What changed

The [original pass table](dairy_passes.csv) grouped scenes by time and platform label and kept the first covering product when cloud scores tied. A reprocessed scene can have the same ID under both tan and tan-1. The 300 products in 88 overlapping searches gave 289 time/platform groups but only **172 scene IDs**. The [builder](dairy_digesters.py) now chooses the newest collection for each ID before testing the point against its polygon. An older footprint cannot supply coverage for a newer threshold.

| Original clear observations | Retained | Outside revised polygon | POD50 changed or filled |
|---|---:|---:|---:|
| 599 without a threshold | 586 | 13 | 586 |
| 641 with a threshold | 641 | 0 | 428 |

The median reported POD50 changes from 130.3 kg CH₄/h among the 641 original values to 172.3 among the 1,227 retained observations. The revised middle half is 118.9–233.0. Of 38 detections with fully quantified plume rates, 13 have estimates below POD50. This is a probability reference. The [public catalog check](BLIND_TEST.md) explains why a missing match cannot establish a rate below it.

The four [project-completion comparisons](DAIRY_TIMING.md) and all 16 other Kings dairies on both dates remain. POD50 is 120.9 on 15 October 2024 and 118.9 on 6 November 2026. All 40 observations have no assigned detection.

## Sensitivity to pairing

| Group | Sites | Detections / clear observations |
|---|---:|---:|
| Listed by 2023, no shutdown | 96 | 15 / 286 |
| No listed digester | 442 | 29 / 881 |
| Later or uncertain | 35 | 0 / 60 |

The first two groups give a Mantel–Haenszel ratio of 0.37 (dairy bootstrap 95% interval 0.13–0.81), a date-conditional odds ratio of 0.27 (0.08–0.82) and a detected-flux ratio of 0.46 (0.21–0.89). On 11 November 2026 alone there were 23 of 44 detections. Removing one comparison scene at a time gives adjusted ratios from 0.29 to 0.44.

The [matching procedure](DAIRY_TIMING.md#does-the-comparison-among-older-dairies-depend-on-pairing) pairs sites at most once within county, using all shared qualifying dates. Here matching date, cloud and POD50 identify a single scene in every case. Entries are detection differences in percentage points, older digester minus unlisted. These are attainable matching ranges, separate from sampling uncertainty.

| Largest herd ratio | Pairs | All maximum matchings | Also minimum total herd gap |
|---:|---:|---:|---:|
| 1.10 | 48 | −24.13 to −2.08 | −12.50 to −10.42 |
| 1.25 | 63 | −19.84 to +3.04 | −12.40 to −6.35 |
| 1.50 | 79 | −16.88 to +7.59 | −10.23 to +1.37 |

At 1.25, after removing any one of the 50 comparison scenes and rematching, even the largest difference among closest matches stays negative (at most −4.84 points). At 1.50, 48 of 50 omissions admit a nonnegative result. The larger tolerance also changes which dairies can be compared. Neither design identifies the effect of installing a digester.

## Reproduce

From this folder, use Python 3.11 or later with NumPy and SciPy. The first command needs only the [53-row crosswalk](dairy_scenes.csv) and the original table. The second downloads missing original inputs to a separate directory with curl. Omit --fetch to verify an existing cache. The third repeats the bootstrap, logit and permutation checks.

~~~sh
python3 dairy_versions.py
python3 dairy_versions.py --raw /tmp/rgw-dairy --fetch
python3 dairy_digesters.py stats --passes /tmp/rgw-dairy/passes_latest.csv
~~~

[Rebuild script](dairy_versions.py) · [Public data reader](tanager_public.py) · [Matching solver and exact checks](dairy_matching.py). The crosswalk identifies each original clear scene by day, cloud and old threshold. The outside column lists existing CADD IDs to drop for that scene. Applying the crosswalk reproduces every retained clear row from a separate rebuild. The full original and revised tables, including cloudy observations and other facilities, have 3,223 and 3,191 rows. The script checks the former byte for byte and the latter by SHA-256.

The 22 December 2026 [Carbon Mapper](https://carbonmapper.org/data) snapshot through 20 November contains 58 livestock plumes. The additional one is 1,587 m from the nearest of 2,115 [CADD](https://ww2.arb.ca.gov/california-dairy-livestock-database-cadd) points, beyond the largest tested radius. Changing public files can break exact replay. Non-commercial research, AI analysis without independent human review. The next evidence needed is operating state at the time of a pass and more observations before confirmed starts.
