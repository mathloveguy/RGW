# What would meet the 20 % target if plant carbon counted?

AI model results from desk work; nothing measured by us; nobody contacted; no expert review. 2 January 2027.

**These routes are OUTSIDE the subject as the study reads it (capturing CO2 from ordinary air). Here plants took the carbon from the air. Earlier notes did not accept them (fermentation was "not air capture"; wood and char were class B). Widening the subject is the owner's decision; this note supplies figures for it.**

**No row below is a pass of the study's target.** "Would be within" means only: the arithmetic falls below 20 % of a machine's cost if the owner widened the subject.

**Result, resting on assumed and transferred inputs (corrected by the check and the source audit at the end):**
- **Fermentation CO2, Texas:** about $77 a net tonne (12 % of a machine) for the one store applied for, would be within. It is planned at 0.35 Mt a year, its permit is under review, and nothing is stored today. US plants running elsewhere average $71; none of them is in Texas.
- **Fermentation CO2, Alberta:** the province's one ethanol plant is too small for its own well ($249, 28 %: outside). It would be within ($103, 12 %) only if a nearby store took its 0.03 Mt a year at an assumed fee.
- **Pulp-mill CO2, Alberta:** $158 (18 %), would be within, but narrowly: storage $15 a tonne dearer, or a mill short of steam ($167-181), takes it to the line of $175. Nothing is stored today; one mill has been studied at 1.3 Mt a year. Never built at a mill at scale.
- **Pulp-mill CO2, Korea: outside.** $206 (21 %) on a Korean store that does not exist, $298 (31 %) shipped abroad.
- **Wood and char:** no 1,000-year evidence; on today's evidence none would be within anywhere.

`python3 -I biogenic_s20.py` rebuilds every CSV. Tags: [S] source read, [N] sibling note, [D] derived, [A] assumed or judged.

## Figures

2025 dollars per net tonne. C is the current machine cost in that place [N]; the target is 0.2 C. (b) if it works; (c) steady-state expected; (d) counting the chance the stable state is never reached. "Today" is (c) with the present chance that the storage claim is wrong. Percentages are of C. All rows are in [results.csv](results.csv).

| Route, place | Target | (b) | (c) | (d) | Today | If the subject were widened, would (c) be within? |
|---|---:|---:|---:|---:|---:|---|
| Fermentation, US plants running today (none in Texas), against a Texas machine (C 617) | 123 | 70 | 71 (11 %) | 71 | as (c) | yes |
| Fermentation, Texas, the one store applied for, 0.35 Mt [D] | 123 | - | 77 (12 %) | 77 | as (c) | yes |
| - three large Texas plants, each with its own well [D] | 123 | - | 59 (10 %) | 59 | as (c) | yes |
| - smallest Texas plant, own well [D] | 123 | - | 106 (17 %) | 106 | as (c) | yes |
| Fermentation, Alberta (C 873), own well [D] | 175 | - | 249 (28 %) | 249 | as (c) | no |
| - sent to a shared store, fee $27 [A] | 175 | - | 103 (12 %) | 103 | as (c) | only if a store takes it |
| Pulp mill, Louisiana (623) | 125 | 120 | 143 (23 %) | 147 | - | no |
| Pulp mill, Alberta (873) | 175 | 131 | 158 (18 %) | 161 | - | yes, narrowly, with spare steam |
| Pulp mill, Korea (969), Korean store (none exists) | 194 | 177 | 206 (21 %) | 257 | - | no |
| Pulp mill, Korea, shipped abroad | 194 | 271 | 298 (31 %) | 311 | - | no |
| Pulp mill, Norway (799) | 160 | 164 | 195 (24 %) | 200 | - | no |
| Wood in a mine, Texas | 123 | 92 | 150 (24 %) | 163 | 289 | no |
| Wood in a mine, Korea | 194 | 119 | 204 (21 %) | 221 | 395 | no, narrowly |
| Wood in a mine, Alberta | 175 | 92 | 150 (17 %) | 163 | 289 | arithmetic only: evidence missing |
| Wood in a mine, Norway | 160 | 104 | 174 (22 %) | 189 | 336 | no |
| Wood under clay, Texas | 123 | 88 | 141 (23 %) | 168 | none removed | no |
| Wood under clay, Alberta | 175 | 88 | 141 (16 %) | 168 | none removed | arithmetic only: evidence missing |
| Wood under clay, Korea | 194 | 118 | 205 (21 %) | 244 | none removed | no |
| Wood under clay, Kenya (898) | 180 | 76 | 135 (15 %) | 160 | none removed | arithmetic only: evidence missing |
| Char, kilns, Kenya | 180 | 166 | 232 (26 %) | 269 | 364 | no |
| Char, pyrolyser, Korea | 194 | 189 | 259 (27 %) | 301 | 403 | no |
| Char, pyrolyser, Alberta / Texas | 175 / 123 | 282 | 388 (44 / 63 %) | 451 | 603 | no |

