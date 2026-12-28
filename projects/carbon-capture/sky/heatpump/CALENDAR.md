# The housing changes the power bid

[Material assumptions](README.md) · [Raw years](electrical.csv) · [Annual bills](bids.csv) · [Qualification](qualification.csv) · [Finite heat transfer](../thermal/RESULTS.md)

**A target of $5/t before unpriced components requires a delivered electricity price no higher than $4.60/MWh** for the leading cased, all-record configuration in this panel. The nine-condition calculation allowed $7.27/MWh. Both limits assume an unusually inexpensive, durable material and a heat pump without a purchase price. No such bid has been identified.

## Selection and observations

Freeze five response curves from the [training search](admitted.csv) by [this rule](arm.py). Keep the grid-selected depth of each. Run the nominal and adverse responses over [eight hourly years](../relay/RESULTS.md). Apply three housing conditions. A condition qualifies only with all 16 successful annual histories. Across the 240 records, 196 pass gas service, 7 miss recovery and 37 encounter an unresolved model state. Do not price the latter.

| Hypothetical material | No added housing, 2 kPa | Cased, 2 kPa | Cased, 1 kPa |
|---|---:|---:|---:|
| 7269 | $5.67 | 11 / 16 pass | **$4.60** |
| 5189 | $5.79 | $4.53 | $4.53 |
| 2826 | 6 / 16 pass | 8 / 16 pass | 8 / 16 pass |
| 218 | 11 / 16 pass | 11 / 16 pass | 13 / 16 pass |
| 4005 | $4.83 | $4.19 | $4.19 |

Prices in this table are the **maximum electricity tariff in USD/MWh** passing a $5/t subtotal in every accepted history for a fully qualified case. The units are not dollars per tonne. The kPa column labels refer to cold inert partial pressure after evacuation. With 7269, adding a heated housing and free space while keeping 2 kPa causes recovery losses in the adverse Daejeon and Phoenix years and London 2023. Total recovery falls to 72.71–74.06% as 223–616 discharges per year are discarded on those five records. The 1 kPa case restores eligibility for all 16 at a median 670 kWh/t and $9.12/t subtotal at $12/MWh.

For 7269, cased, 1 kPa, adverse London 2023 limits the tariff. The 4,363 cycles use 794.70 kWh/t, 1.724 million m³ of air/t and 5.303 GJ/t net heat, including 1.287 GJ/t to cycle the enclosure. Heating electricity is already in the 794.70. At $12/MWh allow $10.88/t. At $30/MWh allow **$25.18/t**. Reserving $1/t for omissions at the $5 goal lowers the cap to **$3.35/MWh**. A $19/t target before omissions allows $22.22/MWh in that record. A more expensive or short-lived medium changes these ceilings directly.

## Scope and reproduction

Use 2 mm of communicating head space and 2.4 kJ/(m² K) of additional thermal capacity per face for both cased variants. No heat recovery from this wall. Assume thermal isolation during adsorption. At fixed fan speed integrate 10 s contact steps and observe cumulative uptake every minute. Use a 76.5% control target. Permit 30 min regeneration in equal thirds with a one-second isothermal discharge. Start only inside the extended weather range, close on gaps and charge positive temperature restoration on resumption. Use the last inlet temperature to choose the reciprocal-temperature schedule. Lower a proposed hot set point by 2 K until the equilibrium closed pressure screen passes or the 70 °C lower limit is reached. That adjustment occurs 178 times in eight of the 16 cased 1 kPa runs for 7269. Later finite-rate heating does not apply this forecast. Do not combine a favorable output from one model with a duty from the other.

Debit all starts. Assay the entire dry discharge per cycle at 99.5% and discard off-spec product. Compress all accepted gas to the nominal endpoint, remove starting inventory drawdown and require 74.5% recovery from all feed. Weather conditions with a model fault earn no annual price. The primary cost uses a single source temperature for heat delivery at each cycle, 8 K hot approach, ambient less 5 K on the cold side and half the Carnot COP. The raw and graded alternatives in the ledger have separate heat accounting. Peak heating is the discharge peak, while the preheat column is a 600 s mean. Subsecond surge and heating limits need their own test.

From this directory, with absolute scratch directory R, run the last line only to rescore or all lines to recompute

```sh
python3 -B arm.py > "$R/testplan"
c++ -O3 -std=c++17 live.cpp -o "$R/live"
"$R/live" < "$R/testplan" > electrical.csv
python3 -B annual.py
```

[Electricity timing](../market/README.md) uses a separate year and asks whether cheap hours are available in sufficient quantity.
