# Quarry fines dosed into rivers: a blind rebuild

**A blind rebuild by one AI session, checked and corrected by a second. Desk work only: no sample, measurement, site or expert review.** [`frozen.csv`](frozen.csv) was written before anything under `routes/` was opened; "reconciled" and "checked" figures came later. Money is 2025 USD per net tonne of CO2. Tags: [S] source opened, [D] derived, [A] assumed, [U] unverified.

## Answer

| Case | Study | Frozen | Reconciled | Checked [D on A] |
|---|---:|---:|---:|---:|
| Favorable, free fines | 10 (high 67) | 34 | 39 | **25-43** |
| Central | none | 1,535 | about 680 | **no honest central; about 470-810** |
| Documented-worst | none | net source | net source | **net source** |

**No case reaches $5**, at any dissolved share or haul distance [D]. With every share set to 1, free ready-fine material, no haul and the $2 fee level of a 1 Mt/y project, the model still gives $12 [D].

## The model

`air CO2 per t fines = 0.4396 x purity x share dissolved x carbonic-acid share x share kept in river x (2 eta - 1)`, minus emissions from grinding, haul and handling. With eta 0.84 [S], one mole of dissolved CaCO3 keeps 0.68 mol of CO2 [D].

| Input (worst / central / best) | Values | Tag |
|---|---|---|
| Share dissolved | 0.30 / 0.55 / 0.90 | A; lakes measured 32-62 % [S, DFO] |
| Carbonic-acid share | 0.30 / 0.70 / 0.95 | A |
| Kept in river | 0.70 / 0.90 / 0.98 | A |
| Grinding, GJ/t (reconciled central 0.15, favorable 0.11) | 1.0 / 0.5 / 0.07 | A |

All inputs: [`inputs.csv`](inputs.csv). Frozen net removal per tonne of fines is -0.17 / 0.036 / 0.25 t [D].

## Is it removal from air?

- **Mostly it is less outgassing.** In a river that stays supersaturated with CO2, no CO2 enters from the air. Limestone converts CO2 that would have escaped. That CO2 came largely from recent plant and soil respiration [U], so keeping it is equivalent in effect to removal. Isometric counts exported carbon above the river's baseline [S].
- **Consequence.** On the net-flux reading, the count is 0.68-0.695 mol per mol. On a strict reading (only CO2 crossing from air to water), it is zero in such a river and no cost exists.
- **At sea,** about 0.32 of the 2 mol of bicarbonate carbon returns to the air; the 0.68 already deducts this [D]. Storage is class A (over 1,000 years [S, Isometric]) for the dissolved share that arrives. Carbonate that precipitates again returns its CO2.
- **Strong acid.** Limestone dissolved by sulfuric or nitric acid takes up nothing and releases rock CO2 in the river. If that acid would otherwise have reached the sea, the added alkalinity prevents a sea release, for the same net 0.68 (0.34 if 80 % of the exchange occurs) [D]. Under our conventions that is an avoided emission, not removal, so the deduction stays.

## How much dissolves?

