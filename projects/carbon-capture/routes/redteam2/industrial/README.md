# Industrial free rides: can an existing operation bring air removal to $5?

> **Later findings (1 January 2027):** a coarse expected cost now exists for the Attarat ash, $800 a net tonne, possibly several times too low ([pruned_e20](../../pruned_e20/README.md)).

This note looked for places where industry already spreads, turns or stores alkaline material in open air, so that extra CO2 uptake might cost almost nothing. **None reaches $5 or $10 per net tonne, and none reaches $20 at a documented site.** The lowest defensible figure is a ceiling of $20 for farming bauxite residue ("red mud"), counting solid carbonate only. It assumes all reactive calcium carbonates, which nobody has measured in open air, and I found no unfarmed site to apply it to. This is AI desk work from 31 December 2026, corrected once by a second AI session (end of note): no measurement, no quotes and no expert review.

Costs are 2025 US dollars per net tonne of CO2 from ambient air, before credits or revenue; input price years are mixed. Tags: [S] read in an opened source, [D] derived in [`attempt.py`](attempt.py), [N] sibling note, [A] assumed.

## Result

| Candidate | Documented-worst | Central | Best-defensible | Tonnes a year, central / best | Class |
|---|---:|---:|---:|---|---|
| Farm bauxite residue where it is not farmed now | 1,930 | 310 | 20 | 3,800 / 42,000 | A for calcite; not shown for dissolved soda (all of the central uptake) |
| Wet and harrow Attarat oil-shale ash, Jordan (**unproven**) | 12,700 | 380 | 27 on paper | 11,000 / 119,000 | A |
| Hold crushed concrete longer in lower stock | 31,000 | 3,900 | 59 | 300 / 17,000 | A |

"Documented-worst" mixes unfavorable published and assumed values; "best" is favorable and not a forecast.

## Candidates dropped

Three were kept (above); the Attarat ash had been left unchecked by the [ash note](../../evidence/ash/README.md).

