# Price the heat exchanger before adding storage

[Plan](PLAN.md) · [Heat ledger](store.hpp) · [Annual results](ledger.csv) · [Summary](envelope.csv) · [Thermal spacing check](../conduction/README.md)

**The benefit from following bed temperature is much larger than the additional benefit from a store.** On the central 7269 design, using a variable supply instead of the maximum supply temperature brings the modeled median from 722 to 623 kWh/t. The finite store takes it to 616 kWh/t. The small gain comes with a severe hardware budget. Price temperature control first. The [material comparison](../materials/README.md) therefore omits storage credit.

## What changes

Use the selected single and split settings on A and hypothetical 7269. For each, test three thermal power programs on [eight hourly series](../relay/sources.csv) at both hot release rates. All 192 simulated annual histories qualify for gas service. Repricing each with three installed conductances makes 576 ledger rows. They are paired counterfactuals. Each set of three shares the same gas and thermal duty trajectory. Peak values are simulation samples.

The program uses G₀ = 0.10, 0.20 or 0.30 W/K per 10 g with maximum heating of 4, 7 or 10 W respectively. A separate installed conductance G ≥ G₀ gives a required interface temperature of Tbed + P/G with P signed in W. The tracked heat pump lifts heat from ambient minus 5 K to that interface with half the ideal heating COP and resistance as a ceiling on electric input. The constant supply comparator instead uses the temperature limit plus 8 K. Rewarming over a weather interruption remains charged at resistance. This is a heat source valuation. It omits minimum compressor speeds, part-load losses, start costs, thermal mass of extra plates and all heat rejection equipment. Cooling draws no electric power in this comparison.

## Store construction and causal balance

Each coupon starts empty with four 30 kJ per dry kg reservoirs at 50, 65, 80 and 95 °C. Total capacity is 1.2 kJ per 10 g. Age inventory to 95% per hour including gaps, then serve the present duty. On cooling, charge the hottest feasible non-full level first, while the interface is at least 3 K hotter. Accept at most 10 W per 10 g, retaining 90% of input. During heating, draw first on the lowest level at least 3 K above the interface. No borrowed heat or external heat streams. Buy the remaining heat from the tracked source. Use no credit for a final balance. Unloading rates are limited by demand but no separate store-side resistance beyond the stated approach is charged. Check 0.9 × charged input = useful withdrawal + standing loss + final stock in every simulation.

## Central 7 W program, split pressures

All energy values are kWh per tonne of credited atmospheric CO₂. Report medians independently. The last column is the median of the matched differences and need not equal a difference of medians.

| Response | Installed G, W/K | Constant | Tracked | Plus store | Matched store saving |
|---|---:|---:|---:|---:|---:|
| A | 0.30 | 1,877 | 1,612 | 1,612 | 0.30 |
| A | 0.60 | 1,877 | 1,484 | 1,457 | 34.68 |
| A | 1.20 | 1,877 | 1,417 | 1,375 | 56.01 |
| 7269 | 0.30 | 722 | 662 | 662 | 0.03 |
| 7269 | 0.60 | 722 | 623 | 616 | 8.93 |
| 7269 | 1.20 | 722 | 602 | 588 | 19.10 |

At G = 0.60 for 7269 the net storage benefit buys at most **$0.275/m² of frontal area** if it must pay in every history at $12/MWh and a 7.5% capital charge. Equivalently it covers only 0.525 mW per 10 g of continuous parasitics with zero capital. These allowances compete for the same saving. With output M in kg/(kg y) and an electricity saving E in kWh/t, the auxiliary power that consumes it is E × M × 0.010 / 8,760 W per 10 g. The output includes 90% availability.

Of the 7269 cases, the highest electricity price compatible with the $5 subtotal in **every** history is **$6.37/MWh** with the split, 7 W, G = 1.20 and storage. At that setting, $12/MWh gives a median of $7.76 and a maximum of $8.41/t. Reserving one dollar at a $5 target reduces the power ceiling to $4.71/MWh. The most favorable $12 median, $7.64, uses a single 2 kPa line at 4 W, with a less favorable all-record tariff. No tested setting on either material covers the $1.13/t comparison in all records even with zero electricity price. Equipment and storage are still unpriced. Higher G requires the [geometry and thermal inertia check](../conduction/README.md).

## Reproduce

Run from this folder with an absolute scratch directory R. Only the final command is needed for repricing the supplied [raw ledger](bank.csv).

```sh
c++ -O3 -std=c++17 ../thermal/years.cpp -o "$R/bank"
python3 -B series.py > "$R/program"
"$R/bank" ../relay/validation.csv early choose store < "$R/program" > bank.csv
python3 -B price.py
```
