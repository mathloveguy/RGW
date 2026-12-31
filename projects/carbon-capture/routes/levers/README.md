# Engineered air capture: all the levers in one stack

31 December 2026. An AI synthesis of AI calculations, most resting on assumptions. No measurement, vendor quote or expert review; a second AI session checked and corrected this synthesis (see the end). Notes combined: [contactor](contactor/README.md), [sorbent](sorbent/README.md), [regeneration](regeneration/README.md), [operations](operations/README.md), [learning](learning/README.md), and the [plant](../enrich/plant/README.md), [ancillary](../ancillary/README.md), [monitoring](../mrv/README.md) and [claims](../claims/README.md) notes.

## Answer

- **No engineered route comes near $5 per net tonne.** The lowest stacks are about **$35 and $39**, seven to eight times too high. They are scenarios, not demonstrated costs.
- **Two families are close at the bottom.** Humidity-swing resin feeding a mineral sink reaches $35, but only with water at $0.50/m³ at a site dry enough to load the resin: at $1 it is $40, and at the $4.78 delivered to a Chilean mine it is $77. Hydroxide film with waste lime reaches $39 on rigid packing ($32 with hung curtains, implausible until tested), and only if the lime deposit is additional. Take **about $40 as the lowest defensible figure.**
- **Compressing and burying the CO2 rules out the other two.** In these stacks compression, transport and storage cost $14-18 at best. Even a bare compressor plus the lowest storage figure ([ancillary](../ancillary/README.md)) is above $5.
- **Pulling every lever at once still fails.** The waste-lime route falls to $7.3 only with an untested lagoon, every low contactor value, free water, almost no staff, a cheap registry levy and no natural carbonation.
- **Learning does not rescue it.** A stack treated as a floor never reaches $5, by definition. With no floor, $5 needs 18 billion tonnes even at 20% per doubling.

## The stack by family

$ per net tonne at a 7.5% yearly capital charge, storage class A. Every column is [D] on inputs that are partly [A].

- *Documented* uses the least favorable published value, or a published mature-plant design.
- *Central* is the notes' middle case.
- *Best* is the lowest value I would defend line by line. It is not a forecast. Contactors in (a), (b) and (d) are rigid packing, as the contactor check prefers.

| Line | (a) Hydroxide, calcium loop, saline: doc / central / best | (b) Solid amine, saline: doc / central / best | (c) Humidity swing, mineral sink: doc / central / best | (d) Hydroxide, waste lime: doc / central / best |
|---|---:|---:|---:|---:|
| Contactor, fans or wind | 26 / 13 / 10 | 306* / 29 / 11 | 17 / 8.8 / 3.1 | 84 / 15 / 11 |
| Sorbent | 1.8 / 1.7 / 1.2 | 290 / 79 / 15 | 647 / 59 / 17 | 49 / 3.4 / 1.2 |
| Regeneration | 66 / 55 / 51 | 103 / 21 / 13 | 4.5 / 5.0 / 0.6 | 64 / 22 / 7.1 |
| Water [A] in b, central (a), (d) | in O&M / 5.2 / 2.4 | in * / 1.8 / 0 | 57 / 49 / 5.0 | 85 / 6.1 / 2.6 |
| O&M, labor, tax, insurance | 46 / 27 / 17 | 119 / 39 / 8.3 | 41 / 14 / 4.3 | 214 / 26 / 8.1 |
| Land | 0.7 / 0.1 / 0.1 | 0.7 / 0.1 / 0.1 | 0.3 / 0.2 / 0.2** | 2.1 / 0.2 / 0.1 |
| Compression | 25 / 20 / 16 | 7.8* / 16 / 12 | none | none |
| Transport, storage or sink placement | 22 / 12 / 2.8 | 17 / 8.9 / 2.1 | 371 / 45 / 1.5 | 22 / 7.7 / 1.9 [A] |
| Monitoring and registry | 4.7 / 2.7 / 1.8 | 4.7 / 2.7 / 1.8 | 27 / 9.9 / 2.5 | 45 / 12 / 2.6 |
| Owner's costs, contingency | 11 / 14 / 10 | in * / 18 / 5.4 | inside lines | 60 / 11 / 4.7 |
| Decommissioning [A] | 1.8 / 1.6 / 0.7 | 4.0 / 1.3 / 0.3 | in ** | 3.7 / 0.8 / 0.2 |
| **Total** | **205 / 152 / 113** | **852 / 217 / 70** | **1,164 / 191 / 35** | **629 / 104 / 39** |
| Total at 5% | 178 / 128 / 93 | 801 / 197 / 61 | 1,126 / 185 / 32 | 580 / 94 / 34 |
| Total at 12.5% | 259 / 200 / 153 | 955 / 257 / 87 | 1,226 / 201 / 39 | 726 / 126 / 51 |
| Net factor | 0.85 / 0.90 / 0.97 | 0.85 / 0.90 / 0.97 | 0.80 / 0.91 / 0.97 | 0.26 / 0.77 / 0.92 |

