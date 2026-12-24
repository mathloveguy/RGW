# P-ON · Carrying heat across midnight in Ontario

**Replanning once a day kept 99.70% of the savings available with perfect price knowledge.** For the 55 days from 1 October through 24 November 2026, forcing the tank to empty nightly cost CAD 399.52. Knowing the settlement adjustment in advance improved the rolling schedule by only CAD 2.72. These are modeled energy costs for a steady 1 MW thermal load.

## What the operator knows

For an Ontario non-dispatchable load, use the day-ahead Ontario zonal price (DA) plus the load forecast deviation adjustment (LFDA). The sum is the Ontario Electricity Market Price (OEMP). The [IESO settlement guide, pp. 2–3 and 5](https://www.ieso.ca/-/media/Files/IESO/Document-Library/training/Reference-Card-Finding-Electricity-Prices-Reports-for-Non-Dispatchable-Loads.pdf) distinguishes the normal calculation from the fallback if the day-ahead market fails. LFDA arrives after delivery.

The heat pump serves 1 MW of heat every hour at COP 2.5, with 0.8 MW of electrical capacity. The tank holds 8 MWh of heat, charges and discharges at up to 1 MW thermal, retains 99.9% hourly and has 95% round-trip efficiency before standing losses. Both ends of the study are empty. Direct heating draws 0.4 MW, costing CAD 29,018.95 for 528 MWh. Every schedule is billed on the same hourly DA + LFDA series.

| Prices used to plan | Time available to plan | Savings (CAD) | Share of best | Extra electricity (MWh) |
|---|---|---:|---:|---:|
| DA | One day, empty nightly | 5,439.00 | 92.87% | 12.12 |
| DA | Replan at 16:00 | **5,838.51** | **99.70%** | 12.79 |
| DA | All 55 days known | 5,853.50 | 99.95% | 12.83 |
| OEMP | One day, empty nightly | 5,440.96 | 92.91% | 12.04 |
| OEMP | Replan at 16:00 | 5,841.24 | 99.74% | 12.70 |
| OEMP | All 55 days known | 5,856.35 | 100% | 12.74 |

Only the first two rows use information available by the decision time. Plan the first day from the preceding day's report. For rolling control, execute through 16:00 EST, then optimize the remaining eight hours and the next 24 using the current stock. Plan to finish empty, but replace the last eight hours each day when the next price file arrives. Execute the full last plan. The tank retained heat across 44 of 54 midnights. The DA rolling schedule saved **20.12%** against direct heating. The settlement-aware rolling comparison holds the replanning times fixed. Differences use unrounded [results](results.csv).

## What would change the emissions result?

Charging consumed 217.655 extra MWh and discharge displaced 204.867 MWh. For the shift to cut emissions, the weighted mean marginal rate in the displaced hours must exceed **1.06242 times** the rate during charging. This condition requires no generation data.

| Diagnostic rate | Added load (kg/MWh) | Displaced load (kg/MWh) | Change versus direct |
|---|---:|---:|---:|
| Average generation mix | 99.66 | 107.47 | −0.59% |
| Gas response to net load | 134.79 | 120.56 | +6.84% |
| Constant gas rate | 400 | 400 | +2.42% |

Use [P5's Ontario conventions](../ca_isone_dispatch.py). Count gas at 400 kg/MWh and other reported generation at zero. For the second row regress hourly changes in this emissions proxy on changes in Ontario demand less wind, solar and nuclear. Fit slopes within OEMP bands split at 0, 30 and 70 CAD/MWh. These are descriptive estimates. The average result for the same schedule is +0.64% in October and −2.30% during the November subset.

All 1,320 hourly gas totals have a negative quality code. The [IESO display rule](https://reports-public.ieso.ca/docrefs/stylesheet/GenOutputbyFuelHourly_HTML_t1-1.xsl) marks these red. The [report description](https://reports.ieso.ca/docrefs/helpfile/GenOutputbyFuelHourly_h1.pdf) flags generator telemetry problems and limits coverage to registered units of at least 20 MW.

The average-mix saving of 326 kg can disappear with a gas correction bounded by **44.22 MWh per hour**. For each hour with gas $G$ and total output $T$, replace $400G/T$ by $400(G+x)/(T+x)$. This increases with $x$ because $T>G$. Under $|x|\le b$ the largest emissions change therefore takes $x=+b$ in charging hours and $-b$ in displaced hours. The sign crosses between 44.21 and 44.22. This is a worst-case sensitivity. The flags provide no error magnitude or direction.

## Data and checks

The [hourly extract](hourly.csv) fixes the [IESO](https://www.ieso.ca/terms-of-use) public reports read on 22 December 2026. The source files change and the day-ahead directory rolls forward. [Extraction](read_reports.py) checks 61 prior-day timestamps, revision 1, 24 distinct EST hours per day, seven fuel categories and matching demand and price keys. All 61 reports were created by 14:31:15 on the preceding day. The final LFDA subset ends at hour 24 on 24 November. Adding the 144 preliminary hours through 30 November gives CAD 6,400.46 saved on CAD 32,132.74, or 99.72% of the corresponding hindsight savings. Neither window fills the [2025 gap](../CA_ISONE.md).

* [Day-ahead prices](https://reports-public.ieso.ca/public/DAHourlyOntarioZonalPrice/) use `PUB_DAHourlyOntarioZonalPrice_YYYYMMDD.xml`, field `ZonalPrice`. [LFDA](https://reports-public.ieso.ca/public/HourlyLFDALTD/) uses `PUB_HourlyLFDALTD_2026.csv`, matching the [yearly file](https://reports-public.ieso.ca/public/HourlyLFDA/) in every selected hour. Prices in the extract are Canadian cents per MWh.
* [Demand](https://reports-public.ieso.ca/public/Demand/) and [generation](https://reports-public.ieso.ca/public/GenOutputbyFuelHourly/) use `PUB_Demand_2026.csv` and `PUB_GenOutputbyFuelHourly_2026.xml`. The dispatch sees neither file.
* October and November arithmetic mean components round to 54.53 + 0.20 and 54.84 + 0.16, matching the [published monthly table](https://ieso.ca/Power-Data/Price-Overview/Ontario-Market-Prices). Averaging hourly sums gives 54.7384 and 55.0090. The displayed totals of 54.73 and 55.00 match sums of rounded components.

Run with NumPy and SciPy (tested with 2.5.5 and 1.18.1).

~~~sh
cd projects/industrial-heat/marginal/ontario
python3 settlement.py
# Optional reconstruction from the 64 original files
python3 read_reports.py REPORT_DIRECTORY | cmp - hourly.csv
~~~

[The checker](settlement.py) verifies the input digest and each [LP](../storage.py) against its dual bound to CAD 0.000001. It checks the executed heat balance, stock, limits and absence of simultaneous charging and discharge. A second formulation uses only electricity and discharge-ready inventory, with two inequalities per hour and strictly positive prices. All 12 hourly schedules agreed within $2\times10^{-14}$ MW in this run.

This AI-checked model excludes demand charges, Global Adjustment, distribution charges, capital costs and process variability. No metered customer savings or realized emissions reductions were verified. The [monthly demand follow-up](DEMAND.md) finds the original schedule loses CAD 319 on selected October bill components. A 500 kW cap saves CAD 780. Next use a winter meter trace and independently measured marginal emissions.

The [eighteen-month extension](SEASONS.md) repeats both tests for every complete month from June 2025 through November 2026. Daily replanning again kept 99.70% of perfect-foresight savings, and 98.80% in the worst month. The billing result varies by month: the energy-only schedule lost money in 7 of 18 months, and a peak limit carried over from the previous month lost CAD 355 in March 2026. A constant 500 or 600 kW limit gained in every month with the distribution charge alone. If transmission rates were charged on the same peak, 500 kW would lose in four months. Over the same months the [CO₂ attributed to the schedule](EMISSIONS.md) has no convention-free sign: −4.1% with the hourly average mix, +1.5% with a gas-on-the-margin proxy and +7.1% with the net-load slope used above, for 2.4% more electricity.
