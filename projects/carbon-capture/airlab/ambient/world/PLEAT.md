# A short, double-ended Fiban cassette

[Decisions](README.md) · [Code](fold.py) · [Geometry selection](choice.csv) · [All trials](pleat.csv) · [Test](BENCH.md)

A 1 mm mat contains just 0.372 kg per square metre. In the 2025 Riyadh replay the flat panel allowance alone costs $84.10/t. A deeper packed bed could reduce this penalty but would lengthen the heat and mass transfer paths. Instead stack parallel 1 mm mats at 1 mm spacing. During dry collection, alternating end masks create inlet and outlet channels with air forced through the mats. During wet release, open **both** ends of each channel to a common vapour plenum. This halves the longest gas path and reduces the channel part of the diffusion resistance by a factor of four. Short screens and masks are a new expense. Their allowable price is part of the calculation.

The working substance is the [carbonate form of Fiban A1](METHOD.md). The model uses measured material properties and a proposed joint equilibrium. Pressure-supported withdrawal, one-hour kinetics, uniform temperature, shelf life and the mechanical arrangement remain unverified. The air and gas pumps use electricity. Passive here refers to water uptake driving release locally and diffusive delivery of vapour to the fibres.

## Dry air

For sheet thickness d, gap s and channel length L, one square metre of frontal area carries L/(d+s) square metres of active sheet. Ignore margins. At superficial speed u across the sheet use a linear sheet resistance r = 1,000 Pa per m/s, varied between 500 and 3,000. For channel flows qᵢ,qₒ per unit width and pressure difference Δp, laminar planar flow gives

    qᵢ′ = −2u,     qₒ′ = 2u,     pⱼ′ = −12μ qⱼ/s³,     Δp = r u
    Δp″ = 4(12μ/s³) Δp/r,         γ = L sqrt[12μ/(s³r)].

The closed inlet-channel end has qᵢ(L)=0 and the opposite closed end has qₒ(0)=0. The symmetric cosh solution gives minimum/mean = γ/sinh γ and peak/mean = γ/tanh γ. Increase the target mean flow by the reciprocal of the minimum ratio. Count the extra feed carbon with no extra product. Charge inlet to outlet pressure

    ΔP = r ū [γ/tanh γ + γ²] + ρ (2L ū/s)²

including a combined loss coefficient of two at the maximum channel speed. Use μ = 1.85×10⁻⁵ Pa s and ρ = 1.18 kg/m³. Require channel Reynolds number below 1,000 and maximum local sheet velocity below the reference tube speed. These proxy tests cannot establish uptake. Keep 65% fan efficiency and the [same inventory criteria](METHOD.md).

## Wet counterdiffusion

Use paired CO₂ and water pressure targets. The channel mouth has 4,700 Pa CO₂ and 0.80 pₛ + 300 Pa water. Wet bulk total pressure P = 5,000 + 0.80 pₛ is taken constant. The design keeps the deepest CO₂ at most 5,000 Pa, hence local RH at least 80%. Evaluate **water uptake** over the entire mat at the higher mouth RH and **residual carbon** at the 5,000 Pa end. Live inert gas during startup can consume the small pressure margin. The transport model treats the established wet gas as binary, while retained inert contributes to the collected dry impurity.

