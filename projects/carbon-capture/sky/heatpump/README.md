# One electrical meter, with no bought heat

[Calculation](electricity.hpp) · [Survivors](admitted.csv) · [Best trade-offs](best.csv) · [Weather and casing](CALENDAR.md) · [Comparison with the two-utility case](../target/README.md)

Can a system run in ordinary air without access to an unusually cheap heat source? Take heat from the environment through a heat pump and count every modeled electricity input. The other parts of the plant are still unpriced. An illustrative mechanical response sufficient for the two-utility calculation is **not** evidence for this all-electric case.

## A result worth pricing before fabrication

The best common electricity ceiling at a **$5/t partial budget** in this search is **$7.27/MWh**. Keeping $1/t for unpriced items lowers it to $5.57/MWh after resizing. The figure uses $0.30/kg media lasting five years and a $5/m² face, with no price assigned to the heat pump, vacuum system, drying, piping or labor. There is no commercial bid. A low spot price available for a few hours does not support a full calendar.

| Best within the tested domain | Maximum sustained electricity price at $5/t |
|---|---:|
| One heat delivery temperature, 50% of Carnot COP | $7.27/MWh |
| Variable delivery temperature during closed heating | $7.59/MWh |
| One temperature without recovery | $5.48/MWh |
| 40% of Carnot COP | $6.20/MWh |
| 60% of Carnot COP | $8.21/MWh |

At $12/MWh the best one-temperature subtotal after selecting thickness again is **$7.75/t**. At $30/MWh it is **$17.96/t**. A separate $1.13/t budget has an electricity ceiling of just $0.98/MWh. A $19/t budget allows up to $31.88/MWh on another recipe before omissions. These dollar targets do not all describe the same service or price year. See [the benchmark definitions](../physics/README.md). None is demonstrated as a capture or removal price.

### What the selected material would have to do

The [winner](detail.csv) is a computed response, number 7269 in **this** design set. At 25 °C it has 2.939 mol/kg saturation capacity, 6.973 Pa half pressure, 107.15 kJ/mol binding heat, a single Langmuir population, 6.96% of reference water capacity and 8.71 times the reference uptake coefficient. Its 7.857 mm depth gives a 0.0780 m/s face speed. Hold hot at 89.6 °C in the center condition. Withdraw above a high header for 360 seconds and the low 4.46 kPa header for 240 seconds, then cool. The [first search](../target/CALENDAR.md) numbered its hypothetical materials separately.

The [one-second repeat](trial.csv) gives 586.22 kWh/t in the adverse case averaged across the nine weather cells by production. This includes 38.08 for the fan, 61.70 for removal under vacuum, 82.65 for compression after atmospheric pressure, and **403.79 for heating**. Delivered heat is 3.472 GJ/t. The utility subtotal at $12/MWh is $7.03/t, and the media and face add $0.738/t. The two-second search gave 586.30 kWh/t. Agreement on total energy does not validate peak flow, kinetics or scale-up. Heating and the quantity of energy available at low cost are more consequential here than adding a third pressure line.

## Design and constraints

