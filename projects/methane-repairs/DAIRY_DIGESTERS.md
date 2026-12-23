# Do California dairies with digesters show fewer satellite methane plumes?

**P-DAIRY · California dairies · Tanager passes September 2024 – November 2026.** On the same acquisition dates and at the same herd size, dairies with an operating anaerobic digester showed a detectable methane plume on fewer clear Tanager passes than dairies without one. The Mantel–Haenszel ratio is **0.37** (dairy-cluster bootstrap 95% interval 0.13–0.78), an exact conditional logit by date with continuous herd size gives an odds ratio of **0.27** (0.08–0.69), and a dairy-level permutation gives p = 0.047. Digester dairies are not plume-free: **15 of 288 clear passes** at 97 digester dairies showed a plume, and the plumes they emitted at those pass times already add up to **27–31% of the manure methane CARB's inventory assigns to digester dairies**. The detected flux at digester dairies is **0.46** (0.20–0.89) of that at same-date, same-size dairies without digesters. CARB's inventory factors imply 0.25. The point estimates suggest a larger detectable share at digester dairies if the inventory's 75% cut holds. The interval includes equal detectability.

**22 December check.** [Revised footprints](DAIRY_VERSIONS.md) retain 1,227 clear observations and all 44 detections. The adjusted ratio remains 0.37. [Matching sensitivities and project timing](DAIRY_TIMING.md) limit causal interpretation. The tables below retain the original snapshot.

AI-authored analysis (Claude, Anthropic) of public data downloaded on 21 December 2026, with an independent second method (conditional logit) and sensitivity runs. Not independently reviewed by a person. It establishes no avoided mass, adoption or regulatory effect. Checker: [`dairy_digesters.py`](dairy_digesters.py); derived pass table: [`dairy_passes.csv`](dairy_passes.csv).

## Why this question

Dairy and livestock operations emit more than half of California's methane. [SB 1383](https://ww2.arb.ca.gov/sites/default/files/2026-03/sb1383_informationsolicitation_3_4_2026.pdf) requires a 40% cut below 2013 by 2030, and CARB estimates the sector must still find at least 4 MMTCO₂e a year. Board Resolution 24-14 directs staff to plan a livestock methane regulation, with rule development beginning in 2025, Board consideration by 2028 and possible implementation from 2030. CARB's January 2026 information solicitation (comments closed 29 May 2026) asks what role remote sensing can play in tracking progress (question 6). Anaerobic digesters, funded by CDFA's DDRDP and credited under the Low Carbon Fuel Standard, are the main measure so far.

