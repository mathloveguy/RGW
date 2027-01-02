# Rock or lime as both sorbent and store: can a design cost 3 % of today's?

> **Later findings (2 January 2027):** the $83 if it works and $132 expected for tilled tailings at Mount Keith stand with a caution, since the gain per turn is unmeasured at any mine: a stricter reading of outdoor cell tests gives $101-120 (24-29 % of $415; 17-20 % of a machine at $607) if it works and $162-194 (39-47 %; 27-32 %) expected ([aeration note](../aerate_t3/README.md)).
>
> **How to carry it from now on (2 January 2027; replaces the dollar ranges in the line above):** Tilled tailings at Mount Keith are carried as **$83-127 a net tonne if it works (20-31 % of the modeled present practice, $415; 14-21 % of a machine there, $607) and $132-229 expected (32-55 %; 22-38 %), for 16,000-25,000 t a year if it works and 6,000-11,000 on average**, a range and not one pair because the gain per turn is unmeasured at any mine, sources disagree on whether a quarter or about half of the brucite already reacts untouched, and the mine is idle, so it delivers none of this until it lays tailings again. ([both readings](../tailings_world_t3/mount_keith_range.csv))
>
> **Later finding (2 January 2027):** the tilled-tailings figures here, including Mount Keith's $83-127 if it works and $132-229 expected, use a thinner-lift gain that needs about twice the tailings area, so they are too low. On the same area, in the stable state, Mount Keith is $143-200 if it works and $248-362 expected ([mine note](../mineral_s20/README.md)).

AI model results from desk work, 1 January 2027; nothing measured; nobody contacted; no expert review; checked by a second AI session. All designs are paper cases.

