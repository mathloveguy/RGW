# US hourly grid data still counts some gas power as coal

22 December 2026. AI check of public data, without independent review. Nothing has been sent to EIA or anyone else.

**In four US grid areas, federal hourly data labels gas-burning units as coal.** EIA publishes hourly generation by fuel for each area, and live carbon trackers use it. Several former coal units now burn gas, but their output still lands in the "coal" column. Applying a coal emission rate to it would overstate these areas' fossil CO₂ by about 8–15% in 2026.

| Grid area | Gas-burning units | Gas inside reported "coal," Jan–Aug 2026 | Share of "coal" | Possible CO₂ overstatement | Status |
|---|---|---:|---:|---:|---|
| PacifiCorp East (Utah, Wyoming) | Jim Bridger 1–2, Naughton 1–3 | 3.50 TWh | 23% | 1.6 Mt (9%) | Wrong through September |
| Xcel Colorado | Pawnee 1, Cherokee 4 | 1.83 TWh | 30% | 0.9 Mt (10%) | Wrong through September |
| JEA (Jacksonville, Florida) | Northside 3 | 1.35 TWh | 50% | 0.7 Mt (15%) | Wrong through September |
| NV Energy (Nevada) | North Valmy 1–2 | 0.93 TWh, Jan–Jul | 65% | 0.5 Mt (8%) | **Corrected from 31 July.** Earlier months still wrong |

**Nevada shows it can be fixed.** North Valmy's gas output counted as coal until midnight on 31 July 2026, then stopped. Since then the area's coal figure has closely matched its one remaining coal unit.

EIA's own generator list names these units as gas-fired. Cherokee 4 has been listed that way since at least 2018. Naughton 1–2 are the exception. We did not find their entry, but fuel reports show no coal burned there in 2026.

**California has a different error.** Until 15 December 2025, its hourly gas figure [also counted battery charging](CALIFORNIA_GAS.md), which put midday gas at about three times the smokestack figure.

## How we know

We compared each area's hourly "coal" figure with the hourly output EPA measured at each unit. If a unit counts as coal, the coal figure rises by about 1 MWh for each MWh it produces.

| Unit, July–September 2026 | Rise in "coal" per MWh |
|---|---:|
| Pawnee 1 | 0.88 ± 0.04 |
| Cherokee 4 | 0.94 ± 0.05 |
| Northside 3 | 1.00 ± 0.00 |
| Jim Bridger 1–2 | 0.82 ± 0.02 |
| Naughton 1–2 | 0.88 ± 0.04 |
| North Valmy 1–2, April–July | 0.86 ± 0.02 |
| North Valmy 1–2, August–September | 0.00 ± 0.00 |
| Ordinary gas plants in the same areas (none tested in JEA) | 0.00 to 0.05 |

EPA measures output before the plant's own use, so real coal units also score below 1. EPA's CO₂ readings confirm the fuel. Pawnee fell from about 1.0 to 0.55 tonnes per MWh when it returned in January 2026.

**Most areas get this right.** We scanned [52 plants](scan.csv) where units at current or former coal sites burn gas. Thirty were not counted as coal, including Montour in Pennsylvania and Belle River in Michigan. Nine were. Thirteen were unclear, including Harrington in Texas and North Valmy, whose label changed partway through the period.

The nine include two other cases:

- **Duke Energy Carolinas (three plants).** These units burn both fuels, and all their output is labeled coal. The area reported 16.2 TWh of coal for January–August 2026. Fuel reports show 7.5 TWh from coal and 8.6 TWh from gas. Electricity Maps already uses a blended rate there (747 kg/MWh).
- **Petersburg 3 in Indiana.** It switched to gas in June 2026 and still counts as coal. It is about 0.5% of the Midwest grid's coal figure.

EIA [asks operators](https://www.eia.gov/electricity/930-content/about.html) to report the fuel actually used when known, and the unit's primary fuel otherwise. For the four areas above, both answers are gas.

## Who can use this

- **Trackers such as Electricity Maps.** Its [public settings](https://github.com/electricitymaps/electricitymaps-contrib/tree/0ccf408929f20b76dda78978b095b16c28262586/config/zones) use coal rates of 1,019–1,124 kg/MWh in the four areas, based on 2023 plant data. Moving these units to gas would correct the total. Its Colorado capacity figures already moved exactly Pawnee's 552.3 MW from coal to gas in January 2026, but its generation still comes from EIA's coal column.
- **EIA and the grid operators.** Relabel the units, as Nevada did, and restate past months.
- **Researchers.** Correct the coal column before estimating emissions or the effect of coal closures. In this repository, only an unused Duke table in the [heat study](../../industrial-heat/marginal/README.md) is affected, and it now carries a warning.

## Reports

[Texts for EIA and Electricity Maps](REPORTS.md) are ready. Neither has been submitted. The EIA email is on hold until the owner asks for it, and the owner will decide on the Electricity Maps issue.

## Limits

- The CO₂ overstatement is our calculation. We did not check what any tracker publishes. It multiplies the mislabeled output by Electricity Maps' coal rate and subtracts EPA's measured CO₂. The percentage is relative to corrected fossil CO₂ at the same rates. EIA's own CO₂ estimates may handle these units differently.
- Gas output comes from monthly fuel reports. It includes small amounts used to start coal units at the same plants.
- Naughton 3 fell to 0.35 ± 0.09 in July–September. Its label may have changed partway through.
- PacifiCorp East's coal total exceeds fuel reports by 1.8 TWh, less than the 3.5 TWh found here. Some real coal output may be missing. Its gas total is 3.8 TWh too low, which supports the finding.
- From April 2026 the Xcel Colorado coal figure also moves with about a fifth of the output of Laramie River, a Wyoming coal plant. We assume the area's boundary changed.
- JEA's coal figure also includes petroleum coke.
- EPA data end on 30 September 2026, so later months are untested. We read PUDL's copies of the EIA data and rules because EIA's site is blocked here.
- One [2024 Electricity Maps issue](https://github.com/electricitymaps/electricitymaps-contrib/issues/6370) reports Colorado coal output above installed capacity. The likely cause is different: EIA lists the Comanche coal plant under another grid area.
- We found no earlier report of this error in GitHub issues for Electricity Maps, PUDL or Open Grid Emissions, or in a web search for EIA's known issues. We could not open EIA's known-issues pages.

## Reproduce

[fuel_labels.py](fuel_labels.py) downloads the public files from PUDL in about a minute. Its `scan`, `units` and `size` commands print the results above.

**Next:** no report goes out without the owner's word. Retest when October–December EPA data appear.
