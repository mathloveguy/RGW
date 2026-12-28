# Can a new sorbent meet the price target?

[Affinity bound](AFFINITY.md) · [Candidate properties](spec.csv) · [Weather transfer](CALENDAR.md) · [Power supply](SUPPLY.md) · [Conventional benchmark](../amine/README.md)

**Test the wet mixture first.** The most useful negative or positive result would be a real sorbent that simultaneously matches the following properties. These are **inverse design targets**, not measurements, procurement specifications or claims that a substance exists.

| Measurement on the same shaped medium | Target from recipe 7258 |
|---|---:|
| CO₂ equilibrium at 25 °C, 420 ppm dry, 100 kPa, 80% RH | 2.136 mol/kg |
| Water in that condition | 0.515 mol/kg |
| CO₂/H₂O molar loading ratio | 4.14 |
| Dry half-loading pressure at 25 °C | 15.18 Pa |
| Nominal effective uptake half-time, simple exponential at fixed conditions | 5.57 min |
| Half-rate stress case | 11.13 min |
| Effective CO₂ heat of binding | 82.71 kJ/mol |
| Dry bed density carried over from the benchmark | 476 kg/m³ |

The [hydrophobic silica comparison](AFFINITY.md) reports about **0.20** mol CO₂ per mol water at 80% RH for its most selective silica. The target ratio is about **21 times** higher. The study used separate water measurements. This comparison identifies the magnitude of a research gap. It does not set a universal limit or identify a suitable replacement. A fresh sorbent that looks good only on dry CO₂ is insufficient.

## How the targets were selected

[8,192 material and operating combinations](space.py) were generated with a scrambled Sobol sequence, seed 1341. Each is a single reversible carbon population coupled to a separately scaled water population. Carbon follows the [occupancy law](AFFINITY.md). Its grand potential is M/n times ln(1 + zⁿ). Retain the [calibrated water layers](../amine/MODEL.md) multiplied by a new capacity fraction. There is **no direct water enhancement of carbon capacity** in this search. Humidity still affects heat, vapor pressure, charging, pumping and the inlet CO₂ partial pressure.

| Parameter | Search domain |
|---|---|
| Saturation capacity M | 1–3 mol/kg |
| Half-loading CO₂ pressure, 25 °C | 2–60 Pa, log scale |
| Binding heat | 60–115 kJ/mol |
| Steepness n | 1, 2, 4 or 8 |
| Fraction of benchmark water-only capacity | 0.05–1, log scale |
| Multiplier on effective carbon uptake coefficient | 0.5–10, log scale |
| Initial velocity divided by bed thickness | 2–20 per second, log scale |
| Hot temperature | 90–120 °C |
| Final gas pressure | 3–75 kPa, log scale |

Each combination faces nine air conditions, the Cartesian product of 15, 25 and 35 °C and 20, 50 and 80% relative humidity. Use 420 ppm dry at 100 kPa and constant fan speed. Run once as specified and once with a deliberately adverse joint assumption of **n = 1 and half the uptake coefficient**. This collapses any cooperative step. The air balance uses the sampled binding heat. The [cycle calculation](material.cpp) uses 24 axial cells, 10 s air steps and 5% withdrawal steps. The tested three total pressure levels are the final pressure and two geometric intermediates to 101.325 kPa. A pressure setting may receive no gas.

Changing capacity, heat, water uptake, velocity, morphology, longevity and price independently is an optimistic experiment in property space. These variables are linked in real materials. A formula meeting the targets would still have to survive humid air, oxygen, contaminants, heating, attrition and cycling. The assumed two-exponential responses carry no evidence of process readiness.

## What survived

[147,456 trials](outcomes.csv) yielded 18,667 combinations of material, stress state and climate that passed the process screens. Only [45 of the 8,192 recipes](coverage.csv) passed all nine nominal climates. **Eleven** also passed all nine stressed climates. These are counts of sampled candidates, not probabilities. Most exclusions reflect a failed contact or an out-of-range initial pressure. In particular, 14,924 local nonlinear solves reached the iteration limit. These were left unresolved and received no positive claim. This search is neither exhaustive nor evidence that more economical combinations cannot exist.

