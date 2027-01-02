# What capturing CO2 from ordinary air costs today, situation by situation

1 January 2027: the [3 % summary](../target3/README.md) uses [common_c0.csv](common_c0.csv); where the table at the top of this note differs (for example Iceland, Oman, Alberta), the common file stands.

1 January 2027, Ordos: the summary uses $661 from [china_t3](../china_t3/README.md) (a 500,000 t/y hydroxide plant), not the $788 here (a 50,000 t/y solid-sorbent plant), because the lower of two as-designed figures is the baseline; the building-cost factor, 0.65, is the same in both.

> **Later findings (2 January 2027):** a page other than the paywalled one cited gives Kenyan industrial power as $180-230 per MWh, not $100-200; the Kenyan high case goes from $1,350 to $1,440 and the carried $898 stands ([source audit](../evidence/verification_t3/README.md)).
>
> **Later finding (2 January 2027):** the East Mesa figure ($1,470) is the only source for that place and is a model artefact, far above the other United States rows ($558-872). Under the 20 % target it must not be used as a baseline until it is rebuilt, even though [common_c0.csv](common_c0.csv) marks it usable. No case in the 20 % notes or [their summary](../stable20/README.md) uses it.

AI model results from desk work, 1 January 2027. **Nothing was measured by us, nobody was contacted, no expert has reviewed this.** Baseline only: no new design is proposed here.

**Result.** Built and run as designed, today's plants and projects cost about $360 to $1,900 per net tonne in fourteen situations, so 3% of today's cost is about $11 to $57. Only two complete storage-linked air-capture plants, STRATOS and Orca, and one test site have a published cost and size, and for none of them are energy use and staff published. As actually delivered, Orca and Mammoth cost thousands of dollars a tonne.

2025 US dollars per net tonne, storage 1,000 years or more (class A), capital at 7.5% a year, no credits or revenue. Tags: [S] source opened, [N] sibling note, [D] computed by [`baseline_t3.py`](baseline_t3.py), [A] judged, [U] search excerpt or recalled. Untagged figures are [D].

## The common table

| Situation (named place) | C0 low / middle / high | Basis | C0 to use | **Target** (from low end) |
|---|---|---|---:|---:|
| Dry, cheap gas, wells on site (Ector County, Texas) | 552 / 617 / 686 | STRATOS, built | 617 | **18.5** (16.6) |
| Humid Gulf coast (Shreveport, Calcasieu) | 555 / 623 / 699 | model | 623 | **18.7** (16.6) |
| Cold, humid, geothermal, basalt (Hellisheidi) | 1,200 / 1,370 / 1,580 | Orca, built | 1,160 | **34.9** (29.4) |
| Cold, dry, trucked to a well (Innisfail, Alberta) | 3,200 / 3,910 / 4,880 | Deep Sky Alpha, test site | 1,050 | **31.6** (26.3) |
| Cold, dry, waste heat (Painter, Wyoming) | 849 / 1,010 / 1,220 | model | 1,010 | **30.4** (25.5) |
| Highland, geothermal (Gilgil, Kenya) | 1,130 / 1,350 / 1,620 | model | 1,350 | **40.5** (34) |
| Hot desert, peridotite (Hajar, Oman) | 621 / 698 / 784 | model | 698 | **20.9** (18.6) |
| Geothermal, store 361 miles off (East Mesa, California) | 1,260 / 1,470 / 1,720 | model | 1,470 | **44.1** (37.9) |
| Costly energy, offshore store (Ulsan, Korea) | 859 / 969 / 1,100 | model | 969 | **29.1** (25.8) |
| Cold, dry, Chinese prices (Ordos) | 639 / 788 / 975 | model | 788 | **23.7** (19.2) |
| Seawater electrolysis (Tuas, Singapore) | 1,690 / 1,890 / 2,130 | Equatic-1 budget | 1,890 | **56.8** (50.7) |
| Magnesia in an outfall (Halifax) | 390 / 484 / 578 | operating, rebuilt [N] | 484 | **14.5** (11.7) |
| Basalt, US Midwest (Lithos) | 459 / 575 / 714 | rock and credits documented | 575 | **17.3** (13.8) |
| Basalt, Chhattisgarh (Mati) | 279 / 363 / 470 | quantities from excerpts | 363 | **10.9** (8.37) |

**How to use it.**

- **Middle** is the median of 200,000 draws; low and high are the 10th and 90th percentiles.
- **As designed** means full designed output and no failures: the lower, harder baseline. The study's [first-plant model](../machines_e20/README.md) gives $753 central (70% output) and $916 expected (failures counted); those would ease the target.
- **"C0 to use"** is the documented plant, or the cheapest plant one could order for that place today if that is lower. It matters for Orca and Alpha, which are tiny: 3% of Alpha itself would be $117, an easy target earned only by smallness. Judge designs against the last column.
- "Cheapest to order" is either a STRATOS copy (500,000 t/y, gas kiln) or an Orca-type sorbent plant ([orderable.csv](orderable.csv)).

