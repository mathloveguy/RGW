# The headline figures in 2025 dollars

31 December 2026. **AI desk work: a bookkeeping audit, not new cost evidence.** No measurement or expert review. A second AI session checked and corrected it ([below](#independent-check-31-dec-2026-second-ai-session)). It only moves existing figures to one price year.

Costs are $ per net tonne of CO2. Tags: [S] read in a source opened for this note, [D] computed by [`basis.py`](basis.py), [A] assumed, [N] as a sibling note states it (its source not reopened).

## Findings

1. **The "no" for $5 does not change.** Nothing crosses $5, $10 or $20 [D].
2. **The machine figures were understated.** Documented and central stacks rise by 10-26%, best-on-paper stacks by 7-31% [D].
3. **"About $160, range $80-210" for class A at scale should read about $200, range $90-270** [D]. The central value is $185-204 depending on the index and on undated inputs.
4. **No ordering flips among the four machine stacks** in any of the three cases [D]. Calcium loop and resin central (198 and 211) are too close to rank.
5. **The non-machine rows barely move.** Their notes are already in 2025 dollars or use mostly current prices. Applying the oldest dated input to a whole row would add at most 5% [D, A]. This was not audited line by line.

## Restated figures

"New" escalates each line with a known year from that year, and each line with no stated year from its source's publication year [A]. "Stated only" leaves the undated lines as they were.

| Machine stack | Old: documented / central / best [N] | New [D] | Range, central | Range, best |
|---|---:|---:|---:|---:|
| Hydroxide, calcium loop | 212 / 158 / 118 | **267 / 198 / 150** | 185-204 | 140-155 |
| Solid amine | 865 / 233 / 81 | **1,020 / 279 / 90** | 233-286 | 81-92 |
| Humidity-swing resin | 1,172 / 192 / 37 | **1,290 / 211 / 39** | 192-221 | 37-40 |
| Hydroxide film, waste lime | 672 / 118 / 51 | **831 / 143 / 67** | 118-147 | 51-69 |

Ranges run from leaving undated lines alone to the oldest reading or the machinery index. Documented ranges: 251-275, 950-1,040, 1,172-1,433 and 778-854.

| Frontier and related figures [D] | Old | New |
|---|---:|---:|
| Class A, 1 Mt to 1 Gt: documented / central / best | 212 / 158 / 81 | **267 / 198 / 90** |
| Lowest machine stacks on paper | 37 and 51 | 39 and 67 |
| Capture only, best: stacks a / b / c / d | 88 / 60 / 33 / 42 | 115 / 67 / 35 / 56 |
| Amine best at a 12.5% capital charge | 100 | 115 |
| Published forecast, lowest (Young, 2019 USD [N]) | 100 | 124 |
| Published forecast medians (Sievert, 2022 USD [N]) | 341-374 | 372-408 |
| Average disclosed air-capture price | 516 | 516, not converted |

**Unchanged rows** (values and ceilings in [headline.csv](headline.csv)): waste treated in place, tailings, slag to the sea, soda brine, ocean iron and phosphate, farm microbes, biochar, buried residue, forest regrowth, fermentation CO2, and the frontier's $132 / $34 / $5.1 paper cases and $200 / $55 / $39 class A-and-B cells.

## Which conclusions change

- **$5 answer:** no change. The ancillary floors (gas handling $9.9, registry and monitoring $2.4-5.7) were already in 2025 dollars [N].
- **$50:** resin stays below ($39). Waste lime was already above and moves further ($67). Its capture-only figure also passes $50 ($56).
- **$100:** solid amine still reaches it on paper ($90). At a 12.5% capital charge it no longer does ($115). Calcium-loop capture-only central and best go from $109 / 88 to $143 / 115, so the best crosses $100.
- **$200:** resin central crosses it (211), but only if undated lines are escalated. Calcium-loop central is at the line (198).
- **"Ancillaries free, the four best stacks still cost $33-88"** becomes about $35-115.
- **Forecasts:** they must be escalated too, so class A figures stay below them. The best cell (90) is still below the lowest forecast (124).
- **"$5 is about 30 times below the central cost and 16 times below the best"** becomes about 40 and 18 times.
- **Across families:** waste-lime machine central (118 to 143) now passes the shore-slag documented case (132). No conclusion rests on it.

## Indices

Annual values are in [indices.csv](indices.csv).

| 2016 to 2025 | Factor | Use |
|---|---:|---|
| Chemical Engineering Plant Cost Index (CEPCI) | **1.49** (1.48-1.50) | capital |
| US producer price index, general purpose machinery (WPU114) | 1.57 | upper check |
| US GDP implicit price deflator | **1.31** | operating costs, services; lower check for capital |
| US consumer price index (CPI-U) | 1.34 | check only |

- CEPCI is the usual index for process plants. Its publisher gives 2016-2023 annual values (541.7 to 797.9) [S, [Sept. 2024 page](https://www.chemengonline.com/wp-content/uploads/2024/08/19_CHE_0924_EconInd_p45.pdf)] and says 2025 averaged 1.6% above 2024, "reversing the past two years of decreases" [S, [article](https://www.chemengonline.com/inflationary-pressures-push-2025-cepci-annual-average-higher-than-2024/)].
- **The 2024 annual value could not be opened (members only).** By the publisher's statement it lies below 2023's 797.9. I use 795 in a range of 790-797.9 [A], giving 807.7 (803-811) for 2025 [D]. That range moves no stack by more than 1%. Years before 2016 are chained with WPU114 [A].
- The deflator is from the [BEA NIPA file](https://apps.bea.gov/national/Release/TXT/NipaDataA.txt) [S]; CPI and WPU114 from the [BLS API](https://api.bls.gov/publicAPI/v2/timeseries/data/) [S]. 2025 is complete except that CPI has no October value; CPI is only a cross-check.

## Basis year, line by line

[lines.csv](lines.csv) has 217 rows. Main findings:

- **Already 2025:** compression, transport, storage and registry lines (`ancillary` converts them), `biogenic`, `minerals/deposition` (rounded CPI) and most current fee schedules.
- **Stated old years, not escalated in the machine stacks:** Keith's capital and upkeep (2016 [S]) and the US national laboratory's amine study, NETL (2019 [S]).
- **No stated year:** cassette packing (a price from Keith 2018), other contactor and chamber hardware, the $15/kg amine, most resin prices, filtration, liners, and part of the labor. By value this is about 49% / 18% of the amine central / best stacks, 39% / 9% of resin, 37% / 51% of waste lime and 12% / 12% of the calcium loop [D].
- **Not escalated:** prices the study itself assumed (sink pipes, placement, resin forming, reaction tank) and 2026 market prices (best-case amine).
- **Owner's costs, decommissioning, interest and percentage-of-capital upkeep** follow each stack's own capital factor [A].

The [replication](../replication/machine/README.md) was right that the calcium loop omitted escalation. Its capture-only gap was about $53 central (162 against 109); this audit closes about $34 of it (109 to 143) [D].

## Other basis checks

**Capital charge.** The machine stacks use 7.5% on overnight cost. The `levers` versions add no interest during construction; `roadmap` adds 8.45% of capital for a three-year build [A], and its figures are the ones restated. Not everything is at 7.5%: the storage estimates embed their own finance (NETL 10.77% real return on equity, GCCSI 9.86% recovery factor [N]), the forest work discounts at 5% and Sievert uses 7% [N]. These were not re-derived.

**Electricity and heat prices** differ between notes and were left alone:

| Where | Electricity, $/MWh | Heat or gas, $/GJ |
|---|---|---|
| `levers` | 60 documented; 30 central and best | gas 3.5 documented, 3.0 other; heat 3 |
| `enrich/plant` (resin) | 80 / 60 / 45 | none |
| `ancillary` compression | 60 and 30 | none |
| Forecasts (Sievert, Young) [N] | 39; 90 for some lower bounds | gas 5.6; 3 |

**Net or gross.** The machine totals are per net tonne: line values are divided by net factors of 0.80-0.97, and for waste lime also by an additional share of 0.31 / 0.85 / 0.95 [N]. The other rows are per net tonne as their notes state. The $516 is a price per credit, not a cost, and averages past transactions.

## What could not be determined

- **The dollar year of the undated inputs.** This is the largest basis uncertainty: up to about $46 on a central stack (amine: 233-279) and $16 on a best stack (waste lime: 51-67) [D].
- **Index choice:** about -6% to +3% on the calcium loop (general deflator or machinery index for capital), smaller elsewhere [D].
- **Magnesia looping (54-70) and cropland rock (108)** were not restated. Neither sets a frontier cell. Escalating them would raise them.
- **Not recomputed:** the gap tables, supply-by-price table, ancillary shares, learning figures and roadmap targets. Ancillary shares will fall somewhat.
- **Energy prices** are study assumptions, not dated quotes. I did not test them against 2025 prices.

Run `python3 -B basis.py` in this folder. It reads the `levers`, `enrich/plant` and `roadmap` CSVs and writes [indices.csv](indices.csv), [lines.csv](lines.csv), [headline.csv](headline.csv) and [sources.csv](sources.csv). No other file is changed.

## Independent check (31 Dec 2026, second AI session)

AI check of an AI note; no measurement or expert review. The original script reproduced all four CSVs byte for byte. I reopened the index sources, Keith 2018, NETL 2022, the resin preprint, the liner study and the amine price page.

**Confirmed.** CEPCI 2016-2023, the GDP deflator and WPU114 match their sources. Keith's Table 3 is "in 2016 Dollars"; the loop uses his Table 2 case C (Nth plant, $26/t upkeep). Nothing in the machine stacks was escalated twice: `ancillary` converts once.

**Corrected** (first figures were 268 / 192 / 145, 1,031 / 248 / 85, 1,348 / 218 / 42 and 849 / 138 / 59):

| Input | Was | Now |
|---|---|---|
| CEPCI 2024 | 798.8, a June month that contradicts the publisher's "two years of decreases" | 795 (790-797.9) |
| NETL amine plant | 2018 USD | 2019: "All costs are reported in 2019 dollars". Only its transport and storage table is 2018 |
| Cassette packing, about 75-78% of cassette capital | treated as a 2024 price | Keith's PVC packing at under $250/m3, 2016 basis. The largest change for the calcium loop and waste lime |
| Amine at $15/kg | 2022 | 2019, the Academies range NETL quotes |
| Best-case amine | escalated from 2022 | current: the price page gives Q2 2026 |
| Best-case resin | 2022 | 2024 trade data |
| Lined pad | 2017 | 2014 benchmark |
| Pipes, placement, forming, tank | escalated | study assumptions, left alone |

**Method.** A plant index for capital, a general deflator for the rest and energy at the stated price is a fair reading of "2025 USD", which the conventions do not define further. With the general deflator for capital too, the loop is 251 / 185 / 140. A forecast stated in constant dollars is correctly moved with a general deflator from its price year, not its target year. `ancillary` uses the general deflator for compressor and storage capital; by my estimate the plant index would change a stack by under $1.

**Recomputed** separately from `lines.csv` and the roadmap ledger: all twelve stacks agree within $1.

**Against the blind replication, capture only, central / best:**

| | Replication | Study, old | Study, new |
|---|---:|---:|---:|
| Calcium loop | 162 / 134 | 109 / 88 | 143 / 115 |
| Solid amine | 229 / 51 | 186 / 60 | 227 / 67 |
| Resin | 203 / 23 | 138 / 33 | 148 / 35 |
| Waste lime | 114 / 55 | 86 / 42 | 107 / 56 |

The calcium-loop gap narrows from 53 / 46 to 19 / 19 (12-14%), inside the one-third mark, but does not fully close. The replication escalated by only 1.33 and 1.25; at 1.49 on its capital it would be about 173 / 149 [D], a gap of 30 / 34. The study's figures also hold $9 / 7 of interest during construction that the replication omits, so like for like the gap is wider still. The rest is mainly its fan contactor against an unbuilt wind design. Resin still differs by more than a quarter, and the best cases by a third, for reasons other than price year.

**Undetermined.** The CEPCI 2024 value. The year of the resin price: the preprint labels it "Sinha" but points to a 2015 paper, so 2022 is only a midpoint (central 192-221). The amine $15/kg and the packing price have no year beside them. Non-machine rows were not audited here either.

**Effect on the summary.** The $5 answer stands. These statements need new figures: "about $160, range $80-210", the four machine rows, "$37 and $51", "$33-88", and the calcium loop listed as an open conflict. "Tens of dollars" at best still holds only for resin, waste lime and amine.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Ocean, burial, biochar and ash rows.** Listed here as unchanged, they have since been rebuilt. Iron is $161 central and $16 best on a 100-year count, phosphate $107 and $34 ([ocean rebuild](../replication/ocean/README.md)); buried wood $72-91 and $25-47, field biochar $112 and $22 ([biomass rebuild](../replication/biomass/README.md)); oil-shale ash $370 and $36 ([ash rebuild](../replication/ash/README.md)).
- **Magnesia looping.** The $54-70 listed here is replaced by $681 central and $222 best, all-in ([looping rebuild](../replication/looping/README.md)). It still sets no frontier cell.
- **Cropland rock.** The $108 listed here is replaced by about $127 best and $417 central, with no net removal shown on documented results ([cropland-rock rebuild](../replication/croprock/README.md)). It still sets no frontier cell.
- **Slag and microbes.** Two rows listed here as unchanged have since been rebuilt. Shore slag is about $130 central and $33 favorable, not $34 and $12 ([slag reconciliation](../replication/reconcile_slag/README.md)). Farm microbes have no central cost and about $17 at best, not $62 and $8.3 ([microbe rebuild](../replication/microbial/README.md)).
- **Superseded machine totals.** After this audit the stacks were rebuilt by a second model and reconciled ([calcium loop](../replication/reconcile_machine/README.md); [amine](../replication/reconcile_amine/README.md); [resin and waste-lime film](../replication/reconcile_lowest/README.md)). In 2025 dollars, all-in, documented / central / best: calcium loop 390 / 249 / 184, solid amine 1,020 / 371 / 165, resin 1,518 / 365 / 56, waste-lime film 1,068 / 219 / 77. These replace the restated 267 / 198 / 150, 1,020 / 279 / 90, 1,290 / 211 / 39 and 831 / 143 / 67. The price indices and the restated forecasts ($124, $372-408) stand.
- **Conclusions that change.** Class A at scale is $390 / 249 / 165, and the plain reading is about $250, range $165-390, not about $200, range $90-270 ([frontier](../frontier/README.md)). Solid amine no longer reaches $100. Capture alone at best values is $135-142 for the machines that need no waste, not $35-115. The calcium-loop conflict with the blind rebuild is settled at $191 central and $142 best, capture only.
- **Non-machine rows.** Thin lime is no longer $52 / 7.3 / 5.1 but $79-82 central and $12.7-14.5 favorable, humid ([thin-lime reconciliation](../replication/reconcile_lime/README.md)). Compression and storage are $15-19 and about $9 ([after-capture rebuild](../replication/ancillary/README.md)).
