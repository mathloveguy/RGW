# Korean sites where alkaline material is already handled: is any of them cheap?

> **Later finding (2 January 2027):** Dangjin slag if it works is $257 a net tonne (26 %), not $168 (17 %), which priced idle slag outside Korea without a capital charge; $604 expected stands ([Korea 20 % note](../korea_s20/README.md)).

AI model results from desk work, 2 January 2027; nothing measured; nobody contacted; no expert review; checked by a second AI session. Every case is a **paper case**.

**No case examined is at or below 3 % of a Korean machine's cost ($29 a net tonne of $969), expected or if it works.** Turning material that has no outlet adds very little: the best new case, Samcheok ash, is $886 if it works and $703 expected (91 / 73 %), and on the softest terms tested still $322 and $386 (33 / 40 %). Dangjin slag in cooling water, carried from earlier notes ($168 if it works, $604 expected; 17 / 62 %), is still the best Korean non-machine case if it works, and on expected cost as designed; ash on those softest terms would be lower on expected cost.

2025 US dollars per net tonne of CO2 from air. Only uptake above what happens anyway counts. Design ([design_first.txt](design_first.txt)): 0.2 m lifts held 3 months on a pad at farmland price, turned, sampled beside untouched lifts, then sent where they would have gone. Handling, land, drainage and dust works, measuring, administration, study, trial and a $4 fee are counted. Machine reference: $969 [korea_t3](../korea_t3/README.md).

## The five best

| Rank; site, material | Floor (not a cost) | If it works | Expected | Share of $969 (works / expected) | Net t a year if it works | Distance from a measured operation |
|---|---:|---:|---:|---:|---:|---|
| 1. Dangjin: steel slag in cooling water (carried) | 39 (favorable case) | 168 | 604 | 17 / 62 % | about 30,000; 80,000 only past the likely pH limit | no outfall measurement; idle slag not shown |
| 2. Samcheok: fluidized-bed (CFBC) boiler ash | 17 | 886 | 703 | 91 / 73 % | 4,050 | no outdoor uptake measured on any CFBC ash found |
| 3. Pohang, Gwangyang, Dangjin: unplaced steel slag turned | 24 | 864 | 787 | 89 / 81 % | 4,050 | outdoor ageing measured abroad (unverified); the *extra* from turning never |
| 4. Pohang: reducing-furnace slag fines | 37 | 1,518 | 1,899 | 157 / 196 % | 900 | idle lot not located |
| 5. Incheon: incinerator bottom ash before burial | 65 | 1,735 | 2,251 | 179 / 232 % | 1,080 | tonnage assumed; tests are abroad |

Below these: recycled-concrete fines $2,280 / $2,712; Yeongheung pond ash $3,302 / $4,741; Andong serpentinite fines $27,600 if it works (hardly reacts; asbestos). 

**Why expected can be below "if it works"** ([expected_bridge.csv](expected_bridge.csv)). The two use different uptakes. "If it works" takes the central 0.015; the draws run up to 0.05 and average 0.023, at which the ash would cost $571. Running every draw gives $685. Refusals and failures add cost, and stopping poor cases after a trial removes some, giving $703. So the lower figure is not a better bet: only 14-15 % of draws go on for the two best, and the average is about 600 t a year. It also assumes that one trial year shows the true cost.

**Total for Korea** ([totals.csv](totals.csv)): from turned material, **nothing at or below 10, 20 or 30 %**. The carried outfall slag adds about 30,000 t a year at or below 20 % if it works, and nothing on expected cost. That one outfall needs 182,000 t of slag a year; the 83,000 t case goes past the 8.6 effluent pH limit, if it applies ([reconcile_slag](../replication/reconcile_slag/README.md)). Korea landfilled only 110,000 t of slag in 2024 ([korea_t3](../korea_t3/README.md)).

## Why so dear, and what a larger programme changes

**The small extra uptake comes first:** 15 kg per tonne, so every $1 spent on a tonne of ash becomes $74 a tonne of CO2. Lines if it works, dollars per net tonne ([cost_lines.csv](cost_lines.csv)):

