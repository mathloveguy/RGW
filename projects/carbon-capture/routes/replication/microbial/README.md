# Microbial soil weathering: blind rebuild of the cost per tonne

**A blind rebuild by one AI session, checked by another. Desk work only: no measurement, no expert review.** `frozen.csv` was written (31 Dec 2026, 04:27 KST) before the [study](../../microbial/README.md) was opened; the other columns came later. `python3 -B replication.py` writes `results.csv`, `comparison.csv`, `ledger.csv` and `checked.csv`. 2025 USD per net tonne of CO2. Tags: [S] opened source, [N] sibling note, [D] derived, [A] assumed, [U] unverified.

## Answer (as corrected by the check)

**No case reaches $5, and no central cost can honestly be given**, because nobody independent has reproduced the effect. If it is real, the best paper case is about **$17** (13.8-30), not $8.3.

| [D on A] | Study | Frozen | Reconciled | **Checked** |
|---|---:|---:|---:|---:|
| Documented-worst, $/t | 197 | 10,950 | 10,980 | **no removal shown** |
| Central, $/t | 62 | 265 | 213 | **none; 224 if 0.5 is real** |
| Best-defensible, $/t | 8.3 | 8.0 | 13.2 | **17** |
| Gain used, t CO2/ha/y (worst, central, best) | 0.5, 1.14, 2.47 | 0.05, 0.30, 1.50 | 0.05, 0.50, 1.50 | **none, 0.5 [A], 1.43 [S]** |
| Cost per hectare, central / best, $/y | 60 / 19 (implied) | 67 / 11 | 90 / 18 | **94 / 23** |
| Gain needed for $5, central / best | 21 / 4.8 | 16.6 / 2.4 | 22 / 4.1 | **23 / 5.1** |

## The evidence on the gain

Articles were read through PubMed or as company-hosted text.

