# Unconventional and hybrid air-removal ideas against $5 per net tonne

**No concept with an identified site reaches $5 per net tonne of CO2.** We screened 32 ideas. The closest is moving natural soda (sodium carbonate) brine from alkaline lakes to the sea. It models at about $8/t for a strong, arsenic-free brine 30 km from the coast, and $34/t with arsenic treatment or for an arsenic-free lake 420 km inland. An idealized corner reaches $4.4/t: strong brine with little arsenic, 10 km from the sea, no lift, no water charge and monitoring at $2/t. **We found no such brine or site.** The one strong analysis we have is from 1905 and carries arsenic.

These are AI calculations from published inputs and stated assumptions. Nothing here was measured or reviewed by an outside expert. Tags: [S] read in an opened source, [D] derived in [`hybrids.py`](hybrids.py), [A] assumed, [U] seen only in a search snippet.

## Results

| Survivor | Best to unfavorable, $/net t [D] | What binds |
|---|---:|---|
| Soda-lake brine to the sea | 8-389 (documented brine: 34 up) | distance, arsenic, few sites |
| Extra aeration on existing geothermal reinjection | 17-165, **conditional** | the assumed CO2 uptake is not shown |
| Demolition-concrete fines spread for a year | 9-128 (field data: 115 up) | additional uptake |
| Day/night sorbent enrichment, then shallow ultramafic storage | 25-411, all inputs assumed | one sorbent cycle per day |
| Pumped hyperalkaline groundwater | 120-1,620 | 44-110 g CO2 per t of water |
| Solution-mined soda to the sea | 233-499 | mining cost |
| Seawater thermosyphon wells in peridotite | 381-2,472 | well capital |

The low ends stack favorable assumptions and are not forecasts. Storage is durability class A in every row, as dissolved bicarbonate or solid carbonate. Line items are in [`lines.csv`](lines.csv), summaries in [`ledger.csv`](ledger.csv), and all concepts with kill reasons in [`concepts.csv`](concepts.csv).

## Why hybrids do not get to $5

Each hybrid removes one cost line, and the remaining lines still exceed $5. This is what $5/t buys if every other line were zero [D]:

| Resource | Allowance at $5/t |
|---|---|
| Air moved by a fan, half the CO2 captured | 91 Pa of total pressure drop |
| Ground under a perfect passive sink (0.12 t/m2/y) | $8 of capital per m2 |
| Seawater stripped of all its carbon (100 g/m3) | $0.0005 per m3 |
| Hyperalkaline water (400 g/m3 calculated; 44-110 measured) | $0.002 per m3 at 400 |
| Sorbent cycled once a day (7.7 kg CO2/kg/y) | $0.04 per kg per year, structure included |
| Rock or concrete taking up 20 kg/t | $0.10 per t of solid |
| Site with $100,000/y of labor and monitoring | needs 20,000 t/y |

- **Free air movement is worth little.** A cooling tower on a 1,000 MW plant passes about 0.5 Mt CO2/y. Using it saves only the fan line, about $5.5/t at 100 Pa. Alkali or regeneration, water treatment and storage stay unpaid.
- **Free energy is worth little.** Reversible separation takes about 118 kWh/t, or $6/t at $0.05/kWh. Night-sky cooling and day/night swings can save no more than that plus losses.
- **Solar chimneys cost more than fans.** A $1.67 billion plant [S] works out at about $120/t for draft alone.
- **Quarried rock is already too dear.** Crushed stone averages [$18.50/t](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-stone-crushed.pdf) at the quarry [S], about $61/t CO2 for limestone dissolved into seawater.
- **Evaporation makes no alkalinity.** Evaporating bicarbonate water, flooding desert basins or irrigating with calcium-rich groundwater precipitates carbonate and releases CO2.

## Survivor 1: soda brine to the sea

**Chemistry.** Sodium carbonate dissolved in seawater takes up more CO2 from air. Our solver gives 0.288 t CO2 per t Na2CO3 at 18 C, after full equilibration [D]. The ledger credits 80 % of that net exchange [A].

