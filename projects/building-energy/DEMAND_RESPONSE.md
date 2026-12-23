# Which utilities report zero demand response at peak?

**None of the nine previously flagged utilities has seven complete years of zeros.** Across their 70 state and balancing-authority records for 2019–25, EIA printed 35 zeros and 35 dots in the actual peak savings column. Our earlier sum converted every group with no numeric observation to zero. It also counted Duke Energy Carolinas' South Carolina zero for 2025 as the total despite a missing North Carolina value.

The nine reported 4,869 MW of potential savings in 2025. Their available cost entries sum to $394 million, including only incentives for ALLETE. Only three have complete numeric zeros for that year. Together those three account for **1,563 MW and $170 million**. The other six need clarification before interpreting their performance. Across all 70 utilities, Duke Energy Progress also reported zero in 2025 but had a positive value in a prior year.

| Utility | 2025 potential MW | 2025 actual at peak | Complete years with zero, 2019–25 | 2025 cost, $ million |
|---|---:|---|---:|---:|
| Florida Power & Light | 1,748 | Missing | 1 | 121 |
| Duke Energy Florida | 1,141 | 0 | 5 | 97 |
| Duke Energy Carolinas | 813 | Partial | 4 | 68 |
| Minnesota Power (ALLETE) | 279 | Missing | 2 | 11 in incentives |
| Tampa Electric | 235 | 0 | 4 | 34 |
| Ameren Missouri | 227 | Missing | 2 | 13 |
| Baltimore Gas & Electric | 187 | 0 | 5 | 39 |
| Wisconsin Power & Light | 134 | Missing | 1 | 9 |
| Mississippi Power | 104 | Missing | 6 | 2 |

The 2025 workbook has 13 missing row totals for incentives or other costs across nine of the 70 utilities. ALLETE is the only one of those nine in the table above. Its row 165 reports $11.28 million in incentives and a dot for other costs. The CSV sums reported components, counts missing totals and leaves cost per kW blank when either category is incomplete. The three complete peak zeros above have both cost categories reported.

The [EIA-861 instructions, Schedule 6](https://docs.catalyst.coop/pudl/en/latest/_downloads/c6f79a9ec9b5757107ea931d0cb4aaa1/eia861_instructions_2023-05-31.pdf#page=16) distinguish potential response if called from reduction achieved during the company's annual peak hour. A zero at that hour says little about calls at other times.

## Florida call records and planning credits

- **Duke Energy Florida** reported zero MW in the peak column. In [its answer to staff question 6, p. 3](https://www.floridapsc.com/pscfiles/library/filings/2026/02863-2026/02863-2026.pdf#page=3), it reported **53 events**, 3,135 interrupted participants and 2,733,191 aggregate minutes in the residential group discussed there. Question 7 reports no events for four curtailable-service participants. The response gives no event dates or measured MW. Do not extrapolate that group to all enrolled customers.
- **FPL** has dots in columns U through Y of [the 2025 workbook](https://www.eia.gov/electricity/data/eia861/zip/f8612025.zip), row 87. The only numeric peak total in seven years is zero in 2019. FPL separately [reported no On Call interruptions for excess load](https://www.floridapsc.com/pscfiles/library/filings/2026/02858-2026/02858-2026.pdf) in 2025. That statement covers a particular purpose and programs. It does not fill the survey cell.
- **Tampa Electric** reported zero MW at peak and 46,129 MWh over the year. [Its program report, printed p. 40](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/ARDemandSide/2025/Tampa%20Electric%20Company.pdf) gives 2.475 MW at the meter for Prime Time Plus. A dated call log and baseline would be needed to test performance.

The [60 seasonal peaks in the three 2026 plans](florida-capacity/) show why this matters. Holding supply, transfers and conservation fixed, 10 utility peaks fall below a 20% reserve margin at half the planned load response. Tampa Electric's winter ending 2034 needs about 227 of 240 MW. On its high forecast, even full response leaves the base supply plan 224.4 MW below the 20% target that winter.

## Fuel savings and capacity value

The earlier sensitivity calls each utility's entire 2025 potential in the 50 costliest hours at its own reported hourly marginal cost. It does not depend on the corrected actual peak column.

| Utility | Cost, 2025 | Fuel saved by 50 hours of use, 2025 | Range, 2021–2025 |
|---|---:|---:|---:|
| Florida Power & Light | $121 million | $5.2 million | $2.4–7.9 million |
| Duke Energy Florida | $97 million | $7.4 million | $4.1–11.0 million |
| Tampa Electric | $34 million | $0.7 million | $0.5–1.5 million |
| Duke Energy Carolinas | $68 million | $10.6 million | $2.6–25.0 million |

These are high estimates. They assume everyone responds and nobody uses the energy later. If customers shift the use to other hours of the same day, FPL saves $0.9 million. At FPL's 2025 peak hour, extra power cost only $21 per MWh, about the same as in a typical hour.

**Illustrative capacity comparison.** A new four-hour battery at [$1,820 per kW](../power-plans/battery_costs.csv) costs roughly $160–200 per kW a year, assuming a 9–11% annual charge. If FPL's 1,748 MW replaced batteries one for one, it would avoid about $290–350 million a year for $121 million.

The fuel estimates omit start-up costs, price feedback and actual program limits. Reported costs include administration and can include price-based programs. Neither the fuel screen nor an arithmetical capacity credit identifies a plant investment avoided by the program.

## Reproduce

The [70-utility table](demand_response.csv) selects utilities with entries in all seven years and at least 100 MW of potential savings in 2025. We checked **all 636 state and balancing-authority totals** against the [original EIA-861 workbooks](https://www.eia.gov/electricity/data/eia861/). Of 490 utility-years, 423 have all row totals, 62 have no numeric total and five have only some. Complete coverage refers to the rows EIA published. It cannot establish whether a utility should have filed more rows.

[The workbook extract](peak_rows.csv) retains dots and worksheet row numbers. The check reads the States sheet in each Demand_Response workbook, column Z in 2019 and Y thereafter. [The PUDL calculation](demand_response.py) sums numeric customer classes within each state and balancing authority, requiring at least one numeric value. It withholds the annual total if any row is missing. The maximum uses complete years only. Every row's value or missing status matched, within 0.000001 MW for numbers.

Run the first command offline with Python 3. For a rebuild, place the seven original ZIPs named f8612019.zip through f8612025.zip in one directory. Get the [PUDL parquet](https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/nightly/core_eia861__yearly_demand_response.parquet) for the last two checks (pandas and PyArrow). Its SHA-256 on 23 December was `c6f68a5dae89e9dbbf00dc1c3429162952d132bda8675c5ed97464310dffc412`.

~~~sh
python3 peak_rows.py
python3 peak_rows.py --extract "$EIA_DIR" | cmp - peak_rows.csv
python3 peak_rows.py --pudl "$PARQUET"
python3 demand_response.py rebuilt.csv --input "$PARQUET"
cmp demand_response.csv rebuilt.csv
~~~

[The fuel script](demand_response_value.py) takes FERC Form 714 hourly data. AI checks only, 23 December 2026. Nothing was submitted. Next seek measured winter delivery at Tampa Electric, Duke's dated event MW, and the meaning of FPL's missing totals. Compare resource plans with and without the same commitments and reliability criteria.
