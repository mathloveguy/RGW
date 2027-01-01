# Air capture in the humid tropics: how far below today's cost can a design go?

AI model results from desk work, 1 January 2027; nothing measured; nobody contacted; no expert review. Every design is a paper case.

**Result: no examined design reaches 3 % of today's cost at any of six places, expected or if it works.** Machines that work and mature cost 44-50 % of today's. Basalt spread on tropical farmland, transferred from a Brazilian case, is 4.3 / 36 / 52 % of its own route's current cost (floor / if it works / expected). Against a machine at the same place it looks lower (3.0-3.2 / 25-27 / 36-39 %), and with a charge for waiting years for the tonnes its floor is 3.2-3.4 %. Checked and corrected by a second AI session ([below](#independent-check-1-january-2027-second-ai-session)).

2025 US dollars per net tonne, storage of 1,000 years or more (class A), capital at 7.5 % a year, no credits or revenue. Tags: [S] opened source, [N] study note, [D] computed by [`humid_tropics_t3.py`](humid_tropics_t3.py), [A] judged, [U] search summary only.

## Today's cost (C0)

No built plant with a usable cost was found in a tropical place. C0 is the study's [first hydroxide plant](../machines_e20/README.md) at design performance with local prices [D on N, A].

| Place | C0 | C0, inputs low | Target (3 %) | Gas $/GJ, power $/MWh, storage $/t [A, U] |
|---|---:|---:|---:|---|
| Singapore (storage shipped out) | 686 | 404 | 20.6 | 14, 180, 60 |
| Johor, Malaysia | 608 | 337 | 18.2 | 9, 110, 35 |
| Niger Delta coast, Nigeria | 566 | 304 | 17.0 | 2.5, 90, 35 |
| Takoradi, Ghana | 607 | 339 | 18.2 | 7.3, 120, 40 |
| Reconcavo, Bahia, Brazil | 604 | 336 | 18.1 | 11, 80, 28 |
| Java / Sumatra | 596 | 326 | 17.9 | 9.5, 75, 30 |

Tree for Nigeria (C0 / 3 % line): capital 326 / 9.8; upkeep, labour, tax, chemicals 156 / 4.7; storage chain 41 / 1.2; power 20 / 0.6; gas 14 / 0.4; water 4 / 0.1; monitoring 3.5 / 0.1. Other places: [cost_tree.csv](cost_tree.csv).