1. Use a scrambled 10-dimensional Sobol design with seed 282. Out of 8,192 draws, [6,832](space.py) meet the binding-heat and half-pressure search limits. Restrict to a positive [affinity drive](../target/AFFINITY.md). At 25 °C, convert a proposed ordinary-site swing f from 0.10 to 0.80 into D = 4 atanh(f). At proposed hot T and low pressure p, choose H = R[D + ln(p/42 Pa)]/(1/298.15 − 1/T). Vary the centered half-pressure 42 exp(−D/2) Pa by a factor of 0.5 to 2. Restrict H to 60–115 kJ/mol and half pressure to 2–60 Pa. This creates a search coordinate, with no claim about synthesis.
2. Search saturation capacities 1.5–3 mol/kg, steepness 1, 2 or 4, water-only capacity 5–50% of benchmark, uptake coefficient 1.5–10 times reference, and air speed divided by depth 2–15 s⁻¹. Vary center hot temperature from 85 to 115 °C and low pressure 3–36 kPa. The high line is the geometric mean of low pressure and 101.325 kPa. Select zero, 20%, 40% or 60% early time. Use the [reciprocal-temperature rule](../target/README.md).
3. Require all nine 15/25/35 °C and 20/50/80% RH combinations at 420 ppm dry, 100 kPa. Use the [timed-release calculation](../relay/README.md), 24 cells, 10 s uptake, 76.5% charging endpoint, 2 kPa cold air purge and 30 min turnaround, evenly divided. Require ≥15 min air exposure, peak ≤65 °C in the contact model, at least 99.5% combined dry CO₂ and 74.5% inventory-adjusted recovery. Charge dense compression to 15 MPa. Numerical screens confer no equipment rating.
4. Stress first. Collapse the carbon step to one, halve the input uptake coefficient and use hot relaxation 0.003 s⁻¹. Test the nominal step, full uptake and 0.010 s⁻¹ hot relaxation only on survivors. Stop a recipe at first failure. [Rejections](outcomes.csv) count the first reason, including numerical failures. Codes 4, 10 and 11 indicate numerical or convergence issues, 5 an absent endpoint, 12 a hot pressure screen, 15 a contact screen, and 21 inadequate purity. **199** sampled recipes survive both cases. This is a sampling result, not a probability.
5. Hold the ratio of face speed to bed thickness fixed. Over 6–30 mm the fan penalty is a constant plus positive quadratic and cubic terms in depth. Face cost varies as reciprocal depth. For a proposed nonnegative electricity price, each material state has a convex subtotal in depth. The sublevel sets are intervals and their intersection is an interval, so the **largest affordable price across both** is quasiconcave in depth. Search the one-dimensional superlevel objective and check endpoints. At a negative headroom the trial receives no positive price. Equal calendar time across air conditions implies production-weighted variable bills. [value.py](value.py) optimizes one common thickness for both states. The value field at a fixed tariff stores remaining dollars per tonne. At a tariff ceiling it stores dollars per MWh.

## Heat and electricity balance

The [IEA HPT Annex 58 equipment sheet](https://heatpumpingtechnologies.org/content/uploads/sites/70/2024/11/enerin-hoegtemp-v3.pdf#page=2) describes high-temperature heat-pump performance including an example near 50% of the Carnot heating COP. This motivates the sensitivity range. It does not establish this system's part-load performance, air source, frosting losses or temperature glide.

Use the outdoor temperature minus 5 K as cold source S. Set the hot utility U 8 K above the hot bed. Charge heat Q as electricity Q(1−S/U)/η with absolute temperatures and assumed Carnot fraction η. The variable-temperature arm uses an upper-end utility temperature on each closed-heating interval, usually 4 K wide. All timed withdrawal heat is purchased at the hottest setting. No credit for exhaust condensation or heat of adsorption.

For a sink interval [a,b] on a warming bed restrict recovered dry-matrix heat to 80% of dry sensible cooling between b+8 and a+8 K on a previous bed, capped by sink duty, only when b+8 is attainable. There is no recovery in the top 8 K. This is temperature-matched bookkeeping. Timing, conduction, and any heat absorbed by remaining sorbate in the cooling bed can reduce recovery. The no-recovery arm charges the full ramp. The recovery case grants a synchronized bank or lossless heat storage.

## Reproduction

From this directory, with a writable absolute scratch directory R, use

```sh
python3 -B space.py "$R/electric.in"
c++ -std=c++17 -O3 search.cpp -o "$R/electricity"
"$R/electricity" < "$R/electric.in" > "$R/electric.csv"
python3 -B value.py "$R"
"$R/electricity" trial.csv < "$R/confirm.in" > "$R/refine.csv"
python3 -B value.py "$R" confirm
```

The [annual test](CALENDAR.md) changes the time axis, housing assumptions and crediting of off-spec discharges. The numerical strategy does not establish a global optimum.
