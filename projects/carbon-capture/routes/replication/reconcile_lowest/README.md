# The two lowest paper designs, reconciled

31 December 2026. **AI reconciliation of two AI models' desk estimates, corrected by a second AI session. Not an engineering estimate; no engineer, vendor or experiment has checked it.** Costs are 2025 US dollars per net tonne of CO2 at a 7.5% yearly capital charge. Tags: [S] read in an opened source, [N] from a sibling note, [D] computed by [`reconcile.py`](reconcile.py), [A] assumed.

## Findings

1. **The $39 should not be quoted.** It dumps slag for free and pairs $0.50 water with desert-dry air. With the slag haul charged, the humidity-swing resin costs **$56** at best; with water at a documented delivered price, **$100** [D].
2. **The waste-lime film costs $77 at best** [D]. It is the cheaper design wherever clean water costs more than about $2.6/m³ [D]. No large idle lime deposit is [verified](../../evidence/carbide_sites/README.md) [N].
3. **Central figures are $365 (resin) and $219 (film)** [D], against the study's 211 and 143 [N].
4. **Resin water is a floor, not a design value.** The 9 t per tonne of CO2 counts only vapor taken up. A soaked sheet needs about 40 t; the central case is then $535 [D].
5. **Neither reaches $5.** With burial and monitoring free (neither design compresses gas), the best cases are **$59 for the film (12 times $5)** and **$37 for the resin with cheap water (7 times), $81 with delivered water (16 times)** [D].

## Reconciled figures

| $ per net tonne [D] | Documented | Central | Best on paper |
|---|---:|---:|---:|
| Resin, capture only | 1,023 | 265 | 37 |
| **Resin, all-in** | **1,518** | **365** | **56** |
| Film on waste lime, capture only | 920 | 179 | 64 |
| **Film on waste lime, all-in** | **1,068** | **219** | **77** |

"Capture only" leaves out storage, monitoring, separate owner's costs and decommissioning, but keeps the film's lined pad.

## Bridge: resin (capture only)

Gap is replication minus study [D from N]. [bridge.csv](bridge.csv) has every row.

| Row | Central: study / rep / gap / **ruled** | Best: study / rep / gap / **ruled** |
|---|---|---|
| Sorbent and forming | 58 / 101 / +43 / **123** | 17 / 4 / -13 / **17** |
| Contactor structure | 11 / 23 / +12 / **23** | 4 / 8 / +3 / **4** |
| Water | 45 / 13 / -32 / **45** | 5 / 3 / -2 / **5** |
| Labor and upkeep | 12 / 31 / +20 / **21** | 6 / 8 / +2 / **6** |
| Ducts, power, tax, interest | 9 / 5 / -4 / **14** | 3 / 0 / -2 / **3** |
| Net-to-gross | 14 / 31 / +17 / **40** | 1 / 1 / 0 / **2** |
| **Total** | **148 / 203 / +55 / 265** | **36 / 23 / -12 / 37** |

## Bridge: film on waste lime (capture only)

| Row | Central: study / rep / gap / **ruled** | Best: study / rep / gap / **ruled** |
|---|---|---|
| Contactor | 14 / 26 / +11 / **26** | 13 / 26 / +13 / **13** |
| Causticizer; buildings, transformer, other | 6 / 33 / +27 / **33** | 4 / 17 / +14 / **9** |
| Lime handling; lined pad | 28 / 15 / -13 / **21** | 18 / 0 / -18 / **18** |
| Tax and insurance | 0 / 0 / 0 / **16** | 0 / 0 / 0 / **2** |
| Sorbent, power, water, labor, interest | 33 / 35 / +1 / **41** | 17 / 17 / 0 / **17** |
| Price year | 0 / -6 / -6 / **0** | 0 / -8 / -8 / **0** |
| Net-to-gross, with additionality | 25 / 11 / -14 / **42** | 4 / 3 / -2 / **5** |
| **Total** | **107 / 114 / +7 / 179** | **56 / 55 / 0 / 64** |

The near agreement is luck.

## Rulings: resin

