# Liana cutting, the deeper note

**AI model results from desk work. Nothing was measured by us, nobody was contacted, and no expert has reviewed this.** Storage lasts **decades** only (class C).

**Result.** In the best real place, a protected logged forest in Sabah, cutting lianas has an expected cost of about **$59 per net tonne** (floor $2.6, about $27 if it works and is allowed), and 7% of draws reach $20 or less. This is higher than the $48-52 of [switch_south_e20](../switch_south_e20/README.md) because the forestry department already cuts climbers there [U], so more of it would happen anyway; where the forest will be logged again the expected cost is $240-300. Checked and corrected by a second AI session (end of page).

**Which figure to carry (1 January 2027):** the summary carries this note's $59, not the $48-52 of switch_south_e20, whose liana rows allow only about 5% for cutting that would happen anyway and let one cutting last nearly as long as two.

2025 US dollars; all discounted spending over all discounted tonnes in 200,000 draws; only carbon standing at year 30 counts. Tags: [S] opened source, [D] derived, [A] assumed, [U] search extract or unverified. Rebuild: `python3 -B liana_e20.py`.

## Design and three land cases

Cut all lianas in forest already logged, once or twice (whichever is cheaper in expectation), with uncut blocks and repeat laser surveys. The inputs were fixed before the first run ([inputs.csv](inputs.csv)); the checker changed two afterwards.

| Case | Cuts | Floor | Works and allowed | Expected | 10th percentile | Draws at $20 or less |
|---|---:|---:|---:|---:|---:|---:|
| Sabah, Ulu Segama-Malua: already protected | 2 | 2.62 | 26.6 | **59.4** | 23.1 | 6.8% |
| Sabah timber reserve: logged again | 2 | 2.62 | 334 | **237** | 47.5 | 2.0% |
| Sabah timber reserve: harvest right bought out | 2 | 4.50 | 55.9 | **127** | 57.1 | 0.1% |
| Lowland Bolivia concession: logged again | 2 | 1.24 | 478 | **295** | 45.0 | 3.4% |
| Lowland Bolivia concession: harvest right bought out | 2 | 1.80 | 32.0 | **82.1** | 32.2 | 3.6% |

Only the first is a named place with an owner and a documented activity. All are **paper cases**: no paid liana-for-carbon project was found.

