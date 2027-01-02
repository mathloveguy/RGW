# Designing carbonation into a nickel mine that is not built yet

**The Dumont result here rests on an assumed brucite content (2 %; no page opened gives a measured one), an unmeasured gain from turning and an assumed winter, and the mine is not built.**

> **Later finding (2 January 2027):** "a quarter of the brucite reacts anyway" is a derived pessimistic case, not a sourced share. Dumont with carbonation designed in passes on every reacted share that a source states (40-55 %: $153-201 against $202; margin as small as $1) if its tailings hold at least 2 % brucite, which is unsupported: no document gives it. On the derived quarter it passes at 2 % only where turning gains 15 t per hectare or more, and from 3 % brucite on every gain. Against the cheapest Canadian machine ($873) the stated shares pass except at the lowest gain. The mine is not built and the gain from turning is unmeasured ([source audit](../evidence/verification_s20/README.md)).
>
> *Since that line (checked):* $153-201 holds for a winter that costs 40 % of the year. With half the year lost the range is $153-241: it passes at a gain of 15 t and fails at 3.2 t (see the last section).

AI model results from desk work, 2 January 2027; nothing measured by this study; nobody contacted; no expert review; checked and corrected by a second AI session, then revised after a source audit and checked again (last three sections). Every case is a PAPER CASE.

**Dumont, designed in with 2 % brucite, meets the target if turning gains about 12 t of CO2 a hectare a year or more, and misses at the low reading of the gain once half the year is lost to cold.** Stable-state expected cost (figure (c)) is $153-241 a net tonne on the reacted shares that sources state (40-55 %) and $190-306 on a derived quarter, against $202. The same retrofit gives $166-262 and $206-333. Baptiste ($225-295 against $175), Crawford ($250-591 against $202) and Turnagain ($278-396 against $175) pass on no reading. No case passes counting the road there (d). Nothing at an existing mine is carried as a pass.

2025 US dollars per net tonne from air. Machine cost from the [common table](../baseline_t3/common_c0.csv): Quebec $1,010 (also used for Ontario), Alberta $873 (used for British Columbia); target 20 % of it.

## The disputed and assumed inputs

