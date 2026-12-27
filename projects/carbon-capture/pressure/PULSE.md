# A conditional route to $5.78/t

[Decision](README.md) · [Column model](COLUMN.md) · [Cost ledger](results/ledger.csv) · [Lifetime sensitivity](results/calendar.csv)

**$5.785/t requires nearly fourteen calendar years from one charge.** At a ten-year replacement cap the same modeled hardware costs **$5.854/t**. The price gap between these cases is smaller than the uncertainty in any one of several major assumptions. Neither is a demonstrated cost.

## What changed

Keep the nine-module geometry and staggered [operating windows](COLUMN.md). Limit the instantaneous hot uptake of heat to 70% of the previous local maximum. Allow 35 m/s in the feed and residue bores, retaining the 30 m/s product rule. Charge for sizing gas, steam and water valves to the modeled peaks. Retain the unverified sharp steps, $6/kg, $150 per installed kW/K, low historical shell transfer, 20 ft pump head, spare cooling and gas inventory of only **0.020 L/kg**. No raw gas preheat credit or low-pressure sale is needed here.

With 20 cells in each layer and 1,600 cold time steps, the [recalculated cycle](results/pulse.csv) uses **630 t of active solid**, delivers 2.293 mol/kg and allocates 1.489 GJ/t. It meets 95% in this model by increasing bed mass, with unchanged annual kiln throughput. This is below 2.42 mol/kg. The absorber is assumed to reach 66 bar absolute, including water. The modeled peak product loss of 0.092 bar takes the downstream pressure to about **65.91 bar**. Add the corresponding compression penalty using the local 65–66 bar work interval before final delivery. No assertion of direct 66 bar at the downstream flange follows.

## Pay for peak steam

[Superpose the hot contacts](model/peaks.py) every 1,780/9 seconds. Per-bed peak release is 0.343 m³/s. The simultaneous reaction heat peaks at **71.6 MW** despite a 49.9 MW mean. Even using the project's full direct-heat ceiling gives only 54.4 MW. Give the reaction duty a level supply equal to its mean. Assume the remaining trim loads can be scheduled separately. The maximum integrated deficit relative to that mean over one interval is **0.880 GJ**. This is one buffering convention, with neither line heat losses nor a proven scheduling margin.

