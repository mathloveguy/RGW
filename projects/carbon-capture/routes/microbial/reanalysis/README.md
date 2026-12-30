# Field-level re-analysis of the microbial weathering trial (test M1): ready, not run

31 December 2026. AI work, not expert-reviewed, not a measurement. **There is no result yet.** The field data file has not been downloaded: downloading a file needs the owner's explicit approval under the session's rules, and none was available overnight. No estimate, interval or verdict for M1 exists.

## What was learned

1. **The re-analysis is possible.** The record's own summary PDF, read in the preview on the [Zenodo page](https://zenodo.org/records/15215207), lists a **Field ID** ("Unique ID for each field of the field trial") for the field file [S, field variable table, pages 2-3]. This was the main unknown in the test plan. The authors need not be asked for field labels.
2. **Baseline carbonate is described as included.** The file has carbonate (CCE, %) by sample, IDs for the pre-planting and post-harvest samples, and the change at each point [S, same table]. Whether every point is complete is unknown.
3. **The record is as described:** 4 files, 345.6 kB, CC BY 4.0 [S, record page].

| In the file, per its summary [S] | Not listed there |
|---|---|
| Point, field, stratum and treatment labels | Coordinates, farm or owner |
| CCE, pH, exchangeable calcium, CEC, total carbon, and their changes | Exact sampling dates |
| Acres per stratum, crop, year, yield | Soil series name (stratum means texture class) |
| Sampling depth; *average* bulk density | Bulk density by point or date, or carbonate by depth |

So a correction to equal soil mass will not be possible, and the depth artefact in the [parent note](../README.md) can only be tested indirectly. Spatial interleaving of treated and control fields cannot be checked from the listed variables.

## How to run after approval

The owner's approval is needed for one download: `Field trial dataset.xlsx`, 36.5 kB, from [Zenodo record 15215207](https://zenodo.org/records/15215207), CC BY 4.0, free, md5 `cc63f6677a6d716b88487292534b442a` [S].

1. Save it unmodified as `projects/carbon-capture/routes/microbial/reanalysis/data/field_trial_dataset.xlsx` (create `data/`).
2. In `projects/carbon-capture/routes/microbial/reanalysis/`, run `python3 -I -B reanalysis.py` (no options).
3. A line starting `VERDICT` appears on screen, and `results.csv`, `fields.csv`, `verdict.csv` and `ledger.csv` appear beside the script. If a message appears instead and no CSV is written, there is no verdict.

Then add `data/ATTRIBUTION.md` (authors, record link, CC BY 4.0). **The first verdict from the unedited script on the checksum-matched file is the registered one.** Any run after an edit is exploratory, except that a repair of `load()` forced by a no-verdict message may be registered if it is written down and touches no statistical choice.

## The analysis, fixed before seeing the data

[`reanalysis.py`](reanalysis.py) is the plan in code.

- **Reproduce the paper:** points as replicates, against 0.57 ± 0.17% (23 points) and 0.15 ± 0.10% (24).
- **Primary estimate:** Welch comparison of unweighted field means of the change in carbonate, with 90% and 95% intervals and the one-sided 90% lower bound. Conversion: 30.5 cm depth and 1.33 g/cm³, or 17.8 t CO2/ha per 1% CCE [D].
- **Checks:** exact permutation of field labels (3,003 arrangements if there are 8 and 6 fields), a bootstrap of whole fields, the within-field correlation and design effect, and leaving out each field in turn. With so few fields the bootstrap interval tends to be too narrow, so it does not decide.
- **Starting carbonate:** treated-control difference at baseline, its correlation with the gain, and the field-level effect adjusted for it.
- **Decision rule:** see the next section.
- **Cost:** the parent note's central and best-defensible inputs at the field-level estimate and at its lower bound.

One departure from the test plan: it asked for a mixed model with a random field effect. Comparing field means answers the same question with fewer assumptions, but weights small fields equally.

## Decision rule, changed before any data were seen

The rule was changed on 31 December 2026, before anyone in this study had seen the data. The old rule stopped the route if the one-sided 90% lower bound was at or below zero. A referee pointed out that this treats "not significant" as "no effect". With a field-level standard error near 4.5 t CO2/ha/y [D on A, parent note at an assumed within-field correlation of 0.3], it would have stopped a true gain of 4.8 about 60% of the time [D].

L90 and U90 are the one-sided 90% lower and upper bounds of the primary estimate, in t CO2/ha/y.

- **Stop for the $5 question** if U90 is below 4.8, the rate the parent note needs for $5 at its best-defensible inputs, or if starting carbonate explains the gain. "Explains" means that there is a positive gain, adjustment removes at least half of it (or reverses it), **and** the adjusted lower bound is zero or below [A].
- **Go** if L90 is at least 2.0.
- **Hold** otherwise. Without complete baseline data the script cannot return *go*.
- **Always reported separately:** whether L90 is at or below zero ("claim not established by its own data"), and the two-sided 95% interval.

If a very precise result met both the go and stop marks, the script returns *stop*, because a gain below 4.8 cannot reach $5.

**The likeliest verdict is *hold*.** At a standard error of 4.5 with 12 degrees of freedom, leaving out the starting-carbonate clause [D on A]:

| True gain, t CO2/ha/y | Go | Stop | Hold |
|---:|---:|---:|---:|
| 0 | 4% | 40% | 56% |
| 2 | 10% | 25% | 65% |
| 4.8 | 25% | 10% | 65% |
| 7.5 | 46% | 3% | 51% |

The script prints this table now, and recomputes it from the observed standard error once the data are present.

## How the script was checked

