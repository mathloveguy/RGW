# Can wind, humidity or sunlight make ordinary-air capture cost $5/t?

[Global extension with 42 climates, a two-ended Fiban stack and a nine-point economic test](world/README.md)

**No tested route supports that delivered price.** Charging for replacement media closes the 95 °C solar path for both previous hypothetical responses at US average industrial electricity. A new higher-temperature response gives the largest useful equipment budget in this comparison. It still requires an unusually inexpensive pressure-cycling collector. The first decision is whether to measure a reversible pressure curve on a small supported sample. A field installation is premature.

| Question | Result for the stated conditions | Next decision |
|---|---|---|
| [Can natural humidity cycles pay for the medium?](HUMIDITY.md) | In the Phoenix station replay the 218 water ceiling can support at most **$0.030/kg** over five years for 1 atm release, or $0.072/kg even if the humidity work could cover full delivery. | Measure total moving water and hourly or faster log-RH variation. Count every auxiliary reservoir. |
| [Can purchased water support fast swings?](HUMIDITY.md) | At 2% RH, a pure liquid source at Phoenix's low-season rate plus electric compression still costs at least **$5.55/t** at the favorable $58.50/MWh sensitivity. | Surplus evaporative work would need to power part of high-pressure delivery or water would need to cost less. |
| [Can a common salt supply the specified loadings?](SALT.md) | At 50% conversion the 218 target requires **65.3 wt%** dry K₂CO₃. Bicarbonate alone carries more water than allowed on an anhydrous baseline. | Test a formed coupon for salt loss, local RH, transient water and usable backpressure. |
| [Can low-temperature solar heat make up the difference?](SOLAR.md) | At $85.10/MWh and 95 °C, even ideal separate pressure cuts plus $0.30/kg replacement at 25,000 strokes cost **$6.00/t for 7269** and **$5.15/t for 218**, before paying for heat or equipment. | Seek a measured change in the shape or temperature dependence of the isotherm. |
| [What new response would change that result?](AFFINITY.md) | For Hill exponent 4, 218 cold loading, $85.10/MWh, 80% compression efficiency and $1/t held aside, a 95 °C cycle requires **126.92 kJ/mol** binding and a half-pressure near **29.52 Pa** at 25 °C. | Fit a temperature series and check the implied large entropy loss before optimizing synthesis. |
| [Would a hotter pressure cassette help?](CASSETTE.md) | An unverified 86.64 kJ/mol response with the same half-pressure could leave **$11.30/m²** for all installed equipment in a Phoenix solar sensitivity. Charging $24/m² for the structure alone and reoptimizing gives **$7.05/t** before other plant costs. | Require a credible fully installed area price, then measure discharge pressure, water swing and durability together. |

## Boundaries

* All tests concern ordinary outdoor air and a regenerable medium. The common comparison is one metric tonne of dry, pure CO₂ delivered at 15 MPa. The [cassette](CASSETTE.md) instead checks 99.5% dry inventory purity and prices compression on a pure-fluid approximation. Actual impurity control, conditioning and storage remain separate. No offsets, subsidies, stored-mineral sales, enriched feeds or free utility contracts are assumed.
* These are **conditional lower costs or upper budgets** and a separate illustrative process calculation. They isolate expensive steps by giving favorable treatment to omitted equipment and losses. Inputs from different alternatives cannot be added indiscriminately. A subtotal below $5 leaves a budget. It cannot establish an all-in plant price. Negative budget margins identify a specific claim that fails within the model. No measured material, field production, independent certification or net removal follows.
* [Delivered electricity](../energy/README.md) uses the [2025 US industrial average](https://www.eia.gov/electricity/Annual/table.php?t=epa_02_04.html) of $85.10/MWh, [New Mexico's favorable state average](https://www.eia.gov/electricity/annual/html/epa_02_10.html) of $58.50 and the tariff study's Korean 50 MW, 7,884 equivalent-hour case of $127.60 before recoverable VAT. These are comparisons, not site contracts. Use the [prior joint targets](../../sky/materials/README.md), [pure-fluid reference](../../sky/physics/fluids.csv) and [2024 hourly observations and gridded estimates](../../sky/climate/README.md). Meteorology and tariffs are varied separately. The 420 ppm and 74.5% benchmark is explicit where finite airflow is counted. Pressure-only screens instead favor the medium by holding the inlet partial pressure constant without depletion.
* The [wind study](../../sky/wind/README.md) already assesses passive air supply. Here the [warm surface calculation](SALT.md) quantifies the opposing changes in stack draft and sensible heat recovery, and the [compression test](compression.csv) prices the remaining fan pressure. A fan saving by itself cannot create the chemical work of concentration.

## Reproduce offline

Use Python 3 with the standard library, from this directory. The weather-dependent scripts read the [existing snapshot](../../sky/climate/year.csv). A different path to a table of the same shape can be passed as their only argument. Retain the sample provenance and flag any replacement inputs.

```sh
python3 -B humidity.py
python3 -B weather.py
python3 -B resources.py
python3 -B solar.py
python3 -B stroke.py
python3 -B affinity.py
python3 -B plate.py
python3 -B coupon.py
python3 -B salt.py
```

[Shared constants and units](common.py) use kg/mol for molar masses, natural logarithms and USD per metric tonne unless a column states otherwise. Missing or negative thresholds denote either an infeasible case or an out-of-range extrapolation as explained in each note. The scripts regenerate the CSV files in place. The material model and weather cases are deterministic sensitivities. No statistical distribution over plant outcomes is implied.