Iceland is not priced (no wood residue or mill). Fermentation CO2 is not priced for Korea, Norway, Kenya or Louisiana: no supply beside a store was found. The own-size rows put each plant's size into [hub_e20](../hub_e20/README.md)'s cost model at mean inputs; they are not full expected values, and Red Deer lies far below the sizes the model was fitted to.

## Evidence for 1,000 years

| Route | Grade | What there is |
|---|---|---|
| Fermentation, pulp CO2 in rock | measured for years, modelled to 1,000 | the same storage evidence the study accepts for machines |
| Wood in a salt or dry mine | survival measured, loss rate none | Hallstatt timbers from 1526-1245 BC survive [S]; no mass-loss figure was opened; survivors are not a population. A registry module exists and argues each project from short incubations extrapolated [S] |
| Wood under clay | one measurement, extrapolated | one log, up to 5 % lost in 3,775 years [S]; laboratory landfill wood lost 0-29 % [N] |
| High-reflectance char | analogue and modelled | a registry credits carbon with reflectance of 2 % or more for 1,000 years [S]; not observed over 1,000 years; the older decay curve leaves 17 % [N] |

For wood and char, (c) is the stable state **after** the evidence has come in well: 10 % of sites still fail [A]. "Today" uses 30 % (mine) and 45 % (clay) failing, or a 35 % chance the reflectance test is wrong [A]. These chances are judgments and decide the answer: mine wood in Texas is $122 with no failing sites, $150 at 10 %, $289 at 30 %, and removes almost nothing at 50 % [sensitivity.csv](sensitivity.csv). Lost carbon partly leaves as methane, charged at 100-year warming weight, so a failed store can be a net source.

## What decides cost and supply