- **Who must agree.** Sabah: the Forestry Department and the licensee, Yayasan Sabah [U]. Bolivia: the concession holder and the forest authority, and for a buy-out probably neighbouring communities [A].
- **Where.** [183,000 ha of logged forest moved to protection](https://news.mongabay.com/2012/08/sabah-protects-700-sq-mi-of-rainforest-in-borneo/) in 2012 [S]. How much still carries heavy lianas was not found.
- **Supply.** At the department's past pace (about 5,500 ha a year [U]), about 0.060 Mt CO2 for each year of cutting [D].

## How sure is the gain?

Not sure. One good measurement supports it, in one place.

| Evidence | Gain | Weight |
|---|---|---|
| [Sabah experiment](https://www.biorxiv.org/content/10.64898/2026.03.02.709120v1.full.pdf), airborne laser, preprint | +1.31 t C/ha/year above ground [S] | carries the Sabah figure |
| [Panama](https://pmc.ncbi.nlm.nih.gov/articles/PMC4629347), 3 years, secondary forest | 2.93 against 0.41 t C/ha/year [U] | short, not logged forest |
| [Sabah 24-year plots](https://stud.epsilon.slu.se/20732/1/kayode-j-20241216.pdf), cutting before felling, student thesis | smaller carbon deficit; growth effect unclear [S] | weak support |
| Department plots in the same reserve (INFAPRO, 2007-2010) | open areas +17.4 cut, +9.3 uncut, t C/ha in 3 years, but from very different starts; in pioneer forest the uncut plots grew more, 22.2 against 17.9 [U] | no clear support |
| [26 studies](https://pmc.ncbi.nlm.nih.gov/articles/PMC8948070/) | large in the Neotropics; elsewhere median 29%; African studies -36% and +12% [S] | Africa not priced |

We use a median of 1.0 in Sabah and 0.9 in Bolivia, with a 15% and 20% chance of no gain [A].

**How fast lianas return is unsettled.** The Sabah department's five plots grew fast for three years, then slowed as climbers recovered; it advises a second cutting for carbon [U]. In Bolivia 22% of stumps resprouted; in the eastern Amazon liana biomass was still about 85% lower after 8 years, and about half that of conventionally logged forest after 30 (cutting and careful logging together) [U, all three]. Satellites stop seeing the cutting [within 12 months](https://eprints.whiterose.ac.uk/id/eprint/208679/) [S].

**Logging damage.** Cutting before felling [did not reduce damage in Cameroon](https://epublications.marquette.edu/liana_articles/341) [U]. Our design cuts after logging and claims none.

## Costs from documents

| Where | Cost | Status |
|---|---|---|
| Sabah, experiment contracts | $140-330/ha | [S]; excludes management and monitoring |
| Bolivia, about 2000 | $15/ha, 23.6 person-hours | [U] |
| Eastern Amazon, before logging | $16/ha | [U] |
| Mean in Africa and the Americas | $8.64/ha | [S] |
| Belize, crop trees only | $0.11 a tree | [U] |

We charge $70-250 a cutting in Sabah and $30-165 in Bolivia, plus 10-45% overhead and $1-8/ha/year monitoring [A]. No vehicle or road cost was found; access is assumed inside these.

## Additionality and the next harvest

Climber cutting is ordinary silviculture in Sabah: about 55,000 ha treated in 2008-2017 and about 16,000 ha targeted for 2018-2027 in this very area [U]. The plan covers about 9% of the roughly 188,000 ha not yet treated [D on U]. We assume the project works outside the plan, and that 15% of its hectares (5-50%) would still be cut anyway [A]: the same pace to year 30 would reach about a fifth of them, some too late to matter, but the worst blocks tend to be treated first. With none the expected cost is $45.4; with a quarter, $60.4; with three quarters, $181.

**Is a protected reserve the right real case?** Yes for the harvest problem, since nobody will log it; but it moves the doubt to what the state does anyway. Blocks in the department's plan, and the area of the existing INFAPRO carbon project in Ulu Segama (planting and tending, including climber cutting), must be left out, or the same tonnes are counted twice. How much liana-heavy forest then remains was not found.

A later harvest gives back 50-100% of the extra carbon, 15-40 years after cutting [A]. If everything goes back at year 15 or 25 there is no net removal. A harvest after year 30 is not counted by the study's 30-year rule, although it would also return carbon (Sabah figure then $56.9).

Buying out the harvest right uses an unsourced $10-80/ha/year in Sabah and $3-20 in Bolivia (from the $16 = 8% of logging profit figure) [A]. At $10 in Sabah the cost is $71; at $80, $198.

## What carries the Sabah figure

From 51.5 (previous note's two-cutting design, rebuilt exactly) to 59.4 with the department's own programme counted. One cutting instead of two gives 76.8 ([bridge.csv](bridge.csv)).

| One change | Expected |
|---|---:|
| Gain 0.7 / 1.31 known | 121 / 35 |
| Extra growth lasts 3 / 6 / 20 years | no removal / 159 / 42 |
| Cost per cutting $70 / $235 | 32 / 90 |
| Net liana carbon lost: none / 1 t C (see below) / 5 t C | 39 / 45 / 123 |
| Yearly loss 5% | 162 |

**Rot is an under-examined input.** Cut lianas rotting is charged as 2 t C/ha, middle value [A], and never repaid, although lianas grow back. Charging 1 t C instead gives $45 (Bolivia buy-out $59). This case was **added after the first run** and the headline was not changed, because no liana carbon stock at these sites was read.

## The measurement that would settle it

A repeat airborne laser survey, with ground plots for liana and tree carbon, over the randomised removal blocks at Malua (320 ha, cut in 2019). Perhaps $30,000-150,000 [A].

It would not, by itself, reach the target. With the length of the effect still unknown, even a gain of 1.8 gives $24. If the effect were also shown to last 20 years, a gain of 1.63 or more would give $20 or less: about an 11% chance under our gain distribution ([test.csv](test.csv)), and that assumes the 20 years.

## Limits

Albedo, wildlife (lianas feed animals) and carbon after year 30 are left out. Several sources are search extracts and the Sabah department's pages would not load ([sources.csv](sources.csv)). Brazil and Africa were not priced for lack of a measured gain in logged concession forest.

## Independent check (1 January 2027, second AI session)

**Confirmed.** The first version re-ran byte-identical and rebuilds switch_south_e20's 51.5 exactly. The gain (1.0, against 1.31 measured) and the life of two cuttings (12 years) stand. Claims from the department's pages come from search text only: the pages returned error 500.

**Changed, after seeing the first results.**

| Input | Before | After | Why |
|---|---|---|---|
| Life of one cutting against two | 5/6 | 2/3 | the department's own plots slowed after three years and it advises a second cutting [U]; the measured gain came from two |
| Would be cut anyway, Sabah reserve | 5 / 25 / 60% | 5 / 15 / 50% | its plan covers about 9% of the untreated area, and a project can work outside it |

Sabah reserve: the better choice becomes two cuttings, the treatment actually measured; **expected 62.5 -> 59.4**, works and allowed 26.9 -> 26.6, floor 2.05 -> 2.62. One cutting alone goes to 76.8. The logged-again and bought-out figures already used two cuttings and do not move.

**For the summary page:** Cutting lianas twice in a protected logged forest in Sabah is a paper case at about $59 expected per net tonne, stored for decades only, and its size rests on one trial.
