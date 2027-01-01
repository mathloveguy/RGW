# Where each route's money goes: the gap between best case, central and expected cost

AI model results from desk work; nothing measured; nobody contacted; no expert review. Checked and corrected by a second AI session (end of page).

**Result.** Across 37 route cases re-run from the notes' own scripts, the part that carries the most dollars is the bundle of building and running cost lines (handling, ploughing, wages, rent, plant price, power), the largest part in 23 of 37, partly because it bundles the most lines: counted one switch at a time, physical performance leads in 13 and a cost line in 12. Refusal is the largest part in only 3. Supposing one input at its best end takes the sum to $20 in one case only (a 300,000 t/y wastewater works that does not exist, consent supposed certain: $19.9), and in none at a real, documented site.

## How to read this

Each switch sets one input to its own best end and re-runs the expected cost (200,000 draws, same seed); baselines repeat the published figures. A switch is a **test of weight, not a finding: no switched figure on this page is a cost, a forecast or evidence that the change can be had, and none may be quoted as one.** The study's costs are the "Expected" columns. Most switches are facts of nature or prices, not design choices. Parts overlap, so their dollars do not add ([groups.csv](groups.csv), column "interaction").

Limits: where a script moves many small lines with one "price level" (the lime, pool, leachate, biochar, wood and iron models of [expected](../expected/README.md)), they cannot be split. Each note's chosen design is held fixed; only works size, which works and mill size are scale switches. Capital charge is switched to zero only where the script exposes it cleanly (17 cases); that is a weight, not an option.

## The parts, across routes

| Part | Median USD per t removed | Largest case | Largest part in |
|---|---:|---|---:|
| Building and running cost lines | 56 | dry lime pools, 258 | 23 routes |
| Physical performance | 57 | old lime heaps, 234 | 4 |
| Losses that cut net tonnes | 37 | Rosignano, 193 | 6 |
| Scale or design (8 cases) | 24 | Rosignano, 178 | 0 |
| Capital charge | 24 | Rosignano, 316 | not ranked |
| Effect or technical failure | 21 | leachate, 104 | 1 |
| Monitoring, registry, overheads | 9 | Rosignano, 318 | 0 |
| Refusal or missing site | 2.5 | Rosignano, 429 | 3 |

Refusals are cheap per tonne because only study money is lost. They weigh where the tonnage is tiny (Rosignano, 400 t/y; Qingzhen, $148) and they always cut the expected tonnes, which this table does not show.

## Where one input alone carries the sum to $50 or less

The last column supposes the input at its best end; nothing shows it can be had.

