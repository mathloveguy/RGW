# Cheap switches in the tropics and drylands: lianas, ponds, grazing

**AI model results from desk work. Nothing was measured by us, nobody was contacted, and no expert has reviewed this.** This is storage for decades (class C), not durable removal.

**Result.** No switch priced here reaches an expected $20 per net tonne. The cheapest is cutting lianas in logged forest: **$52** for two cuttings and **$48** for one, against **$291** for crop trees only, **$232** for grazing control in arid Australia and **$298** for reopening shrimp ponds. The published figure for lianas (about $2 per tonne of CO2) rests on one site and leaves out monitoring and failures; a figure below savanna burning's $38 needs one favorable input taken as certain, such as one cutting holding the whole gain, which nobody has tested.

Checked and corrected by a second AI session (end of page).

**Which figure to carry (1 January 2027):** for liana cutting the summary carries the **$59** of the deeper note, [liana_e20](../liana_e20/README.md), not the $48-52 here: that note counts the Sabah department's own climber cutting as partly happening anyway and gives a single cutting a shorter life.

All money is 2025 US dollars. "Expected" (E20) is all discounted spending over all discounted tonnes in 200,000 draws, refusals and failures included. Only carbon still standing at year 30 counts, as in [classc_e20](../classc_e20/README.md). Tags: [S] opened source, [D] derived, [A] assumed, [U] search extract or unverified. Rebuild: `python3 -B switch_south.py`.

## Designs and prices

The first, third, sixth and seventh designs were stated before the first run; the other three were added by the checker after seeing those results.

| Switch | Floor | Central (works and allowed) | Expected | 10th percentile | Draws at $20 or less |
|---|---:|---:|---:|---:|---:|
| Cut all lianas in logged forest, Sabah, twice | 2.5 | 23.8 | **51.5** | 20.1 | 9.9% |
| The same, once | 1.82 | 21.3 | **48.5** | 17.3 | 14% |
| Cut lianas on about 5 crop trees a hectare, twice | 3.67 | 85.7 | **291** | 64.8 | 0.3% |
| Cut lianas on 10 crop trees, once | 1.89 | 38.2 | **117** | 26.5 | 5.6% |
| All lianas once, liana-rich forest, low-wage labour (no real site) | 1.0 | 25.9 | **82.4** | 16.8 | 13% |
| Breach walls of abandoned shrimp ponds | 8.39 | 143 | **298** | 152 | 0% |
| Less grazing and fewer feral animals, arid Australia | 2.1 | 37.9 | **232** | 60.4 | 1.0% |

The floor sets every input at its good end at once. It is a bound, not a design.

