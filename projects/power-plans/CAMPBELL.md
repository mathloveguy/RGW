# Campbell coal generation after the planned retirement

**Request a reliability comparison with the plant removed before scheduling.** From June 2025 through September 2026, J.H. Campbell generated **7.377 TWh net** and reported **7.993 million metric tons of direct CO₂**. A replacement mix serving the same load would emit less at an average below 1.083 metric tons per delivered MWh, counting all added generation, losses and storage charging. What would have run, and at what cost, remains unresolved. These plant totals are not avoided emissions.

[Winter evidence across three orders](MISO_WINTER.md) · [Michigan resource plan](CONSUMERS.md) · [Joint summer study](MICHIGAN_OVERLAP.md)

## Dates change the answer

[DOE Order 202-26-51, pp. 1, 4 and 12–13](https://www.energy.gov/documents/doe-order-no-202-26-51#page=4) describes a planned May 31, 2025 shutdown and successive orders keeping the plant available. On 11 September 2026 the D.C. Circuit [vacated the first of these orders](MICHIGAN_V_DOE.md); the ruling did not decide on the later orders. Paragraphs A–D address economic dispatch, daily reporting and availability information. Paragraph G explicitly excludes treating Campbell as a capacity resource. This order runs November 15, 2026 through February 12, 2027. The measurements below end **before** this order. They test historical claims only. The [November 2025 order in force during January](https://www.energy.gov/sites/default/files/2025-11/Order%20No%20202-25-9.pdf#page=8) had its own terms.

| Inclusive dates | Hours with positive gross generation | EPA gross MWh | EIA net MWh | Direct metric t CO₂ |
|---|---:|---:|---:|---:|
| Jun 1, 2025–Sep 30, 2026 | 10,877 | 7,972,134 | 7,377,167 | 7,993,006 |
| Jan 1–Sep 30, 2026 | 5,741 | 4,044,386 | 3,732,471 | 4,065,640 |
| Jan 1–Jul 31, 2026 | 4,277 | 2,651,055 | 2,441,255 | 2,670,559 |
| Jan 23–Feb 1, 2026 | 240 | 201,962 | — | 203,106 |
| Jan 23–Feb 6, 2026 | 360 | 304,186 | — | 305,749 |
| Jan 24, 2026 | 24 | 18,780 | — | 18,890 |

The order's January–July **net** amount agrees exactly with the later September EIA-923 vintage. Its cold-period **201,962 MWh** matches EPA's hourly gross generation through February 1. The instructions in footnote 20 instead end February 6 and add 102,224 MWh. These two dates suffice to explain the discrepancy. Retain February 1 for a reproduction of the stated cold-alert figure. Avoid comparing gross MWh to load served without station use.

**How concentrated was generation?** Sort the 273 days of January–September 2026 by output. Even the 30 highest days together account for only 17.98% of gross generation. Sorting separately by CO₂ shows at least **82.19%** of CO₂ occurred outside any choice of 30 calendar days. Outside any 90 days the corresponding minimum is 48.86%. These bounds do not classify days as emergencies. Startup time, minimum load, fuel security and system economics can require operation beyond a named alert.

## Costs, authority and information to seek

[Consumers' third-quarter report, Note 2](https://www.sec.gov/Archives/edgar/data/811156/000081115626000032/cms-20260930.htm) estimates **$303m** in expected recovery after **$344m** of MISO revenues from the first order through September 30, 2026. For a date comparison beginning [May 23, 2025](https://www.energy.gov/ceser/2025-doe-202c-orders), full calendar days give 8.145 TWh gross and 8.171 Mt direct CO₂ through September 30. This includes days before the planned shutdown. The figures span a different boundary from the first table row and do not establish amounts allowed, customer charges or avoidable costs.

Ask Consumers to distinguish its baseline retirement schedule from each federal extension in U-22127. For an operational review, request the operator's decision-time availability, commitments, start constraints, imports, outage data and dispatch instructions aggregated where needed. Test a no-Campbell schedule with the same demand, local delivery constraints, reserves and actual fuel limitations. Report replacement MWh, shortfalls, costs and system emissions. A state plan sensitivity can inform a separate federal decision. It cannot establish whether an operator met a particular federal obligation.

## Reproduce the measurements

Run `python3 michigan_cems.py` here. The [daily series](campbell_daily.csv) has 638 calendar days. [Net generation](campbell_net.csv) covers all three generators, including negative unit-months at idle units. The [hourly sample](michigan_example_hours.csv) covers January 24 and five recent matched July peak dates. Use [EPA's archived hourly data](https://zenodo.org/records/24649313), files epacems-2021.zip through epacems-2026.zip, and [EIA-923](https://www.eia.gov/electricity/data/eia923/) files f923_2025.zip and f923_2026.zip (September vintage, workbook dated November 18) for a full rebuild. Preserve names and place them in a scratch folder. Run `python3 michigan_cems.py --sources /path/to/data --save /path/to/output`. It checks input hashes, writes hourly intermediates to scratch and verifies the calendar and all target unit-hours before aggregating. The script reuses the EIA-923 sheet reader from [coal_history.py](coal_history.py).

- EPA plants 1710 units 1–3 and 1733 units 1–4. Use [local standard time](https://www.epa.gov/system/files/documents/2025-09/part_75_emissions_monitoring_technical_questions_and_answers.pdf#page=217). Gross MW times operating hours give MWh. Sum reported CO₂ mass in short tons and multiply by 0.90718474. [EPA's guide, p. 8](https://www.epa.gov/system/files/documents/2022-07/CAMD%27s%20Power%20Sector%20Emissions%20Data%20Guide%20-%2007182022.pdf#page=8) explains how partial hours enter published data. A separate AI check on Cumberland's 2025 EPA records reproduced 10,281,710.852 short tons and 9,794,971.41 MWh, including the daily totals, using these conventions. The reported series can include substitute values.
- EIA-923 Page 4 Generator Data provides monthly net MWh. Preserve negative numbers and stop at the last reported month. Do not extend these series with zeros. The difference between gross and net does not identify hourly delivered MW. All comparisons use whole units without ownership scaling.
