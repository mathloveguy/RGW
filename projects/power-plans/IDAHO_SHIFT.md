# Can a different summer schedule cover both Idaho peaks?

**20 December 2026 · [Idaho Power decision](IDAHO_BRIDGER.md) · [Question for the planning team](IDAHO_FEEDBACK.md)**

A 100 MW daily shift from 6–10 p.m. to 10 a.m.–2 p.m. can miss the afternoon peak. Splitting participation between **3–7 p.m. and 5–9 p.m.** improved the smallest peak reduction from **0 to 59 MW** across six historical summers and two measures of demand. A simple forecast trigger missed critical days in two of three summers. Adding [utility-specific demand under both clock interpretations](IDAHO_CLOCK.md) changes the best 100 MW split to 44/56 MW and the minimum to 56 MW. Test the hours and notification rules before substituting customer response for a battery.

## First separate what Idaho Power modeled

In the [2025 plan, pp. 106 and 130](https://s26.q4cdn.com/720254477/files/doc_downloads/sustainability/2025-IRP-Final.pdf#page=120), the shift starts at 50 MW each summer in 2029, doubling in 2034. It includes more solar and less four-hour storage. Comparing [Appendix C, PDF pp. 51 and 71](https://docs.idahopower.com/pdfs/AboutUs/PlanningForFuture/2025IRP/2025%20IRP%20Appendix%20C.pdf#page=71) row by row, the only capacity differences are +50 MW solar and −50 MW storage in **2029 and 2033**. [Table 11.12](https://s26.q4cdn.com/720254477/files/doc_downloads/sustainability/2025-IRP-Final.pdf#page=153) agrees. The text puts the second step in **2034**. An end-of-year addition may explain the dates. Ask for the first operating hours. Both portfolios retain 450 MW of new gas through 2030, the 350 MW Bridger conversion and the same demand-response additions.

* The joint change lowers 2026–45 portfolio cost from $10,966m to $10,939m. It excludes the program cost and omits the change in regulation reserves. It lowers [reported portfolio CO₂](https://docs.idahopower.com/pdfs/AboutUs/PlanningForFuture/2025IRP/2025%20IRP%20Appendix%20C.pdf#page=96) from 47,835,438 to 46,449,556 metric tonnes. Even 2026–28 differs by 1,023 tonnes. The 1.386 Mt difference cannot be assigned to shifting load.
* At four hours daily in June–August, 50 MW shifts 18.4 GWh per summer. With 100 MW from 2034, the total is 533.6 GWh. Discounting year-end capacity at 6.62% from 2026 gives 656.28 MW-years. The entire **$27m** would cover **$41.14/kW-year** of shifted capacity, or **$111.80 per shifted MWh** in constant nominal payments. These are two descriptions of the same gross budget. Starting the second step in 2033 gives $39.35 and $106.92. Subtract administration, equipment, reserves, rebound and other changes before pricing incentives. The budget does not transfer to the schedules below.

## Test the hours separately

Take 13,248 hours of [EIA-930 balancing-area data](https://www.eia.gov/electricity/gridmonitor/knownissues/xls/IPCO.xlsx) for June–August 2021–26. For each summer separately, find the maximum of demand and the maximum of demand less reported wind and solar. Recompute both after adding Q MW to 10 a.m.–2 p.m. every day and removing the same energy in four-hour blocks. Keep the fleet and recorded generation profiles fixed. All clocks here use Mountain daylight time. EIA [reports IPCO in Pacific time](https://www.eia.gov/electricity/930-content/about.html). Convert from UTC hour ending to Boise hour beginning.

**The balancing area serves a different load from the utility planning area.** IPCO demand peaks at 4,121 MW on July 20, 2026, from 5 to 6 p.m. [Idaho Power’s operations review, slides 7–10](https://docs.idahopower.com/pdfs/AboutUs/PlanningForFuture/irp/2027/2027IRP_SummerOpsUpdate.pdf#page=8) identifies that hour, with its July daily peaks at or below its earlier 3,793 MW record line. Keep the magnitude and resource definitions separate. The second metric here subtracts only wind and solar. It cannot establish utility reliability or marginal emissions.

| Removal schedule at 100 MW | Smallest reduction across 12 peaks | Mean reduction in top 20 demand hours | Mean reduction in top 20 hours less wind and solar |
|---|---:|---:|---:|
| 6–10 p.m. | 0 MW | 35.10 MW | 73.05 MW |
| 4–8 p.m. | 0 MW | 73.60 MW | 31.77 MW |
| 5–9 p.m. | 18 MW | 60.28 MW | 60.87 MW |
| 41 MW at 3–7 and 59 MW at 5–9 | **59 MW** | **69.35 MW** | 48.62 MW |
| Rounded split of 40 and 60 MW | 58 MW | 69.31 MW | 49.01 MW |

Reselect the 20 highest hours after each shift and average each change over six summers. The split protects against either peak. The later block does better on the broader set of high residual-load hours. Which hours drive actual reliability and fossil dispatch is decisive.

### A bound from a single day

On July 20, 2023, demand at 4–5 p.m. was 3,914 MW, only 18 MW below the summer maximum of 3,932. At 8–9 p.m. demand less wind and solar was 3,792 − 139 − 57 = 3,596 MW, the summer maximum for that metric. If both maxima must fall by R, those hours need at least R − 18 and R MW of relief. No contiguous four-hour block covers both complete hourly intervals. Even with fractional starting times it can cover at most one hour in total across the two. With total participating power Q, **2R ≤ Q + 18**.

A daily split of 16 and 34 MW for Q = 50, or 41 and 59 MW for Q = 100, attains the bound across all six summers, including the midday increase. This is an in-sample optimum for this narrow objective with each group contributing one constant four-hour block. Relaxing those rules or changing the load and generation histories can change the bound.

## Can a program pick the right days?

With perfect information, call the split only on dates when at least one original hourly value exceeds the corresponding summer maximum minus the target R. Every such date is necessary. The [hourly replay](idaho_summer.py) checks sufficiency too. At 100 MW, the numbers of dates by summer are **3, 3, 3, 4, 3, 4**. At 50 MW they are **3, 2, 3, 4, 3, 2**. One was Sunday, July 16, 2023. Excluding weekends caps that year's relief for demand less wind and solar at 19 MW.

Try a rule using only older summers and the reported day-ahead forecast. From June 15 through August 31 call when forecast maximum demand from 3–9 p.m. reaches the 90th percentile of those daily forecast maxima over the preceding three full summers. Use at most four days per rolling week and 15 per season per group, allowing weekends for this test. Keep the same 41/59 MW split. The threshold is illustrative. The archive does not verify what was available when participants would have to move consumption to the morning.

| Summer | Trigger MW | Days called | Missed target date | Demand peak relief | Peak relief after wind and solar |
|---|---:|---:|---|---:|---:|
| 2024 | 3,832 | 11 | Jul 22 | 0 MW | 59 MW |
| 2025 | 3,850 | 5 | Jun 30 | 16 MW | 0 MW |
| 2026 | 3,850 | 9 | None | 95 MW | 84 MW |

On July 22, 2024 the forecast was 4,047 MW, but calls on July 16, 18, 19 and 20 exhausted the rolling limit. On June 30, 2025 it was only 3,724 MW. Request a forward test using actual risk hours, intraday renewable forecasts, advance notice and a reserve of uncalled days. Backtesting the split does not verify a customer program.

## What a trial must measure

[Existing cooling, commercial and irrigation assumptions](https://docs.idahopower.com/pdfs/AboutUs/PlanningForFuture/irp/2027/2027IRP_EEandDRstudy.pdf#page=6) limit events to four hours a day, 16 a week and 60 a season. Daily shifting would require 368 hours per summer. Two groups would need separate dispatch permissions over a six-hour span. [2025 A/C Cool Credit, Table 11](https://docs.idahopower.com/pdfs/EnergyEfficiency/Reports/2025DSMWEB.pdf#page=39) reports 11 MW in the July 29 evening event. [Irrigation Table 37](https://docs.idahopower.com/pdfs/EnergyEfficiency/Reports/2025DSMWEB.pdf#page=157) reaches at least 50 MW in all four 6–10 p.m. hours on just two of seven event days. Neither proves a matching midday increase.

Use voluntary, separately metered groups. [Schedule 5](https://docs.idahopower.com/pdfs/aboutus/ratesregulatory/tariffs/schedule-5.pdf#page=2) does not provide the same hourly signal every day. [Simultaneous participation](https://idahopower.com/accounts-service/understand-your-bill/pricing/idaho-pricing/time-use-plan/) can duplicate an existing resource. Compare time-of-use only, event only and dual customers with weather-matched controls. Verify both legs, evening and overnight rebound, participant burden, nonperformance and incremental reserve value. Rerun load alone, solar alone, battery removal alone and the joint change under identical system assumptions. Retain the battery until a matched service comparison supports a change.

**Reproduce.** Run `python3 -B idaho_summer.py` beside [the hourly extract](idaho_summer.csv), [case results](idaho_shift.csv) and [daily triggers](idaho_events.csv). Use `--book /path/to/IPCO.xlsx --save /tmp/idaho` to regenerate from the hashed EIA snapshot. For the published portfolio comparison use [idaho_bridger.py](idaho_bridger.py). AI checks of public data only. No actual participation, avoided generation or emissions reduction is established.
