# How cheap could stored fermentation CO2 get?

> **Later findings (1 January 2027):** the cheapest stored fermentation CO2 stays $47 with all costs, and ADM's next tonne might cost about $29 with sunk capital excluded ([cost-cutting note](../biogenic_cut_e20/README.md)); topping up permitted wells costs at least $67 with everything counted ([spare wells note](../spare_e20/README.md)).

**This is plant-captured carbon from ethanol fermentation (a biogenic point source), not capture from ambient air.** These are AI model results, 31 December 2026, with no measurement by us and no expert review. Units are 2025 USD per net tonne, storage class A, no credits or revenue. `python3 -B hub_e20.py` rebuilds every CSV. Tags: [S] read in an opened source, [D] derived, [A] assumed, [U] search excerpt only, [N] sibling note.

## Findings

1. **No examined deployment reaches an expected $20 or $30.** The chance of $20 or less rounds to zero for every design.
2. **Lowest expected cost at a named site: about $47, at Marquis (Illinois).** It is unbuilt, and its permit is stayed by an appeal. With every compatible saving it is **$36**. Neither is supply today.
3. **ADM Decatur did publish its cost.** The two earlier notes were wrong to say that no plant reports running costs. Rebuilt with the missing items, ADM costs **$75**, against the rebuild's $77.
4. **"No documented supply at $50 or less" still holds.** Injecting or shipping plants cost $67-79 for 2.3 Mt a year.
5. **The floor is about $18 for 1 Mt stored a year**, roughly the largest single plants. $20 is therefore not excluded there, but it needs nearly every input at its best end, including storage cheaper than the ancillary note's central figure (with that figure the floor is $23). At Red Trail's size the floor is $36, so $20 and $30 are excluded.

## A. Running costs that could be read

### ADM's final report to the US energy department

