# Burying wood that is already gathered: three designs

**AI model results from desk work. Nothing was measured, nobody was contacted, no expert reviewed it.** 1 January 2027. `python3 -B slash_design_e20.py` (seed 20261231, 200,000 draws) rebuilds the CSVs. Costs are 2025 US dollars per net tonne of CO2. Tags: [S] read in an opened source, [N] sibling note, [D] derived, [A] assumed or judged, [U] search summary only.

**Result (corrected by the check below).** No design here is expected below the study's $85 for buried slash, and none is near $20: a wood-only cell at a county landfill in Idaho is expected at **$139**, a central clay pit for western forest slash at **$146**, and one for California orchard removals at **$269**. All three are paper cases, and storage for a century is assumed, not shown.

## Design, stated before computing

- **Wood already gathered:** forest machine piles, wood dropped at a county yard, pulled orchards.
- **One monitored pit, not a trench beside each pile.** The [Puro burial method](https://docs.google.com/document/d/1FQvNgp9jH2LHYsqPpj8otCU25FIfSXYtrfl0r2FPYdk/export?format=pdf) asks each storage site for gas measurement, a 100-year easement, liability and a fund [S]. Scattered small trenches would each need these.
- **Clay ground, waste about 6 m deep, 2 m of compacted cover, no liner, no drying.** A permit that demands a liner is a chance draw. Isometric's module asks for dry wood and a liner [N] and was not used.
- **Pit size is chosen:** 20,000 dry t a year is cheapest of four sizes tried.

| Place | Wood | Disposal today |
|---|---|---|
| 11 western national forests | 1.15 million dry t a year piled and burned, modeled [S] | pile burning about $7 a dry t ($98 an acre, 13.5 t) [S] |
| Kootenai County, Idaho | 13,654 t in 2024; 13,700-19,000 in 2020-2024 [S] | a contractor takes it; about $17 a t in 2008, $50-70 in the next county [U] |
| San Joaquin Valley orchards | about 26,000 acres a year [U] at 30 dry short t an acre [S]; about 0.7 million t [D] | chipped into the soil; $600-1,000 an acre [U] |

## May a disposal cost no longer paid be counted?

**Not in the headline.** The study's rules put any avoided cost in a separate labeled column. A haul that cancels an equal existing trip may be free; the county design uses this.

## Costs

| $ per net t | Forest | County | Orchard |
|---|---:|---:|---:|
| Floor (every input at its best; not a result) | 20 | 14 | 31 |
| If it works and is allowed | 77 | 66 | 150 |
| **Expected (E20)** | **146** | **139** | **269** |
| Tenth percentile; median | 85; none | 78; 167 | 137; 450 |
| Draws with no removal | 52% | 31% | 39% |
| Draws at or below $20; $50; $100 | 0; 0.01%; 19% | 0; 0.2%; 25% | 0; 0; 1% |
| Expected, disposal saving counted | 136 | 101 | 224 |
| Expected net t a year | 261,000 | 4,700 | 120,000 |

**Supply at $20: none.** Forest and orchard tonnages assume half the wood can be reached [A].

Largest lines if it works, forest pit: haul and loading $20, digging $19, cover $14, registry fee $6, overhead $6, placing $5, monitoring $3. The county saves the haul ($2.5) but pays $7 monitoring; orchards add $27 grinding ([lines.csv](lines.csv)).

**Monitoring assumed sufficient:** gas measurements from time to time with an instrument reading 2 ppm methane (continuous measurement is not required [S]), an inspection and a report, about $20,000 a pit a year for 100 years [A]. The method's parts read give no frequency.

**Land and liability after closure:** no digging or disturbance for 100 years under an easement; the operator stays liable [S]. A 10% registry buffer [U] is not deducted; deducting it gives $162, $154 and $299.

## Decay, methane and storage class

- Wood excavated from Australian landfills showed 0.7-9% decay, and rainforest wood from tropical Cairns clearly more; the proposed 1.4% carbon loss rests on laboratory reactors ([thesis](https://rune.une.edu.au/web/handle/1959.11/57383)) [S]. Older Sydney wood lost 17-18% of its carbon in 46 years [N].
- In optimised laboratory landfills softwood branches lost 0-9.5% and hardwood 17-29% ([rebuild](../replication/biomass/README.md)) [N]. Orchard wood is hardwood.
- One log kept 3,775 years in clay lost under 5% [N]. It is one survivor.
- Nothing measured covers slash with needles in a field-built pit. [Mast's Montana burial](https://www.mastreforest.com/insights/mt1-biomass-burial-puro) of over 5,000 t of fire-killed wood shows the operation exists [S]; it gives no cost and no decay record.

**Class: unproven.** Class B (100-1,000 years) is plausible for conifer wood in deep, wet clay. Not class A. The carbon came from ordinary air through the trees.

In the model a sound pit loses 1-14% (mode 5%; orchard 3-20%, mode 9%), half as methane, with 0-36% (mode 10%) oxidised in the cover. The pit fails in 10-15% of draws [A], half wet (more methane), half open to air (more CO2).

## Why not below $85

| Expected $ per net t | Forest | County | Orchard |
|---|---:|---:|---:|
| Headline | 146 | 139 | 269 |
| Handling and earthworks twice; half as dear | 264; 87 | 231; 92 | 448; 180 |
| Sound pit loses only 1.4% | 100 | 86 | 108 |
| 36% of methane oxidised | 126 | 116 | 188 |
| Study's slash decay and methane inputs instead | 217 | 276 | 252 |
| Pit never fails | 125 | 121 | 223 |
| Permit certain | 145 | 138 | 268 |
| No bulk digging (existing void, none identified) | 106 | 94 | 206 |
| Loose packing, 0.15 dry t per m3 | 179 | 175 | 321 |
| Best choices together: 10 m deep, wood certainly destroyed, none used for energy | 112 | 95 | 245 |

**What carries the result** ([variants.csv](variants.csv)):

1. **Cost of haul, digging and cover per tonne** [A], about $94 a dry tonne in all for forest wood if it works. A contractor's quote at a named pit would settle it.
2. **Decay and methane** in this wood and pit [S+A]. Excavating or gas-sampling test cells would settle it, over years.
3. **Fate of the wood without the project** [A]. If Kootenai's chips are now burned for energy, the replacement fuel counts against burial: $196 if always, $108 if never. The county's contract would settle this.

Permit refusal (40%, 25%, 30% [A]) barely moves cost but cuts supply.

The study's slash figure charges about $36 a dry tonne for a trench beside the pile, with no haul, no check of each trench and no separate cover line. The two figures price different designs; the check below sets them side by side.

## Not priced

Storm salvage ([sweep](../sweep_e20/README.md), $118), sawmill residues ([vault note](../vault_e20/README.md), $120-203), and a trench beside each pile. Voids are tested only as "no bulk digging".

## Changed after a first result

The first run treated every pit failure as losing 20-70% of the carbon with up to half of that as methane. That mixes two cases: airless decay gives methane but in laboratories stops near 29%; larger losses need air and give mostly CO2. Split into the two, expected cost fell from $175 to $140 (forest), $162 to $133 (county) and $385 to $248 (orchard). The check kept the split and raised the results to $146, $139 and $269. A first version of the "study's inputs" row was also wrong and was fixed. Rows after "Headline" in the last table were mostly added after seeing it.

## Limits

Most cost inputs are judgment: no unit price for digging or cover was opened. Permit law in Idaho, California and on Forest Service land was not researched. The orchard acreage, grinding prices and county fees are search summaries. The floors stack every favorable input and must not be quoted as costs. [sources.csv](sources.csv) lists what would not open.

## Independent check (1 January 2027, second AI session)

**Confirmed.** Two runs of the original script gave identical CSVs. Re-read: the pile costs and tonnage, and the Australian thesis abstract. Puro's method, the branch experiment and the IPCC chapter would not open for me; those readings rest on the author, the biomass rebuild and search summaries.

**The change made after the first result: right in kind, too generous in size.** Airless decay of wood stops early in every experiment the study has read, so losing 20-70% with half of it as methane is not one real case. But the author then let an aired pit give at most 10% of its lost carbon as methane, with no source. Greenhouse-gas inventory rules give a partly aired landfill half the airless methane, a quarter of lost carbon [U]. I set the top of the range there.

| Expected $ per net t | Forest | County | Orchard |
|---|---:|---:|---:|
| Before the split (rebuilt here) | 175 | 162 | 388 |
| Author's split | 140 | 133 | 248 |
| **Carried** | **146** | **139** | **269** |

**Is $85 wrong?** No: it prices another design. Its model with parts swapped ([bridge.csv](bridge.csv)):

| Forest slash, in the study's model | Handling, $ per dry t | Study's decay (mean 58% of carbon kept) | This note's pit decay |
|---|---:|---:|---:|
| Study's handling | 36 | 85 | 62 |
| Trench beside the pile at this note's rates | 34 | 82 | 60 |
| Central pit, haul and thick cover | 80 | 176 | 123 |

- **Handling agrees** ($36 against $34), from separate assumptions. The gap is haul and cover.
- **Decay differs because the burial differs.** A shallow trench may well let air in; deep clay should keep more. So $60-62 (cheap trench, deep-pit decay) mixes two designs and must not be quoted.
- **From $123 to $146:** liner risk, land, permit, site monitoring, audit, repair fund and refusals, which the $85 model mostly carries as small round sums.
- **What $85 leaves out** is checking scattered trenches for a century. One $200 visit to each 50-tonne trench every ten years [A] would bring it to **$109**. Its handling range also starts below one machine pass; correcting that alone gives $91 (already stated in [expected](../expected/README.md)).

**Figure to carry for buried forest wood:** a range, **$85 to $146**. The low end is burial in place with only sampled monitoring, which no registry is shown to accept; the high end is one pit monitored as a site. Neither has a site. I left the expected note unchanged, because $85 stands for its own design.

**Other corrections.** The "no bulk digging" row did not match the CSV (114/104/210; the author's file said 101/91/190). Digging at $3-10 per m3 is at the low end of consumer price guides [U]; nothing suggests it is too high. Packing at 0.22 t per m3 is hopeful for branches; the loose-packing row was added. An unburned pile is counted as no removal at all, which is harsh, since it would mostly rot within a century; with every pile surely burned the forest pit is $125.
