# Colorado capped Comanche 2 at about the level it already runs

22 December 2026. AI check of public data, without independent review.

**The new limit would cut the coal unit's yearly output by about 3%.** On 16 December 2026 Colorado regulators [let Comanche 2 run through 2027](https://coloradosun.com/2026/12/17/comanche-2-pueblo-data-center-demands-xcel-energy/), with output capped at 63% of capacity over the year. The unit ran at 65% in 2025 and 67% in 2024. If reliability is the reason to keep it open, a much lower cap would still cover the hardest days.

| | GWh per year | Share of 335 MW |
|---|---:|---:|
| Actual 2024 | 1,973 | 67% |
| Actual 2025 | 1,912 | 65% |
| **63% cap on 335 MW** | **1,849** | **63%** |
| Full output on 120 days | 965 | 33% |

**Check which capacity the cap uses.** News reports give 335 MW, the unit's usable output. Its nameplate is 396 MW. A 63% cap on 396 MW would allow 2,185 GWh, more than in any year since 2018.

**The unit does not follow need.** We ranked the days of 2025 by the peak demand left after wind and solar on Xcel's Colorado system. The top 120 days were 37% of the 326 days with complete data and held 39% of the unit's output. The top 30 were also 9% of days and 9% of output. Results for 2024 were nearly the same. Those days include winter: 13 of the top 60 in 2025 fell in January and February.

**What a lower cap could save.** The gap between the 63% cap and 120 days of full output is 884 GWh. At the unit's 2025 rate that is 0.97 million tonnes of CO₂ a year at the stack. Other plants would replace part of the energy. If gas plants emitting about 0.4 tonnes per MWh replaced all of it, the net cut would be about 0.6 million tonnes. Nobody has modeled this.

## Question for the commission and Xcel

At a November hearing, commissioners asked for the modeling behind the 63%. Company witnesses said it came from [negotiation and modeling, not a single filed analysis](https://citizenportal.ai/articles/11877079/Colorado/Executive/Governors-Office/Governors-Boards-and-Commissions/Public-Utilities-Commission/Company-says-Comanche-Unit-2-needed-beyond-summer-peak-commissioners-press-for-modeling-behind-63-cap).

> Comanche 2 ran at 65% of its 335 MW capacity in 2025, so a 63% cap changes little. Is the cap based on 335 or 396 MW? Would a cap near 33%, enough for 120 days at full output, meet the same reliability target in 2027? Will Xcel report each month which hours the unit was needed for reliability?

The case is Proceeding 26A-0235E. Parties can ask the commission to [reconsider a decision](https://colorado.public.law/statutes/crs_40-6-114) for a limited time. Check that deadline and whether the written decision is out. Any extension [into 2028](https://puc.colorado.gov/resource-adequacy) needs another approval, so 2027 operating data will matter. Xcel can also run the unit below the cap without a new order. Nothing has been sent.

## The other Colorado unit

Craig 1 was due to close in December 2025 and has been kept available by federal emergency orders since. From January to September 2026 it ran in only 602 of 6,552 hours (9%). Comanche 2 ran in 5,020 (77%). On 18 December the Department of Energy [renewed the order](https://www.energy.gov/ceser/federal-power-act-section-202c-craig-order-no-202-26-58) from 26 December 2026 to 24 March 2027. [Other units kept open](COAL_DATES.md).

## Limits

- The ranking uses hindsight. Operators do not know the hardest days in advance, coal units take many hours to start, and outages elsewhere can create need on mild days. Xcel says the unit also covers winter and the seasons between.
- Comanche 3, the larger unit next door, was out from August 2025 to the end of August 2026. That probably raised Comanche 2's use. With it back, Comanche 2 may run less than the cap anyway.
- Xcel expects to be 445 MW short at the 2027 peak. We did not test that forecast.
- The settlement's terms were read in news reports and search results, not in the settlement itself.
- For 2025, 39 days lack complete solar data and are left out of the ranking. Ranking all days by plain demand gives 32% for the top 120.

## Reproduce

[comanche.py](comanche.py) builds [the daily file](comanche_days.csv) from EPA hourly emissions and EIA hourly demand, then prints every figure above. Net output comes from EIA-923.

**Next:** read the settlement and written decision for the cap's basis. Then test the 120-day case hour by hour, with start-up limits and Comanche 3 out of service.
