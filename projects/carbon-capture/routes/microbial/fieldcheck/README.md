# Farm microbes: an independent look at the seller's own field data

**AI work, 31 December 2026. Not expert-reviewed. No new measurement.** The data are the seller's own: one season, 47 sampling points, 14 field groups. `python3 -I -B fieldcheck.py` rebuilds the numbers. 2025 USD. Tags: [S] read in the data file, [N] from a sibling note, [D] calculated here, [A] assumed, [U] recalled, no source opened.

## Findings

1. **The data do not decide whether the microbe works.** Counting fields instead of points, treated fields gained **1.5 t CO2/ha more** than untreated ones, with a standard error of 6.2 and a 95% interval of **-12.4 to 15.3** [D]. Shuffling the treatment labels gives a gain at least this large 43% of the time. The article's 7.4 t weights every point equally; its narrow interval needs the 47 points to be independent. With errors clustered by field it is 7.4 ± 5.3 (p = 0.19).
2. **One field supplies more than half of the treated gain.** Field UG has 4 of the 23 treated points and 56% of their summed gain [D].
3. **Field UG's gain is hard to reconcile with silicate weathering.** It needs 37 cmol(+)/kg of new base in one season. A rough estimate of silicate-held calcium in one other county soil is 17; calcium plus magnesium, mostly in clay, about 75 [N]. Its total carbon did not rise to match (1.8 standard errors short), and three of its four points read 1.2-2.1% carbonate at pH 5.1-5.7. Sampling depth, carbonate lumps or assay scatter could also produce this; none was tested.
4. **The file cannot show where the calcium came from.** The balances neither support silicate weathering nor rule it out.
5. **Expected cost: about $1,000 per net tonne, with no simulated outcome at or below $20 in the base case** [D on A]. This figure rests on the prior: the posterior is essentially the prior. Under a generous prior it is $278, and at 2 million ha $754.
6. **Under these priors, even a perfect test is very unlikely to bring the expected cost to $20.** At expected prices that needs a silicate-sourced gain averaging about 4.8 t CO2/ha a year in a 200,000 ha programme, or 3.5 at 2 million ha. The priors give such gains little weight; the data do not exclude them.

## What is in the file

The workbook has two sheets.

- **Soil sheet:** 47 rows, one per sampling point, with no missing soil values. Each row gives field, texture stratum (A, B or C), treatment (`MP1` or `UTC`), crop (all soybean, 2022), depth (0-30.5 cm), one bulk density (1.25-1.5 g/cm3), and before and after values. Those cover carbonate (% CCE), pH, exchangeable calcium, cation exchange capacity and total carbon.
- **Yield sheet:** 12 yields by field, dated 2012 against 2022 in the soil sheet.

Three design problems:

- **Field PV is in both arms:** one treated point in stratum A, three control points in stratum B. So there are 13 fields, not 14, and I use 14 field-by-arm groups.
- **The arms differ in soil and size.** Treated points lie in strata A (16) and B (7); controls in A (8), B (12) and C (4). Treated land is 1,836 acres and control land 282.
- **Three treated groups have a single point** (VE, RL, PV).

## The treatment effect

I wrote the [plan](../../../../../workspace/claude/dac5/fieldcheck/PLAN.md) before computing any contrast, but I had already seen the article's headline and some raw rows. The first row was frozen in `frozen.csv` before I opened the registered run.

