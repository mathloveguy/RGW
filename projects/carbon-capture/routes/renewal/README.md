# Can cheap, short-lived forest storage be renewed into a 1,000-year removal at $20?

> **1 January 2027, later finding:** the $12.5 first cost and the $26-28 renewal fund below are superseded. With measured survival, 1,000-year renewal needs at least $81 a tonne on documented land and $44-62 on modeled land ([standing note](../standing_e20/README.md)). Details are in dated lines at the end of this note.

31 December 2026. AI desk work: nothing was measured and no expert has reviewed it. Costs are 2025 US dollars per net tonne of CO2, before credits or product revenue. Tags: [S] read in the source, [D] derived, [A] assumed, [U] unverified, [N] from a sibling note.

> **Nothing here is durable removal, and nothing here passes the $20 test.** Forest regrowth is class C: decades. The costing pays for land to year 30 only. The "renewed" figures price a promise to keep replacing lost forest, resting on a fund and an institution lasting 1,000 years. They must not be added to, or quoted as, class A supply. No site is documented: every forest figure is a paper case on modeled land.

## Answer

1. **Whether decades-long regrowth costs $20 or less depends on judgments, not measurements.** On the cheapest modeled land the expected cost is **$12.5** (10th-90th percentile $7.3-23) with this note's assumptions and **about $28** (10th percentile $15; over one draw in ten removes nothing) with the second model's ([below](#independent-check-31-dec-2026-second-ai-session)). On the median site it is $87 or $193.
2. **Supply is modest and uncertain.** On the first set of assumptions, sites expected at $20 or less hold 41 Mt a year on Busch's discounted-tonne basis (about 60-85 Mt of physical tonnes a year, averaged over 30 years). On the second set it is 7 Mt (10-14 physical). The 20% uptake figures in [supply.csv](supply.csv) are an assumption with no evidence behind it.
3. **Renewed for 1,000 years, it does not meet $20 even on the first set.** The lowest expected fund is **$28 at 2% real interest and $26 at 3%**. That assumes bought land, lost forest regrowing in place and a steward that never fails. Without discounting, and stopping the sum at year 1,000, it is $144.
4. **If the steward can fail, almost nothing is left.** With failure rates like those of rated companies, about **3%** of the tonne is expected to remain in storage at year 1,000. The cost per tonne still stored is then about $900-1,000 at 2-3%, and about $5,000 undiscounted.
5. **Replacing forest with durable storage works better, but costs more than $20.** Moving everything to underground storage of fermentation CO2 in year 50 costs $49 at 2%, and 84% is expected to remain. Counting steward failure, that is $58 per tonne still stored: hardly less than buying the durable route today ($45-75, [sibling note](../biogenic/README.md)).
6. **No forest land is expected to cost $5.** The study's statement that regrowth "would pass" $5 at 40-70 Mt a year does not hold: the same land costs $8.4 centrally and $12 expected, before the second model's changes.

**AI judgment: the owner's goal is not shown to be met.** Regrowth takes carbon from ordinary air, and may do so near $12-30 for a few decades, but no documented site or programme shows it, and it is not durable removal.

## What forest regrowth costs

The base is [Busch et al. 2024](https://www.nature.com/articles/s41558-024-02068-1) [S]: 138 low- and middle-income countries, a median of $23.80 per tonne for natural regeneration, and 12.0 Gt over 30 years at $20 or less (2020 dollars). It includes 30 years of land rent and establishment (protection in the first 3-5 years only), leaves out programme, transaction and offsite costs, and assumes no re-clearing. Its cost is dollars per **discounted** tonne (5% a year), which is a levelized cost. If rent is paid yearly, moving to 7.5% changes it by about -9% to +6%; if the land must be paid for up front, it rises 16-35% (second check, a separate scratch calculation kept outside the repository).

| Case | $/t |
|---|---:|
| Stress: median site, high loads (partly assumed) | 221 |
| Central: median site / cheapest land | 67 / 8.9 |
| Best: cheapest land, every load favorable (paper case) | 3.9 |
| **Expected, cheapest land, this note's assumptions** | **12.5** |
| Expected, cheapest land, second model's assumptions | 28 |
| Same, corrected for darker land (albedo) | 16 |
| Expected, assisted regeneration on the same land | 18 |
| Expected, median site | 87 |

"Cheapest land" means sites up to $4.35 on the Busch curve. The loads added are:

- **Loss by year 30:** 1.2% a year, median [A]. Unpaid regrowth does worse: 2.3% in Brazil's [Atlantic Forest](https://uriartelab.e3b.columbia.edu/sites/uriartelab.e3b.columbia.edu/files/content/Research%20Publications/2022/Piffer_2022_Environ._Res._Lett._17_045009%20TURNOVER%20RATES.pdf) [D from S], 2.9% rising to 7.4% in the [Brazilian Amazon](https://eprints.whiterose.ac.uk/156696/1/2.manuscript_NatureSustain_accepted%20%28002%29.pdf) [S], and about 3.5% in [southern Costa Rica](https://datadryad.org/dataset/doi:10.5061/dryad.31vb2c3) (half recleared within 20 years) [D from S].
- **Leakage** (farming displaced elsewhere): 5-40%. The top is the [forest-sector mean of 39.6%](https://ideas.repec.org/a/eee/forpol/v115y2020ics1389934119305064.html) [S].
- **Transaction and monitoring:** median $1.5 [A]. Four projects ranged from [$0.09 to $7.71](https://ideas.repec.org/a/spr/masfgc/v19y2014i8p1209-1222.html) in 2010 dollars [S].
- **Land that would regrow anyway:** 0-30% beyond Busch's own deduction [A].
- **Overhead, landholder premium and slower growth than modeled** [A].
- **Albedo**, in a separate row only: 66% of real project pixels lose [at least a fifth](https://www.nature.com/articles/s41467-024-46577-1) of their climate benefit [S].

**Where.** Busch puts 56% of low-cost reforestation in Latin America, 33% in Asia and 11% in Africa. That split includes plantations and sites up to $50; I found none for the cheapest regrowth land. Regeneration does best against plantations in western Mexico, the Andes, the Southern Cone, West and Central Africa, India, southern China, Malaysia and Indonesia [S].

**Supply basis.** Busch discounts tonnes at 5% a year; physical tonnes are 1.5-2.1 times higher, depending on when growth happens [D]. Its supply also moves a lot with its own choices: at $10 it is 5.9 Gt in the base case, 1.4 Gt with periodic re-clearing and 1.7 Gt with a narrower suitability map ([bio note](../bio/README.md)).

**Plantations are not cheaper** without wood sales: $54 at the medians, or $113 if wood products are not counted, before any load [D].

**Century storage (class B) costs more:** buried wood $72-91 and field biochar $112 centrally ([sibling note](../replication/biomass/README.md)).

## What renewal costs

The fund is the money needed on the day the $12.5 forest is grown. It pays for later land, guarding, replacements, and spare stock for the 20 years a replacement takes to grow.

| Expected fund, $ per tonne | 0% (stops at year 1,000) | 1% | 2% | 3% | 5% | Stored at year 1,000 if the steward can fail |
|---|---:|---:|---:|---:|---:|---:|
| Rent land; replace losses on new land | 580 | 73 | 44 | 35 | 27 | 3% |
| Buy land; replace losses on new land | 422 | 62 | 42 | 36 | 30 | 3% |
| **Buy land; lost forest regrows in place** | 144 | 34 | **28** | **26** | 25 | 3% |
| Buy land; replace losses with fermentation CO2 | 83 | 51 | 40 | 35 | 30 | 68% |
| Move everything to fermentation CO2 in year 50 | 80 | 61 | 49 | 41 | 32 | 84% |

For the cost per tonne still stored, divide by the last column ([renewal.csv](renewal.csv)).

**Physical expectation.** No interest rate changes these figures ([survival.csv](survival.csv)):

| Expected share still stored | 100 years | 300 years | 1,000 years |
|---|---:|---:|---:|
| Guarded forever, never renewed | 36% | 9% | 0.5% |
| Renewed, but the steward can fail | 75% | 32% | 3% |
| Moved to fermentation CO2 in year 50 | 86% | 84% | 84% |

Steward failure is set at 0.22-0.92% a year. That matches the 20% and 60% chances of default within 100 years for AAA and BBB firms, quoted by [Badgley et al. 2022](https://www.frontiersin.org/articles/10.3389/ffgc.2022.930426/pdf) [S]. If half the forest outlived its steward unaided, the $28 case would be $55 per tonne still stored.

**A check you can do by hand.** Paying *c* every *T* years forever costs *c*/(1 - e^(-*rT*)). A dollar every 30 years is $2.22 at 2% and $1.69 at 3%. At zero interest it is unbounded ($34 if cut off at 1,000 years; [special_cases.csv](special_cases.csv)).

## What would bring it to $20

For the renewed tonne, all of these together, on this note's forest assumptions ([conditions.csv](conditions.csv)):

- a real return of 2-3% a year or more, for 1,000 years;
- a steward that never fails;
- bought land on which lost forest regrows by itself, at about $3 per lost tonne;
- a first cost of at most $8.5 at 2% or $9.5 at 3%, which leaves 19 or 25 Mt a year (discounted-tonne basis). On the second model's assumptions, few or no sites are that cheap.

With losses replaced on new land, the first cost must be at most about $7.5 at 3%. With fermentation CO2, $20 is out of reach at 2-3% even on free land. At the $12.5 first cost, only rented land with a real return above 14% gets there. **With no discounting, or if the steward can fail, no expected case holds.** With every input favorable (paper case), the fund is about $7 at 2-3%, but $31 undiscounted, and about $60 per tonne still stored at an AAA-like failure rate.

## How published methods treat this

| Method | What it assumes | $12.5 becomes |
|---|---|---:|
| [Buffer pool](https://www.frontiersin.org/articles/10.3389/ffgc.2022.930426/pdf), 8.7-19.2% | covers 100 years; fires used about 95% of the fire share in under ten | 14-16 |
| [Moura-Costa tonne-years](https://carbonplan.org/research/ton-year-explainer), 30 years stored | ignores re-release; CarbonPlan calls it physically invalid | 22 |
| Lashof tonne-years, 100- / 1,000-year view | ignores warming after the cut-off | 51 / 550 |
| [Social value](https://www.nature.com/articles/s41586-023-06153-x) (Groom and Venmans), 50 years | worth 0.33-0.5 of a permanent tonne in avoided damage | 25-38 |
| [Equivalent permanence](https://www.cl.cam.ac.uk/~avsm2/2023-ncc-permanence/document.html) (Balmford) | 0.26-0.39, for forest-protection projects | 32-48 |
| [Horizontal stacking](https://carbonplan.org/research/permanence-calculator-explainer) | someone renews for 1,000 years | the table above |

Only the buffer pool gives $20 or less, and it promises only a century.

## The strongest arguments

**Against**

- Real programmes have delivered little. In 182 Australian regeneration projects, woody cover rose [0.8% and tracked neighbouring land](https://www.nature.com/articles/s43247-024-01313-x), while 27 million credits were issued [S]. The auction prices, AU$10-17 a credit, are therefore not a cost per real tonne. Humbo delivered 54% of its forecast [N].
- Nothing is paid after year 30, so an average tonne is covered for under two decades.
- Re-released CO2 warms for centuries. Storage of [under 1,000 years is insufficient](https://www.nature.com/articles/s43247-024-01808-7) to neutralize fossil CO2 [S].
- The equivalence is financial. A fund does not hold carbon.
- Fire, drought and pests are [climate-driven risks](https://doi.org/10.1126/science.aaz7005), so losses may rise with the warming being offset. My loss rate is constant, which is favorable.
- Forests stop gaining carbon, and cheap hectares are finite.
- [Few human institutions last](https://carbonmarketwatch.org/wp-content/uploads/2023/09/FINAL-CMW-version-of-temporary-storage-paper.pdf) more than a few hundred years [S].
- Moral hazard: a cheap promise can excuse emissions.

**In favor**

- If every loss really is replaced at once, the climate outcome is [the same as durable removal](https://www.nature.com/articles/s43247-024-01808-7) [S]. The weakness is the promise, not the physics.
- It can start now with known methods. It may help lower peak warming and buy time for durable routes to become cheaper (an argument, not tested here).
- Temporary storage has real, if smaller, social value.

## How the rebuild compares

I saved my figures (in a file kept outside the repository, copied into the script's `frozen` table) before opening the [frontier](../frontier/README.md) and [bio](../bio/README.md) notes. **It was not fully blind:** the assignment had told me the 40-70 Mt a year, the $23.80 median, the 12 Gt and Humbo's cost of about $11.

- **Agree:** the cost curve, and the scale of supply, though at a different price.
- **Differ on price:** those notes cut tonnes for a buffer and leakage but kept the $5 price label. I also charge losses, overhead, landholder premium and non-additional land, which gives $12. The second model adds selection bias, project failure and longer guarding.
- **Corrected after opening them:** the highest transaction cost, now in 2025 dollars, moved the documented case from $204 to $221.
- **A real project is similar:** Humbo in Ethiopia cost $10.7-11.8 [N], without community labor or lost grazing.

## Limits

- Most loads are judgments. Loss under a paid steward, uptake and leakage matter most and are unmeasured here.
- Curve points other than $20, $50 and $100 were read from a figure. The 2020-2025 price factor (1.22) is recalled.
- Groom and Venmans, Anderegg, Pan and Pearson were read as abstracts only. Griscom's full text would not open. See [sources.csv](sources.csv).

`python3 -B renewal.py` rebuilds every table in about 10 seconds.

## Independent check (31 Dec 2026, second AI session)

Own code: a separate scratch calculation, kept outside the repository. Not expert review.

**Confirmed.** The script ran twice with exit 0 in about 10 seconds; all CSVs were identical to each other and to the files. $12.5, its percentiles, the 41 and 79 Mt, the renewal closed forms (also summed year by year), the 3% and 84% surviving shares (68% for case E; 70% unweighted) match. Reopened: Busch and its supplement, Piffer, Wang, Pearson, Pan, Badgley (default rates, fire buffer), Hasler, Brunner; all say what is cited. Anderegg, Griscom and the Groom and Venmans and Balmford figures were not rechecked.

**Corrected (old -> new)**

- "Can meet an expected $20" -> depends on assumptions; $12.5 and about $28; no site documented.
- "Potential supply 41 Mt" -> 41 on a discounted-tonne basis, 61-86 physical; second set 7 (10-14).
- "Documented: highest published loads" $221 -> relabeled a stress case (two loads assumed, and higher loss rates are published).
- "Needs at least 3% real return" -> 2% also works if the first cost is at most $8.5.
- "Partly meets the goal" -> not shown to meet it.
- Ledger: paper case stated, protection years 1-5 only, supply basis, one row added.

**Is $12.5 an expected value?** It is a correct ratio of expectations over the stated distributions. But the site cost is a point on a model curve, most spreads are judgments, no site is documented, and there is no weight on a project adding nothing. Choosing the cost tier is a decision; loss, delivery, failure and the true land rent are unknowns.

**The second set of assumptions** (all judgment [A]; [forest_costs.csv](forest_costs.csv)):

| Change, on the same land | $/t if it alone changes |
|---|---:|
| Yearly loss median 2% instead of 1.2%, still below unpaid rates | 14.8 |
| Delivery against model, median 0.8 instead of 0.9 (Humbo 54%) | 13.4 |
| Land rent on the cheapest cells 1.0-2.2 times higher (mode 1.3) | 16.3 |
| 15% of projects add nothing (Australia) | 14.7 |
| Guarding in years 6-30 | 14.9 |
| **All together** | **27.6** |

No single change breaks $20; together they do. The rent factor follows a shrinkage argument: cells picked for low modeled rent partly have underestimated rent. If 10-20% of the spread in Busch's site costs is model error, the factor at this tier is about 1.4-1.8; that share is not measured. Delivery and selection may overlap. Expected values between about $12 and $45 seem defensible to me, centred near the high $20s.

**Real programmes.** Humbo ($10.7-11.8 per delivered tonne, 2,728 ha, US$653,303 spent 2006-2010 per its [case study](https://assets.publishing.service.gov.uk/media/57a08a85e5274a27b2000639/AfricanAgCarbon-CaseStudy-Humbo.pdf)) and the Australian projects above. I found no second measured cost per real tonne. Delivering 41 Mt a year would take millions of hectares, thousands of times Humbo.

**Weak points that remain.** Land purchase at 25 years' rent is cheap when the fund earns only 2%. The fermentation price is held flat for centuries. Leakage, additionality and albedo rest on broad averages. The $5 and supply figures elsewhere in the study use the same discounted tonnes.

**Sentence for the summary.** Letting forest regrow on the cheapest modeled land may cost roughly $12-30 a tonne (the two AI estimates), for class C storage only (decades), with no documented site; a 1,000-year renewal of it is a financial promise that does not reach $20.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Forest, settled.** Class C (decades): expected $63 a net tonne on priced pasture in Acre, $96 in Pará and $24 on unsited modeled land; no examined documented deployment is at an expected $20 or less, and renewal for 1,000 years costs at least $41 ([forest reconciliation](../replication/reconcile_forest/README.md)). This note's forest figures ($12.5, about $28, and the $26-28 renewal) are superseded; its 1,000-year arithmetic stands.

**Later finding (1 Jan 2027):** The 1,000-year renewal figure of at least $41 is for the reconciled modeled case; the [design note](../forest_design/README.md) gives $38-46 on modeled land and at least about $71 on documented land.
- (1 Jan 2027 session) **Other land routes, class C.** Regeneration on cropland, trees in pasture or among crops, soil carbon, mangroves and grazing are now costed with failures counted: none reaches $20, the lowest documented at scale is about $90, and no documented programme has a measured gain on its own land ([class C note](../classc_e20/README.md)).
- (1 Jan 2027 session) **Survival of regrowth measured; forest design figures moved.** The best design on documented Acre land is now about $58 per net tonne (range $42-82), not $48, and the far-western zone about $45 ($31-63), not $37, with documented supply about 0.09 Mt a year ([standing note](../standing_e20/README.md)). *Corrected, 1 January 2027:* the renewal method has since been re-priced with that survival: at least $81 a tonne with the documented Acre design, $67-105 far west, $44-62 on modeled land ([family part](../standing_e20/README.md)).
- (1 Jan 2027 session) **Forest family re-priced with measured survival, checked.** Carry: ordinary programme on documented Acre land $77 a net tonne (51-114), Pará $117, modeled land $29, not $63, $96 and $24; real programmes about $77-92 if payment stops, not $45-83; renewal for 1,000 years at least $81 (documented Acre), $67-105 (far west) and $44-62 (modeled), not $71, $56-77 and $38-46. Class C; the loss on paid land is inferred ([standing note, family part](../standing_e20/README.md)).