| Line | Samcheok ash | Steel slag | From a document? |
|---|---:|---:|---|
| Handling ($4 and $6 per tonne) | 296 | 444 | no, judged |
| Pad rent ($60 a m2 at 7.5 %, three months) | 379 | 208 | land price from two search summaries near Dangjin; the rest judged |
| Staff, measuring, administration ($0.4 million a year) | 99 | 99 | no, judged |
| Study, trial, equipment | 108 | 108 | no, judged |
| Registry fee | 4 | 4 | study convention |

**Too harsh?** Partly, but not enough to change the answer. Buying farmland for a pad is the dear way; an owner's own disposal ground could be free, and [Kosovo's case](../niche_t3/README.md) assumes $1.50 handling and no rent ($232, with 2.5 times the ash). On those terms ([softer_terms.csv](softer_terms.csv)):

| Terms | Samcheok ash, works / expected | Steel slag |
|---|---:|---:|
| As designed | 886 / 703 (91 / 73 %) | 864 / 787 (89 / 81 %) |
| No rent | 507 / 494 (52 / 51 %) | 655 / 672 (68 / 69 %) |
| One month on the pad, same uptake assumed | 633 / 573 (65 / 59 %) | 725 / 711 (75 / 73 %) |
| No rent and $1.50 handling | 322 / 386 (33 / 40 %) | 322 / 443 (33 / 46 %) |

Tilled tailings at [Mount Keith](../tailings_world_t3/README.md) ($83-127) are cheaper for another reason: nothing is moved. Machines pass over 830 ha where the tailings already lie, and thinner lifts add more.

**Added after the first result, so not ranked and not for the summary** ([variants.csv](variants.csv)): one programme over the national flow.

| Programme | Pad | If it works | Expected | Net t a year if it works |
|---|---|---:|---:|---:|
| All CFBC ash, 2 Mt | rented | $800 (83 %) | $482 (50 %) | 27,000 |
| same | inside owners' sites, no rent | $422 (44 %) | $334 (35 %) | 27,000 |
| Unplaced steel slag, 0.66 Mt | rented | $828 (86 %) | $704 (73 %) | 8,900 |
| same | no rent | $620 (64 %) | $585 (60 %) | 8,900 |

Its 35 % is a post-hoc combination of no rent, national scale and every owner agreeing. The 2 Mt is CFBC ash generated in 2020 (9 plants), **not** ash shown to be unsold; the expected case delivers only about 1,000-4,000 t a year on average. If a trial measured 0.05 t CO2 per t of extra uptake (central value used: 0.015), the CFBC programme with no rent would be $129 (13 %) and 90,000 t. That is a condition, not a finding. Even then it is four times the target.

## What there is, material by material