Test a saturated water accumulator. At full utilization the smallest heat-transfer temperature approach that still provides 70% of 6.04 K is 4.228 K. The favorable charging and discharge endpoints are 151.04 and 149.228 °C. [Water properties](results/water.csv) give a 7.819 kJ/kg saturated-liquid enthalpy difference. Count only **half** that difference as useful to allow finite charging and pressure losses. This requires about 225 t of water. These are estimates of storage cost, with no pressure or equipment certification. The [Spirax Sarco accumulator example](https://www.spiraxsarco.com/learn-about-steam/the-boiler-house/steam-accumulators?sc_lang=en-GB) motivates a second check using 220 times absolute bar in kg/m²/h. The shortfall corresponds to approximately 36 m² minimum disengagement area in this screen.

[The storage sweep](results/storage.csv) prices the resulting envelope using the reference vessel mass curve, without the primary bed discount. The surface calculation assumes a horizontal circular section. Applying the vertical vessel price curve to this mass is an approximation. A sensitivity using the whole enthalpy range instead of half saves $0.0075/t. Both assume near-saturation operation without a dynamic pressure, injection, drainage or carryover calculation. Steam temperature, working pressure and actual available heat need a site-specific check.

Price separate matched inlet and outlet branches for the accumulator at the peak deficit. The model gives four valve assemblies, $113k installed and about 4.07 million operations per branch over 30 years. Charge repurchase every million operations with the original actuator assumptions. The absorber and accumulator are different cyclic services. The 1,780 s absorber cycle implies about 452,000 complete bed cycles in 30 years.

## Separate accounts

All prices use [the same service and financing](COST.md). Totals use full precision. The final column assumes the lot reaches 210,000 cycles even when that takes longer than ten calendar years.

| [Item](results/ledger.csv) | $/t |
|---|---:|
| Membranes, compression and allowance for lost discharge pressure | 0.589 |
| Labor and overhead | 1.398 |
| Shared cooling, fan and added pump power | 1.319 |
| Purchased heat | 0.637 |
| Fabricated and installed exchangers, 34,356 kW/K, $5.15m | 0.645 |
| Pressure enclosures, $1.125m | 0.141 |
| Main gas switching | 0.372 |
| Coolant and steam switching | 0.159 |
| Accumulator and its switching | 0.022 + 0.021 |
| First fill and subsequent charges | 0.305 + 0.178 |
| **Total of priced lines** | **5.78488** |

At 7,446 operating hours per year the bed runs 15,059 cycles/year. With a ten-year cap, replace after about 150,593 cycles, in years 10 and 20. Renewal costs $0.247/t. With a cycle limit alone, pay in years 13.945 and 27.890. The change saves $0.0696/t. No unused life is credited at year 30. A 210,000-cycle claim for this design means **103,833 operating hours**, including about 23,085 hours in the hot hold.

## Which assumptions decide the result?

* The [calendar test](results/calendar.csv) crosses $5.84 near **10.71 years or 161,252 cycles** with no fade or further costs. The 210,000-cycle requirement remains unverified. If the shells also last only 210,000 cycles the cycle-only subtotal becomes **$5.838/t** before removal and downtime. Even at full media life, the original $300/kW/K and reference shell estimates give **$6.856/t**.
* With only the half-range buffer and long-lived shells, about **$0.055/t** or **$440k** installed remains. The independent one-variable ceilings are $6.69/kg or $163 per installed kW/K. Any additional capital item reduces the headroom available for both prices.
* At eight cells per section, resizing for terminal equilibrium losses of 1%, 3% and 5% gives **$5.800, $5.841 and $5.870/t** on the 210,000-cycle schedule. With a 0.0225 L/kg equivalent void and 1% loss the estimate is $5.819/t. If the shells also need replacement after 210,000 cycles, the 0.0225 L/kg, 1% loss case rises to **$5.872/t**. A 0.030 L/kg void with no loss costs $5.863. Increasing the grid from 8 to 14 and 20 cells gives $5.7864, $5.7853 and $5.7849 for the nominal fresh case. A marginal pass or fail within a few mills is inconclusive.
* No tested laminate has demonstrated this capacity, kinetics, gas volume and 66 bar release together. The 630 t case with equivalent diffusion geometry requires 2.68 million m² of supports. Even charging all heat equipment to those supports gives about $1.92/m². A 0.25 m equivalent isolated length in the priced large ports consumes about **0.00245 L/kg** on its own. The [inert inventory](PURITY.md) limits mean unpurged volume to 0.02362 L/kg in a separate diagnostic. Actual purge and transient purity remain unresolved. Cold bed pressure loss, holding 200 ppmv water, mechanical durability, steam control, exchanger performance and the remaining balance of plant lack procurement or field evidence.

**Decision.** Keep the design as a numerical target for rejecting or improving proposals. Do not count it as verified high-pressure recovery, a 95% cost reduction, a buildable system or measured emission abatement.

## Test new quotations

[Reprice the fixed duty](model/quote.py) without editing files. The first run keeps ten years, the second lets the 210,000-cycle limit govern, and the third tests equally short-lived pressure shells with one extra cent per tonne of operating cost.

```sh
python3 -B model/quote.py
python3 -B model/quote.py --years 30
python3 -B model/quote.py --years 30 --shell-life 210000 --unpriced 0.01
```

Use `--help` for the equipment and media price options. Negative ceilings indicate that no nonnegative price for that item closes the gap. All other prices are held fixed. For changing performance, use the [exposure and void cases](results/calendar.csv).