**How humidity enters.** Regeneration heat: no change (the kiln takes calcium carbonate). Water make-up: 4 t per t CO2 against 9 in dry places [A]. Compression: 5 % more power (warm cooling water). Contactor: warm humid air helps capture ([An 2022](https://ornl.gov/publication/climate-impact-co2-capture-efficiency-and-levelized-cost-liquid-solvent-based-dacdirect) [S]); not credited. Capital: no country factor (Nigeria would likely be dearer).

A research plant in Porto Alegre (humid subtropical, not a named place) was budgeted at [about R$ 60 million](https://portal.pucrs.br/en/?p=137288) for 300 t/y [U], about $37,000 per yearly tonne. As a baseline it would give a target near $100. It is not used: it includes research, and the model is the harder baseline.

## Designs, stated before computing ([design_first.txt](design_first.txt))

Moisture swing is left out (little capacity in humid air [U]); amines take up water that must be driven off [U]; 28 C seawater cannot drive a release step.

- **D1, humid-air lime racks.** Slaked lime in thin layers on roofed, open racks; wind, no fans, no spraying; oxy-fired gas kiln.
- **D2, carbonate fill.** Carbonate solution, indifferent to water, over cooling-tower fill; bicarbonate stripped with crop-residue or gas steam.
- **D3, basalt fines on farmland.** Water is the reagent. Figures of [mineral_t3](../mineral_t3/README.md) for Sao Paulo, transferred unchanged [N, A].
- **H, reference:** the hydroxide plant.

| Design (range over places) | Floor | First plant, works | Mature, works | Expected | % of C0: floor / mature / expected |
|---|---:|---:|---:|---:|---|
| H hydroxide | 44-140 | 566-686 (= C0) | 249-344 | 905-1,100 | 8-20 / 44-50 / 160 |
| D1 lime racks | 128-215 | 608-748 | 471-611 | 1,210-1,370 | 23-31 / 83-89 / 199-213 |
| D2 carbonate fill | 97-143 | 578-689 | 458-570 | 2,150-2,280 | 16-21 / 76-83 / 333-380 |
| D3 basalt (not Singapore) | 18 | 150 | 150 | 218 | 3.0-3.2 / 25-27 / 36-39 |

Expected figures are for a first plant (D3: a programme). "Mature" for H is the study's paper plant with middle inputs and no failures. With failures counted it is $289-384 (51-56 %), the level [buydown_e20](../buydown_e20/README.md) reaches after about 11 doublings, some 2,900 large plants, and never in one draw of four; for D1 and D2 the number of earlier plants was not established. H's floor is energy, water, storage and monitoring only. D1's and D2's floors also include best-end equipment; without equipment and labour they are 8-19 % and 7-13 % ([checks.csv](checks.csv)). Core-step failure: D1 45 %, D2 70 % [A]. Rows: [results.csv](results.csv).

## Why it stops

| Design (Nigeria, mature) | Two largest lines | Kind |
|---|---|---|
| H | plant capital; gas | engineering; price |
| D1 | kiln island 132; racks 110; labour and upkeep 110 | **engineering** |
| D2 | fill 119; labour and upkeep 98 (stripper 92) | **engineering**: slow uptake |
| D3 | rock handled per tonne taken up; monitoring | **physical** share reacting; **commodity** rates |

For a kiln design, fuel for the reaction heat alone (4.05 GJ, physics) costs $8 in Nigeria and $24-49 elsewhere: half the target at best, above it elsewhere ([checks.csv](checks.csv)).

**D1 with best-end values added in turn** (Nigeria, [steps.csv](steps.csv)): 471 → racks take up 100 kg/m2/y on $8 racks 330 → cheap kiln 224 → lean operation 194 → cheapest gas 186 → storage $15, monitoring $2 156 → 128 (23 %).

**D3 to 3 %** needs, per [mineral_t3](../mineral_t3/README.md): 0.22 t net CO2 per tonne of rock with free fines and $5.3 monitoring reaches $18; 0.39 t is needed against its own baseline. Central is 0.12. No field result shows either, and the sibling's basalt baseline rebuild found no net removal demonstrated in its documented case ([croprock](../replication/croprock/README.md)).

## Worse or better than a dry place?

- **Hydroxide: about the same.** Humid water use saves $5-11 on C0. Differences between places (566-686) are mostly gas, power and storage prices. The dry places of [desert_t3](../desert_t3/README.md) are 549-648.
- **Lime: better.** With the same prices, dry-air uptake and spraying would raise D1 by $156-158 ([climate.csv](climate.csv)). That humidity above 70 % clearly speeds lime is measured; the doubling used here (30 against 15 kg/m2/y) is judged.
- **Sun heat and moisture swing: worse.** Weaker direct sun and humid air rule out the two best desert designs (checked desert figures $330-337 if they work). So the best working machine here, plain hydroxide at $249-344 mature, is not clearly worse.
- **One-way rock: plausibly better** (warm, wet soil), not credited.

## Limits

- All design inputs and failure chances are judged ([inputs.csv](inputs.csv)). Rack uptake and kiln price carry D1; share of rock reacting carries D3.
- Most price and humidity sources are search summaries ([sources.csv](sources.csv)); no lime rack has been tested outdoors in the tropics that we found. Rain, flooding, salt air, security, land and injection permits are not priced. No operating CO2 store was verified at the Nigerian, Ghanaian or Brazilian places.
- Basalt storage is class A only if the bicarbonate reaches the sea. Johor, Ghana and Nigeria farmland and rock supply were not checked.
- Not designed: Indonesian nickel slag and saprolite as ready-broken magnesium rock (a lead only).

**Changed after the first result:** the hydroxide reference's "first plant, works" had been C0 plus 40 % capital; it is now C0 by definition. Added the waiting-charge test on the basalt floor. No design input changed.

`python3 -B humid_tropics_t3.py` writes the CSVs.

## Independent check (1 January 2027, second AI session)

**Confirmed.** Reruns byte-identical before and after the changes. C0 (566-686) follows the same model as the checked desert C0 (549-648) and sits beside the common baseline's humid Gulf coast of the United States ($623); none of these six places is in [common_c0.csv](../baseline_t3/common_c0.csv) yet. The basalt figures match [mineral_t3](../mineral_t3/README.md) as corrected (18.2 / 150 / 218; own baseline 420). The 24.7 there is tailings, not basalt.

**Humidity, sources reopened.**
- *Solvent plants.* [An 2022](https://ornl.gov/publication/climate-impact-co2-capture-efficiency-and-levelized-cost-liquid-solvent-based-dacdirect): cost depends on temperature more than on humidity, and evaporation is highest in dry air. [Brooks 2024](https://www.frontiersin.org/articles/10.3389/fclim.2024.1394728/full): a 1 Mt plant gives 1.07 Mt in south Florida and 0.28 in cold Wyoming. So "about equal to a hot dry place" holds, and the tropics are clearly better than a cold one. Any gain would lower C0 and the design together.
- *Lime.* The [Aalborg paper](https://vbn.aau.dk/ws/files/814641115/1-s2.0-S2212982025002392-main.pdf), unread by the author, was read: above 70 % humidity carbonation is significantly faster; outdoor samples near 81 % humidity reached 75 % in six days at 2 mm and 50 % in about a week at 5 mm. It was a Danish trial, not a tropical one.
- *Amines and moisture swing.* Still search summaries [U]; no figure rests on them.

**Changed.**
1. *Hydroxide floor, 29-36 % → 8-20 %* (166-244 → 44-140). The first version used the best mature plant with all its equipment, where the rules ask for physics and bought-in prices. That, not humidity, is why it stood above other notes' floors.
2. *Lime uptake, middle 40 → 30 kg/m2/y*, what the trial supports at 75 % conversion with no time lost [D on S]; dry 20 → 15.
3. *"If it works" runs at 90 % of design output*, as C0 does (was 80 %). With change 2, D1 stays at 471-611; D2 falls from 496-607 to 458-570. D1 expected 1,170-1,330 → 1,210-1,370.
4. The 2,900 plants belong to the $289 expected level, not to $249; the text now says so.

**Which basalt ratio to carry.** Its own route's baseline (4.3 / 36 / 52 %), the harder one. Uptake in African or Asian farmland is not evidence here; it is a Brazilian case moved unchanged.
