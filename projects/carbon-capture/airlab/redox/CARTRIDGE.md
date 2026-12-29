# How to test an N5-dGA laminate

[Material balance](material.csv) · [Cash and mass reconciliation](reconciliation.csv) · [Contactor envelope](device.csv) · [Code](device.py)

## Specify the entire dry coupon

Use N5-dGA as the active phase. The [published Methods](https://doi.org/10.1038/s41467-026-75916-7) describe graphene oxide foaming and thermal reduction, argon plasma treatment to form defects, then tetraethylenepentamine (TEPA) functionalization, washing and drying. A first device study should use a qualified reference batch. Replication of the chemical process belongs in a trained facility with its own approved controls for hazardous reagents, solvent recovery, heat, plasma equipment, electrical contacts and emissions.

Propose **45 wt% finished N5-dGA** retained between open conductive supports with edge collection. Use a removable frame to vary compression independently of active mass. Weigh all permanent backing, screens and binder. Do not add ballast to meet a mass ratio. Use less support if it still meets mechanical, thermal and sorption requirements. The purpose of a support is to spread current and hold fragile aerogel in a defined gas path. It may increase thermal mass, water uptake and pressure loss.

* Table 8 assigns 66.7 wt% TEPA in N5-dGA. For [nominal TEPA](https://webbook.nist.gov/cgi/cbook.cgi?ID=112-57-2) this gives 17.62 mol N/kg. The reported 6.57 mol/kg means 0.373 CO₂ per total N. Gravimetric capacity alone cannot distinguish the proposed one-to-one mechanism from ordinary amine pairing. Measure retained TEPA, active N, residual solvent, extractables and speciation separately. Use a TEPA control without plasma treatment and bare scaffold controls.
* The published laboratory contacts scale arithmetically to 416 L TEPA bath and 2,831 L ethanol wash per kg product if each 20 mg of support becomes 60 mg of final material, rounded using the Table 8 mass split. These are circulating charges. Even allocating the full $3/kg processing allowance to unrecovered TEPA at $4.148/kg and [0.998 kg/L](https://www.sigmaaldrich.com/US/en/product/aldrich/t11509) requires **99.83% return of unused amine** at that liquid ratio. The allowance must also cover plasma processing, washing, recovery, drying and quality loss. Measure a countercurrent or much lower bath-ratio process before treating the paper price as a supplier offer.
* For unchanged active uptake q and water w, inert background with zero uptake, and active mass fraction f, a necessary loading interval is C_target/q ≤ f ≤ W_target/w. For the authors' water ratio and [218](../sites/README.md) this gives **35.94–77.50%**. At f = 0.45 the predicted amounts by mass addition are **2.957 CO₂ and 0.939 water mol/kg**. Retain at least 79.9% of the carbon capacity and keep support water ≤1.233 mol/kg support with unchanged active water. For 7269 the two limits are 38.23% and 23.00%, incompatible even under that ratio.
* With the [Fig. 3F integration](DATA.md) instead, 218 needs ≥40.89% active mass but allows only ≤17.39%. To open any interval at this carbon loading, lower water by a factor of **2.35** or identify a blank of equivalent area. That offset equals 18.7 s of the inlet vapor supply at the published flow and mass. This is a diagnostic quantity, with no presumption about the instrument.

## Test a cheaper scaffold in the same fixture

The paper's $160/kg graphene aerogel contributes $53.28 of the $59.05/kg component calculation in 2022 dollars. Trial a porous conductive carbon-fiber veil carrying defect-treated porous carbon, with and without plasma exposure. Compare TEPA retained after cleanup at the same nominal 2.00 g TEPA per g of total dry scaffold, a half-loading control and the original N5-dGA. Use metered, low-liquid application and quantify material returned and lost from each pass. A wash-stable product must be demonstrated before cycling. Loose powder, global resistance drift, amine pooling, overheating or detectable carryover need independent safety review. A cheaper carbon may lose the proposed proton-accepting sites.

Use two precedents as controls. A [roll-to-roll coated carbon fiber study](https://www.sciencedirect.com/science/article/pii/S2542435123002131) reached about 1.2 mmol/g fiber at 400 ppm. [Cheon et al.](https://doi.org/10.1016/j.cej.2025.170309) report 2.89 and 2.32 mmol/g for mmen-MOF90 and mmen-MOF80 **membranes**. The 4-minute desorption is for the separate mmen-MOF80/carbon-fiber composite. Do not assign either result to the proposed material.

* At liquid density the nominal TEPA inventory occupies 2.01 cm³/g scaffold. Preserving 20% free pore volume in a fully internal coating needs ≥2.51 cm³/g accessible void. A uniform smooth film with average thickness ≤50 nm requires ≥40.1 m²/g **wetted** area or ≥201 m²/g at 10 nm. These are geometric thresholds. Gas access and thickness uniformity require separate verification.
* At 80% retained N5 carbon capacity, 45 wt% active gives just 2.365 mol CO₂/kg dry coupon. At the original 12-hour cycle and 98% uptime, financing the *first fill* at 7% over 25 years leaves only **$7.87/kg scaffold in 2022 dollars** even allocating all $5/t to that fill. This uses the same processing and TEPA charges as Table 8 and converts from 2025 to the source year. With half the budget assigned to media and even 100% capacity retention, unchanged TEPA plus processing exhaust it before buying any scaffold. [Support limits](support.csv) also show the lifetime required for the amine alone. Negative allowable prices reject that ledger.
* The next design decision is whether reducing liquid use and speeding the cycle can occur without sacrificing site accessibility, release purity or service life. The following coupon tests those links. Support substitution alone cannot justify building the electrical plant.

## A small, measurable trial

A 25 × 25 mm face with 11.0 mm bed depth at **27 kg active/m³** contains approximately 186 mg N5-dGA. The 45% design allows about 228 mg additional permanent structure. Hold inlet air near 2.77 actual L/min, 420 ppm dry, 80% RH, 25 °C, 100 kPa. Measure in a sealed fixture with independent blank, bypass and multiple pressure taps. The favorable rate model below would reach 80% of the stated humid capacity in 25.85 minutes and deliver 0.93 mmol CO₂ if 95% is recovered. Check actual supply, edge bypass and local temperature. Verify smaller samples independently for intrinsic kinetics.

At ≤10.6 Pa through the active region, quantify the incremental losses of backing, filters, contacts and manifold. Measure the squeeze-dependent mass, bulk volume, resistance and pressure before and after cycling. Test a separate release port and measure the hot loading-pressure relation [without crediting argon dilution](LIFT.md). Keep the electrical input synchronized with the molar gas ledger. A 95 mol% dry product allows at most 0.049 mmol of inert gas in that 0.93 mmol CO₂ collection, about 1.2 mL at 25 °C and 100 kPa. A 6.9 mL empty cartridge already exceeds this volume. Include valve dead space, initial air evacuation and lost early carbon.

The proposed flow and dimensions are an economic challenge for a material matching 218's half-time. No result here predicts the pressure law or the wet kinetics of this laminate.

## Why this geometry is a stringent cost test

The [original inventory check](DATA.md) puts financing of the first fill alone at $28.14/t on the authors' schedule, a 7% rate and a 25-year plant life. Use the rounded $59/kg in 2022 dollars, or $64.43/kg under the [general 2025 conversion](../costbase/indices.csv). Grant zero degradation. At 95% recovery of even a full loading it takes **46,915 cycles** to amortize one purchase at $5/t before any financing, maintenance or energy. Fig. 4C of the workbook gives 6.59 mol/kg at cycle 1 and 6.16 at cycle 500. Five hundred cycles are evidence of repeat use. Lifetime remains unknown.

Ask how fast the material could pay for itself if regeneration and downstream processing were entirely free. Fix an adsorption endpoint a = 0.80 of q = 6.57 mol/kg active and grant complete reset, with η = 0.95 of captured CO₂ collected and the rest lost. Start empty. Let k = ln 2/(9.453 min), c the inlet CO₂ density, v the face velocity, ρ the active mass per bed volume and L the depth. Define s = vc/(kρqL). For loaded fraction x, allow the faster of all physically feasible uptake profiles subject to finite inlet supply and a first-order upper rate,

    dx/dt ≤ k min(s, 1−x).

In dimensionless time the earliest endpoint is

    τ(s) = a/s                                 for s ≤ 1−a
         = (1−s)/s + ln[s/(1−a)]              for 1−a < s < 1
         = −ln(1−a)                            for s ≥ 1.

Any later endpoint at fixed s and v reduces annual throughput and delivered recovery. At this envelope the latter is r = ηa/(sτ). To deliver at least 74.5% requires s ≤ 0.56344. With only a 2 mm bed at 27 kg/m³, even this bound permits ≤0.0148 m/s. A 30-minute non-adsorbing interval is deliberately favorable. The original release trace alone would take about 38 min for 95% and the paper's modeled regeneration plus cooling takes six hours.

Use M = 44.0095 × 10⁻⁶ t/mol, cycles per year n = 0.9 × 8760 × 3600/(τ/k + reset seconds), and y = ηa q M t/kg per cycle. Then annual delivery per face area is Y = n y ρL. With L = hv, h = c/(kρqs), assume either viscous or inertial pressure loss through active material, anchored to the [one reported point](DATA.md),

    Δp = 13000 L v^(m−1) Pa, with L in m and v in m/s, m = 2 or 3.

These are sensitivity laws. The 60 mm tube result does not establish either at smaller velocities or different packing densities. At 65% fan efficiency and $0.0851/kWh, fan cost is P vᵐ where P = 0.0851 × 13000 h/(3.6×10⁶ × 0.65 × M c r). Let F be the 7%, 25-year capital recovery factor and A = F × 64.43/(ny) the active cost. Set B = 5−A. The remaining installed price per face area cannot exceed

    (B − P vᵐ) Y / (F + maintenance fraction).

For fixed s and B > 0 the maximum occurs at vᵐ = B/[(m+1)P]. The serviced case also pays 1.5% maintenance, 0.5% insurance, 0.5% taxes and a 30% load on maintenance per [Table 6](https://pmc-oa-opendata.s3.amazonaws.com/PMC13500661.1/41467_2026_75916_MOESM1_ESM.pdf#page=59), here applied annually only to the balance of the installed face. All non-face cost categories and operating staff are granted free. Treat this as an optimistic procurement ceiling.

Maximize over s by bisection of the log derivative. With δ = k × reset seconds and z = −sτ′/τ, the derivative against ln s is

    −1 + z [1/m + τ/(τ+δ) × (1+(1+1/m) A/B)].

Here z is one then (1−s)/(sτ) on the allowed branches. It decreases weakly. The other positive factors also decrease weakly where B > 0, so the maximum is at the sign change or at the recovery endpoint. This proves optimality within the stated model.

| Reset, min | Active minimum, $/t | Best serviced non-media price, $/m², viscous | Inertial |
|---|---:|---:|---:|
| 30 | 2.91 | 6.51 | 15.93 |
| 38.12 | 3.34 | 3.98 | 10.05 |
| 65 | 4.77 | 0.14 | 0.50 |
| 120 | 7.70 | No budget | No budget |

At 27 kg active/m³. The first-fill minimum optimizes throughput. The price columns optimize remaining dollars per area separately and include fan work. At 30 minutes, viscous case, the optimum would require **8,470 cycles/y** over the assumed 25 years with no replacement. The single coupon in this proposal targets this conditional optimum. Its purpose is to test the material hypothesis and identify costs, without implying a commercially viable $5 machine.
