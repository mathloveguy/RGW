# Fermentation CO2 and the $20 expected-cost target

**This is plant-captured carbon from a biogenic point source (ethanol fermentation), not direct air capture.** Corn took the CO2 from the air; the plant would otherwise vent it. It enters the owner's target only if the owner accepts that.

AI desk study, 31 December 2026. 2025 USD per net tonne. `python3 biogenic_e20.py` rebuilds every figure and CSV. No measurement by us, no expert review. Corrected on 1 January 2027 by a second AI session; old figures are in the last section. Tags: [S] read in an opened source, [D] derived, [A] assumed, [U] search summary or unopened.

## Findings

**No examined case has an expected cost of $20 or less. Supply at $20: zero. No audited all-in cost per tonne was found**, though parts of the running cost have now been read ([later finding](#later-finding-1-jan-2027-running-costs-that-can-be-read)).

| Deployment | Expected $ | 10th / median / 90th | Share of draws at or below $20 / $30 / $50 / $75 | Net t a year |
|---|---|---|---|---|
| 1. Best documented plant: Red Trail | **79** | 70 / 78 / 90 | 0% / 0% / 0% / 33% | 139,000 |
| 2a. On site or <=50 km, injecting with reported capital (Red Trail, Blue Flint, ADM) | **74** | 65 / 74 / 84 | 0% / 0% / 0% / 56% | 840,000 |
| 2b. Same, all seven built or permitted sites | **63** (four sites with modelled capital) | 56 / 63 / 73 | 0% / 0% / 0.2% / 93% | 2.06 million |
| 3. Pipeline: Green Plains' three plants on Trailblazer | **64** (transport and storage fee assumed, no source) | 57 / 64 / 73 | 0% / 0% / 0.3% / 95% | 655,000 |
| Paper case: one new 1 Mt/y well on site | 46 | 36 / 44 / 64 | 0% / 0.5% / 74% / 94% | 706,000 |

200,000 draws. 5% of paper-case draws remove nothing (permit refused [A]).

**Supply by expected cost** (plants with reported capital, [supply.csv](supply.csv)): **zero at $20, $30 and $50.** At $75, 1.2 Mt/y (ADM, and Green Plains only at the assumed fee). At $100, 1.5 Mt/y.

Sites with modelled capital are not supply. The model puts Marquis (0.69 Mt/y) at $47, but it has no published cost, has injected nothing and its permit is under appeal [U]. The CSV lists such sites as paper only.

## What exists

[plants.csv](plants.csv) lists 18 sources or groups, with status and capital; oil-recovery use is listed separately and not counted. Three plants have published injection tonnage, about 5.4 Mt in all [D]:

- **ADM Decatur:** almost 5 Mt since 2011 ([ADM slides](https://www.rite.or.jp/news/events/pdf/1-2_Greenberg.pdf)) [S]. 2017-2021 it injected 2.52 Mt, about half its 1 Mt/y capacity ([EPA Class VI totals](https://www.epa.gov/ghgreporting/supply-underground-injection-and-geologic-sequestration-carbon-dioxide), then only ADM) [D]. Paused September 2024 to August 2025; 2,670-3,940 t migrated above the storage zone [S].
- **Red Trail, North Dakota:** about 180,000 t captured June 2022 to July 2023 ([Payne](https://payneinstitute.mines.edu/largest-ccs-vcm-credit-issuance-to-date/)) and 253,444 t injected August 2023 to January 2025 ([audit](https://carbonmeld.com/docs/red-trail-energy-llc-e3a0d8/7a2c1b17083c044d.pdf)) [S]. About 250,000 t more in 2025-26 [U].
- **Blue Flint, North Dakota:** 29,961 t to end 2023 ([EPA report](https://www.epa.gov/system/files/documents/2024-10/2023_blue_flint_sequester_company_llc_mrv_report.pdf)) [S]; about 200,000 t a year now ([Andersons slides as reported](https://uk.investing.com/news/stock-market-news/andersons-q3-2026-slides-record-profit-915m-acquisition-93CH-4957154)) [S].

Others have started (Green Plains and other Trailblazer shippers, PureField in Kansas [U], Co-op in Saskatchewan [U]) but publish no tonnage. I found no record that any of the three sold its CO2 before; Red Trail's would otherwise be vented [S].

## Cost of the two best-documented plants

Central expected values, $ per net tonne ([costs.csv](costs.csv)).

| Line | Red Trail | Blue Flint | Basis |
|---|---|---|---|
| Capital (compression or liquefaction, flowline, wells) | 24.7 | 31.4 | **reported spending**, charged at 7.5% a year |
| Power | 16.8 | 10.7 | Red Trail 184 kWh/t audited; price $54-109/MWh [D from its filings] and Blue Flint use [A] |
| Labour, maintenance, insurance, tax | 19.2 | 24.4 | [A] 2-6% plus 1-3% of capital |
| Monitoring, post-injection care, financial assurance | 11.0 | 10.1 | [A]; amounts scaled from [PureField's EPA estimates](https://www.epa.gov/system/files/documents/2026-01/pcc-fact-sheet_2025-12_final.pdf) [S] |
| Land and pore space, decommissioning, remediation | 4.8 | 4.7 | [A] |
| Registry, consumables | 2.4 | 2.3 | [A] |
| **Total** | **79** | **84** | |

- **Red Trail capital:** $38.5M capitalised for the project ([10-K, 2022](https://www.sec.gov/Archives/edgar/data/1359687/000135968722000020/rte-20220930.htm)) [S], in line with Payne's $39M including research [S, secondary]; I add $0-8M for site studies paid by public research money [A].
- **Blue Flint capital:** about $60M for the whole project, $34M of it systems and equipment ([operator to legislature](https://ndlegis.gov/sites/default/files/committees/68-2023/25.5134.02000presentation1150.pdf)) [S].
- **Cross-check:** the research center that designed Red Trail estimated liquefaction alone at $35 per tonne captured before construction (2019 dollars, no wells) ([Table 2](https://www.osti.gov/servlets/purl/1960760)) [S]. That is consistent with a full chain of $68 per gross tonne.
- **Green Plains:** about $130M for compression and capture at three plants ([CEO](https://s201.q4cdn.com/120229500/files/doc_events/2025/Nov/19/Stephens_GPRE_FS-Chat-Webcast-Transcript-Final.pdf)) [S], assumed 800,000 t/y [U]. The fee to Tallgrass for transport and storage is not public; neither this note nor the [blind rebuild](../replication/fermentation/README.md) found a source. **Assumed:** $12-35 per tonne here [A]. At fixed fees of $0, $10, $35 and $45 the result is $40, $51, $78 and $89. At $29, the average of the rebuild's assumed $14-45, it is $71.

## Is it removal?

- **Chain emissions:** net factor **0.87** for Red Trail ([audit](https://carbonmeld.com/docs/red-trail-energy-llc-e3a0d8/7a2c1b17083c044d.pdf): 32,180 t emitted per 253,444 t injected) [S]; about **0.93** with gas compression [D on A]; range 0.86-0.95. The boundary starts at the CO2 stream and gives corn emissions to the ethanol.
- **Same tonne, two claims:** of Red Trail's 221,265 net tonnes, 128,653 (58%) were retired against low-carbon fuel sales and 92,612 left for the removal market, August 2023 to January 2025 [S]. In the [fourth quarter of 2025](https://www.fool.com/earnings/call-transcripts/2026/03/05/gevo-gevo-q4-2025-earnings-call-transcript) the owner said about 80% of its "carbon benefits" stayed with ethanol sold into low-carbon fuel markets [S]. The first is an audited tonne count over 18 months; the second is a company statement for one quarter and may not be a share of tonnes. Green Plains, One Earth and Blue Flint claim the US fuel credit 45Z (Blue Flint also the storage credit 45Q); Co-op claims a 51% lower fuel intensity under Canada's rules [U]. A tonne used that way is a cleaner fuel, not also a removal. Counted strictly, Red Trail offers about 58,000 removal tonnes a year at the audited share, or about 28,000 if 80% held all year and applied to tonnes [D on A], not 139,000. Cost per tonne stored is unchanged.
- **Additionality:** holds if the CO2 would be vented and the corn grown for fuel anyway. It fails if storage income keeps a plant open or enlarges it. That is live: Gevo reports a 10-15% output gain and plans roughly double output [U for the plan]; One Earth is expanding alongside capture ([report](https://www.agrinews-pubs.com/business/2025/12/17/ethanol-plant-plans-future-expansion/)) [S]. New corn ethanol emits more per litre (45 g/MJ before land-use change) than its fermentation CO2 returns (35 g/MJ), so expansion tied to capture gives no removal on the added output ([first note](../biogenic/README.md)) [N].

## What would bring the cost toward $20

One change at a time on Red Trail (base $79) and the 1 Mt/y paper case ($46) ([levers.csv](levers.csv)). These are design what-ifs [A], not results.

| Change | Red Trail | 1 Mt case | Shown at a plant? |
|---|---|---|---|
| Five times the size | 51 | 30 | Partly: ADM's 1 Mt plant costs $69 here, mainly because it runs about half full |
| Compress gas, no liquefaction | 63 | n/a (already compresses) | Yes: ADM and Trailblazer shippers compress; ADM publishes capital and operation; Green Plains only capital |
| Standard skids, capital -25% | 68 | 39 | No cost evidence |
| One well shared by three | 70 | n/a | Shared pipeline operating; shared well planned (Sterling and Yuma) [U]; Dakota Spirit to use Blue Flint's formation [U] |
| Power at $35/MWh | 70 | 42 | Price, not a design; not shown at these plants |
| Capital charge 5% | 71 | 41 | Financing, not engineering |
| Monitoring halved; self-insured assurance | 75; 76 | 43; 44 | No |
| All together, still at a 7.5% charge | 24 | 31 | No. 0.5% and 0.6% of draws reach $20 |

Skipping dehydration would corrode carbon-steel lines [A]; no plant was found doing so.

**Judgment [A], no site:** the lowest expected cost this route could plausibly show by 2035 is about **$30-37 per net tonne, at 0.5-1 Mt/y per site** on good rock next to a large plant. Even with every change in the table and 5% money, the results are $21 and $27.

**Next check.** The largest uncertain line on the reported plants is labour, maintenance, insurance and tax ($19-24, assumed); on the pipeline case it is the fee ($24, assumed). The checker opened Red Trail's 2022 and 2024 annual reports and Green Plains' 2025 report and found neither number in the parts read. Gevo's 2025 annual report still refused this machine. ADM's report now gives a reading for one large plant (below).

## Against the first note

| First note | Here | Why |
|---|---|---|
| Red Trail $48 (33-86) | $79 (10th-90th: 70-90) | Added monitoring, post-injection care, assurance, land, decommissioning, remediation (about $16 per net tonne); 139,000 net t achieved instead of 180,000 captured at design; registry, power and upkeep somewhat higher |
| Composite floor $17.5 | paper case $46 | The floor paired an engineering compression estimate at a large site's low storage price and $30 power. Red Trail and Blue Flint spent about $240-320 per yearly tonne, wells included [D] |
| Single-plant design $31 | small plants $77-99 | Design had no monitoring and lower capital than built plants |
| Typical ethanol $65; working range $45-75 | $63-79 by deployment, part assumed | The typical case agrees; the range shifts up |
| Summit $55-75 | not redone | Still unbuilt; rerouted [U] |

## Limits

- Capital is charged at 7.5% of its value each year (study convention). A 7.5% interest rate over 20 years is 9.8% and gives Red Trail $87; a 12.5% charge gives $95.
- Seven of the nine plant models rest partly or wholly on assumed lines or scaled capital. ADM's 2014 dollar year is assumed.
- Power and grid emissions are shared across plants in a draw; other inputs are independent, which narrows the multi-plant spread.
- Incidents: 1-10% per project-year, about one pause in the roughly 18 project-years seen [A on S].
- North Dakota's regulator site did not answer, so state injection records were not read. See [sources.csv](sources.csv).

## Independent check (1 Jan 2027, second AI session)

Done by the author of the [blind rebuild](../replication/fermentation/README.md), whose figures were frozen before this note was opened.

**Confirmed**
- Two runs of the original script gave byte-identical CSVs, equal to the files here.
- Opened again: Blue Flint's $60M and $34M, Green Plains' $130M, ADM's 3.8 Mt and pause, Payne's $39M.
- Red Trail's net tonnage (139,000 a year) matches the rebuild. Green Plains' 800,000 t design rate fits its reported 300 million gallons a year (about 860,000 t at full output) [D].
- No draw reached $20 at any reported plant in either model. Neither found an audited all-in cost.

**Corrected**

| Item | Old | New | Why |
|---|---|---|---|
| Red Trail capital | $39M, $35M or $30M, weighted | $38.5M | The 10-K settles it; the lower figures were unverified |
| Red Trail expected | $74 | $77 | Follows from the capital |
| Red Trail, all changes together: draws at or below $20 | 8% | 0.5% | The 8% came from the unverified $30M |
| Three injecting plants / all seven sites | $80.9 / $66.3 | $81.4 / $66.5 | Same |
| Supply at $50 with modelled sites | 0.69 Mt | zero | One plant with no published cost, no injection and an appealed permit |
| Supply at $75 | 0.79 Mt (1.84 with modelled sites) | 0.66 Mt | Red Trail now sits above $75; modelled sites are paper only |
| Tonnes claimed by fuel markets | 58% | 58% to January 2025; about 80% in Q4 2025 | Later owner statement, different measure |
| Pipeline fee | assumed | labelled assumed in every table; $29 and $45 cases added | No source on either side |
| 2035 judgment | about $30 | $30-37, no site | The rebuild's own case gives $37 |

**Weak points**
- Running costs are assumed at every plant, in both models. The two agree partly because they share the same capital and tonnes.
- The pipeline result moves from $40 to $89 across fees of $0-45.
- I did not open the Red Trail audit behind the 58%, or recheck the Marquis appeal.
- The rebuild's mix of plants differs, so the fleet figures are not like for like.

**Reconciled headline, both models:** best documented plant about **$75** ($75 there, $77 here); fleet about **$74** for 2.4 Mt/y, from the rebuild, with part of its capital and the pipeline fee assumed; **no documented supply at $50 or less**.

## Later finding (1 Jan 2027): running costs that can be read

The sentences above and in the check that no running cost is published were wrong. Old figures in the check section stand as the record of that stage.

- **ADM** ([DOE final report](https://www.osti.gov/servlets/purl/2315702), Table 1 [S]): operation **$15.24** per tonne injected, April 2017 to September 2022. Inclusion of power is not stated.
- **Red Trail** filings imply **$12-18 per tonne captured** for power and about three added staff ([hub study](../hub_e20/README.md)).
- **An error of this note.** The $208M used as ADM's capital includes $43M of that operation, which was then charged again. Capital is $165M.

The script now uses $165M (less up to $23M of donated software and training building), adds the older compressor and later repairs [A], takes ADM's upkeep and monitoring from the report, and raises the North Dakota power price by $9/MWh.

| Expected $ per net t | Before | Now |
|---|---:|---:|
| Red Trail | 77 | 79 |
| Blue Flint | 82 | 84 |
| ADM | 82 | 69 |
| Three injecting plants | 81 | 74 |
| All seven sites | 67 | 63 |
| Supply at $75, Mt a year | 0.66 | 1.2 |

ADM is below the hub study's $75 mainly because this model lets it store more (about 545,000 net t a year against 460,000; it injected about 516,000 gross in 2017-22). **No result at $50 or less changes.** Maintenance, insurance and tax at the other plants are still assumed.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **ADM and supply differ from the hub study.** ADM is $69 and supply at $75 is 1.2 Mt a year here, against $75 (67-85) and 2.0 Mt in the [hub study](../hub_e20/README.md), which is the current figure. The ADM gap is storage rate (545,000 against 461,000 net t): run at the other model's tonnage, each moves past the other. The supply gap is that rate plus the pipeline group (three Green Plains plants, 0.655 Mt, here; five plants including ADM Columbus, 1.5 Mt, there).
