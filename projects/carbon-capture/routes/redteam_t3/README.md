# Is the 3 % verdict wrong or misleading? A red team

> **Later findings (2 January 2027):** the $83 if it works and $132 expected for tilled tailings at Mount Keith stand with a caution, since the gain per turn is unmeasured at any mine: a stricter reading of outdoor cell tests gives $101-120 (24-29 % of $415; 17-20 % of a machine at $607) if it works and $162-194 (39-47 %; 27-32 %) expected ([aeration note](../aerate_t3/README.md)).

AI model results from desk work, 1 January 2027. Nothing was measured, nobody was contacted, no expert has reviewed this. A second AI session checked and corrected the note ([below](#independent-check-1-january-2027-second-ai-session)).

**The verdict stands: no attack found a design that removes extra CO2 at 3 % of today's cost, expected or if it works. No figure on the [summary page](../target3/README.md) has to change; a few need a label.** For the turned nickel-mine waste, carry $83 if it works and $132 expected, 20 % and 32 % of $415.

2025 US dollars per net tonne, class A (1,000 years or more) unless stated. Percent is of today's cost in that place. Tags: [S] read, [N] study note, [D] computed by [`redteam_t3.py`](redteam_t3.py), [A] judged, [U] search summary or recalled. All designs are paper cases. Full table: [attacks.csv](attacks.csv).

## What the attacks found

| Case | Today's cost | Floor | Works | Expected | Standing |
|---|---:|---:|---:|---:|---|
| Turned tailings, Mount Keith | 415 | 25 (6.0 %) | 83 (20 %) | 132 (32 %) | carried |
| Same, against a machine at that mine | 662 | 25 (3.7 %) | 83 (13 %) | 132 (20 %) | context |
| Fine rock in the sea, Norway, mature, wait not charged | 799 | 9 (1.2 %) | 53 (6.6 %) | 63 (7.9 %) | another convention; research only |
| Texas complex moved to East Mesa, mature, on paper | 1,470 | - | 229 (16 %) | 269 (18 %) | not a design |
| Same, against a hydroxide copy there | 756 | - | 229 (30 %) | 269 (36 %) | not a design |
| Dunite as road gravel, Southland, New Zealand, wait charged | 689 [A] | 17 (2.4 %) | 189 (27 %) | 245 (36 %) | new idea, not established |

Turned tailings: 25,400 t a year if it works, about 47,000 t at the floor, at an idle mine.

### 1. The baseline at Mount Keith (attacks 1, 4)

- **The point.** Rock in Oman and the Quebec heap are judged against a machine in the same place; tailings and Brazilian basalt against their own modeled cost. Against a machine, basalt reads 25 % and 36 % [D on N].
- **Why 415 is carried.** Tailings and farmland basalt have a way of being done today, which the [common table](../baseline_t3/common_c0.csv) lists and marks for use; Oman rock and the heap have only a design's own cost. The [check of the mineral note](../mineral_t3/README.md) said to carry the own-route ratio, the harder one. Both are study models.
- **The machine figure is soft.** The common table's $607 covers "Moomba and Mount Keith", about 1,940 km apart [D; Moomba recalled], with Moomba's $35 storage chain. A judged pipe of about 600 km adds $55 ($27-140), giving $662; pipe and building ranges give $634-867. With the machine model's own low end it is $384, below $415 (tailings 22 % and 34 %). At the route's own low end, 350, they are 24 % and 38 %.
- **Remote building.** An index puts [Kalgoorlie at 155 against Perth's 100](https://www.rlb.com/wp-content/uploads/sites/1/2026/01/2026-RLB-Rider-Digest_Perth_Digital_2.pdf) [S], for urban commercial buildings only. At 25 % more the machine is about $782: 11 % and 17 %.
- **Idle mine.** It is [suspended](https://en.wikipedia.org/wiki/Mount_Keith_Mine) [S]. With a restart one time in four, expected is $141 (21 % of 662).

### 2. East Mesa's $1,470 (attacks 1, 4)

It is the dearest machine baseline. It prices a 100,000-tonne sorbent plant paying about $175 a tonne to truck or pipe CO2 580 km [N]. Moving the checked Texas complex there on paper gives 16-18 % when mature, below every machine design actually examined; water, climate, permits and land were not looked at. Against a hydroxide plant copied there ($756, the red team's own construction [D on A]) it would be 30-36 %. First plants: $571 and $911 (39 % and 62 % of 1,470; 76 % and 121 % of 756).

### 3. Learning for field routes (attack 5)

Machines have mature figures, field routes none. Four doublings at 10 % [A] would take tailings to $56 and $88 (8.5 % and 13 % of 662). That needs about 16 brucite-bearing mines; one is named. A sensitivity, not a study figure.

### 4. Two conventions (attack 5)

- **Charging the wait** (7.5 % a year until rock dissolves) nearly doubles the sea-rock result. Without it Norway is 6.6 % and 7.9 % [N], still on a rate tanks have not shown. The study charges it.
- **Basalt** is charged neither in the design nor in its $420. Charged on both sides it is $216 against the [croprock rebuild's](../replication/croprock/README.md) $840, 26 % instead of 36 %.
- **Failures.** Designs count failed plants; today's cost does not. Counting both (x1.48, the study's 916 over 617, applied to Iceland too) gives, mature and expected, Texas 22 % and Iceland 24-26 %.

### 5. Removal that already happens is not extra (attack 2)

- **Mount Keith's tailings** took up about 39,800 t a year untouched [N]. Measuring alone: about $22 (5.3 % of 415), floor $9 (2.2 %).
- **Brazilian farmers** buy about 2 million t of rock dust a year [U], perhaps 240,000 t of CO2 [A]. Measuring alone: about $17 if it works (4.0 % of 420), $36 expected (8.5 %).

Both would happen anyway, so they remove **zero** extra tonnes, and against the carried figures neither is under 3 % if it works. Against machine costs they read 3.3 % and 2.8 %.

### 6. A design not in the fifteen or the matrix (attack 3)

Councils already buy gravel for unsealed roads, and traffic grinds it. Buying dunite instead leaves the price difference, extra haul and measurement to pay. Southland has about 2,960 km of such district roads and a dunite quarry at Greenhills [U]. An early [sweep](../sweep/README.md) had put reactive road gravel at $30 at best, without a design. Here: 12,100 t a year, $189 if it works, $245 expected; at the speed seen in sea-bed tanks $409 (59 %). Price, grinding, dust and fibre safety, nickel, and a way to measure uptake on a road are all unconfirmed.

## The three judged inputs that matter most (attack 6)

| Input | Used | If favorable | Effect, if it works |
|---|---|---|---|
| Air permeability of the Quebec heap (inferred) | 3x10^-10 m2 | 10^-8 m2 (33 times) | 33 -> 7.5 % |
| Extra uptake and pass price, turned tailings (83-day company test; judged) | 15 t/ha; $25 | 28 t/ha; $5 | 20 -> 12 % |
| Installed plant, Iceland's wet nets (no supplier) | $778 per yearly tonne | half | 23 -> 18 % |

None reaches 3 %. More: [inputs_that_matter.csv](inputs_that_matter.csv).

## Shared blind spots (attack 7)

1. The baseline row that names two distant places.
2. Failure odds and learning rates are judged; two models agreeing on them is not evidence.
3. A ratio rewards dear places. Turned tailings at $83 would "pass" wherever a machine costs $2,780 or more, without being any cheaper ([needed_current_cost.csv](needed_current_cost.csv)). Carry dollars with every ratio.

## Lines that were not really tested

- **Remote islands** (basalt on Reunion's cane fields, 21 % works, 31 % expected) and **an Arctic mine without a road** (tailings 15 % works): one-line arithmetic on judged numbers, with no source or named mine. They show nothing either way.
- **Polar stations, ships, platforms:** not costed.
- **Desalination, concrete, water treatment, mine ventilation:** not recosted; see the [matrix](../coverage_e20/README.md) and [yardstick](../limits_t3/README.md).
- **Fermentation CO2, Brazil (not air capture):** $64, 11 % of a machine in Bahia.

## What the summary should change

1. Tailings: keep $415, 20 %, 32 %; call it modeled present practice, not a machine; add the 25,400 t size.
2. Say the $1,470 top of the machine range is a small plant with a 580 km haul.
3. Write "Australia (Moomba)" for the machine row.
4. Say that uptake already happening is not extra removal.
5. Keep the verdict.

## Changed after the first result (author)

The first road-gravel run used the full laboratory rate law: $93 if it works, $120 expected. It was cut to 40 %, as in the [sea-rock note](../rock_sea_t3/README.md): $136 and $175, before the wait charge. East Mesa, basalt against a machine, the restart case and the tank-speed row were added after the first run. Design stated in [design_first.txt](design_first.txt).

## Limits

Pipe, island, Arctic and road costs are judged. Several pages were read only as search summaries ([sources.csv](sources.csv)). `python3 -I redteam_t3.py` (seed 20261231) writes the result CSVs, including [details.csv](details.csv) and [ledger.csv](ledger.csv).

## Independent check (1 January 2027, second AI session)

**Confirmed.** The author's script, run twice, reproduced its CSVs; so does the corrected one. Reopened: the Mount Keith suspension; the caveat on the building index (not its three numbers); the 361-mile haul in the US engineering study. Read in the code: the Reunion and Arctic cases.

**Changed.**

| | Before | After |
|---|---|---|
| Mount Keith headline | 13 % / 20 % of 662, "not 20 / 32" | 20 % / 32 % of 415; machine figures context |
| "Summary's own rule gives 13 %" | claimed | removed; the common table and the mineral check give 415 |
| Stack of four favorable steps ($1,160; 4.8 / 7.6 %) | a table row | withdrawn: a multiplication, not a design |
| $756 at East Mesa | "baseline note's own rule" | the red team's construction; that note lists only the sorbent plant there |
| Basalt with the wait charged | 51.5 %, design charged, baseline not | 26 %, both charged |
| "Only way under 3 % is to drop the extra-tonnes test" | claimed | false against the carried figures (4.0-5.3 %) |
| Road gravel: floor / works / expected | $16 / 136 / 175, wait not charged | $17 / 189 / 245, charged as rock on land is |
| Road gravel at tank speed | $292 | $409 |
| Island and Arctic attacks | "failed" | not really tested |
| Farmers' row in attacks.csv | "meets if it works: yes" | no: zero extra tonnes |

**Still weak.** No current cost at Mount Keith is measured, by either rule. The road idea borrows Patagonia's machine cost, assumes grains are always wet, and its floor below 3 % uses the full laboratory rate. The time written in design_first.txt (23:25) is later than the clock when this check ran; file times put the design a few minutes before the results.
