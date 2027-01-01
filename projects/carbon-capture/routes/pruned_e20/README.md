# Was Lake Magadi the only real place left out?

AI desk work, 1 January 2027, checked by a second AI session: nothing measured, nobody contacted, no expert review. Costs are 2025 US dollars per net tonne of CO2, all spending divided by all tonnes, refusals and failures included. Tags: [S] opened source, [D] computed, [A] judged. `python3 -B pruned_e20.py` (about 25 s) rebuilds every CSV except [sources.csv](sources.csv).

## Findings

1. **Two real places have full expected-cost estimates:** Lake Magadi, about $560, and Rosignano, about $605. They cannot be ranked.
2. **The other 27 listed routes with a real place have no full estimate.** Their class A figures run from about $600 upward ([list.csv](list.csv)).
3. **The coarse method came out at 0.17 and 0.25 of the full estimates** at those two places when fed the earlier screening figures. Coarse figures resting on screens can be several times too low. So **none is shown to be cheaper, and probably none is.**
4. **None has a project ready, and none comes near $100.**
5. **Halifax and Kvina have registry-verified removal** but were listed only as prices.

Magadi was not the only omission: 113 of 136 listed rows never had an expected cost. Rows overlap and some are not removal.

## The list

| Source of the row | Rows | Never priced in expectation | Of these, at a real place |
|---|---:|---:|---:|
| [First simulation's pruning table](../expected/prune.csv) | 31 | 22 | 10 |
| [Route table](../INDEX.md) or the notes behind it | 30 | 30 | 16 |
| [Fourth search](../sweep_e20/README.md) | 27 | 23 | 1 |
| [Matrix search](../coverage_e20/README.md) | 43 | 38 | 2 |

Five more rows, already priced by the [first simulation](../expected/README.md), complete the 136.

## Figures without a full estimate

From the notes: cost, yield, size. Study conventions: capital charge, monitoring, registry, cheap early refusals. My judgment: permission, failure, halts and most spreads. "Fuller" means a model with cost lines, never built independently; "coarse" means a note's figure with chances applied. All rows: [coarse.csv](coarse.csv).

| Class A, from ordinary air | Kind | As computed | If as low as the screen-fed calibration | Main driver |
|---|---|---:|---:|---|
| Slag in cooling water, Dangjin | fuller | 604 | 2,400-3,600 | consent; yield in an outfall |
| Oil-shale ash, Narva | fuller | 623 | 2,500-3,700 | is there any field gain |
| Basalt on cropland, Illinois | coarse | 685 | 2,800-4,100 | share that weathers |
| Nickel tailings, Mount Keith (two ways) | coarse | 706 / 728 | 2,800-4,400 | the mine is idle |
| Oil-shale ash, Attarat, Jordan | coarse | 800 | 3,200-4,800 | free lime unknown |
| Soda brine, Lake Natron | coarse | 809 | 3,300-4,900 | protected lake |
| Alkaline groundwater, Oman | coarse | 974 | 3,900-5,900 | water pumped |
| Red mud, Yeongam, Korea | coarse | 1,790 | 7,200-11,000 | own fuel; tiny |

The fourth column is a stress figure from two calibration points, not an estimate: it says what each number would be if it erred as much as a bare screen does. Figures built on complete cost lines would err far less.

- Others in class A are above $1,000. Class B and unproven rows (bush $279, Serapium $316, Sargassum $525, manure $299) are coarse screens; none beats the summary's $85 for class B.
- No row had a draw at or below $20; at most 0.7% of draws in any row are at or below $100.
- Illinois counts 30 years of weathering undiscounted; charging for the delay roughly doubles it.

### Calibration of the coarse method

| Inputs given to it ([coarse.csv](coarse.csv), `cal_` rows) | Magadi (full: 559) | Rosignano (full: 605) |
|---|---:|---:|
| The notes as they stood before the full estimate | 93 (0.17 times) | 150 (0.25 times) |
| The full model's own cost where consent is given | 608 (1.1 times) | 808 (1.3 times) |

The permission and halt arithmetic is roughly sound. The error is in the inputs: missing cost lines, or assumed consent and a large stream. I chose these inputs knowing the answers.

## The flagged rows

A row was flagged if its coarse cost was below $605 (class A) or $85 (class B). [results.csv](results.csv) has every design and set of odds.

| Flagged row | Coarse | Fuller | Across permission odds | How sure |
|---|---:|---:|---:|---|
| Slag in cooling water, Dangjin | 604 | **604** | 561-746 | low |
| Basalt fines in canals, Deccan, India | 443 | **1,240** | 1,220-1,260 | fails clearly |
| Slag turned while ageing, Korean yards | 554 | **1,740** | 1,690-1,820 | fails clearly |

- **Deccan and Korean yards** got lines their notes lacked: own fuel, losses on the way to the sea, desilting, crew, fuller haul and a 30% chance of no uptake (canals); at most 100 ha of yards, with till and site costs (Korea).
- **Same rule elsewhere.** Yeongam's note is load and haul only. Adding fuel, spreading and a crew moves it **$705 -> $1,790** [A].
- **Dangjin** has most lines the screens lacked (overrun, interest, permission, halts, crew, monitoring) but no payment to the station or metals treatment. Documented: the mill processed 1.24 Mt of steelmaking slag in 2024 ([Korea note](../korea/README.md)). Not documented: idle slag, the outfall flow (computed from an unverified 6 GW), any outfall yield or permission. The [slag note](../replication/reconcile_slag/README.md) has $210 if allowed and working. Consent is judged 1% full, 6% conditional (Rosignano 2% and 10%). With a 30% chance of no uptake, as for the canals, instead of 10%, it is $930.
- **Narva** rests on a laboratory gain, and the plants may close by 2035.

## The operating projects

- **Halifax (Planetary):** [625.6 t verified](https://www.planetarytech.com/planetarys-summer-2025-update/) from 2024 operations under a trial permit [S]; uptake is [modeled](https://isometric.com/writing-articles/quantifying-the-worlds-first-oae-credits). A supplier contract for 115,211 t averages $272 [D]; it is not shown that these or any delivered tonnes were under it ([source audit](../evidence/verification_e20/README.md)).
- **Kvina (CarbonRun):** [76.69 net credits from 1,480 t of extra limestone](https://isometric.com/writing-articles/how-the-worlds-first-river-alkalinity-enhancement-credits-were-quantified) in 97 days [S]. The [$458 average](https://frontierclimate.com/portfolio/carbonrun) is a 2025-2029 contract for 55,442 t in **Nova Scotia** [S], not the price of Kvina tonnes.
- **Why our $1,470 and $2,690 are five to six times those averages is not known.** Possible: the contracts assume larger scale (about 11,000 t a year for CarbonRun [D] against our 2,300); prices below cost, carried by grants or investors; or our magnesia price, staff and river yield are wrong. Cheap feed or three times the yield still gives about $700. No source shows which, so no subsidy is claimed.

## Rule

1. **For the summary:** "Two real places have full expected-cost estimates for durable removal from ordinary air, about $560 a tonne (Lake Magadi) and $605 (Rosignano), too uncertain to rank. Other real places have only rougher figures, from about $600 upward, which can be several times too low; none is shown to be cheaper and probably none is. None has a project ready, and none comes near $100."
2. **Index line:** Two full estimates ($560, $605), unranked; 27 other real-place routes only rougher, none shown cheaper, none near $100.
3. **About the operating projects:** "Projects at Halifax and on Norway's Kvina river have had small amounts verified (626 t and 77 t). Their developers have forward contracts averaging about $270 and $460 a tonne (the second for Nova Scotia), which are prices, not costs."
4. A first large [capture machine](../machines_e20/README.md), about $920, has no site. [Qingzhen](../idle_lime_e20/README.md) ($352-707) is left out because its present state is unknown. 86 rows have no expected cost (no named site, no countable tonnes or no removal); some paper floors are low (iron-salt aerosol $18, class B).

## Limits

No permission or failure chance has data behind it. The extra lakes use 40,000 draws, not 200,000.

1 January 2027: [list.csv](list.csv) gives the manure-slurry row (about $299) class A; it should read "unproven", as this README treats it, and is to be corrected through the script at the next edit. One pass over the other rows' classes found no other disagreement with this README.

## Independent check (1 Jan 2027, second AI session)

**Confirmed.** The delivered script reproduced all four CSVs byte for byte. Registry tonnages and contract averages match their pages.

**Changed (before -> after).** Yeongam $705 -> $1,790. Calibration rows and stress ranges added. Rows 131 -> 136; omitted places 29 -> 27 (canals and Sargassum are regions). Dangjin and Narva no longer stand beside Magadi and Rosignano as equals. "Sell at $270 and $460" -> forward-contract averages.

**Could not confirm.** Any yield, consent chance or crew cost; Dangjin capacity; why our models of Halifax and Kvina give five to six times the contract averages (their figures are not to be quoted). The notes behind Illinois, Mount Keith, Attarat, Oman and class B were not re-audited line by line.

1 January 2027: [list.csv](list.csv) gives the manure-slurry row (about $299) class A; it should read "unproven", as this README treats it, and is to be corrected through the script at the next edit. One pass over the other rows' classes found no other disagreement with this README.
