# P-DAIRY · Which passes actually bracket a digester project?

**Four candidate sites have a clear pass on both sides of a reported project completion. All four comparisons use the same two Kings County dates.** No livestock plumes were detected on either date at any of the 20 dairies observed both times. The comparison cannot distinguish a repair or a change in digester performance.

## Three dates that can differ

The [California dairy database](https://ww2.arb.ca.gov/california-dairy-livestock-database-cadd) (CADD) includes projected operating years. Its [technical description](https://ww2.arb.ca.gov/sites/default/files/2026-06/Technical_Documentation_v2.0.0_Final.pdf#page=6), printed pages 5 and 16–17, explains how the state used project completion and other records. The [CDFA grant report](https://www.cdfa.ca.gov/oefi/DDRDP/docs/DDRDP_Project_Level_Data.pdf#page=5) retrieved for this check is dated 15 October 2026. The [LCFS pathway table](https://ww2.arb.ca.gov/resources/documents/lcfs-pathway-certified-carbon-intensities) is dated 9 December 2026. A pathway can cover multiple dairies. Actual operating state at overpass remains unknown.

* The [earlier study](DAIRY_DIGESTERS.md) identified 13 possible additional dairies on 12 pathways certified in July–December 2026. CADD 11474 and 11686 disagree with the pathway city. Keeping all candidates gives 20 clear passes before certification, six after, zero detections. Four dairies have observations on both sides, all in Tulare County. Excluding the two uncertain matches leaves the same four.
* Of 36 sites in the earlier study's later or unknown group, **14 had at least two clear dates**. The [project crosswalk](dairy_milestones.csv) retains ten past completions with a matching name or project description, city and county, and 100% reported disbursement. One further project has a future date, one has a city conflict and two lack a confirmed completed project. The grant report revises the apparent year at six of the ten included sites. These are candidate links, established by reading project names and locations without a common project identifier.
* Seven included projects also have matching pathway records. The reported completions precede certification by **652, 666, 682, 702, 702, 719 and 743 days**. Seven clear observations lie between those milestones. Treating certification as the start would label all seven as pre-project.

| CADD ID | Reported completion | Earlier clear pass | Later clear pass |
|---|---|---|---|
| 10080 | 11 Dec 2024 | 15 Oct 2024 | 6 Nov 2026 |
| 10267 | 30 Oct 2024 | 15 Oct 2024 | 6 Nov 2026 |
| 10608 | 20 Nov 2024 | 15 Oct 2024 | 6 Nov 2026 |
| 11675 | 10 Dec 2024 | 15 Oct 2024 | 6 Nov 2026 |

The other 16 sites observed on both dates are 13 without a listed digester and three in the older group. The [revised scenes](DAIRY_VERSIONS.md) retain all 20. Their reported 50% detection rates (POD50) are 120.9 and 118.9 kg CH₄/h. The original table had a blank and 120.0. Across that original sample, 11 of 24 detections with both rates have estimated flux below POD50. The updated count is 13 of 38. A zero records no assigned plume under the [1 km rule](DAIRY_DIGESTERS.md#data-and-definitions). It cannot establish zero methane flux.

## Does the comparison among older dairies depend on pairing?

For comparison with the [revised results](DAIRY_VERSIONS.md#sensitivity-to-pairing), use the earlier study's 288 clear passes at digester dairies and 890 at dairies without a listed digester. Pair only within the same date and county, with matching recorded cloud share and POD50 field (including joint missingness). Require the larger mature herd to be at most the listed multiple of the smaller herd. Compare two questions.

* **Pass** — match each site-date at most once. Dairies may be matched again on other dates.
* **Site** — match each dairy once, average the detection difference over **all** its qualifying dates shared with its partner, then give every pair equal weight.

Maximize the number of pairs. The first range covers every resulting matching. The second also requires the minimum total absolute herd difference in cows. Negative values mean fewer detections with digesters, in percentage points. The extremes deliberately use the outcomes to expose sensitivity. They are neither sampling intervals nor causal effects.

| Unit | Herd ratio limit | Pairs | All maximum matchings | Also closest in herd size |
|---|---:|---:|---:|---:|
| Pass | 1.25 | 166 | −11.45 to −1.20 | −7.83 |
| Site | 1.10 | 49 | −23.64 to −2.09 | −11.22 to −9.18 |
| Site | 1.25 | 64 | −19.66 to +4.26 | −12.59 to −4.85 |
| Site | 1.50 | 80 | −16.67 to +7.08 | −10.10 to +2.19 |

With a 1.25 limit the closest 64-pair matches have a combined herd gap of 17,969 cows. The range stays negative after dropping 11 November 2026 (−5.37 to −4.80 points), requiring a reported POD50 (−11.21 to −6.90), or dropping all candidate LCFS matches (−10.38 to −5.18). With a 1.50 limit even equally close matches can disagree in sign. These comparisons change the sampled population. The [full results](dairy_matching.csv) also include the 1.20 limit.

**Verification.** Convert each edge's mean detection difference to integer units using the least common multiple of the shared-date counts. Multiply a one-cow improvement by more than the entire possible range of detection scores and an additional pair by more than the entire herd cost range. Solve for both signs. The [checker](dairy_matching.py) constructs nonnegative integer prices on vertices. Every edge's endpoint prices cover its weight and total prices equal the chosen matching's weight, proving optimality. A separate LP with pair count and herd cost imposed successively reproduced all endpoints for 1.25 and 1.50.

## Reproduce

Use Python with NumPy and SciPy. The [pass snapshot](dairy_passes.csv) derives from Carbon Mapper's [Tanager data](https://carbonmapper.org/data) for non-commercial research and CARB's public records.

~~~sh
cd projects/methane-repairs
python3 dairy_timing.py
python3 dairy_matching.py | cmp - dairy_matching.csv
python3 dairy_timing.py --originals DIRECTORY
~~~

The last check uses Poppler's `pdftotext` and the pinned [CADD workbook](https://ww2.arb.ca.gov/sites/default/files/2025-10/CADD%20v2.0.0.xlsx) as `CADD.xlsx`, [pathways](https://ww2.arb.ca.gov/sites/default/files/classic/fuels/lcfs/fuelpathways/current-pathways_all.xlsx) as `pathways.xlsx` and the CDFA report as `projects.pdf`. The [script](dairy_timing.py) pins hashes because the last two URLs can change. Row numbers count project lines beginning with an award year on each page. The checker verifies dates and locations for the proposed links. It cannot establish physical identity from the names.

This AI analysis establishes no avoided emissions. Seek pass-time operating evidence and historical observations **before** the reported completions. More post-certification passes alone cannot supply the missing baseline.
