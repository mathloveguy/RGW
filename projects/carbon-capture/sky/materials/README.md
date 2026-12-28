# Which material should a laboratory try to find?

[Selection plan](PLAN.md) · [Screen](screen.csv) · [Selection](picks.csv) · [Annual ledger](seasons.csv) · [Summary](joint.csv) · [Replacement conditions](warranty.csv) · [Price crossover](crossover.csv) · [Challenges](../robust/README.md)

**Test the joint response around 218 as well as 7269.** At 80% RH, 218 admits 3.37 times as much water and has a slower intrinsic uptake rate. Its simulated median penalty is only $0.59/t under very low material prices. It produces more gas per dry kg per year and wins on all sixteen comparisons after changing the media and face prices. These numerical identifiers denote hypothetical response functions. They are neither chemicals nor catalog numbers. No current material or price has been verified to meet them.

## Measurements that discriminate between the targets

At 25 °C, 80% RH, 100 kPa and 420 ppm CO₂ on a dry basis, the total CO₂ pressure is 40.94 Pa. Report equilibrium adsorption in mol per kg of **dry complete contact medium**, including support. Measure both species on the same sample with the same exposure history. Record the full transient and the desorption branch. The time below is the modeled intrinsic exponential half-time at 25 °C after applying the uptake penalty. A breakthrough time includes gas supply, heat and transport. Fit those effects separately.

| Response | CO₂ | Water | CO₂ / water | Half-time, min | Half loading, Pa | Binding magnitude, kJ/mol | Hot setting at 25 °C, °C |
|---|---:|---:|---:|---:|---:|---:|---:|
| 7269 | 2.511 | 0.480 | 5.23 | 5.29 | 6.97 | 107.2 | 89.6 |
| 218 | 2.361 | 1.617 | 1.46 | 9.45 | 9.71 | 114.5 | 85.7 |
| 6532 | 1.323 | 3.134 | 0.42 | 10.79 | 12.34 | 79.6 | 111.5 |

The first two targets still exceed the CO₂/water ratios around 0.50 in the [selected experimental literature](../benchmark/README.md) under different conditions. The ratio alone can be lowered by poor capture. The third is a diagnostic with much higher energy consumption. Even perfect wet loadings cannot establish the rate, reverse isotherm, survival in oxygen or ease of manufacturing. The single-site model grants water independence. A new material with coupled adsorption requires refitting both species and the thermal balance.

## What the annual calculation includes

The [setup](setups.py) fixes all 199 geometries and screens each with one and two pressure levels, two hot rates, three temperatures and three humidities. Of 398 settings, 393 pass all 18 artificial cells. Five selections cover all the rules in the plan. Each completes the [eight hourly records](../relay/sources.csv) at 0.003 and 0.010/s, giving 80 modeled years. Require 74.5% recovery of all admitted feed and 99.5% dry purity on each counted discharge. Annual results include the uncredited inventory and reject rules of the [finite thermal model](../thermal/RESULTS.md). The weather set is a repeated sensitivity panel without statistical weights. It has influenced model development.

The following rows use 6 kPa during heating and 1.5 kPa during extraction, absolute. Nominal windows are 600 s each for heating, further extraction and cooling. Pre-condenser expanded flow is limited to 3 L/min per 10 g. Heat input is capped at 7 W per 10 g. Use G₀ = 0.20 W/K and installed G = 0.60 W/K per 10 g. The heat source tracks required surface temperature with half of reversible heat-pump COP, without storage credit. The accounting includes a 10 Pa extra fan burden, a wet vacuum work factor of 1/0.70 and a final compression proxy of 61.991/0.75 kWh/t. No free external heat is used.

| Response | Median kg CO₂/(kg·y) | Median kWh/t | At $12/MWh, median / highest | At $30/MWh, highest | All-record power ceiling at $5/t | At $5/t with $1 reserved |
|---|---:|---:|---:|---:|---:|---:|
| 7269 | 241 | 623 | $8.28 / $8.80 | $20.38 | $6.02/MWh | $4.45/MWh |
| 218 | 306 | 684 | $8.86 / $9.57 | $23.03 | $5.63/MWh | $4.22/MWh |
| 6532 | 171 | 1,089 | $14.07 / $18.29 | $44.53 | $2.89/MWh | $2.20/MWh |

