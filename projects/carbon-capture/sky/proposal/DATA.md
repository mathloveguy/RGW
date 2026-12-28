# From instrument files to a paired decision

[Plan](PLAN.md) · [Manifest header](manifest.csv) · [Trace header](trace.csv) · [Reducer](reduce.py) · [Synthetic check](example.py)

Work on a copy of the two blank UTF-8 comma-separated files in a separate run directory. Python 3.10+ with the standard library is sufficient. Keep raw instrument files, unrounded calibrations, sign-offs and immutable assignment records outside this public packet. The reducer does not contact devices. An analyst must check clock synchronization, safety and run conditions separately. Do not use this screen as an interlock.

```sh
python3 -B example.py
python3 -B reduce.py /absolute/run /absolute/new_results
```

The first command adds any missing **template** headers in this directory and creates three synthetic sets in temporary storage. Never enter field data in the template directory. Synthetic rows are labelled and cannot qualify as outdoor trials. The passing arithmetic fixture gives 12/12. A single low-purity observation gives 11/12 valid pairs and a hold. A third fixture with 0.020 mmol inventory disagreement beyond a 0.011 mmol bound must also hold. The intentionally simplified fixture tests arithmetic, without predicting any device. The second command expects a new destination and writes cycles.csv, pairs.csv and decision.txt. Malformed observations halt the calculation. Retain the error and mark the study inconclusive. A hold can be a valid experimental outcome.

## Run manifest

Exactly 72 rows. Common identifiers in both files are block 1–12, side L or R, and cycle 1–3, as integer strings without leading zeros. A cartridge and a side retain their identifiers across all three scored cycles. Record startup attempts and ancillary tests separately.

| Field | Meaning and units |
|---|---|
| arm, cartridge, lot | O or H, distinct coded cartridge ID and shared lot per pair |
| source, assignment_ref, review_ref, approved | Use outdoor and YES only after documentary review. References are local coded IDs to the precommitted assignment and acceptance records. Never paste personal information into reports. |
| dry_g, face_cm2 | Measured initial dry mass, grams, and frontal area, cm². Use the same recorded values for each repeat. |
| delta_C, delta_water | Signed **final minus initial** inventory changes in mmol of CO₂ and H₂O, respectively, across sorbent, void, dead lines and retained liquids. Exclude gas already metered to the receiver. |
| drain_water, lost_liquid_C | Collected liquid in mmol H₂O and dissolved or otherwise exported carbon in mmol CO₂ equivalent. Count each species at one boundary. |
| u_feed, u_uptake, u_product, u_loss, u_delta | Positive simultaneous absolute error bounds, mmol CO₂, for integrated feed, intake difference, product gas, total losses and signed inventory change |
| u_purity_ppm | Positive bound on the error of the integrated dry CO₂ mole fraction in ppm |
| u_water | Positive bound on the entire water residual, mmol H₂O |
| u_J, u_seconds | Positive absolute bounds on gross metered electricity in joules and total cycle time in seconds |

The uncertainty entries must enclose calibration, cross sensitivity, timing, residual offsets, leak and blank corrections, sampling losses and integration effects. Use joint worst-case bounds or state and justify simultaneous coverage over the campaign. A standard error of repeated samples cannot substitute for a calibration limit. Include uncertainty of weighing and geometry in the signed financial comparison by adding their worst possible dollar impact, converted back to joules at $30/MWh, to u_J. Independent metrology must support these numbers. The reducer cannot verify a signature.

Measure inventory independently. Options include a calibrated in situ species balance on isolated reservoirs and a matched destructive end-point assay with separately quantified twin uncertainty. Determine gas in communicating spaces with volume, pressure, temperature and composition. Estimate dissolved inorganic carbon using a liquid analysis and a blank. Never set inventory equal to the unclosed balance. If an independent interval is unavailable, withhold the decision.

## Time series

Use nonoverlapping contiguous intervals [start_s,end_s) on each cycle's elapsed clock, starting at zero. Order within every cycle is mandatory. Separate rows can be interleaved across cartridges. Use phases air, purge, rise, tail, cool in that order, including the time to clear lines and standby. Insert delay-corrected knots at every phase boundary. Do not suppress zero-flow intervals. If intake pauses, set both air ports to zero, keep the air phase and count power and elapsed time. Missing data cannot be coded as a pause.

For each port prefix in, exhaust, vent, product provide the three columns below. Set all three to zero when a port is isolated.

| Suffix | Definition |
|---|---|
| wet_mmol_s | Total gas molar flow after removing separate liquid, mmol/s |
| water_molfrac | Water mole fraction of the wet gas, 0 ≤ w < 1 |
| dry_co2_ppm | CO₂ per million dry gas molecules, 0–1,000,000 |

