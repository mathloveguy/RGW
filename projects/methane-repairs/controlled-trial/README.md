# Can the Red Deer experiment verify a reported methane repair?

**21 December 2026 · Alberta oil and gas · AI reanalysis of one field trial**

No independent repair effect can be recovered from the public repair labels. Among 442 initially emitting tag pairs, **all 132 silent follow-ups were classified as repaired**. Silence itself could earn that label. The experiment assigned sites to information and survey schedules. A comparison by assignment can test that package even without a repair log.

## What the tags establish

[Wang et al. (2024)](https://doi.org/10.1021/acs.est.3c09147) measured emissions with optical gas imaging near Red Deer. Their [public manuscript, pp. 6–8](https://ptac.org/wp-content/uploads/2024/02/17-ARPC-13-Large-Scale-Controlled-Experiment-Demonstrates-Effectiveness-of-Methane-Leak-Detection-and-Repair-Programs-at-Oil-and-Gas-Facilities-body-1.pdf#page=6) explains the classification. An undated tag with no measured emission at follow-up counts as repaired. A positive reading with a repair date is treated as recurrence. A positive reading without a date could mean the leak was never fixed or returned. Some components were inaccessible or unsafe to tag. Controls were untagged.

The original workbook's `Tagged_Emissions` sheet contains 462 pairs for 355 tag IDs. Twenty start at zero. Among the remaining **442 pairs from 350 IDs**, the cross-tabulation is

| Workbook `Repaired` | Follow-up zero | Follow-up positive | Total |
|---|---:|---:|---:|
| Yes | 132 | 5 | 137 |
| No | 0 | 305 | 305 |

The apparent 96.35 percentage point difference in silence is partly built into the coding. The [Lewis et al. (2025) study](https://doi.org/10.1086/732203) uses the same experiment. Its [appendix on repair status](https://dataverse.harvard.edu/api/access/datafile/10364431) discusses visual checks. Its [component code](https://dataverse.harvard.edu/api/access/datafile/10364462) reads this same field. Neither workbook separates independently dated repairs from inferred ones.

**How much can the missing dates matter?** Suppose all five positive `Yes` observations were dated repairs as the rule implies. If only *d* of the 132 silent ones had dates, the observed silence fraction among dated repairs would be *d* / (*d* + 5). The data allow anything from 0 to 96.35%. Even a descriptive 90% would require at least 45 dated silent pairs. This calculation concerns reported repairs among observed pairs. It cannot establish what would have happened without repair.

Ignoring the label, 310/442 pairs (70.1%) measured positive again. Follow-up intervals differ and tags can recur. In the annual group alone, 30/68 (44.1%) were positive again across 68 distinct IDs. Neither figure distinguishes continuous leakage from a restart. Neither estimates persistence in an untreated control group.

## What assignment can test

The [trial design and sample description](https://dataverse.harvard.edu/api/access/datafile/10364431) reports site-level randomization. Treated operators received results, with physical tags where feasible and additional visits in two arms. Controls were surveyed without routine disclosure. Use the common August–October 2018 and August–October 2019 rounds. The [expanded panel](https://doi.org/10.7910/DVN/0LRYBP) restores nine sites with both endpoints to Wang's 148 on-schedule production sites. Restriction to observed endpoints can still introduce selection.

Mean measured **leak** rates in kg CH₄/day per site exclude vents. The main gap is treated minus control at follow-up. A negative gap favors the intervention. SE denotes an approximate standard error clustered by baseline operator.

| Paired sample | Treated, start → end | Control, start → end | End gap | SE |
|---|---:|---:|---:|---:|
| All 119 vs 38 | 77.11 → 33.80 | 79.11 → 26.84 | +6.96 | 16.70 |
| Any initial leak, 83 vs 22 | 110.56 → 40.64 | 136.64 → 42.05 | −1.41 | 24.40 |
| Annual vs control, 47 vs 38 | 34.66 → 36.39 | 79.11 → 26.84 | +9.55 | 23.80 |
| On schedule, 111 vs 37 | 80.78 → 35.76 | 81.08 → 27.35 | +8.41 | 18.07 |

**A large decline also occurred in controls.** Across the 157 sites, the treated decline was 8.96 kg/day smaller per site than the control decline. For sites with an initial leak, 69/83 treated and 16/22 controls had *some* leak at follow-up, a difference of +10.4 percentage points (SE 12.4). New leaks can produce this outcome after a successful repair. The annual arm matches the control survey schedule but its starting mean is much lower. These imprecise contrasts leave room for both benefit and harm.

Three sites labeled `Wrong Schedule` at site level have tri-annual component records. Following the [authors' pooling rule](https://dataverse.harvard.edu/api/access/datafile/10364515), count all noncontrols as treated. Dropping those three gives +7.70 (SE 17.07). Keep controls in their assigned arm even if a repair occurred. Restricting the 37 on-schedule controls to the 36 retained for the repair analysis changes their mean leak decline from 66.27% to 56.80%, reproducing the rounded 57% in [Wang's supplement, §S.9, Fig. S9](https://doi.org/10.1021/acs.est.3c09147.s001). Fig. S10 covers total site emissions including vents.

These simple comparisons use neither the paper's repair-defined groups nor the later study's conditional regressions. Heavy-tailed rates, possible spillovers within operators, few clusters (18 overall) and incomplete observations limit interpretation. A survey rate cannot be multiplied by the elapsed year to credit avoided mass. This is a computational check of public evidence, without independent field validation or expert review.

**Decision for [methane follow-up](../README.md).** Keep an operator's dated work record separate from a subsequent measurement. To test recurrence, link both to the same component, record operating state, preserve failed inspections and use comparable repeat coverage. Assigning notification can test a notification program. Attributing reductions to a particular repair also needs a credible comparison for the untreated component.

## Reproduce the calculations

From the repository root, use Python 3.9+ with its standard library and the two unmodified spreadsheets in Eric Lewis's [Harvard Dataverse V1 release](https://doi.org/10.7910/DVN/0LRYBP) of 6 July 2024 (CC0 1.0). The following saves them in a new temporary directory.

```sh
trial_data=$(mktemp -d)
curl -fLsS https://dataverse.harvard.edu/api/access/datafile/10364518 -o "$trial_data/Wang_2024_original_data.xlsx"
curl -fLsS https://dataverse.harvard.edu/api/access/datafile/10364447 -o "$trial_data/Wang_expanded_sample.xlsx"
python3 projects/methane-repairs/controlled-trial/compare.py \
  "$trial_data/Wang_2024_original_data.xlsx" "$trial_data/Wang_expanded_sample.xlsx"
```

[The script](compare.py) checks both SHA-256 digests and prints aggregate results only. It sums component leaks by site and survey, checking that leak plus vent rates match all 314 endpoint totals and that the original panel agrees. For each arm, it divides each site's end value minus the arm mean by the arm size. Sum those values within each baseline operator with controls weighted negatively. With *G* operators and *N* sites, the squared SE equals the sum of squared operator sums times *G* / (*G* − 1) times (*N* − 1) / (*N* − 2). This is the CR1 variance for the unadjusted endline difference. The initial-leak subset uses 17 operators. The script also reports differences in changes and the pooled comparison including vents.
