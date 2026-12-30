# Can existing alkaline solids absorb a few-percent CO2 stream?

31 December 2026. AI calculation and literature check. No new measurement and no expert review.

**Answer: at 10% CO2, small beds absorb it fast enough. At 1–5% nobody has shown it on real tailings. No sink here brings air removal to $5 per net tonne.** The problem is less speed than capacity: brucite tailings store about 8–19 kg CO2 per tonne (8 is the 14-day test on 1.3–1.6% brucite; 19 is full reaction at 2.5%), so each tonne of CO2 needs about 50–125 t of prepared, gassed and covered rock.

Tags: [S] read in an opened source, [D] computed in [sink.py](sink.py), [A] assumed, [U] unverified (search snippet or recalled). All computed values are in [model.csv](model.csv).

## Findings

1. **Rate at 10% CO2 is adequate.** [FPX Nickel](https://fpxnickel.com/blog/2022/05/31/fpx-nickel-testing-continues-to-demonstrate-potential-for-significant-carbon-mineralization-at-baptiste-nickel-project/) passed 10% CO2 through 0.5 kg of moist tailings for 14 days. Uptake was 7.3–8.4 kg/t and 70–99% of brucite reacted [S, developer lab claim]. That is at least 1.3 kg/t/day in the first 3.5 days [D].
2. **Slip was large in that test.** From the stated flow, only 25–29% of the CO2 fed over 14 days was kept, and about 65% in the first 3.5 days [D]. Beds in series or a deep heap are needed. A sparged brucite slurry kept [43–51% of the CO2 supplied](https://doi.org/10.1021/es3012854) in one pass at 10–50% CO2 [S, lab, brucite ore, not tailings]. Nothing was found at 1–5%.
3. **Capacity sets cost.** The [cycle note](../../cycle/README.md) assumed 100 kg/t and $1.63/t for storage. At 8–19 kg/t the same formula gives $4.3–8.8/t. Its favorable total rises from $7.0 to **$10.3–14.9 per net tonne** with 10% slip [D].
4. **Supply is small.** Sinks that exist today add up to roughly 8–22 Mt CO2/y, all extrapolated [D/A]. The amount demonstrated with 1–5% CO2 at a working site is zero.
5. **The best-known site is idle.** BHP suspended its Western Australian nickel operations in October 2024 ([regulator, April 2026](https://www.erawa.com.au/sites/default/files/notice-bhp-nickel-west-pty-ltd-2025-asset-management-system-review.pdf)) [S]. A review is due by February 2027 and divestment is being assessed [U, search summary of BHP's 20-F]. I read the suspension as including Mount Keith [U].

## 1. Rate laws

| Material | Evidence at ambient temperature | Dependence on CO2 | Useful capacity, kg/t |
|---|---|---|---:|
| Brucite tailings | 10% CO2, 8–18 days | [Linear](https://doi.org/10.1021/es3012854) in sparged slurry [S] | 7–19 |
| Kimberlite | [Pipe test](https://canadianminingjournal.com/featured-article/using-tailings-to-get-to-net-zero): 250 kg, 10% CO2, none detected leaving for 44 h, so 1.9 kg/t [S, D] | Not measured | 3–12 |
| Serpentine, chrysotile residue | [Best about 22 mg/g](https://agris.fao.org/search/en/records/65dfb6ea63b8185d9cae4598); dry gives almost nothing [S abstract] | Linear when CO2 is lean [U] | about 20 |
| Steel slag | [20% CO2, 24 h](https://www.mdpi.com/2075-163X/13/6/795): 94 for fines, 15 for 2–5 mm grains [S] | Not found at or below 10% | 15–94 |
| Lime and carbide lime | [Front follows diffusion](https://doi.org/10.1021/acs.iecr.2c01675) from 450 ppm to 12% [S] | Square root, set by diffusion | 290–440 [D/A] |
| Cement kiln dust | [Over 70% of theoretical](https://doi.org/10.1016/j.jhazmat.2009.01.122) in landfill cores [S abstract] | Not found | [82–260](https://doi.org/10.1038/s41467-019-09475-5) |
| Concrete fines | [5 mm layers of cement paste](https://doi.org/10.3390/ma15196513) carbonate in two weeks in plain air [S] | Weak from 25 to 80% | about 28 |
| Hard-coal ash | No ambient dilute rate found | Not found | 20–30 |
| Red mud | [Generally below 20](https://international-aluminium.org/wp-content/uploads/2026/01/Bauxite-White-Paper-FINAL.pdf); bicarbonate is lost again within days in air [S] | Not found | about 12 |
| Paper-mill lime mud | Already calcium carbonate | None | 0 |

- **Coordinator's numbers.** About 240 times faster at 10% than in air is right for slurry if the rate is linear. In a still, deep bed limited by diffusion, uptake over a fixed time gains only about 15 times. A thin lift of fixed depth still fills about 240 times sooner, if reaction kinetics keep up [D]. The gas volume at 2% (28,000 m³/t), 19 kg/t and 11 Mt/y also hold [S/D].
- **Water matters twice.** Dry solid barely reacts; flooded pores block gas. Reported optima are 20–60% saturation for brucite [U] and about [10% moisture for slag](https://par.nsf.gov/servlets/purl/10104623) [S]. Dilute gas can also dry the bed.
- **Passivation** stops serpentine early: up to 93% of its magnesium stayed unreacted in the residue study [S abstract].

## 2. Bed model

The model has a reaction front moving through a moist bed. Porosity is 46% and saturation 55%, from the [Baptiste columns](https://doi.org/10.1016/j.ijggc.2020.102895) [S]. Effective diffusivity is 0.4–3.9×10⁻⁶ m²/s, central 2.2×10⁻⁶ [D]. Capacity is 2.5% brucite, 85% reacted [S/A]. This is the top of Mount Keith's [1.0–2.5%](https://doi.org/10.1021/es3012854) [S]; at 1.5% the year-one uptake would be about 0.77 times as large [D]. The rate constant is fitted to the FPX test and assumed linear.

| CO2 above the bed | Uptake in year one, kg/m² (low–central–high) | Depth used, m (central) | With finite reaction rate, kg/m² |
|---|---:|---:|---:|
| 0.042% (air) | 0.7–1.5–2.1 | 0.07 | 0.8 |
| 1% | 3.2–7.5–10.0 | 0.33 | 7.2 |
| 5% | 7.1–16.7–22.4 | 0.74 | 16.4 |
| 10% | 10.1–23.6–31.7 | 1.05 | 23.1 |

**Check against the field:** Mount Keith's passive rate is 2.4 kg/m²/y [S]. The finite-rate model gives 0.8, three times too low. Fresh tailings keep arriving there, while the model bed ages. The model is therefore good to about a factor of three.

The high diffusivity is fitted to the Baptiste carbon gain, which does not fully reconcile with that paper's areal rates. I could not resolve why.

**Covered bed, gas on top only.** At 5% CO2, 1 Mt/y needs about 60 km² [D]. Accepting 10% slip cuts mean flux to 66% of the inlet value.

**Gas pushed through a bed** [D, fan 60% efficient, $0.04/kWh assumed]:

| Case | 1% CO2 | 2% | 5% |
|---|---:|---:|---:|
| 2 m bed, 70% of capacity used, 10% slip: days | 76 | 38 | 15 |
| 10 m heap filled over a year, permeability 10⁻¹¹ m²: $/t | 2.87 | 0.72 | 0.11 |
| Same, 10⁻¹² m²: $/t | 28.7 | 7.17 | 1.15 |

These assume uniform flow; channelling raises slip. Permeability to gas in a half-saturated bed is below the dry or saturated value, which would raise the fan cost further [A]. Tailings range from [10⁻⁹ to 10⁻¹⁴ m²](https://mdpi.com/2075-163X/13/7/855) [S], so many fine tailings fail on fan power alone. A [published injection model](https://doi.org/10.1016/j.heliyon.2024.e27791) at 10% CO2 found minimum operating costs of C$11–41/t, excluding capital [S, model].

**Sparging the slurry** is faster but costs power. Pushing 2% CO2 through 1 m of liquid head takes about 130 kWh and $5/t at full capture, or about $11/t at 47% capture. At 10% CO2 and 47% capture it is about $2/t [D; 60% blower, $0.04/kWh assumed]. No capital is included.

## 3. Supply

Full table with rates, climate and competing uses: [sink.csv](sink.csv).

| Sink | Mt CO2/y | Status |
|---|---:|---|
| Carbide lime, China | 5.7–8.5 | [32.4 Mt/y, under 40% used](https://doi.org/10.3390/ma17051068) [S]; conversion assumed; wet paste must be drained |
| Steel slag, dumped share | 0.3–8.2 | 10–30% dumped [A]; no dilute-CO2 rate |
| Kimberlite, world | 0.7–2.8 | Extrapolated from two mines |
| Concrete fines | 0.8–1.7 | Extrapolated |
| Quebec chrysotile stock | 0.5 | Spread over 30 years [A]; asbestos |
| Kiln dust, Egypt | 0.1–0.3 | Tonnage [U] |
| Kiln dust, world (not in the 8–22) | ceiling about 25 cement, 9 lime | [287 and 29 Mt/y produced, mostly landfilled](https://doi.org/10.5194/bg-23-399-2026) [S]; capacity is for seawater dissolution, not carbonation |
| Mount Keith | 0.04–0.17 if it reopens | Zero today |
| Baptiste | 0.3–0.6 | Mine not built |
| Crawford | [1.3](https://ceaa-acee.gc.ca/050/documents/p83857/159990E.pdf) | Company design, not built; I assume industrial CO2, not air |

Dry air for the humidity swing is documented at Mount Keith. For northwest China, Egypt and South Africa it is [U].

## 4. What would carbonate anyway

- **Burial usually stops it.** Baptiste tailings would be exposed for about 12 days, and samples sealed for four years kept their brucite [S]. At Mount Keith the passive baseline is about 0.04 Mt/y, subtracted above.
- **Deep piles barely react.** A drained 10 m carbide-lime pile would use under 1% of its capacity in 10 years [D].
- **Thin or dusty material reacts by itself.** This removes most of the credit for spread concrete fines and some ash. A [model study](https://authors.library.caltech.edu/117193) puts natural uptake by China's alkaline wastes at 64 Mt in 2020 (36–111) [S abstract]. That exceeds the counted supply above.

## 5. Hazards and stoppers

- **Asbestos.** Quebec and Woodsreef residues contain chrysotile. Digging, piping or re-laying them releases fibres. Treat them as excluded unless undisturbed.
- **Dam stability.** Moisture and gas pressure can weaken fine tailings [U]; no opened source tested this. Carbonate cement [strengthens](https://doi.org/10.1021/acs.est.1c01570) small samples to 0.4–6.9 MPa [S abstract].
- **Metals and drainage.** Woodsreef carbonates [trap trace metals](https://eprints.whiterose.ac.uk/128794/) [S]. Slag, ash and kiln dust need their own leach tests; their drainage is strongly alkaline [U].

## 6. Verification

FPX measured both gas and solid carbon, so metering is feasible. A credible claim needs:

1. Flow and CO2 at every inlet and outlet, plus a cover leak test.
2. Total inorganic carbon by depth, before and after, agreeing with the gas balance within 10%.
3. X-ray diffraction to name the carbonate. Nesquehonite can release up to 20% of its CO2 if it becomes hydromagnesite [D].
4. Re-exposure to clean moist air, to expose bicarbonate that escapes.
5. An untreated control for the baseline.

## Cost result

| Variant ([ledger.csv](ledger.csv)) | $/net t |
|---|---:|
| Cycle note's favorable case, 100 kg/t sink, 10% slip | 7.6 |
| Same, brucite tailings at 8–19 kg/t | 10.3–14.9 |
| Same, published injection operating cost C$11–26/t | 14.1–25.3 |

All three keep the cycle note's optimistic capture costs. The later [plant note](../plant/README.md) puts the complete plant at about $24 at best. **None passes $5.**

## Ranking of sinks

1. **Carbide lime:** highest capacity and a well-supported rate law. Needs draining, and replacing limestone in cement may be a better use.
2. **Fine steel slag:** good capacity, but no ambient test at or below 10% CO2 was found.
3. **Cement kiln dust:** fast, small and scattered.
4. **Brucite nickel tailings:** best rate evidence, low capacity, no confirmed operating site.
5. **Kimberlite:** encouraging pipe test, low capacity.
6. **Concrete fines and coal ash:** weak additionality.
7. **Chrysotile residue:** asbestos.
8. **Red mud and lime mud:** reject.

## The one measurement that would settle it

- **Sample:** 10 kg of moist brucite tailings in each of four sealed 1 m columns, with known brucite content. Repeat with fine slag if funds allow.
- **Gas:** humidified air at 0.042%, 1, 2 and 5% CO2, 31 mL/min, about 20 °C.
- **Duration:** 40 days. The model predicts 70% use in 38 days at 2%. The 1% column needs about 76 days.
- **Measure:** inlet and outlet flow and CO2, pressure drop, moisture, carbon by depth, X-ray diffraction, then 14 days in clean moist air.
- **Pass at 2%:** at least 90% of fed CO2 kept until 70% of brucite is used; gas and solid balances within 10%; under 5% lost on re-exposure; permeability still above 10⁻¹¹ m².

A pass would prove the sink works. At 8–19 kg/t it would still miss $5.

## Limits

Several papers were read only as abstracts, and some would not open; see [sources.csv](sources.csv). The two injection tests come from a company release and a trade-press interview. Several DOI-linked abstracts were read through PubMed.

## Independent check (31 Dec 2026, second AI session)

**Held.** Script and CSVs matched. Recomputed by hand: at 1, 2.5, 5 and 10% brucite, nesquehonite (MgCO3·3H2O, Mg:C 1:1) stores 7.5, 19, 38 and 75 kg CO2/t and hydromagnesite (Mg:C 5:4) 6, 15, 30 and 60. FPX retention, deep-bed uptake, fan power at 2% and 10⁻¹¹ m² (about 18 kWh/t) and the storage formula also reproduce. Re-opened: FPX release, Harrison 2013, the carbide and steel slag papers, the regulator notice. **No variant passes $5.**

**Corrected** (old → new): capacity 8 → 8–19 kg/t; rock per tonne CO2 125 → 50–125 t; brucite variant $14.9 → $10.3–14.9; Mount Keith brucite 2.5 → 1.0–2.5% and supply 0.11–0.17 → 0.04–0.17 Mt/y; "15 times" limited to fixed time in a deep bed; review date no longer attributed to the regulator. Added slurry retention, sparging power and world kiln dust.

**Not checked:** BHP's 20-F (HTTP 403); Renforth's kiln-dust table (bot check); the passive rate beyond a search summary (about 39,800 t/y over 16.6 km²); kimberlite, chrysotile, concrete, red mud and oil shale sources; the year or wet/dry basis of the carbide tonnage. A short search found no dilute-CO2 ambient result for steel slag and no slurry retention at 1–5%.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Settled figures.** The complete resin plant is $1,518 documented, $365 central and $56 best ($100 with delivered desalinated water), all-in ([resin and waste-lime film](../../replication/reconcile_lowest/README.md)). That replaces the totals quoted above and in the bullets below, including $24, $34.5, $37 and $39. Moving slag to the covered heap is now charged, $15 of the best case. No test at 1-5% CO2 on real tailings was found.
- **Complete plant.** The "about $24 at best" quoted above is superseded. The checked [plant note](../plant/README.md) gives $34.5 best defensible, $191 central and $1,164 documented-worst on slag fines, and $40-51 at best on brucite tailings. These are superseded in turn by the settled figures above.
- **Resin price.** The $10.3-14.9 still carries the cycle note's $1/kg. The lowest price found is about $4.6/kg ([sorbent](../sorbent/README.md)), which adds about $8-9 per net tonne [D].
- **Carbide-lime supply.** "Under 40 % used" has no traceable statistic. Sources range from about 40 % to 100 % used, and no large idle deposit was verified ([carbide_sites](../../evidence/carbide_sites/README.md)). China's unused amount could be anything from about 0 to over 20 Mt/y; at most 0.56 Mt/y was located. Treat 5.7-8.5 Mt CO2/y, and the 8-22 total that includes it, as illustrative.
- **Deep piles.** This note computes under 1 % of capacity used in ten years for a drained 10 m pile fed only by diffusion from the top. A preprint reports 68.7 % a year. That figure is a model parameter without a pile height, and air supply limits uptake to about 0.3-0.7 m of slag a year ([wastelime](../../evidence/wastelime/README.md)). The two describe different thicknesses. The [in-place note](../../inplace/README.md) repeats this result (0.4 %) but warns that its model was too low for three real heaps; the same error would give 4-10 %. No carbide-lime pile has been cored.
