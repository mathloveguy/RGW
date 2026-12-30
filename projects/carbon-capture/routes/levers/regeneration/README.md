# Regeneration: what it costs to get the CO2 back out

31 December 2026. AI reading of published sources plus arithmetic. No measurement, quote or expert review.

## Answer

- **No row below documents a complete route cost.** All are per gross tonne, regeneration only; [options.csv](options.csv) lists what each leaves out.
- **No documented regeneration to pure CO2 costs less than about $13 per tonne** at $30/MWh and $3/GJ. That is this note's pricing of a National Academies solid-amine model. On the Academies' own cheaper steam price the same lines total $5.1–14, and their total with sorbent and contactor is $88–228. The full range here is $13 to over $300.
- **No option costs $1 or less.** Two reach about $2 or less and two more fall under $5. All four are AI scenarios with parts missing, not demonstrated processes.
- **Buying energy is enough to fail.** $5 buys 1.67 GJ of heat, or 73 kJ per mole of CO2 [D]. The carbonate and bicarbonate reactions need 118–178 kJ/mol; the Academies' amine case needs 150–210 in total (heats of adsorption alone are 40–90). At $30/MWh even perfect separation to pure CO2 costs $3.55 [D].
- **Collecting "free" sun usually costs more than buying energy.** Heat from flat-plate collectors costs $15.6/GJ [D], five times the purchase price.
- **Only two approaches escape the energy bill:** water-driven humidity swing, and consuming waste lime. The first gives dilute gas and needs a costly resin; the second is limited by handling and supply.
- **Waste-lime causticizing leaves the most room, but does not pass.** With every value favorable, regeneration, sorbent, contactor and liquid equipment add up to $10.0/t before land, staff and monitoring [D]. **This sum also assumes the free-hanging fabric contactor**, which the [contactor note](../contactor/README.md)'s check calls implausible until wind-tested. With rigid packing instead it is $11.4 at that note's low value and $20.3 at its central one. The $1.2 sorbent line also partly double-counts soda loss; counting drift as caustic soda ($0.35), the sum is about $9.1 with the low hanging fabric, $15.4 with the central one, and $10.6 or $19.4 with rigid packing (low or central) [D].

Tags: [S] read in an opened source, [D] derived in [regen.py](regen.py), [A] assumed, [N] from a sibling note, [U] unverified. Files: [all options](options.csv), [ledger](ledger.csv), [sources](sources.csv). Costs are per gross tonne at a 7.5% capital charge and 90% uptime, excluding contactor and sorbent. Dollar years are mixed.

## Table

"Own solar" charges the collecting hardware: flat plates for heat below 120 °C, solar power for the rest at $23.8–57.5/MWh [N, [cycle note](../../cycle/README.md)]. "Without energy" is the cost if energy were truly free, such as waste heat.

| Option | Product | Heat GJ, power kWh | Capital, $ per t/yr | Without energy | Bought energy | Own solar | Evidence |
|---|---|---|---:|---:|---:|---:|---|
| Humidity swing, favorable | 10% CO2 [A] | 0, 13 | 6 | 0.7 | **1.1** | 1.0–1.5 | AI scenario |
| Waste lime, in its own lagoon | calcite | 0, 2 | not priced | 2.0 | **2.0** | 2.0–2.1 | untested idea |
| Cold zeolite, heat only | variable | 1.4, 0 | not priced | – | 4.2 | 21.7 | AI scenario |
| Humidity swing, realistic water | 5% CO2 [A] | 0, 51 | 6 | 2.9 | **4.4** | 4.1–5.8 | isotherm data plus [A] |
| Waste lime, tank and filter, favorable | calcite | 0, 0 | 24 | 7.3 | **7.3** | 7.3 | AI scenario |
| Same, central | calcite | 0, 0 | 56 | 19.1 | **19.1** | 19.1 | AI scenario |
| Sodium bicarbonate, 60 °C air sweep | 3% CO2 | 3.9, 9 | 6 | 0.5 | 12.3 | 61 | AI scenario |
| Solid amine, steam and vacuum | pure | 3.4–4.8, – | 32–103 | 2.9–11.0 | **13–25** | 56–86 | model |
| Phenazine pH swing, energy only | pure | 0, 764–1,496 | not priced | – | 23–45 | 18–86 | lab, extrapolated |
| Magnesia loop | pure | 5.9–8.0, 83 | 24–72 | 3.1–9.2 | 23–36 | 44–141 | model |
| Manganese oxide electrode, energy only | in pure CO2 sweep | 0, 1,139 | not priced | – | 34 | 27–65 | lab |
| Hydrogen-recycling cell, energy only | >95% | 0, 2,361 | not priced | – | 71 | 56–136 | lab, single cell |
| Calcium loop (Carbon Engineering) | pure | 5.25, 112 | 368 | 42.6 | **62** | 80–133 | engineering study, pilot data |
| Lime loop, electric kiln | pure | 0, 1,466 | 229 | 29.0 | 73 | 64–113 | model |
| Bipolar membrane, air-type liquor | pure | 0, 2,444 | 637 | 236 | 310 | 294–377 | lab stack |

