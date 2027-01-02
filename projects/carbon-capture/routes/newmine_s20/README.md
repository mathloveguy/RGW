# Designing carbonation into a nickel mine that is not built yet

**No project here passes. An earlier version said that Dumont passed in part ($177-241 against $202). That is withdrawn: most of its tonnes came from an uptake gain that needs about twice the tailings area, and the design kept the same area and paid for no more.** The corrected figure is $523-835, and no brucite content is a pass condition.

AI model results from desk work, 2 January 2027; nothing measured by this study; nobody contacted; no expert review; checked and corrected by a second AI session, revised after a source audit, checked twice more, and corrected again after a fresh session was asked to attack the conclusion and then a second one (last seven sections; where they differ, the later one holds). Every case is a PAPER CASE.

**Dumont designed in misses on every carried reading: $523-835 a net tonne in the stable state (figure (c)) against $202.** It is $523-731 if tailings react from April to October and $598-835 if only from May, on the reacted shares that sources state (40-55 %), turning gains of 3.2-7.9 t and an assumed 2 % brucite. On a derived share of a quarter it is $523-835. Even an assumed turning gain of 15 t, on no page, gives $367-419. **More brucite does not rescue it:** what limits uptake is the supply of CO2 to the surface, so above 2.5 % the figure stays at $460-700. Turning without thin layers is $461-1,380. Baptiste ($900-1,260 against $175), Crawford ($1,364-2,227 against $202) and Turnagain ($998-1,407 against $175) miss as well, and nothing passes counting the road there (d).

2025 US dollars per net tonne from air. Machine cost from the [common table](../baseline_t3/common_c0.csv): Quebec $1,010 (also used for Ontario), Alberta $873 (used for British Columbia); target 20 % of it.

## The disputed and assumed inputs

