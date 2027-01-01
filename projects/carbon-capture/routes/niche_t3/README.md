# Alkaline material somebody already handles: is there a small case at 3 %?

> **Later findings (2 January 2027):** the $83 if it works and $132 expected for tilled tailings at Mount Keith stand with a caution, since the gain per turn is unmeasured at any mine: a stricter reading of outdoor cell tests gives $101-120 (24-29 % of $415; 17-20 % of a machine at $607) if it works and $162-194 (39-47 %; 27-32 %) expected ([aeration note](../aerate_t3/README.md)).
>
> **How to carry it from now on (2 January 2027; replaces the dollar ranges in the line above):** Tilled tailings at Mount Keith are carried as **$83-127 a net tonne if it works (20-31 % of the modeled present practice, $415; 14-21 % of a machine there, $607) and $132-229 expected (32-55 %; 22-38 %), for 16,000-25,000 t a year if it works and 6,000-11,000 on average**, a range and not one pair because the gain per turn is unmeasured at any mine, sources disagree on whether a quarter or about half of the brucite already reacts untouched, and the mine is idle, so it delivers none of this until it lays tailings again. ([both readings](../tailings_world_t3/mount_keith_range.csv))
>
> **Later finding (2 January 2027):** Dangjin slag if it works is $257 a net tonne (26 %), not $168 (17 %), which priced idle slag outside Korea without a capital charge; $604 expected stands ([Korea 20 % note](../korea_s20/README.md)).

AI model results from desk work; nothing measured; nobody contacted; no expert review; checked by a second AI session. Every case is a paper case.

**Result.** No case examined is at or below 3 % of a machine's cost in the same kind of place, expected or if it works. The lowest found remains turned nickel tailings at Mount Keith, Australia, carried from an earlier note: $83 if it works (14 %), $132 expected (22 %). The one new case, lignite ash in Kosovo turned before burial, first came out at $50 and $109; the check moved it to **$232 if it works (35 %) and $252 expected (38 %)**, floor $15 (2.3 %). Its uptake has never been measured and nobody has asked the owner. Some floors are below 3 % (Kosovo, Qingzhen, basalt fines); floors are not costs.

## The five best real places

2025 US dollars per net tonne of CO2, ordered by expected percentage. Expected counts refusals and failures. "Floor" takes every input at its best end and is not a cost. Only the Kosovo row is new; the others are carried from earlier notes and not recomputed.

