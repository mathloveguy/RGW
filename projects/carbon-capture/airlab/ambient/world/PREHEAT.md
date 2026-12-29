# Can indirect warming open more climate windows?

[Climate decisions](README.md) · [Code](preheat.py) · [Every treatment and failure](preheat.csv) · [Transferred choices](comparison.csv)

**Yes for operating hours, at a high heat cost.** Compare the same [folded cartridge](PLEAT.md) with two ways of maintaining an isothermal dry contact. In one, each dry and wet hour follows ambient temperature. In the other, use an indirect sensible air heater and hold the cartridge at 25, 35 or 45 °C for both hours. All cases still use moisture for release. There is no high-temperature regeneration of the sorbent. These prices charge an illustrative heat service. They are separate from the unpriced thermal service in the component comparison.

## Method

Hold total pressure and vapour partial pressure fixed through the heater. For target temperature T*, use outdoor T between 5 °C and T* in both hours. There is no refrigeration, intrinsic dehumidification or heat below 5 °C. The dry hour needs incoming vapour pressure ≤0.13 pₛ(T*). The caps are approximately 412 Pa at 25 °C, 732 Pa at 35 °C and 1,247 Pa at 45 °C. Heating alone can seldom dry tropical air to this last limit. All measured RH values are considered for this inlet transformation. In the unheated case use the [original 25–45 °C rule](METHOD.md). Each wet hour still uses liquid water. Hourly pressure determines feed moles, gas flow and equilibrium. Preheating leaves CO₂ in ordinary air at 420 ppm dry.

For each hour write Cc and Ch for cold and warm exhaust heat capacity flows integrated over the hour in kJ/K per kg of medium. Include inlet humidity and newly evaporated water on the hot side, subtract captured carbon and include the flow increase needed by the worst channel. Let ΔT = T* − Tair. Use an 80% sensible recuperator with no mass transfer. The heat recovered R is the positive part of the minimum of

    0.8 min(Cc,Ch) ΔT,    Cc(ΔT − 2),    Ch(ΔT − 2),    Ch(T* − Tdew,out − 2).

This limits both terminal approaches and avoids deliberate condensation in the air exchanger. If the bypass itself is closer to saturation than the 2 K margin, take no credit. Calculate the mean UA requirement as R divided by 3.6 times the countercurrent log mean temperature difference. Charge 30 Pa combined pressure loss during recovery at the expanded exhaust volume and 65% fan efficiency. The comparison also includes an alternative with no heat recovery or added air exchanger.

The external dry heat is Cc ΔT − R plus max(0,45 Δw − 60 Δc) kJ/kg, with Δw water released and Δc CO₂ adsorbed. The latter term keeps the whole dry contact isothermal. A moving drying front with ambient cooling could need less external heat. Charge the [matched wet duty](PLEAT.md), liquid warming at 75.3 J/mol/K, one initial dry-state water charge and 3 kJ/K per kg for dry medium plus frame, with additional heat capacity for retained liquid. Charge positive temperature increments only. Assume return to ambient during idle periods. Ignore idle loss within contiguous strokes. All latent heats, matching fractions, frame heat capacity and heat transfer coefficients need measurement. A local wet bed colder than T* or a pinch at the pore surface can invalidate the assumed material state.

Use the [same component prices](METHOD.md) plus $5 per frontal m² for the recuperator annualized at 9.5%. Apply $27.05/MWh to all external heat as a common stress based on a [published Madrid solar heat comparison](../SOLAR.md). This is neither a local quote nor evidence of 24-hour solar output. The weather inputs here contain no solar flux. Storage, backup service and exchanger detail would need separate design. The model does not charge full plant labour, infrastructure, pressure shells, drying to specification, storage or net climate losses.

## Transfer

For each point, choose the lowest heated subtotal among valid preheater cases and the matching unheated-air isothermal case in 2023. Use that same option in 2025, retaining ineligible points. All 34 valid preheater choices used the recuperator. At 3 points the 2023 unheated-air option was cheaper. At the other 31 points the choice was 35 °C for two and 45 °C for 29. Forecast knowledge is granted for slot timing. These are exploratory engineering comparisons.

| Point | 2025 cycles with unheated air | Fixed alternative | 2025 cycles with preheat | Preheated air duty after recovery | External heat, all steps with preheat | Isothermal subtotal, unheated / heated air |
|---|---:|---:|---:|---:|---:|---:|
| Riyadh | 1,315 | 45 °C | 4,124 | 2.31 MWh/t | 13.98 MWh/t | $396 / $429 |
| Phoenix | 605 | 45 °C | 3,514 | 2.69 MWh/t | 14.42 MWh/t | $430 / $443 |
| Calama | 138 | 35 °C | 3,645 | 2.31 MWh/t | 15.51 MWh/t | $611 / $468 |
| Delhi | 192 | 45 °C | 2,022 | 3.01 MWh/t | 14.71 MWh/t | $538 / $466 |
| Daejeon | 0 | 45 °C | 928 | 4.97 MWh/t | 17.39 MWh/t | — / $581 |

In Riyadh the 45 °C option saves 8.58 MWh/t of sensible heating via recuperation but still consumes 8.89 MWh/t to desorb water in the dry step. Its heat price at parity with unheated air is $3.88/MWh, holding the two response models fixed. Newman illustrates transfer risk. The 2023 selection retained the ambient inlet, whereas in the replay it cost $4.64/t more than preheated air. In Daejeon the recuperator requires a peak hourly UA of 52.5 W/K per kg and adds 24.7 kWh/t of fan work. A comparison without recuperation there costs $945/t.

The cheapest valid 2025 transferred subtotal including this heat stress is $396.14/t. Between 13.24 and 15.41 m³/t of make-up water remain across the 34 transferred choices. The counterdesign expands usable climate windows, but neither more annual cycles nor a heat exchanger removes the economic constraint from water turnover.
