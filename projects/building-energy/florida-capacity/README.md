# How much demand response does each Florida plan need?

**Tampa Electric's winter 2033–34 plan needs about 227 of 240 MW** of credited load control and interruptible demand to maintain its 20% firm reserve margin. At 90% delivery, demand rises by 24 MW to 4,916 MW. Available capacity is 5,886 MW, leaving 19.73%. At 95% delivery, demand rises by 12 MW to 4,904 MW, leaving 20.02%.

The most useful test is a winter event at Tampa Electric. Obtain measured performance, allowed hours, notice times and rebound for the two 120 MW blocks. At the displayed values a loss of more than 13 MW across both blocks would exhaust the margin above 20%. The result concerns a future plan with fixed supply. It does not establish a reliability violation, avoided plant, realized savings or emissions change.

## Three plans and 60 seasonal peaks

Use the utilities' 2026 base plans for summers 2026–35 and winters ending in those years. The [Florida PSC review](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Review.pdf) already shows both endpoints by utility. The extra question is how much of each credit can be lost between those endpoints.

| Utility and season | Below 20% with no response, out of 10 | Largest fraction needed | MW needed / credited | Peak |
|---|---:|---:|---:|---|
| Florida Power & Light, summer | 7 | 51.2% | 961.7 / 1,877 | 2026 |
| Florida Power & Light, winter | 0 | 0% | 0 in every year | — |
| Duke Energy Florida, summer | 5 | 43.2% | 378.8 / 877 | 2027 |
| Duke Energy Florida, winter | 7 | 54.05% | 596.2 / 1,103 | 2034–35 |
| Tampa Electric, summer | 7 | 41.4% | 105.7 / 255 | 2026 |
| Tampa Electric, winter | 9 | 94.6% | 227 / 240 | 2033–34 |

With **half** of each credit, 10 of 60 peaks fall below the benchmark. At **75%**, only Tampa Electric winters ending 2030 and 2034 do. At **90%**, only winter ending 2034 does. At **95%**, none do. A statewide margin cannot resolve these utility-level differences. The sites need not peak together and transfers are held fixed.

## What if demand grows faster?