| Method, t CO2/ha in one season | Estimate ± SE | 95% interval |
|---|---:|---:|
| **Primary: group means, Welch** | **1.5 ± 6.2** | **-12.4 to 15.3** |
| Adjusted for starting carbonate | 2.9 ± 3.9 | -5.7 to 11.4 |
| Random field effect and stratum (added later) | 5.6 ± 6.3 | -8.6 to 19.7 |
| Stratum A only | 6.7 ± 6.8 | -8.7 to 22.1 |
| Stratum B only | 13.0 ± 7.8 | -19 to 45 |
| Points as replicates (the article's way) | 7.4 ± 3.5 | 0.2 to 14.6 |
| The same without field UG (added later) | 2.6 ± 3.0 | -3.4 to 8.7 |

- **Primary bounds:** one-sided 90% -7.1 and 10.0. Permutation p is 0.43 one-sided and 0.84 two-sided.
- **Every estimate in the table is positive, and every field-level interval includes zero.** The within-stratum estimates are the largest at field level. They rest on 11 and 7 groups.
- **Leaving out one group** moves the primary estimate from -2.7 (without UG) to 4.8 (without RL).

**Balance before planting.** Starting carbonate, pH, calcium and total carbon were similar on average. Cation exchange capacity was higher in treated fields (18.1 against 14.5, p = 0.06).

**Regression to the mean is strong.** Groups that started high in carbonate fell and groups that started low rose (slope -1.6 ± 0.3). Adjusting for this does not remove the estimate.

**Resolution.** Ten of 47 readings before and nine after are exactly zero. At the 10 control points that stayed below pH 6.5, readings still changed with a standard deviation of 0.51% CCE. One point can therefore resolve only about 18 t CO2/ha. This trial had 80% power only for a true difference of about 19 t.

## Do the balances fit silicate weathering?

One percent CCE holds 0.12% carbon and 20 cmol(+)/kg of calcium [D].

| Check | Expected | Found | Reading |
|---|---|---|---|
| Total carbon, treated minus control, points weighted equally | +0.05% for the article's gain | +0.08 ± 0.09% | Cannot tell |
| Total carbon rise per 1% CCE gained, treated points | 0.12; about 0.08 allowing for noise | -0.08 ± 0.05 pooled; +0.11 ± 0.11 within fields; -0.01 ± 0.09 without UG | Cannot tell |
| Exchangeable calcium, treated minus control, points weighted equally | A fall of up to 8.3 if it fed the article's gain | +0.8 ± 0.7 cmol(+)/kg | Exchange sites did not supply a gain that large; says nothing about silicate |
| pH, treated minus control | A rise | +0.04 ± 0.21 | No signal |
| Field UG: calcium | 37 cmol(+)/kg needed | About 17 silicate Ca, 75 Ca + Mg, in another soil [N] | Unlikely from silicate calcium alone |
| Field UG: total carbon | +0.22% | +0.03% | 1.8 standard errors short |

**The balances do not support silicate weathering, and they do not rule it out.** Field-weighted differences are in `effects.csv`. The 17 cmol(+)/kg is approximate: total calcium minus extracted calcium (two methods) in one county soil, from the seller-funded preprint, whose mineral data referees disputed; see the [first note](../README.md). Four cautions:

- Organic carbon can change by more than the carbon being sought. The slope tests also treat points as independent.
- That soil is not field UG's. Silicate magnesium could add more, but would be mostly in clay [N].
- The pooled slope compares different fields, whose organic carbon changes differ.
- Solid calcite should not last at pH 5-6 [U], but separate lumps in a sample can.

Sampling depth, native carbonate and assay error all remain open explanations.

## What the data say about the true yearly gain

These are **judgments updated by weak data, not findings**. The planned prior puts 60% on no effect. The rest is a half-normal with scale 1.0 t CO2/ha/y, because the seller's columns gave 0.6-1.4 and mineral rates allow about 0.1-2.6 [N]. The likelihood includes 3.7 t of possible design bias (half a centimeter of depth difference) [A on N].

| Prior (no effect; scale) | P(gain <= 0) | P(>= 0.5) | P(>= 1.2) | P(>= 2.5) | Mean, t/ha/y |
|---|---:|---:|---:|---:|---:|
| **Planned (60%; 1.0)** | **60%** | **25%** | **9%** | **0.5%** | **0.32** |
| Generous (30%; 2.5) | 30% | 59% | 44% | 21% | 1.36 |
| Skeptical (85%; 0.5) | 85% | 5% | 0.3% | ~0% | 0.06 |

The odds of an effect change by a factor of 1.0, and each row is **essentially its prior**: the trial teaches almost nothing about gains of a useful size. Accepting the article's point-level statistics would raise the planned mean only to 0.51.

Separate factors [A]:

- **Silicate origin: 40%** (range 20-70%). The balances give no support, but the columns showed some cation shifts. With the planned prior, the chance of a silicate-sourced gain of 0.5 t or more is 10%, the same as the [first note's](../README.md) judgment.
- **Repeats every year:** half the weight on full repetition, half on 10-100% of the first season. Ten-year totals are capped by silicate calcium and magnesium at 6-67 t CO2/ha [N].
- **Losses to rivers, sea and acid:** 70-95% kept, mode 85% [N].

## Expected cost against $20

**Paper deployment:** 200,000 ha, no documented site; the company reports about 30,000 ha [N].

- **Operator decisions:** programme size, and sampling at the protocol minimum (0.06 points/ha, two visits).
- **Unknowns, averaged:** all prices, staff, development capital, the farmer payment and everything about the gain (`cost_inputs.csv`). The mean is $80/ha. ([Settled note](../../replication/microbial/README.md): $94 central, $23 best.)

| Case | Expected, $/t | 10th percentile | No removal | <= $20 | <= $50 | <= $100 | Mt/y |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Base** | **1,030** | 310 | 84% | 0% | 0.4% | 3.6% | 0.016 |
| Generous prior | 278 | 67 | 72% | 0.1% | 6% | 15% | 0.057 |
| Skeptical prior | 6,400 | none | 94% | 0% | ~0% | 0.2% | 0.002 |
| 2 Mha, generous prior, 70% silicate | 116 | 35 | 51% | 1.6% | 18% | 32% | 1.0 |

The median and 90th percentile are "no removal" in every case. **The route does not pass, and no expected-cost supply at $20 is shown.** The 20% registry buffer and the test itself are excluded. The storage class is unproven.

**The old $17 needs best prices and a certain 1.43 t.** At expected prices, that same certain gain would still cost about $67 [D].

## The cheapest decisive next test

**Design.** Twenty fields, each split at random into strips with live or killed spores, blinded, for two seasons.

- Take 18 fixed points per strip, before and after, to 60 cm in three layers, compared on equal soil mass.
- Measure carbonate with blanks and duplicates, total and organic carbon, and all calcium and magnesium pools. Use strontium and carbon isotopes on a subset.
- Stop if silicate-sourced calcium plus magnesium shows no gain.

**Precision and cost.** It should measure the yearly gain to about ±0.36 t CO2/ha and detect about 0.9 t [D on A]. It would cost about **$0.8 million** [A] (`next_test.csv`).

**A cheaper first step:** if soil from field UG was archived, repeat its carbonate and carbon measurements blind at another laboratory. This could remove the apparent effect but not prove it.

**Chance that the expected cost would then be $20 or less: about 0%** at expected prices, under all three priors and at 2 Mha. If costs also fell to the $23/ha best case, it would be 0.7% with the planned prior and 12% with the generous one. **I would not fund the test for the $20 goal alone.** Price per hectare fails first.

## Comparison with the registered run

[The registered script](../reanalysis/README.md) **gave no verdict**: it stopped because field PV holds both treatments. Its author then ran four exploratory versions.

- **Agreement:** with PV as two groups, it gives 1.46 t, bounds -7.05 and 9.97, interval -12.4 to 15.3 and permutation p 0.84. These match mine.
- **No conflict to explain:** both use group means and 17.84 t CO2/ha per 1% CCE, and drop no points.
- **Independence is limited.** Both are AI analyses of the same file with the same main estimator. The agreement checks the arithmetic, not the trial.

## Limits

- The article was not reopened, so how fields were assigned rests on the first note: no random assignment reported.
- Priors, the 40% silicate chance, repetition and several cost lines are judgment.
- The "added later" rows were chosen after seeing results.

**Data credit:** Timmermann et al., field trial dataset, [Zenodo 15215207](https://zenodo.org/records/15215207), CC BY 4.0; article [doi 10.1111/gcb.70216](https://doi.org/10.1111/gcb.70216). `units.csv` holds derived field summaries only.

## Independent check (31 Dec 2026, second AI session)

An AI check by the session that ran the registered script, not expert review. Same file, so it tests arithmetic and reading, not the trial.

**Confirmed.** Two runs exit 0 with all CSVs byte-identical to each other and to those delivered. Own code reproduces: +1.46 t, SE 6.17, 9.4 df, bounds -7.05 and 9.97, permutation p 0.43 and 0.84; 2.6 ± 3.0 without UG (points); total-carbon slope -0.08 ± 0.05; UG's 56% share and 37 cmol(+)/kg; exchangeable Ca -0.6 ± 0.9 (field-weighted); CEC 18.1 against 14.5, p = 0.06. Conversions: 1% CCE = 20 cmol(+)/kg of Ca, 0.12% C, and 17.84 t CO2/ha at 30.5 cm and 1.33 g/cm3 (per-point bulk density gives 1.47 t). The file's "cmol/kg" columns are charge units (0.005 x ppm). Posterior by separate quadrature matches. A separate simulation (other seed and sampler) gives $1,014 and 84% no removal. Seed, 200,000 draws and ratio of expectations follow the E20 rules. The ledger has 15 columns and no row at or below $20.

**Corrected.**
- "7.4 appears only if points are independent": the estimate is the point weighting; independence affects its error (7.4 ± 5.3 clustered).
- The balance table set field-weighted differences against needs computed from the point-weighted gain. Now like for like: Ca -0.6 -> +0.8, total C +0.12 -> +0.08. Readings unchanged.
- Total-carbon slope "against new carbonate" -> "cannot tell": it reverses within fields and vanishes without UG.
- "About twice all silicate calcium": the 17 is an approximate figure for another soil, not re-opened here; magnesium added. "A measurement problem is more likely" removed, as no calculation supports the ranking.
- "No outcome at or below $20" limited to the base case; the perfect-test finding now says it rests on the priors.
- The script gained five "check" rows and one relabel; no earlier number changed.

**Weak points that remain.**
- The $1,030 is a prior-driven paper case (no documented site; 200,000 ha against about 30,000 reported).
- The priors cap useful gains, so "chance after a test" is mostly their tail.
- Registry or regulator acceptance is not weighted, and cost inputs are drawn independently.
- Ledger "gross cost" and "net factor" are per tonne of mean apparent gain, silicate chance included.

**Headline.** "The data do not decide", "the balances do not support silicate weathering and do not rule it out", and "the route does not pass the $20 expected test as things stand" hold as now worded.