- Synthetic workbooks, kept outside the repository: see the independent check below. Those numbers mean nothing about the trial.
- The author reported that its Welch interval and p-value agree with SciPy to rounding error, its permutation p-value agrees with SciPy's near-exact resampling (0.0220 and 0.0226), and its cost function returns the parent table: $139, $30 and $11 central, and $34, $8.3 and $3.7 best-defensible, at 0.5, 2.47 and 7.49 t CO2/ha/y [D].

**Not checked:** the reader against the real workbook. Its layout is unknown. It assumes:

- exactly one sheet with a header row holding Field ID, Treatment and Delta CCE, plus Pre-plant ID and Post-harvest ID, one row per point;
- sample rows in a table headed Point ID and CCE, whose IDs match the two ID columns;
- treatment labels beginning `MP1` or `UTC`, or containing "control";
- every point row carries its own Field ID (no merged cells), numbers with a decimal point, CCE and Delta CCE in percent, Delta CCE = post minus pre;
- the file reproduces the article: 23 MP1 points in 8 fields with mean 0.57, 24 control points in 6 fields with mean 0.15 (within 0.015).

If one of these fails, the script stops with a message or cannot apply the starting-carbonate clause (then it cannot say *go*). Sheet names and column order do not matter.

## What a result would and would not show

| Verdict | Would show | Would not show |
|---|---|---|
| *Go* | In the seller's data the field-level gain is at least 2.0 t/ha/y at one-sided 90%, U90 is at least 4.8, and the baseline clause did not fire | That $5 is reached (it needs 4.8 or more even with the best inputs), that the carbonate is new or from silicate, or that it repeats. It only justifies the traced column test (M2) |
| *Stop* by U90 | These data put the gain below 4.8 at one-sided 90% (about 10% of true gains of 4.8 are stopped by chance) | That there is no effect, or that the route fails at a higher price than $5 |
| *Stop* by starting carbonate | The apparent gain is not separable from where the fields started | That the true gain is zero |
| *Hold* | The data cannot decide. This is the likeliest result | Support for either side |

- Every verdict rests on the seller's own data: one season (May to October, counted as one year), 14 fields, no reported random assignment.
- A fixed depth of 30.5 cm and bulk density of 1.33 g/cm3 are used, so a depth or density artefact would pass through any verdict.
- Until it is run, the parent note's position stands: the interval includes zero by field only under an assumed within-field correlation, and the route is unproven.

## Independent check (31 Dec 2026, second AI session)

An AI check, not expert review. No data file was downloaded and there is still no result. (A request for the record's preview of its summary PDF returned only the landing page, so the column names rest on the author's reading.) The record's file list, size and checksum and the article's depth, bulk density, counts and arm means were re-read.

**Rule against code.** Bounds (Welch, field means, Welch degrees of freedom), thresholds 2.0 and 4.8, stop-before-go order, the separate L90 <= 0 report and the conversion (0.305 m x 1.33 t/m3 x 44.01/100.09 = 17.84 t CO2/ha per 1% CCE) match. The power table matches a 2-million-trial simulation (go 4 / 10 / 25 / 46%, stop 40 / 25 / 10 / 3%).

**Choices the code makes, now stated.**
- *Go* and the U90 stop use the unadjusted estimate; baseline adjustment (ordinary regression on field means, 11 degrees of freedom) enters only through "explains".
- One season is one year; no annualizing.
- A blank or "NA" Delta CCE row is dropped. If any point lacks a baseline, the clause is "not testable": *hold* or *stop*, never *go*.
- A baseline lower bound already at or below zero counts as "taken there".
- No outliers are removed. The cost lines do not affect the verdict.

**Fixed (no threshold or estimator changed).**

| Defect or risk | Change |
|---|---|
| "Explains" used absolute values: an adjustment that reversed a gain was missed, and a negative estimate could count as a gain explained | Signed test; needs a positive gain |
| Merged Field ID cells or a label such as "Untreated" silently dropped points | Any numeric Delta CCE without a field and arm stops the run |
| Text such as "0,57" silently dropped | Stops the run |
| A wrong sign, unit or ID match only warned, or left no baseline and still gave a verdict | Stops if more than 10% of points disagree with post minus pre, none can be checked, no baseline matches, or one sample ID has two values |
| No test that the right numbers were read | Verdict only if the article's counts and means are reproduced |
| A column headed "ΔCCE" would be read as CCE | Δ is read as "delta" |
| `--test DIR` skipped the checksum, read and wrote elsewhere, and allowed a second kind of run | Removed; any option is refused |
| Arms with one or two fields crashed | Message, or that leave-one-out is skipped |

**Synthetic tests** (scratch copies with the checksum replaced; the article check switched off except where noted; bounds and verdicts compared with a separate SciPy calculation). All printed bounds and verdicts agreed.

| Case | Verdict |
|---|---|
| No effect, precise / noisy | stop / stop |
| Gain 9 | go |
| Gain 2, precise / noisy | stop (U90 2.3) / hold |
| Gain fully due to starting carbonate (L90 6.3) | stop, explains |
| Blank and "NA" values, one missing baseline, a one-point field | hold, not testable |
| Columns reordered, headers respelled, other sheet names; a group-header row; an extra sheet | go, unchanged |
| Data built to match the article, its check on | go |

Merged Field ID cells, a split header, text in a number cell, "Untreated", flipped sign, a duplicated data sheet, unmatched sample IDs and an option each gave a message and no files. With no data file: exit code 0, nothing written. Two runs gave identical files.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Parent costs replaced.** The parent note's $62 and $8.3 are superseded ([microbe rebuild](../../replication/microbial/README.md)): no central cost, and about $17 (13.8-30) at best. The gain needed for $5 is about 5.1 t CO2/ha/y at best prices, not 4.8. The registered stop mark of 4.8 and the script are unchanged. A *go* would not show a route at $10 or less.