Across the eleven, the [best fixed-temperature partial costs](leaders.csv) with three pressure lines were **$41.74/t** under engineering prices and **$8.71/t** under stretch prices, selecting different materials. Use the [price definitions](../amine/ACCOUNTING.md). Each cost is the higher of the two yearly, product-weighted subtotals for the specified and stressed material, using equal calendar time on each of nine climates. [Rank code](rank.py) optimizes one common bed thickness. A result does not guarantee a price in every climate.

### Preserve the equilibrium pressure ratio when weather changes

Of the original candidates, **440** passed both scenarios at 25 °C for all three humidities. For these, change the hot setpoint with air temperature. With absolute temperatures, reference cold temperature T₀ = 298.15 K, reference hot temperature U₀ and new cold temperature T, use

    d₀ = 1/T₀ − 1/U₀
    U = clip(1/(1/T − d₀), 343.15 K, 393.15 K)
    p_end = clip(p_end,0 exp[(H/R)(1/T − 1/U − d₀)], 3 kPa, 75 kPa).

The reciprocal-temperature law preserves the affinity ratio until clipped. The pressure correction then attempts to compensate for the remaining change. The actual gas contains water and inert gas. Scaling **total** pressure by this factor is a control hypothesis, not a chemical-potential identity for carbon. Use the center settings unmodified at 25 °C.

The [additional 5,280 endpoint trials](weatherlaw.py) changed the number passing all 18 cases **from 11 to 97**. The [transition counts](transitions.csv) are 89 admissions, 3 losses, 8 retained and 340 still outside. The best three-line partial costs became **$38.44/t** and **$8.47/t**, respectively. The larger improvement was in eligibility. These settings were selected on the same climate grid. There is no field validation.

The stretch winner uses **n = 1**, M = 2.928 mol/kg, 7.48% of the benchmark water capacity, 4.14 times the fitted carbon rate and a velocity-to-thickness ratio of 7.124 s⁻¹. Its hot temperatures for 15/25/35 °C feed are 95.7/112.3/120 °C. The final pressures are 10.04/10.04/5.65 kPa. On the 25 °C, 50% RH test its nominal periodic yield is 1.329 mol/kg and the half-rate yield 1.211 mol/kg, far below its nominal 2.928 mol/kg **saturation** capacity. See [all qualifying cases](seasonal.csv) and [individual outputs](seasonal_best.csv).

## How far does the price still have to move?

At the cost-minimizing 6 mm thickness in the higher-cost interaction case for recipe 7258, the $8.47/t subtotal consists of $4.46 for electricity, $2.90 for heat, $0.35 for media and $0.76 for face area. Even **zero heat price** leaves that configuration above $5. The [joint price screen](joint_prices.csv) reoptimizes thickness as both utility prices scale down together from $30/MWh and $1/GJ.

| Partial target | Additional utilization relative to 90% availability | Maximum electricity and heat prices together | Preferred thickness |
|---|---:|---:|---:|
| $5 with no reserve | 100% | $16.00/MWh and $0.533/GJ | 7.30 mm |
| $5 with $1/t reserved | 100% | $12.06/MWh and $0.402/GJ | 8.01 mm |
| $5 with $1/t reserved | 50% | $8.95/MWh and $0.298/GJ | 11.06 mm |
| $5 with $1/t reserved | 25% | $4.51/MWh and $0.150/GJ | 17.27 mm |
| $1.13 with no reserve | 100% | $1.52/MWh and $0.0506/GJ | 15.70 mm |

The [illustrative 8 mm case](examples.csv) costs **$3.985/t** on this artificial grid at $12/MWh and $0.40/GJ. This is a reverse calculation of what would have to be true. It still needs a suitable lot of material, 5 years at $0.30/kg, a $5/m² face, stable pressure routing, 30 min turnaround and near-continuous low-price energy. The remaining $1.015/t must cover the entire unpriced balance if a claim of $5/t is to be made. None of these assumptions has been commercially verified. The [chronological transfer](CALENDAR.md) and [solar sizing](SUPPLY.md) show how fragile that number is.
