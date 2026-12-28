# Cheap electricity can strand the contactor

[Method and equations](METHOD.md) · [Price and weather input](clock.csv) · [Full-year bill](whole.csv) · [Dispatch and storage](flexible.csv) · [Holding a loaded panel](waiting.csv) · [Detached media](detached.csv)

**Do not price a continuous process at its cheapest hour.** In the 2024 Berlin test, the lowest of eight full-year all-electric subtotals is $46.76/t with negative prices clipped to zero. Perfect foresight and flexible selection of individual cycles without storage give a range of **$8.63–9.86/t**. A battery priced at $192 per usable kWh adds no economic value in those programs. These are prospective material models before most hardware prices, operating overhead or storage of CO₂.

## A single auditable case

Hold the [7269 response](../heatpump/README.md) to the slower uptake, 0.003 s⁻¹ hot release, and no extra housing (stress 1, hardware 0). Use Berlin weather with 420 ppm dry CO₂. The fixed case yields 128.93 kg/kg·y at 631.3 kWh/t.

| Operation | Annual output relative to full | Meter cost | Medium and face | Battery | Total per tonne |
|---|---:|---:|---:|---:|---:|
| Use the whole calendar | 100% | $49.48 | $1.24 | $0 | $50.72 |
| Choose episodes with perfect foresight | 15.4% | $1.51 | $8.08 | $0 | $9.59 |
| Add paid storage, optimize size | 15.4% | $1.51 | $8.08 | $0 | $9.59 |
| Grant free electricity storage, up to four times mean imports | 36.6% | $0.39 | $3.40 | $0 | $3.79 |
| Largest affordable storage price at $5, same import limit | 31.8% | $0.43 | $3.91 | $0.66 | $5.00 |

At a load-weighted power price of **$2.40/MWh** in the second row, fixed costs exceed the whole target. Uncapped negative prices in the original full-year schedule lower $50.72 to $50.06/t, an income sensitivity. They are excluded from design ranking. The battery price necessary in the last row is **$1.89 per usable kWh installed**, 4.67 kWh per t/y, with no power rating expense. Across the eight material and hardware cases that ceiling ranges from $1.57 to $3.89/kWh. This calculation reprices and resizes the store at the target. Dividing spare dollars by the capacity in the free-storage solution would be invalid.

To obtain each storage ceiling, fix B = 1 usable kWh and free the annual tonnes y in the mass and recovery constraints of [the linear program](METHOD.md). Maximize 5y less face, sorbent and power charges. Its positive optimal value is the annual amount left for one kWh. Divide by 0.075 for the installed price limit. The no-storage minimum exceeds $5, so there is no unbounded profitable operation that avoids the normalized storage entirely. Remove concurrent charge and discharge by cancelling their common deliverable amount at unchanged state of charge. This removes arbitrary losses in zero-price hours.

## Can the loaded sorbent replace the battery?

In [loaded.py](loaded.py), leave the original exposure and fan trace in place, but allow each completed regeneration pulse to move later in half-hour steps, through 6, 24 or 72 h. Preserve its three timed electrical loads and require completion in the year. This gives the storage concept perfect insulation, unchanged thermal performance and no penalty for an altered outdoor temperature, peak regeneration equipment or a new release order. It relaxes state continuity. It does not certify any retimed plant.

A panel with dry mass x remains occupied from the original exposure start through the end of its shifted regeneration. For all selected options together the concurrent sum must never exceed the installed dry mass S. It can increase only at a catalog start. Accumulate starts minus exits at these times, counting an exit exactly at a start as already free. A later, more expensive option for the same feed is dominated because it occupies a superset of the intervals, offers no extra gas and consumes the same energy. Keep only successive price minima. A sensitivity reduces deliverable product by 1% per day held, with no credit for earlier losses. Without delay the formulation recovers the no-storage objective.

* Allow 6, 24 and 72 h respectively. The example moves from $9.59 to **$9.55, $9.37 and $9.33/t**. With a 1% daily product loss, the 72 h value is $9.35/t.
* If all waiting stock and storage hardware were free, the 72 h case reaches $4.18/t, with a mean delay of 24.65 h. That assumption removes the physical reason a long wait costs money.
* [inventory.py](inventory.py) separates the working capacity S from additional waiting or regenerating dry mass U. Limit each exposure to S and concurrent occupancy to S+U. Pay the original media and face price for S, and the extra stocked medium alone for U. At $0.30/kg over five years it buys no extra stock in any of the eight cases. The best solution simply keeps the loaded panel occupied.
* Normalize U to 1 kg and use the same price-ceiling method as for the battery. The example allows $0.00195 per extra kg each year. That is about **$0.0097/kg for a five-year charge**. Across cases it ranges from $0.0094 to $0.0295/kg. Even at that price the extra dry inventory can be large. The example needs about 343 kg of reserve for 14.3 kg of active mass per t/y. Adding a transfer system or charging material degradation would consume some of the same budget.

## Data and reproducibility

The [Energy-Charts.info API](https://api.energy-charts.info/price?bzn=DE-LU&start=2024-01-01&end=2024-12-31) attributes its German/Luxembourg day-ahead prices to **Bundesnetzagentur | SMARD.de**, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The input file converts Unix timestamps to UTC keys and retains EUR/MWh. Calculations convert using the [Federal Reserve 2024 annual exchange rate](https://www.federalreserve.gov/releases/G5A/20250106/). Solar and meteorological data are available through the [NASA POWER project](https://power.larc.nasa.gov/docs/services/api/temporal/hourly/). The Berlin extraction keeps temperature, pressure and fractional RH, without adjusting weather to make negative-price periods favorable. Prices are for a bidding zone. They carry no retail, local connection or marginal emissions guarantee.

From this directory, use absolute temporary paths R and P. The first command refreshes the public data and writes the eight plan rows in P.

```sh
mkdir -p "$P" "$R"
python3 -B pair.py "$P"
c++ -std=c++17 -O3 ../heatpump/live.cpp -o "$R/meter"
"$R/meter" "$R/episodes.csv" < "$P/berlin.in" > "$R/episodes_meter.csv"
cp "$R/episodes.csv" "$R/grid.csv"
cp "$R/episodes_meter.csv" "$R/meter.csv"
python3 -B optimize.py "$R"
python3 -B loaded.py "$R"
python3 -B inventory.py "$R"
```

The archived [meter totals](meter.csv) provide a compact comparison. The scenarios are 7269 and 4005, stressed and nominal, each in the ideal housing and the housing with added volume, heat capacity and deeper air purge. The LP routines check mass, annual scale, activation, dispatch cost, storage recurrence or interval capacity as applicable. Commercial qualification would require actual quotes, weather-sensitive equipment and chronological operation after selection.
