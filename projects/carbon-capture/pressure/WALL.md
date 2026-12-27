# Can one surface provide pressure containment and heat exchange?

**At $300 per installed kW/K for both functions, full wall cycling raises the 66 bar partial cost to $6.482/t.** Re-optimizing temperatures, pressure, moisture and recovery brings it to $6.086/t at 45 bar before switching. This test removes the separate [outer shell](VESSEL.md) charge entirely. It tests cylindrical passages filled with solid, with the wall itself transferring heat. [NETL describes coated metal tubes](https://netl.doe.gov/sites/default/files/2017-12/CO2-Capture-Tech-Update-2013-Post-Combustion-Sorbents.pdf#page=55) at about 1 bar. The present high-pressure duty is hypothetical.

## Why consolidation costs energy

Keep the optimistic 140 MPa stress index. Charge only the minimum barrel mass, with no heads, collectors or support. Assume a 1 bar exterior and 320 kg active solid/m³. The pressure metal per kg solid is then at least 2 × differential pressure × metal density / (stress index × active density). At 66 bar this is 2.281 kg/kg. From the [NIST steel heat capacity](https://nvlpubs.nist.gov/nistpubs/technicalnotes/nist.tn.1681.pdf#page=144), the effective heat capacity per kg solid rises from 1.50 to 2.60 kJ/K over 34–145 °C if the whole wall follows the bed.

Preserving the direct heat limit now requires 96.98% sensible recovery. Installed conductance rises from 31,292 to 50,262 kW/K, so more active material is in thermal contact at once. The optimized inventory rises from 387 to 651 tonnes including the additional solids residence time. Hold the original ten-year replacement schedule and favorable 143.1 W/kg/K transfer. Keep the same perfect gas recovery, available cold supply and kinetic assumptions. No remaining allowance is included.

| Fraction of barrel thermal swing | At 66 bar and 34–145 °C | Retuned bar | Retuned partial $/t |
|---:|---:|---:|---:|
| 0 | 5.537 | 65 | 5.536 |
| 25% | 5.726 | 57 | 5.696 |
| 50% | 5.946 | 53 | 5.839 |
| 100% | 6.482 | 45 | 6.086 |

A separate cool enclosure, synchronized pressure on both sides or pressurizing only a moving hot fraction would change the mass estimate and require a new balance.

## Joint price limit

With full cycling and $0.25/t reserved for everything else, the combined installed price must be at most **$158/kW/K** at the original point or **$187/kW/K** after retuning. Reserving $0.60/t reduces the limits to $103 and $121. The latter retuned point allows $5.93m on 1,025 t of metal, about $2.63/lb installed before any additional surface or manifolds. This is below the $4.33/lb SA516 analogy, which also requires more steel at its lower stress index. The allowances are illustrative.

In the [price sensitivity](results/wall.csv), positive `usd_lb` rows charge the greater of a mass price and the combined conductance price. At the 120.7 MPa historical stress index and $4.33/lb, even free incremental thermal surfaces give $5.421/t at 30 bar before switching. The higher-strength transfer at 275.9 MPa and $6.23/lb with $150/kW/K gives $5.193/t at 56 bar. It leaves $0.647/t for all open items under an unverified materials, joining, thermal and lifetime assumption.

## Reproduction

Run `python3 -B model/wall.py ../humid/model > results/wall.csv` with [wall.py](model/wall.py) and [vessel.py](model/vessel.py) together. The search tests 88,660 eligible 12-section points on the earlier integer 15–70 bar, 32–50 °C and 125–150 °C grid and seven water ratios. For unrecovered fraction v, conductance includes C(1/v − 1), two C ln(1 + kv) terms and a constant. The second derivative is positive on (0, 1] since each logarithm contributes more than −C/v². Inventory counts recuperation twice. Positive linear combinations, heat charges and the larger of two quotes preserve convexity. Bisect on a subgradient. For quote ceilings update the unit price by the residual budget divided by annualized conductance and search again. A separate numerical minimization reproduced all 44 selected rows to within $0.000001/t. Numerical precision does not establish achievable cost.
