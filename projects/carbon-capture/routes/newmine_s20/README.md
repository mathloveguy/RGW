# Designing carbonation into a nickel mine that is not built yet

**The Dumont result here rests on an assumed brucite content (2 %; no page opened gives a measured one), a turning gain scaled from one company's small cells and an assumed winter, and the mine is not built.**

> **Later finding (2 January 2027):** "a quarter of the brucite reacts anyway" is a derived pessimistic case, not a sourced share. Dumont with carbonation designed in passes on every reacted share that a source states (40-55 %: $153-201 against $202; margin as small as $1) if its tailings hold at least 2 % brucite, which is unsupported: no document gives it. On the derived quarter it passes at 2 % only where turning gains 15 t per hectare or more, and from 3 % brucite on every gain. Against the cheapest Canadian machine ($873) the stated shares pass except at the lowest gain. The mine is not built and the gain from turning is unmeasured ([source audit](../evidence/verification_s20/README.md)).
>
> *Since that line (checked twice):* the gain of 15 t is on no page. At the gains the cells support (3.2-7.9 t) the range is $177-241: it passes in the shorter winter and misses in the longer (see the last section).

AI model results from desk work, 2 January 2027; nothing measured by this study; nobody contacted; no expert review; checked and corrected by a second AI session, then revised after a source audit and checked twice more (last four sections). Every case is a PAPER CASE.

**With 2 % brucite, Dumont designed in passes in the shorter winter and misses in the longer one, at the turning gains the sources support.** Stable-state expected cost (figure (c)) is **$177-241** a net tonne against $202 on the reacted shares that sources state (40-55 %): $177-201 if cold stops uptake for 40 % of the year, $212-241 if for half of it. On a derived quarter it is $224-306, a miss. Only an assumed gain of 15 t, on no page, passes in both winters ($155-189). Baptiste ($209-272 against $175), Crawford ($427-591 against $202) and Turnagain ($348-396 against $175) pass on no reading. No case passes counting the road there (d). Nothing at an existing mine is carried as a pass.

2025 US dollars per net tonne from air. Machine cost from the [common table](../baseline_t3/common_c0.csv): Quebec $1,010 (also used for Ontario), Alberta $873 (used for British Columbia); target 20 % of it.

## The disputed and assumed inputs

