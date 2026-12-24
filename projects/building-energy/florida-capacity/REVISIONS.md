# How much do Tampa Electric's winter forecasts move?

**The 13 MW margin for winter 2033–34 is much smaller than the normal movement of the forecast behind it.** Plans six or more years apart changed the firm winter peak for the same winter by a **median 127 MW** (31 to 195 MW, 29 pairs, all downward). Even plans one year apart changed it by a median 28 MW (4 to 93 MW, 54 pairs), and 35 of those 54 changes exceed 13 MW. The 2026 plan's own sensitivity for a 29°F peak day instead of 31°F adds **229 MW** in winter 2033–34.

So the [227 of 240 MW result](README.md) is correct arithmetic on one plan's point forecast with supply held fixed. It should not be used to say whether that winter will be short, or by how much. The winter 2033–34 forecast has appeared in only one of the plans read here, so it has not yet been revised at all. Forecast movement is not a probability of shortfall, and supply plans can change along with forecasts.

## What was read

Winter base-case Schedule 3.2 from eight annual plans, plus the firm winter peak from the corrected Schedule 7.2 of the 2020 plan. PDF pages: [2015](https://web.archive.org/web/20250820203624id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2015/Tampa%20Electric%20-%20Ten-Year%20Site%20Plan.pdf#page=34) p. 34, [2016](https://web.archive.org/web/20250722161236id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2016/Tampa%20Electric%20Company.pdf#page=58) p. 58, [2017](https://web.archive.org/web/20250220152602id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2017/Tampa%20Electric%20Company.pdf#page=63) p. 63, [2018](https://web.archive.org/web/20261117100105id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2018/Tampa%20Electric%20Company.pdf#page=53) p. 53, [2019](https://web.archive.org/web/20250722161236id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2019/Tampa%20Electric%20Company.pdf#page=53) p. 53, [2020](https://web.archive.org/web/20250310164848id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2020/TECO_FirstRevised.pdf#page=3) p. 3, [2023](https://web.archive.org/web/20230411004624id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2023/Tampa%20Electric%20Company.pdf#page=55) p. 55, [2024](https://web.archive.org/web/20240628175450id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2024/Tampa%20Electric%20Company%20-%20Revised.pdf#page=54) p. 54, [2026](https://web.archive.org/web/20260713071103id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=56) p. 56. The Florida PSC site reset our connections, so every file is an Internet Archive copy of the PSC file. [revisions.csv](revisions.csv) has all rows and snapshot addresses.

- **Not read: 2021 and 2022.** No archived copy of the plan was found.
- **Not transcribed: 2025.** The plan's Schedule 3.2 (PDF pp. 55–57, printed pp. 44–46) gives no text to `pdftotext`. It was not read by eye.
- **2020** contributes firm peaks only. The 2019 plan's Schedules 7.2 and 3.2 give the same firm peak in all ten forecast years.

"Winter ending 2034" means the 2033/34 row. All eight Schedule 3.2 tables use that split-year label and the same column headings. Residential load management is blank in recent forecast rows and is entered as zero. Two definitions differ from a simple reading:

- Net firm demand is **retail** total less the five reductions. In 40 history and forecast rows, total less reductions exceeds net firm by the wholesale sales (up to 171 MW in history, 14–15 MW in forecasts for 2016–2018). All rows reconcile within 1 MW on the retail basis.
- Several plans note that net firm demand in some winters is not coincident with the system peak.

## Forecast revisions

Firm winter peak, MW. Columns are plan years. "Actual" is the history row of the newest plan that prints that winter.

| Winter ending | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2023 | 2024 | 2026 | Actual |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2015 | 3,878 |  |  |  |  |  |  |  |  | 3,390 |
| 2016 | 3,926 | 3,940 |  |  |  |  |  |  |  | 3,171 |
| 2017 | 3,986 | 4,016 | 4,002 |  |  |  |  |  |  | 2,905 |
| 2018 | 4,041 | 4,078 | 4,060 | 4,096 |  |  |  |  |  | 3,883 |
| 2019 | 4,100 | 4,142 | 4,122 | 4,162 | 4,151 |  |  |  |  | 3,071 |
| 2020 | 4,160 | 4,205 | 4,183 | 4,223 | 4,215 | 4,225 |  |  |  | 3,336 |
| 2021 | 4,217 | 4,264 | 4,236 | 4,282 | 4,274 | 4,287 |  |  |  | 3,247 |
| 2022 | 4,265 | 4,323 | 4,294 | 4,344 | 4,336 | 4,346 |  |  |  | 3,473 |
| 2023 | 4,310 | 4,384 | 4,352 | 4,408 | 4,398 | 4,408 | 4,273 |  |  | 3,380 |
| 2024 | 4,355 | 4,448 | 4,411 | 4,470 | 4,460 | 4,468 | 4,324 | 4,292 |  | 3,213 |
| 2025 |  | 4,509 | 4,472 | 4,531 | 4,521 | 4,525 | 4,378 | 4,345 |  | 3,554 |
| 2026 |  |  | 4,532 | 4,594 | 4,582 | 4,578 | 4,426 | 4,404 | 4,446 |  |
| 2027 |  |  |  | 4,656 | 4,643 | 4,630 | 4,467 | 4,461 | 4,503 |  |
| 2028 |  |  |  |  | 4,703 | 4,684 | 4,506 | 4,517 | 4,565 |  |
| 2029 |  |  |  |  |  | 4,735 | 4,544 | 4,572 | 4,620 |  |
| 2030 |  |  |  |  |  |  | 4,580 | 4,626 | 4,677 |  |
| 2031 |  |  |  |  |  |  | 4,612 | 4,679 | 4,733 |  |
| 2032 |  |  |  |  |  |  | 4,643 | 4,729 | 4,789 |  |
| 2033 |  |  |  |  |  |  |  | 4,780 | 4,842 |  |
| 2034 |  |  |  |  |  |  |  |  | 4,892 |  |
| 2035 |  |  |  |  |  |  |  |  | 4,941 |  |

| Plans apart | Pairs | Median absolute change | Range | Over 13 MW |
|---|---:|---:|---:|---:|
| 1 year | 54 | 28 | 4–93 | 35 |
| 2–3 years | 75 | 42 | 0–191 | 63 |
| 4–5 years | 39 | 136 | 16–197 | 39 |
| 6 or more years | 29 | 127 | 31–195 | 29 |
| All | 197 | 50 | 0–197 | 166 |

The pairs share plans and target winters, so they are far from independent. Every pair six or more years apart compares a 2015–2020 plan with a 2023 or later plan, so it largely measures one downward reset between the 2020 and 2023 plans (two plans are missing in that gap). The direction can turn: the 2026 plan raised each winter from 2026 through 2033 by 42–62 MW against the 2024 plan. For winter 2033 the change was +62 MW.

Taking one pair per winter, from the earliest plan at least six years ahead to the latest plan, the median absolute change is 97 MW (37 to 164 MW, 13 winters, in both directions).

## Forecast against later actuals

Forecast minus actual firm peak, MW. Lead is winter ending minus plan year, so the 2026 plan's winter 2034 is lead 8.

| Lead, years | Pairs | Median | Range | Median, % of actual |
|---|---:|---:|---:|---:|
| 0 | 8 | 891 | 213 to 1,097 | 27 |
| 1 | 8 | 960 | 177 to 1,111 | 29 |
| 2 | 7 | 887 | 195 to 1,081 | 27 |
| 3 | 6 | 946 | 158 to 1,071 | 28 |
| 4 | 6 | 1,004 | 869 to 1,255 | 30 |
| 5 | 6 | 994 | 821 to 1,247 | 29 |
| 6 | 5 | 970 | 850 to 1,257 | 29 |
| 7 | 4 | 991 | 792 to 1,198 | 29 |
| 8 | 3 | 930 | 918 to 1,235 | 28 |
| 9 | 2 | 1,049 | 955 to 1,142 | 31 |
| All | 55 | 971 | 158 to 1,257 | |

**These gaps are not a clean measure of forecasting skill.** In all 55 comparisons the actual is below the forecast, at short leads as much as long ones. Actual firm peaks for winters 2015–2025 ran from 2,905 to 3,883 MW. Winter peaks depend on how cold the peak day is. The forecast uses temperature profiles from twenty years of history ([2026 plan, PDF p. 31](https://web.archive.org/web/20260713071103id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=31)), and its winter capacity schedule assumes 31°F at the peak ([p. 73](https://web.archive.org/web/20260713071103id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=73)). No weather-normalised actual peak was found in the plans, so weather cannot be separated from model error. Mild winters do not show that a design-cold winter would also come in low.

The colder-day schedules show how much weather matters at design conditions:

| Plan | Winter ending | Firm at 31°F | Firm at 29°F | Difference |
|---|---:|---:|---:|---:|
| [2024](https://web.archive.org/web/20240628175450id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2024/Tampa%20Electric%20Company%20-%20Revised.pdf#page=71) | 2033 | 4,780 | 5,015 | 235 |
| [2026](https://web.archive.org/web/20260713071103id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=74) | 2033 | 4,842 | 5,069 | 227 |
| [2026](https://web.archive.org/web/20260713071103id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=74) | 2034 | 4,892 | 5,121 | 229 |

## Credited load control and interruptible demand

Interruptible plus residential and commercial/industrial load management, MW. The last column is the history row.

| Winter ending | 2015 | 2016 | 2017 | 2018 | 2019 | 2023 | 2024 | 2026 | History row |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2015 | 262 |  |  |  |  |  |  |  | 225 |
| 2016 | 261 | 213 |  |  |  |  |  |  | 264 |
| 2017 | 255 | 202 | 192 |  |  |  |  |  | 232 |
| 2018 | 252 | 201 | 190 | 189 |  |  |  |  | 162 |
| 2019 | 249 | 203 | 191 | 184 | 185 |  |  |  | 199 |
| 2020 | 245 | 200 | 192 | 185 | 166 |  |  |  | 238 |
| 2021 | 241 | 201 | 193 | 185 | 167 |  |  |  | 234 |
| 2022 | 246 | 203 | 180 | 175 | 158 |  |  |  | 262 |
| 2023 | 215 | 189 | 181 | 175 | 158 | 219 |  |  | 322 |
| 2024 | 220 | 188 | 181 | 177 | 157 | 219 | 221 |  | 228 |
| 2025 |  | 192 | 182 | 177 | 158 | 223 | 221 |  | 265 |
| 2026 |  |  | 182 | 160 | 157 | 227 | 221 | 243 |  |
| 2027 |  |  |  | 161 | 158 | 234 | 222 | 240 |  |
| 2028 |  |  |  |  | 159 | 238 | 222 | 238 |  |
| 2029 |  |  |  |  |  | 247 | 223 | 238 |  |
| 2030 |  |  |  |  |  | 256 | 224 | 239 |  |
| 2031 |  |  |  |  |  | 265 | 224 | 239 |  |
| 2032 |  |  |  |  |  | 274 | 225 | 239 |  |
| 2033 |  |  |  |  |  |  | 225 | 239 |  |
| 2034 |  |  |  |  |  |  |  | 240 |  |
| 2035 |  |  |  |  |  |  |  | 240 |  |

- Across 145 plan pairs for the same winter, the credited amount changed by a median 31 MW (0 to 88 MW). This also exceeds 13 MW.
- History rows show 162 to 322 MW over winters 2015–2025 (median 234, 11 winters). Forecast minus history has a median of −42 MW (−164 to +90 MW, 49 pairs).
- **The history rows are not evidence of delivered response.** The PSC's [2024 review, PDF p. 72](https://web.archive.org/web/20250214154730id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2024/Review.pdf#page=72), says Tampa Electric's "demand response has not been activated during seasonal peak demand" apart from summer 2013 and winters 2017–18 and 2018–19. Figures for other winters therefore cannot be measured reductions. For the two activated winters the rows show 162 and 199 MW. The plans do not say whether these are measured, estimated or enrolled amounts.

## PSC cross-check

The [2024 review, PDF pp. 34–35](https://web.archive.org/web/20250214154730id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2024/Review.pdf#page=34) (Tables 6 and 7) reports forecast accuracy for **retail energy sales, all reporting utilities together**. We found no Tampa Electric peak-demand accuracy table there, and the same search of the [2023 review](https://web.archive.org/web/20240420122117id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2023/Review.pdf#page=34) found the same kind of passage. The 2024 review gives a five-year average error of −1.02% (absolute 1.59%) for 2019–2023, with negative meaning under-forecast. It attributes the large 2022–2023 errors to hot weather. This measures annual energy and cannot check the winter peak numbers above. The 2025 and 2026 reviews had no archived copy and were not checked.

## What the result can carry

- It can say that under the 2026 plan's base forecast and supply, winter 2033–34 sits close to the 20% criterion. That is expected where a utility plans supply to a 20% minimum.
- It can say that about 13 MW of demand growth, or of lost response, would take that planned winter below 20%.
- It cannot say that 13 MW is a resolved quantity eight years out. Typical revisions are about two to ten times larger, and a 2°F colder design day is about eighteen times larger.
- A useful statement is: "The 2026 plan has little room above its 20% criterion in winter 2033–34; later plans are likely to move the forecast by more than that room, in either direction."

## Limits

Three plan years are missing, including the two around the 2020–2023 reset. The samples are small and overlapping. History rows may be restated between plans. They are utility-reported and were not checked against meter data. Available capacity revisions were not measured, so this is not a history of reserve margins. Nothing here establishes a reliability violation or its absence, an avoided plant, savings or an emissions change.

## Reproduce

Run `python3 revisions.py` here. It reads [revisions.csv](revisions.csv), checks the retail-basis reconciliation on every Schedule 3.2 row, prints the statistics and asserts the headline inputs. The colder-day values are written into [the script](revisions.py). Rows were parsed from `pdftotext -layout` output and all 1,450 values were matched against a second `pdftotext -raw` extraction of the same pages. Both use the same text layer, so this checks parsing, not the PDF itself.

AI source and arithmetic check, 24 December 2026.
