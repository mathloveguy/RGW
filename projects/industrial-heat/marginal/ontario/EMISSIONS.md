# P-ON · CO2 attributed to the storage schedule over 18 months

**The sign depends on the accounting convention.** From June 2025 through November 2026, daily replanning on price lowered attributed CO2 by 18.9 t (4.1%) under the hourly average Ontario mix, but raised it by 29.2 t (1.5%) under a gas-on-the-margin proxy and by 56.1 t (7.1%) under the net-load slope used in [README.md](README.md). Peak limits of 700 kW or less shrink all three differences, and no tested limit changes a sign.

This is an AI calculation without independent review. It is modeled for an assumed 1 MW heat load, with no metered data. It does not show that a load this small changes which plants Ontario runs, or that any emissions happened or were avoided.

## Conventions

| Name | kg CO2e per MWh of load in one hour |
|---|---|
| Average mix | 390 × gas generation / total reported generation |
| Margin proxy | 390 if gas generation exceeds 500 MWh in the hour, otherwise 0 |
| Net-load slope | Fitted change in 390 × gas per unit change in Ontario demand less wind, solar and nuclear, within day-ahead-plus-LFDA price bands at 0, 30 and 70 CAD/MWh |

* **Gas factor.** The IESO states that [Ontario's gas fleet averages about 390 t CO2e/GWh](https://www.IESO.ca/-/media/Files/IESO/Document-Library/planning-forecasts/apo/Mar2024/Carbon-Pricing-Module.pdf). The document is dated March 2024 and gives no data year for the figure. README.md uses 400. With one non-zero fuel, the factor scales tonnes and leaves percentages and signs unchanged.
* **Other fuels** count as zero. Biogenic CO2 from biofuel is not counted. Upstream methane, line losses and imports are left out.
* **The margin proxy is not a dispatch model.** It assumes gas responds whenever it is running above a threshold. Otherwise hydro, nuclear, wind or exports are assumed to adjust. It ignores imports and exports.
* **The net-load slope** reuses `settlement.net_rate`. It is a regression fitted after the fact, here month by month. It is a descriptive estimate. Its tonnes are not an inventory total.
* **Split.** "Extra use" values the added electricity at the month's mean factor. "Timing" is the rest. The extra electricity comes from tank losses. COP is fixed at 2.5. Of the 124.5 MWh, about 103.6 MWh is charging and discharging loss (95% round trip) and 20.9 MWh is standing loss (0.1% of the stored heat per hour).

The "two timing estimates" in the [industrial-heat overview](../../README.md) are the average mix and the net-load slope. The +2.42% in README.md is the constant gas rate, which is the extra electricity alone.

## Schedules

"Flat" draws 0.4 MW every hour with no storage. "Shifted" is the energy-only daily replanning schedule from [SEASONS.md](SEASONS.md), made by the same `seasons.py` and `settlement.py` functions. Each month starts and ends with an empty tank. It used 5,385.3 MWh against 5,260.8 MWh flat (+2.37%).

## Eighteen months, with and without a peak limit

Difference from flat in t CO2e (percent), then months with an increase. "Carried" is the limit taken from the previous month, so it covers 17 months. The fixed limits plan on day-ahead price plus 60, as in SEASONS.md.

| Schedule | Extra MWh | Average mix | Margin proxy | Net-load slope |
|---|---:|---:|---:|---:|
| Energy only | +124.5 | −18.94 (−4.08%), 2/18 | +29.15 (+1.45%), 15/18 | +56.06 (+7.15%), 17/18 |
| 450 kW | +34.3 | −4.02 (−0.87%), 1/18 | +9.67 (+0.48%), 16/18 | +19.07 (+2.43%), 18/18 |
| 500 kW | +57.9 | −7.05 (−1.52%), 1/18 | +15.40 (+0.76%), 16/18 | +31.18 (+3.97%), 18/18 |
| 600 kW | +89.1 | −12.44 (−2.68%), 1/18 | +22.17 (+1.10%), 15/18 | +45.28 (+5.77%), 18/18 |
| 700 kW | +105.3 | −16.49 (−3.55%), 2/18 | +24.78 (+1.23%), 15/18 | +51.97 (+6.63%), 17/18 |
| 800 kW | +114.5 | −19.31 (−4.16%), 2/18 | +25.84 (+1.28%), 15/18 | +54.42 (+6.94%), 17/18 |
| Carried (17 months) | +79.8 | −9.84 (−2.20%), 2/17 | +23.62 (+1.24%), 15/17 | +44.92 (+6.05%), 17/17 |

The average mix and the margin proxy have the same sign in only 5 of 18 months for the energy-only schedule. The average mix and the net-load slope agree in 3.

## Season

Energy-only schedule. Winter is December–February (one winter). Summer is June–August (two summers).

| Season | Months | Average mix | Margin proxy | Net-load slope |
|---|---:|---:|---:|---:|
| Winter (DJF) | 3 | −0.42 t (−0.46%), 1 up | +7.89 t (+2.34%), 3 up | +10.70 t (+8.30%), 3 up |
| Spring (MAM) | 3 | −4.66 t (−9.56%), 0 up | −6.71 t (−2.15%), 1 up | +2.07 t (+1.50%), 2 up |
| Summer (JJA) | 6 | −8.91 t (−5.68%), 0 up | +11.41 t (+1.67%), 5 up | +24.03 t (+9.48%), 6 up |
| Autumn (SON) | 6 | −4.95 t (−2.93%), 1 up | +16.56 t (+2.43%), 6 up | +19.27 t (+7.29%), 6 up |

With a 500 kW limit, winter is −0.57%, +1.07% and +4.08%. Summer is −1.79%, +0.96% and +4.91%.

## Why: price against each factor

Pearson correlation of the day-ahead price with the hourly factor, over all hours and then after removing each day's mean. The second is closer to what a tank can use.

| Season | Average mix | Margin proxy | Net-load slope |
|---|---:|---:|---:|
| DJF | +0.51 / +0.23 | factor constant | −0.48 / −0.30 |
| MAM | +0.67 / +0.62 | +0.37 / +0.25 | −0.17 / −0.17 |
| JJA | +0.52 / +0.43 | +0.10 / +0.05 | −0.60 / −0.61 |
| SON | +0.34 / +0.46 | factor constant | −0.40 / −0.65 |
| All | +0.47 / +0.37 | +0.12 / +0.06 | −0.39 / −0.48 |

* Cheap hours tend to have a smaller gas share. Over the 18 months, moving use into them lowers the average-mix total by more than the extra electricity adds. It did not in February or October 2026.
* Gas exceeded 500 MWh in 98.1% of hours. The margin proxy is therefore nearly constant, and mostly counts the extra electricity. Its timing part comes chiefly from spring.
* The fitted net-load slope is smallest in the top price band (70 CAD/MWh and above; hour-weighted mean 113 kg/MWh) and largest in the 30–70 band (165), not in the cheapest ones (145 for 0–30). Moving use from the top band into lower ones raises that estimate.

## How much the margin threshold matters

Energy-only schedule. The four thresholds were set before the results were seen.

| Gas threshold (MWh in the hour) | Share of hours above | Difference | Months up |
|---:|---:|---:|---:|
| 250 | 99.1% | +38.26 t (+1.88%) | 17/18 |
| 500 (main) | 98.1% | +29.15 t (+1.45%) | 15/18 |
| 1,000 | 96.3% | +9.98 t (+0.51%) | 14/18 |
| 2,000 | 88.2% | −52.28 t (−2.89%) | 8/18 |

A high threshold reverses the 18-month sign. The proxy's answer rests on a few low-gas hours, mostly in spring, and is weak evidence either way.

Fitting the net-load slope once over all 18 months, not month by month, gives +58.01 t (+7.37%), up in 18 of 18 months.

## Month by month, energy-only schedule

[emissions.csv](emissions.csv) has every month, schedule and convention, including the extra-use and timing split. Tonnes are CO2e.

| Month | MWh flat | MWh shifted | Average: flat t | shifted t | diff t (%) | Margin: flat t | shifted t | diff t (%) | Slope: flat t | shifted t | diff t (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2025-06 | 288.0 | 294.5 | 17.05 | 15.01 | −2.03 (−11.93) | 107.48 | 106.45 | −1.04 (−0.97) | 42.39 | 42.45 | +0.06 (+0.14) |
| 2025-07 | 297.6 | 304.4 | 28.96 | 27.34 | −1.62 (−5.58) | 116.06 | 118.71 | +2.64 (+2.28) | 43.00 | 48.82 | +5.82 (+13.53) |
| 2025-08 | 297.6 | 304.5 | 27.50 | 26.24 | −1.26 (−4.57) | 116.06 | 118.76 | +2.69 (+2.32) | 42.97 | 50.31 | +7.34 (+17.09) |
| 2025-09 | 288.0 | 294.9 | 26.22 | 23.79 | −2.43 (−9.28) | 112.32 | 115.00 | +2.68 (+2.39) | 59.22 | 64.31 | +5.09 (+8.59) |
| 2025-10 | 297.6 | 305.0 | 28.10 | 26.75 | −1.35 (−4.79) | 116.06 | 118.96 | +2.89 (+2.49) | 52.09 | 55.89 | +3.80 (+7.29) |
| 2025-11 | 288.0 | 295.3 | 25.40 | 24.81 | −0.60 (−2.35) | 112.32 | 115.16 | +2.84 (+2.53) | 41.72 | 45.56 | +3.85 (+9.22) |
| 2025-12 | 297.6 | 304.6 | 29.58 | 29.36 | −0.22 (−0.75) | 116.06 | 118.78 | +2.71 (+2.34) | 42.94 | 47.75 | +4.81 (+11.21) |
| 2026-01 | 297.6 | 304.5 | 29.87 | 29.55 | −0.32 (−1.07) | 116.06 | 118.74 | +2.68 (+2.31) | 47.75 | 50.15 | +2.40 (+5.03) |
| 2026-02 | 268.8 | 275.2 | 30.23 | 30.35 | +0.13 (+0.42) | 104.83 | 107.33 | +2.50 (+2.38) | 38.18 | 41.67 | +3.48 (+9.12) |
| 2026-03 | 297.6 | 304.7 | 20.58 | 19.67 | −0.92 (−4.45) | 111.23 | 112.32 | +1.09 (+0.98) | 44.74 | 46.07 | +1.33 (+2.98) |
| 2026-04 | 288.0 | 295.1 | 15.46 | 13.73 | −1.72 (−11.15) | 105.61 | 104.68 | −0.93 (−0.88) | 47.01 | 46.86 | −0.15 (−0.31) |
| 2026-05 | 297.6 | 305.1 | 12.72 | 10.70 | −2.02 (−15.91) | 94.85 | 87.98 | −6.87 (−7.24) | 45.91 | 46.79 | +0.88 (+1.91) |
| 2026-06 | 288.0 | 294.7 | 19.21 | 16.45 | −2.76 (−14.38) | 111.70 | 113.69 | +2.00 (+1.79) | 50.98 | 53.42 | +2.44 (+4.78) |
| 2026-07 | 297.6 | 304.1 | 29.29 | 28.22 | −1.07 (−3.64) | 116.06 | 118.60 | +2.53 (+2.18) | 39.20 | 43.51 | +4.31 (+10.99) |
| 2026-08 | 297.6 | 304.2 | 34.93 | 34.75 | −0.18 (−0.50) | 116.06 | 118.65 | +2.59 (+2.23) | 35.05 | 39.11 | +4.07 (+11.60) |
| 2026-09 | 288.0 | 294.8 | 29.64 | 29.40 | −0.25 (−0.83) | 112.32 | 114.96 | +2.64 (+2.35) | 37.79 | 39.73 | +1.94 (+5.13) |
| 2026-10 | 297.6 | 304.9 | 31.03 | 31.18 | +0.16 (+0.50) | 116.06 | 118.92 | +2.86 (+2.46) | 34.80 | 37.13 | +2.32 (+6.67) |
| 2026-11 | 288.0 | 294.8 | 28.61 | 28.13 | −0.48 (−1.69) | 112.32 | 114.96 | +2.64 (+2.35) | 38.65 | 40.92 | +2.27 (+5.88) |

The split for the 18 months:

| Convention | Difference t | From extra use | From timing |
|---|---:|---:|---:|
| Average mix | −18.94 | +10.95 | −29.89 |
| Margin proxy | +29.15 | +47.60 | −18.45 |
| Net-load slope | +56.06 | +18.59 | +37.48 |

## October–November 2026 check

The script reruns README.md's schedule for 1 October through 24 November, both on the pinned [hourly.csv](hourly.csv) and on the files read for this note.

| | Extra electricity | Average mix | Net-load slope | Margin proxy |
|---|---:|---:|---:|---:|
| README.md | +2.42% | −0.59% | +6.84% | not reported |
| This script | +2.4219% | −0.5942% | +6.8410% | +2.4219% |

The two sets of inputs have the same gas, total and net-load values in all 1,320 hours. The margin proxy equals the constant gas rate because every hour exceeded 500 MWh.

The monthly rows above differ somewhat from this check. They restart the tank each month, fit slopes by month and include all of November.

## Limits

* Attributing grid emissions to one load is a convention. None of these three is a measured marginal emissions rate.
* The [generation report](https://reports.ieso.ca/docrefs/helpfile/GenOutputbyFuelHourly_h1.pdf) covers registered units of at least 20 MW, so embedded solar and other small units are missing. Gas carries a negative telemetry quality code in 11,013 of 13,152 hours. No error size is published.
* The gas factor is one fleet average. Peaking units and part-load running differ.
* Imports and exports are ignored. Added Ontario use could change exports and so change generation elsewhere.
* One heat load, one tank, one COP, 18 months and one winter.

## Reproduce

Run from this folder with NumPy and SciPy (tested with 2.5.5 and 1.18.1). The cache folder must be outside this folder. The first run downloads about 17 MB from the [generation](https://reports-public.ieso.ca/public/GenOutputbyFuelHourly/) and [demand](https://reports-public.ieso.ca/public/Demand/) directories. It takes about 10 seconds plus the download.

~~~sh
python3 -B emissions.py /path/to/cache > emissions.csv
~~~

[emissions.py](emissions.py) prints the totals behind this note to stderr. It exits with an error if hours are missing, if its schedules do not reproduce `seasons.csv` savings to CAD 0.01, or if the README.md estimates are not reproduced. The 2026 IESO files change daily; a changed digest prints a warning.

Copyright © 2004-2026 Independent Electricity System Operator, all rights reserved. This information is subject to the Terms of Use set out in the IESO's website (www.ieso.ca).

## Independent check, 24 December 2026

A second AI session checked this note with its own fuel and demand parser, factor, fit and season code. It took the schedules from `seasons.py` and `settlement.py` without rewriting the optimiser. This is an AI check, not expert review. No tonne or percentage in the text above or in `emissions.csv` needed changing.

| Quantity | This note | Recomputed |
|---|---:|---:|
| MWh flat / shifted | 5,260.8 / 5,385.3 | 5,260.8 / 5,385.3 |
| Average mix, difference | −18.94 t (−4.08%) | −18.94 t (−4.08%) |
| Margin proxy, difference | +29.15 t (+1.45%) | +29.15 t (+1.45%) |
| Net-load slope, monthly fits | +56.06 t (+7.15%) | +56.06 t (+7.15%) |

* **Also matched.** Flat and shifted totals, the monthly table, the season table and its 500 kW figures, the peak-limit table, the gas thresholds, the correlations, the sign-agreement counts and the 11,013 quality codes. A rerun of `emissions.py` reproduced `emissions.csv` byte for byte. In all 750 rows extra use plus timing equals the difference to within rounding (0.0001 t).
* **Schedules.** Every hour of the energy-only schedules stays within 0–0.8 MW, the 8 MWh tank and 1 MW charge and discharge limits, meets the heat demand and ends each month empty.
* **Hours.** All 13,152 hours are present once in the generation and demand files, with 24 on each clock-change day. Gas is never missing. `OTHER` has no value in 18 hours of the generation files and is then left out of the total. `CONTROL ACTIONS` entries with a value are zero.
* **Gas factor.** The cached IESO document says the gas fleet averages approximately 390 t CO2e/GWh.
* **Wording corrected.** Three statements under "Why" and "Conventions" were narrowed or completed: the split of tank losses, the two months in which the average mix rose, and which price band has the largest slope. The missing data year of the gas factor was added. A quoted phrase credited to README.md is from the industrial-heat overview.

**Time alignment.** Generation and demand were moved together by one hour against price and schedule. A shift of −1 means each price hour takes the previous hour's data.

| Shift, hours | Average mix | Margin proxy | Net-load slope |
|---:|---:|---:|---:|
| −1 | −17.08 t (−3.68%) | +30.74 t (+1.53%) | +56.23 t (+7.07%) |
| 0 (as published) | −18.94 t (−4.08%) | +29.15 t (+1.45%) | +56.06 t (+7.15%) |
| +1 | −17.20 t (−3.70%) | +31.33 t (+1.56%) | +61.85 t (+7.84%) |

No sign changes. The within-day correlation of price with Ontario demand is highest at zero shift, both in daylight-saving months and in standard-time months, which supports the alignment used.

**Net-load slope fit.** The monthly fits are applied to the hours they were fitted on, so this is a description of those hours. Fitting each month on the other 17 months gives +58.09 t (+7.38%), up in 18 of 18. One fit on all months gives +58.01 t (+7.37%) from the script. So the 18-month result does not come from fitting month by month. Some monthly price bands are thin. Bands with fewer than 25 hours fall back to the month's overall slope (80 of 13,152 hours). A few others have only 28–49 hours and poorly determined slopes, for example 34 hours in July 2025. The standard errors behind that remark assume independent hours and are not reported as results.

**Not checked.** The day-ahead prices against IESO originals (see SEASONS.md), the optimality of the schedules, the generation report's 20 MW coverage statement, the live IESO files (cached copies only), whether the gas thresholds were fixed before results were seen, and the monthly figures of the peak-limit schedules one by one (only their 18-month and stated season totals).
