# What did Florida's load control deliver?

**The records read here contain no measured MW delivered by load control at Florida Power & Light (FPL), Duke Energy Florida or Tampa Electric in any winter event.** The plans credit 243 to 1,452 MW of capability for winter 2025/26, and the only event-specific MW found is Duke's forecast, made before the 2 February 2026 cold, not a measurement.

This is an AI reading of public records, dated 24 December 2026. No independent expert has reviewed it. Potential, capability and reported savings are not metered delivery. A likely record of activations exists but we could not open it (see [What would settle it](#what-would-settle-it)).

## Credited in the 2026 plans

Interruptible plus residential plus commercial/industrial load management, in MW. Summer 2026 and winter 2026/27 are the nearest seasons still ahead when the plans were filed. Winter 2025/26 is the first forecast row.

| Utility | Summer 2026 | Winter 2025/26 | Winter 2026/27 | Source |
|---|---:|---:|---:|---|
| FPL | 1,877 | 1,452 | 1,437 | Schedules [3.1](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Florida%20Power%20and%20Light%20Company.pdf#page=79) and [3.2](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Florida%20Power%20and%20Light%20Company.pdf#page=81), PDF pp. 79 and 81 |
| Duke | 883 | 1,134 | 1,123 | Schedules [3.1.1](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/DEF-revised.pdf#page=36) and [3.2.1](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/DEF-revised.pdf#page=39), PDF pp. 36 and 39 |
| Tampa Electric | 255 | 243 | 240 | Schedules [3.1](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=53) and [3.2](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=56), PDF pp. 53 and 56 |

## Enrolled or potential

The EIA column is potential peak savings from the annual survey, total of all classes, for calendar 2025. The plan columns are the latest "history" rows. FPL and Duke say these are capability, not delivery.

| Utility (EIA ID) | EIA potential 2025, MW | Customers enrolled 2025 | Plan history, summer 2025 | Plan history, winter 2024/25 | EIA potential, 2015–2025 range |
|---|---:|---:|---:|---:|---|
| FPL (6452) | [1,748](https://www.eia.gov/electricity/data/eia861/zip/f8612025.zip), row 87 | 633,677 | [1,868](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Florida%20Power%20and%20Light%20Company.pdf#page=78) | [1,439](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Florida%20Power%20and%20Light%20Company.pdf#page=80) | 1,608–1,748; no value 2020–21 |
| Duke (6455) | [1,141](https://www.eia.gov/electricity/data/eia861/zip/f8612025.zip), row 88 | 380,438 | [867](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/DEF-revised.pdf#page=36) | [1,141](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/DEF-revised.pdf#page=39) | 819–1,372 |
| Tampa Electric (18454) | [235](https://www.eia.gov/electricity/data/eia861/zip/f8612025.zip), row 273 | 2,142 | [218](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=53) | [265](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=56) | 177–242 |

Rows are on sheet "Demand Response_States" of each year's workbook. Every year's file, row and value is in [delivery.csv](delivery.csv). Duke's 2025 EIA classes (639 residential, 90 commercial, 412 industrial) equal the three load-control columns of its winter 2024/25 plan row.

## Called or delivered

### Annual survey: reduction at the annual peak hour

"Actual peak demand savings" in EIA-861. A zero says nothing about calls at any other hour. All three annual peaks need not fall in winter.

| Utility | Years printed as 0 | Years with no value |
|---|---|---|
| FPL | 2015, 2016, 2019 | 2017–18, 2020–25 |
| Duke | 2015, 2018–20, 2022, 2024, 2025 | 2016–17, 2021, 2023 |
| Tampa Electric | 2015–17, 2019, 2022–23, 2025 | 2018, 2020–21, 2024 |

No year from 2015 to 2025 shows a value above zero for any of the three.

### Events

| Event | FPL | Duke | Tampa Electric |
|---|---|---|---|
| December 2022 | None found | Derived 0 MW at the month's recorded peak (below) | None found |
| January 2024 | None found | 91 MW unexplained residual (below) | None found |
| January 2025 | None found | Derived 0 MW at the month's recorded peak (below) | None found |
| 2 February 2026 | None found | Forecast only: prepared to cut more than about 960 MW; "secured approximately 1140 MW" ([DOE application](https://www.energy.gov/documents/duke-energy-florida-202c-application#page=2), p. 2) | None found |

"None found" means not found in what we read. It does not mean no call was made.

The Duke figures for February 2026 are from a request for emergency permit relief filed on 31 January. They come from a plan that includes residential demand response, large load curtailments and a 2.5% voltage reduction. The text does not split them or say what "secured" covers. Do not compare them directly with the 1,134 MW credit.

The [NERC 2026–27 winter assessment](https://www.nerc.com/globalassets/programs/rapa/ra/2026-2027_wra.pdf) lists [3,127 MW](https://www.nerc.com/globalassets/programs/rapa/ra/2026-2027_wra.pdf#page=55) of demand response "available" for the whole Florida Peninsula in winter 2025/26, and 3,135 MW for 2026/27. Its peak that winter was on 2 February at 8 a.m. ([p. 61](https://www.nerc.com/globalassets/programs/rapa/ra/2026-2027_wra.pdf#page=61)). It reports no amount used in Florida.

Two other statements were read earlier in [our demand response note](../DEMAND_RESPONSE.md) and could not be re-opened today. Duke reported [53 residential events](https://www.floridapsc.com/pscfiles/library/filings/2026/02863-2026/02863-2026.pdf#page=3) in 2025, without dates or measured MW. FPL reported [no On Call interruptions for excess load](https://www.floridapsc.com/pscfiles/library/filings/2026/02858-2026/02858-2026.pdf) in 2025. So calls do happen at Duke, and a zero at a peak hour does not show the programme is idle.

## A check on Duke's peaks

Duke says its historical total demand is the recorded peak **plus implemented load control**, plus conservation and self-service cogeneration ([note under Schedules 3](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/DEF-revised.pdf#page=40)). Schedule 4 of each plan gives the recorded net peak by month. So:

`load control = total − recorded peak − residential conservation − commercial conservation − cogeneration`

We take cogeneration as the summer "other reductions" value of the same year (132 MW in 2015, 80 MW from 2017). The winter column also holds voltage reduction capability.

| Season | Total | Recorded peak (month) | Conservation | Cogeneration | Residual, MW | Peak source |
|---|---:|---|---:|---:|---:|---|
| Summer 2015 | 10,107 | 9,218 (Aug) | 757 | 132 | 0 | [2016 plan, p. 23](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2016/Duke%20Energy%20Florida.pdf#page=23) |
| Summer 2017 | 10,220 | 9,293 (Jul) | 847 | 80 | 0 | [2018 plan, p. 37](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2018/Duke%20Energy%20Florida.pdf#page=37) |
| Summer 2020 | 10,765 | 9,647 (Jun) | 1,039 | 80 | −1 | [2021 plan, p. 38](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2021/Duke%20Energy%20Florida.pdf#page=38) |
| Summer 2022 | 11,012 | 9,977 (Jun) | 954 | 80 | 1 | [2023 plan, p. 42](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2023/Duke%20Energy%20Florida.pdf#page=42) |
| Summer 2023 | 11,357 | 10,268 (Aug) | 1,009 | 80 | 0 | [2024 plan, p. 43](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2024/Duke%20Energy%20Florida.pdf#page=43) |
| Summer 2024 | 10,539 | 9,468 (Jul) | 991 | 80 | 0 | [2025 plan, p. 44](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2025/Duke%20Energy%20Florida.pdf#page=44) |
| Summer 2025 | 10,865 | 9,770 (Jul) | 1,015 | 80 | 0 | [2026 plan, p. 45](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/DEF-revised.pdf#page=45) |
| Winter 2014/15 | 10,648 | 9,473 (Feb) | 1,052 | 132 | −9 | [2016 plan, p. 23](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2016/Duke%20Energy%20Florida.pdf#page=23) |
| Winter 2016/17 | 8,739 | 7,538 (Jan) | 1,121 | 80 | 0 | [2018 plan, p. 37](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2018/Duke%20Energy%20Florida.pdf#page=37) |
| Winter 2019/20 | 9,725 | 8,407 (Jan) | 1,238 | 80 | 0 | [2021 plan, p. 38](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2021/Duke%20Energy%20Florida.pdf#page=38) |
| Winter 2021/22 | 10,594 | 9,240 (Jan) | 1,274 | 80 | 0 | [2023 plan, p. 42](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2023/Duke%20Energy%20Florida.pdf#page=42) |
| Winter 2022/23 | 10,474 | 9,157 (Dec) | 1,237 | 80 | 0 | [2023 plan, p. 42](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2023/Duke%20Energy%20Florida.pdf#page=42) |
| Winter 2023/24 | 8,854 | 7,365 (Jan) | 1,318 | 80 | 91 | [2025 plan, p. 44](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2025/Duke%20Energy%20Florida.pdf#page=44) |
| Winter 2024/25 | 10,441 | 9,009 (Jan) | 1,352 | 80 | 0 | [2026 plan, p. 45](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/DEF-revised.pdf#page=45) |

Totals and conservation are from the [2026 plan, PDF p. 36](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/DEF-revised.pdf#page=36) (summer) and [p. 39](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/DEF-revised.pdf#page=39) (winter). The 2014/15 and summer 2015 rows are from the [2016 plan](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2016/Duke%20Energy%20Florida.pdf#page=21), pp. 20–21.

Read this with care.

- It is our inference from two schedules, not a reported figure.
- Twelve of 14 seasons close within 1 MW of zero. That suggests no load control was counted at those recorded peaks.
- We have no season with a known call to show that the method would detect one.
- January 2024 leaves 91 MW. It could be load control, voltage reduction or a data difference. Winter 2014/15 leaves −9 MW, and its cogeneration value is uncertain.
- It covers one hour. Calls at other hours or days are invisible.
- The plans give the month, not the day or hour. The December 2022 figure is the month's peak, which we have not matched to 24 December.
- December 2014, 2016, 2019 and 2021 are not in the plans we read. A higher peak in one of those months would change that row.

## Definitions differ

| Figure | What it is |
|---|---|
| 2026 plan credit | Forecast capability subtracted from load to get firm demand |
| FPL plan history | Stated as capability, on an annual (12-month) basis. Net firm demand is hypothetical, "as if" load control had been used ([note](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Florida%20Power%20and%20Light%20Company.pdf#page=80)) |
| Duke plan history, load columns | Cumulative capability at peak. Implemented load control is only inside the total column, not printed alone |
| Tampa Electric plan history | We found no statement whether these columns are capability or activation |
| EIA potential | What could be reduced if called |
| EIA actual | Reduction achieved at the utility's annual peak hour ([EIA instructions](https://docs.catalyst.coop/pudl/en/latest/_downloads/c6f79a9ec9b5757107ea931d0cb4aaa1/eia861_instructions_2023-05-31.pdf#page=16), not re-opened today) |
| Duke DOE application | Advance estimate for one event, including measures outside the plan columns |
| NERC | Demand response available at peak, Florida Peninsula total |

## Limits

- The Florida PSC server reset our requests for docket filings during this session. Site plans came from Internet Archive copies of the same PSC addresses.
- EIA 2013 and 2014 are old-format files and were not read.
- The EIA rows use FPL only. Gulf Power (ID 7801), merged into FPL in 2021–22, filed separately and is not added. Its 2015–18 rows print actual savings equal to potential, so they were not used as evidence of delivery. We did not check how FPL's plan history treats Gulf.
- We did not read annual conservation reports, tariffs or cost recovery filings.
- A search summary of PSC staff reviews says their historical demand figures reflect actual activation. That conflicts with the utility notes above. We could not open the reviews.

## What would settle it

For each call: date, start and end time, programme, customers called, and MW measured against a stated baseline, with rebound.

The most likely first source is the "DR Annual Activations" tab of the Excel files filed with the utilities' May 2026 answers to PSC staff's site plan data request. Search results point to it in [Duke's filing 02631-2026](https://www.floridapsc.com/library/FILINGS/2026/02631-2026/02631-2026.pdf) and [FPL's filing 02640-2026](https://www.psc.state.fl.us/library/FILINGS/2026/02640-2026/02640-2026.pdf). We have not seen the tab or confirmed what it holds, and we did not identify Tampa Electric's answer. Opening these in a web browser is the next step. It may give activation counts and MW but no baseline method.

## Reproduce

[delivery.csv](delivery.csv) holds the rows behind the tables. `python3 delivery.py` recomputes the Duke residuals. With the eleven EIA zip files (2015–2025) in one folder, `python delivery.py --eia FOLDER` (needs openpyxl) checks the 69 EIA cells. Older Duke plans were read from Internet Archive copies of the linked addresses.