Tampa Electric [plans supply against its base forecast](https://www.floridapsc.com/library/FILINGS/2026/01922-2026/01922-2026.pdf#page=45). Hold that supply fixed and substitute its [low and high firm peaks](tampa.csv) from [Schedules 3.1 and 3.2, PDF pp. 56–60](https://www.floridapsc.com/library/FILINGS/2026/01922-2026/01922-2026.pdf#page=56). These are alternative growth assumptions. No probability is assigned to them.

Even with **full** response, the high forecast puts six of 20 peaks below 20%. For summer 2034 the gap to 1.20 times firm demand is 31.8 MW of capacity. For winters ending in 2030, 2032, 2033, 2034 and 2035, it is respectively 76.4, 40.8, 133.2, 224.4 and 106.0 MW. No low or base peak falls below 20% at full response. Rounding available capacity and each firm peak by half a MW cannot change these classifications.

The largest gap is in winter 2033–34. The [high forecast](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=57) puts firm demand at 5,092 MW, 200 above base. Full delivery leaves 15.59% reserves. Restoring 20% takes either **187 MW more demand reduction** or **224.4 MW more available capacity**, or an equivalent mix. The low forecast gives 4,701 MW, leaving room for 204 MW of lost response. [Past plans show](REVISIONS.md) that the 13 MW room below the 4,905 MW firm limit is small against forecast movement: plans one year apart changed the same winter by a median 28 MW, and plans six or more years apart by a median 136 MW. Supply, purchases and load programs could all change before 2034.

## Calculation and checks

Let A be total available MW, F the firm peak after all demand reductions, H the sum of interruptible, residential load management and commercial/industrial load management MW. Other reductions including conservation remain unchanged. For fraction q delivered, demand is F + (1 − q)H. Require A divided by that demand to reach 1.20. The minimum response in MW is therefore

    max(0, F + H − A / 1.20).

For Tampa Electric in winter ending 2034, 4,892 + 240 − 5,886 / 1.20 = 227 MW. For FPL summer 2026, the 1,910 MW difference between 28,868 and 26,958 contains 33 MW of conservation. Add back just 978 + 899 MW of load control. With 33,448 MW available the reserve falls from 24.1% to 16.0%. FPL includes Lee County and Florida Keys Electric Cooperative loads in that calculation. In Duke's summer 2026 case, add back 415 + 361 + 107 MW to 8,733 MW. At 11,755 MW available the margin remains 22.2%.

Run `python3 reserve.py` here. The [calculation](reserve.py) checks [the transcribed rows](plans.csv) with rational arithmetic. The largest differences against the PSC's [Figure 23](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Review.pdf#page=68), [Figure 26](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Review.pdf#page=75) and [Figure 29](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Review.pdf#page=82) are 0.057 percentage points without response and 0.061 with it, rounded up. This checks our reading of shared forecasts. It is not independent field validation.

Allow each displayed A, F and each of three load-control components to vary independently by ±0.5 MW. The zero-response count becomes **35–36**. Duke winter ending 2032 is exactly on the boundary at 12,216 MW divided by 10,180 MW. Duke summer 2030 appears as 20.0% in the review but 12,079 / 10,070 − 1 gives 19.95%. Even favorable display rounding leaves it below 20%. The counts at 50%, 75%, 90%, 95% and full response are unchanged. These intervals cover numerical display precision only.

## Source boundaries

In the CSV, suffixes s3 and s7 identify the demand and capacity schedules. Use S7 available capacity and firm peak, S3 load components. Scheduled maintenance is zero at these peaks. S7 does not separately list gross load and demand reductions for Duke. The PSC columns are percentages. The three plans use a 20% firm benchmark and also consider other criteria. This screen cannot test hourly loss-of-load risk, resource duration, transmission or the net peak after solar output declines.

- **FPL.** [Schedules 3.1–3.2](https://www.fpl.com/content/dam/fplgp/us/en/about/pdf/ten-year-site-plan.pdf#page=80), [7.1–7.2](https://www.fpl.com/content/dam/fplgp/us/en/about/pdf/ten-year-site-plan.pdf#page=224) and [the separate copy of the demand schedules](https://www.floridapsc.com/pscfiles/library/filings/2026/06241-2026/06241-2026.pdf#page=2). Winter 2035 has **28,499 / 26,884 MW** total / firm on Schedule 3.2 versus **28,544 / 26,928 MW** on 7.2. The 45 / 44 MW difference exceeds rounding. Either pair clears 20% without response. Confirm the forecast vintage before using that year. The winter schedule's January note determines the year despite its August heading.
- **Duke.** [Revised plan](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/DEF-revised.pdf#page=36), Schedules 3.1.1 and 3.2.1, [7.1 and 7.2](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/DEF-revised.pdf#page=78) and [criteria](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/DEF-revised.pdf#page=120). Commercial load management includes standby generation. S3 other reductions include conservation and the separately printed other column.
- **Tampa Electric.** [Base demand](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=53), Schedules 3.1–3.2, [reserves](https://www.floridapsc.com/library/FILINGS/2026/01922-2026/01922-2026.pdf#page=74), Schedules 7.1–7.2, and [criterion](https://www.floridapsc.com/library/FILINGS/2026/01922-2026/01922-2026.pdf#page=40). S7 already removes conservation from starting demand. In summer 2026, 5,037 − 393 = 4,644 MW agrees with August in Schedule 4 despite the winter label over column 7 in Schedule 7.1. Subtracting 255 MW yields 4,389 MW.

AI source and arithmetic check, 23 December 2026. [Annual survey and actual events](../DEMAND_RESPONSE.md) answer separate questions. The [February 2026 cold spell](WINTER_2026.md) gave Tampa Electric its highest winter hour since at least 2015–16 but cannot test the forecast.

[What load control delivered](DELIVERY.md): in its answers to the regulator, FPL reports two winter events in 2024 (at most 130 MW) and two in 2025 (at most 60 MW), with about 450,000 customers activated each time and the basis of the MW unstated, against 1,452 MW credited for winter 2025/26. It reports no load control at any monthly peak in 2020–2025. Duke reports no winter events in 2023–2025. Tampa Electric's activation tables were not obtained. None of these figures is stated to be metered, and a small event does not show what a full call would deliver.
