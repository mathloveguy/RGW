# PG&E's federal zero and the Memphis repair decline

24 December 2026. AI check of public documents, without independent review or external contact.

**Public documents do not settle why Pacific Gas & Electric (PG&E) reports zero. They do show that its federal field is not a count of all open leaks, and that PG&E has entered non-zero values in it before.** PG&E reported 12,233 for year-end 2010, 151 for 2013, 1 for 2021 and 2022, and 0 for 2023–25. The safety monitor shows 1,491 and 1,373 open Grade 2 distribution leaks at year-end 2023 and 2024, and 1,786 open Grade 2 records in 2025, where its table does not separate distribution from transmission.

**Southern California Gas (SoCalGas) reports more in the federal field than all companies' open Grade 1 and 2 leaks in the state tables.** The two California utilities therefore cannot be compared through this field.

**For Memphis, no public document found explains the fall in equipment repairs.** The leak survey contractor was the same before and during the fall. Yearly leaks eliminated or repaired fell from 6,028 in 2018 to 1,236 in 2025. The number scheduled for repair at year-end was 4,751 in 2025, against 2,421 in 2021. Both series are uneven: 2,588 were eliminated in 2017, and 6,652 were waiting at the end of 2019 and 1,200 at the end of 2022 (PHMSA archive v34).

## PG&E: open leaks by source

| Year-end | Federal scheduled | Monitor: open Grade 2 | Monitor: open Grade 3 | State joint report, all companies: Grade 2 / Grade 3 |
|---|---:|---:|---:|---:|
| 2021 | 1 | not obtained | not obtained | 3,296 / 19,862 |
| 2022 | 1 | not obtained | not obtained | 1,200 / 9,383 (without SoCalGas) |
| 2023 | 0 | 1,491 | 9,478 | 2,991 / 14,824 |
| 2024 | 0 | 1,373 | 9,733 | 3,489 / 14,457 |
| 2025 | 0 | 1,786 | 6,480 | not yet published |

Sources:

- Federal: `KNOWN_LEAKS` in the PHMSA archive v34 used by [match.py](match.py) (same SHA-256). PG&E's 2024 row is a supplemental filing dated 25 September 2025 and still shows 0.
- Monitor 2023–24: [Report 8, Fig. 33, PDF p. 97](https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/safety-policy-division/reports/ism-status-update-report-8.pdf#page=97), distribution above plus below ground. The figure was viewed and matches the README.
- Monitor 2025: [Report 9, Table 49 and footnote 116, PDF p. 157](https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/safety-policy-division/reports/ism-status-update-report-9_final.pdf#page=157). The table does not separate distribution from transmission. It also has 29 Grade 1 and 1,659 Grade 0 records.
- Joint reports, Table 14, distribution mains and services: [2021](https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/safety-policy-division/reports/2022-ngla-joint-report.pdf#page=40), [2022](https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/safety-policy-division/reports/2023-ngla-joint-report.pdf#page=45), [2023](https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/safety-policy-division/reports/2024-ngla-joint-report_122424.pdf#page=43), [2024](https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/safety-policy-division/reports/2025-ngla-joint-report_122225.pdf#page=42). They give no per-company open count. Later editions revise carry-over: 2023 Grade 2 "remaining" is 2,991, but 2,276 is carried into 2024.

All transcribed values are in [pge_open.csv](pge_open.csv).

### What PG&E's own documents say

- Grade 2 leaks carry a repair deadline and are tracked as a backlog. PG&E's 2023 rate case workpaper says it "has a rolling Grade 2 backlog" ([WP 10-87, PDF p. 96](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/A2106021/4584/454865293.pdf#page=96)). It gives a 15-month repair limit for distribution.
- The [2025](https://www.pge.com/assets/pge/docs/about/pge-systems/2025-gas-safety-plan.pdf#page=68) and [2026 Gas Safety Plans](https://www.pge.com/assets/pge/docs/about/pge-systems/2026-gas-safety-plan.pdf#page=77) say PG&E managed average days open in 2024 and 2025, not the year-end Grade 2 inventory (119 and 104 days). Neither page gives the inventory.
- PG&E's comment to the California Energy Commission says its year-end Grade 2+ and 2 backlog fell "almost 99% since 2010" ([PDF p. 6](https://efiling.energy.ca.gov/GetDocument.aspx?tn=215334&DocumentContentId=21475)). The federal series fell 99.0% from 2010 to 2014 (12,233 to 120). This suggests the field then followed that backlog. It is not proof, and 2015 does not fit (94 federal against 844 open Grade 2 in the state table below).
- A [state staff report, PDF p. 10](https://cpuc.ca.gov/-/media/cpuc-website/divisions/safety-policy-division/reports/arb-cpuc-joint-staff-report-on-analysis-of-may-15th-reports-final.pdf#page=10) quotes PG&E on a 32% cut in its Grade 3 backlog over three years. The federal value fell far faster, so it probably did not include Grade 3 by 2014.

### The four explanations

| Explanation | Assessment |
|---|---|
| Blank or zero fill | Not testable from the file: no 2017–25 row is blank. The field did hold 29, 165, 1 and 1 in other years, so PG&E has entered values before. A carried-forward or default 0 remains possible. |
| Graded leaks awaiting repair are not "scheduled" | Fits Grade 3, which has no fixed deadline. Hard to apply to Grade 2, which has one. |
| Genuine zero under a narrower scope | Possible, for example if only leaks past a due date or a backlog rule are counted. No document found states such a rule for 2019–25. |
| Not determinable from public documents | **This is the supported answer.** |

One document would settle it: PG&E's work instruction or database query used to fill Part C "known leaks scheduled for repair" for report 20260560.

## Within California

| Year-end | Federal: PG&E | SoCalGas | San Diego G&E | Southwest Gas | State tables, all companies, Grade 1 + 2 |
|---|---:|---:|---:|---:|---:|
| 2021 | 1 | 8,113 | 10 | 5 | 3,653 |
| 2023 | 0 | 4,633 | 22 | 4 | 3,193 |
| 2024 | 0 | 5,212 | 109 | 4 | 3,733 |

SoCalGas exceeds the statewide Grade 1 + 2 total in each year shown. Its federal count therefore includes something else, most likely Grade 3, if the two sources count the same leaks. PG&E's zero sits beside a different practice at its largest neighbor. Company open counts by grade for SoCalGas, San Diego Gas & Electric and Southwest Gas were not obtained. SoCalGas's site refused automated access. Southwest Gas's federal value covers its California reporting only.

## Memphis Light, Gas and Water

The fall is concentrated in one column of [memphis.csv](memphis.csv): equipment leaks on services. These Part C counts are leaks eliminated by repair, replacement or other action, not repairs alone ([PHMSA draft instructions, PDF p. 5](https://www.reginfo.gov/public/do/DownloadDocument?objectID=49952101#page=5)). They are not leaks waiting.

| Report year | Equipment on services | Of these, hazardous | Excavation on services |
|---|---:|---:|---:|
| 2017 | 1,711 | 726 | 135 |
| 2018 | 4,707 | 2,839 | 189 |
| 2019 | 3,781 | 1,828 | 171 |
| 2020 | 3,820 | 1,381 | 207 |
| 2021 | 2,888 | 1,292 | 261 |
| 2022 | 1,201 | 660 | 230 |
| 2023 | 470 | 263 | 207 |
| 2024 | 508 | 240 | 309 |
| 2025 | 436 | 189 | 363 |

The 2017 value is from the same archive and is not in memphis.csv. It shows that the series also jumped between 2017 and 2018.

### Timeline

| Date | What the document shows |
|---|---|
| January 2012 | Surveys & Analysis holds a [leak survey contract](https://www.mlgw.com/images/content/files/pdf/Minutes010512.pdf#page=3). Annual atmospheric corrosion inspections rise from 62,000 to 103,500 after a federal rule change. |
| August 2016 | [Heath Consultants renewal](https://www.mlgw.com/images/content/files/board_meeting/PreliminaryAgenda080316.pdf#page=2), $1,109,066 for October 2016–17, with added survey quantities. |
| October 2020 | New [Contract 12188](https://www.mlgw.com/images/content/files/board_meeting/PreliminaryAgenda-102120.pdf#page=3) awarded to Heath, $1,062,034. |
| May 2021 | MLGW [says](https://mlgw.com/news/news_may52021a) it has used Heath for more than 20 years and surveys the service from street to meter. |
| April 2022 | [First renewal](https://www.mlgw.com/images/content/files/board_meeting/PreliminaryAgenda04082022.pdf#page=4), $1.2 million, a 13% increase over the initial term. |
| April 2023 | [Second renewal](https://www.mlgw.com/images/content/files/board_meeting/SignedApprovedMinutes04122023.pdf#page=3), $1.2 million. |
| April 2025 | [Change No. 4 packet, PDF from p. 24](https://www.mlgw.com/images/content/files/board_meeting/BoardP041625.pdf#page=24): rates unchanged in 2023, up 8.4% in 2024 and 2.7% in 2025. Scope includes leak surveys and atmospheric corrosion inspections. |
| 2024 report year | MLGW's federal filing note says it revised excavation damage root-cause classification at a state auditor's request. It concerns damages, not equipment leaks. |

The funded amounts give no sign of a survey cut in 2021–23. The [April 2025 packet](https://www.mlgw.com/images/content/files/board_meeting/BoardP041625.pdf#page=24) attributes the 13% rise in 2022 to higher labor, energy and other costs, and 2023 was flat. Money approved is not miles or meters surveyed, and a renewal does not show what was done. No document found mentions a change in meter-set coding, survey interval, detection technology or work-order rules in 2021–23. Failure to find one does not show that none occurred.

## Limits

- PG&E's own annual leak abatement (SB 1371) filings and General Order 112-F annual report were not found. The joint reports aggregate them.
- PHMSA's site refused automated access, so the Part C wording quoted in the README was not re-opened. No PHMSA FAQ on "scheduled for repair" was found.
- State tables, monitor records and federal filings differ in date, scope and revision. Differences are not proof of a reporting error.
- Monitor records include items open on paper after repair. They are not a count of active releases.
- The Memphis search covered web-indexed board papers, news releases, two annual reports and budget documents, not the full board archive. No Tennessee inspection report was found.

## What would settle each question

- **PG&E:** the Part C work instruction or query named above, or PG&E's written statement of the rule, with the matching year-end inventory by grade.
- **SoCalGas comparison:** its year-end open leaks by grade from the SB 1371 filing.
- **Memphis:** survey units completed and leaks found, repaired and open by grade, source (equipment type) and discovery method for 2018–23, plus Tennessee Public Utility Commission inspection reports for 2021–23.

## Southern California Gas and San Diego Gas & Electric, 24 December 2026

**The PG&E pattern does not simply repeat: totals suggest that in 2016 the federal count for Southern California Gas (SoCalGas) included its Grade 3 leaks while PG&E's did not, SoCalGas's backlog appears to have shrunk since, and San Diego Gas & Electric (SDG&E) had very little Grade 3 backlog in 2015 and 2016.** This is an AI reading of public reports without independent review. Counts of leaks are not measured emissions.

| Year-end open | SoCalGas G2 / G3 | SoCalGas federal | SDG&E G2 / G3 | SDG&E federal | PG&E G2 / G3 | PG&E federal |
|---|---:|---:|---:|---:|---:|---:|
| 2015 | 434 / 8,277 | 10,666 | 20 / 1 | 74 | 844 / 5,964 | 94 |
| 2016 | 627 / 10,170 | 11,044 | 22 / 0 | 20 | 30 / 10,215 | 52 |
| 2023 | not found | 4,633 | not found | 22 | 1,491 / 9,478 | 0 |
| 2024 | not found | 5,212 | not found | 109 | 1,373 / 9,733 | 0 |
| 2025 | not found | 5,509 | not found | 37 | 1,786 / 6,480 | 0 |

Grade counts for 2015 and 2016 are from the [2016 joint report, Table 17, PDF p. 30](https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/safety-policy-division/reports/final-ry2016-gas-leak-abatement_01-02-18.pdf#page=30), checked against the page image. The 2015 values are its carry-over into 2016. These counts are distribution mains and services. PG&E's 2025 monitor values may include transmission. Grade 1 was zero at year-end 2016 for all three; SoCalGas carried 4 and PG&E 71 from 2015. Above-ground non-hazardous was zero at SoCalGas and SDG&E. PG&E's 2023–25 values are the monitor's, from a different source. Rows are in [ca_open.csv](ca_open.csv).

- In 2016 SoCalGas repaired 934 Grade 2 and 2,569 Grade 3 leaks. SDG&E repaired 98 and 4.
- SoCalGas's total open graded leaks (10,797) are within 3% of its federal value (11,044). PG&E's were 10,327 (including 82 above-ground non-hazardous) against 52. This is the clearest evidence of different federal counting. In 2015 the match is looser (8,715 against 10,666).
- It also corrects a reading above. PG&E's 2015 federal value (94) did not equal its carried Grade 2 count (844).

**Trend.** SoCalGas: probably shrinking from 2016–18 to 2023, then about flat. The evidence is indirect. Its federal series peaked at 14,151 in 2018 and was 4,633 to 5,509 in 2023–25. It [reported](https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/safety-policy-division/reports/2022-ngla-joint-report.pdf#page=27) no leak older than 24 months carried into 2022. It repaired 8,392 distribution leaks in 2019 and 10,503 in 2020 ([2020 data, PDF p. 27](https://webproda.cpuc.ca.gov/-/media/cpuc-website/divisions/safety-policy-division/reports/final-2021-ngla-joint-report_012122.pdf#page=27)). SDG&E: small, with no clear trend; its federal value moved between 6 and 109.

**Emissions.** The reports give grade-level emissions for all companies together, not per company. Per company they give modeled distribution pipeline leak emissions, which include estimates for unsurveyed areas:

| Thousand cubic feet | 2023 | 2024 | Page in [2024 data report](https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/safety-policy-division/reports/2025-ngla-joint-report_122225.pdf) |
|---|---:|---:|---|
| SoCalGas | 472,038 | 518,715 | PDF p. 29 (the text misprints the second year) |
| SDG&E | 14,691 | 20,230 | PDF p. 31 |

These are not open-backlog emissions, and methods were revised between editions. SoCalGas says its updates to 2023 data mean there is no accurate comparison between 2023 and 2024 ([same report, PDF p. 29](https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/safety-policy-division/reports/2025-ngla-joint-report_122225.pdf#page=29)).

**Days to repair, Grade 2 / Grade 3**, show different practice among utilities:

| Data year | SoCalGas | SDG&E | PG&E | Joint report, PDF page |
|---|---:|---:|---:|---|
| 2016 | 164 / 838 | 58 / 132 | 63 / 1,067 | 2016, p. 29 |
| 2018 | 187 / 972 | 4 / 8 | 165 / 981 | 2018, p. 40 |
| 2021 | 272 / 452 | 30 / 64 | 137 / 873 | 2021, p. 40 |
| 2024 | 185 / 286 | 24 / none | 170 / 759 | 2024, p. 43 |

### Counting rules that differ

- **Federal field.** SoCalGas's 2016 value appears to include Grade 3 and PG&E's does not (Table 17 above against PHMSA). This is inferred from totals. No company rule was found, and the later years cannot be matched directly.
- **Repair priority.** PG&E gives priority to high-emitting leaks, so more Grade 3 leaks carry over ([2023 data report, PDF p. 43](https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/safety-policy-division/reports/2024-ngla-joint-report_122424.pdf#page=43)). SoCalGas reported the 24-month limit above.
- **Discovery source.** Sempra's 2017 reclassification of survey finds as operations finds changed unsurveyed estimates and emissions, not the sum of known leaks ([2017 data report, PDF p. 40](https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/safety-policy-division/reports/2017-ngla-joint-report-12-21-18.pdf#page=40)).

### Not checked

- The utilities' own SB 1371 filings. SoCalGas's and SDG&E's sites refused automated access.
- Per-company open counts by grade after 2016. The joint reports' grade tables after 2016 pool the companies, and the 2022 table omits SoCalGas.
- Appendices to the joint reports, rate case workpapers and the 2019 SoCalGas data response.
- Memphis is not in these reports. Nothing here tests whether its counting rules differ.

## Independent check, 24 December 2026

A second AI session checked this note. This is an AI check, not expert review. Leak counts are not measured emissions.

**Compared.**

- All federal values for PG&E, SoCalGas, SDG&E and Southwest Gas, and the Memphis series, against the PHMSA archive (SHA-256 matches [match.py](match.py)).
- The 2016 joint report Table 17 (page image) and Table 16; the Grade and repair-time tables for 2018, 2021, 2022, 2023 and 2024; the emissions and repair-total passages.
- Monitor Report 8 Figure 33 (page image) and Report 9 Table 49; both gas safety plan pages; the rate case workpaper; the MLGW contract history. Four CPUC PDFs fetched again, and the 2020 data report, match the first session's copies byte for byte. Other documents were read from those copies.

**Corrected above.**

- The opening mixed distribution-only counts (2023–24) with an unsplit 2025 count.
- The Memphis opening set a fall from 2018 beside a rise from 2021. It omitted the low 2017 flow and the higher 2019 backlog.
- "Repairs" now says eliminated or repaired.
- PG&E's 2021 repair times (137 / 873) are in the source and were added.
- Two statements were stronger than the data: SDG&E's Grade 3 backlog (2015–16 only) and SoCalGas's federal field (inferred from totals).
- PG&E rows for 2015–16 were missing from [ca_open.csv](ca_open.csv) and were added.

**Federal form.** The line asks for leaks "scheduled for repair", not all open leaks. A [PHMSA draft of the instructions, revision xy-2014, PDF p. 6](https://www.reginfo.gov/public/do/DownloadDocument?objectID=49952101#page=6), says: "The “number of known system leaks at the end of the year scheduled for repair” is the total number pipeline system leaks being monitored and scheduled for repair at the end of the calendar year. Monitored leaks also include those leaks which have been temporarily repaired until a permanent repair can be performed. These leaks are non-hazardous unless reclassified following the operator’s operation and maintenance procedures." This agrees with the wording in the README. The 2024 instructions could not be opened (PHMSA refused access).

**Confirmed.** No numeric transcription error was found in the tables or CSV rows. California year labels are data years, not filing years. PHMSA years are report (calendar) years.

**Not checked.** The final 2024 federal instructions; a 2011 PHMSA interpretation of a PG&E question about this form, seen only in search results and possibly relevant; the utilities' own SB 1371 filings; a joint report for 2025 data (none found).

## The federal field's rule, 24 December 2026

**The federal instructions define the line, but no document found states how PG&E fills it today, and none explains a zero beside open Grade 2 leaks.** The definition names no grade and does not say what "scheduled" means. PG&E itself entered 25,700 on the year-end line for 2009, after PHMSA phone guidance that brought in above-ground non-hazardous leaks.

This is an AI reading of public documents without independent review. A counting rule, or the lack of one, is not evidence of under-reporting. Leak counts are not measured emissions.

**The wording.** In the instruction versions opened, from calendar year 2010 on, the instructions say the line is leaks "being monitored and scheduled for repair" at year-end. It includes temporary repairs awaiting a permanent one, and says these leaks are non-hazardous unless reclassified. The wording does not say whether a monitored leak with no repair date counts. A 2023 proposed revision would have split the line by grade and location (row below). The later versions opened keep the old wording. On a plain reading, an open Grade 2 leak with a repair deadline belongs. That is this note's reading, not an agency ruling.

| Document (body, date) | Page | What it says | Access |
|---|---|---|---|
| Instructions rev 12/05 (PHMSA; copy attached to the letter below) | letter PDF pp. 13–17 | No definition of the year-end line was found. | Opened (scan) |
| [Instructions rev 01/11, calendar year 2010](https://web.archive.org/web/20201019175905/https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/docs/subdoc/3086/gdannualinstructionsphmsa-f-71001-1cy-2010-through-2014.pdf) (PHMSA, 2011) | PDF p. 5 | The definition above. | Archive copy, 19 October 2020 |
| Same definition in OMB filing copies: [2014 draft](https://www.reginfo.gov/public/do/DownloadDocument?objectID=49952101), [2015 redline](https://www.reginfo.gov/public/do/DownloadDocument?objectID=57421901), [2017](https://www.reginfo.gov/public/do/DownloadDocument?objectID=71158201), [2018](https://www.reginfo.gov/public/do/DownloadDocument?objectID=80228201), [2020](https://www.reginfo.gov/public/do/DownloadDocument?objectID=101540101), [2021](https://www.reginfo.gov/public/do/DownloadDocument?objectID=108637001) (PHMSA) | PDF pp. 6, 8, 6, 11, 11, 10 | No change in the definition. | Opened |
| [2023 proposed revision](https://www.reginfo.gov/public/do/DownloadDocument?objectID=135841901) (PHMSA, filed September 2023 with the leak rule proposal) | PDF pp. 3, 13 | A proposal, not the form in force. Adds "Leaks Scheduled for Repair" by Grade 1, 2 and 3, above and below ground, and adds "by grade and location" to the definition. | Opened |
| [Instructions rev 6-2023, calendar year 2024 on](https://web.archive.org/web/2026id_/https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/2024-01/Current_2024_GD_Annual_Instructions_PHMSA%20F%207100.1-1%20(rev%206-2023)%20CY%202024%20and%20Beyond.pdf) (PHMSA) | PDF p. 6 | No change in the definition. | Archive copy (latest 2026 capture) |
| [2026 revision proposal](https://www.reginfo.gov/public/do/DownloadDocument?objectID=175144800) (PHMSA, filed November 2026) | PDF p. 10 | No change in the definition. | Opened |
| [PG&E letter of 23 April 2010](https://web.archive.org/web/20260508135934/https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/legacy/interpretations/Interpretation%20Files/Pipeline/2011/PG%26E-PI-10-0009-03-08-2011-Form%20F7100.1-1.pdf), in PHMSA's file PI-10-0009 | PDF p. 5 | The year-end "scheduled" count for 2009 was 25,700 (also on the filed form, PDF p. 12). PG&E estimated about 5,600 under its older practice. It said the whole difference came from the new criteria and was non-hazardous. These are not repair counts, which were 58,089 and 16,571. | Archive copy, 8 May 2026 |
| PG&E's 2009 annual report, Part F, same file | PDF p. 12 | Says stricter grading gave fewer "Grade 3 (monitor) leaks and more Grade 2 or 2+ (scheduled repair)" leaks. | Page image viewed |
| [PHMSA interpretation PI-10-0009](https://web.archive.org/web/20260508135933/https://www.phmsa.dot.gov/regulations/title49/interp/pi-10-0009), 8 March 2011 | PDF pp. 1–2 | PG&E should keep reporting above-ground leaks, except non-hazardous ones fixed by lubrication, adjustment or tightening. PHMSA would consider clearer wording. It does not rule on the year-end line or on grades. | Opened (same file) |
| [Leak detection and repair proposal](https://www.govinfo.gov/content/pkg/FR-2023-05-18/pdf/2023-09918.pdf), PHMSA-2021-0039, 18 May 2023 | 88 FR 31910, 31954 | Says operators need not report "the number of outstanding unrepaired leaks". Proposes unrepaired leaks by grade. On page 31910 it also says a 2020 total of leak repairs omits leaks "not scheduled for repair at all". Text search found no discussion of the existing year-end line. | Opened, searched |
| [2023 rate case workpapers](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/A2106021/4584/454865293.pdf#page=96) (PG&E, filed 2021) | PDF pp. 96, 157 | Grade 3 leaks are rechecked yearly. A procedure says non-hazardous ungraded leaks "are scheduled for repair". Neither passage mentions the federal line. | Opened in part |

**What this changes above.**

- The 2024 instructions have now been read in an archive copy. Their wording matches the 2014 draft on this line.
- The PI-10-0009 letter has now been opened. It shows that PG&E put non-hazardous above-ground leaks on the year-end line for 2009. It does not rule on which open leaks are "scheduled".
- PG&E's federal value was 12,233 for 2010, 8,064 for 2011, 4,408 for 2012 and 151 for 2013. No document found explains the drop. It was also 0 for 2019 and 2020.
- PG&E's archive rows for 2017–25 have no Part F note.
- The ungraded meter leaks are a second group that PG&E's own procedure calls scheduled. Their year-end number was not looked up.

**Not opened.** PG&E's cover letter for its 2010 report (the California commission's file server returned "not found" and no archive copy exists). An omb.report copy of the 2026 filing refused access; the reginfo.gov copy was used. Some Internet Archive searches failed while the service was down. PG&E's comments in PHMSA-2021-0039, its testimony in R.15-01-008 and the safety division's audits were not searched in full. No NTSB statement on this line was looked for in depth.

**Unknown.** PG&E's current rule, when it changed, and whether PHMSA or the state has ever questioned the zero.

**One question for PG&E, or for the California commission to put to it:** For report 20260560, which open records did you count as "known leaks scheduled for repair", by grade and above or below ground, and why were open Grade 2 leaks with repair deadlines not among them?

**Second check.** A second AI session checked this section on 24 December 2026. This is an AI check, not expert review. It compared the year-end definition in the 2010 and rev 6-2023 archive copies and in the 2017, 2021 and 2026 reginfo.gov copies (fetched again), and the page numbers of the other filing copies in the first session's downloads. The definition and pages match. Rev 6-2023 words the general definition of "leak" differently from the 2010 copy, but not the year-end line. The interpretation file (first session's copy), its filed 2009 form (page image), Federal Register pages 31910 and 31954, the two workpaper pages and the PG&E values for 2010–25 in the PHMSA archive also match. Changed above: added the 2023 proposed revision, which the section had missed; made clear that 25,700 is the year-end line; added the notice's remark on repair totals. Not rechecked: the rev 12/05 scan pages, and PG&E's 2010 cover letter, which was not tried again.

## SoCalGas open leaks by grade, 24 December 2026

**SoCalGas's federal year-end count is far above its open Grade 1 and 2 leaks in all four years found (2015–18), so it is closer to a count that includes Grade 3. It matches all open graded leaks well only in 2016; it was 23% higher in 2017 and 63% higher in 2018.**

This is an AI reading of public filings without independent review. The California counts are distribution mains and services. The federal count may differ in scope (other assets, above-ground leaks) and in the date of the count. A difference in counting rules is not evidence of under-reporting. Leak counts are not measured emissions.

**SoCalGas**

| Year-end | Grade 1 | Grade 2 | Grade 3 | Total | Federal | Federal / total |
|---|---:|---:|---:|---:|---:|---:|
| 2015 | 4 | 434 | 8,277 | 8,715 | 10,666 | 1.22 |
| 2016 | 0 | 627 | 10,170 | 10,797 | 11,044 | 1.02 |
| 2017 | 1 | 615 | 7,866 | 8,482 | 10,463 | 1.23 |
| 2018 | 0 | 789 | 7,881 | 8,670 | 14,151 | 1.63 |

- **2015:** neither. The federal count is 22% above all open graded leaks, and 24 times Grade 1 plus 2.
- **2016:** all open leaks including Grade 3 (within 3%).
- **2017 and 2018:** neither. The gap is 1,981 and 5,481 leaks. The cause was not found.
- **So the match is not stable.** Grade 1 plus 2 alone was at most 789 in these years.

**San Diego G&E**

| Year-end | Grade 1 | Grade 2 | Grade 3 | Total | Federal | Federal / total |
|---|---:|---:|---:|---:|---:|---:|
| 2015 | 0 | 20 | 1 | 21 | 74 | 3.52 |
| 2016 | 0 | 22 | 0 | 22 | 20 | 0.91 |
| 2017 | 0 | 2 | 0 | 2 | 19 | 9.50 |
| 2022 | 0 | 2 | 0 | 2 | 6 | 3.00 |
| 2023 | 0 | 3 | 0 | 3 | 22 | 7.33 |

SDG&E's counts are too small to test a rule by ratio. It had almost no open Grade 3 leaks in these years, and its federal count was above its total in every year but 2016. Its 2018 filing shows 15 Grade 2 leaks carried into 2017; the joint report shows 22 open at the end of 2016. The difference is not explained.

**PG&E, for contrast** (values above and in [pge_open.csv](pge_open.csv)): its federal count matches neither definition steadily. It was 94 and 52 in 2015 and 2016, against 6,879 and 10,245 open Grade 1 to 3 leaks, and 0 in 2023–25.

**Sources** (rows with pages in [socalgas_open.csv](socalgas_open.csv)):

- [2016 joint staff report, Table 17](https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/safety-policy-division/reports/final-ry2016-gas-leak-abatement_01-02-18.pdf#page=30) (CPUC and CARB), as already recorded above.
- [SoCalGas 2019 June report, Appendix 4](https://web.archive.org/web/20220126130229id_/https://www.socalgas.com/regulatory/documents/r-15-01-008/R1501008_SCG-2019_Annual_Report_Appendix_4_Distribution_Mains_Services.pdf), PDF p. 161, Internet Archive copy. It gives 8,482 leaks carried into 2018 (the 2017 year-end) and 8,670 remaining at 31 December 2018. The grades add up to both totals.
- SDG&E Appendix 4 filings on the commission's document server: [2018](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/R1501008/1449/215914947.pdf), PDF p. 10, and [2024](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/R1501008/8259/570400998.pdf), PDF p. 5.
- Federal values: PHMSA gas distribution archive, field KNOWN_LEAKS, report years as shown.

**Federal counts for later years.** The commissioning session read the federal year-end line for 2017 to 2025 from the PHMSA archive's yearly csv files (field KNOWN_LEAKS), to set beside California counts when they are found.

| Year | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SoCalGas | 10,463 | 14,151 | 9,801 | 9,899 | 8,113 | 6,400 | 4,633 | 5,212 | 5,509 |
| PG&E | 29 | 165 | 0 | 0 | 1 | 1 | 0 | 0 | 0 |
| SDG&E | 19 | 19 | 13 | 9 | 10 | 6 | 22 | 109 | 37 |

SoCalGas's federal count roughly halved between 2018 and 2023. Without its open leaks by grade for those years, we cannot say whether its backlog fell or its counting changed.

**Not obtained.**

- SoCalGas year-ends 2019–25.
- SoCalGas's regulatory page refused automated access (bot check). It was not bypassed.
- The archive copies of SoCalGas's Appendix 4 for 2022 and 2023 data are cut off at 1 MB, before the summary table. The copy for 2017 data is cut off too.
- The Internet Archive's search was offline for part of the session.
- No SoCalGas Appendix 4 for later years turned up on docs.cpuc.ca.gov in a few searches. Other utilities' filings are there, so SoCalGas's may be too.
- SDG&E year-ends 2018–21 and 2024–25 were not looked up.

**PG&E's end-2023 counts differ between two sources, and neither explains why.** A [PG&E June 2024 report, Appendix 4](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/R1501008/7548/533676297.pdf#page=225), PDF p. 225, shows 202, 1,576 and 11,933 Grade 1, 2 and 3 leaks on distribution mains and services remaining at 31 December 2023. Its rows add up: for Grade 3, 9,232 carried in plus 4,176 found less 1,475 repaired. The 2023 row used above has 1,491 Grade 2 and 9,478 Grade 3 "distribution leaks", above and below ground, from the safety monitor's eighth report (Figure 33, PDF p. 97), which gives no count date on that page. A second AI session re-read both pages on 24 December and found no transcription error; the commissioning session re-read the filing's three grade rows. A later restatement is possible but not shown. Either way PG&E's own filing shows more than 1,500 open Grade 2 leaks beside a federal count of zero for 2023.

**PG&E's own filings for other years.** Its [June 2018 report](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/R1501008/1460/216500792.pdf#page=331), PDF p. 331, has the same table for 2017: 105, 435 and 10,216 Grade 1, 2 and 3 leaks on mains and services remaining at 31 December 2017, with 29, 312 and 6,495 carried in from 2016. The federal count was 52 for 2016 and 29 for 2017. The June 2024 report's carried-in column implies 130, 463 and 9,232 at the end of 2022, when the federal count was 1. So in each of the four year-ends these two filings cover, PG&E's own count of open Grade 2 leaks (312, 435, 463, 1,576) is far above its federal count. The 2016 total implied here (6,836) is below the 10,245 open Grade 1 to 3 leaks quoted above for that year from the joint report; the two were not reconciled. A further AI session found these tables on the commission's document server; the commissioning session re-read the 2017 rows. June reports for the other years were not found there.