**Seawater side.** The global-model plateau of 0.6-0.8 mol CO2 per equivalent ([He & Tyka 2023](https://bg.copernicus.org/articles/20/27/2023/) [S]) is 71-94 % of full equilibration, giving $9-7/t against $8 at our 80 % [D]. Off Iceland it is about half, giving $12/t. To keep aragonite saturation below 5 (+425 umol/kg), the strong brine needs about 4,800-fold dilution [D]. Otherwise it would precipitate calcium carbonate, releasing CO2, and being dense (specific gravity 1.2) it would sink. Pumping the dilution water 2 m would cost $87/t, so coastal currents must mix it; no ledger line covers this.

**Brine strength.** [USGS Bulletin 580-L](https://pubs.usgs.gov/bul/0580l/report.pdf) lists Owens Lake analyses [S]. The 1905 brine converts to 2.1 eq/L of alkalinity and 27 kg CO2 per m3. The 1912 brine gives 12 kg, and Searles brine 10 kg [D]. The 27 kg borrows the 1912 carbonate/bicarbonate split, because the 1905 residue analysis does not give it. At the 0.57-0.72 carbon per equivalent that the waters note expects for air-equilibrated brine, uptake is 26-12 kg and the best case $9-16/t [D]. Owens Lake was later largely drained by diversion [U], so the 1905 strength is a historical analogue, not a supply.

**Cost.** Zhou and Tol put 100 km of pipeline, or 100 m of lift, at [$0.05-0.06/m3](https://ideas.repec.org/p/sgc/wpaper/41.html) [S]. Doubled for inflation [A], that is $5.3/t CO2 per 100 km at the 1905 strength. The paper appears to date from 2004, so doubling is, if anything, high. The whole budget at $5/t is $0.10 per m3 of brine.

**Blockers.**
- The 1905 Owens analysis implies about 97 mg/L arsenic, or 4.4 kg of arsenic per tonne of CO2 credited [D]. Treatment at an assumed $0.50/m3 raises the best case from $8 to $34/t.
- Owens and Searles Lakes hold [810 Mt of soda ash](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-soda-ash.pdf) [S], enough for at most 0.19 Gt CO2 in total [D].
- Magadi is far larger (over 30 Gt of minerals and brine, per Campbell et al. [S]). We assumed 420 km to the sea and gravity flow [A]. We have no Magadi brine analysis. An earlier $18/t figure assumed a purified saturated soda brine at no purification cost; it is not a natural-brine case.
- These lakes are often protected, inhabited or ecologically unique. Lake Natron and similar sites may be off limits.

**Prior work.** The idea is not new. [Campbell et al. 2026](https://eartharxiv.org/repository/view/12053/) (preprint) estimate minimum costs under $100-200 per gross tonne for once-through solution-mined brine, with carbon penalties of 29-41 % for mined trona [S]. Our lower figures apply only to surface brine near a coast. Their $50/t soda cost for solution mining gives $217/t CO2 before transport, which we now use.

**Possible error in that preprint.** Its Table 1 gives trona 0.770 mol CO2/mol (0.156 t/t). Trona is one Na2CO3 plus one NaHCO3, and the same table's values for those sum to 0.610 (0.119 t/t). Our solver gives 0.623, so their tonnage figure is about 30 % too high. Nor does 0.770 match 0.156: it converts to 0.150 t/t.

**Cheapest decisive test.** Sample candidate lakes within 50 km of a coast for alkalinity, inorganic carbon, arsenic, boron and fluoride. Then mix each brine into local seawater in open tanks and measure CO2 uptake and any carbonate precipitation. One low-arsenic lake above 1.5 eq/L near an energetic coast would keep the idea alive. None would end it.

## Survivor 2: air-equilibrated water through ultramafic rock

- Kelemen and Matter (2008) proposed convecting seawater through peridotite. They estimated "only ~10^4 tons of CO2" per km3 of rock per year at a cost that "would be relatively low" [[S](https://website.whoi.edu/gfd/wp-content/uploads/sites/14/2018/10/2008_Kelemen__Matter_PNAS_48505.pdf)].
- Kelemen et al. (2011) estimated about $10-100/t, for a system costing $0.1-1 million net of geothermal revenue and removing 1,000 t/y for ten years [[S](https://www.ldeo.columbia.edu/sites/default/files/uploaded/2011%20Kelemen%20et%20al%20Ann%20Rev%20Earth%20Planet%20Sci%20%2B%206-3.pdf)]. Revenue is excluded from our test.
- Kelemen et al. (2019) state that "every penny spent pumping a ton of water becomes $20-$200 per ton of CO2". They put recirculation at $50-100/t in permeable rock and above $1,000/t in tight rock [[S](https://www.frontiersin.org/articles/10.3389/fclim.2019.00009/full)]. We could not open the full 2020 review.

**Measured water is weaker.** The 400 g/m3 in Kelemen et al. (2019) is a calculation. Measured Oman alkaline springs hold [1-2.5 mmol/L calcium](https://www.ldeo.columbia.edu/sites/default/files/uploaded/image/2012%20Paukert%20et%20al_%20Chem%20Geol_%20Oman%20alkaline%20springs.pdf) [S], enough for 44-110 g CO2/m3 as calcite [D]. Pumping costs therefore start near $120/t.

**Our check.** A buoyant loop in 33 cm pipe with a 1 % density contrast moves 0.14 m3/s, or about 440 t CO2/y, before any resistance from the rock [D]. The 1,000 t/y case needs an average contrast near 150 K, or a flow of 3.5 m/s; Kelemen et al. (2011) say geothermal systems had attained about 0.3 m/s, which gives 86 t/y. We therefore cost the loop at 440 t/y ($381/t); at 1,000 t/y it would be $172/t. At $5/t a 440 t/y loop could cost about $30,000 in total. Two 1 km holes cost about $1.7 million at a favorable [$850/m](https://pangea.stanford.edu/ERE/db/GeoConf/papers/SGW/2026/Pezzino2.pdf) [S].

**Natural springs do not help.** Those already flowing are baseline. Oman's surface travertine took up at most [1,000-3,000 t CO2/y](https://www.ldeo.columbia.edu/sites/default/files/u988/2014%20Mervine%20et%20al%20GCA%2014C%20Oman%20carbonates.pdf) across the whole ophiolite [S]. A new 10 L/s artesian well would remove about 14-35 t/y.

**Geothermal reinjection** avoids the pumping cost, but the $17/t assumes each m3 takes up 100 g of CO2. That is seawater's *total* carbon, not what aeration adds. Ordinary aerated water holds 0.6 g/m3, which gives about $2,450/t [D]. It needs alkaline water reinjected into reactive rock, and we know of no such plant. **Cheapest decisive test:** aerate a side stream at one plant, then measure carbon gained per m3 and injectivity over several months. Below 100 g/m3, or with any lasting injectivity loss, it fails.

## Survivor 3: demolition-concrete fines

Crushing is already paid for, so the added step is spreading fines thinly for a year. Accelerated tests report [5-8 kg CO2/t for coarse aggregate and 6-41 kg/t below 2 mm](https://mdpi.com/2076-3417/14/12/5224) [S]. Those are accelerated tests, not ambient air. We assumed 15-30 kg/t of extra natural uptake and that 50-80 % would not have happened later [A]. Neither is documented. Cement materials, including demolition waste, already absorb about 0.83 Gt CO2 a year, and the [minerals note](../minerals/README.md) reports 0-69 kg/t for returned concrete in the field at $115/t or more. The additional share could be near zero. The scale of 5-15 Mt/y is also assumed. **Cheapest decisive test:** leave paired thin and normal piles outdoors for a year and measure carbonate by thermogravimetry. The idea needs over 30 kg/t of additional uptake and handling below $0.10/t.

## Survivor 4: day/night enrichment plus shallow storage

A sorbent driven by the daily temperature or humidity swing raises CO2 to about 5 %. Low-pressure air then carries it into shallow ultramafic rock, so there is no compression or purification. Energy is almost free. Even with sorbent at $1/kg lasting five years and a 1 mol/kg swing, all assumed, the total is $25/t [D]. **Cheapest decisive test:** cycle a sorbent costing under $1/kg outdoors for 60 days. If its swing is below 1 mol/kg, stop.

## Uncertainty and next steps

- Collection, water, treatment, outfall and monitoring costs are mostly assumptions. We found no example of monitoring at $2/t.
- The pipeline cost comes from an abstract, and its price year from a search snippet. Capital recovery is embedded there and could not be varied.
- Capital recovery at 5-12.5 % moves the 1,000 t/y thermosyphon case from $128 to $259/t and the enrichment case from $23 to $29/t. No conclusion changes.
- Next: map soda lakes by distance to sea, alkalinity and arsenic. Then ask the Campbell et al. authors about the trona value, which needs the owner's approval.

Reproduce with `python3 hybrids.py`. Sources and what was read in each are in [`sources.csv`](sources.csv).

## Carbonate accounting reconciled (31 Dec 2026)

The [waters note](../waters/README.md) had implied that realized uptake efficiency applies to the alkalinity alone. It applies to the net air-sea exchange, after subtracting the brine's own carbon, as done here. The other rule would have put the best case at $16/t. No ledger cost changed. Derivation: [`../waters/carbonate/`](../waters/carbonate/README.md).

## Independent check (31 Dec 2026, second AI session)

**Checked.** Script rerun (CSVs matched). Seawater uptake, brine strength, arsenic, budgets and loop flow recomputed separately first: within 5 %. Re-opened Bulletin 580-L, the preprint, the Zhou and Tol abstract, Kelemen 2008, 2011 and 2019, Mervine, Paukert, the FORGE cost table, the solar-tower article and three USGS sheets.

**Held.** No pass; the trona discrepancy; brine strength and arsenic; the pipeline quote; Kelemen's cost statements; Oman travertine; $850/m (a lateral-drilling model value); stone, soda-ash reserve and chimney figures. Five retested kills (cooling tower, desalination magnesium, Antarctic snow, lime plaster, bought limestone) stand.

**Corrected** (old to new, $/net t).

- Pumped hyperalkaline water: 37-258 to 120-1,620 (measured calcium); artesian well 126 to 14-35 t/y.
- Thermosyphon low end: 172 to 381 (440 t/y loop, not 1,000).
- Solution-mined soda: 55-114 to 233-499 (soda cost, not salt price).
- Enrichment: 22-365 to 25-411 (7.5 % rate on sorbent replacement).
- Geothermal reinjection: 15-161 to 17-165 (aeration power), now conditional.
- Soda brine lowest credible: 18 to 34; dilution and brine-split limits added.
- Concrete fines: documented low end of 115 added.
- Lime plaster material: $191 to $331/t CO2; some kill reasons narrowed.

**Not checked.** The recycled-aggregate paper (403), Kelemen et al. 2020, any Magadi brine analysis, arsenic discharge rules and nozzle-scale precipitation.

**Conclusion unchanged, but weaker:** no row is below $5. The soda brine's $8 is a hypothetical site, and the other low figures below $100 rest on assumed uptake or cost inputs.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Settled figures.** The fuller design of Survivor 4, humidity-swing resin into mineral waste, is $56 at best ($100 with delivered desalinated water) and $365 central, all-in ([resin and waste-lime film](../replication/reconcile_lowest/README.md)). That replaces the $25 here and the $34.5, $37 and $39 quoted since.
- **Monitoring at $2 per tonne.** Published prices for a metered ocean outfall at 1 Mt/y give $3.2 (Puro) to $5.1 (Isometric) ([mrv](../mrv/README.md), [verification](../evidence/verification/README.md)). The soda-brine best case goes from $8.3 to about $9.7-11.8. **The idealized corner goes from $4.4 to about $5.8-7.9, so it no longer falls below $5** [D, monitoring line only].
- **Survivor 4.** Sorbent at $1/kg for five years has no source ([enrich/sorbent](../enrich/sorbent/README.md)). A fuller design of this idea costs $34.5 at best ([enrich/plant](../enrich/plant/README.md)), since raised to $56 (settled figures above), so read $25 as too low.
- **Concept 30** (roots or microbes in tailings) was marked "handed over" to the minerals and bio notes; neither covers it, and [concepts.csv](concepts.csv) now says "not examined". The [catalytic screen](../catalytic/) treats a different step, enzyme or cyanobacteria speeding CO2 uptake on tailings. The only measurement of an inoculated deposit is in [tailings](../evidence/tailings/README.md): 6.6 g CO2e/kg in the top 10 cm of an inoculated kimberlite deposit after 15 months. The concept has no cost test and remains open.
- **Soda brine has no known site.** The [soda-lake screen](../evidence/soda_lakes/README.md) found no brine of 2 eq/L within 30 km of a sea, so the $8.3, $9.7-11.8 and $4.4 cases are hypothetical. At 0.65 uptake the middle one is $11.8-13.9. The cheapest large source on paper is Lake Magadi at $30 ($49 with arsenic treatment), 440 km inland, with at most 0.065 Mt CO2/y of renewable supply. Lake Van could sustain only 0.05-0.19 Mt/y. The screen sets the route aside; the mapping step proposed above is done.
