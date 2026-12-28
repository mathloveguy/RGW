# What a complete coupon changes

[Hardware challenge](PLAN.md) · [Annual costs](quotes.csv) · [Ranges](bounds.csv) · [Differences](comparisons.csv) · [Thinner alternative](../foil/README.md)

**The timing correction is modest. The equipment allowance is severe.** After a 100 µm solid-equivalent plate and a finite cold purge are added to the accounting, the low ownership prices and $12/MWh give $8.08–9.09/t for 7269 and $8.60–9.86/t for 218, before buying the extra plates. At $4/MWh with a dollar reserved out of five, only 16.2 or 2.9 cents per tonne respectively remain in the least favorable histories. These are model estimates for hypothetical responses.

## Results

| Response | Median subtotal | Highest subtotal | Median increase from its control | Median output change | Discharges rejected |
|---|---:|---:|---:|---:|---:|
| A, single 4.5 kPa | $90.09 | $102.84 | $1.89 | −0.42% | 22 |
| A, split 12 and 2 kPa | $86.26 | $100.65 | $1.93 | −0.45% | 0 |
| 7269, split 6 and 1.5 kPa | $8.55 | $9.09 | $0.25 | −0.62% | 0 |
| 218, split 6 and 1.5 kPa | $9.11 | $9.86 | $0.28 | −0.97% | 0 |

Use the [existing resin and utilities](../choice/README.md) on A and [all-electric, tracked temperature](../materials/README.md) with G = 0.60 W/K and low ownership prices on the two synthetic targets. These cost columns describe different procurements. The common test across all 64 histories is at least 74.5% annual recovery after counting every feed attempt and at least 99.5% dry CO₂ in every **credited** discharge. The 22 off-spec discharges occur on A single in Phoenix. They forfeit delivery, retain their feed and process loads, and would fail the stricter [laboratory criterion](../proposal/PLAN.md). The dry column reports minimum quality before rejection.

All modeled histories clear the annual gas screen. A split saves $1.63 to $4.25/t in all sixteen matched comparisons. Repricing to $7.64/kg medium, two years, $30/m² face and $30/MWh while keeping the synthetic efficiencies produces maxima of $52.34 on 7269 and $47.62 on 218. The narrowest advantage for 218 is only $0.048/t. Differential line losses or service fees could easily reverse it. Do not infer a universal winner.

## Trace the corrections

Use the prescribed cycle from [the annual solver](../thermal/years.cpp) with ASSEMBLED enabled. The active volume stays constant. The solid addition uses an effective volumetric heat capacity of 2.4 MJ/(m³ K) multiplied by plate thickness / clear gap, then divided by the 476 kg/m³ dry packing density. This gives 0.2521 kJ/(kg K) above the previous wall. Increase the frontal area expense by 5% while retaining the same active section. Keep the current contact model and packed-bed pressure law. Actual swelling, fin edges and near-wall flow can invalidate it.

The [purge integral](../amine/bed.hpp) already includes mechanical work. Charge its positive isothermal heat at the applicable heat price or resistance, without double charging mechanical work. Add a 30 s switch allowance plus the greater of positive cold heat divided by the power cap and cumulative chamber suction volume divided by 0.005 m³/(kg s). Round up to the 10 s clock. Every completed cycle here adds 40 seconds. This is a switch scenario, without measured evacuation performance. Extra delay changes the weather at subsequent exposures. No separate thermal-store savings. Pressure and temperature constraints require separate review.

## Procurement limit

| Worst among sixteen records | 7269 | 218 |
|---|---:|---:|
| Median energy, kWh/t | 642.2 | 703.8 |
| Maximum tariff with $5/t, before additional equipment | $5.77/MWh | $5.41/MWh |
| Maximum tariff after reserving $1/t | $4.25/MWh | $4.04/MWh |
| Unassigned dollars/t at $4/MWh after that reserve | $0.162 | $0.029 |
| Maximum extra installed cost at 7.5%, dollars per actual t/y | $2.16 | $0.39 |
| Equivalent dollars per m² of two-sided heat-transfer surface | $0.140 | $0.033 |

The energy row is a median. Limits are minima of individual matched records. If the entire positive residual goes to additional equipment with annual capital recovery 7.5%, the permissible cash investment per actual tonne/year is residual / 0.075. Multiply by M/1000 for kg-based productivity M and divide by 2/(476 s) to express the same amount per square metre of active plate surface, counting both sides of a shared plate. Do not spend the same residual twice. At $12/MWh even a $10 budget with one dollar reserved yields negative margins on both designs in at least one history. The [foil calculation](../foil/README.md) uses the price of metal to check whether a thinner thermal design merits testing.

## Reproduce

Use an absolute temporary path R in this directory. Rescore the supplied [history](hardware.csv) with the last line alone.

```sh
python3 -B ../robust/series.py > "$R/assembled.in"
c++ -std=c++17 -O3 -DASSEMBLED ../thermal/years.cpp -o "$R/assembled"
"$R/assembled" ../relay/validation.csv early choose store material < "$R/assembled.in" > hardware.csv
python3 -B cost.py
```