For dilute gases use the [NIST TN 2279 correlation for CO₂–water vapour](https://nvlpubs.nist.gov/nistpubs/TechnicalNotes/NIST.TN.2279.pdf#page=13), T in K. At 101,325 Pa use ln(D₀ in cm²/s) = −10.298 − 180.060/T + 1.597 ln T. Scale D inversely with pressure, hence cD = 101325 D₀/(RT) in SI. Use effective in-sheet diffusivity 0.20 D as a hypothesis.

Let jC and jW be positive peak wall fluxes of outgoing CO₂ and incoming water. Use per kg gross carbon release and wet minus dry adsorbed water plus a vapour space allowance of 12 L/kg at the mouth water pressure. Multiply both by the 0.37222 kg/m² sheet loading and by a peak factor κ, then divide by 2 × 3,600 s. The two sheet faces share the transfer. Vapour that leaves through the mouth with product is separately paid for at the header. For one channel end, x runs inward to h = L/(number of open ends). Axial species fluxes are −2(h−x)jC/s and 2(h−x)jW/s. Substitution in the isobaric binary flux law gives

    dpC/dx = 2(h−x) [(jW−jC)pC + P jC] / (s cD).

This includes the net gas motion arising from unequal counterflows. Integrate and add a full-flux path d/2 through the sheet at 0.20 D. With δ = P jC/(jW−jC),

    pC,deep = (4700 + δ) exp[(jW−jC)(h²/s + d/(2×0.20))/(cD)] − δ.

The water flow exceeds the CO₂ flow here. Test the worst hourly combination. The assumed peak factor bounds both species pointwise in time and area. Uniform flux at their peaks is a stress case since the right side increases with either flux while 0 < pC < P. Condensation, liquid films, pressure-driven loss, transient holdup, swelling, poor header mixing, and residual air require measurement. Exceeding the limit rejects that geometry under the specified peak test. Passing it cannot certify a gas path.

## Money, void and heat

Total communicating volume per kg is 0.586/372.22 + 0.00035 + s/(372.22d) m³, including header and channels. Reduce residual dry air to 250 Pa. Count gas left in the cassette at 5 kPa CO₂ and 80% RH as lost. Use the mouth pressure to price wet compression. Apply $0.15 per m² of internal sheet for additional spacers and masks, annualized with the same 9.5% as the $5/m² frontal allowance. These are hypothetical budgets. The matched flat comparison uses the same header, purge, mouth pressures and mat resistance without channel voids or the extra internal cost.

At each wet hour the vapour source needs approximately 44 kJ per mol of incoming water, including trapped gas and product vapour. Let Δw be the wet minus dry adsorbed water and g the gross carbon release, both in mol/kg. Credit either zero or 80% of 45 Δw − 60 g kJ/kg of local wet heat. Even before losses, transferring that 80% within an hour to a liquid source at the mouth vapour dew point requires

    UA ≥ 0.80(45 Δw − 60 g) / [3.6(Twet − Tdew)] W/K per kg.

Assume instantaneous thermal matching and merely compare the resulting heat duties with [$27.05/MWh](../SOLAR.md). At Riyadh the unpriced wet service adds $283.92/t if bought without recovery, or $67.17/t with that match, requiring up to 77.61 W/K per kg. The permissive bulk dry heat test adds $39.89/t. The [isothermal sensitivity](PREHEAT.md) charges a different dry duty and should be used separately.

## Selection and failures

Use 2023 flat inventory passes to choose a single geometry. Minimize the worst ratio of component cost to original flat cost across those points. Search gaps 0.50, 0.75, 1, 1.25, 1.5, 2, 2.5 and 3 mm with lengths 2 to 27 mm by 0.5 mm. Exclude ratios of internal to frontal area at or below one. All cases must satisfy the dry, wet, purity and recovery checks. Selection used 2023 numerically, with prior knowledge of weather patterns and exploratory results in both years.

| Trial | 2023 gap × depth | Worst 2023 cost ratio | 2025 passes at the common 1 × 9.5 mm |
|---|---:|---:|---:|
| Both ends, κ = 2 | 1 × 9.5 mm | 0.422 | 13/13 |
| One end, κ = 2 | 0.75 × 4 mm | 0.602 | 0/13 |
| Both ends, κ = 4 | 0.75 × 5.5 mm | 0.506 | 0/13 |

The common design has 4.75 m² of mat per frontal m². Its worst 2025 ratio is 0.481. At 1 × 40 mm all thirteen fail the vapour test even though arithmetic cost decreases. Halving or tripling the sheet resistance retains thirteen passes under the stated fan model. At Riyadh the matched flat comparison costs $117.83/t, the original flat $115.75 and the selected stack $55.65. The latter includes $30.92 for electricity and water, $4.05 for media, $18.11 for frontal structure and $2.58 for internal support. The maximum *total* additional internal structure allowance to match the original flat panel there is $3.64/m² of active sheet before thermal service. This is an opportunity to reduce area costs. It leaves no credible route to $5/t.
