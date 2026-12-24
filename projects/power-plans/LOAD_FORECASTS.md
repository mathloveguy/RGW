# Do fast-growth power forecasts come true?

22 December 2026. AI check of public filings, without independent review. Nothing has been sent to any utility or regulator.

**Rarely, so far. When a US utility forecast energy growth of 16% or more over four years, the typical result was 10%.** Only 5 of 51 such forecasts came true. Plans built on fast growth should also be tested at half the forecast.

**But forecasts overall have been accurate lately.** Filings for 2023 predicted that energy use would grow 6.5% by 2025. It grew 5.8%. Growth is real. The doubt is about utilities that expect a sudden jump.

| Four-year energy growth forecast | Finished forecasts, 2006–2020 | Typical forecast | Typical result | Came true |
|---|---:|---:|---:|---:|
| Under 4% | 456 | 1.6% | −0.7% | 37% |
| 4–8% | 336 | 5.9% | 2.2% | 26% |
| 8–16% | 199 | 10.1% | 4.0% | 25% |
| **16% or more** | **51** | **23.2%** | **10.0%** | **10%** |

Many early misses came from the 2008 recession. Since 2010 the fast group did better, but still fell short: 24% forecast and 15% achieved, with 2 of 23 coming true. Summer peak demand shows the same pattern.

## Today's forecasts are larger than any that has been tested

In the 2025 filings, 23 of 70 areas forecast 16% or more. That is the most since filings in this dataset began in 2006.

| Utility | Forecast energy growth, 2026–2030 | Its past four-year forecasts, average | What happened, average |
|---|---:|---:|---:|
| Georgia Power | **+62%** | +6.4% | +0.5% |
| Arizona Public Service | **+49%** | +6.0% | −0.6% |
| Idaho Power | **+46%** | +6.5% | +0.4% |
| Salt River Project (Arizona) | **+45%** | +9.4% | +3.3% |
| Nevada Power | **+30%** | +6.0% | +0.7% |
| Duke Energy Carolinas | **+25%** | +4.8% | +2.0% |
| Tennessee Valley Authority | **+11%** | +2.8% | +0.4% |

Among areas with peaks above 2 GW, the largest forecast we could check with a stable service area was 25%, from Nebraska Public Power District in 2006. Demand grew 4%.

**The closest precedent is Grant County, Washington**, a small utility that hosts many data centers. Its four-year forecasts averaged 23% and demand grew 16%. The growth came, but later than expected.

## The jump keeps moving later

Three utilities lowered their 2026 figure in each of their last two filings, while their 2030 figure ended higher.

| Forecast, TWh | 2026: filed for 2023 → 2024 → 2025 | 2030: filed for 2023 → 2024 → 2025 |
|---|---|---|
| Georgia Power | 107.1 → 102.6 → 97.7 | 143.7 → 159.4 → 158.8 |
| Arizona Public Service | 37.8 → 37.6 → 36.5 | 47.6 → 47.9 → 54.3 |
| Idaho Power | 17.6 → 17.2 → 17.0 | 21.9 → 23.2 → 24.9 |

## How to use this

Ask each utility to:

1. Show the plan at half the forecast growth, and list which plants it would no longer need by 2030.
2. Separate signed contracts from expected customers, with the start date and size of each.
3. Tie each new gas plant to a decision date and to load that is already under contract.
4. Compare its last ten forecasts with what happened.

**Sentence for a comment:** "In filings with FERC since 2006, only 5 of 51 four-year forecasts of 16% or more energy growth came true, and the typical result was less than half the forecast. Please show which resources in this plan would still be needed at half the forecast growth."

Two chances to ask are close. Comments on [Arizona Public Service's plan](APS_2026_IRP.md) are due on 10 February 2027, and [Idaho Power](IDAHO_FEEDBACK.md) holds an analysis meeting on 11 February. In the Arizona plan's own low-growth case, new gas falls by 55% and all new combined-cycle plants drop out.

## Limits

- **Past misses do not prove today's forecasts wrong.** Many current ones rest on data center contracts, which earlier ones mostly did not. Arizona Public Service may be such a case. A [secondary account](https://pacificsoftwareventures.com/newsroom/aps-arizona-data-center-power-commitment-commercial-real-estate) of its rate case says that customers without commitments are left out of its base forecast. We did not check the docket. Ask the company to confirm it and list the commitments.
- The 51 forecasts came from 21 areas and overlap in time, so they are not independent. Counting each area once, 3 of 21 met their average forecast.
- Growth runs from the first forecast year to four years later, and is compared with actual demand in the same years. Single years include weather.
- We excluded forecasts whose first year was more than about 20% away from current demand, because the forecast and the meter seemed to cover different areas. We also dropped 13 results with changes of 60% or more. Every excluded fast-growth forecast that has a result also fell short.
- Regional grids and their member utilities both file, so areas overlap and must not be added together. DTE and Ameren Missouri do not appear because their regional grid files for them.
- ERCOT forecasts 76% growth, but its 2025 filing repeats the numbers from its 2024 filing.
- [Grid Strategies](https://gridstrategiesllc.com/wp-content/uploads/Grid-Strategies-National-Load-Growth-Report-2025.pdf) already tracks the size of new forecasts from the same filings. We found no recent check of past accuracy by utility, but we searched only briefly.

## Reproduce

[load_forecasts.py](load_forecasts.py) reads PUDL's copy of FERC Form 714 and writes [load_forecasts.csv](load_forecasts.csv), with the record and latest forecast of 84 areas.

**One year in.** [January–November 2026 against the same months of 2025](LOAD_2026.md): the 13 fast-growth results that can be tested grew a median 3.3%, against 6.0% filed for 2026 when each filing is measured against metered 2025, or 3.0% when measured against the previous filing's figure for 2025, which nearly closes the gap. Four areas were far behind (ERCOT grew 4.9% against 14.3%), six were within 2 points and three were ahead of filings that started low. Weather is not controlled and one year settles nothing. Arizona Public Service's balancing area grew 8.0% and Idaho Power's 2.3%, both above the first-year figures in their filings, but both areas differ from the filings' boundaries by about 7% and are not counted.

**Next:** add the half-growth request to the Arizona and Idaho comments if the owner approves sending them, and repeat the 2026 comparison when December data and the next filings appear.
