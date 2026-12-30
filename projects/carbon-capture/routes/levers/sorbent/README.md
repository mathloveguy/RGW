# Sorbent cost: what each class consumes per tonne of CO2

31 December 2026. AI reading of published sources plus arithmetic. No measurement, quote or expert review.

## Answer

- **The cheapest documented sorbent line is aqueous hydroxide: about $1.2-1.5 per gross tonne** [D], if loss is only the measured drift plus Keith's calcium purge. Published totals for KOH use run from [0.4 to 38 kg per tonne](https://arxiv.org/pdf/2411.09520), or $0.6-33 [D].
- **A cheap sorbent line is not a cheap process. At ordinary energy prices, regeneration alone costs more than $5 for every cheap alkali examined** (table below). In [Keith 2018](https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf) kiln gas is $18 and regeneration capital about $30 per tonne [D], within totals of $94-232.
- **No solid cyclic sorbent has a published life near what $5 needs.** Estimates of early amine use, 3-7.5 kg per tonne, cost $14-36 at a material-price floor and $45-112 at $15/kg [D].
- **Minerals pass only if losses are low and preparation is nearly free.** At assumed losses of 5-10 % per loop, magnesia makeup is $1.1-2.1 at the $10/t mining cost but $5.3-10.6 at the $50/t ground cost its own study uses [D].
- **The measurement that matters most:** kg of sorbent consumed per tonne of CO2, outdoors, to replacement. A $15/kg amine needs under 0.33 kg/t for $5 before interest, about 57,000 cycles at 1.2 mol/kg [D]. A field unit has run about 12,000 cycles per contactor, but no retained capacity was published.

Tags: [S] read in an opened source, [D] derived in [sorbent.py](sorbent.py), [A] assumed, [U] snippet or unopened. Files: [table](sorbents.csv), [commodity floor](commodities.csv), [ledger](ledger.csv), [sources](sources.csv).

## The rule

For $X per tonne a plant may consume at most X ÷ price kilograms of material per tonne of CO2. Interest on the inventory comes on top.