**Result (as corrected by a second AI session, [below](#independent-check-1-january-2027-second-ai-session)): no examined design reaches 3 % of current cost in any of the four situations, expected, if it works, or at a floor that can physically happen.** The lowest defensible floors are 4-7 %; the best design if it works is tilled nickel tailings at 20 %, expected 32 %.

2025 US dollars per net tonne, capital at 7.5 % a year, no credits or revenue. Storage class A (solid carbonate; for basalt, bicarbonate, class A only if it reaches the sea). Tags: [S] opened source, [N] study note, [D] computed by [`mineral_t3.py`](mineral_t3.py), [A] judged, [U] search summary only.

## Today's cost (C0)

No operator's cost was found, so every C0 is a study model [N]; "as delivered" costs cannot be computed.

| Situation, place | C0 | Basis | Delivered so far | 3 % |
|---|---:|---|---|---:|
| Tailings, Mount Keith, Western Australia (idle; designed as if working) | 415 (low 350) | [tailings rebuild](../replication/tailings/README.md): tilling; low is thinner lifts | a company trial reports 100 t net in 18 months ([evidence](../evidence/tailings/README.md)) | 12.5 (10.5) |
| Peridotite, Hajar, Oman | 433 | [desert_t3](../desert_t3/README.md) ground peridotite, if it works | none | 13.0 |
| Lime looping, Tracy, California | 628 (low 528) | [STRATOS as designed](../gulf_t3/README.md), the cheapest plant orderable today (the earlier 395 was the study's *mature* lime model) | Tracy is built for about 1,000 t/y, at a company-stated [2,500 kWh per t](https://latitudemedia.com/news/heirloom-commercial-scale-california) [S]; no cost or delivered tonnes found; CO2 goes into concrete | 18.8 (15.8) |
| Basalt on farmland, São Paulo, Brazil | 420 (low 350) | [croprock rebuild](../replication/croprock/README.md); low uses a developer's credited yield | [235.5 t verified](https://registry.isometric.com/removal/rmv_1J854R4NN1S05AYQ), 2023-24 [S]; no cost | 12.6 (10.5) |

**Current cost trees** ($/t, [cost_tree.csv](cost_tree.csv), with each line's 3 % allowance in the same shares). Tailings: passes 263, monitoring 76, overhead 53, other 23. Peridotite: quarry and haul 213, grinding 123, spreading 80, monitoring 17. Lime (STRATOS): capital 371, upkeep 178, gas 27, storage 26, power 24, monitoring 3. Basalt: rock, grinding, haul and spreading 390, monitoring 30.

## Designs, stated before computing ([design_first.txt](design_first.txt))

- **T, tailings.** Free: rock already ground and placed by a mine, land already disturbed. A light autonomous rover turns drained beaches a few times a year; the mine's spigots lay thinner, rotated lifts; flux towers and a few cores; pooled monitoring. Limit: CO2 reaching the surface, and brucite (2.5 % of the rock).
- **P, peridotite.** Use quarry fines that already exist (**existence assumed; none found**), move them at most 10 km, spread thin. Untouched outcrop is no option: the whole Samail ophiolite takes up roughly [4x10^4 t a year](https://website.whoi.edu/gfd/wp-content/uploads/sites/14/2018/10/2008_Kelemen__Matter_PNAS_48505.pdf) [S], about 0.003 kg per m2 [D on recalled area]. Limit: share of the rock that reacts.
- **L, looping.** Magnesia instead of lime (less heat), wetted ground beds without fans; cheap calciner. Limit: heat and bed area.
- **B, basalt.** Aggregate-quarry waste fines, short haul, spread with the farmer's liming pass, warm wet climate, monitoring pooled over many farms. Limit: share of the rock that reacts.

## Results

| Design | Floor | If it works | Expected | Share of C0: floor / works / expected | Meets 3 %? |
|---|---:|---:|---:|---|---|
| T tailings | 24.7 | 83 | 132 | 6.0 / 20 / 32 % | no |
| P peridotite fines | 27.2 | 159 | 231 | 6.3 / 37 / 53 % | no |
| L magnesia beds | 41 | 303 | 815 | 6.6 / 48 / 130 % | no |
| B basalt fines | 18.2 | 150 | 218 | 4.3 / 36 / 52 % | no |

Expected: total cost over total tonnes in 200,000 draws on judged odds of refusal and failed uptake [A].

- The tailings floor delivers 47,000 net t/y at one mine, which is idle, and becomes $38 if 55 % of the brucite already reacts today, as one source says.
- The peridotite floor has no tonnage: no idle fines were found. At 0.08 t of CO2 per tonne of rock it is $36.
- L against Heirloom's announced Louisiana plant ($475m, not built; rebuilt at about $3,400 [N]) has a target of 102: the floor meets it, the other figures do not.

## What stops each

| Design | Two largest lines if it works ($/t) | Kind of limit |
|---|---|---|
| T | thinner lifts 25; monitoring 24 (passes 16) | today's practice, plus **physical**: 166,000 t/y is all the brucite laid down [D] |
| P | spreading and turning 47; haul 38 | commodity price per tonne of rock over **physical** uptake per tonne |
| L | beds 78; upkeep and labour 61 | engineering and bed kinetics; **heat** alone is $5-18, up to all of the target |
| B | spreading 50; haul 29 | as P; monitoring (17) alone exceeds the 12.6 target |

**Heat (L).** Reaction heat alone is 2.7 GJ per t CO2 for magnesium carbonate and 4.0 for calcium carbonate. At $2-4.5 per GJ that is $5-18 [D]. Against $18.8, lime at the higher price leaves nothing for equipment, and magnesia leaves $7-13 for everything else.

**Rock per tonne (P, B).** With if-it-works handling costs, P would need 2.4 t CO2 per tonne of rock, over four times what peridotite can hold (0.5-0.6 [U]).

## How far a list of changes gets ([steps.csv](steps.csv))

**T, from 83:** (1) 28 t/ha a year extra on 70 % of the beaches, lifts at $0.0245 per tonne of tailings: 51. (2) Monitoring $0.2M a year fixed and a $1 fee: 41. (3) Passes at $10/ha: 32. (4) 10 % overhead, 95 % of gain credited, $0.5M permits: **24.7 (6.0 %)**. Reaching 3 % would take about twice that uptake at the same cost.

**P, from 159:** (1) 0.11 t net CO2 per t of rock: 118. (2) Handling $2.2 per tonne in all: 32. (3) Monitoring $3: **27.2 (6.3 %)**. Reaching 3 % needs 0.27 t per tonne, which unground fines do not reach in decades [D on U].

**B, from 150:** 0.22 t per t of rock, free fines with spreading shared with liming, and $5.3 monitoring reach 18 (4.3 %). Reaching 3 % needs 0.39 t per tonne [D], at or beyond what basalt holds [A].

**L:** no list found. Its floor is 2.2 times the target.

## Worth testing first

Extra uptake from light turning of brucite tailings at a working mine with a control strip; uptake of crushed Hajar peridotite over two or three years, with an inventory of idle fines; and a basalt supplier's verified tonnes per tonne of rock with its cost.

## Limits

- All design inputs and odds are judged [A]. Dust, asbestos, dam safety, land consent and delay are not priced.
- Mount Keith is idle, so T needs a restarted or different mine with fresh tailings.
- C0 values are models with wide ranges.
- Unopened and search-only sources are marked in [sources.csv](sources.csv).

## Changed after the first result

The first run gave P an expected uptake distribution whose average (0.11 t per t of rock) exceeded the if-it-works value (0.08). It was lowered to average 0.08. P expected rose from $113 to $156. The check below changed more.

## Files

`mineral_t3.py` (standard library, seed 20261231) writes `ratios.csv`, `cost_tree.csv` (current tree, its 3 % line in the same shares, floor and if-it-works trees), `steps.csv`, `results.csv`, `baseline_check.csv`, `ledger.csv`.

## Independent check (1 January 2027, second AI session)

**Confirmed.** Two reruns byte-identical. Reopened: the Tracy article (1,000 t a year, 2,500 kWh, price and capital undisclosed). A new search found no built or operating cost for Tracy, InPlanet, Lithos, Mati or UNDO, only prices ($265-500) and models [U]. Every cost input stays judged; the post-hoc peridotite change was in the right direction.

**The two floors under 3 % were not physically possible as written.**

- *Tailings, $12.2 -> $24.7.* It took 53 t/ha from ten passes a year; the study's 57 t/ha ceiling is for daily churning, and about 30 passes in 83 days gave 21-28. It also added 33,000 t/y from thinner lifts, which exists only if 55 % of the brucite already reacts, in which case nothing is left for tilling. Now 28 t/ha at 20 passes plus 18,100 t/y.
- *Peridotite, $9.0 -> $27.2.* 0.40 t per tonne was the sibling's figure for finely *ground* rock. Unground 0-4 mm fines, always wet, with ten times smooth surface and no crust, take up 0.08 t in 15 years and 0.11 in 30 [D on a recalled rate, U]; 0.39 needs grains under 0.1 mm. The sibling's ground-rock floor is $23.

**Also changed.**

| | Before | After | Why |
|---|---:|---:|---|
| T, if it works | 63 | 83 | it used better values than the modes of its own draws |
| P, if it works / expected | 109 / 156 | 159 / 231 | the charge for waiting years for the tonnes, which its $433 baseline includes, was missing |
| B, if it works | 123 | 150 | yield 0.15 -> the sibling central 0.12 |
| L, baseline | 395 | 628 | 395 is a mature plant, not today's; ratios 10.5 / 77 / 206 -> 6.6 / 48 / 130 % |

**Which baseline?** For T, P and B the route's own cost is a model of something nobody runs at that cost; a capture machine in the same place is what the convention's default gives. Both ([baseline_check.csv](baseline_check.csv)):

| Floor / works / expected | Own route | Machine as designed there |
|---|---|---|
| T | 6.0 / 20 / 32 % of 415 | 4.1 / 14 / 22 % of 607 |
| P | 6.3 / 37 / 53 % of 433 | 4.7 / 28 / 40 % of 573 |
| B | 4.3 / 36 / 52 % of 420 | 2.9 / 24 / 35 % of 628 |

Carry the own-route ratio, the harder one. The basalt floor slips just under 3 % only against a machine figure borrowed from Texas; its storage is class A only if the bicarbonate reaches the sea. [baseline_t3](../baseline_t3/README.md) agrees on 415 and 420 and gives $617 for STRATOS; its California machine site, with storage far away, is $1,470, which would put L at 2.8 / 21 / 55 % there, before charging L for that storage.

**Weak points.** T's expected $132 is far below the sibling's $706 for Mount Keith; the gap is judged pass and lift prices and a restarted mine. Odds of refusal and failure are judged. The grain calculation uses a recalled rate constant.

**Reconciled, 1 January 2027 (second AI session), for the summary:**

- *Mount Keith tailings: carry $83 if it works and $132 expected*, on a mine taken as working; $135-141 if the idle mine restarts with a chance of a half to a quarter (restart cost not priced). [desert_t3](../desert_t3/README.md)'s $420 and $706 are the route's present practice, our baseline. [bridge_tailings.csv](bridge_tailings.csv) goes from 83 to 410: no thinner lifts 128, 50 passes a year 152, $80 a pass 348, dearer monitoring, overhead and crediting 410. The cut therefore rests mostly on a judged $25 a pass [A], which no operator has quoted.
- *Kind of floor.* Our floors are every line at its best price, equipment and field work included, with no failure and a perfect build. They are stricter than the T3 rules' "physics and bought-in commodity prices only". For L that narrower floor is $25.5, 4.1 % of C0. T, P and B are almost all field work, so no narrower floor is given.
