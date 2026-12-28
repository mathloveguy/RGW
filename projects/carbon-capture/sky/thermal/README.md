# Can the cartridge stay hot enough?

[Lab plan](../proposal/README.md) · [Two refined cycles](closure.csv) · [Annual transfer](RESULTS.md) · [Heat network](../cascade/README.md) · [Isothermal predecessor](../relay/README.md)

**Run a paired calorimetric test before buying the extra pressure line.** At 25 °C, 50% RH and 100 kPa the model predicts $2.98/t room for improvement on an ordinary air feed. The additional fittings, cooling and pumps must fit inside this saving. Wet gas handling and bed temperature are measurable ways to falsify the idea. Releasing less CO₂ can erase the gain even when the power meter reads lower.

## A numerical prediction for 10 g of dry medium

The reference uses the [Lewatit calibration, interaction hypothesis 1](../amine/MODEL.md). Supply 420 ppm dry, 0.072 m/s through a 12 mm bed, 75% integral air endpoint. Cold withdrawal targets **1 kPa residual inert partial pressure**. Budget 900 s sealed heating, 900 s withdrawal and 900 s cooling. The cold purge itself is modeled with an energy debit but zero additional elapsed time. Include actual purge and switch time in a trial. Heat from 118 °C with a 110 °C bed ceiling, 10 W maximum and G = 0.30 W/K. Model a common hot relaxation of 0.010/s at 110 °C and 20 kJ/mol activation. Use a 30 °C cooler. These are comparison conditions, subject to equipment and materials review.

| Periodic response at 0.5 s resolution | [Single](time315.csv) | [Split](time318.csv) |
|---|---:|---:|
| Header pressure, absolute | 3 kPa | 18 kPa for 540 s, 3 kPa for 360 s |
| Air exposure, h | 2.0235 | 2.0073 |
| CO₂ out, g | 0.5053 | 0.5013 |
| Water withdrawn, g including vapor | 0.7087 | 0.7050 |
| CO₂ after 180 s / approximate uptake | 51.4% | 46.4% |
| Net dry CO₂, cycle average | 99.937% | 99.937% |
| Inventory-adjusted feed recovery | 74.995% | 74.995% |
| Minimum temperature during discharge, °C | 95.18 | 95.95 |
| Heating peak, whole cycle / discharge only, W | 10 / 6.85 | 10 / 6.61 |
| Initial cooling peak magnitude, W | 25.32 | 25.32 |
| Pump intake gas, L at actual inlet | 42.70 | 9.13 |
| Vacuum including purge at 60% efficiency, J | 341.7 | 144.8 |
| Gross delivered heat, kJ | 4.663 | 4.653 |
| Electricity including dense work, kWh/t | 327.84 | 220.26 |
| Gross delivered heat, GJ/t | 9.229 | 9.282 |
| Face and charge, USD/t | 29.34 | 29.40 |
| Partial price with $30/MWh and $3.50/GJ | **$71.47** | **$68.49** |

The change in modeled output rate is −0.22%. The split moves 77.46% of its recovered CO₂ on the early line. It has room for only **1.24 mL of extra inert gas** at 25 °C and 100 kPa per cycle before missing the 99.5% dry floor. Positive displacement, valve gas and ballast all matter. Compare the [pump incompatibility calculation](../compression/README.md). The gross saving permits approximately 179 J of incremental electricity per split cycle at this tariff or $32.5/m² installed at 7.5% annualization with no additional operating cost. These are alternatives from the same budget. A 10 g bench pump can easily exhaust it. Compare actual input power and use supplier curves for any scale claim.

**Two separate protocols.** The central test uses a fixed 540 s switch. An adaptive controller would see 46.4% at 180 s, change immediately to low pressure and follow a different path. The annual study uses a 76.5% air endpoint, weather in sequence and single-cycle rejection. Its clocks and price should never be mixed with this table.

## What could reverse the result?

[7,920 combinations](plan.py) include 6,861 passes, 741 contact screens, 158 absent contact endpoints and 160 pressure screens. See [status](status.csv), [central sensitivities](center.csv), [primary cells](operating.csv) and [matched comparisons](transfer.csv). Failed cells contribute no paired prices. The design oversamples the reference around the chosen hardware. Do not interpret counts as odds.

