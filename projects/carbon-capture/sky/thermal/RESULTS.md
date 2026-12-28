# A sealed bed across eight weather years

[Heat balance](README.md) · [Inputs](../relay/sources.csv) · [Raw ledger](finite.csv) · [Annual service](calendar.csv) · [Paired differences](differences.csv) · [Summary](limits.csv)

**The 180 s decision often reduces to a short timer once bed cooling is included.** A more important improvement is allowing release during heating. See the [matched, flow-limited comparison](../early/CALENDAR.md) before considering hardware. The tests here keep heating sealed.

## Results on reference A

Annual paired differences in gross-heat subtotals, USD/t. Compare with a 3 kPa line throughout extraction. Fixed uses 18 kPa for 540 s then 3 kPa for 360 s. Feedback changes at 180 s if less than half the preceding measured net uptake has emerged, otherwise at 540 s. All 144 reference years pass the controller service screen. The eight records are related weather histories, without independent installations.

| Conductance per 10 g | Rate at 110 °C | Fixed wins / 8 | Fixed median | Feedback wins / 8 | Feedback median | Worst feedback |
|---|---:|---:|---:|---:|---:|---:|
| 0.10 W/K | 0.010/s | 3 | −0.06 | 8 | 1.16 | 0.98 |
| 0.10 W/K | 0.003/s | 0 | −2.20 | 6 | 0.54 | −0.01 |
| 0.30 W/K | 0.010/s | 8 | 3.02 | 8 | 1.81 | 1.49 |
| 0.30 W/K | 0.003/s | 6 | 1.25 | 8 | 1.12 | 0.39 |
| 1.00 W/K | 0.010/s | 8 | 3.25 | 8 | 2.38 | 1.87 |
| 1.00 W/K | 0.003/s | 6 | 1.87 | 8 | 1.43 | 0.49 |

At 0.30 W/K the fast model chooses the short high-pressure interval in 20,281 of 20,855 feedback cycles. The slower one chooses it on **all 22,952**. At the same conductance some reference cycles reach 161.45 kPa absolute during regeneration. The largest 3 s cooled suction estimate is 39.36 L/min per 10 g, with potentially greater edge demand. No sizing or safety limit follows. A deep dip during withdrawal can occur despite reaching the heating set point in every reference year. The 180 s threshold requires separate measurements of gas and water. [A literature check](../kinetics/README.md) explains why a mass reading alone could reverse the action.

## Synthetic response

Of the 144 hypothetical 7269 annual histories, 93 pass service and 51 terminate at the hot pressure screen (fault 33). Phoenix 2023, Phoenix 2025 and Delhi 2023 each have 13 of those terminations. The closed bed crossed the 250 kPa total or 100 kPa CO₂ applicability limit. These are exclusions within the model. The [earlier weather study](../heatpump/CALENDAR.md) lowers the set point using an equilibrium screen. Here no such advance correction is applied. An incomplete year earns no price. Very low subtotals from the successful subset cannot establish all-weather operation.

## Calendar accounting

Use the [causal air controller](../dispatch/LOCK.md) at a 76.5% target and fixed fan. Carry residual gas and water inventories, return to the next air temperature after cooldown, pause outside the extended weather region, charge a positive sensible increment on resumption from a gap, and keep all attempted feed. Apply one dry assay per discharge. Debit all vacuum work, including rejected gas. Bill dense compression only on accepted gas and debit any depletion of initial stored CO₂. Use the [price conventions](../amine/ACCOUNTING.md) with gross delivered heat, including the added wall and no heat recovery. Thermal assembly and energy assumptions are [given here](README.md).

In the raw file type −1 is A, type 1 is 7269 at half uptake rate. Valve 0 is single, 1 fixed split, 2 feedback. Peak_W in the raw data covers withdrawal only. The allowed heater input is 10 W throughout heating and withdrawal. Time is in hours, and n counts discharges. A final partial contact or insufficient time to begin another complete regeneration ends the year. The carbon inventory residual must remain within 0.0001 mol/kg for a price. The first run used the implicit heat balance. The shared source now also checks the separately accumulated energy residual at every completed cycle. This extra check was used for the [early collection](../early/README.md) runs and refined central assay. It is not a measurement.

Run the final command to rescore the supplied records or all commands here to recompute, with an absolute scratch directory R

```sh
c++ -O3 -std=c++17 years.cpp -o "$R/years"
python3 -B years.py > "$R/yrplan"
"$R/years" ../relay/validation.csv < "$R/yrplan" > finite.csv
python3 -B budget.py
```

In limits.csv the tariff column summarizes only matched qualifying pairs. Negative ceilings mean that assigned media and face charges already exceed $5/t.