| Material | Made or handled | Already used or carbonated | Taken as extra |
|---|---|---|---|
| Steel slags | 24.2 Mt in 2025, 97.6 % recycled; one report: 0.66 Mt without an outlet, stockpiled (page partly unreadable) [S] | road base, fill, cement; slag for fill or aggregate must by rule be aged 1-3 months with watering or air ([Korea note](../korea/README.md)), so ordinary ageing is not extra | 0.015 (0.003-0.04) |
| CFBC ash | about 2 Mt (2020) [U]; another estimate 5.5 Mt [S]. Samcheok: operator 0.3 Mt in 2018, residents 0.2, design 0.7 ([2019 press](https://pressian.com/pages/articles/253822)) [S] | a 2016 paper, citing one of 2012, says such ash was all landfilled [S]; today's unsold share not found; high free lime bars ordinary concrete use | 0.015 (0.005-0.05) |
| Pulverised-coal ash | about 8-9 Mt; 1.78 Mt of all combustion residue landfilled in 2024 | most fly ash goes to cement; pond ash is salty | 0.004 (0.001-0.008) |
| Waste concrete | 37.5 Mt, almost all recycled | carbonates in stock and use | 0.008 |
| Bottom ash (incinerators) | tonnage not found | ages in stock | 0.012 |
| Serpentinite (Andong working; Hongseong-area old mines) | tonnage not published in what was found | used as steelworks flux | 0.002 |

**Not priced.** Cement bypass and kiln dust: recycled or washed (one 35,000 t a year plant); no idle heap found in Gangwon or Chungbuk. Carbide lime: no idle deposit ([carbide_sites](../evidence/carbide_sites/README.md)). Paper lime mud: already carbonate. Paper-sludge ash: high in calcium (54 % CaO in one study) and reportedly often landfilled, but no tonnage or free lime: **a gap**. Desulfurisation gypsum: sulfate, no alkali left to carbonate (the Samcheonpo mineralisation unit adds alkali and uses concentrated CO2). Magnesia quarries: none found.

## Measurements the uptake rests on

- Slag, outdoor ageing: 37-82 kg/t over 12 weeks to a year (a review, read only as a search summary).
- Korean reducing slag holds 0.5-1.8 % free lime ([Korea note](../korea/README.md)), about 14 kg/t at most; the 20 kg/t assumed above is therefore favorable.
- Coal fly ash weathered at ambient: 8 kg/t (review table, ash type unclear); Korean ash stirred in the laboratory: 8-20 kg/t.
- CFBC ash: free CaO 1.96-10.78 % in Korean fly ash and 0.07-4.24 % in bottom ash, plants not named [S, abstract], which caps uptake near 85 kg/t from free lime; no outdoor figure. The central 15 kg/t is Estonian oil-shale ash mixed weekly in a laboratory ([niche_t3](../niche_t3/README.md)).

## The one measurement that would settle most

At Samcheok (or any CFBC plant with unsold ash): lay turned and untouched 0.2 m lifts of fresh ash outdoors and measure free lime and carbonate at 0, 1 and 3 months and after a year. Below about 0.03 t per t of extra uptake, drop the case. Second: the same on unplaced steelmaking slag.

## Limits

- Uptake is transferred from other materials; none was measured at a Korean site. Refusal (50-95 %), failure, spreads, prices and tonnages per site are judgment.
- Land at $60 a m2 comes from asking and appraisal prices near Dangjin only (KRW 63,000-102,000), used everywhere.
- The Samcheok tonnage is for 2018, and its free lime was not found.
- No winter, rain or monsoon effect is modeled. Many sources were read only as search summaries (marked in [sources.csv](sources.csv)); the national waste tables need a download and were not read.
- Permanence: calcite that stays dry or buried should last over 1,000 years [assumed]. Coal ash calcium comes from burning coal; a rule may refuse to call it removal.

## Changed after a first result

The national-programme variants and the two higher-uptake conditions were added after seeing the site results. The author changed no input of the site cases. The design text file was saved just after the first run (the author reports that the earlier save failed and that the text was fixed before). That cannot be verified, so **the design does not count as stated in advance.**

Run: `python3 -B korea_sites_t3.py` (imports [niche_t3](../niche_t3/niche_t3.py)). Files: [results.csv](results.csv), [ratios.csv](ratios.csv), [variants.csv](variants.csv), [totals.csv](totals.csv), [sensitivity.csv](sensitivity.csv), [cost_lines.csv](cost_lines.csv), [expected_bridge.csv](expected_bridge.csv), [softer_terms.csv](softer_terms.csv), [inputs.csv](inputs.csv), [ledger.csv](ledger.csv), [sources.csv](sources.csv).

## Independent check (2 January 2027, second AI session)

The script reproduced the delivered files twice before the changes and gives identical files twice after them.

**Confirmed:** no case at or below 3 %, and none of the turned cases within 30 %; Dangjin's 39 / 168 / 604 and 17 / 62 % as in korea_t3; free lime 1.96-10.78 %; expected below "if it works" is arithmetic, not an error.

**Changed (before -> after):**

- Samcheok ash 0.2 -> 0.3 Mt a year, the operator's figure for 2018: $989 / $840 -> $886 / $703, floor $19 -> $17, 2,700 -> 4,050 t a year; rank 3 -> 2.
- Outfall slag "30,000-80,000 t" -> about 30,000 t, with the slag it needs.
- National programme and its 35 %: kept, but marked post hoc and out of the ranking.
- The design file no longer counts as stated in advance.
- Tables added: cost lines, steps from "if it works" to expected, and softer terms.

**Not settled:** extra outdoor uptake on any Korean residue; unsold ash at Samcheok today; handling and pad prices (no quotation); whether the 0.66 Mt of slag is a yearly flow. Cases 4 and below were not reopened.