| Material | $/t | kg per t CO2 for $5 | for $1 |
|---|---:|---:|---:|
| Crushed stone, mostly limestone ([USGS](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-stone-crushed.pdf)) | 18.5 | 270 | 54 |
| Natural zeolite, low end ([USGS](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-zeolites.pdf)) | 50 | 100 | 20 |
| Soda ash ([USGS](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-soda-ash.pdf)) | 150 | 33 | 6.7 |
| Quicklime ([USGS](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-lime.pdf)) | 260 | 19 | 3.8 |
| Caustic soda, US ([Intratec](https://www.intratec.us/solutions/primary-commodity-prices/commodity/caustic-soda-prices)) | 463 | 11 | 2.2 |
| Caustic potash ([EMR](https://www.expertmarketresearch.com/price-forecast/caustic-potash-price-trends)) | 870 | 5.7 | 1.1 |
| Silica gel ([EMR](https://www.expertmarketresearch.com/price-forecast/silica-gel-price-trends)) | 874 | 5.7 | 1.1 |
| Potassium carbonate ([EMR](https://www.expertmarketresearch.com/price-forecast/potassium-carbonate-price-trends)) | 1,098 | 4.6 | 0.91 |
| Zeolite 13X ([market report sample](https://pdf.marketpublishers.com/globalinfo/global-13x-molecular-sieve-4-air-separation-gir.pdf)) | 2,430 | 2.1 | 0.41 |
| Activated carbon, US ([Intratec](https://www.intratec.us/solutions/primary-commodity-prices/commodity/activated-carbon-prices)) | 3,150 | 1.6 | 0.32 |
| Polyethylenimine ([EMR](https://www.expertmarketresearch.com/price-forecast/polyethyleneimine-price-trends)) | 8,660 | 0.58 | 0.12 |

Trade-research prices [S] are indicative, not quotes.

## What the cheap sorbent costs elsewhere

Regeneration only. Contactor, fans, compression, labor and storage are extra. Gas at $3.5/GJ, electricity at $30/MWh, capital at 7.5 %/y and 90 % use.

| Sorbent | Its own line, $/t | Regeneration, $/t |
|---|---:|---|
| KOH with calcium loop, gas kiln | 1.2-1.5 | 18 gas (5.25 GJ/t) + 30 capital, of which kiln and slaker 8. Nth plant, 2016 dollars [D from Keith Tables 2-3] |
| KOH with bipolar membranes | 0.9 drift only | 30-55 power (3.65-6.60 GJ/t, [lab measurement](https://edepot.wur.nl/702989)) + about 30 membranes [D/A] |
| Lime, electric kiln | 2.5 | 41-52 power (4.9-6.2 GJ/t, [model](https://vbn.aau.dk/ws/files/814641115/1-s2.0-S2212982025002392-main.pdf)) |
| Magnesia, gas kiln | 1.1-10.6 | 21-28 gas (5.9-8.0 GJ/t); whole process $46-159 per net tonne ([McQueen](https://www.nature.com/articles/s41467-020-16510-3)) |
| Zeolite 13X, -20 C | 1.9 if 5 years | about 9 heat (2.7 GJ/t, heating to 200 C) + drying up to 1.3 t water per t [D/A] |

The 3.65 GJ/t membrane result released under 60 % of the CO2. Even a perfect kiln needs 4.0 GJ/t for CaCO3 or 2.7 for MgCO3: $14 and $9 at that gas price [D]. To fit $5 with nothing else, heat must cost under $1.2/GJ or $1.9/GJ.

## By class

Cycle counts are how long a test ran, not how long the material lasts. **Every cost here excludes regeneration.**

| Class | Price, $/kg | Working capacity, mol/kg | Cycle | Demonstrated | What ends life | Sorbent $/t |
|---|---|---|---|---|---|---|
| Aqueous KOH/Ca | 0.87 KOH | liquid | continuous | pilot drift and pellet data | drift, calcium purge | **1.2-1.5** [D] |
| CaO looping | 18.5/t stone | not documented here | 1-3 days in lab | 9 lab loops, no fade; no field data | dust, sintering | 2.5 at an assumed 5 % loss [A] |
| MgO looping | $10/t mined, $50/t ground | 0.9 of stoichiometry, assumed | 1 year per loop | model only | 5-10 % loss, sintering | 1.1-10.6 [D] |
| Supported amine | 15-100 estimates; 4.8 material floor | 1.2 | 16 min to hours | 180-500 lab cycles with fade data; about 12,000 field, fade unpublished | oxidation, urea, leaching | 14-375 at 3-7.5 kg/t [D] |
| Amine MOF | about 13+ (TEA) | about 2.0 | hours | 10 cycles; 750 for a related MOF at 4 % CO2 | diamine loss | unproven |
| COF-999 | none published | 1.0-1.5 mmol/g per cycle | about 5 h | 100 outdoor cycles, no loss | not reached | unproven |
| Zeolite 13X, -20 C | 2.43 | 2.83 | hours | 5 cycles | water | 1.9 if 5 years [A] |
| Zeolite 13X, 25 C | 2.43 | 0.23-0.44 | hours | 5 cycles | water (47 % retained) | 16 if 5 years [A] |
| K2CO3 on carbon | about 2.5 [D] | 0.64-0.86 | hours | 50 cycles, 40 % lost | salt washes out | 80 with salt re-impregnated [D] |
| Moisture-swing resin | 4.6-54 | 0.56-0.70 | 2-4 h | 302 days outdoors, to 10 % of capacity | fouling, fade | 8.9-443, central 39 ([note](../../enrich/sorbent/README.md)) |
| Electro-swing quinone | none | electrode | | 7,000 cycles at 0.6-10 % CO2 | oxygen | not an air result |
| MnO2 electrode | in cost | 0.42 | 1.4 h | 1,000 h, above 90 % kept | electrode wear | 142: 90 capital + 52 operating [S] |
| Bipolar membrane | $750/m2 + $75/m2 | | continuous | | membrane life | about 30 membranes [A] |

Not covered: ionic liquids, amino-acid salts, activated carbon alone (no usable 400 ppm capacity found).

### Sources for the rows

- **Hydroxide.** Keith: airborne KOH "less than 0.6 mg m-3" at the outlet, measured. At 74.5 % capture that is at most 1.07 kg KOH per tonne [D]. The calcium purge, 1 % of circulation at "$0.22/ton-CO2", is a design estimate. Its 3.4 t/h of limestone costs $0.56 at today's stone price, which gives the $1.5. Losses in solids, to impurities and in spills are omitted.
- **MgO.** [McQueen 2020](https://www.nature.com/articles/s41467-020-16510-3) assumes "5-10% losses in each cycle". Makeup is 0.11 t magnesite per tonne at 5 % [D]. Its Table 2 inflates $10/t mining "to represent the required size reductions": $8,760M for 3,504 plots of 50,000 t is $50/t [D]. Its Table 4 makeup line ($9M for 8.7 Mt) matches neither price. Cited studies show uptake falling 5-7 % after ten cycles.
- **CaO.** Limestone makeup tolerates about 10 % loss per cycle for $5; bought quicklime tolerates 1.3 % [D]. Limestone releases extra CO2 that must be stored, and grinding is not priced. An [Aalborg study](https://vbn.aau.dk/ws/files/814641115/1-s2.0-S2212982025002392-main.pdf) saw no fade over nine one-day loops at ambient temperature but did not measure mass loss. Heirloom loop life and losses: not found.
- **Amines, consumption.** Two open papers cite Deutz and Bardow: ["roughly 7.5 g of adsorbent per kg"](https://iopscience.iop.org/article/10.1088/2516-1083/abf1ce/pdf) for early plants, and [3-7.5 kg/t from Climeworks data](https://arxiv.org/pdf/2411.09520), whose own range is 2.3-14. The original stays unopened. 7.5 and 3 kg/t equal about 2,500 and 6,300 cycles at 1.2 mol/kg [D]. That fits the developer's statement in a [DOE summary](https://edx.netl.doe.gov/dataset/1949b26f-ab23-48b1-ab38-1ece22fa3621/resource/90736856-c9f6-4557-88d8-61e6c462a58f/download): replacement "every three years (equivalent to several thousand cycles)". A [2026 review](https://www.osti.gov/pages/servlets/purl/3024224) instead calls 3 months today's state of the art.
- **Amines, field.** A PEI monolith system ran [3,300 hours and 137,000 cycles](https://www.netl.doe.gov/node/14325) in Alabama air. With [ten contactors and 900:90 s timing](https://edx.netl.doe.gov/dataset/b9d87ba4-437f-4230-b0fe-54ae7cf637bb/resource/e72aa826-bc64-489f-8f49-880e96603c85/download) that is about 12,000 cycles each [D]. The counting method and capacity loss were not found, so it proves no consumption figure.
- **Amines, price.** [NETL 2022](https://www.netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSorbentSystem_070822.pdf), Exhibits 2-2 and 2-8, gives $15-100/kg and 0.25-5 years, and assumes 0.5 years. Its $0.20/kg base is a generic industrial sorbent. Aminosilane price: not found.
- **Cycle tests.** A [2026 stability review](https://orbi.uliege.be/bitstream/2268/343478/1/Stability%20of%20Adsorbents%20for%20Direct%20Air%20Capture.pdf) states most adsorbents were tested for "often less than 100 cycles". For the resin Lewatit it reports 4.8 % loss over 275 cycles and, under air flow, 31.2 % over 180. [Another review](https://www.mdpi.com/2227-9717/14/19/3212) reports 2.79 % over 500 for a crosslinked polyamine (second-hand, conditions not stated), and over 1,300 field cycles claimed by Climeworks and Svante. The stability review supplies the zeolite, MOF and K2CO3 entries (its tables and sections 3-5).
- **MOF price.** A [2024 study](https://orbi.umons.ac.be/bitstream/20.500.12907/48779/1/Advanced%20Science%20-%202024%20-%20Chen%20-%20A%20Scalable%20Robust%20Microporous%20Al%e2%80%90MOF%20for%20Post%e2%80%90Combustion%20Carbon%20Capture.pdf) estimates $13/kg for MIL-160(Al) and cites $25-30/kg for CALF-20. Neither is an ambient air sorbent; $13 stands in as a low MOF price.
- **COF.** [Zhou et al. 2024](https://yaghi.cchem.berkeley.edu/pdfPublications/24CO2COF.pdf): 100 cycles over 20 days of open Berkeley air.
- **Electrochemical.** [Voskian and Hatton](https://dspace.mit.edu/handle/1721.1/123890): "<30% loss of capacity after 7000" cycles. [Liu et al. 2026](https://light.northwestern.edu/wp-content/uploads/2026/02/Liu_et_al-2026-Nature_Energy.pdf): 1,000 h. Membrane prices from a [2024 TEA](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11331561/); the $30 assumes 1,000 A/m2, 80 % efficiency and 3 years [A].

## Solid sorbents: price and cycles needed [D]

Cost = price × inventory × capital recovery factor at 5.56 % real (7.5 % over 25 years), 90 % uptime.

| Material, assumptions | Price for $5 at 5 y, $/kg | for $1 | Cycles for $5 | for $2 | for $1 |
|---|---:|---:|---:|---:|---:|
| Amine, 1.2 mol/kg, 7.3/day, $15 | 2.7 | 0.54 | never | never | never |
| Amine at $4.8 material floor | 2.7 | 0.54 | 24,000 | never | never |
| MOF, 2.0 mol/kg, $13 | 4.5 | 0.90 | 51,000 | never | never |
| 13X, -20 C, 2.83 mol/kg, $2.43 | 6.4 | 1.3 | 4,200 | 11,400 | 26,700 |
| 13X, 25 C, 0.33 mol/kg | 0.74 | 0.15 | 66,000 | never | never |
| K2CO3/carbon, 0.75 mol/kg, 4/day, $2.5 | 0.92 | 0.18 | 25,500 | never | never |

"Never" means interest on the inventory alone exceeds the target at any life. $2 and $1 need cheaper material, faster cycles or higher capacity, not only durability. The script's costs at test-length life show the evidence gap, not expected cost.

## Ranking by path to a low sorbent line

1. **Hydroxide:** about $1.2-1.5. The problem is regeneration, $48 or more.
2. **Lime or magnesia looping:** physically cheap; needs measured field losses and retained reactivity. Per loop, $5, $2 and $1 tolerate at most about 23, 9 and 5 % loss for MgO at $10/t; 4.7, 1.9 and 0.9 % at $50/t; and 10, 4 and 2 % for limestone at $18.5/t [D].
3. **Zeolite in cold dry air:** the only cyclic solid here where $5 needs a modest cycle count (4,200) and $1 is not excluded (26,700). Requires a cold site, water removal, about 2.7 GJ/t of heat, and those cycles demonstrated (five so far).
4. **Amines, MOFs, COFs:** $5 needs price under about $3/kg **and** years of outdoor life. $1 needs about $0.5/kg, below polyethylenimine's $8.66 unless capacity or cycle speed rises several-fold.
5. **Resins, carbonates, electrochemistry:** further off or not yet measurable in these terms.

## Weak points

- COF, MOF and Lewatit prices are assumptions; the 13X price is an air-separation average.
- Cycle time of 7.3 per day follows NETL-like assumptions for all thermal sorbents. Doubling the rate at equal swing halves the inventory and its interest, not the cycles needed before interest.
- Amine consumption, several capacities and cycle tests are second-hand through reviews.
- No measured Climeworks, Global Thermostat or Heirloom consumption data were found.

Run `python3 -B sorbent.py`.

## Independent check (31 Dec 2026, second AI session)

**Held:** the arithmetic, recomputed before reading the script (within 0.5 %) with the same formula, price × inventory × r/(1-(1+r)^-life); drift, 1.07 kg/t; commodity prices against USGS 2026 and the trade pages; NETL, zeolite, resin and COF figures; the conclusion that amines miss $5.

**Corrected:**
- Longest amine tests 180-275 cycles → 500 with fade data, about 12,000 per contactor in the field without it.
- Amine use 7.5 → 3-7.5 kg/t; floor cost $36 → $14-36.
- Magnesia makeup $1.1-2.1 → $1.1-10.6; tolerated loss 23 % → 4.7 % if ground mineral costs $50/t.
- Hydroxide $1.15 → $1.2-1.5, with the literature range added.
- Resin $8.9-602 → $8.9-443; MnO2 $90 → $142.
- Regeneration table and the `cost_elsewhere` column in [sorbents.csv](sorbents.csv) added.

**Not checked:** Deutz and Bardow, DeSantis 2017 and the Climeworks site (closed or 403); bipolar-membrane prices (bot check); the 2024 MOF price study and the quinone abstract (not reopened).

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged. The sorbent lines stand except where noted; the regeneration table is superseded by the checked [regeneration note](../regeneration/README.md).

- **Oxide looping.** The whole-process $46-159 quoted for magnesia leaves out compression, storage, monitoring and owner's costs. Rebuilt all-in, central / best: magnesia $681 / 222, calcium $421 / 186 ([looping rebuild](../../replication/looping/README.md)). A cheap mineral does not make the route cheap, because the kiln, its heat and storage remain.
- **Settled figures.** The amine sorbent line is now $120 per net tonne central (3 kg/t at $27/kg) and $60 best (3 kg/t at $15/kg), not $79-98 and $15: the $4.8 raw-material price is not defended ([amine](../../replication/reconcile_amine/README.md)). The complete amine route is $371 central and $165 best. Free sorbent would still leave $104. The resin sorbent line is $123 central ($20/kg, 3 years) and $17 best ([resin and waste-lime film](../../replication/reconcile_lowest/README.md)). The calcium-loop route is $249 central and $184 best, all-in ([calcium loop](../../replication/reconcile_machine/README.md)).
- **Bipolar membranes.** The $30-55 of power is for a pure bicarbonate feed, which an air contactor does not give. Its low end was also measured at a lower current density than the membrane cost assumes. The consistent bicarbonate case is about $79. For air-capture liquor, $270-310 is better supported.
- **Calcium loop.** Regeneration is about $62, not $48, once O&M, power and the turbine are included. Hydroxide stays first on sorbent cost only. With compression, storage and all other lines the [synthesis](../README.md) once put this route at $113 best and $152 central; see the settled figures above.
- **Moisture-swing resin.** The low end of $8.9 used a capacity above the isotherm limit. It is about $13 for release into 5 % CO2 ([enrich/plant](../../enrich/plant/README.md); recomputed) [D].
- **Resin low end against the isotherm.** The $8.9 rests on 0.70 mol/kg, above the isotherm reading of 0.47-0.52. At 0.50 mol/kg the same case is $12.4 per gross tonne ([enrich/sorbent](../../enrich/sorbent/README.md)) [D].
