# Can one Idaho load shift protect both the utility and the wider grid?

**20 December 2026 · [Planning question](IDAHO_FEEDBACK.md) · [The original portfolio and grid test](IDAHO_SHIFT.md)**

Ask for a small voluntary trial with an earlier group, a later group and an unchanged control. Test **19 MW from 3–7 p.m. plus 31 MW from 5–9 p.m. per 50 MW** of flexible load. At 100 MW test 44 and 56 MW. Move the energy into 10 a.m.–2 p.m. in both cases. These are target proportions for testing. Even a successful test of this shape would still require incremental customers, larger enrollment, a notification rule and a reliability study.

Adding Idaho Power’s own hourly load to the [balancing-area screen](IDAHO_SHIFT.md) changes the 100 MW split from 41/59 to 44/56. Across both sets of historical peaks the minimum reduction rises from 53 MW with the first split to **56 MW** with the second. A single 6–10 p.m. group can miss the maximum entirely. A limited number of dispatches can miss it too.

## Resolve the hour first

Idaho Power is the sole utility in FERC Form 714 planning area C000620. In 2021–25 all 11,040 June–August hours are present. All five summer maxima match Part III Schedule 1, including 3,793 MW on July 22, 2024. [Form 714 instructions, p. 15](https://docs.catalyst.coop/pudl/en/v2026.6.1/_downloads/f48d006b011903ae36c2e6a5acfb4f81/ferc714_instructions_2021-04-16.pdf#page=15) specify standard time. All these summer days are marked MST, while [Schedule 82](https://docs.idahopower.com/pdfs/aboutus/ratesregulatory/tariffs/308.pdf#page=5) uses daylight time.

Three checks keep the label from silently shifting a peak.

* [Form 1, schedule 401b](https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/stable/ferc1_xbrl/monthly_peaks_and_output_401b_duration.parquet) agrees with Form 714 on MW and date for all 15 summer monthly maxima. Reported hours agree in all 12 months during 2021–24. In June, July and August 2025 Form 1 records 20, 19 and 18. Form 714 records 19, 18 and 17.
* Compare consecutive hourly demand changes in each series with [EIA-930 IPCO](IDAHO_SHIFT.md), whose UTC time is explicit. Take filed hours ending 03–23 within each day. For 2021–24 the correlation with the same hour-ending number on the Boise clock is 0.971–0.998. Shifting Form 714 one hour later gives 0.893–0.918. In 2025 the figures reverse to 0.777 and 0.885. Mean absolute differences in 2025 drop from 55.5 to 32.6 MW.
* The [2024 corporate report](https://docs.idahopower.com/pdfs/AboutUs/sustainabilityReport/2024_CorporateResponsibilityReport_Final_Web.pdf#page=13) places the 3,793 MW peak at 5–6 p.m. The two federal records show hour ending 19. The report excerpt does not settle the time zone. Ask for the underlying UTC intervals and confirmation of how the tariff clock relates to the filings.

Retain two uniform interpretations. In A, filed hour ending 19 is 6–7 p.m. Boise time. In B, the MST metadata applies literally and gives 7–8 p.m. in summer. A third mapping uses A through 2024 and B in 2025, as suggested by Form 1 and the first differences. Keep the same 92 daily blocks in the filing for each comparison. No shifted load touches midnight.

## Fixed schedules at full participation

Each value is the smallest reduction across five planning-area summer peaks or twelve wider grid peaks. The latter include six demand peaks and six peaks of demand less wind and solar. Hold all other loads and supplies fixed. Each customer group advances a single uninterrupted four-hour block. Results below are in MW at 100 MW total.

| Schedule | Planning area A | Planning area B | Form 1 alignment | Wider grid | Smallest across all |
|---|---:|---:|---:|---:|---:|
| 6–10 p.m. | 0 | 12 | 0 | 0 | 0 |
| 5–9 p.m. | 12 | 50 | 12 | 18 | 12 |
| 4–8 p.m. | 50 | 0 | 50 | 0 | 0 |
| 41 MW at 3–7, 59 MW at 5–9 | 53 | 59 | 53 | 59 | 53 |
| **44 MW at 3–7, 56 MW at 5–9** | **56** | **56** | **56** | **56** | **56** |

**Why 56 MW is the most possible under these rules.** On July 20, 2023, planning-area load under A at 4–5 p.m. was 3,603 MW, just 12 below the 3,615 MW summer maximum. At 8–9 p.m. the wider grid reached its summer maximum after wind and solar. To lower both maxima by R the two hours must get at least R − 12 and R MW of relief. No single four-hour block can provide more than one hour of total reduction across those intervals. Thus 2R ≤ Q + 12 with Q MW available. At Q = 100 the bound is 56. At Q = 50 it is 31. The full replay attains both, including the extra midday load. This assumes a common schedule across the two areas and counts the same customers once. The bound does not extend to independently flexible hourly response or future loads.

## A dispatch test that misses the wider grid

Try a different trigger from the [day-ahead screen](IDAHO_SHIFT.md). Use the utility’s own reported hour ending 08 as an early signal. Select weekdays from June 15 through August, excluding the observed July 4 holiday. When the signal reaches the previous summer’s 15th-highest eligible value, call both groups, at most four days per calendar week and 15 per summer. Apply the Form 1 alignment for customer hours. This uses historical measurements as if immediately available at 8 or 9 a.m. The customer would need to act by 10 a.m. The simulation has no access to current-year peak dates when choosing days.

| Summer | Trigger, MW | Called days | Planning peak relief | Wider demand relief | Wider relief after wind and solar |
|---|---:|---:|---:|---:|---:|
| 2022 | 2,280 | 10 | 56 | 56 | 0 |
| 2023 | 2,259 | 13 | 56 | 62 | 19 |
| 2024 | 2,251 | 15 | 67 | 72 | 28 |
| 2025 | 2,404 | 15 | 55 | 68 | 56 |

These are MW with 100 MW enrolled and full performance when called. The wider residual peak still receives no relief in 2022. The 2025 threshold also crosses the year of the clock discrepancy. A common customer load can look dependable on one system and fail on another. Require the utility's loss-of-load risk hours, actual notification times, renewable forecast errors and backup costs. The later group stops at 9 p.m. Include the original 6–10 p.m. group in a trial to check later risk. The tests use calendar weeks here and rolling weeks in the day-ahead screen, with different triggers, dates and loads. Compare them under the same contract rules before choosing one.

[Flex Peak reported 23.8 MW maximum actual reduction in 2025](https://docs.idahopower.com/pdfs/EnergyEfficiency/Reports/2025DSMWEB.pdf#page=135). Irrigation was already dispatched [on July 8](https://docs.idahopower.com/pdfs/EnergyEfficiency/Reports/2025DSMWEB.pdf#page=157), the utility's 2025 summer peak. Do not add existing reductions to the measured load as new capability. A demand change is not an emissions estimate. Quantify incremental fuel, imports, losses, reserves and rebound in the same dispatch model before assigning climate value.

## Reproduce

Run `python3 -B idaho_clock.py` with the [planning-area hours](idaho_planning.csv) and [balancing-area hours](idaho_summer.csv) here. See [schedule results](idaho_clock.csv) and [morning calls](idaho_calls.csv). To regenerate the planning extract add `--raw /path/to/714 --form1 /path/to/form1 --save /tmp/idaho` with DuckDB installed. Use the Form 1 file above and three [PUDL Form 714](https://docs.catalyst.coop/pudl/en/stable/data_sources/ferc714.html) tables named in [the loader](idaho_714_shift.py) with its pinned hashes. They cover [utility and peak](https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/stable/ferc714_xbrl/electric_utilities_that_compose_the_planning_area_03_1_duration.parquet), [hourly load](https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/stable/ferc714_xbrl/planning_area_hourly_demand_and_forecast_summer_and_winter_peak_demand_and_annual_net_energy_for_load_03_2_instant.parquet) and [time zones](https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/stable/ferc714_xbrl/planning_area_hourly_demand_and_forecast_summer_and_winter_peak_demand_and_annual_net_energy_for_load_03_2_duration.parquet).

AI analysis of public records, without independent expert review, commercial commitments or observed program benefits.
