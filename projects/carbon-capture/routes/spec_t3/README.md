# Designing backwards from 3 %: fifteen machines, and how close the best ones get

AI model results from desk work, 1 January 2027; nothing measured; nobody contacted; no expert review; checked by a second AI session ([end](#independent-check-1-january-2027-second-ai-session)). Every design is a **paper case**.

**No examined design reaches 3 % of today's cost if it works. The lowest is rock ground to dust in a warm sea off Oman: 15 % if a mature operation works ($88 a net tonne against $573), 27 % expected mature, 49 % expected first plant.** It could not be deployed today: parties to the sea-dumping convention, Oman among them, hold that ocean alkalinity work [other than legitimate research should be deferred](https://wwwcdn.imo.org/localresources/en/OurWork/Environment/Documents/LC_LP/2023%20STATEMENT%20ON%20MARINE%20GEOENGINEERING.pdf) [S]. Its floor, 2.3 %, is the only one under 3 %.

2025 US dollars per net tonne from ordinary air; class A (1,000 years or more); capital at 7.5 % a year plus 2 % (floor) or 4 % upkeep; no credits. Tags: [S] read, [N] study note, [D] computed by [`spec_t3.py`](spec_t3.py), [A] judged, [U] search excerpt or recalled. Untagged figures are [D], mostly on judged inputs.

## 1. The budget

Arithmetic of the [yardstick note](../limits_t3/README.md), with 473 kWh at $12.9/MWh all year, $4.3 for storage and $3 for staff, water and sorbent ([budget.csv](budget.csv)).

| May cost, $ per yearly tonne | Quebec | Oman | Iceland |
|---|---:|---:|---:|
| Today's cost; 3 % of it ($ per net tonne) | 1,010; 30.3 | 573; 17.2 | 919; 27.6 |
| Air contact [A split] | 38 | 7.6 | 31 |
| First sorbent fill | 7.5 | 1.5 | 6.3 |
| Regeneration plant | 45 | 9.2 | 38 |
| Compression | 30 | 6.1 | 25 |
| Storage works, everything else | 30 | 6.1 | 25 |
| **Whole plant** | **151** | **31** | **126** |
| Or rock used once at 0.25 t CO2 per t: all handling, per t of rock | $6.3 | $3.1 | $5.6 |

Today's costs are the [common baseline](../baseline_t3/README.md)'s [N, checked]; Quebec's is modeled for Becancour (low 616) and used here for Thetford Mines. A compressor alone costs $86 or more [N], so in Oman a machine that makes pure gas does not fit at all.

## 2. Fifteen architectures

Floor: every input at its best end. "Works": middle inputs, mature, no failure. Quantities and prices: [quantities.csv](quantities.csv), [rock_inputs.csv](rock_inputs.csv), [architectures.csv](architectures.csv).

| Architecture | Capital, $ per yearly t (floor / works) | kWh per t | Cost, % of today's (floor / works) | What decides |
|---|---:|---:|---:|---|
| **B. Fine peridotite in a warm sea** | 21 / 103 | 80 / 267 | **2.3 / 15** | uptake per t of rock |
| **C. Wet nets, rejected heat, gas into reinjection water** | 167 / 778 | 110 / 250 | **3.7 / 23** | equipment price |
| **A. Breathing heap** | 258 / 1,870 | 462 / 2,030 | **3.8 / 33** | permeability |
| New dry heap of brucite tailings, air blown in | 0 / 0 | 150 / 600 | 4.6 / 27 | rock per tonne |
| Air blown through crushed-concrete stock | 0 / 0 | 100 / 300 | 4.8 / 67 | mostly not additional |
| Alkaline groundwater pumped to pools | 208 / 2,080 | 455 / 1,520 | 6.3 / 64 | 66 g of CO2 per m3 [A] |
| Magnesia loop in a forced-air heap | 171 / 585 | 250 / 600 | 7.3 / 35 | kiln, compressor |
| Acid-base cells on midday sun, acid into peridotite | 178 / 1,330 | 1,300 / 2,200 | 7.9 / 52 | idle cells |
| Borrowed kiln in its idle season, lime heaps | 225 / 670 | 250 / 500 | 8.5 / 34 | part-year compressor |
| Very small factory-made units | 150 / 1,500 | 500 / 1,500 | 9.6 / 84 | mass; gathering gas |
| Open alkaline pond with a kiln | 366 / 3,930 | 150 / 350 | 11 / 141 | area, evaporation |
| Fresh crushed peridotite heap | 0 / 0 | 150 / 600 | 11 / 92 | slow rock |
| Glazed trays, sun and night cold | 332 / 2,270 | 170 / 400 | 11 / 174 | one cycle a day |
| Freezing CO2 from polar air | 1,650 / 13,400 | 3,740 / 11,200 | 27 / 252 | leaks in cold recovery |
| Plain air bubbled into basalt water | 0 / 0 | 16,700 / 83,300 | 38 / 455 | 0.6 g of CO2 per m3 |

Not among the fifteen: tilled nickel tailings ([mineral_t3](../mineral_t3/README.md): $83 if it works, 20 % of their own modeled cost). Very large plants, moisture swing and wind-fed kilns are in [gulf_t3](../gulf_t3/README.md) and [passive_e20](../passive_e20/README.md). At $5/kg a factory-made machine in Oman may weigh about 6 kg per yearly tonne.

## 3. The three taken further

Stated before computing ([design_first.txt](design_first.txt)). Full table: [results.csv](results.csv); lines: [cost_tree.csv](cost_tree.csv). These were chosen before the check changed A and the heap rows.

| $ per net tonne (% of today's) | Floor | Works, mature | Works, first | Expected, mature* | Expected, first |
|---|---:|---:|---:|---:|---:|
| A. Breathing heap, Thetford Mines | 39 (3.8) | 332 (33) | 500 (50) | 315 (31) | 531 (53) |
| B. Fine rock in the sea, Oman | 13 (2.3) | 88 (15) | 122 (21) | 156 (27) | 282 (49) |
| C. Wet nets, Hellisheidi | 34 (3.7) | 212 (23) | 288 (31) | 351 (38) | 729 (79) |

\* Assumes the core step works and is permitted. First-plant figures count judged failures ([expected.csv](expected.csv)). A's expected mature figure is below its "works" figure because heaps that a pilot shows to cost over $602 are not built.

**A. Breathing heap.** Air is blown through holes into an existing dry asbestos-residue heap; nothing is moved, heated or compressed. Vents at Black Lake release air with [10 ppm of CO2](https://studio.m-anage.com/agu/fm14/webprogram/Paper15716.html) [S]. The [110 Mt heap at Thetford](https://hero.epa.gov/hero/index.cfm/reference/details/reference_id/6862039) takes up to 100 t a year and could hold 3 Mt [S, abstract].
- *Decides:* air permeability. We infer about 3x10^-10 m2 for the heap and 2x10^-9 at a vent [D on U, A]; no measured value was found.
- *Missing:* 3 % needs 1.8x10^-9 with everything else at its floor, **about 6 times** the value used; with middle hole prices, about 190 times. Grains also coat over [S].

**B. Fine rock in the sea.** Quarry peridotite, grind to 10 micrometres, put it on the shelf; the sea is contactor and store.
- *Decides:* t of CO2 per t of rock. A [model](https://iopscience.iop.org/article/10.1088/1748-9326/ad4664) gives 0.87 for olivine, dissolving fully in 9 to 84 years at 30 to 10 C [S]; a 40 % olivine rock holds 40 % of that. We use 0.24, keeping 0.7 after secondary minerals [A].
- *Against it:* in [one laboratory test](https://www.frontiersin.org/articles/10.3389/fclim.2022.831587/full) (closed shaken bottles, 0.1 mm grains) alkalinity fell; its sea model kept 0.21 with secondary minerals and 0.58 without, a factor of 0.36 [S]. At 0.36 the design costs 162 (28 %) if it works, and expected 211 (37 %) mature, 383 (67 %) first. At zero it removes nothing. No field value was found.
- *Missing:* at $14.8 handling per t of rock, 3 % needs 1.2 t per t: **4.8 times** our value, more than olivine gives. So handling must fall to $3.1 at 0.24, or $7.2 at 0.57. A copper mine assumes $7.5 for mining, milling and office alone [U].
- Grinding (65 kWh per t of rock; Bond's law with a fine-size correction gives about 60-110 for work indices of 11-20 [D on U, A]): power is about $14 of the $88, and with mill capital about $27: large, but not what decides. Its emissions are partly counted twice (the model's 0.87 is already net of grinding).
- The floor is fragile: $20 (3.5 %) with a working copper mine's costs, or with measurement at $8 instead of $1.5; $19 if uptake five years late is discounted at 7.5 % (works becomes $127). Measurement at $40 makes works $130.
- About 9 kg of nickel per tonne of CO2 would enter the sea [D on U, A]; in the laboratory it stayed in new minerals. A first plant refused 90 times in 100, not 50, has an expected cost of $507.

**C. Wet nets.** Amino-acid solution on nets in the wind; released by rejected brine heat; compressed to 25 bar; dissolved in water already being reinjected.
- *Decides:* installed plant, $778 per yearly tonne if it works (Orca about $3,700 [N]).
- *Missing:* 3 % needs $97, **8 times cheaper**, and other yearly lines must fall from $112 to $18 a tonne.

## 4. Verdict

- **Lowest if it works: 15 %** (B), if a permit existed. None reaches 3 %. On Oman's low current cost ($304) even B's floor is 4.3 %.
- **Peridotite across notes** (against $573): on land, [mineral_t3](../mineral_t3/README.md) has 27 / 159 / 231 (5 / 28 / 40 %; quarry fines assumed to exist, 0.08 t per t); [desert_t3](../desert_t3/README.md) 23 / 433 / 839 (4 / 75 / 146 %; first plant, waiting counted). The sea is lower than mineral_t3 mainly by assuming three times the uptake, unmeasured. A summary should carry the land 28 % / 40 % and give 15 % only as a research case.
- **Measure first:** (1) alkalinity gained per t of Oman rock dust in flowing warm seawater and on sediment, with nickel, over a year: under 0.42 t per t, B misses 3 % even with all else at floor. (2) A two-hole air test in a Thetford heap over winter and summer. (3) A 100 t/y net contactor with release unit.

## Limits

- Most prices are judged [A], as are failure chances. Favorable: $40-120 per metre for holes (shallow vapour wells about $520 [U]), mill capital, net prices. Land and asbestos rules are priced only as odds.
- Two abstracts were read through a PubMed search tool, which the campaign's no-data-service rule excludes ([sources.csv](sources.csv)). The figures used from them (110 Mt, 100 t, 3 Mt) are confirmed on a public EPA page; the other abstract carries no figure.

## Changed after the first result

B's net factor fell from 0.93 to 0.87 (gas-fired power): works $82.8 to $88.5, expected $145/262 to $156/282. The budget was aligned with the yardstick's charge and net factor (Iceland's plant 149 to 126). Tests for B were added.

`python3 -B spec_t3.py` (seed 20261231) writes every CSV, including [deciding.csv](deciding.csv), [sensitivity.csv](sensitivity.csv), [ratios.csv](ratios.csv) and [ledger.csv](ledger.csv).

## Independent check (1 January 2027, second AI session)

**Confirmed.** Two reruns byte-identical. Reopened: the uptake model, the laboratory test, the Thetford figures, the sea-dumping statement; three screen capital figures recomputed. Grinding energy is plausible on a recalled correction; no measured figure for olivine at 10 micrometres was opened. The heap's expected figure below its works figure is sound, though its mature pilot is free, which favors it.

**Changed.**
1. Quebec's current cost 602 -> 1,010 (common baseline). A's ratios 6.4 / 55 / 52 / 88 % -> 3.8 / 33 / 31 / 53 %; dollars unchanged; permeability factor 23 -> 6. The build gate stays $602.
2. Pipes and pads of single-use heaps had been charged as lasting capital: brucite heap $34 / 203 -> 47 / 269; peridotite heap $45 / 364 -> 64 / 528.
3. Added: laboratory-uptake, refusal and monitoring cases, and the legal position. B's central figures are unchanged.