## Against $1, $2 and $5

- **Cheapest documented, pure CO2:** solid amine at $13–25. It misses $5 by a factor of 2.6 to 5. The sorbent it needs costs $14 or more on top [N].
- **Cheapest defensible, any product:** humidity swing at about $4.4. It misses $1 and $2, and takes most of a $5 budget. No source shows a steady 5% gas stream from it.
- **Lowest number on paper:** $1.1 for the favorable humidity swing. It assumes the reversible water limit and a 10% product.

## Notes by route

**1. Calcium loop.** From [Keith 2018](https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf), Tables 1–3 [S]: the calciner needs 5.25 GJ per tonne from air. Regeneration equipment is 46% of direct cost [D]. In $/t: pellet reactor 12.3, calciner and slaker 8.3, oxygen plant 6.1, filter 3.2, turbine 0.8, share of O&M 12.0 [D]. Even with free energy this is $43.

**2. Solid amines.** [NETL 2022](https://www.netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSorbentSystem_070822.pdf) quotes 3.4–4.8 GJ/t of heat and $2.6–8.5/t for the vacuum pump [S]. NETL itself assumes 4.3 GJ/t; literature values span 0.7–7.5 [S]. Climeworks authors [projected](https://www.frontiersin.org/articles/10.3389/fclim.2019.00010/full) 1,600 kWh of heat and 400 kWh of power [S]. I found no opened source with measured plant data; the Deutz and Bardow table could not be read.

**3. Electrochemistry.** A [bipolar-membrane stack](https://edepot.wur.nl/656521) on partly carbonated potassium solution, the kind an air contactor gives, measured 8.8 GJ/t at best, at 250 A/m² [S]. Pure bicarbonate feed, which air does not give, needs [3.65 GJ/t at 100 A/m² and 6.6 at 1,000](https://edepot.wur.nl/702989) [S]. A [hydrogen-recycling cell](https://edepot.wur.nl/528382) measured 8.5 GJ/t at 50 A/m² and 11.8 at 150 [S]. An [air-capture system model](https://dspace.library.uu.nl/handle/1874/422745) gets $757–860/t for the whole process with 3-year membranes, and $367 with membranes ten times cheaper [S, model]. [Jin 2022](https://www.nature.com/articles/s41467-022-29791-7.pdf) extrapolates 121–237 kJ/mol for air [S].
- Membranes at [$750 and $75/m²](https://pmc.ncbi.nlm.nih.gov/articles/PMC11331561/) [S, second-hand] and a 3-year life [A] cost $236/t at 250 A/m² and $59 at 1,000 [D]. The 2.5 electrons per CO2 behind this is [A]; the stack's best measured efficiency (0.48, at 1,000 A/m²) would give $197, and a 10-year life $85 [D]. Higher current density would probably lower the total; no air-liquor energy figure for it was read.
- **Against the [sorbent note](../sorbent/README.md)** ($30–55 power plus $30 membranes): its power is for pure bicarbonate, and its low end was measured at 100 A/m² while its membrane cost assumes 1,000 A/m² and one electron per CO2. The consistent bicarbonate case at 1,000 A/m² is about $79 [D]. For air liquor, $270–310 at 250 A/m² is better supported. **The sorbent note should be flagged.**
- Granting $100/m² membranes, ten years and the lowest reported energy still gives $20 [D], a scenario far beyond any model read.

**4. Oxide loops.** Data from [McQueen 2020](https://doi.org/10.1038/s41467-020-16510-3), retrieved through PubMed: 5.9–8.0 GJ/t for magnesia [S]. The kiln is cheap only because it is scaled to 64–180 Mt/yr. An electric lime kiln needs [1,151 kWh per tonne of lime](https://orbi.uliege.be/bitstream/2268/348969/1/Mitraki%20et%20al__manuscript%20lime.pdf) [S]. No Heirloom cost or energy data were found.

**5. Humidity swing.** Water, no heat. The [checked note](../../enrich/sorbent/README.md) gives 2.6 t (reversible) to 8.3 t of water per tonne. Dipping uses 100 t, or $29. Reported gas is only several thousand ppm; at 1% CO2, pushing it through a sink takes 257 kWh/t [D].

**6. Mild heat with an air sweep.** At 60 °C sodium bicarbonate can give at most about 3% CO2 [D on a recalled equilibrium, U]. With collectors as cheap as a lined pond ($7.91/m²) the cost would be about $2.0 [A, D]. No such collector or regenerator was found, and a potassium carbonate sorbent lost 40% of its capacity in 50 cycles [N].

## 7. Restoring the hydroxide with waste lime

**Chemistry.** Na2CO3 + Ca(OH)2 → 2 NaOH + CaCO3. Each tonne of CO2 needs 1.68 t of pure portlandite and makes 2.27 t of calcite [D].

**Conversion.** Pulp mills reach [about 80%](https://911metallurgist.com/wp-content/uploads/2015/09/Lime-Slaking.pdf) in concentrated liquor, and the limit rises as it is diluted [S]. Cooler liquor also favors conversion, but [Stolaroff 2006](https://www.cmu.edu/ceic/assets/docs/publications/phd-dissertations/2006/joshuah-stolaroff-phd-thesis-2006.pdf) calls the kinetics "prohibitively slow" without longer residence time [S].

**Speed at 25 °C.** The rate [tripled from 353 to 393 K](https://patents.google.com/patent/US7947239B2/en) [S, second-hand]. No conversion-versus-time data at 25 °C in soda were found. Extrapolating, is about 10 times slower than 90 °C, so a mill's 1.5–3 hours becomes 15–30 [D]. Against that, a [patent example](https://patents.google.com/patent/US9206140) uses two hours at 20 °C in 0.3 mol/L solution and claims 90–100% conversion [S]. Either way the tank is affordable.

**What costs money (central case, $/t).** Filtering (with filter capital) 8.5, moving lime 5.8, tank 2.7, soda lost 2.2 [D]. Filtration uses mine-tailings costs of [$2.25](https://papers.acg.uwa.edu.au/d/1008_38_Hogg/38_Hogg.pdf) and [$1.06](https://papers.acg.uwa.edu.au/d/702_28_Scola/28_Scola.pdf) per tonne of solids [S]; the lower one is for a mine 225,000 t/day in size, far larger than a carbide-lime site, and fine precipitated calcite may filter worse.

**Sodium.** Kraft mills limit washed mud to [0.3% Na2O](https://patents.google.com/patent/US10179972B2/en) [S]. That is 15 kg of soda per tonne of CO2. An unwashed filter cake would lose 76 kg, or $11 [D]. Washing water, and where its dilute soda goes, are not costed. Lime is priced at zero.

**Which wastes work**

| Waste | Tonnes per t CO2 | Moving it once, $/t CO2 |
|---|---:|---:|
| Acetylene-plant (carbide) lime, 82% Ca(OH)2 | 2.3 dry, 3.5 wet | 5.8 |
| Kiln dust | 4–12 | 6–20 |
| Steel slag, 5% free lime ([range 0–10%](https://www.mdpi.com/2076-3417/10/22/8210/html)) | 28 | 46 |
| Concrete fines | 36 | 59 |

**Supply.** Only carbide lime is rich enough: 5.7–8.5 Mt CO2/yr in China [N, [sink note](../../enrich/sink/README.md)]. Lime that would replace limestone in cement earns no net credit: the two are worth the same. Dumped slag may already be about 69% carbonated (a preprint; disputed by the sink note). Either can [remove most or all of the credit](../../evidence/wastelime/README.md) [N].

**Is it different from wetting the waste?** Not in carbon: same tonnes, same supply limit, same baseline problem. It differs in equipment.
- *Gains:* the film absorbs about five times faster than limewater, calcite forms in a tank rather than on the contactor, and 25 times less water circulates [D].
- *Costs:* filtration, washing and lost soda.
- If a contactor must be built, soda is worth it: a limewater film would need about $34/t of contactor instead of $6.8 [D]. If the lime can absorb where it lies, the contactor is unnecessary. The [challenge note](../../challenge/README.md) puts lime pools at $2.7 favorable and $58 central.

**Precedent.** Stolaroff 2006 cites a 2005 estimate of $8/t for carbonating slag and concrete waste with air [S, second-hand; original could not open]. A 2026 slag-and-soda process reports $252/t from air [U].

## 8. Thermodynamic minimum

| Product | kWh/t | At $30/MWh |
|---|---:|---:|
| 1% CO2 | 35 | $1.04 |
| 10% CO2 | 71 | $2.13 |
| 95% CO2 | 118 | $3.55 |
| Calcite from portlandite | none; releases 55 kJ/mol | 0 |

These cover the whole capture step from air, not regeneration alone.

## The experiment that would settle the cheap option

The best cost case pumps spent liquor through a lime lagoon in place, with no digging, tank or filter. It depends on permeability: a 10 m lagoon takes half a year at 10⁻⁵ m/s, 5 years at 10⁻⁶ and 50 at 10⁻⁷ [D]. Fine, freshly precipitated calcite may also clog it.

1. **Jar test, 25 °C:** carbide lime in partly carbonated 1–2 mol/L sodium solution, sampled from 0.5 to 24 hours. Pass: 90% conversion within 8 hours.
2. **Column test:** 1 m of the same lime, percolated until spent. Pass: permeability stays above 10⁻⁵ m/s.
3. **Rinse:** pass at 5 kg or less of soda left per tonne of CO2.

A pass would put soda and pumping at about $1–2. That is not a cost of a built system: lining, underdrain, rinsing and sodium leaking to groundwater are left out, and a new lined pad adds $8. It would not lift the supply limit or fix additionality.

## Weak points

- Electrochemical rows marked "energy only" omit cells and are too low.
- Amine capital comes from a model whose cost basis is not stated.
- Tank prices, lime use, moving cost and rinsing efficiency in route 7 are assumed. A new lined pad would add about $8/t.
- Several papers returned access errors; see [sources.csv](sources.csv).

Run `python3 -B regen.py`.

## Independent check (31 Dec 2026, second AI session)

**Held**
- Script reproduced all three CSVs exactly. Recomputed independently: $3.55/t minimum work, 73 kJ/mol, reaction heats, $15.6/GJ solar heat, membrane area and $236, stoichiometry (1.68 t portlandite), humidity swing $1.1 and $4.4.
- Keith Table 3 Nth-plant figures; NETL Exhibits 2-3 and 2-4; 8.8 GJ/t at 250 A/m²; $750 and $75/m² (still second-hand); 3-year membrane life is also the assumption of the Sabatino model.
- Supply of 5.7–8.5 Mt/y matches the sink note and is compatible with the waste-lime evidence note.
- No option passes as a complete route. Calcium loop $62 is consistent with Keith: the sibling's $48 omits O&M, power and turbine and uses $3.5 gas.

**Corrected**
- Hydrogen-recycling cell 5.6 GJ/t, $47 -> 8.5 GJ/t, $71: the primary paper (Shu 2020) contradicts the second-hand value.
- Favorable waste-lime causticizing $5.4 -> $7.3 and sum $8.0 -> $10.0: filter capital had been left out.
- "National Academies model, $13" -> this note's pricing of their equipment figures; their own steam price gives $5.1–14.
- "Amines need at least 150 kJ/mol" -> true of that case only.
- Exclusions now stated per row in options.csv and ledger.csv (energy-only rows omit all equipment).
- Sorbent cost on top of amines $36 -> $14 or more, matching the sorbent note's own correction.
- Bipolar rows unchanged; assumptions, sensitivities and the conflict with the sorbent note added.

**Could not check**
- Deutz and Bardow (no open full text found), Stolaroff 2005 (403), the 2026 slag-soda paper (403, not retried).
- Causticizing speed at 25 °C: still an extrapolation plus one patent statement. The other patent found runs at 100 °C.
- Lagoon permeability, clogging, washing to 0.1–0.3% Na2O, cycle-note solar prices.
- Summed contactor, sorbent and liquid-gear figures come from sibling notes; the sorbent line may slightly double-count soda loss.

**Did a conclusion change?** The headline did not: no option reaches $5 as a complete route. Two details did: favorable tank causticizing is now well above $5 by itself, and only the untested lagoon idea keeps waste lime under $5.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Lime pools, restated in 2025 dollars.** These replace the pool costs quoted in this note, whose pond prices mixed dollar years. Favorable unlined: $13-41 humid, $22-49 dry (was 13-35, 22-44). Favorable lined, humid: $113-166 (was 77-138). Central, unlined to lined: $124-398 humid, $268-542 dry (was 124-295, 268-439). The uptake needed for $10 and $5 stays at 163 and 511 t CO2/ha/y ([pools, later finding](../../pools/README.md#later-finding-dollar-basis-31-dec-2026)).
- **Oxide loops.** The complete route is now rebuilt all-in, central / best: magnesia $681 / 222, calcium with a gas kiln $421 / 186, calcium with an electric kiln $740 / 197 ([looping rebuild](../../replication/looping/README.md)). Partial carbonation raises kiln heat to about 6.1-7.1 GJ per tonne for calcium.
- **Lime pools (checked).** The $2.7 favorable and $58 central quoted from the challenge note are replaced by $13-44 favorable with no liner, $77-86 with the cheapest one, and $124-439 central ([pools note](../../pools/README.md)). Letting the lime absorb where it lies is therefore not shown to be cheap. The lime lagoon priced here is a different, still untested idea.
- **Settled figures.** Reconciled equipment and energy lines, central / best per net tonne: calcium loop, kiln and pellet equipment $50 / 46, left-out buildings and electrical gear $14 / 13, gas and power $27 / 20 ([calcium loop](../../replication/reconcile_machine/README.md)); amine heat $25 / 10.5, with the best case needing cheap, nearly carbon-free heat ([amine](../../replication/reconcile_amine/README.md)); waste-lime causticizer with buildings $33 / 9, plus lime handling and pad $21 / 18 ([resin and waste-lime film](../../replication/reconcile_lowest/README.md)). The complete waste-lime route is $219 central and $77 best ($64 without the pad), all-in.
- **Waste-lime favorable sum of $10.0.** It uses the contactor note's every-low value, $0.57 per tonne; that note's central value is $6.85, and its check doubts the hung-curtain design. The sum also overstates soda: the $1.2 sorbent line prices drift as KOH and includes a calcium-loop purge, on top of $0.71 lost in the cake. Drift as caustic soda is about $0.35, which removes about $0.85. The sum becomes about $9.1 with the low contactor, $15.4 with the central one and $19.4 with rigid packing at $10.9 [D]. All are partial sums. The [synthesis](../README.md) once put the complete route at $39 best and $104 central; see the settled figures above.
- **Humidity swing at $1.1-4.4.** This is below the water line alone in the [plant note](../../enrich/plant/README.md): $5 best, $49 central, $57 worst per net tonne. Water use is similar in the $4.4 case; the price differs ($0.29 against $0.50-4.78 per m³). The $1.1 case also uses only 2.6 t of water. At the plant note's prices the realistic row becomes about $6-42 [D]. Humidity swing therefore does not escape a large operating bill unless clean water is nearly free.
- **Carbonated share of dumped slag.** "About 69 %" is a model parameter, not a measurement of piles. It cannot hold for a 10 m pile in one year ([wastelime](../../evidence/wastelime/README.md)). Thin layers do carbonate; deep piles are unmeasured. The waste-lime route's credit is therefore uncertain, not shown to be lost.
- **Supply.** The 5.7-8.5 Mt CO2/y assumes 60 % of the lime is unused. Sources allow about 0 to over 20 Mt/y of unused lime in China, and at most 0.56 Mt/y was located ([carbide_sites](../../evidence/carbide_sites/README.md)). Treat it as illustrative.
- **Resin beside the humidity swing.** "$8.9/t or more" in the ledger becomes about $13 for a 5 % product ([enrich/plant](../../enrich/plant/README.md)) [D]. The regeneration costs themselves do not change.