[Table 1](https://www.osti.gov/servlets/purl/2315702) [S, an image read by eye]:

- **$73.61 per tonne** is all project spending, $208.3 million, divided by the 2,829,554 t injected from April 2017 to September 2022. It has no capital recovery rate and gives the equipment no life after 2022. Tonnes are injected, not net.
- **$15.24 of it is operation**: compression and pipeline $12.42, management and reporting $0.99, injection and seismic $1.36, monitoring $0.26, training centre $0.18, substation $0.03.
- The report does not state whether dollars are nominal (I treat them as nominal), whether electricity is included, or a power price. Subtracting plausible power leaves a normal upkeep bill, so I give inclusion a 90% chance [A].
- It lists no insurance, property tax, closure fund, assurance or registry fee.
- $19.0 million was donated software and $4.3 million a training centre. I leave both out; keeping them gives $82.

| ADM as built, $ per net tonne ([adm_bridge.csv](adm_bridge.csv)) | | Tag |
|---|---:|---|
| Capital at 7.5% a year, plant-cost index from 2013 | 34.7 | D on S |
| Reported operation, indexed | 19.8 | D on S |
| Older compressor, repairs since 2022, outages | 5.6 | A |
| Today's power price, chance that power was omitted | 2.1 | A |
| Closure, assurance, dismantling | 3.0 | A on S |
| Insurance and property tax | 6.3 | A |
| Land, state fee, incident repairs, registry | 3.5 | A |
| **Expected** (10th-90th: 67-85) | **75** | |

The first two rows alone give $54.5, or $60 with all capital. That is close to the [market review's](../claims_e20/README.md) $52-57, which is a partial cost. About $11 of the $75 pays for a 100 MW substation, far larger than the CO2 plant needs [D].

### Red Trail's filings

- **Electricity.** Cost per gallon of ethanol rose from $0.048 to $0.090 between the [half-year before capture](https://www.sec.gov/Archives/edgar/data/1359687/000135968723000018/rte-20230331.htm) and the [first nine months of fiscal 2023](https://www.sec.gov/Archives/edgar/data/1359687/000135968723000023/rte-20230630.htm) [S]. That adds **$12-18 per tonne captured** [D], or $66-95/MWh at the audited 184 kWh/t. Ordinary price changes are mixed in. The supplier's industrial average was [8.8 cents](https://electricrates.org/north-dakota/electric-utilities/roughrider-electric-cooperativ/) in 2025 [S]. The notes' $65 was low; I use about $78. The 2024 annual report's $0.035 conflicts with that year's quarterly $0.096-0.118.
- **Staff.** 46 employees before, 48-49 after [S]: about three added.
- **Overhead** rose by up to $1.6 million a year, partly for another project [S, D].

No plant reports maintenance or insurance separately. Quest's cost tables (Alberta) refused access, so I have no usable Canadian or Norwegian cross-check.

### Effect on the $75

I scale ADM's non-power upkeep by size to the power 0.6, and well work to the power 0.3 [A]. Changes from the [earlier rebuild](../replication/fermentation/README.md): Red Trail 75 to **79**, Blue Flint 81 to **77**, ADM 77 to **75**, the Nebraska plants on the Trailblazer pipeline 74 to **67-68**, all together 74 to **70**. The read figures confirm the assumed total rather than cutting it.

**Pipeline fee.** None is published for Trailblazer. The nearest is a [Texas CO2 pipeline tariff](https://www.rrc.state.tx.us/media/0d5pi4z5/1-0-0.pdf) of **$12.72 per tonne**, transport only [S]. Adding the ancillary note's $5-12 for storage gives $18-24. I use $14-45, most likely $22 [A]. Without any fee those plants cost $38.

## B. Design options

New-site equipment uses an [engineering cost curve](https://www.osti.gov/servlets/purl/1871212) (Table 7-1) [S]. Four built plants cost 1.4-1.9 times that curve ([built_vs_estimate.csv](built_vs_estimate.csv)) [D], so I multiply by about 1.7. Wells are scaled from ADM's $20 million.

| Option and site | Expected (10th / 90th) | Draws at or below $30 / $50 | Net Mt/y | Status |
|---|---|---|---:|---|
| 1. As built: Red Trail, Blue Flint, ADM | 79, 77, 75 | 0 / 0 | 0.76 | injecting |
| 2. Gas compression at Red Trail's size | 74 (68 / 83) | 0 / 0 | 0.15 | what-if |
| 2. Gas compression: Cardinal, Indiana | 57 (52 / 67) | 0 / 4% | 0.27 | permitted |
| 3. Very large plant: Marquis | **47** (37 / none) | 0 / 63% | 0.72 | permit stayed |
| 4. Shared wells: Cardinal, Greenville (19 km), Portland (30 km) | 58 (52 / 66) | 0 / 5% | 0.53 | proposed here |
| 4. Shared wells: Pekin and Peoria, Illinois (14 km) | 48 (43 / none) | 0 / 59% | 0.61 | no permit found |
| 5. Fill ADM's spare permitted rate | 62 (52 / 79) | 0 / 4% | 0.61 | what-if |
| 6. Power near $50/MWh: Nebraska on Trailblazer | 67 (57 / 78) | 0 / 0.3% | 1.5 | shipping |
| 7. Everything compatible: ADM | 57 (47 / 74) | 0 / 22% | 0.61 | what-if |
| 7. Everything compatible: Marquis | **36** (33 / none) | 0.6% / 85% | 0.72 | what-if |

"None" means no removal, because the permit fails in 15% (Marquis) or 25% (Pekin) of draws. Every option has 0% at $20. Cost by line is in [lines.csv](lines.csv).

- **Liquefaction matters less than thought.** Dropping it saves about $4, not $18. The cost curve shows little capital difference, and small plants still pay for wells.
- **Shared wells help little.** Compressors do not get shared. With each plant storing 0.35 Mt, cost falls from $54 alone to $41 for four and never below about $38 ([hubs.csv](hubs.csv)). In Indiana, part of the neighbours' CO2 is already sold.
- **ADM's spare rate is the cheapest next tonne.** Each added net tonne costs about **$23** because the capital is spent [D on A]. That is not an average cost. Whether 0.2 Mt more fermentation CO2 can be collected there is unconfirmed.
- **Cheap power is real but small.** Nebraska's public utility averaged [4.5 cents](https://electricrates.org/nebraska/electric-utilities/nebraska-public-power-district/) for industry [S]; I did not confirm that it serves these plants. New wind contracts were about $75-79/MWh [U].
- **Wait for the permit before building.** Building first costs $2-13 more per tonne ([permit_choice.csv](permit_choice.csv)). One Earth (Illinois) built first and is [still waiting](https://www.fool.com/earnings/call-transcripts/2026/03/26/rex-rex-q4-2025-earnings-call-transcript) [S].
- **Marquis's permit lasts six years.** I give a 25% chance that it is not extended [A]. If extension were certain, $47 becomes $41.
- **Largest sources** ([RFA](https://ethanolrfa.org/resources/ethanol-biorefinery-locations), million gallons a year) [S]: ADM Cedar Rapids 540 (I found no storage permit nearby), ADM Columbus 413 (pipeline), Marquis 400 and ADM Decatur 375 (both over permitted rock).

## C. Thresholds and floor

Tonnes stored at one site, Mt a year, needed for each expected cost ([thresholds.csv](thresholds.csv)), permit granted:

| Case | $50 | $30 | $20 |
|---|---:|---:|---:|
| Expected inputs | 0.42 | 1.7 | 5.3 |
| Power at $45 | 0.35 | 1.3 | 3.2 |
| That, and equipment at the engineering estimate | 0.28 | 0.96 | 2.3 |
| Poor rock (0.25 Mt per well, 7,200 ft) | 0.49 | 2.0 | 9.3 |
| All inputs at the floor | 0.10 | 0.25 | 0.68 |

Sizes above about 1.5 Mt assume one plant with one compressor train. No ethanol plant is that large.

**Floor at 1 Mt a year: $17.9** = capital 7.3, power 4.8, upkeep 2.2, injection and monitoring 1.7, closure 0.6, insurance 0.5, registry 0.5, land 0.3 [D on A]. It drops below $20 above 0.68 Mt a year. No plant has shown these inputs together.

**Against the $31 in the [expected-cost note](../expected/README.md)** (compress and inject only, 1 Mt): the two are different quantities. $31 is an expected cost per tonne stored at central inputs ($67 power, two thirds of it compression); its best case is $18.3. $17.9 takes every input at its best end at once. Like for like, this study's *expected* inputs give $38 at 1 Mt ([thresholds.csv](thresholds.csv)), with site lines the $31 omits. The floor rests on cheap storage: its storage part is about $4, against the [ancillary note's](../replication/ancillary/README.md) $9 (range $5-12). With that fit swapped in, the floor is $19 at $4.9 per tonne stored, $23 at $8.6 and $26 at $11.5 ([totals.csv](totals.csv)). So "below $20" holds only with storage at the very low end.

**From $75 to the targets:** $50 needs about 0.4 Mt a year on good rock. $30 needs about 1 Mt, $45 power and equipment at the estimate. $20 needs either a source larger than any existing ethanol plant or nearly every input at the floor.

## D. Supply

US fuel ethanol gives about **47 Mt** of fermentation CO2 a year and the world **92 Mt** [D from [RFA](https://ethanolrfa.org/markets-and-statistics/annual-ethanol-production)].

- **Documented (injecting or shipping):** nothing at $50 or $60; 2.0 Mt at $75, of which ADM sits exactly on the line; 2.3 Mt at $100.
- **Permitted, not built:** Cardinal 0.27 Mt at $57; Marquis 0.72 Mt at $47, stayed.
- **Model only, plants over likely storage:** nothing at $30; 2.2 Mt (three sites) at $50; 6.0 at $60; 8.7 at $75. This covers seven states, assumes every permit is granted, and rests on my judgment of where storage lies [A]. Nebraska by pipeline adds 1.3 Mt at $60 and 5 Mt at $75. Iowa, Minnesota and South Dakota are not counted ([supply.csv](supply.csv)).

**Already claimed as cleaner fuel:** 58% of Red Trail's tonnes by audit, or about 80% of carbon value in one quarter [N]. If that held across the fleet, 0.5-1.0 of the 2.3 Mt could count as removal [A].

## E. What to do, by dollars saved per dollar spent

Spending is assumed throughout ([actions.csv](actions.csv)), so read the order loosely.

1. **Industrial power near $45** (utility, plant): $4 a tonne. Waits on a contract.
2. **Compress instead of liquefying** at the next small plant (owner): $4. Waits on nothing.
3. **Lean verification** (registries): $1.4. Waits on rules.
4. **Settle the appeal and extend Marquis's permit** (EPA, Marquis): $6.5. Waits on rules.
5. **Build at the engineering estimate** (builders): $5. Waits on technology and contracts.
6. **Fill ADM's spare rate** (ADM): $13. Waits on rock, CO2 supply and [permit changes](https://www.epa.gov/node/302016) open for comment to 24 January 2027.

The largest lever is choosing sites near 1 Mt a year first: about $13 cheaper than 0.4 Mt.

## Limits

- Insurance, closure, registry and land are assumed everywhere. Upkeep at every plant is scaled from one plant, ADM.
- At a 12.5% capital charge ADM costs $102 and Marquis $61; at 5%, $62 and $40.
- Filing and plant-list figures were read through a page-reading tool, not checked against the raw tables.
- Permit chances are judgment. I found no refusal record; [EPA has issued at least 23 well permits](https://www.everycrsreport.com/files/2026-10-19_R48033_f9e0381b23dcc2e42f25b43b8799a2c4c59855ff.pdf) [S].
- Distances are straight lines between towns. No owner was asked. Sources and refusals: [sources.csv](sources.csv).

## Independent check (1 Jan 2027, second AI session)

**Confirmed.** The script gave byte-identical CSVs on two runs, matching the folder's. I read ADM's Table 1 from the report (page image): the totals, rows and footnotes match. $73.61 is definition, design, construction and 5.5 years of operation, divided by tonnes injected, so capital is included but written off without any yearly rate, in dollars of the years spent. $75 is the figure to use; the [market review's](../claims_e20/README.md) $52-57 is correct arithmetic for a partial cost. Also matched: Marquis (400 million gallons; 9 Mt over six years; appeal filed 7 May 2026, replies closed 27 September, no decision found); the three industrial power prices; Red Trail's nine-month filing ($0.090 against $0.049, 48.3 million gallons, no cause given).

**Added.** The floor-against-storage rows in the script and the paragraph reconciling it with $31. No headline cost changed.

**Weak points.**
- About $11 of ADM's $75 is a 100 MW substation that the report says also balances power for the rest of the site. Charging only part of it to CO2 would lower ADM; no allocation is published.
- Insurance and property tax ($6 at ADM) are assumed.
- Permit odds are judgment. They barely move cost per tonne, because a refused site loses only study costs, but they do move supply.
- The 1.5 Mt on Trailblazer is capacity from plant size, not a reported tonnage (none found in Green Plains' November 2026 call).
- "0.5-1.0 Mt countable" assumes others claim as little as Red Trail. Green Plains sells fuel tax credits that depend on the capture, so the countable part could be near zero.
- Distances are between towns, and the electricity figures are utility averages, not these plants' contracts.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Other notes' ethanol figures.** The corrected [plant note](../biogenic_e20/README.md) gives $69 for ADM and 1.2 Mt a year at $75, because it lets ADM store more and counts three pipeline plants. The [rules study](../rules_e20/README.md) gives 1.67 Mt at $100 because it carries only Red Trail and the Nebraska pipeline group, leaving out Blue Flint and ADM (about 0.62 Mt).