| Input | Values | Tag |
|---|---|---|
| Share of brucite that reacts anyway | 0.40, with its source's 2.5 % grade and 66,000 t a year | [S] modelled, [Paulo 2023](https://static1.squarespace.com/static/5806b872ff7c50adea9acb25/t/65e4debcabb59e1f083b0e33/1709498065427/Paulo+et+al.%2C+2023+-+Appl+Geochem.pdf) |
| | 0.50, with its source's 2.5 % grade (83,000 t a year [D]) | [S] a sentence without support, [Zeyen 2022](https://static1.squarespace.com/static/5806b872ff7c50adea9acb25/t/65e4e0cb4687304c21f951ff/1709498583960/Zeyen+et+al,+2022+-+Frontiers+in+Climate.pdf) |
| | 0.55, with 2.5 % (91,000 t [D]) | [S] credited to Wilson 2014 by [Paulo 2023](https://static1.squarespace.com/static/5806b872ff7c50adea9acb25/t/65e4debcabb59e1f083b0e33/1709498065427/Paulo+et+al.%2C+2023+-+Appl+Geochem.pdf); [slides](https://www.mriwa.wa.gov.au/wp-content/uploads/2025/06/Oskierski-Tech-MRIWA.pdf) print it beside about 40,000 t instead |
| | 0.25 | [D] pessimistic case: 39,800 t sampled uptake / 166,000 t possible at Mount Keith |
| Dumont brucite | 1, 1.5, **2**, 3, 5 % | [A]; sources give "up to 10 %" and, assumed, 10-15 % in ore; no average measured (section on the third source audit) |
| Extra CO2 from turning, t a hectare a year at 20 passes | **3.2 and 7.9, carried** | [D] from the cells [M]: whole test, and its weekly phase |
| | 15, kept apart | [A] inherited judgment, on no page |
| | 21, kept apart | [D] the cells' yearly rate; took about weekly turning, not 20 passes |
| Share of the year in which cold tailings react (Dumont, Crawford) | 0.59; 0.50 | [D] April to October (214 days) and May to October (184) above freezing at [Amos](https://en.wikipedia.org/wiki/Amos,_Quebec), 1971-2000 [S]; no page measures winter uptake |
| **Extra uptake from thinner lifts on the planned area** | 0 / 6.6 / 12 t a hectare a year before winter (11,000 t over Mount Keith's 1,660 ha) | [D] model, [deposition note](../minerals/deposition/README.md), same area, central case; held per hectare at every site, and not raised by brucite above 2.5 % |
| The earlier value, withdrawn for the planned area | 0 / 18,100 / 33,000 t at Mount Keith, scaled by tonnes and brucite | [D] from [slides](https://www.mriwa.wa.gov.au/wp-content/uploads/2025/06/Oskierski-Tech-MRIWA.pdf) on Wilson 2014: over 80 % reacts if the deposition rate falls from 50 to 25 cm a year |

Carried ranges use the stated shares, 2 % brucite, 3.2 and 7.9 t and both winters. All other cases are in [readings.csv](readings.csv) and the pass map.

### Other inputs

| Input | Value | Tag |
|---|---|---|
| Dumont tailings | 38 Mt a year, 630 Mt facility | [S] (105,000 t a day is the expanded rate) |
| Baptiste, Crawford, Turnagain tailings | 39, 44, 33 Mt a year | [S]; Turnagain through an earlier note |
| Areas (Dumont 2,090 ha, from Crawford's height) | tailings_world_t3 | [D]; no page gives Dumont's |
| Brucite: Baptiste, Crawford, Turnagain | 1.8, 1.61, 1.8 % | [S] excerpt; [S] company study, not re-opened; [A] |
| Cold factor at Baptiste; Turnagain | 0.60; 0.35 | [S] estimate by months below freezing, [Power 2020](https://www.remineralize.org/wp-content/uploads/2022/01/Power-et-al-2020.pdf); [A] |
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
| (a) floor | 28 | 39 | 66 | 52 |
| (b) if it works, stated shares | 335-520 | 583-789 | 854-1,346 | 638-867 |
| **(c) stable, expected, stated shares** | **523-835** | **900-1,260** | **1,364-2,227** | **998-1,407** |
| (c) as percent of machine | 52-83 % | 103-144 % | 135-220 % | 114-161 % |
| (c) derived share 0.25 | 523-835 | 900-1,260 | 1,364-2,227 | 998-1,407 |
| (c) stated shares, assumed turning gain of 15 t | 367-419 | 630 | 939-1,073 | 694 |
| (d) with the road, stated shares | 872-1,412 | 1,416-1,984 | 2,035-3,358 | 1,837-2,590 |
| (d) derived share 0.25 | 872-1,412 | 1,416-1,984 | 2,035-3,358 | 1,837-2,590 |
| Net t a year in (c), stated shares | 3,325-5,491 | 2,085-2,922 | 1,370-2,311 | 1,754-2,475 |
| Chance of never reaching the stable state | 0.86 | 0.84 | 0.84 | 0.88 |

The floor still uses 18,100 t at Mount Keith: it is a best case, and the deposition note's best case on the same area is higher (55,000 t).

Dumont (c), 2 % brucite, by share, turning gain and winter (bold: misses $202; 15 t is assumed, 21 t needs about weekly turning):

| Share reacting anyway | Cold factor 0.59: 7.9 / 3.2 / 15 / 21 t | Cold factor 0.50: 7.9 / 3.2 / 15 / 21 t |
|---|---|---|
| 0.40 | **523** / **731** / **367** / **293** | **598** / **835** / **419** / **335** |
| 0.50 | **523** / **731** / **367** / **293** | **598** / **835** / **419** / **335** |
| 0.55 | **523** / **731** / **367** / **293** | **598** / **835** / **419** / **335** |
| 0.25, derived | **523** / **731** / **367** / **293** | **598** / **835** / **419** / **335** |

**Tonnes passing on (c): none.** On the stated shares Dumont would need a machine to cost $2,615-4,175.

### Where the thin-layer gain comes from, and what the alternatives cost

Dumont (c), stated shares, turning 3.2-7.9 t ([lifts.csv](lifts.csv)); target $202:

| Case | Cold factor 0.59 | Cold factor 0.50 |
|---|---:|---:|
| **Carried: thin layers on the planned area, gain per hectare as at Mount Keith, and turning** | 523-731 | 598-835 |
| Turning only, no thin layers | 461-1,271 | 501-1,380 |
| Thin layers only, no turning | 750 | 884 |
| Halved-rate gain, with a second 2,090 ha paid for | 1,543-1,953 | 1,806-2,286 |
| Withdrawn: same-area gain scaled by tonnes and brucite | 267-311 | 304-355 |
| Withdrawn: halved-rate gain without the area it needs | 179-203 | 204-232 |
| Withdrawn: thin layers only, halved-rate gain without the area | 168-173 | 197-203 |

The withdrawn rows are not passes. They credit a gain and leave out what produces it: area, or a supply of CO2 to the surface. On this evidence thin layers do not pay for themselves beside turning at 7.9 t.

## Pass map: how much brucite Dumont needs

Lowest brucite content, percent, at which designed-in Dumont meets the target ([checks.csv](checks.csv); every case in [passmap.csv](passmap.csv), both designs, with Mount Keith):

| Share reacting anyway | Cold factor 0.59: 7.9 / 3.2 / 15 / 21 t | Cold factor 0.50: 7.9 / 3.2 / 15 / 21 t |
|---|---|---|
| 0.40 | none / none / none / none | none / none / none / none |
| 0.50 | none / none / none / none | none / none / none / none |
| 0.55 | none / none / none / none | none / none / none / none |
| 0.25, derived | none / none / none / none | none / none / none / none |

"None" means not up to 10 %. At 2 % brucite the lowest turning gain that passes is 34.5 t a hectare a year in the shorter winter and more than 40 t in the longer, against the 3.2-7.9 t that the cells support.

**No brucite content is a pass condition.** An earlier version of this table showed passes from about 3-4 % brucite. They came from letting the thin-layer gain grow with brucite and with tonnes on an unchanged area. They are withdrawn (section on the third source audit).

**What was found on brucite.** No measured average for Dumont tailings, ore or dunite; a [2013 paper](https://static1.squarespace.com/static/5806b872ff7c50adea9acb25/t/5869c19137c581270a27d9c6/1483325863614/Harrison+et+al,+2013+-+Environ+Sci+Technol.pdf) assumes 10-15 % in processed ore, from a 2011 paper that refused the reader. Mineral scans of 1,420 samples of this deposit exist, and the abundance of brucite was modelled from them (search summary of an [SRK page](https://www.srk.com/en/publications/estimating-metallurgical-variability-a-case-study) that refused the reader), so the number is known to the owners and could be asked for. A [2015 paper](https://www.imwa.info/docs/imwa_2015/IMWA2015_Hadji_Babacar_Kandji_069.pdf) finds brucite in one sample of pilot-plant tailings and says its excess magnesium "can be attributed to brucite". The oxides (MgO 42.49 %, SiO2 35.10 %, loss on ignition 16.15 %, carbon 0.15 % [S]) allow a balance:

- All silica in serpentine leaves magnesium equal to 10.4 % brucite. Olivine cannot explain it: the sample holds more water than pure serpentine would.
- If all the carbon sits in coalingite, a magnesium-iron carbonate known here, which takes ten magnesium per carbon, 3.1 % brucite is left.

So **about 3-10 % in that one sample [D]**, in line with "up to 10 %" and with the 34 kg of CO2 a tonne of the harsher test, which needs 4.5-5.6 %. It is support for 2 % not being high. It is not a deposit average, so the input stays [A].

**Mount Keith** (idle; target $121, for comparison only). At its measured 2.5 % brucite (c) is $217 / 288 / 158 / 129 designed in and $248 / 330 / 181 / 148 as a retrofit (7.9 / 3.2 / 15 / 21 t). With the lower grades that the other reading pairs with each share it is $154-368. Nothing passes there.

## Where Dumont stands: three notes

| (c) | [standing_s20](../standing_s20/README.md) (not revised) | [mineral_s20](../mineral_s20/README.md), retrofit | Here, designed in |
|---|---:|---:|---:|
| Derived share 0.25, 15 t | 199 (old lift gain) | 399 | 367 |
| Stated shares 40-55 %, 3.2-7.9 t, both winters | not split | 570-909 | 523-835 |

The retrofit misses on every carried reading too.

## What designing in is worth (turning 7.9 t, cold factor 0.59; share 0.25 derived / 0.40 / 0.50)

| Step, (c) | Dumont | Crawford |
|---|---:|---:|
| Retrofit (mineral_s20) | 570 / 570 / 570 | 1,477 / 1,477 / 1,477 |
| + mine's own machines | 560 / 560 / 560 | 1,450 / 1,450 / 1,450 |
| + measuring shared | 541 / 541 / 541 | 1,407 / 1,407 / 1,407 |
| + one-off inside the mine's assessment | 523 / 523 / 523 | 1,364 / 1,364 / 1,364 |
| Machines at contract farm rates instead | 579 / 579 / 579 | 1,510 / 1,510 / 1,510 |
| Not adopted: $5-40 a pass | 475 / 475 / 475 | 1,237 / 1,237 / 1,237 |

Over all shares, carried gains and winters it is worth $47-74 at Dumont and $113 or more at Crawford. All three steps are judged, and none is in a published plan. Not charged, in the other direction: extra pipes and discharge points, and idle sectors.

**Pass price.** A farm disk on firm ground is not a dozer on a soft beach: a hired swamp dozer is $185-230 a hectare a pass ([evidence note](../evidence/tailings/README.md)). At $150-260 Dumont is $1,035-1,447.

The largest line is thin lifts: $266-373 of Dumont's total, against $90-126 for passes and $72-101 for measuring (cold factor 0.59) ([cost_lines.csv](cost_lines.csv)). Its cost per tonne of tailings and its gain are both modeled, never field-tested.

## What moves the Dumont figure ([sensitivity.csv](sensitivity.csv))

Turning 7.9 t, cold factor 0.59, share 0.25 / 0.40 / 0.50 / 0.55 (base 523 / 523 / 523 / 523): brucite 1.5 % gives $704 / 704 / 704 / 704; 1.0 % gives $1,079 / 1,079 / 1,079 / 1,079; 2.5 % gives $460 / 460 / 460 / 460 and 12.5 % gives $460 / 460 / 460 / 460; cold factor 0.50 gives $598 / 598 / 598 / 598, 0.45 gives $666 / 666 / 666 / 666. Farm contract rates for the machines give $579 / 579 / 579 / 579. A tailings area of 1,500 ha instead of 2,090 gives $679 / 679 / 679 / 679, half the area $919 / 919 / 919 / 919.

| To pass at 2 % brucite, cold factor 0.59 | 0.40, 7.9 t | 0.40, 3.2 t | 0.50, 7.9 t |
|---|---:|---:|---:|
| the mean pass price would have to be at most | no price | no price | no price |
| thin lifts would have to cost at most, times the design | no cost | no cost | no cost |

A registry may treat a thin-lift plan written into the permit as the mine's ordinary practice and credit nothing for it; this is only inside the 30 % refusal.

Crawford's figures assume the injection leaves half the brucite for air. That is favorable: the company reports full brucite reaction in both laboratory samples [U]. With a quarter left it is $2,986 / 2,986 / 2,986 (shares 0.25 / 0.40 / 0.50), with a tenth $10,354 / 10,354 / 10,354. With no injection, which is not the plan, $655 / 655 / 655 against $202.

## Measure before the mine is built

Uptake per hectare decides, so paired outdoor plots come first, with a brucite assay of the same tailings (a low grade can end the case, a high one cannot make it). Plots run through two thaw seasons, carbon measured in the solids: uptake of untouched thick lifts; extra from about 12 passes a year, and from 10 cm rotated lifts against thick; how much of a soft thickened beach a machine can work, and its cost. The gain of thin layers **on the same area, in material with brucite, comes before turning**: no field test of it was found, and uptake must be measured per hectare at two brucite contents. Dumont would pass if the facility could be credited about **14,400 t a year** on average: 2.57 times the draws at share 0.50 and 7.9 t, 2.57 times at 0.40 and 7.9 t, 3.55 times at 0.40 and 3.2 t, 3.55 times at the derived share and 3.2 t, all at a cold factor of 0.59 ([needed.csv](needed.csv)). Below that, build the plan without carbon income.

## Limits

- Pass price, shared-measuring fraction, one-off, dates after each company's own, and all risks are judged.
- The reacted share enters by scaling from Mount Keith; it is not a measurement at Dumont.
- Road (d): at a 50 % refusal once built, Dumont is $984 on the stated shares and $984 on the derived one (7.9 t).
- Thin-layer and untouched uptake are carried per hectare from Mount Keith, a hot dry site, reduced for winter only. No test has measured either against brucite content, or on a beach rising 1.3 m a year.
- No new dam or land is charged: rotation is assumed to fit the planned footprint, which central-cone and dam designs may not allow. Dust, asbestos and dam safety are barely priced.
- Dumont's and Crawford's surface facilities stop receiving tailings after under two decades.

## Changed after a first result

No input before the check. The changes after the source audit are listed below. Files: `python3 -I newmine_s20.py` (seed 20261231, 200,000 draws; several minutes, parallel processes; imports `../mineral_s20`, and checks first that its loop reproduces that note's) writes [summary.csv](summary.csv), `ratios.csv`, `readings.csv`, `cost_lines.csv`, `supply.csv`, `needed.csv`, `sensitivity.csv`, `checks.csv`, `ledger.csv`, `lifts.csv`, `passmap.csv`.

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

**Winter: it was inside, as one value (0.60), and is now a range.** [Power 2020](https://www.remineralize.org/wp-content/uploads/2022/01/Power-et-al-2020.pdf) takes uptake as zero or very low when tailings are frozen or snow-covered and cuts it by the share of months below freezing, about 40 % at Baptiste. It is an estimate, not a measurement. At [Amos](https://weatherspark.com/y/20437/Average-Weather-in-Amos-Quebec-Canada-Year-Round), near Dumont, five months average below freezing (0.58) and April averages about 1 C with snowfall into mid-May (corrected later: the page's period is snowfall, not snow on the ground); losing April too gives 0.50. In the other direction, search summaries report shallow water at 0 to -1 C still liquid in the Dumont cells, and air movement in winter in a Quebec heap. No page gives a winter uptake. 0.45 has no source and stays a test. Carried (c) widens from $153-195 to **$153-241**.

**Brucite.** The balance for the 2015 sample is sound as a bound, not as "about 10 %": 3-10 % in one sample. Read: the 2015 paper, a [2017 paper](https://depositum.uqat.ca/id/eprint/1020/) and a [2020 abstract](https://goldschmidtabstracts.info/2020/153.pdf) of the university groups (brucite named, no content). Refused or missing: the SRK page, a mining-data copy of the 2013 technical report, a repository copy of a third paper.

**Result in one sentence.** With 2 % brucite (assumed), designed-in Dumont passes on every stated share if turning gains 15 t or more, in both winters; at the low gain of 3.2 t it passes by $1-10 with the shorter winter and fails by $28-39 with the longer. That is a pass in part, hanging on an unmeasured gain. "Comes through on most readings" is not fair: the readings are not equally likely, and counting them is not evidence.

## After the second source audit (2 January 2027)

A fresh session [audited the figures the revision added](../evidence/verification_s20/findings_d.md). This section replaced the results of the three earlier ones; the section on the third source audit replaces it in turn. The script ran in two places with identical files.

**Turning gain: the audit is right.** The [cells](https://fpxnickel.com/blog/2021/06/09/fpx-nickel-reports-expanded-field-tests-demonstrating-the-baptiste-deposit-has-unique-potential-to-become-the-nickel-industrys-first-large-scale-carbon-neutral-operation/) were 12 cm deep, turned daily for 24 days and about weekly for 59. Their published rate makes each gram of CO2 per kg worth 1.45 t a hectare [D]. At 20 turns a year, if each turn is worth what it was in the cells:

| Reading | Extra CO2 | Turns (weekly count estimated) | t a hectare a year | Tag |
|---|---:|---:|---:|---|
| Daily phase | 1.0 g/kg | 24 | 1.2 | [D] |
| Whole test: **low** | 3.3 g/kg | about 32 | 3.0-3.2 | [D] |
| Weekly phase: **best supported at this spacing** | 2.3 g/kg | about 8.4 | 7.9 (7.4-8.3) | [D] |
| Inherited value | | | 15 | [A], about half of an older 28 t |
| The cells' yearly rate | 3.3 g/kg in 83 days | as turned | 21 | [D]; at 20 passes only if spacing does not matter |

Uptake followed time more than turns, so turns 18 days apart may each yield more than weekly ones. Nobody has tested it. 15 t should not have been called central. It now has its own rows. Turning weekly to earn 21 t is priced in [mineral_s20](../mineral_s20/README.md) and misses ($311-335 at Dumont, corrected in the last section).

**Shares 0.50 and 0.55: right, but small.** Their sources state them beside 2.5 % brucite; they now keep it. At 15 t the low end moves from $153 to $155. The implied untouched uptake, 83,000-91,000 t, is twice the sampled 39,800 t, so the sources still contradict each other.

**Other rows that were not matches.** Winter factor 0.50, pass price and the Quebec machine are on no page: right, already tagged [A] or a model. Tailings area: right, derived; a smaller-area test is added above. 21 t "at 20 passes": right, relabelled. The SRK page stays unread.

**Result in one sentence.** At an assumed 2 % brucite, on every share a source states, designed-in Dumont passes at the turning gains the cells support if cold stops uptake for 40 % of the year ($177-181 at 7.9 t, $195-201 at 3.2 t) and misses if it stops it for half the year ($212-217 and $234-241); only an assumed 15 t passes in both.

"Passes in part" still describes it, because of the winter, not because of the gain: on supported gains the verdict is the winter's. On the derived quarter it misses in both winters. Not a firm pass. The margin in the shorter winter is also thin at the low gain: with exactly five frozen months (0.58, not 0.60) the 0.40 share at 3.2 t is about $207, a miss, and the daily phase's 1.2 t would miss in either winter.

## After the red team (2 January 2027)

A fresh AI session was asked to attack the conclusion. Its figures ($267-355) were carried for an hour and are replaced by the section on the third source audit and the tables above. The author recomputed the main cases separately and agrees: $263-379, before the two winter changes below.

**Most of the tonnes rested on a gain the design had not paid for: the attack is right.**

- The 18,100 t is arithmetic: 39,800 t of sampled uptake, raised from 55 to 80 % of the brucite reacted.
- The source for the 80 % is one line in [research-institute slides](https://www.mriwa.wa.gov.au/wp-content/uploads/2025/06/Oskierski-Tech-MRIWA.pdf) on a 2014 model study: over 80 % can react at Mount Keith if the deposition rate falls from 50 to 25 cm a year. The slide gives no layer thickness or area. Its graph does show time (corrected after the third source audit): by eye, reaction stops near 45 days at 50 cm a year and near 90 days at 25 cm, so the gain comes with twice the exposure. The paper itself refused the reader.
- At the same tonnage a halved rate means about twice the area. Rotating thin layers inside the planned area leaves the yearly rise as it was. The script charged $0.04 a tonne of tailings for rotation and nothing for area, yet took the whole gain. About 85 % of Dumont's net tonnes came from it (13,700 of 16,200 at share 0.40 and 7.9 t).
- Dumont would rise about 1.3 m a year [D, at 1.4 t per cubic metre], not 0.5. To reach 25 cm it would need about five times its area, not two. The reacted shares of 40-55 % were also stated for Mount Keith's slower rise.
- Two earlier checks by the second session passed this input without seeing the mismatch.

**What is carried instead.** The [deposition note](../minerals/deposition/README.md) models more frequent thin layers on the same area: +11,000 t at Mount Keith in its central case (1,000 to 55,000) [D]. The draw is now 0 / 11,000 / 20,000 t. Run at Dumont's own tonnage and area, the same model gives 8,200-26,000 t before winter; the scaled draw here is 30,400 t before winter and the cap. The carried figure is therefore not harsh.

**Could the area be doubled?** No opened page shows room or intent. The [federal study](https://iaac-aeic.gc.ca/050/documents/p66976/101646E.pdf) chose the layout with the smaller total footprint (32 km2) as the least costly, and calls the largest (39 km2) the most costly. At Crawford's C$220 million for 2,300 ha [S], a second 2,090 ha costs about $160 million, or $12 million a year at 7.5 % [D]. Dumont then costs $708-943. Land, pumping, water and closure of the added area are not in that figure [A, unpriced].

**Uptake held at the sampled 39,800 t.** Right: this is the derived share of 0.25, $273-365, and it misses. It is the only field-based figure for untouched uptake, so "pessimistic" was too kind a label. It stays in its own rows because the sources contradict it.

**Thin layers without turning.** Right that they were never priced and that they look cheaper, $165-203 with the withdrawn gain. That is the same error, not a pass. On the planned area they cost $274-322. With the same-area gain, turning at 7.9 t saves a little and at 3.2 t costs more than it brings.

**Winter.** An evidence search found no page that measures the share of a year's uptake falling in frozen months. [Amos](https://en.wikipedia.org/wiki/Amos,_Quebec) averages (1971-2000) are below freezing from November to March: April to October is 214 days (0.59), May to October 184 (0.50). The shorter winter is now 0.59, not 0.60, and it is the favorable edge, not the centre. "Snow until mid-May" was wrong: the [page](https://weatherspark.com/y/20437/Average-Weather-in-Amos-Quebec-Canada-Year-Round) describes snowfall, not snow on the ground. The script also paid for passes in 60 % of the year while crediting 50 %; passes now follow the season, which favors the longer winter. No controlled outdoor measurement supports a turning gain of 15 t, and short laboratory rates fall to near zero within 60 days ([Power 2020](https://www.remineralize.org/wp-content/uploads/2022/01/Power-et-al-2020.pdf)), so the 21 t yearly rate is an upper edge.

| Dumont designed in, (c), target $202 | Withdrawn | Now |
|---|---:|---:|
| Stated shares, shorter winter | 177-201 | **267-311** |
| Stated shares, longer winter | 212-241 | **304-355** |
| Derived share 0.25 | 224-306 | 273-365 |
| Assumed turning gain of 15 t | 155-189 | 220-250 |

**Result in one sentence.** At the assumed 2 % brucite, Dumont designed in misses on every carried reading; it would pass only if thin layers on the same area gave the gain that the source models for a halved deposition rate, and then only in the shorter winter.

That makes brucite content and the same-area gain of thin layers the two things to measure. From about 3-4 % brucite the model passes on the stated shares in both winters; one sample suggests 3-10 %, by this study's arithmetic.

## After the third source audit (2 January 2027)

A fresh session [audited the figures the section above rests on](../evidence/verification_s20/findings_e.md): 29 of 35 match. This section and the tables above it replace all earlier results.

**What is known about Dumont's brucite.** No page opened gives a measured average.

| Source | What it says | Kind |
|---|---|---|
| [University slides](https://www.uqat.ca/forum-planetere/doc/2_B_Kandji.pdf) | the materials may hold up to 10 % | [S] an upper value; no sample count |
| [Harrison 2013](https://static1.squarespace.com/static/5806b872ff7c50adea9acb25/t/5869c19137c581270a27d9c6/1483325863614/Harrison+et+al,+2013+-+Environ+Sci+Technol.pdf) | 10-15 % in processed ore, "assuming homogeneous brucite distribution" | [A] in that paper, credited to Pronost 2011, which refused the reader |
| [2015 paper](https://www.imwa.info/docs/imwa_2015/IMWA2015_Hadji_Babacar_Kandji_069.pdf) | oxides of one pilot tailings sample | [D] 3-10 % by this study's balance |
| This study | 2 % | [A] set before any Dumont figure was found; similar to other nickel mines (1.6-2.5 %) |

So 2 % may well be too low. That would matter only if more brucite meant more CO2 from air.

**It does not, on this evidence. Supply of CO2 sets the rate.**

- At Mount Keith passive carbonation is [limited by the supply of CO2](https://goldschmidtabstracts.info/2013/1262.pdf) [S, field data and model].
- In the [Dumont field cells](https://studio.m-anage.com/agu/fm14/webprogram/Paper23135.html) CO2 falls from about 390 ppm at the surface to about 100 near the bottom, and "CO2 supply driven by diffusion is the limiting step" [M].
- In a [Crawford column](https://www.resource-capital.ch/en/news/view/canada-nickel-demonstrates-carbon-sequestration-potential-of-tailings-from-the-crawford-nickel-sulphide-project/) the top centimetre took up 17.5 kg a tonne and the whole column 4.2 [M, company].

| Uptake, t of CO2 a hectare a year | |
|---|---:|
| Measured, untouched: Dumont tailings column; Dumont coarse rock | 0.5-8; up to 14 |
| Measured, untouched: Diavik (subarctic); Mount Keith | about 4; 24 |
| Quoted second-hand: Clinton Creek asbestos tailings, Yukon, average since 1978 ([Wilson 2011](https://static1.squarespace.com/static/5806b872ff7c50adea9acb25/t/65e4e4f3adb356594ecdcc7b/1709499639179/Wilson+et+al,+2011+-+Environ+Sci+Technol.pdf)) | 62 |
| Model, Dumont at 2 %, thin-layer gain alone: now; before | 3; 9 |
| The same at 3.5 %, before; at 12.5 %, before | 15; 23-29 |
| Model total (untouched, layers, turning) at 12.5 %, before | 49-61 |

[Model rows D, shorter winter, central.] The old model let the gain grow with brucite and with tonnes on an unchanged area. At 12.5 % its total was two to two and a half times Mount Keith's sampled rate and at least six times the best Dumont tailings column. No source supports that gain on this area. Clinton Creek's 62 t, if right, shows that some tailings do better; it is another material in another kind of pile, and its own source was not opened.

**Changed.** The thin-layer gain is now carried per hectare, as untouched uptake already was: 6.6 t at Mount Keith before winter, lower below 2.5 % brucite, no higher above it. The same rule is in [mineral_s20](../mineral_s20/README.md) and [newmine2_s20](../newmine2_s20/README.md). It is still a model [D]; no field test of thin layers was found.

| Dumont designed in, (c), target $202 | Withdrawn twice | Now |
|---|---:|---:|
| Stated shares, shorter winter | 177-201, then 267-311 | **523-731** |
| Stated shares, longer winter | 212-241, then 304-355 | **598-835** |
| Any brucite content of 2.5 % or more, both winters | read as a pass from about 3-4 % | **460-700** |
| Turning only | not run, then 461-1,380 | 461-1,380 |

Thin layers now cost more than they bring at a turning gain of 7.9 t and less than they bring at 3.2 t. With a second 2,090 ha paid for, Dumont is $1,543-2,286.

**Other audit items.** The slide's time axis is corrected above. Dumont's 2,090 ha is on no page; it is derived. Crawford's C$220 million (used only for the cost of a second area) and its 1.61 % brucite come from a study too large to re-open. That injection uses half of Crawford's brucite is this study's assumption; the company gives no share.

**Where Dumont stands, in bounds.**

- At the assumed 2 % brucite it misses on every carried reading: $523-835 against $202.
- Brucite content is not a pass condition. At any content of 2.5 % or more it is $460-700.
- A pass would need a turning gain of 34.5 and more than 40 t a hectare a year in the shorter and longer winter at 2 % brucite, against 3.2-7.9 t supported, or a thin-layer gain per hectare several times what the model gives. Neither has been measured.

**Result in one sentence.** Dumont designed in misses, at any brucite content, because air does not reach the tailings fast enough in this model; only a measured uptake per hectare far above today's evidence would change that.

## After the second red team (2 January 2027)

A second fresh session attacked the closest cases. **No figure for a mine designed in changes:** its gains from turning (3.2 and 7.9 t) are what the cells show for about 20 turns a year, and the attack found no fault in them. Weekly churning, kept apart here and priced in [mineral_s20](../mineral_s20/README.md#after-the-second-red-team-2-january-2027), does change. It drew up to 40 t of *extra* CO2 per hectare a year, while the churned cells took up 37 t *in all*. Capped at the best-supported 28 t, it costs **$311-335 at Dumont (31-33 %), not $253**; at exactly the cells' yearly rate of 21 t it costs $280-301. All miss $202. This note's script was not rerun, as it does not use the churning model.