Published calcite rates ([USGS compilation](https://pubs.usgs.gov/of/2004/1068/pdf/OFR_2004_1068.pdf), Table 33 [S]) give about 1.4e-6 mol/m²/s at pH 6.5 and 10 °C. The table shows smooth grains to grains with three times the surface, in water rising to half saturation [D on A] ([`check.csv`](check.csv)).

| Grain | 1 day in river | 7 days |
|---|---:|---:|
| 10 µm | 96-100 % | 100 % |
| 20 µm | 69-100 % | 100 % |
| 50 µm | 34-77 % | 100 % |
| 100 µm | 18-48 % | 84-100 % |
| 1 mm | 2-6 % | 13-36 % |

- **Ground fines:** 90 % is plausible at 10-20 µm, or at 50 µm only with days in suspension. The settling rows in `results.csv` assume still water and are too pessimistic.
- **Millimetre grains** sink to the bed. Limestone sand of 0.15-1 mm in steep Virginia streams was predicted to last [two to five years](https://pubs.usgs.gov/publication/70198522) [S, abstract]. Those streams are small and acidified by sulfate.
- **Dosers:** one cited estimate is 40 % for dry powder and 100 % for slurry [S, DFO]. Nothing else found supports 90 %.
- **Field trial:** a six-week test in the Killag River, Nova Scotia, reported less CO2 escape below a doser, without separating uptake from a pH effect [U, search summary].

**Which rivers?** 47 % of surveyed rivers were [oversaturated with calcite](https://www.frontiersin.org/articles/10.3389/fclim.2022.928215/full) [S]; dosing adds nothing there. In the [Vienne preprint](https://janeway.cdrxiv.org/repository/object/539/download/642/), 80-87 of 149 undersaturated large rivers stayed usable for direct dosing [S]. It needs 34,000-44,000 m³ of water per tonne of CO2 [S]: 54-70 m³/s for 50 kt/y [D].

**Supply.** US quarries made at least 159 Mt/y of by-products [S, FHWA, old data], perhaps 111 Mt of it carbonate [D]. Screenings usually have 10 % or less below 75 µm [S]; pond and baghouse fines are finer.

## Costs

- **Grinding.** Bond's law gives 13-24 kWh/t from 2 mm to 60-20 µm [D]. The 0.11-0.15 GJ/t (31-42 kWh/t) used is fair with auxiliaries; the frozen 0.5 was too high. Vienne prints 0.349 kWh/t for 100 to 60 µm; its own equation gives 3.49 [D].
- **Verification and registry.** The [ancillary note](../ancillary/README.md) gives $8-17 at 100 kt/y. Scaled to 50 kt/y, the low case is about $11, not $8 [D].
- **Truck rate.** $0.336/t-km [S, Vienne] is better supported than $0.17 [A].
- **Free fines.** The study calls a material free only if taking it cancels an equal cost. No such cost is shown for stockpiled fines. At $5/t the favorable case is $65 [D].
- **Favorable: $43 with a mill, $25 if the fines are already fine enough.** Both still assume 90 % dissolved, a nearly all-carbonic-acid river, a doser at the quarry, free fines, $1 for ecology and permits, and 50 kt/y.
- **Central: a range.** $470 does not deduct strong acid; $810 deducts it and uses the cited truck rate. Four assumed shares multiply, so $680 is not a finding. For scale: preprint $149-208 without labor [S, model]; contract price $458 [S, in the study].
- **For $5:** all spending must stay below $1.26 per tonne of fines, or $0.64 after $2 of fees and 10 % overhead. Favorable handling, mill and dosing cost $6.7 [D].

## Do the study's statements hold?

| Statement | Verdict |
|---|---|
| "$10-67 with free fines" | Arithmetic holds; **not all-in**. It omits milling, registry fee, ecology, permits, purity, strong acid and river loss |
| "About 90 % dissolved and free fines" | Necessary, **not sufficient** |
| "Little or no grinding" | **Not supported** for screenings in large rivers; possible for pond fines, or for sand in small acid streams over years |
| 0.695 mol per mol dissolved | **Holds** on the net-flux reading; matches Isometric's equation 10 [S] |
| Kill line below 50 % dissolved | Reasonable; add grain size, acid source and CO2 balance |

**Deciding input:** share dissolved times carbonic-acid share ([`sensitivity.csv`](sensitivity.csv), frozen inputs).

**Sentence for the summary:** "Quarry fines in rivers do not reach $5: a favorable all-in paper case costs about $25-43 per net tonne, central assumptions give several hundred dollars, and unfavorable ones a net source; most of the effect is CO2 kept from escaping the river, and no field test has measured how much of the stone dissolves."

## Run

`python3 -B replication.py` writes every CSV except `frozen.csv` and `sources.csv`. Two capacity rows in `frozen.csv` are 1,000 times too small (unit slip, fixed in `results.csv`); no cost uses them. See also [`comparison.csv`](comparison.csv) and [`sources.csv`](sources.csv).

## Independent check (31 Dec 2026, second AI session)

**Confirmed.** All generated CSVs reproduced byte for byte; the ledger header matches; no row is at or below $5; the unit slip touches no cost.

**Corrected (old to new).** Favorable 39 to 25-43; central 680 to a range of 470-810; lowest credible in the ledger 39.1 to 24.7; the strict count from "not quantified" to zero; strong-acid and grain-size sections added.

**Not checked.** FHWA, Strefler and USGS price figures; the DFO doser estimate at its 1983 source; any full text on the Killag or Virginia trials. No measured dissolution of real quarry fines in a large river was found.