Main source: a moisture-swing [cost study](https://arxiv.org/pdf/2508.02650), a preprint.

**Water.** Three quantities are in play:

| t water per t CO2 | What it is |
|---:|---|
| 9 | Vapor a fiber takes up between 15% and 80% humidity [N]. Nozzles would have to dose exactly this; nobody has shown it |
| about 40 | A sheet holding about 0.87 g/g after draining (Figure S4B, read off the plot) [S], at 0.47-0.50 mol/kg [N, D] |
| about 100 | Bead packets dipped in a pond, 3 g/g at 0.675 mol/kg: a model value from a lab weighing, not a field measurement [S, D] |

This design uses sheets, so 40, not 100, is its wet case. A [vacuum version](https://arxiv.org/pdf/2606.26438) models 1.4-3.5 t [S].

**Water price.** $4.78/m³ is desalinated water delivered to a dry Chilean mine; $0.50 assumes a coast, where the 15% humidity behind the resin's capacity is unlikely [N]. Salty water deactivates the resin [N]. Best case all-in: $56 at $0.50, $61 at $1, $100 at $4.78; soaked sheet, $73 to $264 [D].

**Price and life.** The preprint ranges over $7-100/kg and assumes 5 years, or 10 in its aspirational case [S]. Central takes $20 and 3 years [A]; at $7 it is $280 [D]. Best keeps $4.6/kg, doubled from a customs average for all ion-exchange resins, and 5 years [N]. No source shows them together. Outdoors in an algae pond, capacity fell to [about 10% after 302 days](https://arxiv.org/pdf/2508.04547), 35% after cleaning [S].

**Structure, per kg of resin held** [D]. Central $20, best $4.5 with indirects. The preprint's direct equipment is about $118 practical and $8 aspirational. Best is therefore below the cheapest published figure.

**Storage.** The gas leaves at 2-5% CO2, wet, and is blown through a covered slag heap in a closed loop taking up 85% per pass [A in N]. No test at 1-5% CO2 on real tailings was found; at 10%, about 65% was kept early on [N]. Pipes and cover were priced. Moving slag was free in the best case, which breaks the [haul ruling](../../challenge/README.md). It is now $1.31 per tonne of slag in every case [N], adding $15 at best [D].

**Outside check.** The preprint's aspirational $51 into solution, before storage [S], looks low: Table S9 charges $0.78 per tonne for replacement resin, but Table S7's quantity at the lowest price gives $5.5 [D].

## Rulings: film on waste lime

Contactor and causticizer come from [Keith et al. 2018](https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf).

- **Contactor.** Central takes the published fan contactor, estimated with a cooling-tower vendor, with 82 kWh/t [S]. Wind cassettes, never built, belong only in best.
- **Left-out block.** Buildings, a half share of other equipment and transformer (a quarter in best) are added [A]. Indirects and contingency multiply only included lines, so nothing is counted twice.
- **Causticizer.** Central uses the pellet reactor and fines filter; best the study's tank and filter. Waste lime has been run in neither.
- **Filtering.** Only about 10% of calcium leaves a pellet reactor as fines [S]. With lime residue, 29% of solids need filtering, not all [D].
- **Handling.** Lime is priced at zero, but moving it is charged: $1.64 per tonne central, $0.50 best for a plant on the yard [N]. At $1.31, best is $83 [D].
- **Pad.** The $8/t liner is assumed. Without it: $203 central, $64 best [D].
- **Additionality.** 31% documented, 85% central, 95% best counts [N]. The 95% has no field support. Lime that would replace limestone in cement counts for nothing [N].

## Same treatment as the hydroxide machine?

Compared with [reconcile_machine](../reconcile_machine/README.md):

- **Same:** 2% tax and insurance and 8.45% construction interest in central, 20% owner's costs on published equipment, registry fees.
- **Different:** the resin's best case carries owner's costs and contingency inside its equipment lines, so its capture-only figure includes them. Its first resin fill bears no tax, interest or owner's costs.

## What the study should quote

- **Summary sentence:** "The lowest paper designs cost about $55 to $100 per net tonne for the resin, depending on the price of clean water in desert-dry air, and about $77 for the waste-lime film; central values are about $365 and $220, and no source shows the best-case values together."
- **Routes table:** resin **1,520 / 365 / 56 (100 at delivered water)**; film **1,070 / 220 / 77**.

## The all-levers stack on reconciled lines

*Added later on 31 December 2026; checked below.*

The [levers note](../../levers/README.md) reached $7.3 by pulling every lever for the film at once. On the reconciled lines the same levers give **$19.6** [D].

| Lever | Standing | Alone, from $81.7 [D] |
|---|---|---:|
| Unlined lagoon replaces tank, filter and pad | Assumed, untested | 55.7 |
| Lowest contactor cost | Some published part prices; never built | 57.8 |
| Staff of 5 per Mt/yr | Assumed; needs a crew shared between sites | 77.2 |
| No natural carbonation | Assumed; evidence points the other way | 77.6 |
| $0.27 registry levy | Published price, no usable method | 77.7 |
| Free water | Assumed | 79.2 |

No lever is measured. The start is $81.7, not $77, because one 0.15 Mt/yr site pays more for monitoring ([ancillary rebuild](../ancillary/README.md)).

- **Levers with any published support** (levy, contactor): **$53.8**; levy alone, $77.7 [D].
- **Deciding line:** buildings, transformer and other equipment, missing from the original. With their tax, interest and owner's costs they add $8.1, above $5 alone; their share is assumed [A].
- **Above $10:** no single line decides. Without that plant the stack is $11.5; without monitoring too, $8.4 [D].
- **With the lagoon lined:** $32.2 [D].

**$7.3 should no longer be quoted**, except as superseded.

### Independent check of the all-levers stack (31 Dec 2026, second AI session)

Every lever in the original stack is applied once, to the matching line. CSVs reproduced byte for byte; the hand sum gives $19.6, and $32.2 and $53.8 follow. Monitoring at 0.15 Mt a year ($3.0 gross with the levy) is interpolated correctly.

- **Read $19.6 with its condition.** It also drops the lined pad that this reconciliation judged necessary. With the pad: **$32**.
- Keeping the natural-carbonation debit: $20.6 unlined, $33.9 lined [D].
- The $0.27 levy has no usable method, so $53.8 is generous; the contactor alone gives $57.8.
- Lime is moved at about the study's lower handling rate; charging a $1.31 haul would add about $3 [D].

No combination of levers with published support reaches $20, let alone $10. Do not quote $7.3.

## What neither model can settle

Whether a sheet can release gas on 10 t of water; resin price and outdoor life; installed contactor costs; slag uptake from 2-5% CO2; how much lime is truly idle.

Run `python3 -B reconcile.py`; it writes [bridge.csv](bridge.csv), [quote.csv](quote.csv) and [ledger.csv](ledger.csv) (rows for the merged ledger). Sources: [sources.csv](sources.csv).

## Independent check (31 Dec 2026, second AI session)

**Confirmed:** both CSVs reproduced before editing; bridge rows sum to their gaps within rounding; no study and replication figures were swapped.

**Corrected (all-in, documented / central / best):** resin 1,832 / 333 / 41 to 1,518 / 365 / 56; film 1,093 / 227 / 77 to 1,068 / 219 / 77. Causes: slag haul charged; owner's costs and decommissioning added to the central resin plant; documented water 100 t to 40 t; filtering after the pellet reactor cut. "Measured 100 t" is now a model value.

**Not checked:** sibling figures for monitoring, cover and price indices.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Capture machines now have an expected cost.** With failures counted, a first large plant today is about $916 per net tonne (checker's variants $750-1,070), a mature plant on paper about $289, and by 2035 about $820 ($600-910). Earlier machine figures here are modeled costs without failures, or coarse ([machine note](../../machines_e20/README.md)).
- (1 Jan 2027 session) **Idle waste lime searched.** Three desk searches (68 candidates, 21 countries; corrected 1 January 2027 from two searches, 50 candidates, 17 countries) found no documented stock that is both idle and reactive, and no site at or below an expected $100; waste-lime heaps remain a paper case. This does not prove none exists ([idle-lime search](../../idle_lime_e20/README.md)).