\* Documented (b) is NETL's purchased-power plant (Case 0B-EB): capital, with compressors, in the contactor line; fans 2,156 and boiler 1,453 kWh/t at $60/MWh; only compression power on the compression line. ** Land and decommissioning together. Sources, tags and shares: [waterfall.csv](waterfall.csv).

## What could not simply be added

1. **Contactors are not interchangeable.** The $0.69/m² hung curtain cannot be sealed for vacuum or humidity release. Family (b) gets rigid cassettes plus a sealed chamber; (c) keeps the plant note's own enclosure. The (b) chamber hardware is priced from a lidded pit, **not a vacuum vessel**, so (b) central and best are not yet one buildable plant.
2. **The kiln's own CO2.** The calcium loop also captures fuel CO2, so compression and storage handle 1.30 t per tonne from air (Keith's ratio, in `regen.py`). The $62 regeneration figure leaves this out.
3. **O&M appeared twice.** Keith's O&M share moved from regeneration to the O&M line. The contactor note's maintenance was dropped where a percentage of capital is charged.
4. **Soda loss.** The regeneration note's $10.0 sum adds a hydroxide sorbent line to causticizing that already charges soda left in the solids. The overlap is small (the calcium purge); drift and cake soda are different losses. Here (d) charges each once.
5. **Contingency.** Keith's capital already holds it, so only 20% owner's costs were added. NETL's total and family (c) already hold both.
6. **Lines no note covers [A]:** water price (the 4.7 t/t is [Keith 2018](https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf), at 20 °C and 64% humidity [S]), steam loss, dumping the filter cake, decommissioning (5-10% of plant cost).
7. **Heat at $3/GJ with a 0.97 net factor means waste or low-carbon heat.** If a gas boiler supplies family (b), its best case is $91, not $70 [D].
8. **Additionality in (d).** The share counted as additional is 0.95 best, 0.85 central and 0.31 documented (69% natural carbonation, a disputed model value). Lime that would replace limestone in cement earns nothing.

Dollar years are mixed and not escalated, which flatters the totals. NETL's plant figures (2019 dollars) include compression; NETL's own cost for that case, with a cheap $0.20/kg sorbent and utility finance, is $475 per tonne.

## From today's price to the best stack

The $516 average is a disclosed **price**, mostly for undelivered tonnes, and nobody has published its breakdown. The first step is therefore an unexplained difference between a price and a model, not a saving. Steps follow a fixed order, contactor to net factor; another order would shift dollars between the net factor and the rest.

| Step, $/net t | (a) | (b) | (c) | (d) | Evidence for the end value |
|---|---:|---:|---:|---:|---|
| Price today | 516 | 516 | 516 | 516 | disclosed price |
| To documented stack | -311 | +336 | +648 | +113 | not attributable |
| Contactor | -14 | -293 | -13 | -46 | AI calculation on published prices |
| Sorbent | -0.3 | -273 | -626 | -45 | (a) pilot drift; others assumed price and life |
| Regeneration | -7 | -87 | -4 | -39 | engineering model; (d) AI scenario |
| Water | +3 | 0 | -51 | -76 | assumption |
| O&M and labor | -26 | -109 | -36 | -185 | model rates moved from other plant types |
| Land | -0.5 | -0.5 | -0.1 | -2 | assumption |
| Compression, transport, storage | -26 | -9 | -369 | -16 | model; sink assumed |
| Monitoring | -3 | -3 | -24 | -35 | published fees |
| Owner's costs, decommissioning | -1 | +2 | 0 | -47 | assumption |
| Net factor | -16 | -10 | -7 | -98 | assumption |
| **Best stack** | **113** | **70** | **35** | **39** | |
| **Gap to $5** | **108** | **65** | **30** | **34** | |

