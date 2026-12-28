# Earlier withdrawal reduces pressure excursions in the model

[Study plan](LOCK.md) · [Fixed-weather experiment](README.md) · [All years](calendar.csv) · [Pairs](calendar_pairs.csv) · [Summary](calendar_summary.csv) · [Retuned challenge](../choice/README.md)

Apply six schedules to eight weather records, two release rates and two materials. At the common 3 L/min per 10 g hot-vapor cap, **181 of 192 runs** pass the gas screen. All 11 unresolved histories are synthetic 7269 with closed heating. Six are single and five split after heating. Both early-collection routes complete all histories. That suggests investigating when the first valve opens even if no second pressure line is affordable.

## The same headers, with earlier access

D uses sealed heating followed by 60% high and 40% low during withdrawal. H offers the high line during heating and uses the entire next interval for the low line. O offers only the low line, starting in heating. The k values are evaluated at the applicable hot set point. Reference A uses 18 and 3 kPa absolute. Synthetic 7269 uses the geometric-mean high and temperature-rule low of the [electric study](../heatpump/README.md). All currents, valves and flow limits here are mathematical controllers.

| H against D | Matched / 8 | H gains eligibility | Less expensive / matched | Median saving | Minimum saving | Least change in output rate |
|---|---:|---:|---:|---:|---:|---:|
| A, k 0.003/s | 8 | 0 | 8 | $7.49 | $5.90 | +5.97% |
| A, k 0.010/s | 8 | 0 | 8 | $1.27 | $0.51 | +0.45% |
| 7269, k 0.003/s | 6 | 2 | 6 | $1.69 | $1.07 | +7.62% |
| 7269, k 0.010/s | 5 | 3 | 5 | $0.45 | $0.31 | +2.07% |

Costs are per credited gross tonne. Use the engineering gross-heat case for A and an all-electric $12/MWh case with stretch media and face on 7269. Do not transfer savings between families. The minimum added capital ceiling for earlier switching on A is $5.09/m² across the 16 comparisons at a 7.5% carrying rate without any extra operating costs. A programmable change on an existing rig is the first thing to price. An extra standby pump could cost more than the entire saving.

## Does the pressure split matter?

H beats the **same-flow, early 3 kPa control O** in all 16 A comparisons. The median saving is $9.46/t at the slower rate and $10.35/t at the faster rate. The lowest savings are $1.81 and $2.77 respectively. The smallest break-even addition is $17.72/m² before other expenses. Singapore 2025 at 0.010/s gives a large contrast ($104.03 versus $84.03/t), with a change in electricity from 431.63 to 226.05 kWh/t and a simultaneous heat change from 16.16 to 13.12 GJ/t. Phoenix 2025 gives only $73.67 versus $70.89/t. A large part of the difference is specific to the low line exhausting its allowed gas volume in humid weather. [A better single setting and larger-flow counterfactual](../choice/README.md) are essential before proposing new equipment.

For A the maximum simulated chamber pressure in regeneration on H is 30.65 kPa absolute at the slower rate and 19.03 at the faster one. The analogous maxima on O are 116.75 and 125.59. A header cannot guarantee that the chamber pressure stays at its threshold under a finite flow limit. No value in this file is a pressure rating.

With less water, the answer changes. At 0.003/s, H is **more expensive than O in six of eight years** for 7269. Its median penalty is $0.21/t. At 0.010/s the median gain is only $0.23. Even H on the hypothetical material ranges from $9.23 to $11.75/t across all 16 histories at $12/MWh. All-electric heat is priced at half the Carnot COP, including the full cased gross heating duty. The relative value of thermal recovery is [tested separately](../bank/README.md).

Halving the final low-pressure time helps A at the faster rate in all eight climates but hurts at the slower rate in every one. It hurts 7269 in every year at both rates. Keep the full time in the primary comparison.

## Reproduction

Use the [same weather sequence, ledger and gas gates](../thermal/RESULTS.md). The released gas includes the entire warm phase. The new check also computes the absolute energy mismatch per completed cycle from stored internal energy, independent integration of applied heat and the outlet enthalpy. Its largest value among completed histories is below 0.000001 kJ/kg. This tests arithmetic only.

From here with an absolute scratch directory R

```sh
c++ -O3 -std=c++17 ../thermal/years.cpp -o "$R/earlyyears"
python3 -B panel.py > "$R/earlyplan"
"$R/earlyyears" ../relay/validation.csv early < "$R/earlyplan" > path.csv
python3 -B summary_early.py year
```

The [raw ledger](path.csv) uses valve IDs 10–15 in the order specified in [set.py](set.py). Use the final line only to rescore. Within this approach, rate, material and weather remain shared counterfactuals. No independent physical replicate was observed.