| Reference A at 60% switch time | Eligible pairs of 9 | Split cheaper | Median saving, USD/t | Smallest saving |
|---|---:|---:|---:|---:|
| G 0.10 W/K, k 0.010/s | 8 | 6 | 1.38 | −0.93 |
| G 0.30 W/K, k 0.010/s | 9 | 9 | 2.63 | 1.75 |
| G 0.30 W/K, k 0.003/s | 9 | 6 | 1.08 | −4.68 |
| G 0.30 W/K, k 0.001/s | 6 | 0 | −3.24 | −11.81 |

The nine cells have 15/25/35 °C and 20/50/80% RH. Hold power, activation, housing and flow limit at their central values. A slow bed may remain hot because little material comes off. A temperature trace alone cannot qualify a cartridge.

[Rezo et al., Table 4](https://doi.org/10.1002/ceat.70349) report heat transfer coefficients 32.8 and 269 W/(m² K) for wall-air and sorbent-wall in an adsorption model. Two equal face areas, each 0.010/(476 × 0.012) m², with these resistances in series would give **0.102 W/K**. That calculation only motivates testing a lower coefficient. Neither coefficient characterizes this vacuum assembly. Re-estimate from separate thermal transients, reporting plate and internal gradients. [Geometry and heat transfer in TVSA, Eq. 10](https://pubs.rsc.org/en/content/articlepdf/2026/ya/d5ya00336a#page=9) motivate measuring area and path length explicitly.

## Finite energy and mass

* [Contact](../amine/face.hpp) uses 28 axial cells, implicit 10 s steps. Conditional on a permissible endpoint, homogenize to the last air temperature, flash, and evacuate inert using the cold equilibrium law. No new heat charge is assigned to this equilibration. Return the complete residual C and water after each cycle until the larger inventory change is below 0.0003 mol/kg. Guard purity at 99.5% dry and recovery at 74.5% including the inventory allowance. Added free space is 2 mm times the bed face. The wall contributes 2.4 kJ/(m² K) per face footprint. Treat it as thermally isolated during intake and reset at ambient. Measure real wall losses and time to homogenize.
* [Thermal path](plate.hpp) applies the [finite site relaxation](../relay/README.md) during closed heating, discharge and cooling. At trial temperature T, the rate is k_hot exp[(E/R)(1/T_hot − 1/T)]. For a held valve the group sweeps at most 3 L/(kg s) of actual chamber volume. Maintain a 5% pressure margin over the selected header. If closed, swept volume is zero. A common time constant, spatially uniform bed temperature in regeneration, instantaneous inert equilibration and absence of internal condensation are testable approximations.
* Let U = dry sensible + wall sensible + total molecular sensible − binding − inert binding − pV. In kJ/kg, each step satisfies U_new − U_old + H_out = Q. Use the old total inventory for the sensible increment because extracted gas carries enthalpy at the new temperature. Update upper-layer water binding for the temperature dependence of latent heat before relaxing the sites. Heating power is min(cap, G × positive source approach), reduced as needed to hold the set point. Cooling power is −G × positive ambient approach, with no refrigeration. The root solve enforces the energy balance simultaneously with pressure, site state and valve. Cooling extends until within 2 K of ambient, up to four times the nominal cooling period. Return to intake temperature is free. Treat cooling demand as a separate design requirement.
* The [coarse scan](summary.py) uses 3 s. On the refined pair the separately accumulated endpoint energy change plus exit enthalpy minus integrated external duty differs by 2.15 and 2.29 × 10⁻⁶ kJ/kg. This checks numerical bookkeeping, not the validity of the heat model. Moving from 3 to 0.5 s changes the price difference by about $0.01/t but the apparent single-line peak rises from 18.40 to 27.07 L/min. The [edge analysis](../relay/README.md) shows why the sampled peak is insufficient for hardware sizing.
* Annualized face and media use [the same price cases](../amine/ACCOUNTING.md) with the computed turnaround and **no heat recovery credit**. The alternative all-electric column uses the modeled heating duty at supply temperature and half Carnot COP from ambient minus 5 K. No duty for cooler fans, drying or water treatment. The [grade network](../cascade/README.md) assesses heat reuse separately.

## Rebuild

From this directory with absolute scratch directory R, the central traces require only the first three commands.

```sh
python3 -B plan.py > "$R/hardware"
c++ -std=c++17 -O3 bedtest.cpp -o "$R/plate"
awk 'NR==1 || $1==315 || $1==318 {if(NR>1)$11=.5;print}' "$R/hardware" | "$R/plate" . > closure.csv
"$R/plate" < "$R/hardware" > "$R/thermal.csv"
python3 -B summary.py "$R/thermal.csv"
```

The large scan is unnecessary to recompute either the [annual ledger](RESULTS.md) or the [heat network](../cascade/README.md).