**No step ends in a value measured at an operating plant.** The closest is hydroxide drift, from a pilot.

## What each line would need for $5

Rule 1 shrinks every line of the best stack by the same factor (6.9 for c, 7.9 for d). Rule 2 gives every line an equal share. Families (a) and (b), with factors of 23 and 14, are in [targets.csv](targets.csv). "Documented" is the lowest published figure, on the best case's net factor. The gap is documented ÷ target.

| Line, $/net t | Documented | Best stack | Target, rule 1 / 2 | Gap, rule 1 / 2 |
|---|---:|---:|---:|---:|
| (c) sorbent | 59 | 17 | 2.5 / 0.62 | 23x / 94x |
| (c) water | 43 | 5.0 | 0.72 / 0.62 | 59x / 68x |
| (c) O&M, labor | 28 | 4.3 | 0.63 / 0.62 | 45x / 45x |
| (c) enclosure | 8.3 | 3.1 | 0.45 / 0.62 | 18x / 13x |
| (c) monitoring | 8.6 | 2.5 | 0.36 / 0.62 | 24x / 14x |
| (c) sink cover | 29 | 1.5 | 0.22 / 0.62 | 129x / 46x |
| (d) contactor | 21 | 11 | 1.4 / 0.50 | 16x / 43x |
| (d) regeneration | 18 | 7.1 | 0.91 / 0.50 | 20x / 37x |
| (d) O&M, labor | 29 | 8.1 | 1.0 / 0.50 | 29x / 59x |
| (d) monitoring | 9.0 | 2.6 | 0.33 / 0.50 | 27x / 18x |
| (d) sorbent | 2.8 | 1.2 | 0.15 / 0.50 | 19x / 6x |
| (d) water; cake; owner's costs | none | 2.6; 1.9; 4.7 | 0.32; 0.24; 0.60 / 0.50 each | |

**Limits no engineering can cross** (dollar values depend on the stated price):

| Limit | Amount per tonne | Dollars |
|---|---:|---:|
| Separation to pure CO2 / 10% / 1% | 118 / 71 / 35 kWh | 3.5 / 2.1 / 1.1 at $30/MWh |
| Compression to 15 MPa | 78 kWh | 2.3 |
| Air holding one tonne | 1.32 million m³ | $5 allows $3.8 per million m³ |
| Heat to split calcium carbonate | 4.0 GJ | 12 at $3/GJ |
| Heat to split bicarbonate / amine case | 2.7 / 3.4 GJ | 8.0 / 10.2 |
| Water, ideal humidity swing at 30% humidity | 2.6 t | 1.3 at $0.50/m³ |
| Pure slaked lime in, calcite out | 1.68 t, 2.27 t | 1.6 to move wet waste lime once; 331 if quicklime is bought |

Separation work is not a purchase when dry air or lime supplies it. That is why only (c) and (d) escape the energy bill.

## Learning

Start $516 at 10,000 t [A]. Cells give doublings; cumulative tonnes; spending above $5 per tonne. All [D]. Published rates for whole air-capture systems are 5-10%.

| Goal | 10% | 15% | 20% |
|---|---|---|---|
| (a) $113, no floor | 14; 0.21 Gt; $28 bn | 9.3; 6.4 Mt; $0.9 bn | 6.8; 1.1 Mt; $0.17 bn |
| (b) $70, no floor | 19; 5.3 Gt; $410 bn | 12; 51 Mt; $4.4 bn | 9.0; 5 Mt; $0.5 bn |
| (c) $35, no floor | 26; 530 Gt; $19 tn | 17; 1 Gt; $41 bn | 12; 44 Mt; $2 bn |
| (d) $39, no floor | 24; 230 Gt; $9 tn | 16; 0.59 Gt; $27 bn | 12; 30 Mt; $1.6 bn |
| $5, no floor | 44; 1.8×10⁸ Gt; $1.6×10¹⁷ | 28.5; 3,900 Gt; $5.9 tn | 20.8; 18 Gt; $43 bn |
| $5, floor at the stack | never | never | never |

If the stack is itself the floor, getting within 10% of it is far slower: at 20% it takes 0.7 Gt for (a), 4 Gt for (b), 46 Gt for (c) and 30 Gt for (d), with $0.1-1.6 trillion spent above $5. The 10% and 15% rows are in [targets.csv](targets.csv).