| | All lianas, twice | Five crop trees | Ponds | Grazing |
|---|---|---|---|---|
| Cost, $/ha/year (expected, levelled over 30 years) | 26.8 | 2.77 | 287 | 11.5 |
| Net gain, t CO2/ha/year (expected, after all discounts for failure) | 0.42 | 0.022 | 0.96 | 0.049 |
| Documented basis | [USD 140-330/ha](https://www.biorxiv.org/content/10.64898/2026.03.02.709120v1.full.pdf) and +1.31 t C/ha/year above ground [S] | [$1.50/ha, 3.2 t CO2/ha in 30 years](https://news.mongabay.com/2024/02/freeing-trees-of-their-liana-load-can-boost-carbon-sequestration-in-tropical-forests/), modeled [S] | about $1,000-3,900/ha [U]; 30.6 t C/ha of wood after 15 years [U] | 1-2 t CO2/ha/year possible in wetter mulga [U]; cost assumed |
| Would it happen anyway | mostly not [A] | mostly not [A] | partly: ponds can recolonise [A] | often: trees follow rain |
| If management stops | no yearly cost after the second cut; lianas return; the extra wood stays unless the forest is logged or cleared | same | lost if ponds are rebuilt | recruitment stops; grown trees may stay |
| Least monitoring | matched uncut plots, laser or field survey at years 0 and 10; satellite shows the cutting for under a year | same, smaller effect and harder to see | tide and tree cover by satellite, a few plots | matched land outside the fence |
| Real place | Ulu Segama-Malua, Sabah | Belize concession | Indonesian pond sites | 182 Australian projects |
| Supply | about 0.069 Mt CO2 for each year of cutting at Sabah's past pace [D, U] | not established | no area established | 0.17 Mt a year on the 3.4 Mha credited [D] |

## Lianas: why $2 becomes $24, then $52

**The operation.** Sabah's forestry department reports about 54,976 ha of silvicultural treatment, including climber cutting, in 2008-2017 [U: its pages would not open]. The [Sabah Biodiversity Experiment](https://www.biorxiv.org/content/10.64898/2026.03.02.709120v1.full.pdf) (preprint) measured logged plots by airborne laser: 6-9 years after cutting they were gaining 1.31 t C/ha/year more [S]. Elsewhere, [26 studies](https://pmc.ncbi.nlm.nih.gov/articles/PMC8948070/) report much faster growth, lasting at least 19 years in the longest study [S].

| Step from the published sum to this note | $/t CO2 |
|---|---:|
| Paper's own inputs, no discounting (235 USD, 1.31 t C, 25 years) | 1.96 |
| Study rules: 7.5% discounting, 30 years, roots, fees | 3.60 |
| $120 per cutting instead of $117.5 | 3.67 |
| Overhead and monitoring | 4.96 |
| Cut lianas rot | 5.52 |
| Extra growth lasts 12 years, not 25 | 8.28 |
| Gain 1.0 instead of 1.31 | 11.4 |
| Thinning later removes 15% of the extra | 14 |
| Additionality, leakage, yearly loss (central) | 23.8 |
| Failures, chance of no gain, spread (expected) | 51.5 |

**Why 1.0, not 1.31.** One site; carbon inferred from canopy height; 6 of the 16 plots not placed at random; no height survey before cutting. The paper's ±0.13 looks too narrow: its own height difference between cut and planted plots is 2.1 ± 0.6 m, nearly 30% either way [D]. Other trials point both ways: Panama 2.43 t C/ha/year over three years [U] and, in a model fitted to it, [18 t C/ha after ten years](https://par.nsf.gov/biblio/10343692), two thirds of it in the first three [S]; [no effect in dry forest](https://doi.org/10.1007/s00442-021-04877-z) [S]; median growth effect outside the Neotropics only 29% [S]. With 1.31 certain the expected cost is $30.3; with 0.7, $105; with 0.35, no net removal.

**What else moves it** (expected, two cuttings): growth gain lasting 20 years $36.1, 9 years with 1.31 $41.4; $235 per cutting $77.7; half cut anyway $89.6; 5% yearly loss $140; no decay of cut lianas $33.6.

**One cutting** is $35.9 if gain (1.0) and life (12 years) match two cuttings, $24.6 if it also costs no more than about $120, and $127 if the gain lasts 6 years. The meta-analysis finds the biomass effect 18% larger with each repeat, so some loss is likely.

**Crop trees only** fails on monitoring and on rot: the climbers cut from five trees hold perhaps 0.65 t CO2 [A], against a gain of 2.5 spread over 30 years. Without that charge the figures are $87.2 (five trees) and $35.2 (ten trees, one cutting). Neither is usable: the carbon in cut climbers has not been measured, and crop trees are grown to be felled.

**What would settle it:** repeat laser surveys over randomised, cut-only blocks at the [Malua removal experiment](https://eprints.whiterose.ac.uk/id/eprint/208679/) (320 ha, cut in 2019). That is the single most useful measurement here.

## Ponds

Restoration at documented prices is dear per hectare, and an owner must be paid (assumed $0-300 a year). Even with the owner paid nothing the expected cost is $196, at $1,000 a hectare $212, and with 85% success $204. This replaces neither measurement nor the [classc_e20](../classc_e20/README.md) paper case of $21, which assumed $100-600 a hectare, no owner payment and higher success. No source read here supports so low a cost for breaching alone; one that did would reopen it.

## Grazing and feral animals: how much was real

The [university release](https://phys.org/news/2024-03-forest-regeneration-offset-carbon-emissions.pdf) on 182 Australian projects reports over 27 million credits on 3.4 Mha, almost 80% with negative or negligible change in tree cover, woody cover up 0.8% of the credited area, and changes that mirrored neighbouring land, most likely rain [S]. The regulator and a review defend the method [U]. We give a 75% chance that removing animals adds nothing [A]; at 25% the expected cost would be $77.7. Charging nothing for lost grazing (against the rules) gives $77.1.

## Already priced elsewhere

- **Grazing exclosures, Tigray:** $59 expected in [forest_design](../forest_design/README.md). Not redone.
- **Fire breaks and assisted regrowth of idle grassland:** $147 expected in [classc_e20](../classc_e20/README.md).
- **Earlier savanna burning** ([fire_e20](../fire_e20/README.md)) remains cheaper than anything here.

## Limits

- PAPER CASES: no paid liana or pond project was read.
- The journal version of the Sabah paper refused access; only the preprint was read. Several cost and carbon figures are search extracts ([sources.csv](sources.csv)).
- Albedo, effects on wildlife (lianas feed many animals) and carbon after year 30 are left out.
- Liana gain, duration, failure chances and grazing costs are judgments ([inputs.csv](inputs.csv)). The first session changed nothing after its first run except output columns, a supply formula and the step table; the checker's changes are below.
- Not searched: Chinese grazing bans, African miombo, dry-forest fencing.

## Independent check (1 January 2027, second AI session)

**Confirmed.** The first version re-ran byte-identical. The Sabah preprint was re-read: +1.31 t C/ha/year is the gain of cut over planted plots, so "also planted" was not a reason to mark it down. Duration (12 years) is fair: the model fitted to Panama slows after year 3, trees there thin by year 7, and the longest study still sees faster growth at year 19. Ponds and grazing were not re-sourced.

**Changed, after seeing the first results.**

| Input | Before | After | Why |
|---|---|---|---|
| Cost per cutting, $/ha | 105 / 170 / 330 | 70 / 120 / 250 | the preprint uses $140-330 once for a treatment that was two cuttings; its wording is not explicit. A Bolivian time study (23.6 person-hours/ha) supports the lower half |
| Liana gain, median t C/ha/year | 0.7 | 1.0 | 1.31 was measured at this site, and a 15% chance of no gain is counted separately |
| Rot of climbers cut from crop trees | left out | 0.65 t CO2/ha | omitted loss; size is judged |

Expected: all lianas **118 -> 51.5** (central 53.4 -> 23.8, floor 4.22 -> 2.5); crop trees **87.6 -> 291** (central 37 -> 85.7, floor 3.54 -> 3.67).

**Is a figure below $38 hiding here?** Possibly, not demonstrably. It appears only when one uncertain input is fixed at a favorable value: 1.31 taken as certain ($30.3), growth gain lasting 20 years ($36.1), no rot of cut lianas ($33.6), or one cutting doing the work of two ($24.6-35.9). The very low costs in the literature ($8.64/ha on average in Africa and the Americas; $15/ha in Bolivia about 2000) come from places where no carbon gain was measured beside them; pairing them with Sabah's or Panama's gain is not a design. A one-cutting arm with repeat laser survey is the test worth having.

**For the summary page:** Cutting lianas once or twice in logged forest is a paper case at an expected cost of about $50 per net tonne, stored for decades only, and its size rests on one Sabah trial.