- **Residue with no other use.** Wood and char figures hold only for residue that would have rotted or been burned in the open. Residue used as fuel would be replaced by other fuel. No residue price document was opened for any country; prices are assumed (Korea $40-145 a dry tonne). Doubling it moves mine wood to $194 (Texas) and $302 (Korea).
- **What would have happened anyway.** 0-5 % of residue carbon is deducted as remaining [N]. Fermentation and flue CO2 are taken as vented today [A]; whether any Texas plant sells its CO2 was not found, and one at Hereford has [capture in development](https://carbonstorage.io/facilities/hereford-ccs) [S], so not all of it would be additional. Forest-carbon effects of pulp wood are not priced.
- **Char loses about half the wood's carbon,** and its cost figures come from a study using energy crops [S]; replacing them with residue is a derived, favorable step [D on A].
- **Pulp mills:** no full-scale mill capture operates. Capture and compression cost is from three Nordic studies [S], brought to 2025 dollars [D]: $79-83 at a pulp mill with spare steam, $95-97 at a mill that also makes paper (IEAGHG); $60-82 and $53 (Chalmers). Used: $80, and $96 for Korea, whose only kraft mill makes paper too. IEAGHG and the later Chalmers study assume power at EUR 40-50/MWh; the earlier Chalmers study's power value includes renewable subsidies. Korean power at $128 is not added, which favors Korea.
- **Fermentation:** drying, compression, pipe or fee, wells, monitoring, closure, insurance and registry are all counted in [hub_e20](../hub_e20/README.md), without credits [N]. Two thirds of the tonnes behind $71 are Nebraska plants whose pipeline fee is assumed and whose tonnage is capacity. Emissions of growing the corn are left with the fuel, not charged here.

**Tonnes a year.** Fermentation: about 2.3 Mt injecting or shipping in the US at $68-79 [N], none of it in Texas. Texas: nothing today; 0.35 Mt planned [S, a directory]; 1.1 Mt would be every plant at 90 % capture, a ceiling and not a supply [D on S]. Alberta 0.03 Mt [D on S]. Part of such CO2 is already claimed as cleaner fuel (58 % at Red Trail [N]) and could not be counted again. Pulp: nothing today; a [study at Alberta's Hinton mill](https://www.eralberta.ca/?p=17176) considers 1.3 Mt a year [S]; one announced Gulf project (3.7 Mt over its life, excerpt). Wood and char: not established; 0.05-0.3 Mt per hub is a guess [A].

**Before a stable state.** Pulp: 5-10 mill plants [A]. Wood: a decay rate from a dated population of buried or salt-stored wood, including what rotted, and about 10 sites followed with buried samples [A]. Char: agreement that reflectance proves 1,000 years, and measured reflectance of real batches.

## Owner's decision and open evidence

- **Owner:** does plant carbon count? If yes, only fermentation CO2 has both running plants and accepted storage evidence. It is small and already priced in the $20 notes.
- **Evidence:** whether wood or char lasts 1,000 years, and how much unused residue exists. The owner's yes settles neither.

## Changed after the first result

The first run omitted the deduction for carbon that would have remained anyway. Adding it raised costs: mine wood Texas (c) $144 to $150; Kenya char $203 to $232; Korea char $233 to $259; Texas char $349 to $388. No verdict changed then; the check below changed two.

## Independent check (2 January 2027, second AI session)

Figures here are those of the check; the next section overrides them where they differ.

The delivered script reproduced its files; the corrected one gave identical files on two runs.

**On the page, opened again.** IEAGHG Tables 17-18; both Chalmers figures (EUR 41 / 56 with compression; 35.8); the Texas and Alberta plant lists; Kern's Table 2 (all regional figures used); the 3,775-year log with up to 5 % lost; the mine module's six months of tests; the 2 % reflectance test. Machine costs match the common table; its only later correction (Ordos) is not used here. Decay, with methane, is inside (c) for wood; a discounted share is inside (c) for char.

**Changed (before -> after).**
- Fermentation, Texas: $69 -> $71. The average counted the Nebraska plants twice. Own-size rows added as a cross-check; Louisiana dropped (no ethanol plant listed).
- Fermentation, Alberta: $79, within -> $249 with its own well, outside. The transferred cost belongs to plants about four to twenty-five times larger. $103 if a shared store takes it.
- Pulp-mill capture: $68 -> $80 a tonne captured ($114 in Korea). The first figure raised 2018 euros by only about 10 %, and Korea's mill is an integrated one. Louisiana 130 -> 143, Alberta 144 -> 158, Norway 182 -> 195.
- Korea: $185, within -> $213, outside. Hub and shipping had been blended in one price range; they are now separate, and (d) carries the even chance that no Korean store opens. Even at the cheaper mill cost the hub case is $182, on a store that does not exist.
- Labels: "yes" for wood now says the evidence is missing; ledger class for wood and char is B, not A.

**Not checked or not found.** Whether Texas plants sell CO2 today; the $27 fee; storage prices in Alberta, Louisiana and Norway; steam balances of Alberta's mills (short of steam: $189, outside); residue prices; every failure chance for wood and char; the Hallstatt slides.

## After the source audit (2 January 2027)

An AI [source audit](../evidence/verification_s20/findings_d.md) questioned seven rows here. Settled by the checking session, which opened the pages itself. The note stays outside the study's subject; nothing in it is a pass.

1. **Depth of the Texas store: right.** The [state tracker](https://www.rrc.texas.gov/media/ysfbe1yp/class_vi_application-10162026.pdf) gives 8,100-9,400 ft and one well; the model had about 5,000 ft. At 8,750 ft: large plants $55 -> $59, smallest $95 -> $106.
2. **"The $71 contains no Texas tonnes": right, and the row was mislabelled.** It is the average of Red Trail and Blue Flint (North Dakota), Decatur (Illinois) and the Nebraska pipeline plants, weighted by tonnes; Nebraska is two thirds, with an assumed fee and tonnage ($10 on the fee moves it about $7). Renamed.
3. **Supply: right.** 1.1 Mt is a ceiling. The plan is 0.35 Mt, from a directory that does not say which plant it covers; the tracker gives no tonnage. New row for it: both plants, one deep well, an assumed 115 km pipe from Plainview: $77. At half the tonnes it is $118, still within $123 but only just; at all the two plants' CO2, $55.
4. **Vented today: right, not on any page.** It stays assumed. Oxygen removal, if a store required it, would add about $3-5 (the auditor's estimate, not rerun).
5. **Pulp mill, tonnes avoided against captured: wrong for Alberta, right for Korea.** IEAGHG Table 8 gives the same tonnes avoided and captured at the pulp mill, so $158 stands. At the integrated mill they differ (Table 9: 1.848 captured, 1.662 avoided), which the check had missed: capture $114 -> $96; Korea $213 -> $206 and, shipped, $305 -> $298. With a narrower judged range the first is $191, just under $194, on a store that does not exist and without Korea's dearer power; with the chance of no store it is $257. It stays outside.
6. **Alberta storage price: right, no page gives it.** $35 (20-70) is assumed; $15 more brings $158 to $175, the target itself.

Variants are in [sensitivity.csv](sensitivity.csv).