For interval Δt and wet flow f, accumulate dry gas D = Δt f(1−w), CO₂ = D × ppm / 10⁶ and water = Δt f w. With actual volumetric flow in L/s, kPa absolute and kelvin, wet mmol/s = 1000 P V̇ /(8.314462618 Z T). Check the flowmeter reference basis, calibration gas and compressibility. Never correct an already dry flow twice. Build each interval by integrating species streams at native sampling rate, then using their ratios. Multiplying independently averaged fractions and flows gives a biased result on sharp edges.

Air is the only feed phase. The first two ports are the contactor inlet and its exhaust. The vent includes purge, relief, analyzer bleed and any other lost gas on a separate path. Product is the stream to the measured receiver after handling the wet vapor, counted only once. A measured receiver assay must independently agree with the integrated product and meet the lower purity test before sign-off. Resolve process gas retained in sample lines by extending the integration or correcting inventory. Never count moisture or an inert purge as CO₂.

Additional columns are total_W, bed_C, chamber_kPa, header_kPa, cond_C and pre_L_min. Use interval mean gross power to the **complete test boundary**, including heaters, pump standby, circulation, cooling, controls, fans and any process-induced conditioning. Record electrical power with synchronized real-energy meters. Record separate equipment channels in the signed evidence. The other columns give bed and condenser temperatures in °C, absolute chamber and header readings in kPa and uncondensed expanded flow at the header in L/min. Retain fast extrema in the native data. For pre_L_min use the interval maximum computed from upstream wet molar flow, the larger of local gas and condenser temperature and the actual header pressure. Split intervals at every withdrawal and switch boundary. In rise and tail intervals with positive pre_L_min the recorded absolute chamber pressure must be at least 105% of the simultaneous header pressure. Check the minimum differential on native timestamps including pressure uncertainties before approval. Ledger maxima are diagnostic. The original record governs compliance.

## Accounting identities

Let F be inlet carbon, U the difference between inlet and contact exhaust, G receiver carbon, L vent plus lost liquid carbon and d signed inventory change. All are in mmol. Check

    carbon residual = U − G − L − d
    water residual  = water in − exhaust − product − vent − liquid − inventory change.

First require that both residual intervals contain zero. A mismatch larger than its combined error bound holds the run even if it is small as a fraction of product. Then require absolute residual plus its error bound ≤2% of G for carbon, ≤5% of exported water for water. The carbon allowance includes each of the four absolute errors. Independently require dry purity G / dry product minus its error ≥0.995. Denote lower and upper endpoints by subscripts lo and hi, with nonnegative flow lower bounds. Credit at most the smaller of the receiver and intake routes, debiting any inventory drawdown.

    Qlo = max(0, min(Glo + min(0,dlo), Ulo − Lhi − max(0,dhi)))
    Qhi = max(0, min(Ghi + min(0,dhi), Uhi − Llo − max(0,dlo))).

Require Qlo / Fhi ≥0.745 on every scored cycle. This is stricter than an annual feed ratio. For reference, a 75% endpoint leaves only 0.5 percentage point before any correction. Require all external documentation and the [plan](PLAN.md). The reducer additionally flags dry mass beyond ±1%, frontal area beyond ±0.35 cm², inlet outside 415–425 ppm, active header deviation beyond ±5%, throughput above 3.03 L/min, heating or tail durations off by more than 1 s and cooling below 899 s. The 1% flow allowance and 1 s timing allowance are comparison tolerances only. Independent review also covers inlet temperature, RH, absolute pressure, face flow, condensation, valve timing, equipment ratings and raw peak logs.

Each mmol CO₂ = 44.0095 × 10⁻⁹ t. Sum the three-cycle bills before dividing by the corresponding sum of credited amounts. Convert electricity at $30 per 3.6 × 10⁹ J. Annual fixed dollars equal dry kg × 7.64 / 2 + face m² × 30 × 0.075. Allocate those dollars by observed elapsed time divided by 0.90 × 365 × 86400 s. Add a common 61.991/0.70 kWh/t dense-work allowance after division. The low bill uses low energy, low time and high product, and conversely for the high bill. A common compression allowance cancels in an arm contrast. Confirm moisture, pressure and impurities independently before treating that cancellation as physical.

Hardware, startup, dryer loss, replacement risk and all omitted services still need a separate quote. A bench-scale power failure cannot be rescued by subtracting idle consumption after seeing the data. A scale projection requires specific performance maps and a new analysis.
