# A fairer control for the 10 g experiment

[Decision plan](PLAN.md) · [Training results](training.csv) · [Settings](selected.csv) · [Weather histories](costs.csv) · [Annual comparison](performance.csv) · [Trial](../proposal/PLAN.md)

**Use 4.5 kPa throughout as the reference and 12 then 2 kPa as the challenger on A.** Allow withdrawal from the beginning of heating in both. The initial 3 kPa control was particularly demanding on a small pump in humid air. Its large seasonal savings overstate the opportunity relative to a retuned single setting. The best result is still far above $5/t. This is an experiment in process improvement.

## Selecting the control

Test 12 single and 87 two-pressure schedules. Of the 99, 8 single and 84 split settings complete all 18 reference cells. The hypothetical 7269 completes 9 single and 81 split settings. Minimize the larger of two production-weighted subtotals across nine climates, one subtotal for each release rate. The setting is fixed before transfer to the [eight annual records](../relay/sources.csv). Weather has already informed the model. These are internal comparisons.

| A on artificial climates | Medium release, 0.003/s | Faster release, 0.010/s | Larger partial bill |
|---|---:|---:|---:|
| Initial single, 3 kPa | $76.91 | $76.35 | $76.91 |
| Selected single, 4.5 kPa | $74.62 | $74.55 | $74.62 |
| Nearby single, 6 kPa | $74.32 | $74.70 | $74.70 |
| Initial split, 18 then 3 kPa | $72.45 | $71.43 | $72.45 |
| Selected split, 12 then 2 kPa | $72.14 | $71.05 | $72.14 |

The selected control wins the single-line criterion over 6 kPa by only $0.08/t. This is well below typical unresolved engineering effects. Check both in commissioning. Retain **4.5 kPa** in the primary trial. No setting is claimed globally optimal. The same selection on hypothetical 7269 yields 2 kPa single and 6 then 1.5 kPa split. A material with much less water has a different pressure optimum.

## All 96 annual histories clear modeled gas service

The annual controller observes the weather during contact and aims for 76.5% uptake. No chamber pressure override, seasonal selection or unpriced mixing of off-spec cycles. Use one discharge per quality test, all attempted feed, net inventory debit, 90% annual availability and a 15 MPa work proxy. Both settings use a hot vapor cap of 3 L/min per 10 g. The large control has the same single pressure but a cap of 12 L/min, granted no cost penalty. Chamber sweep is unchanged. Each row compares the split against its own rival and price terms.

| Medium | Rival | Hot rate /s | Wins | Minimum | Median | Maximum | Minimum added capital allowance |
|---|---|---:|---:|---:|---:|---:|---:|
| A | Single | 0.003 | 8 / 8 | $1.80 | $2.44 | $3.48 | $12.90/m² |
| A | Single | 0.010 | 8 / 8 | $2.37 | $3.50 | $4.26 | $17.13/m² |
| A | Larger | 0.003 | 8 / 8 | $0.44 | $1.55 | $2.44 | $3.16/m² |
| A | Larger | 0.010 | 8 / 8 | $2.10 | $3.49 | $3.88 | $15.19/m² |
| 7269 | Single | 0.003 | 8 / 8 | $0.17 | $0.20 | $0.25 | $1.43/m² |
| 7269 | Single | 0.010 | 8 / 8 | $0.34 | $0.36 | $0.50 | $2.98/m² |
| 7269 | Larger | 0.003 | 8 / 8 | $0.17 | $0.19 | $0.21 | $1.35/m² |
| 7269 | Larger | 0.010 | 8 / 8 | $0.34 | $0.36 | $0.49 | $2.96/m² |

Figures are USD/t saved including changes in productivity and utility use. The addition per m² uses split production per m² divided by a 7.5% capital recovery rate, with no incremental operating charge. The **tightest** A comparison is the slower London 2023 case against a larger single route. The $0.44/t margin there funds about $3.16/m², including any valves, dead legs, pressure losses, control and differential ownership cost. More flow capacity can also reduce peak chamber pressure. The maximum simulated regeneration pressures on A are 99.75, 37.86 and 17.76 kPa absolute for single, split and large respectively. Do not promise a smaller vessel rating.

A at $30/MWh electricity and $3.50/GJ delivered heat yields a split subtotal of **$70.22–98.54/t**. These terms include $7.64/kg resin lasting two years and a $30/m² face. At $12/MWh all-electric with stretch terms the split on 7269 yields **$9.01–9.81/t** and the most restrictive electricity ceiling for $5 is $5.33/MWh. The full gas-service and cost boundary is in [the accounting note](../amine/ACCOUNTING.md). Added hardware, emissions and permanent storage remain unpriced. [Track heat source temperature](../bank/README.md) separately.

## What to expect on a controlled coupon

The [post-selection curves](prediction.csv) use 25 °C, 50% RH, 100 kPa, 420 ppm dry, 0.5 s thermal integration and 75% feed endpoint on A. Keep heating and extraction at 900 s each, 10 W thermal cap, G = 0.30 W/K, cold inert partial pressure 1 kPa and a 30 °C condenser. Interpreting fixed pressure as absolute is essential. H moves to 2 kPa as soon as the heating interval ends. Both permit outflow only above the 5% margin. The real safety system must be designed independently.

| Central 0.010/s result | [O, 4.5](time0.csv) | [H, 12 to 2](time1.csv) | [L, 4.5 with more flow](time2.csv) |
|---|---:|---:|---:|
| CO₂ / cycle, g | 0.491 | 0.513 | 0.490 |
| Water / cycle, g | 0.700 | 0.716 | 0.700 |
| Cooled pump intake, actual L | 27.98 | 10.22 | 27.97 |
| Peak chamber pressure during regeneration, kPa | 29.31 | 13.27 | 12.25 |
| Fan plus vacuum work, J | 337 | 259 | 336 |
| Delivered heat, J | 4,614 | 4,682 | 4,603 |
| Subtotal with purchased heat | $70.81 | $67.99 | $70.86 |
| Subtotal with ideal resistance heating | $116.21 | $112.07 | $116.28 |

With slower release H requires 16.21 L, delivers 0.507 g CO₂ and gives $68.80/t on the heat case. See [O](time3.csv), [H](time4.csv) and [L](time5.csv) at 0.003/s. H may need **more heat per cycle** and still use less per tonne. Compare cumulative bills divided by actual accepted product. No cost spread here verifies a bench motor's electricity or standby. As few as 1.27 mL of added inert at 25 °C and 100 kPa could spoil H's dry product. Require leak and displacement tests before the main trial.

## Reproduce

Run in this directory using absolute scratch directory R. For a rapid check with the supplied ledgers run only the two scoring commands for bill.py and coupon.py report.

```sh
c++ -O3 -std=c++17 ../thermal/bedtest.cpp -o "$R/select"
python3 -B training.py > "$R/candidates"
"$R/select" - early choose < "$R/candidates" > "$R/scored.csv"
python3 -B select_pressure.py "$R/scored.csv" > "$R/chosen"
python3 -B coupon.py | "$R/select" . early choose > coupon.csv
python3 -B coupon.py report
c++ -O3 -std=c++17 ../thermal/years.cpp -o "$R/control"
"$R/control" ../relay/validation.csv early choose < "$R/chosen" > qualified.csv
python3 -B bill.py
```

The [pairwise ledger](paired.csv) reports negative heat change when the split uses less heat. Raw histories are in [qualified.csv](qualified.csv), with settings reconstructed in the same order by [the selection script](select_pressure.py).