| Rank; place, material | Floor | If it works | Expected | % of machine there (works / expected) | Net t a year if it works | How far from a measured operation |
|---|---:|---:|---:|---:|---:|---|
| 1. Mount Keith, Australia: nickel tailings ([mineral_t3](../mineral_t3/README.md)) | 25 | 83 | 132 | 14 / 22 (13 / 20 if the machine's CO2 is piped to the coast) | about 25,400 (47,300 in the floor case) | mine idle; gain unmeasured at mine scale |
| 2. São Paulo, Brazil: basalt quarry fines ([mineral_t3](../mineral_t3/README.md)) | 18 | 150 | 218 | 24 / 35 | not given | idle fines not located; verified tonnes exist for crop rock, not for this design |
| 3. Obiliq, Kosovo: lignite ash | 15 | 232 | 252 | 35 / 38 (26 / 28 against a modeled Kosovo machine) | 10,500 | no uptake measured on this ash; no trial; owner not asked |
| 4. Qingzhen, China: idle lime heap ([idle_lime_e20](../idle_lime_e20/README.md)) | 17 | 129 | 352 (707 on its checker's odds) | 20 / 53 | about 1,200 expected | present state of the heap unknown |
| 5. Dangjin, Korea: steel slag in cooling water ([pruned_e20](../pruned_e20/README.md)) | 39 (favorable case) | 168 | 604 | 17 / 62 | 30,000-80,000 | no outfall measurement; idle slag not documented |

The order rests on rough figures. Earlier coarse screens in this study came out [four to six times too low](../pruned_e20/README.md) when rebuilt in full; rank 3 is such a screen. By the if-it-works percentage alone the order is Mount Keith, Dangjin, Qingzhen, Brazil, Kosovo.

## Priced here

Design: uptake above present practice only; cost of turning, measuring, administration, a $4 registry fee, study, a trial and equipment; land is inside the existing site; inputs in [inputs.csv](inputs.csv).

| Case | Floor | Works | Expected | Uptake assumed / needed for 3 % (t CO2 per t material) |
|---|---:|---:|---:|---:|
| Kosovo ash | 15 | 232 | 252 | 0.015 / 0.22 |
| Mae Moh, Thailand: unsold lignite ash | 25 | 275 | 452 | 0.012 / 0.25 |
| Raglan, Quebec: filtered nickel tailings turned | 46 | 505 | 832 | 0.003 / 0.06 |
| Ladle furnace slag, **no named site** | 15 | 188 | 339 | 0.10 / 1.3 (beyond chemistry) |

**Kosovo, the ash.** A 2006-era World Bank [assessment](https://documents1.worldbank.org/curated/en/457771468266379074/pdf/E13950v20REVIS1CLRP0EIA1Draft0Final.pdf) gives about 7 Mt of coal a year and 16 % ash, so about 1.1 Mt of ash then [D]. It describes Kosovo B ash pumped as slurry into clay cells in the Mirash mine, where it sets like cement [S]. Kosovo A moved from open dry dumping to a [wet system](https://www.worldbank.org/en/country/kosovo/brief/energycleanupkosovo) because of dust [S]. The case uses 0.75 Mt a year [A]: about 540 MW kept as baseload under the [2023 strategy](https://balkangreenenergynews.com/kosovo-outlines-energy-transition-until-2031-in-strategic-document), less the 117,000 t sold to cement in 2025 ([paper](https://wseas.com/journals/ead/2026/b985115-046(2026).pdf) [S]).

**Kosovo, the uptake.**

- The ash holds 32.9 % CaO but also 11.4 % SO3 [S], which can tie up 8 points of that CaO as sulphate [D]. Free lime of 6.5 % is from a search summary only [U]; all of it would hold 0.05 t per t. That is now the floor, not the working case.
- The working case is 0.015: the extra measured when **Estonian** ash, often richer in free lime, was mixed weekly in a laboratory ([ash rebuild](../replication/ash/README.md)). No such measurement on Kosovo, Greek, Turkish or German ash was found.
- Only the extra counts. Estonian ash takes up 6.5-10 kg per t in its transport water and about 43 over decades in the dump. Kosovo's own baseline is unmeasured; if its ash also reaches that in time, turning only brings uptake forward.
- At 0.05 and $1.50 a tonne of handling the cost is $72 (11 %); at 0.015 and $5 it is $483 ([grid](sensitivity.csv)). No cell reaches 3 %.

**Kosovo, what else stands in the way.**

- **Ash already sold to cement must be left alone.** It replaces clinker, which the cement paper puts at 0.8-0.9 t CO2 per t: some fifty times the 0.015 gained by turning.
- Lifts of 10 cm held a month cover about 63 ha at any time in a year-round season, more with winter; the whole old Kosovo A dump is about 140 ha and is being capped. Dust returns, chromium and molybdenum may leach. Refusal is judged 70 %.
- Supply may shrink: the strategy puts unit A3 in reserve after 2028 and ends coal by 2050. No closing date for Kosovo B was found; a 5-15 year life is assumed.
- Permanence: calcite in the buried cell should last over 1,000 years [A]; magnesium forms were not counted separately.
- The calcium comes from burning lignite that emits far more CO2 than the ash takes back. A buyer or rule may refuse to call this removal.

**Kosovo, the comparison.** A machine modeled for Kosovo with the baseline note's method comes to **$887 (753-1,058)**, with all local prices judged and no storage site known ([kosovo_c0.csv](kosovo_c0.csv)). Germany's $659 is kept as the stricter reference. Against $659-887 the ash is at 26-35 % if it works and 28-38 % expected ([all references](against_other_c0.csv)).

**Why ash looks cheaper than lime beds ($303 if they work).** Lime beds reuse lime in a loop and pay for a kiln, compression and a well; waste ash is handled once. Its proper comparison is the Estonian ash at $370 central and $623 expected, and Kosovo's $232 sits below that only because 0.75 Mt a year spreads the fixed costs.

**Measure first:** free lime and carbonate in fresh ash and in cores from one turned Mirash lift beside an untouched one, for a month and again after a year. Below about 0.03 t per t of lasting extra uptake the case is not worth pursuing.

## The other materials asked for

| Material | Why it gives no case here |
|---|---|
| Steel and stainless slag yards | Korean yards $1,740 expected ([pruned_e20](../pruned_e20/README.md)); ageing and aggregate use already take up CO2; no stainless site priced. White (ladle) slag is said to be mostly landfilled in Europe [U], but no named works was found |
| Cement and lime kiln dust heaps | no named idle heap with tonnage and free lime was found in this search or [idle_lime_e20](../idle_lime_e20/README.md) |
| Concrete recycling fines | they carbonate in the pile and in use anyway, and crushed concrete is sold [U]; [held longer in stock](../redteam2/industrial/README.md): $3,900 central |
| Red mud | Yeongam $1,790 expected; [farmed residue](../redteam2/industrial/README.md) $310 central, no documented additional tonnes |
| Magnesia works | Jelšava kiln dust is documented, no stock tonnage found: not priced |
| Soda ash works | Porbandar $2,480 typical ([soda_works_e20](../soda_works_e20/README.md)), sea route |
| Carbide lime | no verified idle deposit ([carbide_sites](../evidence/carbide_sites/README.md)); used as cement feed, which avoids CO2, so not free |
| Paper lime mud, green liquor dregs | mainly calcium carbonate already [U]: little left to take up |
| Softening sludge | mainly carbonate; Des Moines' is sold as a liming material [U] |
| Desalination reject with lime | lime made from limestone releases as much CO2 as the precipitated magnesium can take back, before fuel [D]: no net removal |
| Dry-stacked ultramafic tailings | Raglan above. Its test-cell uptake (about 1.4 kg per t a year [U], site not confirmed) would happen anyway |
| Basalt fines already given to farms | that uptake already happens; only proof would be new, and it is not a removal by a project |

## Limits

Refusal, failure, price and uptake spreads are judgment. Mae Moh and Raglan tonnages and the Raglan gain rest partly on search summaries. C0 for Thailand is a model for other humid places; Raglan uses a southern Quebec model. Desk search of about an hour; absence of a site here is not absence in the world.

## Changed after a first result

One comparison basis: the Brazil row's machine cost, from $566 (38.5 % expected) to $623, the figure its own note uses (35 %). No input or design of the priced cases was changed before the check; the check then changed the Kosovo inputs as listed below.

Reproduce: `python3 -B niche_t3.py`. Files: [results.csv](results.csv), [ratios.csv](ratios.csv), [ledger.csv](ledger.csv), [sensitivity.csv](sensitivity.csv), [kosovo_c0.csv](kosovo_c0.csv), [against_other_c0.csv](against_other_c0.csv), [sources.csv](sources.csv), [design_first.txt](design_first.txt).

## Independent check (1 January 2027, second AI session)

The script reproduced the delivered files twice before the changes and twice after. The World Bank assessment and the 2026 cement paper were reopened and read as text.

**Confirmed:** 7 Mt of coal and 16 % ash, slurry cells that set like cement, 32.9 % CaO; no case at or below 3 %; the carried dollar figures for Mount Keith and Estonian ash.

**Changed (before -> after):**

- Kosovo if it works $50 -> $232, expected $109 -> $252, floor $5 -> $15; 51,000 -> 10,500 net t a year. Extra uptake 0.05 -> 0.015 (the largest cause; spread 0.01-0.08 -> 0.005-0.05); floor uptake 0.12 -> 0.05, as more was seen only under CO2 pressure; ash 1.1 -> 0.75 Mt a year; yearly fixed cost $0.4M -> $0.75M for about 750 ha-lifts of paired sampling.
- Registry fee $4 (floor $1) added to all four priced cases, as in mineral_t3.
- Rank: Kosovo 1 -> 3.
- Mount Keith tonnage "47,000" -> 25,400 if it works; 47,300 belongs to the floor. The dollars agree with the parallel red-team note. That note's 13 / 20 % uses a machine at about $662, because the shared $607 uses Moomba's storage chain, while Mount Keith would need about 600 km of pipe.
- Qingzhen's reference $788 -> $661, the checked Ordos figure: 16 / 45 -> 20 / 53 %. Neither is a figure for Guizhou.
- A Kosovo machine figure and the uptake-handling grid added.

**Not settled:** Kosovo's free lime, today's ash tonnage, its untouched uptake and Kosovo B's closing date; handling at $1.50 a tonne is judgment. The expected figure assumes that a one-year trial shows the true cost and that the operator then stops in bad cases; only 13 % of draws go on to operate. Mae Moh, Raglan and slag inputs were not reopened.
