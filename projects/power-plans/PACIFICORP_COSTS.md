# PacifiCorp's draft cost table appears to run three years behind on inflation

25 December 2026. AI check of public files, without independent expert review. Nothing has been sent.

**PacifiCorp's draft 2027 cost table for new wind, solar, batteries, gas and nuclear applies the 2027 inflation factor to plants opening in 2030. If the table is meant to be in each opening year's dollars, as its appendix says, the printed costs are about 6% too low. The lag appears to stop at the table: wherever we could test the plan's model, it used the right year. We found no sign that it changed the choice of plants.**

The question matters before PacifiCorp's [meeting on 6–7 January 2027](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/PacifiCorp_2027_IRP_PIM_11.pdf#page=90) and its final filing on 31 March.

## What the files show

The numbers come from PacifiCorp's [cost workbook](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/studies-support/2027_IRP_Supply_Side_Resource_Table_Final.xlsx).

1. **Starting costs are in 2025 dollars.** The sheets "Overnight Capital Costs" (D8) and "AEO EMM Table 3" say so.
2. **The plan inflates at 2.18% a year** ([Volume I, PDF p. 128](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=128)). The "Inflation" sheet's 2027 factor is 1.0441, which is 1.0218², and its 2030 factor is 1.1139, which is 1.0218⁵.
3. **The 2030 column uses the 2027 factor.** The formula in "Cost Breakdown" H20 ends in `Inflation!B$2`, the 2027 cell. The next column uses 2028, and so on to 2046.
4. **The printed table carries it.** For wind, $1,586 per kW × 8.218% + $36.09 = $166.42 per kW-year, the figure in [Table 7.4](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=145).

| Opening in 2030 | Printed basis, $/kW | In 2030 dollars, $/kW |
|---|---:|---:|
| Wind | 1,586 | 1,692 |
| Solar | 1,299 | 1,385 |
| Four-hour battery | 1,346 | 1,435 |

Moving to the right year raises every such cost by 6.68%. New geothermal differs: its 2030 construction cost has no inflation added, and later years run four years behind. Its upkeep lags three years, like the rest.

**We found no reason for the lag.** [Two other utilities' files](COST_YEARS.md) do not have it. Appendix J says the costs are [in nominal dollars](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_III_Draft.pdf#page=141), meaning each year's own dollars. A July slide instead said [real 2026 dollars](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/PacifiCorp_2027_IRP_PIM_8.pdf#page=94). The workbook fits neither: its columns run from 2027 to 2043 dollars, and it uses the nominal yearly charge rate. Early construction spending could explain a lag in building costs, but not the same lag in yearly upkeep.

## Does it reach the model?

**Apparently not.** Two [draft workpapers](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/studies-support/2027%20IRP%20Draft%20Workpapers.zip) report yearly costs and capacity. Dividing one by the other gives:

| New plants, $/kW-year | Model, Base SC / Base MN | Right year | Workbook's year |
|---|---:|---:|---:|
| Upkeep: wind, 2030 | 38.42 / 38.61 | 38.51 | 36.09 |
| Upkeep: solar, 2030 | 26.16 / 26.14 | 26.29 | 24.64 |
| Upkeep: battery, 2030 | 46.48 / 46.48 | 46.60 | 43.68 |
| Upkeep: geothermal, 2030 | 180.46 / 180.46 | 180.95 | 169.62 |
| Upkeep: gas, 2046 | 19.90 / 19.90 | 19.96 | 18.71 |
| Construction: battery, 2041 | 142.15 / 142.15 | 142.15 | 133.24 |
| Construction: wind, 2035 | 148.67 / – | 148.67 | 139.36 |

The construction rows use years when only one type of plant was added, with the workbook's location factors. Batteries match in every year from 2041 to 2045, and wind also in 2038. Additions in 2030–33 are too mixed to test, and we did not test gas construction.

## Gas costs double, then fall back

The workbook doubles the federal cost estimate for gas plants opening through 2032 (simple cycle) or 2033 (combined cycle). It then removes the doubling by 2037 and 2038. In October PacifiCorp said it raised gas costs [to match offers it had received](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/PacifiCorp_2027_IRP_PIM_10.pdf#page=21). That explains the doubling. For the fall we found only a remark, in a [reply to a stakeholder](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_III_Draft.pdf#page=346), that gas plant costs have risen in the near term. [Other utilities' prices](GAS_COSTS.md) are in a separate note.

**The fall matters little for near-term choices in this draft.** We read all 11 final-phase portfolios that allow new gas. In each, 54–90% of it arrives in 2046, the last year modeled. In the main case that is 342 of 402 MW. Solar purchases drop by 1,380 MW that year, which may be why. In nine of them, 3 to 84 MW of new gas is in place by 2040. The other two force Jim Bridger 3 and 4 to close or burn gas, and hold 318 and 368 MW. We cannot tell whether the doubled price is what kept gas out before then.

## Questions to ask

> 1. In the supply-side workbook, why does the 2030 column use the inflation factor labeled 2027? The model appears to use the right year: will the final table be corrected to match?
> 2. What evidence supports gas plant costs returning to the federal estimate by 2037–38? How do the portfolios change if they do not?
> 3. Gas costs were raised to match offers received. Were wind, solar and battery costs compared with offers or with PacifiCorp's own recent projects? If so, what was the difference?

## Against plants already built

In 2025 dollars, the workbook's Wyoming East prices for 2030 are $1,488 for wind, $1,244 for solar and $1,276 for four-hour batteries. Recent [utility-owned plants in the region](RENEWABLE_COSTS.md#plan-prices-against-built-costs) averaged $2,066 for wind (four plants) and $1,794 for batteries (seven). Two solar plants cost $1,217 and $2,192. So wind is 28% below and batteries 29% below recent experience. The plan's prices are for 2030, and it expects costs to fall before then. PacifiCorp built two of the four wind farms, at $1,917 and $1,953 in the dollars of 2025. The doubling for gas has no counterpart for wind, solar or batteries in the workbook, which is why question 3 matters more than the table error.

## Reproduce

[pacificorp_costs.py](pacificorp_costs.py) prints these figures from the workbook and any Phase III short-term workpapers. We read the files as posted on 25 December 2026, and a later version may differ.

## Independent check, 25 December 2026

A second AI session, not an expert reviewer, reread the workbook formulas, Appendix J, the meeting slides and both workpapers. The three-year lag held. The first version said the model's construction costs could not be tested; they can, and they use the right year. The warning that old plants might be favored was removed. Not checked: construction costs for 2030–33, gas construction, or the other portfolios.