Use the minimum tariff ceiling over individual histories, including their own productivity. The $19/t ceilings are $27.86, $24.61 and $12.49/MWh respectively. At $1.13/t, fixed costs alone defeat 7269 in at least one history. The 218 ceiling is $0.18/MWh before equipment. These are signed break-even values. An all-year quote at these prices with sufficient operating hours is crucial. [Cheap hours alone](../market/README.md) lose production. The split improves 7269's worst $12 case by only $0.07/t against a single 2 kPa line, too small to justify much equipment.

## The replacement contract can change the choice

Let M be delivered kg per kg per year after a 90% availability factor, A = 476 L M delivered kg per frontal m² per year for thickness L in m, and E purchased kWh/t. At tariff p, installed face F, medium price P and service years n the subtotal in USD per tonne is

    S = E p/1000 + 75 F/A + 1000 P/(n M).

The first table of costs uses P = $0.30/kg, n = 5 and F = $5/m². The [crossover calculation](quotes.py) sets the two S values equal while holding prices common. At $12/MWh the equal medium price ranges from **$1.67 to $7.40/kg**, median $3.28/kg, across the 16 cases. Below the crossing, 7269 is cheaper. Above it, 218 is cheaper. A specific price between those limits requires site and rate data.

With P = $7.64/kg, n = 2 and F = $30/m², the most expensive history at $12/MWh is $39.82 for 7269 and $33.73 for 218. At $30/MWh those values rise to $51.28 and $46.49. This reprices ownership only, keeping optimistic compressor efficiencies. At the higher power price just **$0.18/t** of extra differential cost can reverse the closest win for 218. Quotes for purge duration, wall mass, standby and auxiliaries are consequential.

A supplier quoting five years must cover about 8,348–17,294 equivalent operating cycles on 7269 and 11,201–25,313 on 218. A 16,000-cycle cap cuts short five years in 3 and 10 histories, respectively. The crossover file tests both a calendar limit and a cycle limit, whichever comes first. The life arithmetic assumes constant output until replacement.

For an aggressive procurement test, reserve $1/t of a $5 budget, assume $4/MWh, F = $5/m² and a $0.30/kg fill. With zero further decay, the largest minimum lifetime required across these histories is **5,548 cycles for 7269 and 8,505 for 218**. At $12/MWh the power bill already exhausts $5 for both. With a $10 budget and no reserve, the all-record maximum five-year medium prices are $1.12 and $0.74/kg. Negative maximum prices in the file represent deficits before media. A guarantee should cover cumulative certified product, including replacements and degradation. See [durability evidence](../wear/README.md).

This subtotal excludes the heat pump and vacuum package, pressure enclosure, actual drying, moisture and impurity verification, heat rejection, full operating and capital costs, emissions, transport and storage. Purge work is included but cold evacuation time and its heat balance are idealized. Treat it as a filter for a proposed experiment.

## Reproduce

Use Python 3.10+ and a C++17 compiler. Run from this folder with an absolute scratch path R. Repricing from the supplied annual outputs needs only the last two lines. The transient search is substantially more expensive.

```sh
c++ -O3 -std=c++17 ../thermal/bedtest.cpp -o "$R/sorb"
python3 -B setups.py > "$R/responses"
"$R/sorb" - early choose series < "$R/responses" > "$R/responses.csv"
python3 -B choose.py "$R/responses.csv"
python3 -B setups.py year > "$R/sampleyears"
c++ -O3 -std=c++17 ../thermal/years.cpp -o "$R/finalyears"
"$R/finalyears" ../relay/validation.csv early choose store material < "$R/sampleyears" > histories.csv
python3 -B transfer.py
python3 -B quotes.py
```
