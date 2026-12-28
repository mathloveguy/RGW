# What a controller can do at the current hour

[Plan](LOCK.md) · [Annual ledger](operation.csv) · [Service and cost](comparison.csv) · [Sensor challenge](bias.csv) · [Finite-time release](../thermal/README.md)

A controller can refuse to start in unsuitable weather. It cannot rewind a bad exposure. Start on the current reading, let hourly weather change, integrate every inlet and debit every unsuccessful discharge. The primary case uses fixed speed, a 76.5% cumulative uptake target checked every minute and a separate vessel assay for each discharge. Accept ≥99.5% dry CO₂ in that vessel, require ≥74.5% inventory-adjusted recovery across all admitted feed. Recovery includes feed for all failed discharges and the unfinished last cycle. The pressure routing here is still equilibrium routing with a three-level header. Full details are in the [operating code](operate.cpp) and [meter](meter.hpp).

## Same weather, different evidence

The [earlier calculation](../target/CALENDAR.md) forecasts whole cycles, targets 75% and skips unfavorable starts before paying. The controller changes both the target and operating policy. At Daejeon station the half-speed hypothetical 7258 subtotal goes from $4.45 to **$4.44/t** at $12/MWh and $0.40/GJ. At $30/MWh and $1/GJ it is $9.11. The $4.44 case is fragile. With +5 ppm equivalent outlet bias the model reaches supersaturation after 1,178 h. That year is unresolved. No power or price is awarded for the initial fraction.

| 2024 record | A, engineering | 7258, half speed | Same with four times water | Reference water and uptake speed |
|---|---:|---:|---:|---:|
| Daejeon grid | $89.18 | Wet state | $5.02 | $5.81 |
| Daejeon station | $76.51 | $4.44 | $4.62 | $5.29 |
| Phoenix grid | $62.39 | $4.18 | $4.23 | $4.65 |
| Phoenix station | $63.38 | Hot screen | $4.26 | Hot screen |
| Singapore grid | $77.18 | $4.03 | $4.54 | $5.85 |

All entries in USD per gross tonne include a 15 MPa work allowance. **Prices differ by column.** A has [engineering assumptions](../amine/ACCOUNTING.md). The three synthetic columns use the very low utility prices above, $0.30/kg media over five years and $5/m² face. Even the reference water column retains a hypothetical carbon isotherm. Compare changes within each price family. No value includes an installed pressure system, purge gas conditioning, storage or verified net removal.

## Which results survive?

Each of 250 histories has three blending policies. With one cycle per receiver, 158 are eligible, 10 below recovery and 82 unresolved. Pooling 8 or 32 discharges increases eligible counts to 166 and 168. Every unresolved history remains so. Check the volume, gas quality after mixing, peak loads and cost of the receiver before crediting any gain. The 750 rows are correlated model outputs.

For the primary fan law and single-cycle receiver, half-speed 7258 passes all three sensor cases on **two of five** records. The larger of the three subtotals is $4.21 in Phoenix grid weather and $4.04 in Singapore. Examine whether a model for liquid water is needed before attributing other failures to the material. Wet state in the table is fault 3, local water pressure above 1.002 times saturation. Hot screen is fault 12, an unresolved hot pressure or product test. Neither establishes a physical impossibility. In this study a closed pause preserves the thermal state without cost. The later finite thermal calculation resets to ambient after gaps and bills positive conditioning.

## Rebuild

With an absolute scratch directory R and the seasons and card from [the reference calculation](../amine/README.md) and [the material calendar](../target/CALENDAR.md), run here

```sh
python3 -B plan.py "$R" > "$R/dispatch"
c++ -O3 -std=c++17 operate.cpp -o "$R/operate"
"$R/operate" "$R/seasons" < "$R/dispatch" > operation.csv
python3 -B analyze.py
```

Run only the last command to recalculate the supplied ledger. IDs −1 and −2 denote reference A and B. IDs 1–3 denote the three synthetic columns in order.
