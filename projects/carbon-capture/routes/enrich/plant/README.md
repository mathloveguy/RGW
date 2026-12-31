# A complete humidity-swing plant costs about $190 per net tonne on central values and at best about $35, not $6

31 December 2026. AI calculation from published inputs, checked and corrected by a second AI session. No measurement, vendor quote or expert review.

| Version, 7.5% capital charge | $/net t | Multiple of $5 | 5% charge | 12.5% charge |
|---|---:|---:|---:|---:|
| Documented-worst | **1,164** | 233 | 1,126 | 1,226 |
| Central (slag) | **191** | 38 | 185 | 201 |
| Best defensible (slag fines) | **35** | 6.9 | 32 | 39 |
| Best, brucite tailings as the sink (8–19 kg/t) | 40–51 | 8–10 | | |
| Best with **free** sorbent | 17 | 3.4 | | |

1. **It fails $5 even if the sorbent is free.** Water, labor, enclosure, cover and monitoring remain.
2. **The enclosure is not the problem.** Fixed sheets behind motorized curtains cost about $3/t at best and $8 central. At best, sorbent with forming is $17/t, water $5, labor $3.3 and monitoring $2.5.
3. **Only one sink delivery mode is affordable:** slow flow through a deep, permeable, covered heap. Thin covered layers fail on cover cost, and slurry sparging fails on blower power.
4. **"Best defensible" is not demonstrated.** No source shows this whole chain working, even at bench scale.

The [cycle note](../../cycle/README.md) gave $6.4 for this idea. It granted $1/kg sorbent, charged $0.47 for the enclosure and $0.26 for water, and had almost nothing for labor and monitoring.

Tags: [S] read in an opened source, [D] derived in [plant.py](plant.py), [A] assumed, [U] seen only in a search snippet. Costs are mixed-year (2009–2026) and not escalated. Several, including curtains (2010), would rise.

Files: [line items](ledger_lines.csv) · [summary ledger](ledger.csv) · [equipment](equipment.csv) · [gas delivery](gas_delivery.csv) · [sinks](sink_capacity.csv) · [sensitivity](sensitivity.csv) · [sources](sources.csv)

## 1. Cycle and mass balance, per tonne

| | Documented-worst | Central | Best |
|---|---:|---:|---:|
| Working capacity, mol/kg, vapor release | 0.50 | 0.50 | 0.47 |
| Full cycles per day | 9.2 | 9.2 | 12 |
| Daily uptake, mol/kg | 4.6 | 4.6 | 5.6 |
| Resin, kg per t/yr | 15.0 | 15.0 | 12.3 |
| Sheet area at 4 m²/kg, m² per t/yr | 60 | 60 | 49 |
| Wind-facing area, m² per t/yr | 0.30 | 0.30 | 0.25 |
| Fresh water, t | 8.6 | 8.6 | 9.2 |
| CO₂ in gas | 2% | 2% | 5% |
| Gas moved to the sink, m³ | 32,700 | 32,700 | 13,100 |

Capacity comes from the checked [sorbent note](../sorbent/README.md): load at 15% humidity, release at 80% into 2% or 5% CO₂ [D, one commercial fiber]. The 4.6 mol/kg/day is the outdoor rate, measured into alkaline water, not into gas. Field cycles (2 h day, 4 h night) give about 9 a day; 12 is faster [S/A].

- **Trapped air does not limit the product.** It would allow about 30% CO₂. The wet sorbent's equilibrium does: [Lackner](https://www.columbia.edu/cu/alliance/documents/EDF/Wednesday/Lackner_Euro%20Physics%20Special%20Topics,%20clean.pdf) reports release against 5–10 kPa [S]. No measured gas-phase run with a stated yield was found.
- **Run a closed loop.** Return lean gas from the sink to sweep the enclosure. Opening it at 5% CO₂ loses 13% of the catch, but 2.5% at 1% [D]. The best case assumes such a purge and 4% total leakage.
- **Climate sets plant size.** The best total is $35 with 90% usable hours, $46 at 60% and $93 at 25% [D; hours A]. Central at 60% is $230. Humid sites are out.

