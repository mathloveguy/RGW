# Discharge part of the water before the hot hold

[Base heat balance](HEAT.md) · [Matched comparisons](shift_center.csv) · [Policy grid](shift_controls.csv) · [Prototype benchmark](TRIAL.md)

**Ask for two heat meters.** The price advantage of an intermediate release depends on the temperature at which a site must supply heat. The current candidate moves heat demand down in temperature while increasing total external heat and electricity in the central calculation. A single heat meter or an unpriced low-temperature supply can reverse the conclusion.

## Testable prediction

Use the A cartridge and the same three absolute pressure lines, 35, 12 and 3 kPa. Compare continuous sealed heating before release with a preliminary release at 65 °C. Use the same cold air purge. In the second arm the first draw stops when the cartridge reaches 5 kPa. Then close the cartridge, complete heating to 110 °C, and use the same final 3 kPa cutoff as the control. The 5 kPa value is the **bed** cutoff at the first temperature, not an additional line. If that temperature never produces more than the cutoff pressure, leave the first valve closed.

The following is a model-1 projection at 25 °C, 50% RH, 100 kPa and 420 ppm dry air. The same cartridge inventory, intake fan setting and reference cycle overhead apply. Each policy is separately returned to periodic inventory. In contrast to a comparison of downstream lines alone, these **do not** extract exactly the same carbon.

| Measure | Sealed to 110 °C | 65 °C to 5 kPa | 65 °C to 3 kPa |
|---|---:|---:|---:|
| Total CO₂, mol/kg | 1.1485 | 1.1424 | 1.1356 |
| CO₂ in first draw, mol/kg | 0 | 0.2705 | 0.4169 |
| Water in first draw, mol/kg | 0 | 2.5493 | 3.1804 |
| Minimum heat above warm supply, GJ/t | 5.636 | 3.084 | 2.313 |
| Heat from warm supply, GJ/t | 0.034 | 2.672 | 3.541 |
| Total external heat, GJ/t | 5.670 | 5.755 | 5.854 |
| Upstream compressor electricity at 60%, kWh/t | 59.27 | 117.14 | 143.57 |
| Partial $/t with two heat prices | 55.07 | 50.56 | 49.57 |
| Saving at $1 per warm GJ | – | $4.52 | $5.50 |
| Saving at $3.50 per warm GJ | – | **−$2.08** | **−$3.26** |

The selected 5 kPa arm moves about **65% of the water** and **24% of the carbon** into its early draw. Those are measurable fractions. The warm supply is priced at $1/GJ and can satisfy cold duties through 65 °C, requiring at least a 73 °C supply at the assumed 8 K approach. Pay $3.50/GJ for hotter duties. Other terms follow the [engineering assumptions](ACCOUNTING.md). The pinch and stage calculation uses a 1 K temperature grid. It replaces the flat 50% dry sensible credit. Differences from the 0.5 K [central heat calculation](HEAT.md) are rounding from sampling the heat cascade, never an extra recovery credit.

**Price threshold.** Let ΔL be extra warm GJ/t and ΔH the decrease in hotter GJ/t. With all other incremental costs ΔB, the warm price needs to be below (3.50 ΔH − ΔB)/ΔL when ΔL is positive. In the 5 kPa arm this is **$2.71/GJ** at unchanged turnaround. Even at $1/GJ, only 25.5 extra minutes of cycle time can be tolerated before the modeled change is consumed by lost throughput, with no added capital. Price measured compressor duty at the actual pressure and humidity.

## How the policy was selected

[23,300 simulations](stagegrid.py) cover the same 25 mixtures and four response assumptions for each of the two locked cartridges. Each gets its own no-draw control. Candidate intermediate temperatures run from 45 to 95 °C every 5 K. Intermediate pressure choices are 3, 5, 8, 10, 12, 15, 18, 25, 35, 45, 55 and 70 kPa, excluding those below the design's final pressure. Count an inactive step as the control. Show lost eligibility separately. In [the grid](shift_controls.csv), the all-cell statistic divides summed savings by 100 and assigns no saving to unpaired conditions. This is not an annual production-weighted price. Numerical failures and lost output require resolution.

The largest mean improvement for A was at 65 °C down to 3 kPa. That policy lost one baseline case. **65 °C down to 5 kPa** preserved all 92 baseline-eligible cases and returned a positive numerical improvement in all 92 at the assumed discounted warm tariff. The median was $4.71/t. The smallest was $0.012/t, below meaningful precision. None improved with both heat levels priced at $3.50/GJ. The winner is selected in sample and the price discontinuity itself favors exactly 65 °C. Test a realistic local temperature-price curve before requesting a second loop.

The [thermal solver](stages.cpp) carries forward the new lean inventory. Each temperature's exhaust is cooled and compressed separately within each pressure level, so three physical pressure settings can involve up to six distinct timed gas groups. A buffer that commingles both temperature cuts upstream would require new heat and work estimates. The [reduction script](shift.py) uses matched denominators. Extra piping, new heat loops, regulators, control dead bands, an extended hold and larger pumps need quotes. Nothing here authorizes operation of a pressure vessel.