- **Field** ([Timmermann 2025](https://doi.org/10.1111/gcb.70216), seller-funded): one season, one county, 8 treated and 6 control fields, 47 points. Soil carbonate rose 0.57 ± 0.17% against 0.15 ± 0.10% [S]. The difference is 7.5 t CO2/ha, t = 2.1 with points counted as independent [D]. Untreated fields "gained" 2.7 t [D]. The authors call the figure an upper limit, since cations may come from non-silicate sources, and leave movement of existing carbonate between depths open [S].
- **First columns** (same paper): 0.39 ± 0.06 t C/ha, or 1.43 t CO2, in 63 days [S, D]. The difference in weathering itself, 13.2 ± 4.3 against 2.0 ± 4.3 mmol/kg [S], has t = 1.8, below the 2.2 needed, if those are standard errors [D].
- **Later columns** ([company preprint](https://static1.squarespace.com/static/57a7b2f8f5e231cfd157e7fc/t/6987cd75ab861a541fd2a1e2/1770507637588/lawrence-et-al_msv2.pdf)): 0.20-0.36 g CO2/kg. Bulk soil carbonate did not change significantly; carbonate-bound cations did at 10-20 cm [S].
- **Near-neutral soil, pH 6.6** ([Yang 2026](https://doi.org/10.1111/gcb.70705), seller-funded): alkalinity rose, soil carbonate did not measurably change [S].
- **Yardstick:** 50 t/ha/y of crushed basalt gave about 2.6 t CO2/ha/y ([Beerling 2024](https://doi.org/10.1073/pnas.2319436121)) [S, abstract].

**Which mineral?** Unproven in the field. The papers propose feldspar, but referees dispute the preprint's mineral data [S]. Calcium or magnesium from silicate gives removal, one CO2 per CaCO3. Moved, re-precipitated or exchange-site calcium gives little or none.

## Where the two models differed

1. **Farmer payment.** The [company's terms](https://gonzalo-fuenzalida-tr49.squarespace.com/signup) are $10 per treated and $3 per untreated acre [S]. The study is right; the rebuild's best case assumed zero.
2. **Inoculant.** The study's $9.10/acre for a comparable blend is better supported than the rebuild's $15/ha.
3. **Best gain.** The study's 2.47 is a company-stated range. Neither it nor 1.50 is a measurement.
4. **Calcium supply.** The study's limit (silicate calcium gone in about 2 years at 7.5 t/ha/y) is better than the rebuild's total-feldspar count.
5. **Development capital** ($14/ha central [A]) is only in the rebuild; forfeited uncertain tonnes are only in the study.

**Why $13.2?** It exceeds the rebuild's own $8.0 because the $3/acre payment adds $5.2/t. It exceeds the study's $8.3 because the gain is 1.50, not 2.47; at 2.47 it is $8.1 [D].

## Durability and losses

- **Carbonate in soil.** Both sides already count one CO2 per CaCO3, that is, after half the CO2 is released on precipitation. No further deduction is due.
- **Fertilizer acid** could release 0.24-0.47 t CO2/ha/y on corn [N], up to the size of a 0.5 t gain. It acts on both arms, so it is a storage risk rather than a treatment cost.
- **Rivers and ocean** are lumped in assumed net factors (0.85, 0.95). No loss has been measured for this product.
- **Class: unproven.** The longest test was one season. Class A holds by argument if the cations are from silicate; otherwise it is not removal. The rebuild's "B" had no source.

## The study's statements

| Statement | Verdict |
|---|---|
| The route does not reach $5 | **Holds** in every column. |
| Central $62 | **Does not hold.** The 1.14 multiplies a per-kilogram result by a denser field soil layer. Per area of column it is 0.56-1.00, middle 0.78 [D], at 2.7 times the field spore dose per area [D]. |
| Best $8.3 | **Does not hold as best-defensible.** With the measured 1.43, the study's own model gives $13.2 [D]. |
| Documented-worst $197 | **Not a worst case.** It assumes a 0.5 gain; the least favorable published result shows none. |
| $5 needs 4.8 at best prices | **Holds**; 5.1 here. |
| The deciding unknown is the true gain | **Holds.** |
| About 10% chance that even 0.5 survives | **Fair; 5-10%.** Judgment, not a calculation. |

## Limits

Not read: the field paper's supplement and any data file. Staff, field labor and programme size are assumed. The 20% registry buffer is excluded; it would make the best case about $21 per credit.

## Independent check (31 Dec 2026, second AI session)

An AI check by a session that wrote neither side. Not expert review.

**Confirmed.** In a scratch copy, `results.csv`, `comparison.csv` and `ledger.csv` reproduced byte for byte before edits, and the frozen column matches `frozen.csv`. The ledger has the 15 standard columns and no row at or below $5. Field and column figures, seller involvement, payment terms and the Gold Standard rules (four points per stratum, two visits, 20% buffer; exchangeable-cation tests suggested but unused in crediting) were re-read. One search found no independent field trial.

**Corrected (old -> new).**
- Best case $13.2 -> **$17**. Gain 1.50 -> 1.43, the peer-reviewed column result. Soil samples $19 -> $55, the checked [monitoring note's](../../mrv/README.md) unit price [N].
- Central $213 -> **no central; $224 conditional on 0.5** ($177 for a programme ten times larger).
- Documented-worst $10,980 -> **no removal shown**; its 0.05 gain was invented.
- "Acid soil" -> pH 6.6. Class B -> unproven, in all ledger rows.
- Frozen and reconciled inputs are unchanged.

**Monitoring.** The study's model takes about 1,500 pooled points per arm. Gold Standard needs at least four in every stratum of every field, so sampling costs $4.9/t at the trial's density, not about $0.3 [D]. With verification the best case is near the top of the $2-6 that the [ancillary rebuild](../ancillary/README.md) gives at 1 Mt/y. That range assumes 10-116 t CO2/ha, so it understates a 0.5 t gain.

**Best-case range** [D]: $13.8 with $19 samples; $30 at the published $10 per treated acre; $9.9 at the company's 2.47.

**What the prepared [field re-analysis](../../microbial/reanalysis/README.md) could change.** It could replace the point-level statistics with a field-level gain and interval, and show whether starting carbonate explains the gain. It could therefore remove this case. It could not show that the cations are from silicate, rule out a depth artefact, extend beyond one season, supply independence, or change any price. Its likeliest verdict is *hold*, so these figures would probably stand.

**Sentence for the summary:** "Farm microbes have no honest central cost, because no independent test has shown the effect; if the seller's column result held in fields every year, the best paper case would be about $17 per tonne (13.8-30), beside [thin lime](../reconcile_lime/README.md) ($12.7-20) and below [shore slag](../reconcile_slag/README.md) (about $33, range 18-126), but it ranks behind thin lime because the removal itself is unproven."

**Not checked.** The study's kinetics and pit counts; the seed-treatment price page, laboratory price list and Beerling abstract were not re-opened.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Test M1 has been run, with no registered verdict.** The script stopped on its own design check because one field, QT-PV, holds both treatments ([re-analysis](../../microbial/reanalysis/README.md)).
- (1 Jan 2027 session) **The data do not decide.** Exploratory field-level analyses of the same file give a gain of 1.46 t CO2/ha (95% -12.4 to 15.3), against the article's point-level 7.4, and the route does not pass the $20 expected test ([field check](../../microbial/fieldcheck/README.md): about $1,030 per net tonne, a paper case resting on priors).
- (1 Jan 2027 session) "What the prepared field re-analysis could change" is now history: it changed no cost here. Starting carbonate did not explain the gain in the exploratory runs, and $17 still needs best prices and a certain 1.43 t; at expected prices that certain gain would cost about $67 ([field check](../../microbial/fieldcheck/README.md)).