**Can tailings water be used? Not as spray.** Chloride and sulfate [deactivate the resin](https://patents.google.com/patent/US12084370B2/en) [S]. If all chloride stays, water at 1,000 mg/L fills every site in 29 days. Drinking water at 50 mg/L takes 1.6 years. Limiting the loss to 20% in five years needs about 3.2 mg/L, meaning polished desalinated water [D].

**Vapor from a brine pad avoids the salt but meets a heat limit.** Water condensing into the resin warms it, which lowers humidity at its surface. Holding 80% humidity allows only about 3.7 K between pad and sheet. That needs 5 million m³ of internal air circulation and about 84 kWh per tonne at 30 Pa [D]. The power is cheap; the fans are not: about $35/t of fan capital plus $5 power against $41 of liquid water in the central case, and $16 plus $4 against $5 in the best case [D, fan price A]. It does not help materially.

## 2. Three arrangements

| | How it works | Direct hardware, $ per t/yr (worst / best) | Total, $/net t (worst / central / best) |
|---|---|---:|---:|
| **(a) Fixed sheets behind curtains** | A 5 m high wall of sheets, 0.5 m deep, inside a 1.5 m deep frame. Fabric walls roll up for wind and down for release. Nozzles wet the sheets. | 53 / 18 | 1,164 / 191 / **35** |
| (b) Moving curtain | A chain carries sheets from open air through slots into a wet tunnel. The tunnel is a quarter of the size. | 677 / 68 | 1,422 / 281 / 45 |
| (c) Lowered panels | A winch drops a panel stack into a lidded pit, as in Lackner's and Carbon Collect's designs. | 92 / 30 | 1,180 / 198 / 37 |

- **(a) wins** because only light curtains move. Its weakness is sealing, since greenhouse curtains are not sold as gas barriers.
- **(b)** takes conveyor cost from Flory's Table S8, less an estimated first resin fill [S/D]. Open slots leak about 4% [D/A].
- **(c)** seals best and survives storms. Its cost is mostly assumed.
- Curtains cost [$2–4/ft²](https://fyi.extension.wisc.edu/energy/files/2016/09/ThermalCurtains_narrative.pdf) installed, or [$1.25–1.50](https://www.greenhousegrower.com/management/finance-operations/calculating-energy-savings/) at one acre [S]. Steel and foundations use the heliostat figure of [about $24/m²](https://www.osti.gov/servlets/purl/2005683) [S].

## 3. Getting gas into the sink

| CO₂ in gas | Gas, m³/t | Bed, permeability 10⁻¹³ m² | 10⁻¹² | 10⁻¹¹ | Slurry at 45 kPa |
|---|---:|---:|---:|---:|---:|
| 1% | 65,400 | 752 kWh | 75 | 7.5 | 1,363 kWh |
| 2% | 32,700 | 188 | 19 | 1.9 | 681 |
| 5% | 13,100 | 30 | 3.0 | 0.3 | 273 |
| 10% | 6,500 | 7.5 | 0.8 | 0.1 | 136 |

All [D], assuming 85% uptake per pass, a 2.5 m gas path and 122 kg CO₂/m² loaded over five years. Bed energy falls with the **square** of CO₂ fraction. Permeabilities are assumed.

- **(i) Cover over a thin layer: fails.** Diffusion takes up about 15 kg/m² in a year in brucite tailings and 38 in slag at 5% CO₂. Even a $1/m² film then costs $67 and $26/t [D/A].
- **(ii) Flow through a covered heap: works on paper.** Pipe below, film above.
- **(iii) Slurry sparging: fails.** At 5% CO₂, power alone is $12/t.

**Field evidence.** A six-meter pipe of kimberlite tailings fed simulated flue gas showed [no CO₂ at the outlet for 44 hours](https://goldschmidtabstracts.info/2020/2911.pdf) [S]. A 550 kg pad later stored [1.4 kg CO₂ per tonne](https://goldschmidtabstracts.info/2022/10411.pdf) [S]. The first result is encouraging and the second is damaging:

| Sink material | kg CO₂/t | Mt needed per Mt CO₂ | Cover and pipe, $/t (documented cover / best) |
|---|---:|---:|---:|
| Kimberlite pad, measured | 1.4 | 714 | 975 / 99 |
| Brucite tailings, lab, 10% CO₂ | 8 | 125 | 171 / 17 |
| Slag grains 2–5 mm, lab, 20% CO₂ | 15 | 67 | 91 / 9.3 |
| Slag fines, lab, 20% CO₂ | 94 | 11 | 15 / 1.5 |
| Carbide lime, derived | 290 | 3 | 7.5 / 0.9 |

All but the kimberlite row come from the [sink note](../sink/README.md). **It found no test at 1–5% CO₂ on real tailings.** In its 10% test only about 65% of the gas was kept early on, so the return loop is needed, not optional. The documented-worst case uses brucite tailings (8 kg/t; the checked sink note gives 8–19, and 19 lowers that case to $918), the central case a slag mix at 38 kg/t (geometric mean of grains and fines) with 10⁻¹² m², and the best case fines. Fines are also the least permeable slag, so assuming 10⁻¹¹ m² may be generous. At 150 kt/yr the best case needs about 1.6 Mt/yr of slag fines at one site and the central case about 4 Mt/yr [D].

## 4. Ledger, $/net t at 7.5%

| Line | Worst | Central | Best | Can it go? |
|---|---:|---:|---:|---|
| Sorbent | 613 | 46 | 14.3 | No |
| Sorbent forming and replacement | 34 | 13 | 3.1 | No |
| Water | 57 | 49 | 5.0 | No, evaporation drives the swing |
| Sink cover and pipes | 214 | 30 | 1.5 | Only if the mine already encloses its waste |
| Sink material placement | 157 | 14 | 0 | Zero only if it is dumped over pipes anyway |
| Labor | 34 | 11 | 3.3 | Shareable with a mine crew |
| Monitoring | 27 | 9.9 | 2.5 | No |
| Enclosure, mist, controls | 16 | 8.1 | 2.8 | No |
| Power | 4.5 | 5.0 | 0.6 | No |
| Tax, insurance, maintenance | 6.9 | 3.0 | 1.0 | No |
| Ducts, blowers, land, decommissioning | 1.5 | 1.0 | 0.4 | No |
| **Total** | **1,164** | **191** | **35** | |

- **All three contain judgment.** Forming, seals, controls, blowers, pipe, placement ($1, $0.5, $0 per tonne of sink material) and leakage have no quote. Without placement the worst case is $1,007 and central $177. At a $7 sorbent the worst case is $630; at $1 water central is $153; at $27 labor it is $210.
- **Water** is [$4.78/m³](https://plusmining.com/wp-content/uploads/2026/05/202605-Cost-of-Desalinated-Water-in-Chile-Plusmining-ACADES-1.pdf) delivered to a Chilean mine at 1,500 m [S]. The best case's $0.50 assumes a coast [U], where the 15% loading humidity behind its capacity is unlikely.
- **Labor** is $27 per gross tonne in Flory at 100 kt/yr [S]. Best is six staff at a 150 kt/yr site [A].
- **Sorbent life** of five years has never been shown. The long outdoor record fell to [10% of capacity after 302 days](https://arxiv.org/pdf/2508.04547), 35% after cleaning, partly from algae [S].

### What the best case assumes

| Input | Best | Documented value | Central |
|---|---|---|---|
| Sorbent price, life | $4.6/kg, 5 y | $7–100/kg; life 5 y assumed in Flory, never shown | $7, 3 y |
| Daily uptake, product | 5.6 mol/kg into 5% gas | 4.6 outdoors into liquid; none into gas | 4.6, 2% |
| Forming | $1/kg | none | $2 |
| Water price | $0.50/m³ | $4.78 delivered | $4.78 |
| Labor | $3.2/t | $27 (model) | $10 |
| Monitoring | $2.4/t stored, pooled 1 Mt/yr | $21 survey; $4–6 Isometric fee alone at 0.1–1 Mt/yr | $9 |
| Sink capacity, permeability | 94 kg/t, 10⁻¹¹ m² | 94 lab fines at 20% CO₂; 15 grains; permeability none | 38, 10⁻¹² |
| Cover, pipe | $1 + $1.5/m² | $5.92 liner installed; pipe none | $5.92 + $3 |
| Leakage, indirect multiplier | 4%, 1.38 | none; 1.38–1.72 | 7%, 1.55 |
| Usable hours, climate | 90% | none for this device | 90% |

## 5. Monitoring

Published registry fees set the cost ([MRV note](../../mrv/README.md)). At one 150 kt/yr site it is about **$9 per tonne stored** with Isometric's fee, $8.3 with Puro's plus program costs [D]; central uses $9. At 1 Mt/yr it is $2.4–5.7; best uses $2.4, which needs a program about seven times this site. Worst uses $21 from the [ancillary note](../../ancillary/README.md). The earlier own-costed scheme ($1.3/t at 150 kt/yr) omitted real fees.

## 6. Net factor

0.80 worst, 0.91 central, 0.97 best [D]. Resin and the cover film are the main losses, with resin at an assumed 4 kg CO₂e/kg. Carbonation that would happen anyway removes 5%, 3.5% or 2% [A].

## 7. Sensitivity and stoppers

Halving or doubling one input of the best case:

| Input | Total, $/net t |
|---|---:|
| Sorbent cycles per day | 24–56 |
| Usable year (100% or 45%) | 32–56 |
| Sorbent life | 27–50 |
| Sorbent price | 27–49 |
| Water per tonne | 32–40 |
| Labor | 33–38 |

Stacking 20 cycles a day, ten-year life and $2/kg formed sheet gives $17.6. Free clean water makes it $12.7, and free labor $9.4. **Still no pass.**

| Stopper | Consequence |
|---|---|
| Tonnage | Mount Keith's 11 Mt/yr of tailings could take 0.04–0.17 Mt CO₂/yr [D], and the sink note reports BHP's nickel operations there suspended. One site cannot reach 1 Mt/yr |
| Dust | Mine dust adds salts and blocks fibers. Rinsing uses more clean water. Not priced |
| Rain, frost | Rain stops uptake. Lackner's limit is near −5 °C [S] |
| Wind | Good sites are windy, and curtains tear. Ten-year life is assumed |
| Asbestos | Chrysotile tailings need dust and worker controls. Not priced |
| Dam stability | Pipes, loads and pore-pressure changes need the dam engineer's approval |

## Kill conditions

Stop if any one holds:

1. Wetting in a closed chamber cannot deliver 0.4 mol/kg at 3% CO₂ or more.
2. Capacity falls below 80% after 2,000 outdoor cycles without algae.
3. Clean water exceeds 10 t per tonne.
4. The sink takes up less than 45 kg CO₂ per tonne, or its permeability drops below 10⁻¹² m². Brucite tailings, at 8–19, already fail the first test.
5. Leakage exceeds 10% of released CO₂.
6. **For the $5 goal, the idea is already stopped:** non-sorbent lines alone cost $17 at best.

## Staged test, if pursued for a $35–190 technology

Budgets are rough [A].

| Stage | Test | Pass mark | Budget |
|---|---|---|---:|
| 1. Chamber, 3 months | 100 g sorbent, metered fog, closed gas loop | ≥0.4 mol/kg at ≥3% CO₂; mass balance within 5% | $40k |
| 2. Sink column, 3 months | 1 m of slag fines or carbide lime at 2, 5 and 10% CO₂ | ≥45 kg/t; <15% slip; permeability ≥10⁻¹² m² | $60k |
| 3. Aging, 9 months | Outdoor cycling with mine dust and three water qualities | ≥80% capacity after 2,000 cycles | $80k |
| 4. Rig, 12 months | 1 t/yr, arrangement (a), about 20 kg sorbent, coupled to a covered bed | ≥0.7 t in the solid phase; gas and solid balances agree within 10%; <10 t water/t | $300k |

Stages 1 and 2 are cheap, independent and decisive.

## Independent check (31 Dec 2026, second AI session)

An AI check, not expert review.

**Checked.** CSVs reproduced byte for byte before changes; mass balance, gas volumes, chloride days, blower energies and ledger lines recomputed, all within 5%. Reopened and matching: curtains $2–4/ft² installed (2010) and $1.25–1.50 at one acre; HDPE $0.55/ft² installed; site preparation $2,150; curtain machine $1,492, equipment only; mine water $4.78/m³. Hardware is consistent with the [contactor note](../../levers/contactor/README.md)'s $0.70 per m².

**Weak analogs.** The curtains are indoor greenhouse curtains, not weather walls. The heliostat $24/m² is quoted second-hand with unclear installation scope. The EPA $26,650 is wet-scrubber pressure monitoring, not CO₂ metering. Fans, misting, controls, duct erection and seals have no source.

**Corrected (old → new).**

- Capacity 0.56 and 0.70 mol/kg → 0.50 and 0.47, the vapor-release limits at 2% and 5% CO₂. The old best capacity exceeded the isotherm.
- Documented sorbent $7/kg, 2 y, 6 cycles → $54, 2 y, 4.6 mol/kg/day.
- Water 7.5 and 5.6 t → 8.6 and 9.2 t.
- Monitoring $21 and $1.4 → $21, $9.0 (central) and $2.4.
- Added sink material placement and a central case.
- Totals: documented $520 → $1,164; best $24.4 → $34.5 (brucite $40 → $51; free sorbent $12.8 → $17.2; stacked $6.8 → $9.4; at 60% hours $32 → $46).

**Other arrangements tried.** Vapor wetting: see section 1. Beads in a moving bed save at most the $3–13 forming line and add attrition. Sorbent over the sink, or dipped in leachate, drops blower, pipes, cover and seals but invites salt fouling and rinse water. With sink and enclosure free, sorbent, water, labor and monitoring still total $129 central and $28 best. **None changes the order of magnitude against $5.** Cheap water or a long-lived sorbent matters far more than layout.

**Held.** The plant fails $5; slow flow through a heap is the only affordable delivery; thin layers and sparging fail; arrangement (a) is cheapest.

**Not checked.** Field abstracts, the water patent, the Flory conveyor table and the sink capacities themselves (the sink note's check widened brucite to 8–19 kg/t, now shown). The $0.50 water is unverified.

Run `python3 -B plant.py`.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Settled figures (these replace every plant total in this note and below).** Two models were reconciled ([resin and waste-lime film](../../replication/reconcile_lowest/README.md)): resin plant $1,518 documented, $365 central and $56 best, all-in, in 2025 dollars. That replaces $1,164 / 191 / 35, $1,172 / 192 / 37 and $1,290 / 211 / 39. The best case is $100, not $56, if clean water costs $4.78/m3 delivered. Main changes: moving the slag is charged, resin is $20/kg with a 3-year life in the central case, and owner's costs are added.
- **Water is a floor.** The 8-9 t per tonne of CO2 counts only vapor taken up. A soaked sheet needs about 40 t; the central case is then $535.
- **Labor.** The best case has six staff at 150 kt/y for $3.2 per tonne, which implies about $80,000 a person. Loaded pay at a US mine is about $121,000 ([operations](../../levers/operations/README.md)). At that pay the best case goes from $34.5 to $36.2 (scratch copy of `plant.py`) [D]. One post filled around the clock already takes 4.7 people.
- (1 Jan 2027 session) **Capture machines now have an expected cost.** With failures counted, a first large plant today is about $916 per net tonne (checker's variants $750-1,070), a mature plant on paper about $289, and by 2035 about $820 ($600-910). Earlier machine figures here are modeled costs without failures, or coarse ([machine note](../../machines_e20/README.md)).