| Route (storage class) | Expected (the study's cost) | Input supposed at its best end | Sum under that supposition |
|---|---:|---|---:|
| Wastewater, 300,000 t/y paper works (A) | 56 | consent certain; or size doubled | 20; 31 |
| Wastewater, 150,000 t/y paper works (A) | 101 | consent certain | 35 |
| Recirculated slag leachate, paper (A) | 280 | every price and upkeep line at the note's best | 48 |
| Forest slash buried (B) | 85 | handling $15, not $38, a dry t; or 95%, not 50%, of carbon still buried at 100 years | 42; 47 |
| Ocean iron, research only (B) | 140 | all cost lines at best; or blooms certainly sink carbon | 21; 39 |
| Storm wood in landfills, paper (B) | 118 | 1.4% of carbon lost, not 7% | 49 |
| Forest regrowth, Acre, best design (C) | 58 | paid land is not re-cleared | 33 (43 with high growth) |
| Forest regrowth, Acre, ordinary design (C) | 77 | paid land is not re-cleared | 42 |
| Trees on Sahel cropland; in Colombian pasture; Uganda (C) | 90; 97; 79 | gain of 1.11; 3.6; 3 t C/ha/y measured | 36; 37; 32 |
| Rangeland grazing, northern Kenya (C) | 54 | gain 0.42 t C/ha/y; or gain certainly real | 23; 27 |
| Mangroves, Senegal (C) | 104 | gain 4.4 t C/ha/y | 45 |
| Old pasture ploughed deeply (C) | 82 | gain 16 t C/ha measured | 48 |

Already in $20-50: Marquis ethanol CO2, unbuilt (47; stacked savings 36) and far-western Acre forest (45, area derived). None is durable air capture at a real site. The full list is [facts.csv](facts.csv).

The facts that decide most: **discharge consent** (wastewater), **unmeasured prices and upkeep** (leachate, iron), **carbon gain per hectare** (class C) and **whether payment stops re-clearing** (forest).

## Routes that do not reach $20 under these switches

"All best" sets every switch to its best end together, keeping the study's capital charge and a registry fee ($0.5 a tonne at the ethanol works). It is a floor-like stack of favorable ends, not a design, and it holds each note's chosen design. Two notes' own best points are lower because they change the design or use a more extreme input: Qingzhen 17.2 (3,000 ha, every permission assumed) and biochar 22.

| Route | Expected; all best | Why |
|---|---|---|
| Ethanol CO2: Red Trail; ADM | 79; 42 and 75; 44 | capital is the largest single line (ADM $40 of 75), then power and upkeep |
| Ethanol CO2, six works; Kansas disposal water | 80; 25 and 118; 37 | compression, well and capital |
| Rosignano wastewater | 605; 32 | about 400 expected t/y carry the fixed monitoring, application and capital |
| Field-kiln biochar | 150; 32 | labour and methane |
| Idle lime, Qingzhen | 352; 29 | a one-off stock of about 1,200 expected t/y carries inquiry and setup; three permissions |
| Rice straw in desert cells | 126; 28 | bulky straw to bale, haul and bury, and the feed it displaces |
| Tequila stillage | 142; 26 | wells for dilute liquid |
| Buried wood; old lime heaps | 157; 25 and 331; 21 | collection and decay; working a heap |

Not driven by this script (figures from their READMEs, not re-run): [Magadi](../magadi_e20/README.md) expected 560, floor 38, 470 with consent held; [first capture machine](../machines_e20/README.md) 916, floor 259 (mature paper 289, floor about 165-184); [Gulf basin](../anoxic_e20/README.md) 256, floor 34, 219 with permit in hand (most draws remove nothing); [serpentine](../serpentine_e20/README.md) 1,650-2,030, floor 96; [slurry](../slurry_e20/README.md) 840 and 1,120, best 97; [farm microbes](../microbial/fieldcheck/README.md) 1,030, set by the prior on the effect. Magadi, the machines, serpentine and slurry cannot reach $20 on their own floors. Other ethanol designs and [biogenic_e20](../biogenic_e20/README.md) were not re-run.

## Routes that pass $20 only by stacking many best ends

With everything at best: Marquis ethanol $17.7 (stacked savings $16.5), ocean iron $2, Uganda trees $3, humid lime pools $10, slash $11, humid lime $12.5, mill char $15, storm wood $17, dry lime $18, leachate $19, dry pools $19, film machine $20, all class C routes $1-9, paper wastewater works $4-6. [paths.csv](paths.csv) gives the order in which single switches remove the most (2 to 8 are needed; humid lime goes 109, 62, 37, 22, 17). Each step needs its own evidence.

## For later design work

1. **Routes with a real site** are held up by tonnage against fixed cost (Rosignano, Qingzhen) or by capital and running cost (ethanol). Neither is solved by a permit.
2. **Lime and pool routes** need at least four inputs to be good at once. The heaviest are uptake per fresh surface, the price level of the bundled lines, water price and moving cost; all are cheap to state and unmeasured.
3. **The single most valuable measurements** by this map: re-clearing of paid regrowth, carbon gain per hectare of trees on farmland, handling cost and decay of buried slash, and loss from landfilled storm wood. None is durable for 1,000 years.

## Changed after a first result

A smoke run set log-distributed inputs to the extreme of their table (for example 4 times the note's uptake law); they are now set to the 5th or 95th percentile (dry lime with that one switch: 53 before, 85 after). The certain-consent switch for tequila and Kansas had let consented draws skip the later failure odds; corrected (tequila refusal part: -26 before, 2 after). Capital switches that did nothing or misbehaved (old heaps, wood, biochar) were removed.

## Files

`python3 -B gap.py` (about 9 minutes on 8 cores) writes routes, switches, groups, parts, paths, facts, lines (cost lines of the lowest-cost routes; they add up to the expected cost), sources and ledger CSVs (the ledger has a header only: no route is newly priced). The next switch in paths.csv is chosen at 20,000 draws and reported at 200,000.

## Independent check (1 January 2027, second AI session)

**Confirmed.** The first version re-ran byte-identical. All 37 baselines repeat the published expected costs. Spot checks against the notes' own functions or figures: paper wastewater works with consent certain 34.6 and 19.94 (and the consent note's own threshold for $20 is 299,000 t); Rosignano with consent 176; Acre forest without re-clearing 32.5; Marquis stacked 35.7. Both "changed after a first result" entries are right and go against the low figure: the 53 and 85 for dry lime were reproduced, and the corrected consent switch keeps the right odds among consents.

**Corrected.**

| Item | Before | After | Why |
|---|---|---|---|
| Ethanol, all best: Red Trail; ADM; Marquis; stacked | 54; 57; 24; 20.1, "never $20" | 42; 44; 17.7; 16.5 | capture upkeep ($6-13 a tonne), permit extension and the plants' own high tonnage had no switch |
| Name of the largest part | "small cost lines" | building and running cost lines | it holds main lines: slash handling, ploughing, wells, plant price, power |
| "Largest in 24 of 37" | stated alone | 23, with the single-switch count | partly an effect of bundling |
| Qingzhen, biochar | "whatever changes" | under these switches | the notes' own best points are lower |
| Wording of switched figures | "would fall to" | "supposing" | not results |

**What is inside the bundle**, five lowest expected costs, USD per expected net tonne, refused studies included ([lines.csv](lines.csv)). In the bundle: power, upkeep and the price of plant and wells inside capital (ethanol); establishment, rent and premium, upkeep (forest); both programme lines (grazing); site capital, site upkeep and variable cost (wastewater, only about 12 of 55.8). The other lines are shown for scale and belong to other parts.

- **Marquis ethanol, stacked, 35.7:** capital 12.6, power 7.5, capture upkeep and labour 6.2, injection and monitoring 2.6, land and state fee 2.0, insurance and tax 1.9, closure 1.3, registry 1.2, repairs 0.4.
- **Far-western Acre forest, 44.9:** establishment 18.4, land rent and owner premium 13.1, yearly upkeep 10.4, monitoring 1.7, preparing the project 1.0, registry levy 0.3.
- **Marquis ethanol, 47.2:** capital 20.8, power 9.6, upkeep and labour 6.2, injection and monitoring 2.6, insurance and tax 2.2, land and state fee 2.0, registry 2.0, closure 1.3, repairs 0.4.
- **Kenya grazing, 53.9:** programme running, yearly 31.5, monitoring 12.6, programme set-up, once 9.7, registry levy 0.2.
- **Paper wastewater works, 300,000 t, 55.8:** site monitoring 14.6, study and application, yearly charge 12.9, site capital and closure, yearly charge 7.4, registry fee 5.4, staff 4.6, overhead 3.8, site upkeep, 4% of capital 3.6, method and protocol, yearly charge 2.1, variable cost 1.4.

Forest lines include their share of overhead. The best ends themselves are the notes' judgments and were not re-sourced here.
