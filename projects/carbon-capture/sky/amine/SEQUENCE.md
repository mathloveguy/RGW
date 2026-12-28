# Carry the bed through a year

[Local steady rates](TRIAL.md) · [Mass ledger](campaigns.csv) · [Annual prices](sequence.csv) · [Time penalty](lag.csv) · [No-foresight run](../dispatch/README.md)

A bed can keep one lean inventory at a time. On the Daejeon station record, 2,119 complete cycles of A in interaction model 1 span 4,609 feed hours and 1,589 turnaround hours. The credit is 105.25 kg CO₂ per dry kg per normalized year. This forecast model still lets the bank avoid failed starts. It grants much more heat transfer than the flat 50% dry sensible assumption in the earlier price table. The transition to a new heat bill matters.

| Daejeon station, A | Upstream electric work, kWh/t | Purchased heat, GJ/t | Partial $/t at one heat price |
|---|---:|---:|---:|
| 3 kPa | 193.44 | 7.252 | 75.38 |
| 18 and 3 kPa | 72.27 | 7.108 | 71.24 |
| 35, 12 and 3 kPa | 54.13 | 7.002 | 70.33 |

The compressor work above includes the cold purge and the assumed 60% vacuum efficiency. Independently charge 49.97 kWh/t for the fan and 88.56 for dense delivery. In the three-line case $36.30/t comes from media and $3.74/t from the face. Every cycle's entire dry product must clear the purity screen. A net 75.70% of accepted feed reaches booked gas.

## Does the intermediate hold still help?

Keep the three pressure lines. In the [intermediate-temperature study](SHIFT.md) A opens first at 65 °C to 5 kPa. The following differences use the actual calendars and model 1. The discounted heat case uses $1/GJ through 65 °C and $3.50/GJ above it, with a stepped tariff. The uniform case charges $3.50/GJ at both levels. Positive values are savings in USD per captured tonne.

| Record | Extra 0 min, uniform | Extra 0 min, discount | Extra 15 min, discount | Extra 30 min, discount |
|---|---:|---:|---:|---:|
| Daejeon grid | −1.99 | 11.16 | 7.38 | 3.74 |
| Daejeon station | −1.95 | 8.72 | 5.56 | 2.34 |
| Phoenix grid | −1.01 | 2.41 | −0.53 | −3.51 |
| Phoenix station | −0.91 | 2.01 | −1.09 | −4.16 |
| Singapore grid | −2.65 | 14.54 | 11.88 | 9.22 |

At Daejeon station and no extra time, the stage increases purchased heat by 0.095 GJ/t and upstream electricity by 50.52 kWh/t. Its value depends on displacing **4.17 GJ/t of the hotter heat** and accessing the lower tariff. The 15 min penalty removes 7.48% of annual output there. At Phoenix station it removes 8.61% and reverses the sign of the price advantage. Do not assume cheap heat is available for an ordinary-air deployment. The [electric-only test](../heatpump/README.md) addresses that case.

## How to read the forecasts

[120 schedules](sequence.py) use hourly weather in order on a 10 s clock. Update the air entering 28 cells, retain the last eligible point while the cumulative capture meets the target, and use the final feed conditions to initialize release. Exposure can span multiple hours. The 45 min turnaround increases only when a warm discharge actually occurs. The [temperature cascade](HEAT.md) uses an 8 K approach and 1 K temperature intervals in these runs. Its external heat represents a favorable matching limit. The ideal hot and cold streams might need storage to meet. Keep temporally distinct gas cuts separate before compression.

For a predicted failure, skip to the next hour and preserve lean inventory without expending gas or power. Physical downtime is counted, all subsequent admitted cycles inherit their predecessor's residual and no cycle can finish beyond the year. The 80% option changes the air-side endpoint. Its acceptance floor after purge stays 74.5%. Remove initial carbon drawdown and require the annual carbon residual below 0.0001 mol/kg. Normalize the leap year at 90% of 8,760 h. Use the [controller experiment](../dispatch/README.md) to charge starts without foresight and the [timed experiment](../relay/README.md) to challenge the equilibrium pressure path.