| Candidate | Why it might win | Verdict |
|---|---|---|
| Gypsum added to bauxite residue | supplies calcium | Dropped: gypsum alone is [$117 per tonne of CO2](https://icsoba.org/assets/files/publications/2025/Papers/BR01%20-%20Bauxite%20Residue%20CO2%20Mineral%20Sequestration%20Assessment.pdf) [S]; see the check below |
| Lime-softening plants, lime sludge, pulp-mill lime mud, soda-ash beds | water or solids already exposed | Dropped: by-product CO2 would otherwise be vented [D], or the solid is already carbonate ([ash note](../../evidence/ash/README.md)) [N] |
| Greek and Turkish high-lime lignite ash | conveyors already spread it | Dropped: no dump uptake data found |
| Cooling towers, ventilation, dust control, de-icing | air or spreading already paid for | Dropped: the base must be bought ([sweep](../../sweep/README.md)) [N] |
| Kiln dust; lime-treated mine water | reactive; already pumped | Dropped: small or reused flows; bought lime's kiln CO2 offsets uptake [A] |

## 1. Bauxite residue farming

**What exists.** At Aughinish, Ireland, screw-driven vehicles and farm machinery work each layer until its [causticity is below 30% and its pH below 11.5](https://icsoba.org/assets/files/publications/2017/BR01%20-%20Bauxite%20Residue%20Disposal%20Area%20Rehabilitation.pdf) [S]. The site makes 1.37 Mt of residue a year on 183 ha [S], in layers of [about 0.6 m](https://papers.acg.uwa.edu.au/d/1504_14_Willan/14_Willan.pdf) [S].

**Uptake is small.** A typical liquor holds [19 g/L of caustic in 24 g/L of total alkalinity](https://icsoba.org/assets/files/publications/2025/Papers/BR01%20-%20Bauxite%20Residue%20CO2%20Mineral%20Sequestration%20Assessment.pdf) [S]. Taking it to 30% causticity, in the water left at 70% solids, absorbs only **2.1 kg of CO2 per tonne of residue** [D]. On the water present at placement (58% solids) the same end point is 3.5 kg/t [D]; the central case uses the midpoint, 2.8. I found no measured open-air uptake in kg per tonne.

**The best case uses 11.8 kg/t:** all the reactive calcium turned to calcite (a calculated value for a typical residue with flue gas and stirring [S]). Adding the caustic (3.4) would give $17, but the liquor otherwise returns to the refinery or is discharged, and soda that reaches the sea takes up CO2 there anyway, so it is not counted in the best case. The evidence on calcium points the other way:

- The same paper reports that reactive calcium survives in the top 15 cm of a 14-year-old deposit in Texas and calls passive uptake probably close to negligible [S].
- In outdoor tests without added calcium, only the [pore-water alkalinity](https://doi.org/10.1016/j.jhazmat.2016.12.020) reacted [S, abstract].

**Baseline.** Farming is already done for strength and storage space at Aughinish, and layers are [turned by machine at Pinjarra](https://aacom.apps.alcoa.com/australia/en/pdf/ltrms-pinjarra-refinery.pdf) [S]. Uptake there is not additional. The best case borrows its 3.6 Mt/y from Queensland Alumina, which [already farms and uses seawater](https://international-aluminium.org/wp-content/uploads/2022/04/BRManagementGuidance.pdf) [S]. **Documented additional supply is therefore zero.**

**Cost.** In the best case, five extra passes at $100 per hectare [A] cost $7.2 per tonne; monitoring and registry at 42,000 t/y cost $12.4 [D on N]. With the best prices, the total is $91 at 2.1 kg/t and $56 at 3.5. If all the work were free, monitoring and the fee alone would still be $12.4 (**PAPER CASE**).

**Not priced.** Liquor returned to the refinery as carbonate needs lime to restore it, which could cancel the gain. World residue of [over 150 Mt a year](https://international-aluminium.org/wp-content/uploads/2022/04/BRManagementGuidance.pdf) [S] gives 0.3-2.3 Mt of CO2 a year if every site took part [D].

## 2. Attarat oil-shale ash

**What exists.** The plant burns about 10 Mt of shale a year, with an [ash content of at least 60%](https://www.powermag.com/attarat-power-plant-unlocks-domestic-energy-source-for-jordan/) [S], so roughly 6 Mt of ash [D]. Brackish well water serves dust suppression and ash disposal [S]; whether the ash is placed wet or dry was not found.

**What is unknown.** I found no free-lime figure, stacking method or natural uptake for this ash. Laboratory ash from another Jordanian deposit held [26% free lime](https://kirj.ee/wp-content/plugins/kirj/pub/OS-2-2023-133-150_20230430165616.pdf) [S]. Free lime cannot be inferred: fluidized beds burn cooler than pulverized firing, and much of the calcium in this sulfur-rich shale may end as sulfate [A]. An [abstract on Attarat shale ash](https://link.springer.com/article/10.3103/S0361521923030072), apparently burned in a laboratory, reports quartz and calcite as main phases and no free-lime figure [S]. All uptake values (5, 15 and 54 kg/t), passes, pass prices and the 0.15 m depth are borrowed from the [Estonian rebuild](../../replication/ash/README.md) [N]. Only the 15 is a measured gain, in a laboratory.

**Cost.** The best case is nine passes at $100 and 1,000 m³ of water per hectare at $0.50 [A]: $17.6, plus $1.8 overhead and $7.5 monitoring.

| Change to the best case | $ per net tonne |
|---|---:|
| Laboratory gain of 15 kg/t | 88 |
| Hired dozer, $200 a pass | 39 |
| Desert evaporation: 4,000 m³ per hectare and lift at $1 [A] | 78 |
| The whole ash flow, 800 ha open at once | 24 |
| Whole flow, all field work and water free (**PAPER CASE**) | 4.4 |

The last row fails the study's handling rule, since the harrowing and water replace no existing operation. **Neither $27 nor $24 should be quoted as a site cost**: the uptake is borrowed from Estonian ash, whose own [rebuild](../../replication/ash/README.md) found no measured field gain, and the water is probably too low for this climate. Jordanian law was not checked.

## 3. Crushed-concrete stock

Recycled crushed concrete already takes up about [11 kg/t](https://www.jstage.jst.go.jp/article/jact/9/1/9_1_115/_pdf) (eight Japanese plants) [S] or [8.5 kg/t during recycling](https://www.nilim.go.jp/english/annual/annual2012/67.pdf) [S]. None of that counts.

An [MIT model](https://bpb-us-e1.wpmucdn.com/sites.mit.edu/dist/a/1711/files/2025/12/siteSpecific3.pdf) says 1 m piles held for 12 months reach 26 kg/m³, against 1.2 in current practice [S]. That is a gain of 16.5 kg/t [D], modeled and not measured. Even with no extra handling, financing $5-a-tonne stock for a year costs $23 per tonne of CO2, and cheap land $10 [D on A]. Some of the gain would have happened later in the road base.

## Why the free rides fail, and what would settle it

Where turning already happens, the uptake is baseline; where it does not, the project pays. Uptake is small (1-54 kg per tonne handled, against the 480 the [challenge note](../../challenge/README.md) says $5 requires for hauled solids), and at 42,000-120,000 t/y monitoring and registry alone cost $7.5-12.4.

The most useful record is a **before-and-after inorganic-carbon profile by depth from one farmed and one unfarmed bauxite-residue layer**, with the liquor analysis. For Attarat, free lime and natural carbonate in placed ash would do the same job.

Limits: pass counts and prices, water, land and overhead are mostly assumed; sources were mostly searched as extracted text, not read in full ([`sources.csv`](sources.csv)); registry fees rise below 100,000 t/y and only the fixed share was scaled, so small cases are too cheap.

Run `python3 -B attempt.py`; it writes [`results.csv`](results.csv) and [`ledger.csv`](ledger.csv).

## Independent check (31 Dec 2026, second AI session)

- The original CSVs reproduced byte for byte; the ledger header matches and no row is at or below $5.
- **Bauxite:** best $17 to **$20** (55,000 to 42,000 t/y), because dissolved soda is not shown to be additional or lasting; central $420 to **$310** (2,800 to 3,800 t/y), uptake 2.1 to 2.8 kg/t. A central case may claim liquor caustic only; a ceiling may add reactive calcite, labeled unmeasured. The cited [20-45 kg/t are flue-gas tests that include soluble carbonates](https://icsoba.org/assets/files/publications/2025/Papers/BR01%20-%20Bauxite%20Residue%20CO2%20Mineral%20Sequestration%20Assessment.pdf) [S]. Natural surface carbonation must be deducted. [Industry guidance](https://international-aluminium.org/wp-content/uploads/2022/04/BRManagementGuidance.pdf) reports farming at several refineries [S]; how many do not farm was not found.
- **Attarat:** figures unchanged, marked unproven.
- **Concrete:** the MIT inputs (1.2 to 26 kg/m³; stockpiling now under a month) are confirmed [S, model]; $59 is a modeled ceiling. Other inputs were not re-opened.
- **Dropped candidates:** gypsum on residue was dropped a little quickly. The $117 is bought gypsum in a flue-gas scheme; waste gypsum beside a refinery would avoid the purchase, and addition worked in an [outdoor pilot](https://doi.org/10.1016/j.jhazmat.2016.12.020) [S, abstract]. It still means moving 3.9 t of gypsum per tonne of CO2 and losing soda [S]; not priced. The other drops seem reasonable; their sources were not re-opened.

**Reconciled** figures are in the result table. **Sentence for the summary:** Using machines that industry already runs on red mud, oil-shale ash or crushed concrete found no documented additional removal at $20 per net tonne or less; the lowest figure, about $20 for farming red mud, is an unmeasured ceiling with no identified unfarmed site.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Gypsum on red mud, now priced.** The check said this candidate was dropped a little quickly. It is now costed: central $2,980, best $44, with no net removal in the documented case ([gypsum](../gypsum/README.md)). It is dearer than farming the mud without gypsum ($20 best), so the verdict stands.
