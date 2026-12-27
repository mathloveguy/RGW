# Can the remaining exhaust replace purchased heat?

[Three-contact geometry](COMPACT.md) · [Calculation](residual.py) · [Results](residual.csv) · [Heat profiles](HEAT.md)

**Keeping the preheater fixed gives too little high-temperature heat.** Reassigning its gas to a heat pump saves more on paper. Even reversible delivery at 145 °C gives $5.882/t in the three-contact model before end plates and $6.025/t with end plates. These are favorable operating sensitivities. The pump itself has no capital charge and neither result meets the $5.84 target.

## What the fuel bill can buy

In the local three-contact design, supplementary heat is 0.10547 GJ/t or 3.754 MW. At $4.3694/GJ, removing the whole fuel expense would reduce $6.264/t to $5.803/t. That calls for at least 3.453 MW of free external heat to hit the target at unchanged operating costs. At the full 3.754 MW, the replacement price must be below about $0.350/GJ. Free heat would leave only $295,000 installed for all missing costs. With the end plates, even removing the fuel charge leaves $5.911/t.

The preheater has already cooled the assumed gas from 160 to 100 °C. Even an unlimited source at that residual temperature would require at least 1 − 373.15/416.75 of the delivered duty as electrical work for delivery at the lowest temperature in the final trim, about 143.6 °C. Credit a full GJ of avoided tower load per GJ of supplemental heat supplied and charge only $0.06728/kWh. The result is still $5.960/t. This is the minimum_USD_t column. It holds the other flows and installed capacities fixed.

## Reallocate raw heat before spending money

For each saved bed use the 273 feasible heat profiles returned by the [allocation routine](allocate_heat.py), with gas temperature drops from 0 to 60 K in steps of 5 K. Reprice preheater area, fan, supplemental fuel and variable cooling from the same reference point. The selected hours require no auxiliary chilling on the marginal tower load. Keep the phase, dryer, valves, primary chiller sizing and product controls fixed. A different heat clock requires another coupled replay.

Assume a constant sensible capacity C in GJ/t/K from the [inlet model](../pressure/model/inlet.py), down to 40 °C. Exclude latent recovery. Let T be the current gas temperature in K. For each increment dQ delivered at a fixed temperature H and fractional heating COP relative to Carnot e, allow the same temperature approach d on both sides. Use direct transfer at T ≥ H + 2d. Otherwise, the fraction supplied by electricity and the gas cooling equation are

    w = [1 − (T−d)/(H+d)] / e
    −C dT = (1−w) dQ.

For A = e(H+d) and B = H + 2d − A the gas temperature after pumped duty Q is B + (T₀−B) exp(−Q/(CA)). Its sensible heat supplies C times the temperature drop. Electricity supplies the balance. Give a cooling credit only on heat removed from the gas. If power costs P per GJ, fuel costs F per GJ and variable cooling costs V per GJ, stop replacing fuel at w = (F+V)/(P+V), the 40 °C floor or the end of supplementary demand, whichever occurs first. Also allow leaving the fuel bill unchanged. Require the residual fuel to respect the original direct heat limit. Buy one 250 Pa gas-side fan allowance if using this path. Zero preheater drop means all raw gas is available for the final duty.

| Assumed delivery at 145 °C | Before end plates ($/t) | With end plates ($/t) |
|---|---:|---:|
| Original supplemental fuel | 6.264 | 6.432 |
| Reversible, zero approach | 5.882 | 6.025 |
| Reversible, 5 K each side | 5.952 | 6.101 |
| Half Carnot heating COP, 5 K each side | 6.200 | 6.373 |

The selected preheater drop is zero in all six alternatives above. The last two columns in the half-Carnot comparison save $0.064/t and $0.059/t before capital. At those savings even an extra half million dollars of installed cost uses about $0.063/t. No installed pump price has been established. Net climate effects also require marginal electricity emissions.

For comparison, the cascade_price column allows every GJ to enter at the **lowest** trim temperature, credits ideal work production above it and credits the full delivery against cooling, with no extra fan when the preheater is removed. Its $5.777/t before end plates corresponds to about 136 °C, below the reaction temperature. The relaxed $5.914/t including end plates still misses the target. This relaxation helps identify why an inexpensive result can disappear when the heat service is specified. No claim of a universal lower bound follows from a finite set of profiles.

## How cheaply would the pump have to be installed?

For either three-contact point at half Carnot and 5 K per side, the model purchases 5.797 kWh/t of extra electricity and supplies 0.15767 GJ/t of pumped heat. At 128.13 t/h these mean 743 kW electric and 5.612 MW thermal. The implied aggregate heating COP of 7.56 includes the small lifts at the hot end. It would require a variable-temperature recovery system. A single fixed evaporator does not realize this calculation.

Divide the savings above by the [annual cost per installed dollar](../pressure/model/common.py) and then by 5,612 kW. The entire recovery system may cost **$90.57/kW thermal** without end plates or **$83.28/kW thermal** with them merely to break even against the corresponding fuel design. These are price ceilings using the modeled mean duty with no spare capacity. They include any new direct exchanger, controls and integration that the operating calculation omits.

With end plates and free installation of the half-Carnot system, the budget for installed bed conductance increases from $54.15 to **$63.63 per kW/K** at unchanged media price. An installation at the break-even price consumes that increase in full. Even the zero-approach reversible result with free installation leaves a deficit equivalent to $1.48 million installed. A project able to reduce the bed cost directly need not depend on a large heat pump to achieve the same saving.