For (d), 30 Mt is 4-5 years of the Chinese carbide lime the [sink note](../enrich/sink/README.md) counts as unused (5.7-8.5 Mt CO2/yr; the unused share is [unsettled](../evidence/wastelime/README.md)). No large idle deposit has been [verified](../evidence/carbide_sites/README.md).

## Research levers, by dollars

Savings are from the (d) stack of $39.3 or the (c) stack of $34.5. They overlap, so do not add them.

| Lever | $/t | Evidence now | Cheapest test |
|---|---:|---|---|
| Is the waste lime additional? (d) | +81 at risk | very weak, disputed | Core one old pile; carbonate by depth |
| Resin cycles per day, doubled (c) | -11 | one outdoor rate, into liquid | 3-month chamber test, about $40k [A] |
| Percolate liquor through a lime lagoon (d) | -9 | untested idea | Jar and 1 m column tests |
| Contactor at every low value (d); hung curtains alone save $8 | -16 | no built analog | Wind test of 1 × 5 m wet sheets at 10-20 mm |
| Resin life 5 to 10 years (c) | -8 | 10% capacity left after 302 days in an algae pond | 6-12 months of algae-free cycling |
| Resin price halved (c) | -7 | one listing and trade averages | Supplier quote for bulk resin or fiber |
| Shared crew, 5 people per Mt (d) | -2.7 | no air-capture example | Staffing records from tailings or lagoon operators |
| Water use halved (c); free water (d) | -2.6 each | assumed | Metered fog release; site water quote |
| $0.23 levy instead of Puro's (d) | -1.6 | no durable method at that price | Ask registries for a metered-plant quote |

(c) figures come from the plant note's [sensitivity table](../enrich/plant/sensitivity.csv).

## What would have to be invented

Scaling the present designs does not get there. $5 needs all of these together:

1. An air contactor near $0.1 per m² of surface, installed, that lasts about ten years wet and outdoors. The central estimate for rigid packing is $2.3; hung curtains, $0.69, are implausible until tested.
2. For (c), a sorbent costing $0.6-2.5 per tonne. For (d), regeneration that moves no solids.
3. A plant running without a resident crew, and monitoring near $0.4 per tonne.
4. For (d), a large alkaline deposit that is unused, unwanted and not already carbonating.

For comparison, estimates for storing concentrated biogenic CO2 run about [$45-75](../biogenic/README.md), and the [earlier air study](../../AIR.md) modeled $639-1,271.

## Where the notes disagree

- **Bipolar membranes.** The sorbent note's $30-55 power is for pure bicarbonate feed. The regeneration note's $270-310 applies to air liquor. No family here uses them.
- **Hung curtains.** The regeneration note's $10.0 waste-lime sum uses the contactor's every-low $0.57/t; the contactor check doubts that design even at $6.9.
- **Humidity-swing water.** The regeneration note prices the whole step at $1.1-4.4. The plant note finds water alone at $5-49, mainly because delivered clean water costs far more.
- **Operations.** The 1.41% solar rate fits only dry, static plant. All four handle liquid, mist or machinery, so it is not used. NETL's rate is from its purchased-power case, $101/t: 5.8% of overnight cost (7.2% of plant cost), used in (b) and (d) documented.
- **Stale figure.** The sink note still quotes $24 for the family (c) plant; the checked value is $35.

## Weakest points

- The (d) stack is new here. Wash water, soda disposal, leachate and agitation are unpriced, so $39 is probably low. Its 2% O&M rate may already hold some labor that the crew line adds again (up to $3.5).
- Dense wet fiber packs in (c) have not been tested for sticking or fouling either.
- (b) best uses a raw-material floor price for amine and wind instead of fans. (b) central assumes 82 kWh/t for fans, borrowed from a liquid contactor; NETL's solid-sorbent design uses about 2,100 and a developer projects 400.
- (c) best also applies a sink capacity measured at 20% CO2 to 5% gas.

Files: [stack and waterfall](waterfall.csv), [targets](targets.csv), [ledger](ledger.csv). The check opened Keith 2018 and NETL's 2022 sorbent study. Run `python3 -B waterfall.py`.

## Independent check (31 Dec 2026, second AI session)

An AI check by a different model, not expert review.