| Input | Values | Tag |
|---|---|---|
| Share of brucite that reacts anyway | 0.40, with its source's 2.5 % grade and 66,000 t a year | [S] modelled, [Paulo 2023](https://static1.squarespace.com/static/5806b872ff7c50adea9acb25/t/65e4debcabb59e1f083b0e33/1709498065427/Paulo+et+al.%2C+2023+-+Appl+Geochem.pdf) |
| | 0.50, with its source's 2.5 % grade (83,000 t a year [D]) | [S] a sentence without support, [Zeyen 2022](https://static1.squarespace.com/static/5806b872ff7c50adea9acb25/t/65e4e0cb4687304c21f951ff/1709498583960/Zeyen+et+al,+2022+-+Frontiers+in+Climate.pdf) |
| | 0.55, with 2.5 % (91,000 t [D]) | [S] credited to Wilson 2014 by [Paulo 2023](https://static1.squarespace.com/static/5806b872ff7c50adea9acb25/t/65e4debcabb59e1f083b0e33/1709498065427/Paulo+et+al.%2C+2023+-+Appl+Geochem.pdf); [slides](https://www.mriwa.wa.gov.au/wp-content/uploads/2025/06/Oskierski-Tech-MRIWA.pdf) print it beside about 40,000 t instead |
| | 0.25 | [D] pessimistic case: 39,800 t sampled uptake / 166,000 t possible at Mount Keith |
| Dumont brucite | 1, 1.5, **2**, 3, 5 % | [A]; only "up to 10 %" is published |
| Extra CO2 from turning, t a hectare a year at 20 passes | **3.2 and 7.9, carried** | [D] from the cells [M]: whole test, and its weekly phase |
| | 15, kept apart | [A] inherited judgment, on no page |
| | 21, kept apart | [D] the cells' yearly rate; took about weekly turning, not 20 passes |
| Share of the year in which cold tailings react (Dumont, Crawford) | 0.60; 0.50 | [A]; five months of twelve below freezing give 0.58, six give 0.50 [D] |

Carried ranges use the stated shares, 2 % brucite, 3.2 and 7.9 t and both winters. All other cases are in [readings.csv](readings.csv) and the pass map.

### Other inputs

| Input | Value | Tag |
|---|---|---|
| Dumont tailings | 38 Mt a year, 630 Mt facility | [S] (105,000 t a day is the expanded rate) |
| Baptiste, Crawford, Turnagain tailings | 39, 44, 33 Mt a year | [S]; Turnagain through an earlier note |
| Areas (Dumont 2,090 ha, from Crawford's height) | tailings_world_t3 | [D]; no page gives Dumont's |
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
| (b) if it works, stated shares | 111-144 | 118-163 | 263-345 | 216-236 |
| **(c) stable, expected, stated shares** | **177-241** | **209-272** | **427-591** | **348-396** |
| (c) as percent of machine | 18-24 % | 24-31 % | 42-58 % | 40-45 % |
| (c) derived share 0.25 | 224-306 | 362-409 | 559-771 | 443-505 |
| (c) stated shares, assumed gain of 15 t | 155-189 | 190-225 | 374-464 | 304-311 |
| (d) with the road, stated shares | 293-400 | 327-427 | 635-879 | 629-717 |
| (d) derived share 0.25 | 372-508 | 569-642 | 832-1,148 | 801-914 |
| Net t a year in (c), stated shares | 12,100-16,600 | 9,800-12,800 | 5,400-7,500 | 6,500-7,400 |
| Chance of never reaching the stable state | 0.86 | 0.84 | 0.84 | 0.88 |

Dumont (c), 2 % brucite, by share, turning gain and winter (bold: misses $202; 15 t is assumed, 21 t needs about weekly turning):

| Share reacting anyway | Cold factor 0.60: 7.9 / 3.2 / 15 / 21 t | Cold factor 0.50: 7.9 / 3.2 / 15 / 21 t |
|---|---|---|
| 0.40 | 181 / 201 / 158 / 143 | **217** / **241** / 189 / 171 |
| 0.50 | 177 / 195 / 155 / 140 | **212** / **234** / 185 / 168 |
| 0.55 | 177 / 195 / 155 / 140 | **212** / **234** / 185 / 168 |
| 0.25, derived | **224** / **255** / 190 / 168 | **269** / **306** / **227** / 201 |

**Tonnes passing on (c): one unbuilt mine, 14,500-16,600 t a year in the shorter winter, none in the longer.** Against the cheapest Canadian machine ($873, target $175) no stated share passes at the carried gains; against the low end of Quebec's ($616, $123) nothing passes. On the stated shares Dumont needs a machine to cost $884-1,203.

## Pass map: how much brucite Dumont needs

Lowest brucite content, percent, at which designed-in Dumont meets the target ([checks.csv](checks.csv); every case in [passmap.csv](passmap.csv), both designs, with Mount Keith):

| Share reacting anyway | Cold factor 0.60: 7.9 / 3.2 / 15 / 21 t | Cold factor 0.50: 7.9 / 3.2 / 15 / 21 t |
|---|---|---|
| 0.40 | 1.79 / 1.99 / 1.56 / 1.41 | 2.18 / 2.41 / 1.87 / 1.69 |
| 0.50 | 1.75 / 1.93 / 1.53 / 1.38 | 2.12 / 2.34 / 1.83 / 1.66 |
| 0.55 | 1.75 / 1.93 / 1.53 / 1.38 | 2.11 / 2.34 / 1.83 / 1.66 |
| 0.25, derived | 2.27 / 2.83 / 1.87 / 1.66 | none / none / 2.37 / 1.99 |

"None" means not up to 10 %. At 2 % brucite the lowest turning gain that passes is 1.6-2.9 t a hectare a year in the shorter winter and **10.2-11.5 t in the longer one, above what the cells support** (derived share 12 and 21 t). More brucite helps the stated shares more than it should be trusted to: paired with the larger uptake, it also lifts the modeled gain from thinner lifts.

**What was found on brucite.** No measured percentage for Dumont tailings, ore or dunite. Mineral scans of 1,420 samples of this deposit exist, and the abundance of brucite was modelled from them (search summary of an [SRK page](https://www.srk.com/en/publications/estimating-metallurgical-variability-a-case-study) that refused the reader), so the number is known to the owners and could be asked for. A [2015 paper](https://www.imwa.info/docs/imwa_2015/IMWA2015_Hadji_Babacar_Kandji_069.pdf) finds brucite in one sample of pilot-plant tailings and says its excess magnesium "can be attributed to brucite". The oxides (MgO 42.49 %, SiO2 35.10 %, loss on ignition 16.15 %, carbon 0.15 % [S]) allow a balance:

- All silica in serpentine leaves magnesium equal to 10.4 % brucite. Olivine cannot explain it: the sample holds more water than pure serpentine would.
- If all the carbon sits in coalingite, a magnesium-iron carbonate known here, which takes ten magnesium per carbon, 3.1 % brucite is left.

So **about 3-10 % in that one sample [D]**, in line with "up to 10 %" and with the 34 kg of CO2 a tonne of the harsher test, which needs 4.5-5.6 %. It is support for 2 % not being high. It is not a deposit average, so the input stays [A].

**Mount Keith** (idle; target $121, designed-in or retrofit figures for comparison only). At its measured 2.5 % brucite a larger reacted share changes nothing: (c) is $157 / 190 / 124 / 106 designed in and $179 / 218 / 142 / 121 as a retrofit (7.9 / 3.2 / 15 / 21 t). Only 21 t cells reach the target, the retrofit by under $1. With the lower grade that the other reading pairs with each share, all miss ($123-271). Nothing there is carried as a pass.

## Where Dumont stands: three notes

| (c) | [standing_s20](../standing_s20/README.md) (not revised) | [mineral_s20](../mineral_s20/README.md), retrofit | Here, designed in |
|---|---:|---:|---:|
| Derived share 0.25, 15 t (the figure used there) | 199 | 206 | 190 |
| Stated shares 40-55 %, 3.2-7.9 t, both winters | not split | 192-262 | 177-241 |

The retrofit gives $192-197 at 7.9 t and $212-218 at 3.2 t in the shorter winter, and $230-236 and $255-262 in the longer: it passes only at 7.9 t with the shorter winter.

## What designing in is worth (turning 7.9 t, cold factor 0.60; share 0.25 derived / 0.40 / 0.50)

| Step, (c) | Dumont | Crawford |
|---|---:|---:|
| Retrofit (mineral_s20) | 244 / 197 / 192 | 605 / 479 / 463 |
| + mine's own machines | 239 / 194 / 189 | 594 / 470 / 455 |
| + measuring shared | 231 / 187 / 183 | 576 / 456 / 441 |
| + one-off inside the mine's assessment | 224 / 181 / 177 | 559 / 442 / 428 |
| Machines at contract farm rates instead | 248 / 201 / 196 | 619 / 490 / 474 |
| Not adopted: $5-40 a pass | 203 / 164 / 160 | 506 / 401 / 388 |

Over all shares, gains and winters it is worth $12-27 at Dumont, $19 or more at Crawford. All three steps are judged, and none is in a published plan. Not charged, in the other direction: extra pipes and discharge points, and idle sectors.

**Pass price.** A farm disk on firm ground is not a dozer on a soft beach: a hired swamp dozer is $185-230 a hectare a pass ([evidence note](../evidence/tailings/README.md)). At $150-260 Dumont is $349-505 and fails everywhere.

The largest line is thin lifts: $88-128 of Dumont's total, against $30-44 for passes and $24-35 for measuring (cold factor 0.60) ([cost_lines.csv](cost_lines.csv)). Its cost per tonne of tailings and its gain are both modeled, never field-tested.

## What could knock the Dumont pass over ([sensitivity.csv](sensitivity.csv))

Turning 7.9 t, cold factor 0.60, share 0.25 / 0.40 / 0.50 / 0.55 (base 224 / 181 / 177 / 177): brucite 1.5 % gives $299 / 241 / 235 / 235; 1.0 % gives $450 / 363 / 354 / 353; cold factor 0.58 gives $232 / 187 / 183 / 183, 0.50 gives $269 / 217 / 212 / 212, 0.45 gives $299 / 241 / 235 / 235. Farm contract rates for the machines give $248 / 201 / 196 / 196. A tailings area of 1,500 ha instead of 2,090 gives $276 / 200 / 182 / 177, half the area $363 / 248 / 212 / 201.

| Dumont still passes if (2 % brucite, cold factor 0.60) | 0.40, 7.9 t | 0.40, 3.2 t | 0.50, 7.9 t |
|---|---:|---:|---:|
| the mean pass price is at most | $55 | $36 | $60 |
| thin lifts cost at most, times the design | 1.21 | 1.01 | 1.27 |

A registry may treat a thin-lift plan written into the permit as the mine's ordinary practice and credit nothing for it; this is only inside the 30 % refusal.

Crawford's figures assume the injection leaves half the brucite for air. That is favorable: the company reports full brucite reaction in both laboratory samples [U]. With a quarter left it is $1,155 / 906 / 876 (shares 0.25 / 0.40 / 0.50), with a tenth $3,248 / 2,478 / 2,388. With no injection, which is not the plan, $276 / 220 / 213 against $202.

## Measure before the mine is built

Brucite by assay of pilot-plant tailings of that ore first: it costs least and can end the case. Then paired outdoor plots through two thaw seasons, carbon measured in the solids: uptake of untouched thick lifts; extra from about 12 passes a year, and from 10 cm rotated lifts against thick; how much of a soft thickened beach a machine can work, and its cost. Dumont passes if the facility can be credited about **14,400 t a year** on average (0.38 kg per t of tailings): 0.87 times the draws at share 0.50 and 7.9 t, 0.90 times at 0.40 and 7.9 t, 0.99 times at 0.40 and 3.2 t, 1.26 times at the derived share and 3.2 t, all at a cold factor of 0.60 ([needed.csv](needed.csv)). Below that, build the plan without carbon income.

## Limits

- Pass price, shared-measuring fraction, one-off, dates after each company's own, and all risks are judged.
- The reacted share enters by scaling from Mount Keith; it is not a measurement at Dumont.
- Road (d): at a 50 % refusal once built, Dumont is $330-338 on the stated shares and $418 on the derived one (7.9 t).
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

## After the second source audit (2 January 2027)

A fresh session [audited the figures the revision added](../evidence/verification_s20/findings_d.md). This section and the tables above replace the results of the three earlier sections. The script ran in two places with identical files.

**Turning gain: the audit is right.** The [cells](https://fpxnickel.com/blog/2021/06/09/fpx-nickel-reports-expanded-field-tests-demonstrating-the-baptiste-deposit-has-unique-potential-to-become-the-nickel-industrys-first-large-scale-carbon-neutral-operation/) were 12 cm deep, turned daily for 24 days and about weekly for 59. Their published rate makes each gram of CO2 per kg worth 1.45 t a hectare [D]. At 20 turns a year, if each turn is worth what it was in the cells:

| Reading | Extra CO2 | Turns (weekly count estimated) | t a hectare a year | Tag |
|---|---:|---:|---:|---|
| Daily phase | 1.0 g/kg | 24 | 1.2 | [D] |
| Whole test: **low** | 3.3 g/kg | about 32 | 3.0-3.2 | [D] |
| Weekly phase: **best supported at this spacing** | 2.3 g/kg | about 8.4 | 7.9 (7.4-8.3) | [D] |
| Inherited value | | | 15 | [A], about half of an older 28 t |
| The cells' yearly rate | 3.3 g/kg in 83 days | as turned | 21 | [D]; at 20 passes only if spacing does not matter |

Uptake followed time more than turns, so turns 18 days apart may each yield more than weekly ones. Nobody has tested it. 15 t should not have been called central. It now has its own rows. Turning weekly to earn 21 t is priced in [mineral_s20](../mineral_s20/README.md) and misses ($253).

**Shares 0.50 and 0.55: right, but small.** Their sources state them beside 2.5 % brucite; they now keep it. At 15 t the low end moves from $153 to $155. The implied untouched uptake, 83,000-91,000 t, is twice the sampled 39,800 t, so the sources still contradict each other.

**Other rows that were not matches.** Winter factor 0.50, pass price and the Quebec machine are on no page: right, already tagged [A] or a model. Tailings area: right, derived; a smaller-area test is added above. 21 t "at 20 passes": right, relabelled. The SRK page stays unread.

**Result in one sentence.** At an assumed 2 % brucite, on every share a source states, designed-in Dumont passes at the turning gains the cells support if cold stops uptake for 40 % of the year ($177-181 at 7.9 t, $195-201 at 3.2 t) and misses if it stops it for half the year ($212-217 and $234-241); only an assumed 15 t passes in both.

"Passes in part" still describes it, because of the winter, not because of the gain: on supported gains the verdict is the winter's. On the derived quarter it misses in both winters. Not a firm pass. The margin in the shorter winter is also thin at the low gain: with exactly five frozen months (0.58, not 0.60) the 0.40 share at 3.2 t is about $207, a miss, and the daily phase's 1.2 t would miss in either winter.
