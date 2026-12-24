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

**Federal form.** The line asks for leaks "scheduled for repair", not all open leaks. A [PHMSA draft of the instructions, revision xy-2014, PDF p. 5](https://www.reginfo.gov/public/do/DownloadDocument?objectID=49952101#page=5), says: "The “number of known system leaks at the end of the year scheduled for repair” is the total number pipeline system leaks being monitored and scheduled for repair at the end of the calendar year. Monitored leaks also include those leaks which have been temporarily repaired until a permanent repair can be performed. These leaks are non-hazardous unless reclassified following the operator’s operation and maintenance procedures." This agrees with the wording in the README. The 2024 instructions could not be opened (PHMSA refused access).

**Confirmed.** No numeric transcription error was found in the tables or CSV rows. California year labels are data years, not filing years. PHMSA years are report (calendar) years.

**Not checked.** The final 2024 federal instructions; a 2011 PHMSA interpretation of a PG&E question about this form, seen only in search results and possibly relevant; the utilities' own SB 1371 filings; a joint report for 2025 data (none found).