**Held**
- `waterfall.py` regenerated the CSVs byte for byte before changes.
- Family (c) matches the plant note's checked ledger lines. Mature-plant values in (a), and the regeneration, ancillary and monitoring inputs, match their checked notes.
- Compression and burial alone exceed $5. Doublings and tonnes at 10, 15 and 20% match the learning note.
- The $516 figure is labelled as a price and its difference from a model is not claimed as a saving.
- Conflicts: the $10.0 waste-lime sum does use the contactor's every-low $0.57; the plant's water line alone ($5-57) does exceed the regeneration note's $1.1-4.4 humidity step; the sink note still quotes $24 where the checked plant value is $35.

**Corrected (old -> new)**
- (b) documented 1,017 -> 852. It used NETL's gas-turbine case (Case 0B, $452M, which also captures flue gas and makes its own power) and then added purchased power, heat and compression. Now Case 0B-EB ($174.7M): fans 400 -> 2,156 kWh/t, boiler 1,453 kWh/t, O&M $196 -> $101, compression power only.
- (b) central 207 -> 217: NETL O&M rate 4.3 -> 5.8%.
- (a) best 107 -> 113 and (d) best 32 -> 39: hung curtains, which the contactor check calls implausible until tested -> rigid packing.
- "Lowest defensible about $35" -> about $40; the $35 water condition is now stated.
- "Soda loss counted twice" -> small overlap only. Hydroxide water "recalled" -> read in Keith 2018. "Unknown whether NETL includes compression" -> it does.
- "Learning: if the stack is a floor, never" -> marked as true by definition.

**Could not check or not fixed**
- No vacuum-tight chamber price for (b); no cost for drift control on an open wet contactor, so (d) sorbent drift (a fan-contactor pilot value) is favorable.
- (d) water uses a fan-contactor ratio; a wind contactor may evaporate more. Crew, cake dumping, decommissioning and owner's costs for (d) are assumptions without a source. No registry methodology for waste-lime causticizing was checked.
- Keith's capital table, the resin and curtain prices and the registry fee schedules were not reopened.

**Did a conclusion change?** Not the main one: no family passes $5. The ordering at the bottom changed slightly: (d) no longer ties or beats (c). My best figure for the lowest defensible stack is **about $40 per net tonne** (range $35-77 on water price alone in (c)), eight times the target. Nothing in it is demonstrated.

Later change, same day: (d) documented O&M rate 5.3% (NETL gas-turbine case) -> 5.8% of overnight cost (purchased-power case; 7.2% of plant cost): (d) documented total 620 -> 629. No other total moves.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **All levers at once.** The $7.3 is withdrawn. On the reconciled lines the same levers give $19.6 per net tonne with an untested, unlined lagoon and $32 with the lined pad, or $20.6 and $33.9 with the natural-carbonation debit kept ([all-levers rerun](../replication/reconcile_lowest/README.md#the-all-levers-stack-on-reconciled-lines)). With only the levers that have any published support it is $53.8. No lever has been measured. The statement that pulling every lever still fails is stronger.
- **Settled figures (these replace every machine total in this note and in the bullets below).** The stacks were rebuilt by a second model and reconciled line by line ([calcium loop](../replication/reconcile_machine/README.md); [amine](../replication/reconcile_amine/README.md); [resin and waste-lime film](../replication/reconcile_lowest/README.md)). In 2025 dollars, all-in, documented / central / best: calcium loop 390 / 249 / 184, solid amine 1,020 / 371 / 165, resin 1,518 / 365 / 56, waste-lime film 1,068 / 219 / 77. They replace the totals here, the roadmap's older ones and the dollar-year restatement (267 / 198 / 150, 1,020 / 279 / 90, 1,290 / 211 / 39, 831 / 143 / 67). Both models had left out equipment that the published plants include.
- **What this changes.** No machine that avoids scarce waste reaches $100 on defended inputs. With compression, storage and monitoring free, the best cases are $135-142 for the amine and the calcium loop, $59 for the film and $37-81 for the resin, depending on water. That replaces $33-88 and $35-115. After-capture costs were also rebuilt ([after-capture rebuild](../replication/ancillary/README.md)); using them would add about $11 (4-11) to the machine totals.
- (1 Jan 2027 session) **Capture machines now have an expected cost.** With failures counted, a first large plant today is about $916 per net tonne (checker's variants $750-1,070), a mature plant on paper about $289, and by 2035 about $820 ($600-910). Earlier machine figures here are modeled costs without failures, or coarse ([machine note](../machines_e20/README.md)).
