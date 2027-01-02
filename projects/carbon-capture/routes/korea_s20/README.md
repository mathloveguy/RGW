# Korea: can a stable-state expected cost come within 20 % of today's?

> **Later finding (2 January 2027):** the "26-38 %" quoted below for the best mature machines elsewhere is superseded: the Icelandic and Kenyan designs are now at 30-38 % of their own current cost ([sixth design](../iceland6_s20/README.md)). The statement that none is within 20 % stands.

AI model results from desk work, 2 January 2027; nothing measured; nobody contacted; no expert review; checked and corrected by a second AI session (last section). Every design is a **paper case**.

**No examined design passes. The target is $194 a net tonne (20 % of today's $969). The best stable-state expected cost of an air-capture machine is $506 (52 %), a 5 Mt hydroxide and gas-kiln complex on a shared Korean offshore store that does not exist ($607, 63 %, at the storage price korea_t3 used); even with storage free it is $410. Steel slag in the Dangjin power-station outfall, re-read for a stable state, is $412 (42 %), and $257 (26 %) even if it works: no pass either.**

## What exists today

No air-capture plant at scale, and no operating CO2 store. The large East Sea storage project's feasibility application was withdrawn over economics; the government now plans a 50,000 t a year injection trial for 2027-2031 [[S](https://www.asiatoday.co.kr/kn/view.php?key=20261223010009825)]. Every design below needs one to two orders of magnitude more storage than that.

Tags: [S] page opened, [D] computed by [`korea_s20.py`](korea_s20.py), [A] judged, [U] search summary. 2025 US dollars per net tonne of air CO2, stored 1,000 years or more, capital at 7.5 %, no credits.

## Storage first: the four ways

| Route | What was found | Used, per stored tonne |
|---|---|---|
| Shared offshore hub in Korean waters | Plan figures: transport $20 and storage $50 in 2030, $15 and $45 after 2050 [[S](https://www.esgeconomy.com/news/articleView.html?idxno=3313)]; no study named; domestic capacity about 730 Mt, or 24 Mt a year for 30 years (same article). The one Korean project with a budget: KRW 2.95 trillion for 1.2 Mt a year [[S](https://www.motir.go.kr/attach/down/095a2dda9c864e1d90d751f7668a1117/ac121f4fdd43c93838c17f15fd247f0f)], about $147 a tonne in capital charge alone, capture included [D]; withdrawn. Europe, mature: EUR 12-30 with transport and compression [U] | $60 (30-100) [A on S]: the after-2050 figure, for a hub many emitters share |
| Liquid CO2 shipped abroad | No tariff for Korean CO2 found. Whole chain with capture, Northeast Asia to Australia, $167-287 [[S](https://bcg.com/publications/2024/maritime-transportation-can-help-carbon-capture-sail-ahead)]; a report quoted by an advocacy group: at least $158 (Australia), $272 (Malaysia), contents not stated [[S](https://www.plan15.org/press/?bmode=view&idx=161107222)] | $145 (65-225): the chain less $60-100 for capture [D on S, A] |
| Carbonate in Korean slag | Slag is mostly used already; about 0.66 Mt reported without an outlet ([korea_sites_t3](../korea_sites_t3/README.md)), which at an assumed 0.1-0.25 t CO2 a tonne holds under 0.2 Mt. No carbonation cost found | not designed |
| Capture abroad | Not the Korean situation. Context: the study's best mature paper machines elsewhere are 26-38 % of *their own* current cost, so none is within 20 % either | - |

## Designs, stated before computing

- **M-H / M-S:** factory-made solid-amine modules, 1 Mt a year, beside a steel works on bought steam, to the hub or to ships.
- **K-H / K-S:** [korea_t3](../korea_t3/README.md)'s 5 Mt hydroxide and gas-kiln complex, to the hub or to ships.
- **S:** ground steel slag in the Dangjin outfall.
- **Not a favorable end:** no factory discount (no Korean price document was found); heat at the one documented steam price, $9.2 a GJ (the note before used $4); power at the industrial average $128 (night-only running idles the plant). **New:** hub or ship storage prices, and steady-state risks on monsoon and winter output, typhoon, store or ship and steam outages, monitoring credit and 5 % early closure [A].

## Results

Dollars (percent of $969) [D]. (a) every line at its best price; (b) mature, if it works; (c) stable-state expected, **the target figure**; (d) counting the chance the stable state is never reached.

| Design | (a) | (b) | **(c)** | (d) | First plant, works / expected | Net t a year, per plant |
|---|---:|---:|---:|---:|---:|---:|
| M-H | 138 | 470 (49 %) | **630 (65 %)** | 824 (85 %) | 1,000 / 1,800 | 0.60 M |
| M-S | 175 | 565 (58 %) | **733 (76 %)** | 896 (92 %) | 994 / 1,820 | 0.59 M |
| K-H | 181 | 402 (41 %) | **506 (52 %)** | 757 (78 %) | 1,160 / 1,490 | 2.8 M |
| K-S | 228 | 523 (54 %) | **635 (66 %)** | 840 (87 %) | 1,150 / 1,510 | 2.8 M |
| S, outfall slag | 39 (favorable case) | 257 (26 %) | **412 (42 %)** | 604 (62 %) | - | 16,000 |

Nothing passes on (c) or (d). No simulated machine draw reached $194. The nearest, K-H, misses by $312.

**(d)** ([road.csv](road.csv)): learning fails with chance 0.25 and the plant stays at first-plant cost; a Korean store never opens with chance 0.5, and a mature plant then ships (possible with chance 0.9) [A]. The state named in (c) is missed with chance 0.63 for the hub designs, 0.33 for shipping. (d) is so high because a first plant is expected to cost $1,490-1,820, more than C0, which is a plant working as designed.

**From korea_t3's 49 % to 41 %** ([bridge.csv](bridge.csv)): one change, storage from $110 to $60 (-$71). Plant, gas and power are the same.

**From (b) to (c)**, K-H, +$104: spread of plant cost 30, output and energy use 15, prices 3, grid carbon 9, storage price 5, land and monitoring price 6, outages 16, credit withheld 12, early closure 8. The plant-cost spread mixes sites with where learning ends; without it (c) is $474 (49 %).

**Before the stable state:** K designs, 12-14 capacity doublings (3,500-18,000 plants of 0.5 Mt); M designs, about 14 doublings at 8 % (7 at 15 %). Plus a Korean store (or a shipping chain) in operation. An M plant also needs about 285 MW of steam all year; the only Korean steam sale found is about 35 MW.

## The budget, line by line

| $ per net tonne | May cost at 20 % [A split] | K-H (b) | K-H (c) | M-H (b) | M-H (c) |
|---|---:|---:|---:|---:|---:|
| Plant capital | 60 | 136 | 185 | 113 | 185 |
| Upkeep, labor, land | 25 | 80 | 111 | 68 | 109 |
| Gas or steam | 45 | 70 | 82 | 103 | 112 |
| Electricity | 20 | 27 | 29 | 50 | 65 |
| Sorbent, water | 15 | 1 | 1 | 67 | 80 |
| Storage and transport | 25 | 86 | 96 | 67 | 76 |
| Monitoring | 4 | 2 | 3 | 3 | 3 |
| **Total** | **194** | **402** | **506** | **470** | **630** |

## What storage would have to cost ([need.csv](need.csv))

**No storage price gives a pass.** With storage free, (c) is $410 (K-H), $415 (K-S), $554 (M-H), $559 (M-S), all at least twice the target. Even at $30 a tonne, K-H would need plant capital at under 2 % of the design's. For M designs no capital price suffices: steam, sorbent and power alone exceed the target. M-H with storage $30, steam $4, sorbent $20 a tonne and capital 20 % lower, all at once, is $429.

**The $312 gap of K-H:** plant capital with upkeep 211, storage 71, gas 37, power 9, less 15 unspent on sorbent and monitoring. Capital with upkeep must fall 3.5-fold ($296 to $85) and storage 3.8-fold ($96 to $25). Both together still leave about $225, so gas must fall too.

## The outfall slag, restated

With consent given and uptake shown, the [pruned_e20](../pruned_e20/README.md) lines give **(c) $412** for about 16,000 t a year, and $257 with every line at its most likely value and no crusting: (b). The $168 carried before is for idle slag outside Korea; the same note gives Korea $210 ([reconcile_slag](../replication/reconcile_slag/README.md)). So of the step from 168 to 412, 89 was a change of model and 155 is risk and skewed cost ranges. The 30,000 t carried elsewhere is a central case, not the mean.

| Stable outfall ([slag.csv](slag.csv)) | $ per net t | Net t a year |
|---|---:|---:|
| Expected, as above | 412 | 16,000 |
| No crusting | 372 | 18,000 |
| Dissolved share shown to be 65 %, no crusting | 336 | 20,000 |
| All dissolves, no crusting | 203 | 34,000 |
| The same, slag free | 176 (18 %) | 34,000 |
| 10 % / 30 % chance of no uptake left in | 481 / 736 | 14,000 / 9,000 |

What remains in (c) once an outfall runs: dosing, grinding and haulage costs, the station closing, crusting at some sites. The spread of the dissolved share is largely a risk that one measurement removes. Only the last favorable case, all its terms at once, is under $194; it is not a pass. One outfall needs 182,000 t of slag; Korea landfilled 110,000 t in 2024.

**Measure first:** in a side stream of real cooling water, the share of ground slag's alkali that dissolves during the available contact time, with pH and metals. Then show the slag is spare: diverting slag that already has a use is not free.

## Limits

Storage prices rest on a 2023 article that names no study; shipping has no Korean quote; gas, power and capital are [korea_t3](../korea_t3/README.md)'s, partly search summaries; the outage shares are judged. The study behind the $60 and the report behind $158 / $272 were not found.

**Changed after the first result**, by the author: no input or design. Only text labels (the doubling count for M, which had assumed a factory discount that the design does not take, and the slag consent field). Changed by the second session: below.

Run `python3 -I korea_s20.py` from this folder (about 1 minute). Files: `ratios.csv`, `results.csv`, `cost_tree.csv`, `need.csv`, `slag.csv`, `bridge.csv`, `road.csv`, `storage_check.csv`, `inputs.csv`, `ledger.csv`, `sources.csv`.

## Independent check (2 January 2027, second AI session)

The script reproduced the delivered files twice, byte for byte, before the changes and again after them. No verdict changed.

**Confirmed.** C0 and target; K-H and M-H (b) and (c); no "never established" chance sits in (c) for the machines, apart from the part of the plant-cost spread named above; outages, weather, prices, monitoring, closure and site spread are all counted, though their sizes are judged. Full-year output (0.80-0.92) may already hold some outages, so up to $16 may be counted twice. No storage price gives a pass: $506 less the $96 storage line is $410.

**Changed (before -> after).**
- Shipping $95 -> $145 a stored tonne: $95 had no document and lay near the bottom of what the opened chain figure leaves after capture. K-S (b) / (c) 452 / 567 -> 523 / 635; M-S 509 / 679 -> 565 / 733.
- (d): the missing Korean store had sent a mature plant back to first-plant cost for ever; it now ships. K-H 1,010 (104 %) -> 757 (78 %); M-H 1,070 -> 824. K-S 788 -> 840 and M-S 851 -> 896, from the shipping price.
- Slag (b) 168 (17 %) -> 257 (26 %), one model for (b) and (c).

**Favorable points left in, and stated.** The hub price is a projection for after 2050, for a store shared well beyond one 5 Mt complex, on top of 12-14 doublings. At korea_t3's storage price (c) is $607 (63 %).

**Not settled.** Any documented Korean store or shipping tariff; whether $60 includes compression; the judged chances 0.25, 0.5 and 0.1; slag uptake in real cooling water.
