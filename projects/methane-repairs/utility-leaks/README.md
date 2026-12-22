# How many known gas leaks are waiting for repair?

22 December 2026. AI check of public records, without independent review.

**Nobody can tell from the federal count.** US gas utilities reported 108,776 known leaks waiting for repair at the end of 2025. Utilities in at least two states leave out nearly all of their lowest-grade leaks, even though the federal instructions include them. Ranking utilities by this number would punish the ones that report fully.

| Year-end | All known leaks, state report | Without the lowest grade, state report | Federal form |
|---|---:|---:|---:|
| Massachusetts 2023 | 10,652 | 630 | 643 |
| Massachusetts 2024 | 9,077 | 606 | 611 |
| New York 2023 | 6,149 | 30 | 64 |
| New York 2024 | 3,765 | 28 | 72 |
| National Grid on Long Island 2025 | 1,716 | 2 | 2 |

Leaks are graded by hazard. The lowest grade (Grade 3 or Type 3) is judged not hazardous, but it still releases methane. In Massachusetts the federal number nearly equals the more urgent grades alone. It omits about 93% of the known leaks. The same holds for a single company. National Grid's [Long Island utility](https://documents.dps.ny.gov/public/Common/ViewDoc.aspx?DocRefId=%7B40FEDF9D-0000-C015-B937-14FF766BD99F%7D&DocTitle=Gas+Safety+Annual+Report+CY+2025) told the state it had 1,716 leaks at the end of 2025, two of them "workable". Its federal form says two. Across its three New York utilities the counts are 3,030 and 10.

The 12,159 leaks missing from these two states in 2024 would raise the US total by 11%. The two states have only 5% of the country's gas main miles, so the full gap may be larger. Pacific Gas & Electric, with 45,000 miles of main, reported zero for 2023–25. Yet it repaired [1,042 below-ground Grade 3 leaks in 2024](https://www.pge.com/assets/pge/docs/about/pge-systems/2025-gas-safety-plan.pdf) under a program that [carries others over from year to year](https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/safety-policy-division/reports/2025-ngla-joint-report_122225.pdf). We could not find a comparable year-end count for California.

**Why the reports differ.** The form asks for known leaks "scheduled for repair". Texas requires [repair of Grade 3 leaks within 36 months](https://www.law.cornell.edu/regulations/texas/16-Tex-Admin-Code-SS-8-207), so every known leak there has a deadline. In New York the lowest type [has none](https://dps.ny.gov/nys-pipeline-safety-reports-and-orders). A utility without a deadline can read the question as not covering those leaks. This is our explanation, not a statement from the utilities. [PHMSA's instructions](https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/2024-01/Current_2024_GD_Annual_Instructions_PHMSA%20F%207100.1-1%20(rev%206-2023)%20CY%202024%20and%20Beyond.pdf) ask for leaks "being monitored and scheduled for repair" and describe monitored leaks as non-hazardous.

## Two uses now

**1. Fix the federal question.** The federal pipeline agency (PHMSA) is revising this form. Its [12 November notice](https://www.federalregister.gov/documents/2026/11/12/2026-23022/pipeline-safety-information-collection-activities) took comments until 14 December, so that window has closed. The change would drop the section on unaccounted-for gas. PHMSA can still clarify the instructions before utilities file their 2026 reports. State regulators can also ask their utilities to correct past reports. Suggested question:

> Should the count of known leaks at year-end include Grade 3 leaks that have no repair deadline? Massachusetts and New York utilities appear to leave them out. In Massachusetts the 2024 federal total was 611, against 9,077 in the state's own report. Could the form ask for all known leaks by grade?

**2. Ask Memphis about its backlog.** A utility's own history is a fairer comparison than a national ranking. Memphis Light, Gas & Water had 4,751 leaks waiting at the end of 2025, about one per mile of main. That is the highest rate among the 20 systems with at least 1,000 waiting. Its repairs fell further than any of theirs:

| Memphis | Leaks repaired in the year | Of these, equipment leaks | Waiting at year-end |
|---|---:|---:|---:|
| 2014 | 8,578 | 7,876 | 2,307 |
| 2018 | 6,028 | 5,533 | 5,247 |
| 2021 | 3,835 | 3,299 | 2,421 |
| 2023 | 1,098 | 622 | 3,857 |
| 2025 | 1,236 | 605 | 4,751 |

The City Council approved [three years of gas rate increases](https://www.yahoo.com/news/us/articles/city-council-approves-mlgw-rate-012944234.html) on 8 December, and the utility says the money is for maintenance. Suggested question:

> How many of the 4,751 leaks are in each grade, and how old are they? Why did yearly repairs fall from 6,028 in 2018 to 1,236 in 2025? How much of the new gas revenue will go to leak repair, and by when will the backlog be cleared?

Nearly the whole fall is in equipment leaks, mostly on service lines. Memphis may have found fewer, repaired fewer or changed how it counts them. The filings do not say which.

Summit Utilities in Arkansas shows a similar pattern on a larger scale. Its backlog grew from 3,419 in 2010 to 10,793 in 2025, while yearly repairs fell from a peak of 8,110 in 2017 to 5,133. Atmos Mid-Tex in Texas has the largest backlog, 22,996, but it also tripled its yearly repairs from 2016–18 to 2025. That fits a utility that is finding more leaks.

## Limits

- Leak counts are not emissions. A few large leaks release much of the gas. We make no methane estimate.
- Massachusetts and New York are the only full comparisons. Other states may report fully.
- The state totals, the form's instructions and the PHMSA notice were read in search results that quote the documents, because those sites are blocked here. Check the [Massachusetts 2024](https://malegislature.gov/Bills/194/SD3561.pdf) and [2023](https://malegislature.gov/Bills/194/SD10.pdf) reports and [New York's 2024 report](https://dps.ny.gov/nys-pipeline-safety-reports-and-orders) (Case 25-G-0147) before quoting them.
- New York's report covers the main gas companies. The federal total includes small ones.
- The problem was partly known. PHMSA [noted in 2023](https://www.federalregister.gov/documents/2023/05/18/2023-09918/pipeline-safety-gas-pipeline-leak-detection-and-repair) that the reports omit leaks not scheduled for repair. We found no earlier side-by-side count, but searched only briefly.
- Nothing has been sent to PHMSA, Memphis or anyone else.

## Reproduce

[utility_leaks.py](utility_leaks.py) reads four tables of PHMSA annual reports published by PUDL. National totals match PHMSA's own files for every year from 2010 to 2025. [leaks.csv](leaks.csv) has yearly figures for the 20 systems with the largest backlogs and the main Massachusetts and New York utilities.

**Next:** open the two state reports and compare the remaining companies with their federal filings. Then add another state that publishes its backlog, and look for Memphis's explanation in its board papers.
