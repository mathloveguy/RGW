# What did the February 2026 cold spell show?

**Tampa Electric's area peaked at 4,384 MW in the hour ending 8 a.m. on Monday 2 February 2026, its highest winter hour in federal data starting with winter 2015–16. On a like-for-like basis that is roughly 400 MW below the plan's forecast, but the hour was about 5°F warmer than the plan assumes. The event cannot confirm or refute the forecast.** It does not change the [227 of 240 MW result](README.md).

AI check, 25 December 2026, without independent review.

## Demand and temperature, winter 2025–26

| | Tampa Electric | Duke Energy Florida | Florida Power & Light |
|---|---:|---:|---:|
| Highest hour, federal data, MW | 4,384 | 13,012 (includes other utilities) | 26,647 |
| Hour ending | 2 Feb, 8 a.m. | 1 Feb, 9 a.m. | 2 Feb, 8 a.m. |
| Airport °F in that hour | 36 (Tampa) | 27 (Orlando) | 41 (Miami) |
| Lowest °F of the winter, 1 Feb | 29 | 24 | 35 |
| Plan forecast, firm, MW | [4,446](https://web.archive.org/web/20260713071103id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=56) | [9,022](https://web.archive.org/web/20261102075122id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/DEF-revised.pdf#page=39) | [22,007](https://web.archive.org/web/20261008174825id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Florida%20Power%20and%20Light%20Company.pdf#page=81) |
| Plan forecast before load control, MW | 4,690 | 10,157 | 23,460 |
| Our estimate of actual on that second basis, MW | about 4,290 | about 10,700–11,200 | about 26,300 |

**The two measures differ.** Federal demand is generation less net exports for a whole grid area. It includes customers who could be interrupted. "Firm" demand subtracts them, whether or not they were called. In ten earlier winters Tampa's federal peak exceeded its reported firm peak by 203 to 446 MW (median 320). In 2017–18 it was 4,260 against 3,883 MW; in 2024–25, 3,863 against 3,554 MW. That puts the missing 2025–26 firm value near 4,060 MW (3,940 to 4,180), against 4,446 forecast.

The last row removes the usual gap seen in earlier winters: Tampa 94 MW (median of ten), Duke 1,823 to 2,297 MW (six winters), FPL 349 MW (one winter only). Duke and FPL appear to have exceeded their forecasts. We did not check what temperatures those assume.

## Was load control used?

- **Duke** [thanked customers for conserving](https://finviz.com/news/296010/duke-energy-thank-you-florida-customers-for-conserving-energy-during-extreme-cold-on-monday-morning) on Monday morning, with no MW. The Department of Energy [let its plants exceed permit limits if needed](https://www.energy.gov/documents/doe-202c-order-no-202-26-10-duke-energy-florida) until noon on 3 February. Neither says load control was called.
- **Tampa Electric and FPL:** we found no record either way.

## What it means for the 240 MW question

- **Unadjusted, demand was below forecast.** Even if all 243 MW of Tampa's credited response had been called and delivered in that hour, demand without it would have been about 4,530 MW, still under 4,690.
- **Adjusted for temperature, the answer depends on the method.** The plan assumes [31°F at the time of peak](https://web.archive.org/web/20260713071103id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=73) and adds [229 MW for 29°F](https://web.archive.org/web/20260713071103id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=74), or 114.5 MW per degree. Moving Monday to 31°F gives about 4,630 MW from the day's low (34°F) or 4,860 MW from the peak hour (36°F). The forecast lies between them.
- **The coldest day points the other way.** On Sunday 1 February Tampa fell to 29°F, yet demand reached only 4,045 MW. It was a weekend and the first very cold day. The plan's model also [uses the previous day's temperature](https://web.archive.org/web/20260713071103id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=24).
- **The 229 MW sensitivity looks reasonable in size.** On 64 weekdays with lows of 45°F or less, winters 2015–16 to 2024–25, Tampa's morning peak rose about 112 MW per degree colder. Few of those days were near 31°F, so this does not test the 29–31°F range.

## Limits

- This is one event. Growth to 2033–34 is untested. The firm and like-for-like figures are our estimates.
- The plan does not name its weather station. We used Tampa airport.
- Duke's federal area includes other utilities. If their share was unusually high, Duke's estimate is too high.
- The peak hours are not flagged as imputed and neighbouring hours are smooth. FPL's earlier years contain implausible late-night spikes.

## Next

Replace the estimate when Tampa's 2027 plan reports the 2025–26 firm peak. Look there for the peak hour, its temperature and any load control called.

## Reproduce

Run [winter_2026.py](winter_2026.py); daily values are in [winter_2026.csv](winter_2026.csv). Inputs: EIA [2026](https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_BALANCE_2026_Jan_Jun.csv) and [2025](https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_BALANCE_2025_Jul_Dec.csv) half-year files, and the same names back to 2015_Jul_Dec; Iowa Environmental Mesonet [daily lows](https://mesonet.agron.iastate.edu/cgi-bin/request/daily.py?network=FL_ASOS&stations=TPA,MCO,MIA&year1=2015&month1=11&day1=1&year2=2026&month2=3&day2=31&var=min_temp_f&format=csv) and [hourly readings](https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=TPA&station=MCO&station=MIA&data=tmpf&year1=2026&month1=1&day1=30&year2=2026&month2=2&day2=5&tz=America%2FNew_York&format=onlycomma&latlon=no&missing=M&trace=T&direct=no&report_type=3).

A second AI session recomputed the three peak hours from the raw 2026 file on 25 December and got the same values, with none flagged as imputed. It did not repeat the temperature regression or the plan readings.
