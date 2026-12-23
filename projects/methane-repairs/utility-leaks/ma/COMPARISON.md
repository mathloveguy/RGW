# Massachusetts utility comparisons

All ten state entities can be matched. The statewide difference between federal scheduled leaks and the state's Grades 1 and 2 is just **five** in 2024. Offsetting differences make that a poor test of what individual utilities report.

| 2024 operator | All grades | Grade 1 + 2 | Federal scheduled | Federal minus Grade 1 + 2 |
|---|---:|---:|---:|---:|
| Berkshire | 19 | 3 | 3 | 0 |
| Eversource Gas of Massachusetts | 1,427 | 57 | 57 | 0 |
| NSTAR | 1,125 | 44 | 44 | 0 |
| Liberty | 246 | 4 | 4 | 0 |
| Boston Gas / National Grid | 6,242 | 495 | 486 | −9 |
| Wakefield | 13 | 0 | 12 | +12 |
| Westfield municipal | 5 | 3 | 5 | +2 |
| Holyoke, Middleborough and Fitchburg combined | 0 | 0 | 0 | 0 |
| **Total** | **9,077** | **606** | **611** | **+5** |

In 2023 Boston Gas matched Grade 1 + 2 exactly. Eversource Gas of Massachusetts, Wakefield and Westfield differed by +1, +14 and −2 respectively. The same ten utilities totaled 10,652 across all grades, 630 for Grade 1 + 2 and 643 federally. A match to zero where both state counts are zero tells us nothing about grade coverage.

[Transcribed rows](state.csv) use the **reported** pending column of Appendix A in [D.P.U. 24-GLR-01](https://malegislature.gov/Reports/19977/24-GLR-01%20Gas_Leaks_Report.pdf#page=27) and [D.P.U. 25-GLR-01](https://malegislature.gov/Reports/29260/DPU%2025-GLR-01%20Gas%20Leaks%20Report_final%20for%20signature.pdf#page=29). The calculated carry-forward column can be negative. Add both Grade 3 categories, including those designated environmentally significant, to Grades 1 and 2 for the all-grade total. The [state definitions](https://malegislature.gov/Laws/GeneralLaws/PartI/TitleXXII/Chapter164/Section144) distinguish hazardous Grade 1 from Grade 2, which warrants a scheduled repair.

Match Boston and Colonial's combined line to Boston Gas (1640) after their 2020 merger. Keep NSTAR (2652) separate from Eversource Gas of Massachusetts (40196). Westfield municipal is 22511. The additional [federal](../phmsa.csv) Westfield cooperative (32392) reports zero in both years and is outside the panel. [Reproduce the match](../README.md#reproduce).
