# Blowing air into nickel tailings: does it bring buried brucite to 3 % of a machine's cost?

> **Later finding (2 January 2027):** the tailings figures here from mineral_t3 and tailings_world_t3 (for example Mount Keith at $83-127 if it works and $132-229 expected) rest on a thinner-lift gain, since withdrawn, that needs about twice the tailings area. Corrected, Mount Keith is expected at $248-362 a tonne (41-60 % of a machine there) and no tailings design passes 20 %. The verdict on 3 % is unchanged, because the corrected figures only rise ([mine note](../mineral_s20/README.md)).

AI model results from desk work, 1-2 January 2027; nothing measured, nobody contacted, no expert review; checked and corrected by a second AI session ([below](#independent-check-2-january-2027-second-ai-session)). All designs are PAPER CASES: no operation blowing outdoor air into tailings to store CO2 was found, and two of the three mines are unbuilt; **a planned mine removes nothing until it exists.**

**No: no design reaches 3 % of a machine's cost, and no floor does.** The best way, turning each thin flow weekly before it is buried, costs 15-22 % at the three mines if it works and 17-26 % expected. Fans under buried sand or rock cost 37-233 % if they work. The "4-6 %" carried elsewhere for a published aeration model should be dropped.

2025 US dollars per net tonne from air, stored as solid carbonate (class A), capital at 7.5 %, no credits. [S] read, [N] study note, [D] computed, [A] judged, [U] search summary only.

## What is measured and what is modeled

- **The published model.** [Power et al. 2020](https://www.remineralize.org/wp-content/uploads/2022/01/Power-et-al-2020.pdf) put 10 cm columns of Baptiste tailings (0.6 % brucite) in humid air. *Measured:* 3.5 kg of CO2 per m2 a year in the first week, 1.0 over 30 days, brucite gone in about 120 days. *Modeled:* 19 kg, by raising the gas diffusion coefficient until CO2 was even through the column [S]. That is a ceiling for perfect supply, without fan, pipe or pressure.
- **The nearest outdoor test.** [FPX cells](../evidence/tailings/README.md), 12 cm, Baptiste tailings, August to November 2020 in British Columbia: churned against untouched, 2 against 1 g/kg in 24 days of daily turning, then 5.8 against 2.5 after 83 days with about weekly turning [S, company]. The extra arrived at about the same rate per day on both schedules, about 24-26 t per hectare a year [D]. Churned uptake in all was 3.7 kg per m2 a year ([company](https://fpxnickel.com/blog/2021/06/09/fpx-nickel-reports-expanded-field-tests-demonstrating-the-baptiste-deposit-has-unique-potential-to-become-the-nickel-industrys-first-large-scale-carbon-neutral-operation/)), a fifth of the model.
- **Supply limits, not brucite.** The reaction rate rises in line with CO2 content, [2,400-fold from air to pure CO2](https://www.imwa.info/docs/imwa_2013/IMWA2013_Harrison_464.pdf) [S]. In a Dumont test cell CO2 falls from [390 to 100 ppm](https://studio.m-anage.com/agu/fm14/webprogram/Paper23135.html) with depth; diffusion limits it [S]. Its milling residue takes 1.4 kg per tonne a year [U].
- **Water and crusts.** Columns at 10 % CO2 point to [20-60 % wetness and a stop before all brucite is used](https://studio.m-anage.com/agu/fm14/webprogram/Paper27486.html) [S].
- **Not found:** air permeability of any nickel tailings. Water tests elsewhere give beaches [10^-8 to 10^-6 m/s, at best 10^-5](https://books.gw-project.org/hydrogeology-and-mineral-resource-development/?p=65) [S], about 10^-15 to 10^-12 m2 [D].

## Why air is a hard carrier

A tonne of CO2 needs 2.1 million m3 of air at 60 % removal; each 100 Pa of fan pressure costs 96 kWh [D]. In three years, through sand at 2x10^-12 m2, wind reaches 0.10 m, winter warmth 0.14 m and diffusion 0.05-0.15 m; weather pumping brings 12 g per m2 a year ([physics.csv](physics.csv)). Mines lay metres. If every gram of brucite reacted, 3 % of a machine is only $0.37 per tonne of tailings at Dumont, $0.29 at Baptiste and $0.28 at Mount Keith.

## Designs, stated before computing ([design_first.txt](design_first.txt))

- **A. Fan cells.** The sandy half, split off by cyclones, in 1-1.5 m lifts between piped waste-rock blankets with small fans, running ten years.
- **B. Churned flows:** each thin flow turned until buried.
- **C. Tailings in waste rock:** paste dropped into the voids of waste-rock lifts, with fans. Only 1.5-2.4 Mt a year fits.

The mine must change how it places tailings and lend waste rock (priced). Frost takes 40 % of the year in Canada. Uptake that happens anyway is subtracted; 85 % of the rest is credited.

| $ per net tonne (% of a machine there) | Floor | Works, mature | Works, first | Expected | Net t/y, works / average |
|---|---:|---:|---:|---:|---|
| **Dumont** (1,010; 3 % = 30.3) A | 62 (6.2) | 476 (47) | 735 (73) | 749 (74) | 69,900 / 4,600 |
| B | 40 (4.0) | 148 (15) | - | 171 (17) | 12,300 / 2,200 |
| C | 93 (9.2) | 374 (37) | 671 (67) | 760 (75) | 13,300 / 1,200 |
| **Baptiste** (873; 26.2) A | 67 (7.6) | 497 (57) | 756 (87) | 713 (82) | 67,500 / 2,800 |
| B | 48 (5.5) | 188 (22) | - | 227 (26) | 7,200 / 1,100 |
| C | 105 (12) | 435 (50) | 803 (92) | 886 (101) | 7,600 / 400 |
| **Mount Keith** (607; 18.2) A | 118 (20) | 1,410 (233) | 3,210 (529) | never worth building | 10,600 / 0 |
| B | 35 (5.8) | 130 (21) | - | 155 (26) | 16,200 / 2,600 |
| C | 127 (21) | 622 (103) | 1,250 (206) | never worth building | 9,800 / 0 |

Expected counts [A]: mine laying tailings within 15 years, 40 % Dumont, 35 % Baptiste and Mount Keith; owner refuses 30 %; gas does not pass 40 % (A) or 35 % (C); brucite four times slower 35 %; for B, 35 % failure. A $3 million pilot comes first for A and C, and nothing dearer than a machine is built. An unbuilt mine mostly cuts tonnes, not cost per tonne: if Dumont ran, A would still be $743.

**All are dearer than the [earlier note's](../tailings_world_t3/README.md) turning with thinner lifts** ($83 at Mount Keith, $121 Dumont, $214 Baptiste). B has no thinner lifts, which carry most of that design's tonnes; without them that note reads $128 at Mount Keith.

## Does the earlier turning figure survive?

The author argued that the cells gave 0.18 t per hectare per turn, against the 0.75 the earlier design assumes, so its $83 should be $120. That 0.18 averages daily turning (0.07 per turn) with about weekly turning (0.48, turn count estimated): uptake followed time more than turns. The earlier design assumes 15 t per hectare a year at 20 turns, below the cells' yearly rate but at an interval (18 days) never tested. **$83 if it works and $132 expected stand, with a caution.** Mount Keith, if it works / expected [D]:

| Reading | $ | % of 415 | % of a machine (607) |
|---|---|---|---|
| As it stands | 83 / 132 | 20 / 32 | 14 / 22 |
| 8.4 t per hectare (0.42 per turn) | 101 / 162 | 24 / 39 | 17 / 27 |
| 3.7 t per hectare (0.18 per turn) | 120 / 194 | 29 / 47 | 20 / 32 |

Turned weekly at 24 t it is $93; with no turning, thinner lifts alone, $106. Neither the gain from turning nor that from thinner lifts has been measured at a mine.

## What stops it, and by how much ([cost_tree.csv](cost_tree.csv), [sensitivity.csv](sensitivity.csv))

Dumont A if it works: air layers $161, power $108, splitting and placing $102, overhead $46, fans $42. Each alone exceeds the $30 target.

- **One input at a time, if it works: nothing gets A or C to 3 %,** not any permeability, 60 % brucite, or free equipment and handling.
- From A's floor, permeability would have to be **55 times** better at Dumont and 145 at Baptiste: clean gravel, not ground ore.
- B needs 5 times (Dumont) or 8 times (Baptiste) the cells' extra uptake at the same passes.
- Were thickening and placing in rock free because a mine wants them for itself, C's floor at Dumont is $32 (3.1 %), and $152 if it works. Labeled variant only.

## The mines

Dumont is permitted but had no investment decision in July 2026 [U]; Baptiste is [in assessment](https://magazine.cim.org/en/news/2026/baptiste-nickel-project-enters-environmental-assessment-process-en/) [S]; Mount Keith is suspended [U]. Brucite at Dumont (2 %) is assumed.

## The measurement that would decide

First, air permeability of cycloned, drained sand from pilot-plant tailings: about $0.15 million, three months [A]. Under 5x10^-12 m2 (89 % likely on our spread), drop A. Then paired outdoor cells through two thaw seasons: untouched, turned daily, and blown, with carbon measured in the solids: about $3 million [A].

| Outcome, expected cost at Dumont ([test.csv](test.csv)) | $ (%) |
|---|---:|
| A today / gas passes / passes above 5x10^-12 | 750 (74) / 740 (73) / 616 (61) |
| B: cells' gain, weekly / half the model, daily / full model, daily | 172 (17) / 201 (20) / 98 (10) |

No outcome reaches 3 %.

## Limits

Permeability, equipment prices, odds and test costs are judged; brucite may go to the slimes. Uneven flow, dust, dam safety and crushed pipes are not priced. Several papers would not open ([sources.csv](sources.csv)).

## Changed by the author

Before the first run, rock blankets were added. After it: power emissions now count in the layout choice and Mount Keith's fans use solar (A there $3,590 to $1,350; C $506 to $530); late tonnes are charged on handling (Dumont A $440 to $476, C $321 to $374; Dumont A expected $719 to $749).

`python3 -I aerate_t3.py` (seed 20261231) imports `../mineral_t3` and `../tailings_world_t3` and writes the CSVs.

## Independent check (2 January 2027, second AI session)

**Confirmed.** The author's script reproduced its CSVs; the corrected one gives identical files twice. Reopened: Power 2020 (pages 5-8: 10 cm columns, 0.6 % brucite; 3.5 kg in the first week measured; 19 kg modeled with CO2 held even through the column, brucite gone in 14 days); both FPX releases. Recomputed: 2.1 million m3 of air per tonne, 96 kWh per 100 Pa, 5,500 m3 a second. Read in the code: the three post-run changes.

**Changed.**

| | Before | After |
|---|---|---|
| B schedule | 25 t/ha, 130 turns | 24 t/ha, 52 turns (weekly, the cheaper tested schedule) |
| B if it works: Dumont / Baptiste / Mount Keith | 268 / 310 / 250 | 148 / 188 / 130 |
| B expected | 300 / 358 / 286 | 171 / 227 / 155 |
| B floor | 33 / 34 / 46, the published ceiling | 40 / 48 / 35, 28 t/ha (a contradicted rate cannot be a floor) |
| "4-6 % should read 24-37 %" | 100 turns at 25 t/ha | 16-26 % at the cells' weekly schedule ([sensitivity.csv](sensitivity.csv)) |
| Mount Keith correction | $83 to $120 | not adopted; kept as a sensitivity |

B's 41 % at Mount Keith against 14 % for tilled tailings was two differences: no thinner lifts (18,100 t a year) and 6.5 times as many turns.

**Still weak.** The cells are one company's, 12 cm deep, 1-2 % brucite, one autumn; no turn count was published for the weekly phase. Air permeability of nickel tailings was not found. Most prices and odds are judged.