Climate, energy, storage and scale are in [situations.csv](situations.csv).

## What exists

[plants.csv](plants.csv) has 25 entries, with sellers' prices in a separate column. Those with enough data:

| Plant | Documented | As designed | As delivered so far |
|---|---|---:|---:|
| STRATOS | [$1.8bn](https://www.energyintel.com/000001a1-c75d-dd9b-adff-ef7d920f0000), up to 500,000 t/y [S] | 617 | nothing reported stored |
| Orca | [$10-15m](https://www.bloomberglinea.com/2021/09/12/worlds-largest-carbon-sucking-plant-starts-making-tiny-dent-in-emissions/), [up to 3,000 t net](https://climeworks.com/uploads/documents/20231129_publication_climeworks-releases-carbon-removal-production-waterfall-1701074164.pdf); [158.55 t in three audited months](https://my.puro.earth/website/listing/audit_pdf/100) [S] | 1,370 | 3,900-4,900 |
| Mammoth | "low triple-digit millions"; 12 of 72 units; [675 t in half a year](https://www.cleanthinking.de/climeworks-mammoth-durchsatz-kosten-2026/) [S] | 1,440 if fully built at that cost | 11,000-28,000 |
| Deep Sky Alpha | [34.4m](https://www.eralberta.ca/?p=28413), taken as Canadian dollars; 1,500 t/y first phase [S]; 2.96 t certified [N] | 3,910 | commissioning, not meaningful |
| Heirloom Shreveport | [$475m plan, 17,000 t/y, 81 jobs](https://www.opportunitylouisiana.gov/news/heirloom-carbon-technologies-announces-475-million-investment-to-establish-north-americas-second-direct-air-capture-facility-in-louisiana) [S] | 3,000-3,800 | not built |
| Halifax | 9,005 credits [N] | 484 | 1,300 (2024) |
| Lithos | [15,676 t basalt, 2,362 credits](https://carbonplan.org/blog/lithos-first-issuance) [S] | 575 | 575, or 1,350 if the disputed rate is three times too high |

- **Ordos, 50,000 t/y:** a [digest citing China's environment ministry](https://www.ice.it/it/sites/default/files/inline-files/ENERGY%20%26%20ENVIRONMENT.docx_6.pdf) says it has begun operating [S]; another report a month later says it is still being built [N]. No cost or tonnes found.
- **Equatic-1:** $1,890 assumes clean power. On Singapore's present grid (0.402 kg/kWh [U]) almost nothing net is removed and the cost is about $26,000. No start-up report was found.

## Where the money goes

Mean $ per net tonne, and what 3% leaves ([trees.csv](trees.csv)):

| Line | STRATOS | at 3% | Orca | at 3% | Halifax | at 3% |
|---|---:|---:|---:|---:|---:|---:|
| Capital | 368 | 11 | 438 | 13 | 10 | 0.3 |
| Upkeep, tax, insurance | 132 | 4.0 | 157 | 4.7 | 16 | 0.5 |
| Labour and overhead | 38 | 1.2 | 396 | 12 | 59 | 1.8 |
| Energy | 26 | 0.8 | 67 | 2.0 | none | - |
| Sorbent, chemicals, magnesia, water | 22 | 0.7 | 281 | 8.4 | 347 | 10 |
| Transport, storage, monitoring | 31 | 0.9 | 41 | 1.2 | 52 | 1.6 |
| **Total** | **617** | **18.5** | **1,380** | **41.4** | **484** | **14.5** |

- **STRATOS:** capital and upkeep are 81%. The kiln loop alone ($195) is ten times the whole target. With capital, upkeep and labour all free, energy, chemicals, water, storage and monitoring still cost about $79, over four times the target.
- **Orca:** staff (judged) and sorbent together outweigh capital.
- **Halifax:** magnesia alone is 24 times the target.

## What a situation changes

- **Weather is small for sorbent plants.** One design moved between three US sites gave [138,000, 149,000 and 156,000 net tonnes](https://netl.doe.gov/sites/default/files/netl-file/23CM_CDR31_Dietsch.pdf) in hot dry, hot humid and cold dry air [S, developer estimate], a 13% spread.
- **It is large for solvent plants.** [One modeled plant](https://frontiersin.org/articles/10.3389/fclim.2024.1394728/full) ranged from 0.28 Mt a year at a cold Wyoming-latitude site to 1.07 in Florida [S], so cold raises a STRATOS copy to about $1,000.
- **Distance to storage is large.** The same study puts 361 miles at $126-275 a tonne [S].
- **Scale and building cost matter most;** energy price matters little today.

## What is uncertain

From [uncertainty.csv](uncertainty.csv); targets in brackets:

- **Built cost.** STRATOS $564-671 (16.9-20.1); whether $1.8bn includes wells adds $14.
- **Charge on capital.** At 5% or 12.5% a year STRATOS is $497 or $855 (14.9 or 25.7).
- **Designed or real output.** At half output STRATOS is $1,060 (31.9).
- **Orca's staff.** With none it is $977 (29.3); sorbent moves it between $1,240 and $1,600.
- **Basalt uptake.** A third of the certified rate gives $1,350 (40.6).
- **Halifax** was $1,000 in the study's first model (30).
- **Seven situations are models**, with no plant cost at the place.

A design that passes only on the middle figure has not clearly passed.

## Against the other notes' local baselines

[reconcile.csv](reconcile.csv) compares interim figures from five parallel notes. Ector County and Halifax agree; Wyoming lies within our range. Ours are higher for Orca (1,370 against 919: staff and dearer sorbent), Kenya, Oman, Alberta and Tuas, and lower for the Gulf coast (623 against 753: full output). Where they differ, use the lower (next section).

## Which current cost the summary should use

[common_c0.csv](common_c0.csv) has every situation in the parallel notes, with the note whose value was kept. Rule: as designed only; where two such values exist, the lower. Machines:

| Place | C0 | 3 % | From |
|---|---:|---:|---|
| Ector County, Texas | 617 | 18.5 | this note |
| Louisiana | 623 | 18.7 | this note |
| Iceland | 919 | 27.6 | geo_basalt_t3 |
| Alberta; southwest Wyoming | 873; 872 | 26.2; 26.2 | cold_wind_t3 |
| Kenya | 898 | 26.9 | geo_basalt_t3 |
| Oman; Arabian Gulf | 573; 549 | 17.2; 16.5 | desert_t3 |
| Atacama; Australia | 648; 607 | 19.4; 18.2 | desert_t3 |
| Patagonia; Norway; Quebec | 689; 799; 1,010 | 20.7; 24.0; 30.3 | cold_wind_t3 |
| Germany; Cheyenne | 659; 558 | 19.8; 16.7 | airstream_t3 |
| East Mesa; Korea; Ordos | 1,470; 969; 788 | 44.1; 29.1; 23.7 | this note |

So machines run **$549-1,470, targets $16.5-44.1**. Other routes: Chhattisgarh 363, Brazil 420, Mount Keith tailings 415, Midwest 575, Halifax 484, Singapore 1,590 (targets $10.9-47.7).

- **The study's first plant is about $550-650 as designed at most sites. $916 is its expected cost, failures counted.** It is not a current cost under this rule, so [limits_t3](../limits_t3/README.md)'s Louisiana, Oman and Chile percentages, taken against 916, are too kind. Against 623, 573 and 689 its mature figures are 13, 14 and 12 % [D].
- **Rock and seawater routes belong in the same table, marked by route class, never pooled with machines.** A machine design is judged against the machine figure at its place. Rock C0s rest on credited or modeled uptake, not measured capture. Two mineral_t3 values are paper designs and one England value is a developer's estimate: context only.

## Limits

Operators' own statements, mostly unaudited. Basalt unit prices, staff numbers and most local energy prices are judged ([inputs.csv](inputs.csv)). Several facts come only from search excerpts ([sources.csv](sources.csv)). Smaller projects may be missing. The interim files were seen before the first run; no input was set to match them.

**Changed after the first result:** no input. Added: the "C0 to use" columns and the no-staff test; fewer draws in the what-if rows.

`python3 -B baseline_t3.py` takes about 40 seconds. [ledger.csv](ledger.csv) holds the house rows.

## Independent check (1 January 2027, second AI session)

**Confirmed.** The author's CSVs reproduced byte for byte. Reopened: Orca's $10-15m with site and storage; the audited 241.64 captured and 158.55 t removed, December 2023 to February 2024; Climeworks' 4,000 nameplate and 3,000 net; STRATOS $1.8bn and 500,000 t/y; Deep Sky's 34,400,000 (currency not stated) and 1,500 t/y; Mammoth's 675 t; Heirloom's $475m, 17,000 t/y and 81 jobs. By hand: charge 8.34 % a year, plus 3 % upkeep; STRATOS about $611 (617) and Orca about $1,370.

**What "documented" covers.** Capital and size only. Gas, power, staff and sorbent use are assumed. Orca's labor and sorbent, about half its $1,370, rest on judgment; with no staff it is $977.

**"Cheapest orderable there" is not what the conventions ask.** Part 3 takes the built plant: Orca 1,370, Alpha 3,910. Substituting a larger model lowers the target (safe against a false pass) and was applied only to Orca and Alpha, not to Singapore or the non-machine projects. The common table keeps lower values for those two places on the like-for-like rule (part 5) and shows the built figures beside them.

**As delivered.** These are estimates [D on A], not measured costs. Orca's annualizes one winter quarter. Mammoth's charges all the announced capital to 12 of 72 units; with a sixth of $100m it would still be several thousand dollars [D]. STRATOS has nothing reported stored.

**Changed.** Added common_c0.csv and the section above. No input or author figure changed. Sibling values were read once and are typed into the script; most of those notes are not yet checked.