CARB's [January 2026 summary of airborne plume imaging at dairies](https://ww2.arb.ca.gov/sites/default/files/2026-01/Dairy%20Summary%20Report_FINAL.pdf) analysed 4,240 airborne facility observations from 2016–2024. It counts plumes at dairies with digesters but not observations by digester status, so it gives no detection rate for either group. It expects a better evaluation of plumes at operating digesters to be possible "once regular observations are made with satellites" (p. 12). Carbon Mapper's public Tanager catalog now supplies those regular observations, including passes without a plume. Two peer-reviewed studies are the best existing comparison. [Valdez et al. (2026, ERL, CC BY 4.0)](https://doi.org/10.1088/1748-9326/ae4fe4) followed 98 dairies with airborne imaging before, during and after installation (2016–2024): point-source emissions fell from 91 ± 9 to 68 ± 9 kg CH₄/h, digesters became the main post-installation source (47% of plumes) and construction raised emissions. [Rodriguez et al. (2025, GCB Bioenergy, CC BY 4.0)](https://doi.org/10.1111/gcbb.70047) measured one dairy's liquid-manure complex from a mobile platform across nine campaigns and found an 82% ± 16% reduction. This note adds a different design: a later instrument, all clear passes including those without a plume, and same-date, same-size controls across 541 dairies.

## Data and definitions

| Input | Source | Use |
|---|---|---|
| Tanager CH₄ plumes | [Carbon Mapper plume CSV](https://api.carbonmapper.org/api/v1/catalog/plume-csv?plume_gas=CH4&instrument=tan&limit=50000) (non-commercial terms, attribution) | 395 California plumes to 20 Nov 2026, 57 in the livestock sector (4B) |
| Tanager scene footprints | Carbon Mapper STAC `l2b-ch4-mfa-v3…v3g`, 88 half-degree tiles over the Central Valley | 289 original time/platform groups; scene cloud share; `cm:pod` 50% detection rate |
| Dairies, herds, digesters | CARB [CADD v2.0.0](https://ww2.arb.ca.gov/california-dairy-livestock-database-cadd) (October 2025; data through 2023) | 2,115 facility points, latest herd year, 174 digester records with operational and shutdown years |
| LCFS dairy pathways | CARB `current-pathways_all.xlsx` (downloaded 21 Dec 2026) | Cross-check of CADD's digester table |

A **pass** is one CADD facility on one UTC date inside at least one Tanager scene polygon. It is **clear** when the least cloudy covering scene has under 25% cloud, the convention of [`duration_catalog.py`](duration_catalog.py). A pass is a **detection** when a 4B plume of that date lies within 1,000 m of the facility and that facility is the plume's nearest CADD point. Only facilities CADD labels as dairies with milk or dry cows count. **Digester** dairies have a CADD operational year of 2023 or earlier and no shutdown year, used as a proxy for operating status during the study. **None** means the dairy is absent from CADD's digester table. Dairies with a digester starting in 2024 or later, or under construction, are reported separately (**later**). The main statistic compares each group's detections with an expectation built from the detection share of all clear passes in the same acquisition date and herd-size cell (under 1,000, 1,000–2,000, 2,000–3,500, and 3,500 or more milk and dry cows).

## Results

1,240 clear passes cover 577 dairies. 44 of them show a plume.

| Group | Dairies | Clear passes | Passes with a plume | Share (95% CP) | Expected from date × herd cells | Observed / expected |
|---|---|---|---|---|---|---|
| Digester | 97 | 288 | 15 | 5.2% (2.9–8.4%) | 20.3 | **0.74** |
| None | 444 | 890 | 29 | 3.3% (2.2–4.6%) | 22.5 | **1.29** |
| Later | 36 | 62 | 0 | 0.0% (0.0–5.8%) | 1.3 | 0.00 |

The raw shares point the other way because digesters sit on the largest dairies and plume detection rises steeply with herd size (odds ratio 10.3 per e-fold of herd in the conditional logit). Within herd strata the digester dairies show fewer plumes:

| Milk and dry cows | Digester: plumes / clear passes (dairies) | None: plumes / clear passes (dairies) |
|---|---|---|
| Under 1,000 | 0 / 1 (1) | 1 / 342 (212) |
| 1,000–2,000 | 0 / 45 (15) | 4 / 341 (151) |
| 2,000–3,500 | 3 / 104 (38) | 18 / 163 (63) |
| 3,500 or more | 12 / 138 (43) | 6 / 44 (18) |

| Estimate, digester versus none | Value | 95% interval or test |
|---|---|---|
| Mantel–Haenszel ratio of detection shares over date × herd cells | **0.37** | 0.13–0.78 (dairy-cluster bootstrap within group × herd stratum) |
| Observed minus expected detections at digester dairies | −5.28 | p = 0.047, two-sided, digester label permuted across dairies within herd strata |
| Conditional logit by date, digester odds ratio (with log herd size) | **0.27** | 0.08–0.69 (400 dairy-cluster bootstraps; 0.8% of draws ≥ 1) |
| Detected-flux ratio, expectation per pass in date × herd cells | **0.46** | 0.20–0.89 |
| Detected-flux ratio, expectation per milk cow in date × herd cells | 0.43 | 0.20–0.81 |

**Sensitivity.** Every variant keeps the direction. The ratio ranges 0.31–0.45 and the permutation p 0.04–0.11.

| Variant | Digester | None | Mantel–Haenszel | Flux ratio | Permutation p |
|---|---|---|---|---|---|
| Main (1,000 m, cloud < 25%) | 15 / 288 | 29 / 890 | 0.37 | 0.46 | 0.047 |
| 600 m radius | 9 / 288 | 17 / 890 | 0.31 | 0.27 | 0.060 |
| 1,500 m radius | 15 / 288 | 29 / 890 | 0.37 | 0.46 | 0.052 |
| Cloud < 50% | 22 / 417 | 31 / 1,184 | 0.45 | 0.59 | 0.109 |
| Any cloud | 23 / 472 | 32 / 1,294 | 0.45 | 0.59 | 0.102 |
| LCFS-matched dairies certified before 2025 moved to digester, later ones dropped | 16 / 301 | 28 / 851 | 0.41 | 0.50 | 0.068 |
| All LCFS-matched dairies dropped | 15 / 288 | 28 / 851 | 0.38 | 0.47 | 0.042 |

Leaving out any one of the four dates with most detections gives 0.29–0.44. Without 11 November 2026, which holds 23 of the 44 detections, the ratio is 0.44. The 36 dairies whose digesters started in 2024 or later show no plume on 62 clear passes against 1.3 expected. That is too few to test the construction spike Valdez et al. report.

## Checks

- **Coverage.** All 57 livestock plumes lie inside a Tanager scene polygon of the same date, and all 56 plume facility-days fall on a covered date. Because every comparison conditions on the acquisition date, passes at both kinds of dairy share the acquisition's season, overpass time and broad weather.
- **Attribution.** The nearest CADD point is a median of about 500 m from the plume origin (116–997 m). Moving every livestock plume 5 km in eight directions puts 29.8% within 1,000 m of some CADD facility and 14.0% within 600 m, against 100% unshifted. Eight of 57 plumes have a second facility within 1.5 times the nearest distance, and none of those eight pairs differ in digester status. Within twice the distance, one plume's nearest facility has a digester and its second does not.
- **Sector labels.** Only two California plumes outside sector 4B fall within 1,000 m of a CADD facility. One, labeled "Other", lies 359 m from a digester dairy on 11 November 2026. Counting it as a detection moves the conditional-logit odds ratio from 0.27 to 0.30.
- **Missing digesters in CADD.** CADD's digester table draws on DDRDP, AgSTAR and LCFS pathways to March 2025. A hand review of CARB's LCFS dairy pathways gives 17 possible links outside that table. Among them, South Corner Dairy (CADD 10898, pathway B060002, certified June 2024) and Avenue 128 Dairy (10928, B054302, September 2024) match by name and city, Blue Moon Farms (10352, B012703, 2020) by name with its upgrader in the same county, and a Sousa Dairy (11005, B009805) is ambiguous among several Sousa dairies. Thirteen other candidate links correspond to 12 pathways certified in July–December 2026. [Two have conflicting cities](DAIRY_TIMING.md). One of the 29 no-digester detections falls at one of these dairies. Both treatments are in the sensitivity table. Five name hits were rejected for a county mismatch or a false match.
- **Independent second method.** The permutation statistic and the Mantel–Haenszel ratio share the date × herd-cell expectation. The conditional logit removes each date's intercept exactly (Gail–Lubin–Rubinstein recursion) and uses continuous herd size, so it does not depend on the strata. It agrees.

## What the plumes imply about digester performance

**Visibility of large releases.** [Lemma 1](DURATION.md#1-a-cap-from-the-pass-record) requires independent timing and at least a one-half probability of a **published and assigned** hit for each source at or above the scene's 50% detection rate (POD50) to use a factor of two. With those assumptions the original 15/288 gives an upper estimate of 10.4% of clear passes above that reference. A [blind test](BLIND_TEST.md) cannot establish this public match probability. Of the 288 observations, 137 lacked a reported POD50. [Reprocessing](DAIRY_VERSIONS.md) resolves the missing values for retained passes. Detected rates can also fall below POD50.

**A floor on the mean.** Passes without a plume contribute at least zero, so the detected flux divided by all clear passes is a lower bound on mean emission at pass times, if the plume quantification is unbiased. CARB's report gives inventory factors of about 8.3 tCO₂e per cow-year without a digester and 2.1 with one (2024 inventory, AR4 GWP 25), or 37.9 and 9.6 g CH₄/h per milk cow.

| Group | Herd | Clear passes | Floor per pass (kg CH₄/h) | Inventory per pass (kg CH₄/h) | Floor / inventory |
|---|---|---|---|---|---|
| Digester | All | 288 | 9.5 (bootstrap 3.6–17.2) | 30.8 | **0.31** (0.27 per milk and dry cow) |
| Digester | 3,500 or more | 138 | 17.1 | 42.2 | 0.41 |
| None | All | 890 | 7.0 | 49.6 | 0.14 |
| None | 3,500 or more | 44 | 32.6 | 163.9 | 0.20 |

No group's floor exceeds the inventory, so the plume record does not contradict CARB's factors. It does constrain them. Detectable bursts alone account for about 27–31% of the manure methane the inventory assigns to a digester dairy, twice the share at dairies without digesters. If the inventory residual is right, the rest of that manure methane, from uncovered storage, solids and smaller leaks, must fit in the remaining 70%. Enteric methane lies outside these manure factors. Any of it inside a detected plume would make the comparison more favourable to the inventory.

**The 75% cut.** If digesters cut emissions to the inventory's 25.3% and the detectable share of emissions were the same with and without a digester, the date- and herd-matched detected-flux ratio would be about 0.25. Tanager gives 0.46 (0.20–0.89) per pass and 0.43 (0.20–0.81) per milk cow. Either digester dairies emit a larger share of their methane in detectable concentrated releases, CARB's stated explanation, or their total emissions are higher than the inventory residual. Plume data alone cannot separate the two, and the lower ends of the intervals still allow equal detectability. The direction matches Valdez et al., where digesters became the dominant post-installation plume source.

**Repeat sources.** Five dairies showed a plume on two or more clear passes. One digester dairy with about 4,700 milk cows showed plumes of 383 and 428 kg/h on two of five clear passes in August and October 2025. Its per-pass floor, 162 kg/h, is 3.6 times the inventory value for that herd with a digester and close to the 177 kg/h assigned without one. One dairy without a digester, also about 4,500 milk cows, showed plumes on all three of its clear passes. Its floor, 289 kg/h, is 1.7 times the inventory's lagoon value, in the direction Rodriguez et al. report for their measured dairy before its digester. Three to five passes per dairy cannot estimate a dairy's mean. These are leads for a notification program such as the one CARB describes, not facility estimates. This note does not name the facilities. The pass table carries CADD identifiers for reproduction.

## Can satellites track digester performance for the 2028 rule?

Not yet from plume counts alone. To detect a halving of a 10% per-pass detection share at 80% power needs about 435 independent clear passes per group, and about 906 at a 5% share. The current record holds 288 digester and 890 no-digester clear passes over 2.1 years, and passes at one dairy are correlated. At the present cadence, a statewide check from Tanager alone would take several more years. Faster uses are repeat-detection notices to operators and pairing passes with operating logs, which the same digester programs already require. The satellite's detection rate limits what a pass can show. Tanager found a plume on 3.5% of clear dairy passes, while CARB's airborne surveys found plumes on about 20% of their observations.

## Source comparison: CARB's January 2026 report

- **The 75% reduction.** The report attributes a 75% cut in dairy methane from digesters to Rodriguez et al. (2025) (pp. 5 and 20). The cited study's [abstract](https://doi.org/10.1111/gcbb.70047) reports **82% ± 16%** at **one** dairy's liquid-manure storage complex. The 75% equals CARB's own inventory ratio (1 − 2.1/8.3 = 74.7%), which page 20 calls consistent with Rodriguez. The full text was not accessible (publisher returned 403), so a 75% figure elsewhere in the paper cannot be excluded.
- **Inventory factors.** The report (p. 4) and the solicitation (p. 3) say field studies support CARB's dairy emission factors. The Rodriguez abstract states that its estimated emissions "greatly exceeded those based on inventory calculations" used by CARB, while matching the expected relative reduction.
- **Arithmetic.** The text says 209 plumes were found at facilities with a digester (p. 12). Table 1's column sums to 206 (7 + 19 + 5 + 28 + 15 + 10 + 36 + 86). The other columns sum correctly: 98 flight days, 4,240 observations, 879 plumes, 43 from digesters.

These are factual discrepancies in a public report. They do not change the report's main conclusions.

## Limits

- **Cross-section, not a before-and-after.** Digester dairies may differ from others of the same size in management, region or ownership. Herd strata, continuous herd size and date conditioning remove only part of that.
- **Snapshots.** Tanager passes fall between 18:29 and 20:36 UTC (late morning to early afternoon in California) under clear skies. Clear passes are concentrated in November (408), August (227), October (193) and January (148). 25 of 44 detections fall in November. Dairy methane varies with season, temperature and management. CARB's report rightly cautions against reading annual emissions from single plumes. The comparison holds date fixed and does not need annual means.
- **CADD vintage and coordinates.** Digester years come from DDRDP completion dates, AgSTAR and LCFS records, and herd sizes stop in 2023. CADD points mark facilities, not lagoons or digesters, so a plume within 1,000 m can come from an adjacent operation. The checks above bound that.
- **Quantification.** Six plumes on clear passes have no emission estimate and count as zero flux. Carbon Mapper's stated uncertainty for the 48 quantified California livestock plumes has a median of 40% of the estimate (quartiles 28–55%).
- **Not avoided mass.** No reduction, credit value or adoption is inferred. Inventory per-cow factors may refer to a different cattle base than milk cows. The milk-and-dry-cow alternative is shown.

## What would change the assessment

- More passes before verified operating dates. The [four paired projects](DAIRY_TIMING.md) share only two clear dates. Certification can lag reported completion by nearly two years.
- Operator logs of venting, flaring and maintenance dated to the pass times, which would separate digester releases from lagoon and housing emissions.
- More passes outside the October–November window, and a lower satellite detection rate.
- CARB's own non-public airborne observations split by digester status.

## Reproduce

```
curl -o PLUMES.csv "https://api.carbonmapper.org/api/v1/catalog/plume-csv?plume_gas=CH4&instrument=tan&limit=50000"
curl -o CADD_v2.0.0.xlsx "https://ww2.arb.ca.gov/sites/default/files/2025-10/CADD%20v2.0.0.xlsx"
python3 -P projects/methane-repairs/dairy_digesters.py build --plumes PLUMES.csv --scenes SCENES.json \
    --cadd CADD_v2.0.0.xlsx --out dairy_passes_replay.csv --fetch-scenes --control --legacy
python3 -P projects/methane-repairs/dairy_digesters.py stats --passes projects/methane-repairs/dairy_passes.csv
```

The `stats` step uses the original pass table, NumPy and SciPy. The `--legacy` option preserves the earlier grouping. Omit it for the [current builder](DAIRY_VERSIONS.md). The `build` step without `--fetch-scenes` uses only the standard library and can run with `python3 -I`. Inputs of the 21 December 2026 run (SHA-256): plume CSV `b043ab1f3d34a422…`, scene JSON `4f89813ebeea973f…` (300 STAC items), CADD workbook `2ae991356205c7b5…`, LCFS pathways `d8eb25772d7873cc…`, CARB report PDF `915ec493798571bd…`, pass table `2a9a97fcad5813c8…` (3,223 facility-date rows, all cloud levels). Carbon Mapper reprocesses scenes and plumes, so a later download can differ. The pass table derives from Carbon Mapper data under its non-commercial terms and from CARB's public CADD.

[Back to the methane project](README.md) · [RGW projects](../GLOBAL.md)
