# New York counts differ within one reporting year

At the end of 2025, the 11 major local gas distributors listed **3,225** leaks in the state inventory. The same operators reported **38** scheduled for repair to PHMSA. Adding the other federal reporters raises 38 to 83. Bath accounts for 43 and Woodhull for two. Exclude those two systems when comparing the 11 companies.

| 2025 distributor | All types | Types 1, 2A and 2 | Federal scheduled |
|---|---:|---:|---:|
| Central Hudson | 26 | 0 | 0 |
| Con Edison | 89 | 10 | 10 |
| Corning | 12 | 1 | 12 |
| National Fuel Gas | 60 | 0 | 0 |
| National Grid, Long Island | 1,716 | 2 | 2 |
| National Grid, New York City | 954 | 2 | 2 |
| National Grid, Upstate | 362 | 6 | 6 |
| NYSEG | 1 | 0 | 1 |
| Orange & Rockland | 2 | 0 | 2 |
| Rochester Gas & Electric | 3 | 0 | 3 |
| Liberty | 0 | 0 | 0 |

Six federal entries equal only the potentially hazardous count. Four equal only the all-type count. Liberty's zero cannot distinguish the definitions. The three National Grid companies alone account for 3,022 of the 3,187 difference. Even after dropping them, the state lists 193 and the federal reports sum to 28. No company-level match demonstrates how an operator interpreted the question.

This split recurs. From 2021 to 2025 Central Hudson and the Long Island and New York City companies always match the potentially hazardous count. Corning matches all grades in four consecutive years from 2022. A single statewide multiplier would scale some already matching counts up again.

[National Grid's own report, PDF pp. 41–44](https://documents.dps.ny.gov/public/Common/ViewDoc.aspx?DocRefId=%7B40FEDF9D-0000-C015-B937-14FF766BD99F%7D&DocTitle=Gas+Safety+Annual+Report+CY+2025#page=41) gives 3,030 for 2025. Its Upstate count is 360, two below the state table. In 2024 its New York City count was 1,036 versus 1,052. Keep the statewide edition consistent across companies.

## Which version to use

The [2025 DPS report, Case 26-G-0169](https://documents.dps.ny.gov/public/Common/ViewDoc.aspx?DocRefId=%7B305CB79E-0000-C34D-831C-A6AB7CE001DF%7D&DocTitle=2025+Pipeline+Safety+Performance+Measures+Report) gives an overlapping five-year panel. [State rows](state.csv) use Appendices H and K (PDF pp. 50 and 53) throughout. Type 3 is excluded from H. Use the report's utility definitions and the [federal names and IDs](../phmsa.csv). KEDLI, KEDNY and NMPC correspond to KeySpan Long Island, KeySpan NY City and Niagara Mohawk. Liberty operates [St. Lawrence Gas](https://documents.dps.ny.gov/public/Common/ViewDoc.aspx?DocRefId=%7B204FB0A0-0000-C822-8EBB-7DB0E630CB2A%7D&DocTitle=Liberty+Comments+on+NorthStar+Audit#page=3).

The [2024 report](https://documents.dps.ny.gov/public/Common/ViewDoc.aspx?DocRefId=%7B10FD6497-0000-CA56-92F1-8004D326BC2A%7D) gives 3,767 in its summary and 3,765 by summing Appendix K. Its NYSEG row gives 3 and 4 for 2023 and 2024. The later edition gives 5 and 3, changing the two totals from 6,149 and 3,765 to 6,151 and 3,764. Appendix H also changes NYSEG's 2023 value from 0 to 3, raising that total from 30 to 33. In 2024 NYSEG's federal four therefore match the earlier all-type count and exceed the later one. Comparing frozen reports cannot distinguish revisions from differences in scope. [Reproduce the match](../README.md#reproduce).
