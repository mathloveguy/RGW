# How much do Tampa Electric's winter forecasts move?

**The 13 MW margin for winter 2033–34 is much smaller than the normal movement of the forecast behind it.** Plans six or more years apart changed the firm winter peak for the same winter by a **median 136 MW** (31 to 207 MW, 39 pairs, all downward). Even plans one year apart changed it by a median 28 MW (3 to 93 MW, 72 pairs), and 44 of those 72 changes exceed 13 MW. For winter 2033–34 itself, the 2025 plan forecast 4,825 MW and the 2026 plan 4,892 MW, a rise of **67 MW** in one year. The 2026 plan's sensitivity for a 29°F peak day instead of 31°F adds **229 MW**.

So the [227 of 240 MW result](README.md) is correct arithmetic on one plan's point forecast with supply held fixed. It should not be used to say whether that winter will be short, or by how much. Forecast movement is not a probability of shortfall, and supply plans can change along with forecasts.

## What was read

Winter base-case Schedule 3.2 from nine annual plans, plus the firm winter peak from the corrected Schedule 7.2 of the 2020 plan. PDF pages: [2015](https://web.archive.org/web/20250820203624id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2015/Tampa%20Electric%20-%20Ten-Year%20Site%20Plan.pdf#page=34) p. 34, [2016](https://web.archive.org/web/20250722161236id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2016/Tampa%20Electric%20Company.pdf#page=58) p. 58, [2017](https://web.archive.org/web/20250220152602id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2017/Tampa%20Electric%20Company.pdf#page=63) p. 63, [2018](https://web.archive.org/web/20261117100105id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2018/Tampa%20Electric%20Company.pdf#page=53) p. 53, [2019](https://web.archive.org/web/20250722161236id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2019/Tampa%20Electric%20Company.pdf#page=53) p. 53, [2020](https://web.archive.org/web/20250310164848id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2020/TECO_FirstRevised.pdf#page=3) p. 3, [2023](https://web.archive.org/web/20230411004624id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2023/Tampa%20Electric%20Company.pdf#page=55) p. 55, [2024](https://web.archive.org/web/20240628175450id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2024/Tampa%20Electric%20Company%20-%20Revised.pdf#page=54) p. 54, [2025](https://web.archive.org/web/20250516132712id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2025/Tampa%20Electric%20Company.pdf#page=55) p. 55, [2026](https://web.archive.org/web/20260713071103id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=56) p. 56. The Florida PSC site reset our connections, so every file is an Internet Archive copy of the PSC file. [revisions.csv](revisions.csv) has all rows and snapshot addresses.

- **2025 was read from a page image.** PDF p. 55 has no text layer. It was rendered at 110 dpi and typed by hand. All 20 rows satisfy total less the five reductions equals net firm within 1 MW. The pages after it (high and low cases) were not transcribed.
- **2020** contributes firm peaks only. The 2019 plan's Schedules 7.2 and 3.2 give the same firm peak in all ten forecast years.
- **2021 and 2022 were not found.** Routes tried:

| Route | Result |
|---|---|
| PSC plan addresses `TenYearSitePlans/2021/` and `/2022/Tampa%20Electric%20Company.pdf` | Connection reset. A web search lists both addresses. |
| Internet Archive capture index for the 2021 and 2022 plan folders (both path spellings) | No Tampa Electric plan. Only a 2022 presentation. One 2021 query found the archive offline. |
| Internet Archive availability lookup for both addresses | 2021 timed out. 2022 had no snapshot. |
| Archived PSC docket filings around April 2021 and April 2022, samples opened | Other utilities, correspondence and orders. Tampa's 11 April 2022 filing ([02353-2022](https://web.archive.org/web/2023id_/https://www.psc.state.fl.us/library/filings/2022/02353-2022/02353-2022.pdf)) is its storm protection plan. The index was often offline and the sample is not complete. |
| Tampa Electric's website | A guessed plan page returned 404. The home page showed no plan link. Archive index queries for the site failed. |

"Winter ending 2034" means the 2033/34 row. All nine Schedule 3.2 tables use that split-year label and the same column headings. Residential load management is blank in recent forecast rows and is entered as zero. Two definitions differ from a simple reading:

- Net firm demand is **retail** total less the five reductions. In 40 history and forecast rows, total less reductions exceeds net firm by the wholesale sales (up to 171 MW in history, 14–15 MW in forecasts for 2016–2018). All rows reconcile within 1 MW on the retail basis.
- Several plans note that net firm demand in some winters is not coincident with the system peak.

## Forecast revisions

Firm winter peak, MW. Columns are plan years. "Actual" is the history row of the newest plan that prints that winter.

| Winter ending | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2023 | 2024 | 2025 | 2026 | Actual |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2015 | 3,878 |  |  |  |  |  |  |  |  |  | 3,390 |
| 2016 | 3,926 | 3,940 |  |  |  |  |  |  |  |  | 3,171 |
| 2017 | 3,986 | 4,016 | 4,002 |  |  |  |  |  |  |  | 2,905 |
| 2018 | 4,041 | 4,078 | 4,060 | 4,096 |  |  |  |  |  |  | 3,883 |
| 2019 | 4,100 | 4,142 | 4,122 | 4,162 | 4,151 |  |  |  |  |  | 3,071 |
| 2020 | 4,160 | 4,205 | 4,183 | 4,223 | 4,215 | 4,225 |  |  |  |  | 3,336 |
| 2021 | 4,217 | 4,264 | 4,236 | 4,282 | 4,274 | 4,287 |  |  |  |  | 3,247 |
| 2022 | 4,265 | 4,323 | 4,294 | 4,344 | 4,336 | 4,346 |  |  |  |  | 3,473 |
| 2023 | 4,310 | 4,384 | 4,352 | 4,408 | 4,398 | 4,408 | 4,273 |  |  |  | 3,380 |
| 2024 | 4,355 | 4,448 | 4,411 | 4,470 | 4,460 | 4,468 | 4,324 | 4,292 |  |  | 3,213 |
| 2025 |  | 4,509 | 4,472 | 4,531 | 4,521 | 4,525 | 4,378 | 4,345 | 4,341 |  | 3,554 |
| 2026 |  |  | 4,532 | 4,594 | 4,582 | 4,578 | 4,426 | 4,404 | 4,396 | 4,446 |  |
| 2027 |  |  |  | 4,656 | 4,643 | 4,630 | 4,467 | 4,461 | 4,449 | 4,503 |  |
| 2028 |  |  |  |  | 4,703 | 4,684 | 4,506 | 4,517 | 4,505 | 4,565 |  |
| 2029 |  |  |  |  |  | 4,735 | 4,544 | 4,572 | 4,562 | 4,620 |  |
| 2030 |  |  |  |  |  |  | 4,580 | 4,626 | 4,619 | 4,677 |  |
| 2031 |  |  |  |  |  |  | 4,612 | 4,679 | 4,673 | 4,733 |  |
| 2032 |  |  |  |  |  |  | 4,643 | 4,729 | 4,726 | 4,789 |  |
| 2033 |  |  |  |  |  |  |  | 4,780 | 4,776 | 4,842 |  |
| 2034 |  |  |  |  |  |  |  |  | 4,825 | 4,892 |  |
| 2035 |  |  |  |  |  |  |  |  |  | 4,941 |  |

| Plans apart | Pairs | Median absolute change | Range | Over 13 MW |
|---|---:|---:|---:|---:|
| 1 year | 72 | 28 | 3–93 | 44 |
| 2–3 years | 83 | 42 | 0–191 | 70 |
| 4–5 years | 44 | 149.5 | 16–197 | 44 |
| 6 or more years | 39 | 136 | 31–207 | 39 |
| All | 238 | 52.5 | 0–207 | 197 |

The pairs share plans and target winters, so they are far from independent. Every pair six or more years apart compares a 2015–2020 plan with a 2023 or later plan, so it largely measures one downward reset between the 2020 and 2023 plans (two plans are missing in that gap). The direction can turn: the 2025 plan was close to the 2024 plan, and the 2026 plan then raised each winter from 2026 through 2034 by 50–67 MW.

Taking one pair per winter, from the earliest plan at least six years ahead to the latest plan, the median absolute change is 91.5 MW (37 to 168 MW, 14 winters, in both directions).

## Forecast against later actuals

Forecast minus actual firm peak, MW. Lead is winter ending minus plan year, so the 2026 plan's winter 2034 is lead 8.

| Lead, years | Pairs | Median | Range | Median, % of actual |
|---|---:|---:|---:|---:|
| 0 | 9 | 889 | 213 to 1,097 | 26 |
| 1 | 8 | 960 | 177 to 1,111 | 29 |
| 2 | 7 | 887 | 195 to 1,081 | 27 |
| 3 | 6 | 946 | 158 to 1,071 | 28 |
| 4 | 6 | 1,004 | 869 to 1,255 | 30 |
| 5 | 6 | 994 | 821 to 1,247 | 29 |
| 6 | 5 | 970 | 850 to 1,257 | 29 |
| 7 | 4 | 991 | 792 to 1,198 | 29 |
| 8 | 3 | 930 | 918 to 1,235 | 28 |
| 9 | 2 | 1,049 | 955 to 1,142 | 31 |
| All | 56 | 970.5 | 158 to 1,257 | |

**These gaps are not a clean measure of forecasting skill.** In all 56 comparisons the actual is below the forecast, at short leads as much as long ones. Actual firm peaks for winters 2015–2025 ran from 2,905 to 3,883 MW. Winter peaks depend on how cold the peak day is. The forecast uses temperature profiles from twenty years of history ([2026 plan, PDF p. 31](https://web.archive.org/web/20260713071103id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=31)), and its winter capacity schedule assumes 31°F at the peak ([p. 73](https://web.archive.org/web/20260713071103id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=73)). No weather-normalised actual peak was found in the plans.

## How much of the gap is weather?

**Only one of the 11 winters, 2017–18, reached the 31°F design temperature, and it has by far the smallest gap.** Tampa airport fell to 29°F on 18 January 2018. Actual firm peak was 3,883 MW, 158 to 213 MW under four earlier forecasts. In the other ten winters the median gap was 488 to 1,217 MW.

| Winter ending | Coldest day at airport, °F | Date | Actual firm, MW | Median forecast minus actual, MW | Plans | Peak month |
|---:|---:|---|---:|---:|---:|---|
| 2015 | 34 | 2015-02-20 | 3,390 | 488 | 1 | February |
| 2016 | 37 | 2016-01-24 | 3,171 | 762 | 2 | November |
| 2017 | 34 | 2017-01-08 | 2,905 | 1,097 | 3 | January |
| 2018 | 29 | 2018-01-18 | 3,883 | 186 | 4 | January |
| 2019 | 40 | 2019-01-21 | 3,071 | 1,071 | 5 | November* |
| 2020 | 36 | 2020-01-22 | 3,336 | 874 | 6 | not identified |
| 2021 | 38 | 2020-12-26 | 3,247 | 1,022 | 6 | not identified |
| 2022 | 37 | 2022-01-30 | 3,473 | 856.5 | 6 | January |
| 2023 | 32 | 2022-12-24 | 3,380 | 1,004 | 7 | not identified |
| 2024 | 37 | 2024-01-21 | 3,213 | 1,216.5 | 8 | November |
| 2025 | 34 | 2025-01-25 | 3,554 | 936.5 | 8 | not identified |

- Rank correlation between the coldest temperature and the gap is +0.41 (n=11): colder winters had smaller gaps. Without 2017–18 it is +0.21 (n=10). Against the actual firm peak itself it is −0.55 (n=11). Eleven winters are too few to separate the weaker figures from chance, and load growth is mixed into the actual peak.
- Temperature does not explain everything. Winter 2022–23 reached 32°F on 24 December 2022, yet the median gap was 1,004 MW. That date was Christmas Eve. History rows also note that net firm demand that winter was not coincident with the system peak.
- In three winters (2015–16, 2018–19, 2023–24) the winter's peak month appears to be November, so the recorded peak was probably not set by cold.
- Sources: coldest daily minimum from 1 November to 31 March, station TPA, [Iowa Environmental Mesonet daily summary](https://mesonet.agron.iastate.edu/cgi-bin/request/daily.py?network=FL_ASOS&stations=TPA&year1=2014&month1=11&day1=1&year2=2025&month2=3&day2=31&var=min_temp_f&format=csv). Peak month is the Schedule 4 monthly actual within 10 MW of Schedule 3.2 total less conservation. An asterisk means the January–March months were not available. The plans searched give no day for the peak. They also do not say which station the 31°F refers to.
- This does not show that forecasts would be accurate on a design day. It is one winter.

The colder-day schedules show how much weather matters at design conditions:

| Plan | Winter ending | Firm at 31°F | Firm at 29°F | Difference |
|---|---:|---:|---:|---:|
| [2024](https://web.archive.org/web/20240628175450id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2024/Tampa%20Electric%20Company%20-%20Revised.pdf#page=71) | 2033 | 4,780 | 5,015 | 235 |
| [2026](https://web.archive.org/web/20260713071103id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=74) | 2033 | 4,842 | 5,069 | 227 |
| [2026](https://web.archive.org/web/20260713071103id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Tampa%20Electric%20Company.pdf#page=74) | 2034 | 4,892 | 5,121 | 229 |

## Credited load control and interruptible demand

Interruptible plus residential and commercial/industrial load management, MW. The last column is the history row.

| Winter ending | 2015 | 2016 | 2017 | 2018 | 2019 | 2023 | 2024 | 2025 | 2026 | History row |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2015 | 262 |  |  |  |  |  |  |  |  | 225 |
| 2016 | 261 | 213 |  |  |  |  |  |  |  | 264 |
| 2017 | 255 | 202 | 192 |  |  |  |  |  |  | 232 |
| 2018 | 252 | 201 | 190 | 189 |  |  |  |  |  | 162 |
| 2019 | 249 | 203 | 191 | 184 | 185 |  |  |  |  | 199 |
| 2020 | 245 | 200 | 192 | 185 | 166 |  |  |  |  | 238 |
| 2021 | 241 | 201 | 193 | 185 | 167 |  |  |  |  | 234 |
| 2022 | 246 | 203 | 180 | 175 | 158 |  |  |  |  | 262 |
| 2023 | 215 | 189 | 181 | 175 | 158 | 219 |  |  |  | 322 |
| 2024 | 220 | 188 | 181 | 177 | 157 | 219 | 221 |  |  | 228 |
| 2025 |  | 192 | 182 | 177 | 158 | 223 | 221 | 231 |  | 265 |
| 2026 |  |  | 182 | 160 | 157 | 227 | 221 | 231 | 243 |  |
| 2027 |  |  |  | 161 | 158 | 234 | 222 | 232 | 240 |  |
| 2028 |  |  |  |  | 159 | 238 | 222 | 232 | 238 |  |
| 2029 |  |  |  |  |  | 247 | 223 | 233 | 238 |  |
| 2030 |  |  |  |  |  | 256 | 224 | 233 | 239 |  |
| 2031 |  |  |  |  |  | 265 | 224 | 234 | 239 |  |
| 2032 |  |  |  |  |  | 274 | 225 | 234 | 239 |  |
| 2033 |  |  |  |  |  |  | 225 | 235 | 239 |  |
| 2034 |  |  |  |  |  |  |  | 235 | 240 |  |
| 2035 |  |  |  |  |  |  |  |  | 240 |  |

- Across 181 plan pairs for the same winter, the credited amount changed by a median 26 MW (0 to 88 MW). This also exceeds 13 MW.
- History rows show 162 to 322 MW over winters 2015–2025 (median 234, 11 winters). Forecast minus history has a median of −41.5 MW (−164 to +90 MW, 50 pairs).
- **The history rows are not evidence of delivered response.** The PSC's [2024 review, PDF p. 72](https://web.archive.org/web/20250214154730id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2024/Review.pdf#page=72), says Tampa Electric's "demand response has not been activated during seasonal peak demand" apart from summer 2013 and winters 2017–18 and 2018–19. Figures for other winters therefore cannot be measured reductions. For the two activated winters the rows show 162 and 199 MW. The plans do not say whether these are measured, estimated or enrolled amounts.

## PSC cross-check

The [2024 review, PDF pp. 34–35](https://web.archive.org/web/20250214154730id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans//2024/Review.pdf#page=34) (Tables 6 and 7) reports forecast accuracy for **retail energy sales, all reporting utilities together**. We found no Tampa Electric peak-demand accuracy table there, and the same search of the [2023 review](https://web.archive.org/web/20240420122117id_/https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2023/Review.pdf#page=34) found the same kind of passage. The 2024 review gives a five-year average error of −1.02% (absolute 1.59%) for 2019–2023, with negative meaning under-forecast. It attributes the large 2022–2023 errors to hot weather. This measures annual energy and cannot check the winter peak numbers above. The 2025 and 2026 reviews had no archived copy and were not checked.

## What the result can carry

- It can say that under the 2026 plan's base forecast and supply, winter 2033–34 sits close to the 20% criterion. That is expected where a utility plans supply to a 20% minimum.
- It can say that about 13 MW of demand growth, or of lost response, would take that planned winter below 20%.
- It cannot say that 13 MW is a resolved quantity eight years out. Typical revisions are about two to ten times larger, and a 2°F colder design day is about eighteen times larger.
- A useful statement is: "The 2026 plan has little room above its 20% criterion in winter 2033–34; later plans are likely to move the forecast by more than that room, in either direction."

## Limits

The 2021 and 2022 plans are missing, both inside the 2020–2023 reset. The 2025 rows were typed from an image and checked by row arithmetic, which would not catch two offsetting errors. The samples are small and overlapping. History rows may be restated between plans. They are utility-reported and were not checked against meter data. Available capacity revisions were not measured, so this is not a history of reserve margins. Nothing here establishes a reliability violation or its absence, an avoided plant, savings or an emissions change.

## Reproduce

Run `python3 revisions.py` here. It reads [revisions.csv](revisions.csv), checks the retail-basis reconciliation on every Schedule 3.2 row, prints the statistics and asserts the headline inputs. The colder-day values, airport minimums and Schedule 4 monthly peaks are written into [the script](revisions.py). Except for 2025, rows were parsed from `pdftotext -layout` output and all 1,450 parsed values were matched against a second `pdftotext -raw` extraction of the same pages. Both use the same text layer, so this checks parsing, not the PDF itself.

AI source and arithmetic check, 24 December 2026. On 25 December the empty 2026 row was compared with [federal hourly demand](WINTER_2026.md): the actual firm peak is probably near 4,060 MW, an estimate until Tampa Electric's 2027 plan reports it.
