# Do other utilities keep the dollar year straight?

25 December 2026. AI check, no independent expert review. Nothing has been sent.

**Mostly yes. Avista's and Hoosier Energy's files move costs from base-year to later-year dollars with the right year's inflation. Neither has the three-year lag we found in [PacifiCorp's draft table](PACIFICORP_COSTS.md). Hoosier has one row labeled nominal that was never inflated. TVA's file is consistent for 14 of 18 resources, and its four nuclear types follow a different, unexplained series.**

| | Avista 2025 | Hoosier Energy, filed 2024 | TVA 2026 |
|---|---|---|---|
| File | [Workbook](https://myavista.com/-/media/myavista/content-documents/about-us/our-company/irp-documents/2025/appendix/appendix-g/modeling-inputs/supply-side-resource-options.xlsm), "DATA (Real)" and "DATA (Nominal)" | [Appendix F](https://secure.in.gov/iurc/files/Hoosier-Energy-IRP-Appendix-F-Supply-Side-Resource-Modeling-Assumptions-040124.pdf) | [Workbook](https://tva-azr-eastus-cdn-ep-tvawcm-prd.azureedge.net/cdn-tvawcma/docs/default-source/environment/environmental-stewardship/integrated-resource-plan/2026-irp/data-files/2---tva-final-2026-irp_resource-cost-estimates.xlsx), row 14 against rows 20–39 |
| Base dollars | 2020, 2021, 2022 or 2026, by row (column G) | 2021 | 2026 |
| Stated inflation | 2.22% a year from 2025; actual rates before (Nominal, row 2) | 2.5% | None in file; plan's price index averages [2.01%](https://tva-azr-eastus-cdn-ep-tvawcm-prd.azureedge.net/cdn-tvawcma/docs/default-source/environment/environmental-stewardship/integrated-resource-plan/2026-final-irp/final-2026-irp-%28vol-1%29.pdf#page=138) |
| Implied factor | 2022 to 2030: 1.219 | 2021 to 2030: 1.249 | 2026 to 2032: 1.100 |
| Rows compared | 139 (11,080 cells) | 45 pairs | 18 |
| Rows that fail | 0 | 1 | 4 differ, not shown to be errors |

## The Hoosier row

For the large (H-frame) combined-cycle plant, [PDF p. 6](https://secure.in.gov/iurc/files/Hoosier-Energy-IRP-Appendix-F-Supply-Side-Resource-Modeling-Assumptions-040124.pdf#page=6) gives 2028 variable upkeep as $1.87 per MWh in both 2021 and nominal dollars. The page's own factor, 1.189, gives $2.22. By 2050 the gap is $1.61 against $3.31. The other two gas plants are inflated correctly. The page's fixed-cost calculation does not use this row, and we do not know whether the plan's model did.

Four solar lines on [PDF p. 8](https://secure.in.gov/iurc/files/Hoosier-Energy-IRP-Appendix-F-Supply-Side-Resource-Modeling-Assumptions-040124.pdf#page=8) are labeled both "Real 2023 $" and "2020" dollars. The arithmetic fits 2023.

## The TVA differences

TVA says it took each resource's first-available-year cost and [de-escalated it to 2026 dollars](https://tva-azr-eastus-cdn-ep-tvawcm-prd.azureedge.net/cdn-tvawcma/docs/default-source/environment/environmental-stewardship/integrated-resource-plan/2026-irp/data-files/2---tva-final-2026-irp_resource-cost-estimates.xlsx) (cell A7). Fourteen resources share one factor for each year.

- **Nuclear** (columns B–E) uses factors 0.9% to 1.5% lower. The plan says these costs were [developed internally](https://tva-azr-eastus-cdn-ep-tvawcm-prd.azureedge.net/cdn-tvawcma/docs/default-source/environment/environmental-stewardship/integrated-resource-plan/2026-final-irp/final-2026-irp-%28vol-1%29.pdf#page=177), but we found no stated escalation rate.
- **Solar, wind and carbon capture** rise more slowly after their first year. That fits the file's note on technology maturity.
- **Batteries** dip about 3% below the series in 2036 and 2037 only (Q25:R26). We found no explanation.
- The shared factor grows 1.48% a year to 2031, slower than the plan's price index, but matches it by 2050. It may be a separate construction index.

## Limits

- Three files are not a survey. We chose them because they show both kinds of dollars.
- We tested arithmetic, not whether the starting costs or their base years are right.
- TVA prints no index, so an error shared by all its resources would not show.
- Idaho Power's [Appendix C](https://docs.idahopower.com/pdfs/AboutUs/PlanningForFuture/2025IRP/2025%20IRP%20Appendix%20C.pdf#page=30) gives 2026 dollars and yearly rates but no later-year costs, so it could not be tested.

[cost_years.py](cost_years.py) reproduces the counts.