| Input | Values | Tag |
|---|---|---|
| Share of brucite that reacts anyway | 0.40, with its source's 2.5 % grade and 66,000 t a year | [S] modelled, [Paulo 2023](https://static1.squarespace.com/static/5806b872ff7c50adea9acb25/t/65e4debcabb59e1f083b0e33/1709498065427/Paulo+et+al.%2C+2023+-+Appl+Geochem.pdf) |
| | 0.50 | [S] a sentence without support, [Zeyen 2022](https://static1.squarespace.com/static/5806b872ff7c50adea9acb25/t/65e4e0cb4687304c21f951ff/1709498583960/Zeyen+et+al,+2022+-+Frontiers+in+Climate.pdf) |
| | 0.55 | [S] second-hand, [MRIWA 2025](https://www.mriwa.wa.gov.au/wp-content/uploads/2025/06/Oskierski-Tech-MRIWA.pdf) |
| | 0.25 | [D] pessimistic case: 39,800 t sampled uptake / 166,000 t possible at Mount Keith |
| Dumont brucite | 1, 1.5, **2**, 3, 5 % | [A]; only "up to 10 %" is published |
| Extra CO2 from turning, t a hectare a year at 20 passes | 15; 3.2; 21 | [A] central; [D] low reading of cells; [D] from the outdoor cells [M] |
| Share of the year in which cold tailings react (Dumont, Crawford) | 0.60; 0.50 | [A]; five months of twelve below freezing give 0.58, six give 0.50 [D] |

Carried ranges use the stated shares, 2 % brucite, 15 or 3.2 t and both winters. The 21 t case is in [readings.csv](readings.csv) and the pass map, not in the ranges.

### Other inputs

| Input | Value | Tag |
|---|---|---|
| Dumont tailings | 38 Mt a year, 630 Mt facility | [S] (105,000 t a day is the expanded rate) |
| Baptiste, Crawford, Turnagain tailings | 39, 44, 33 Mt a year | [S]; Turnagain through an earlier note |
| Areas (Dumont 2,090 ha) | tailings_world_t3 | [D] |
| Brucite: Baptiste, Crawford, Turnagain | 1.8, 1.61, 1.8 % | [S] excerpt; [S] company study, not re-opened; [A] |
| Cold factor at Baptiste; Turnagain | 0.60; 0.35 | [S] estimate by months below freezing, [Power 2020](https://www.remineralize.org/wp-content/uploads/2022/01/Power-et-al-2020.pdf); [A] |
| Extra uptake from thinner lifts | 0 / 18,100 / 33,000 t, scaled by site | [A] model |
| Number of passes; pass price; lift cost | 10 / 20 / 50; $15 / 30 / 60 a hectare; $0.025 / 0.04 / 0.09 a tonne of tailings | [A] |
| Measuring, shared a quarter; one-off study | $0.3 / 0.5 / 0.9 million a year x 0.75; $1 million | [A] |
| Overhead, crediting, rules, closure, weather, underperformance | as in mineral_s20 | [A] |
| Road: mine built; refusal; failure; field test | 0.40 Dumont, 0.35 others; 0.30; site table; $3 million | [A] |
| Machine cost | $1,010, $873 | [D] model of a plant working as designed |

## The four projects

| | Tailings, Mt a year | Brucite | Published tailings plan | Developer on carbon | Earliest stable state [judged] |
|---|---:|---|---|---|---|
| Dumont (dormant, no investment decision) | 38 | 2 % **assumed**; no tailings grade found. A university slide says the materials hold up to 10 % and that tailings took up 8 kg of CO2 a tonne in columns [[S](https://www.uqat.ca/forum-planetere/doc/2_B_Kandji.pdf)] | 630 Mt slurry facility; pit after about year 19; no lift thickness found | none opened; research cells show passive uptake | 2033-35, only if decided about now |
| Baptiste (in assessment) | 39 | 1-2 % in core (company, excerpt); 1.8 used | one facility with waste rock; no lift thickness found | field cells; company says CO2 supply limits | 2035-37 |
| Crawford (approved 2026; decision 2027, production 2029) | 44 | 1.61 % in reserves (company study) | thickened cone, central discharge, 2,300 ha, dam 9-23 m | **mixes concentrated CO2 into the slurry: not air capture**, and it uses the same brucite | 2032-34 |
| Turnagain (no dates) | 33 | 1.8 % **assumed**; no percentage found | not read (file too large) | "carbon mineralization facility"; lab mixing raised one sample 25 % | not before 2036 |

Sources and their status: [sources.csv](sources.csv).

## The designed-in plan ([design_first.txt](design_first.txt))

Discharge sectors laid out from the first day, thin lifts in rotation, same footprint. The mine's own machines turn at marginal cost ($15-60 a hectare a pass, likely $30; contract disking on farms is about $46-55 in a search summary). The permit's tailings monitoring shares a quarter of the yearly fixed measuring cost; carbon assays, sampling and verification are still paid. Study and permit cost $1 million instead of $2 million. Uptake, passes, crediting shortfall and risks are [mineral_s20](../mineral_s20/README.md)'s: nothing shows that designing in raises uptake.

## Results

| $ per net tonne (2 % brucite at Dumont) | Dumont | Baptiste | Crawford | Turnagain |
|---|---:|---:|---:|---:|
| (a) floor | 28 | 39 | 66 | 55 |
| (b) if it works, stated shares | 98-145 | 138-192 | 149-345 | 177-236 |
| **(c) stable, expected, stated shares** | **153-241** | 225-295 | 250-591 | 278-396 |
| (c) as percent of machine | 15-24 % | 26-34 % | 25-59 % | 32-45 % |
| (c) derived share 0.25 | 190-306 | 309-409 | 471-771 | 373-505 |
| (d) with the road, stated shares | 252-400 | 352-463 | 371-879 | 502-717 |
| (d) derived share 0.25 | 314-508 | 485-642 | 701-1,148 | 675-914 |
| Net t a year in (c), stated shares | 12,100-19,300 | 9,000-11,900 | 5,400-12,800 | 6,500-9,300 |
| Chance of never reaching the stable state | 0.86 | 0.84 | 0.84 | 0.88 |

Dumont (c), 2 % brucite, by share, turning gain and winter (bold: misses $202):

| Share reacting anyway | Cold factor 0.60: 21 / 15 / 3.2 t | Cold factor 0.50: 21 / 15 / 3.2 t |
|---|---|---|
| 0.40 | 143 / 158 / 201 | 171 / 189 / **241** |
| 0.50 | 139 / 153 / 193 | 166 / 184 / **231** |
| 0.55 | 138 / 153 / 192 | 166 / 183 / **230** |
| 0.25, derived | 168 / 190 / **255** | 201 / **227** / **306** |

**Tonnes passing on (c): one unbuilt mine, 14,500-21,000 t a year, or nothing.** Against the cheapest Canadian machine ($873, target $175) the stated shares pass at 15 and 21 t with the shorter winter and only at 21 t with the longer one; against the low end of Quebec's ($616, $123) nothing passes. On the stated shares Dumont needs a machine to cost $690-1,200.

## Pass map: how much brucite Dumont needs

Lowest brucite content, percent, at which designed-in Dumont meets the target ([checks.csv](checks.csv); every case in [passmap.csv](passmap.csv), both designs, with Mount Keith):

| Share reacting anyway | Cold factor 0.60: 21 / 15 / 3.2 t | Cold factor 0.50: 21 / 15 / 3.2 t |
|---|---|---|
| 0.40 | 1.41 / 1.56 / 1.99 | 1.69 / 1.87 / 2.41 |
| 0.50 | 1.01 / 1.08 / 1.51 | 1.22 / 1.49 / none |
| 0.55 | 0.94 / 1.00 / 1.41 | 1.17 / 1.44 / none |
| 0.25, derived | 1.66 / 1.87 / 2.83 | 1.99 / 2.37 / none |

"None" means not up to 10 %. More brucite does not rescue the low gain in the longer winter, except on the 0.40 share, whose source pairs it with a larger uptake. At 2 % brucite the lowest turning gain that passes is 0.8-2.9 t a hectare a year with the shorter winter and 9.3-11.5 t with the longer one (derived share 12 and 21 t).

**What was found on brucite.** No measured percentage for Dumont tailings, ore or dunite. Mineral scans of 1,420 samples of this deposit exist, and the abundance of brucite was modelled from them (search summary of an [SRK page](https://www.srk.com/en/publications/estimating-metallurgical-variability-a-case-study) that refused the reader), so the number is known to the owners and could be asked for. A [2015 paper](https://www.imwa.info/docs/imwa_2015/IMWA2015_Hadji_Babacar_Kandji_069.pdf) finds brucite in one sample of pilot-plant tailings and says its excess magnesium "can be attributed to brucite". The oxides (MgO 42.49 %, SiO2 35.10 %, loss on ignition 16.15 %, carbon 0.15 % [S]) allow a balance:

- All silica in serpentine leaves magnesium equal to 10.4 % brucite. Olivine cannot explain it: the sample holds more water than pure serpentine would.
- If all the carbon sits in coalingite, a magnesium-iron carbonate known here, which takes ten magnesium per carbon, 3.1 % brucite is left.

So **about 3-10 % in that one sample [D]**, in line with "up to 10 %" and with the 34 kg of CO2 a tonne of the harsher test, which needs 4.5-5.6 %. It is support for 2 % not being high. It is not a deposit average, so the input stays [A].

**Mount Keith** (idle; target $121, designed-in or retrofit figures for comparison only). At its measured 2.5 % brucite a larger reacted share changes nothing: (c) is $106 / 124 / 190 designed in and $121 / 142 / 218 as a retrofit (21 / 15 / 3.2 t). Only 21 t cells reach the target, the retrofit by under $1. With the lower grade that the other reading pairs with each share, all miss ($123-271). Nothing there is carried as a pass.

## Where Dumont stands: three notes

| (c) | [standing_s20](../standing_s20/README.md) (not revised) | [mineral_s20](../mineral_s20/README.md), retrofit | Here, designed in |
|---|---:|---:|---:|
| Derived share 0.25, 15 t | 199 | 206 | 190 |
| Stated shares 40-55 %, both winters | not split | 166-262 | 153-241 |

The retrofit passes on the stated shares at 15 t with the shorter winter, is on the line with the longer one (199-206), and misses at 3.2 t (208-262).

## What designing in is worth (turning 15 t, cold factor 0.60; share 0.25 derived / 0.40 / 0.50)

| Step, (c) | Dumont | Crawford |
|---|---:|---:|
| Retrofit (mineral_s20) | 206 / 172 / 167 | 510 / 417 / 292 |
| + mine's own machines | 202 / 169 / 164 | 501 / 410 / 287 |
| + measuring shared | 196 / 164 / 159 | 486 / 398 / 279 |
| + one-off inside the mine's assessment | **190 / 158 / 153** | 471 / 386 / 270 |
| Machines at contract farm rates instead | 210 / 175 / 170 | 522 / 427 / 299 |
| Not adopted: $5-40 a pass | 172 / 144 / 139 | 427 / 349 / 245 |

Over all shares, gains and winters it is worth $12-27 at Dumont, $19 or more at Crawford. All three steps are judged, and none is in a published plan. Not charged, in the other direction: extra pipes and discharge points, and idle sectors.

**Pass price.** A farm disk on firm ground is not a dozer on a soft beach: a hired swamp dozer is $185-230 a hectare a pass ([evidence note](../evidence/tailings/README.md)). At $150-260 Dumont is $301-505 and fails everywhere.

The largest line is thin lifts: $76-128 of Dumont's total, against $26-44 for passes and $21-35 for measuring (cold factor 0.60) ([cost_lines.csv](cost_lines.csv)). Its cost per tonne of tailings and its gain are both modeled, never field-tested.

## What could knock the Dumont pass over ([sensitivity.csv](sensitivity.csv))

Turning 15 t, share 0.25 / 0.40 / 0.50 / 0.55: brucite 1.5 % gives $252 / 210 / 168 / 167; **1.0 % gives $380 / 316 / 219 / 202**; a cold factor of 0.58 gives $196 / 164 / 159 / 158, 0.50 gives $227 / 189 / 184 / 183, and 0.45 gives $252 / 210 / 204 / 203, **a miss on every share**.

| Dumont still passes if (2 % brucite, cold factor 0.60) | 0.25, 15 t | 0.40, 3.2 t | 0.50, 15 t |
|---|---:|---:|---:|
| the mean pass price is at most | $47 | $36 | $91 |
| thin lifts cost at most, times the design | 1.13 | 1.01 | 1.60 |

A registry may treat a thin-lift plan written into the permit as the mine's ordinary practice and credit nothing for it; this is only inside the 30 % refusal.

Crawford's figures assume the injection leaves half the brucite for air. That is favorable: the company reports full brucite reaction in both laboratory samples [U]. With a quarter left it is $968 / 787 / 546 (shares 0.25 / 0.40 / 0.50), with a tenth $2,665 / 2,124 / 1,435. With no injection, which is not the plan, $234 / 192 / 164 against $202.

## Measure before the mine is built

Brucite by assay of pilot-plant tailings of that ore first: it costs least and can end the case. Then paired outdoor plots through two thaw seasons, carbon measured in the solids: uptake of untouched thick lifts; extra from about 12 passes a year, and from 10 cm rotated lifts against thick; how much of a soft thickened beach a machine can work, and its cost. Dumont passes if the facility can be credited about **14,400 t a year** on average (0.38 kg per t of tailings): 0.76 times the central draws at share 0.50 and 15 t, 0.99 times at 0.40 and 3.2 t, 1.26 times at the derived share and 3.2 t, all at a cold factor of 0.60 ([needed.csv](needed.csv)). Below that, build the plan without carbon income.

## Limits

- Pass price, shared-measuring fraction, one-off, dates after each company's own, and all risks are judged.
- The reacted share enters by scaling from Mount Keith; it is not a measurement at Dumont.
- Road (d): at a 50 % refusal once built, Dumont is $284-295 on the stated shares and $354 on the derived one (15 t).
- No new dam or land is charged: rotation is assumed to fit the planned footprint, which central-cone and dam designs may not allow. Dust, asbestos and dam safety are barely priced.
- Dumont's and Crawford's surface facilities stop receiving tailings after under two decades.

## Changed after a first result

No input before the check. The changes after the source audit are listed below. Files: `python3 -I newmine_s20.py` (seed 20261231, 200,000 draws; several minutes, parallel processes; imports `../mineral_s20`, and checks first that its loop reproduces that note's) writes [summary.csv](summary.csv), `ratios.csv`, `readings.csv`, `cost_lines.csv`, `supply.csv`, `needed.csv`, `sensitivity.csv`, `checks.csv`, `ledger.csv`, `passmap.csv`.

## Independent check (2 January 2027, second AI session)

The delivered files were reproduced byte for byte; the corrected script gives identical files twice. No design figure changed.

**Confirmed.** The loop reproduces mineral_s20. The chance that a mine is never built is only in (d) (0.40 Dumont, 0.35 others), not in (c). Crawford's injection uses concentrated CO2 and is not air capture. Crawford's 1.61 % is the only grade read in an opened company document; Baptiste's comes from an excerpt; Dumont's and Turnagain's are assumed.

**Changed (before -> after).**
- "No figure found" at Dumont -> a slide with up to 10 % in some material and 8 kg of CO2 a tonne taken up by tailings. It supports brucite being present, not a 2 % average.
- "$14-40" (the two tabulated readings) -> $14-22 at Dumont and $22-52 at Crawford over all readings.
- Added: the reconciled Dumont statement, the break-even table, the swamp-dozer price, the Mount Keith variant at this note's pass prices, and the warning that Crawford's half share is favorable.

**Not settled.** Dumont's and Turnagain's tailings grades; any price for turning a thickened beach; whether rotation fits the planned discharge; whether a registry would credit a plan written into the permit.

## Revision after the source audit (2 January 2027)

By a further AI session, from the [source audit](../evidence/verification_s20/README.md). The section above records the check of the first version; its figures are that version's.

**Changed.** Reacted shares: a quarter and half -> 0.40, 0.50, 0.55 stated by sources, with 0.25 kept apart as derived. Gains: 15, 8.4, 3.7 -> 21, 15, 3.7 t. Dumont brucite: one value -> a range. Added: passmap.csv, the lowest passing brucite content, input tags. The design and its other inputs are unchanged.

**Figures that moved** (before was a quarter and half together):

| (c), 15 or 3.7 t | Before | Stated shares | Derived share |
|---|---:|---:|---:|
| Dumont | 153-251 | 153-195 | 190-251 |
| Baptiste | 240-403 | 240-295 | 309-403 |
| Crawford | 270-628 | 250-389 | 471-628 |
| Turnagain | 280-497 | 278-354 | 373-497 |

(b) Dumont 99-147 -> 99-120; (d) 254-417 -> 252-324. Designing in at Dumont $14-22 -> $12-22. Tonnes passing 15,000-19,000 -> 15,000-21,000 t. Lowest brucite at share 0.50 and 15 t: 1.1 -> 1.08 %. The audit's own rerun gave $153-201 for the stated shares; this harness gives $153-195, and no reading changes side.

The narrower carried ranges come from moving the derived case to its own row, not from a cheaper design.

## Independent check of the revision (2 January 2027)

By another AI session. The corrected script was run more than once, in two places, with identical files. The two sections above describe earlier versions; where figures differ, the tables and this section hold.

**Confirmed.** Sourced shares kept apart from the derived quarter; Dumont's brucite tagged assumed; 21 t for the cells; no existing mine carried as a pass; conventions' columns and the five ledger variants kept (cold_factor is added at the end of four files).

**$201 or $195? $201 is right for the winter then used.** Two causes, both in the revision:
- The low gain stayed at 3.7 t although the cells' rate had been lowered from 24-26 to 21 t. Both readings come from that rate, so the low one is 3.2 t. This adds $2-3.
- The 40 % share was paired with the sampled 39,800 t. Its source states it with 2.5 % brucite and about 66,000 t. Keeping the source's own pair adds another $3-4.

**Winter: it was inside, as one value (0.60), and is now a range.** [Power 2020](https://www.remineralize.org/wp-content/uploads/2022/01/Power-et-al-2020.pdf) takes uptake as zero or very low when tailings are frozen or snow-covered and cuts it by the share of months below freezing, about 40 % at Baptiste. It is an estimate, not a measurement. At [Amos](https://weatherspark.com/y/20437/Average-Weather-in-Amos-Quebec-Canada-Year-Round), near Dumont, five months average below freezing (0.58) and April averages about 1 C with snow until mid-May; losing April too gives 0.50. In the other direction, search summaries report shallow water at 0 to -1 C still liquid in the Dumont cells, and air movement in winter in a Quebec heap. No page gives a winter uptake. 0.45 has no source and stays a test. Carried (c) widens from $153-195 to **$153-241**.

**Brucite.** The balance for the 2015 sample is sound as a bound, not as "about 10 %": 3-10 % in one sample. Read: the 2015 paper, a [2017 paper](https://depositum.uqat.ca/id/eprint/1020/) and a [2020 abstract](https://goldschmidtabstracts.info/2020/153.pdf) of the university groups (brucite named, no content). Refused or missing: the SRK page, a mining-data copy of the 2013 technical report, a repository copy of a third paper.

**Result in one sentence.** With 2 % brucite (assumed), designed-in Dumont passes on every stated share if turning gains 15 t or more, in both winters; at the low gain of 3.2 t it passes by $1-10 with the shorter winter and fails by $28-39 with the longer. That is a pass in part, hanging on an unmeasured gain. "Comes through on most readings" is not fair: the readings are not equally likely, and counting them is not evidence.
