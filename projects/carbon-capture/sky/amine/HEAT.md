# How much exhaust heat can the next bed actually use?

[Locked settings](TRIAL.md) · [Cycle model](MODEL.md) · [Cumulative matching](pinch.py) · [Results](pinch.csv)

At 25 °C, 50% RH, 100 kPa and 420 ppm dry, model 1 yields 1.148 mol CO₂ per dry kg on design A. The cartridge also releases 3.946 mol of water. Directing the hot wet gas into separate pressure lines increases its dew point and improves the value of its heat. The same temperature difference that enables heat exchange also limits what the next cartridge can accept.

| Design | Pressures in kPa absolute | Heat before recovery, GJ/t | Exhaust cooling to 30 °C, GJ/t | Minimum external heat, GJ/t | Increment saved by exhaust after solid recovery, GJ/t |
|---|---|---:|---:|---:|---:|
| A | 3 | 8.564 | 0.285 | 5.889 | 0.274 |
| A | 18, 3 | 8.564 | 2.940 | 5.779 | 0.385 |
| A | 35, 12, 3 | 8.564 | 3.166 | 5.674 | 0.490 |
| B | 10 | 8.586 | 2.927 | 5.698 | 0.277 |
| B | 35, 10 | 8.586 | 3.271 | 5.595 | 0.380 |
| B | 50, 25, 10 | 8.586 | 3.358 | 5.564 | 0.411 |

**An 8 K minimum approach is assumed here.** Each number applies to a separate cycle with the same air feed condition. Within each design, the exact same simulated vent slices are repriced. Model 1, design A, three lines makes 3.166 GJ/t available in the exhaust cooler. Only **0.490 GJ/t** can additionally displace external heating in the ideal network after crediting the lean bed. Adding both the full condensate heat and full sensible heat recovery would substantially overstate the saving. The sum of all sources below the pinch cannot supply an unmet demand above it.

## Derivation

Consider a steady bank of staggered beds. Grant perfect timing or lossless storage and no work to exchange heat. Give each exhaust line its own cooler. No heat pumps, supplementary steam, compression heat or heat exchange with the atmosphere above ambient are credited. The cooling system still has to dispose of unmatched heat.

1. Use [exchange.cpp](exchange.cpp) to solve the same equilibrium model with conserved inventory for each half-degree during closed heating of the rich bed and subsequent closed cooling of the lean one. The [ramps](ramps.csv) report state energies and water activity. Calculate hot hold duty as total regeneration heat minus closed warmup.
2. Each pressure line receives a subset of the same [gas slices](slices.csv). At temperature T and pressure P with G noncondensable moles, the vapor moles are the lesser of total water and G pₛ(T)/(P − pₛ(T)) when P exceeds saturation pressure. Otherwise all the water stays in the gas. Use gas heat capacities from the [model](MODEL.md), 44 kJ/mol vaporization at 25 °C and a liquid-minus-vapor heat capacity of 0.0415 kJ/(mol K). Integrate the gas and retained liquid down to 30 °C. No credit applies for the latent heat of water that remains vapor at that point.
3. Let D(t) be the total heat demand above temperature t, including the isothermal hot hold. Let S(t + Δ) be all source heat above t + Δ. For each t at least D(t) − S(t + Δ) must be external because all colder sources fail the temperature requirement. With arbitrary stream splitting and an unrestricted hot utility above the highest requirement, a descending cascade can use all surplus at lower temperatures. Its minimum utility is the largest positive deficit. The [screen](pinch.py) discretizes this at 0.5 K with approaches of 3, 8 and 15 K. For continuous temperatures this sampled maximum is a lower bound. Equipment and storage losses increase requirements.

No present source is hotter than the isothermal hold. Thus at any positive approach **the entire hold is external**. For A in this example it is 4.964 GJ/t, before heating the bed. The strongest lever to investigate is moving part of the release to a lower temperature where the outgoing bed could supply it. The pressure penalty must be measured simultaneously.

## Scope relative to recent work

[Water phase-change recovery with mechanical vapor recompression](https://www.sciencedirect.com/science/article/pii/S1385894726030342) and [multistage steam recovery](https://www.sciencedirect.com/science/article/pii/S0196890426005005) already investigate related thermal integration. The latter reports about 90% sensible recovery in a modeled system with steam transfer. That fraction cannot be applied to every heat term here. Neither literature result validates this cartridge, switching schedule, materials lifetime or cost.

Rebuild `ramps.csv` by running the compiled `exchange` executable in this directory with its standard output directed to that file. Run `python3 -B pinch.py` after the [assay](assay.cpp). This analysis uses no fitted heat transfer coefficient. The question is whether a passive match is thermodynamically available at all.
