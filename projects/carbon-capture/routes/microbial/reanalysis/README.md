# Field-level re-analysis of the microbial weathering trial (test M1): run, no registered verdict

31 December 2026. AI work on the seller's own data (one season, 14 fields by the article's count), not expert-reviewed, not a new measurement. Everything down to the line "Written before the data were seen" was written after the data were seen. So was the last section, the check of the run.

## Result

**There is no registered verdict: not *go*, not *stop*, not *hold*.** The pre-registered script stopped on its own design check:

> a field holds both treatments: use a within-field analysis instead

Field ID `QT-PV`, which the record defines as one field, has 1 treated point (stratum A) and 3 untreated points (stratum B). The script compares treated fields with untreated fields, so it will not treat this one as two. The article's 8 treated and 6 control fields are only **13 distinct Field IDs**: its counts come out only if `QT-PV` is counted once in each arm. The file does not say whether these are two parts of one field or two fields. No registered estimate, bound, interval or cost exists.

A second, exploratory analysis is in [`../fieldcheck/`](../fieldcheck/README.md); its frozen primary equals the two-unit row of the exploratory table below.

The check was left in place. Getting past it means choosing the unit of analysis after seeing the data, which the registration does not allow.

### What happened, in order

1. **Unedited script** (md5 `5d8da9c1973bf892bf7d3e31d81bcb67`), checksum-matched file: stopped in `load()` with "need exactly one sheet with Field ID, Treatment, Delta CCE; found []". Exit 1, no CSV.
2. **Cause:** the change is headed "Delta CCE (PH-PP)"; there is no separate sample table (both carbonate values sit in the point's row, under two "CCE (%)" headings); summary rows without field or treatment follow the 47 points.
3. **Repair of `load()` only**, as the registration allows (diff below; md5 after `d1bd3be4db75e0fc2b86357306925a78`). No threshold, estimator or check changed.
4. **Rerun:** 47 points read, 47 with a baseline, none skipped, change equal to post minus pre within the script's tolerance. Then the stop above. A second run printed the same text. No `results.csv`, `fields.csv`, `verdict.csv` or `ledger.csv` was written, so this folder adds no ledger row.

Screen outputs are in `workspace/claude/dac5/m1/` (`registered_run.txt`, `registered_run_after_repair.txt`, `repeat_run.txt`).

```diff
     cce = {}                                       # sample ID -> CCE %
+    # Reader repair, 31 Dec 2026, after the first run stopped. Real layout: one row per point; "CCE (%)" is in that row
+    # twice (after Pre Plant ID and after Post Harvest ID); the change is headed "Delta CCE (PH-PP)"; summary rows follow.
     for rows in wb.values():
+        for i, r in enumerate(rows):
+            h = {c: norm(r[c]) for c in sorted(r)}
+            if not {"pointid", "preplantid", "postharvestid", "deltaccephpp"} <= set(h.values()): continue
+            col = lambda n, after=0: next(c for c, v in h.items() if v == n and c > after)
+            r[col("deltaccephpp")] = "Delta CCE"
+            # the point block ends at the first row with no Point ID, Field ID and Treatment
+            del rows[next((j for j in range(i+1, len(rows)) if not any(rows[j].get(col(n)) for n in ("pointid", "fieldid", "treatment"))), len(rows)):]
+            for q in rows[i+1:]:
+                for c in (col("preplantid"), col("postharvestid")):
+                    k, x = q.get(c), num(q.get(col("cce", c)))
+                    if not k or x is None: continue
+                    if k in cce and abs(cce[k]-x) > 1e-9: sys.exit(f"sample ID {k} has two different CCE values.")
+                    cce[k] = x
+            break
+    for rows in wb.values():
         for q in tables(rows, ["pointid", "cce"]):
```

With the data file in `data/`, the script exits 1; without it, as in a clone, it exits 0. `verify_all.py` lists this script in `known_stops.csv` and reports these as "stops by design" and "needs a data file"; neither counts as a failure.

## Exploratory (not registered)

Chosen after seeing the data. It applies the script's own functions to four ways of handling `QT-PV`; no model was added. It is not a verdict.

**Article's point means: reproduced.** Treated 0.570 ± 0.172% CCE on 23 points (article 0.57 ± 0.17, 23); control 0.154 ± 0.099 on 24 (article 0.15 ± 0.10, 24). With points counted as independent the difference is 0.415%, or 7.4 t CO2/ha/y (95% 0.2 to 14.6, p = 0.044).

**By field**, difference of unweighted field means, t CO2/ha/y (1% CCE = 17.84 t):

| Handling of `QT-PV` | Fields T + C | Points T + C | Estimate | L90 | U90 | 95% interval | The rule would give |
|---|---|---|---:|---:|---:|---|---|
| Two units (article's counts) | 8 + 6 | 23 + 24 | 1.46 | -7.05 | 9.97 | -12.4 to 15.3 | hold |
| Treated point dropped | 7 + 6 | 22 + 24 | 1.23 | -8.56 | 11.02 | -15.0 to 17.5 | hold |
| Untreated points dropped | 8 + 5 | 23 + 21 | 1.95 | -6.81 | 10.71 | -12.3 to 16.2 | hold |
| Whole field dropped | 7 + 5 | 22 + 21 | 1.72 | -8.27 | 11.71 | -14.7 to 18.2 | hold |

With `QT-PV` as two units (the full script run on that relabelling, outputs in `workspace/claude/dac5/m1/exploratory/`):

- 0.082% CCE; two-sided 90% interval -9.8 to 12.7 t; Welch p = 0.82; exact permutation p = 0.84.
- Bootstrap of whole fields: 95% -9.6 to 13.2 t, one-sided lower bound -5.8.
- Within-field correlation 0.65, design effect 2.40 (mean field size 3.16).
- Leave one field out: estimate -2.7 (without `QT-UG`) to 4.8 (without `QT-RL`); L90 -9.7 to -3.3.
- Starting carbonate: treated minus control 0.051% CCE (0.9 t); correlation of gain with baseline across fields -0.84; adjusted estimate 2.9 t, adjusted lower bound -2.4. The "explains the gain" clause does not fire, in this or the other three handlings.
- Field-level standard error 6.2 t with 9.4 df (4.5 and 12 had been assumed). Chances of go / stop / hold at that error: true gain 0: 6 / 30 / 65%; 2: 10 / 20 / 70%; 4.8: 20 / 10 / 70%; 7.5: 33 / 4 / 62% (rounded; ignores the baseline clause).
- The script's cost lines (parent note's inputs, since replaced): $49 central and $12.9 best-defensible per net t at 1.46 t; no removal at L90.

The drop from 7.4 to 1.5 t comes from weighting each field equally: fields range from 1 to 8 points, and the single-point treated fields `QT-RL` (-1.10% CCE) and `QT-VE` (-0.60%) count as much as large ones.

## What this outcome does and does not show

- It does not close the case and does not support it. The position stands: no independent test has shown the effect.
- The file does reproduce the article's point-level arithmetic.
- In all four exploratory handlings the field-level comparison cannot tell zero from the article's 7.5 t/ha/y. That is exploratory and must not be quoted as the registered test's result.
- Still untested: whether the carbonate is new or from silicate, a depth artefact, repeatability.

## Reading under the new $20 expected-cost target

Cost per net tonne is C/(gain × f - p) + fee ([microbe rebuild](../../replication/microbial/README.md), `replication.py`): C is cost per hectare and year, f the share kept, p process emissions, fee $0.27/t. So the yearly gain over untreated fields needed for $20 is (C/19.73 + p)/f [D]:

| Prices | C, $/ha/y | f; p, t/ha/y | Gain needed, t CO2/ha/y |
|---|---:|---|---:|
| Central (0.2 Mha programme) | 94.19 [N] | 0.85; 0.003 | **5.6** |
| Best (2 Mha programme) | 22.69 [N] | 0.95; 0.002 | **1.21** |

The [conditions note](../../conditions/README.md) rounds the best-price figure to 1.2. **There are no registered numbers, so this test says nothing about either mark.** It does not show a gain of at least 1.21 t, and does not rule one out. The exploratory estimates (1.2-2.0) lie above the best-price mark and well below the central one, with intervals far wider than the gap between the marks; they cannot serve as an input distribution's evidence for a positive gain. An expected cost would also need weight on "no additional removal". An independent, exploratory analysis of the same file follows in [`../fieldcheck/`](../fieldcheck/).

## Found in the workbook

- `QT-PV` in both arms, as above. The yield sheet lists `QT-PV-B` as untreated, names 7 treated and 5 untreated fields, and has no treated `QT-PV` and no `QT-ZL`.
- The yield sheet gives the year as 2012; the soil sheet gives 2022.
- Bulk density is listed **per point** (1.25-1.5 g/cm3 seen), not only as an average as "What was learned" says below. There is one value per point, not one per date, so an equal-mass correction is still not possible from it.
- The soil sheet's summary block carries the seller's calculation: a 0.415% CCE difference, 7.4 t CO2/ha, from point means.

Data: [`data/ATTRIBUTION.md`](data/ATTRIBUTION.md).

---

# Written before the data were seen (registration record, unchanged)

The sections below, including the plan, the decision rule, the earlier independent check and the cross-note findings, were written before the file was obtained. Statements such as "no result yet" and "not checked against the real workbook" refer to that time.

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

## Independent check of the run (31 Dec 2026, second AI session)

AI check, not expert review.

- **Repair: confirmed as reader-only.** The original and current scripts differ only by the printed lines in `load()`. All 47 labelled rows are kept, and their labels and carbonate values match my separate reader. One side effect: rows below the data (here only the seller's summary) skip the stray-number check.
- **Run: confirmed.** Same stop message, exit 1, no CSV.
- **Exploratory table: confirmed.** A separate wrapper calls the script's own functions and restates the decision rule. My code reproduces all four estimates, bounds and 95% intervals. The two-unit row equals my [frozen estimate](../fieldcheck/frozen.csv).
- **Leaving the check: right.** Relabelling `QT-PV` is a choice of analysis unit, not a reader repair. Removing the check alone would not have helped: the script would count 7 treated fields, not the required 8, and stop again. The registration did expect 8 and 6 fields, so two units is its closest reading. All four handlings would give *hold*.

**Corrected:** the opening now covers this section. In the registration record, only the title and opening paragraph had been replaced.
