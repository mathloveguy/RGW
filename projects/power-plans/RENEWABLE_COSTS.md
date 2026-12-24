# What did utilities actually pay for new wind, solar and batteries?

22 December 2026; plan prices and Berkeley Lab figures checked against the documents 24 December. AI check of public filings, without independent review.

**New wind costs more than it did two years ago. Solar does not.** Utilities that finished wind farms in 2025 paid an average of $2,199 per kW, up from $1,609 for those built in 2023. Solar averaged $1,555 per kW in 2025, about the same as in 2023. These are costs that owners reported to federal regulators for named plants, before tax credits. Use them to test the prices in a utility's plan. Four-hour batteries finished in 2024 and 2025 averaged [$1,820 per kW](#batteries).

| Year built | Solar plants | Solar MW | Solar, $/kW | Wind plants | Wind MW | Wind, $/kW |
|---|---:|---:|---:|---:|---:|---:|
| 2020 | 29 | 2,068 | 1,243 | 19 | 3,764 | 1,605 |
| 2021 | 23 | 1,723 | 1,287 | 9 | 2,504 | 1,544 |
| 2022 | 21 | 1,446 | 1,483 | 2 | 326 | 1,418 |
| 2023 | 40 | 2,902 | 1,490 | 7 | 684 | 1,609 |
| 2024 | 53 | 4,866 | 1,611 | 3 | 463 | 2,076 |
| 2025 | 30 | 2,843 | 1,555 | 8 | 2,063 | 2,199 |

Averages are weighted by capacity and not adjusted for inflation. In 2025 dollars, wind built in 2025 cost 12% more than wind built in 2020, and solar 3% more. Florida Power & Light built many of the cheapest solar plants. Without it, solar averaged $1,605 per kW in 2025. [renewable_costs.csv](renewable_costs.csv) lists all 141 plants built since 2023.

These costs are easy to miss. In 2025 the Federal Energy Regulatory Commission (FERC) moved wind and solar plants to a new schedule of its Form 1, and [PUDL, a widely used public dataset, does not carry it into its finished tables yet](../grid-computation/pudl-units/README.md#missing-wind-and-solar-plants-in-2025).

## Batteries

Fifteen four-hour batteries of 20 MW or more came online in 2024 and 2025. They cost their owners **$455 per kWh** on average, or $1,820 per kW. Single projects ranged from $355 to $609 per kWh. Seven identical three-hour batteries that Florida Power & Light finished in December 2025 cost less, at $333 per kWh.

| Four-hour battery | $/kW |
|---|---:|
| Average paid, online 2024–25 | 1,820 |
| Idaho Power's own five, online 2024–25 | 1,615 |
| Idaho Power's 2025 plan, 2026 dollars | 1,400 plus 127 for transmission |
| [TVA's 2026 plan](TVA_2026_IRP.md), corrected in July, 2026 dollars | 1,660 |
| NREL's 2025 estimate, Moderate case, in 2025 dollars | 1,459 |

Both utilities assume batteries will cost less than recent ones did. That may be right. These plants were ordered earlier, and NREL shows costs falling by about a fifth from 2023 to 2024. On these published prices, neither plan is biased against batteries. An earlier TVA figure of $2,158 per kW [still circulates](https://www.sierraclub.org/tennessee/middle-tennessee/blog/2026/09/blog-mtg-member-joe-schiller-tells-all-about-tva-irp), but TVA has replaced it.

**Batteries return about 86% of the energy used to charge them.** That is the 2025 total for 569 batteries in federal energy statistics (30.8 TWh charged), and for 73 batteries in the utility filings (86.6%). Idaho Power's five returned 89%. The 85% assumed in our Bridger and TVA tests is therefore reasonable. [battery_costs.csv](battery_costs.csv) lists 41 batteries by project.

## Where this matters now

**Idaho Power, before 11 February 2027.** **Its 2025 plan prices new wind well above recent plants in the region, and four-hour batteries below them.** [Appendix C](https://docs.idahopower.com/pdfs/AboutUs/PlanningForFuture/2025IRP/2025%20IRP%20Appendix%20C.pdf#page=30) lists plant costs in 2026 dollars of $2,690 per kW for wind, $1,490 for solar and $1,400 for batteries, plus $191, $191 and $127 for transmission and interconnection. The [main report](https://s26.q4cdn.com/720254477/files/doc_downloads/sustainability/2025-IRP-Final.pdf#page=60) names NREL's 2024 Annual Technology Baseline as the primary cost source, with others used case by case. Neither document says which source each row uses. The report also says resource prices have [not followed that baseline's declines](https://s26.q4cdn.com/720254477/files/doc_downloads/sustainability/2025-IRP-Final.pdf#page=119), and it ran a high-cost case. That case, which also removed tax credits, added 100 MW of gas and dropped 130 MW of four-hour batteries. We added [a question](IDAHO_FEEDBACK.md) to the unsent draft. The effect of these gaps on [coal exit options](IDAHO_BRIDGER.md) is unknown without a new model run.

### Plan prices against built costs

Plant costs in $/kW and 2025 dollars. "Built" rows are capacity-weighted averages for utility-owned plants in the region, with range and number. Verdicts compare each plan with the range.

| | Wind | Solar | Four-hour battery |
|---|---|---|---|
| **Built, Northwest and Mountain West** | 2,066 (1,917–2,402; 4) | 1,217 and 2,192 (2) | 1,794 (1,452–2,121; 7) |
| Idaho Power 2025 plan (with transmission) | 2,627 (2,813): above | 1,455 (1,642): within | 1,367: below; (1,491): within |
| PacifiCorp 2025 plan, Wyoming East | 1,424: below | 1,244: within | 1,517: within |
| **Built, Southwest** | none | 1,794 (1,540–2,192; 4) | 1,791 (1,776–1,866; 2) |
| APS 2026 plan | 1,446: no comparison | 1,376: below | no four-hour price |
| NV Energy 2026 plan | redacted | redacted | redacted |

- **Idaho Power.** Wind is 27% above the four-farm average and 9% above the costliest farm. Its battery price is 24% below the average, or 17% with transmission.
- **PacifiCorp.** Its [location-adjusted](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2025-irp/2025_IRP_Vol_1.pdf#page=170) Wyoming East costs put wind 31% below the average, although it built two of the four farms. Its battery price is 15% below. The [draft 2027 plan](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=145) prints yearly fixed costs, not costs per kW; its [charts](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=149) show wind and solar forecasts back up. Its cost workbook gives costs per kW: for Wyoming East in 2030, [wind is 28% and batteries 29% below](PACIFICORP_COSTS.md#against-plants-already-built) these averages.
- **APS.** Its [cost table](https://www.aps.com/-/media/APS/APSCOM-PDFs/About/Our-Company/Doing-business-with-us/Resource-Planning-and-Management/2026_IRP_PUBLIC_FINAL.pdf#page=283) has solar 23% below the four-plant average. Batteries are priced only at six and eight hours. It names NREL's 2024 baseline as the main source. The [unescalated nuclear cost](APS_2026_IRP.md) affected model runs; the table is corrected.
- **NV Energy.** Public pages [black out every cost per kW](https://www.nvenergy.com/publish/content/dam/nvenergy/brochures_arch/about-nvenergy/rates-regulatory/recent-regulatory-filings/2026-irp/NPC-SPPC-Volume-32.pdf#page=3), including gas. The filing says it used NREL's conservative case, [adjusted for recent bids](https://www.nvenergy.com/publish/content/dam/nvenergy/brochures_arch/about-nvenergy/rates-regulatory/recent-regulatory-filings/2026-irp/NPC-SPPC-Volume-8.pdf#page=151). It shows contract prices for a few placeholder projects; these cannot be compared with plant costs.

Northwest and Mountain West plants, with filed cost in the dollars of the year built:

- Wind: Rock Creek II (PacifiCorp, 403 MW, 2025, $1,917), Rock Creek I (PacifiCorp, 195 MW, 2025, $1,953), Clearwater (Portland General Electric, 208 MW, 2024, $2,013), Beaver Creek (Puget Sound Energy, 248 MW, 2025, $2,402). Adding three smaller 2023–24 PacifiCorp projects (Foote Creek III, 25 MW, $1,633; Foote Creek IV, 21 MW, $1,634; Rock River I, 54 MW, $1,789) moves the average only to 2,040.
- Solar: Dry Lake (NV Energy, 150 MW, 2023, $2,098), Rocky Mountain Solar (Public Service of Colorado, 383 MW, 2025, $1,217).
- Batteries: Idaho Power's Black Mesa (40 MW, 2024, $1,420), Franklin (60 MW, 2025, $2,023), Hemingway 1 (80 MW, 2025, $1,465), Hemingway 2 (36 MW, 2025, $1,843) and Happy Valley (82 MW, 2025, $1,457); Portland General's Constable (75 MW, 2024, $2,074) and Seaside (200 MW, 2025, $1,932).

Southwest plants: solar is Agave (APS, 150 MW, 2023, $1,559), Dry Lake (NV Energy, 150 MW, 2023, $2,098) and El Paso Electric's Felina (100 MW, $1,540, and 50 MW, $1,601, both 2025). Batteries are Red Rock (APS, 41 MW, 2023, $1,786) and [Tucson Electric's Roadrunner Reserve](https://www.tep.com/news/teps-largest-battery-system-to-support-customers-through-summer-heat/) (200 MW, 2025, $1,776). No Southwest wind farm in these filings was built in 2023–25.

**The two sides are not fully alike.** Idaho Power's figures are [overnight costs](https://s26.q4cdn.com/720254477/files/doc_downloads/sustainability/2025-IRP-Final.pdf#page=110): construction financing is added later, at 7.4% a year. APS also lists overnight costs, and its table does not say whether interconnection is in. PacifiCorp's [base capital](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2025-irp/2025_IRP_Vol_1.pdf#page=175) already includes financing and interconnection. Its wind, solar and battery rows draw on the 2024 NREL baseline, and its battery rows assume a shared site ([Table 7.3](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2025-irp/2025_IRP_Vol_1.pdf#page=166)). All plan costs are before tax credits, as the filings are. We found no AC or DC label for plan solar and treat all solar figures as AC. Idaho Power's and APS's prices are converted with their own 2.4% and 2.5% escalation rates, the rest with the GDP price index in [renewable_costs.py](renewable_costs.py). [plan_costs.csv](plan_costs.csv) holds the plan rows, including gas. The Idaho Power table has no solar-plus-battery row and no capacity factors.

**DTE Electric, before 4 February 2027.** DTE's newest gas plant, Blue Water, went into service in 2022 at $757 per kW. Its [current plan](DTE_2026_IRP.md) puts the next two at $2,786 and $3,571 per kW. General inflation explains only a small part of that. DTE's own two solar parks built in 2025 cost $1,707 and $2,099 per kW. Cost per kW alone does not rank them, because gas and solar supply different energy at different hours.

## Checks

- **Berkeley Lab.** In 2025 dollars, its [wind figures](https://eta-publications.lbl.gov/sites/default/files/2026-08/figure_file_land-based_wind_energy_technology_update_2026_edition.pdf#page=51) give $2,100 per kW for 2025. Its [solar slides](https://eta-publications.lbl.gov/sites/default/files/2026-10/utility_scale_solar_2026_edition_slides.pdf#page=31) give $1,650 for 2024 and $1,690 for 2025 per kW AC, from 1,810 projects, including construction financing. The filings give $2,199 for 2025 wind, $1,647 for 2024 solar in 2025 dollars, and $1,555 for 2025 solar. For 2024–25 wind, its most expensive region is the mid-Atlantic grid at $2,840; the one plant here from that grid, Appalachian Power's Top Hat, cost $2,740. Its [West outside organized markets](https://eta-publications.lbl.gov/sites/default/files/2026-08/figure_file_land-based_wind_energy_technology_update_2026_edition.pdf#page=52) averaged roughly $1,900 (read from the chart), below the four farms above.
- **NREL's cost baseline.** Converted to 2025 dollars, NREL has solar at $1,531 and wind at $1,956 to $2,031. The filings are 2% higher for solar and 8% to 12% higher for wind.
- **Earlier filings.** Of 141 plants built by 2023 that we found in both years' filings, 137 had costs within 5% of the year before.

[renewable_costs.py](renewable_costs.py) and [battery_costs.py](battery_costs.py) rebuild the figures.

## Limits

- Only eleven wind farms were finished in 2024 and 2025. Without the most expensive one, their average falls from $2,177 to $2,127 per kW.
- Filings give battery cost but not size. We matched each battery by hand to its size in federal statistics. We left out leased batteries, joint ventures and a few without a clear match. Two Nevada batteries with an unusually low listed energy capacity are in the file but not in the averages.
- The data cover plants owned by utilities that file this form. Most US wind and solar belongs to other companies and is not included.
- Reported cost usually leaves out grid upgrades beyond the plant. Some plants were bought from developers, so the figure is the purchase price. Late 2025 plants may still add costs.
- Future plants face different tariffs and tax-credit rules.
- Berkeley Lab's site refused direct requests, so we read Internet Archive copies of its two files (solar captured 15 November, wind 10 December 2026). It calls 2024 and 2025 costs preliminary.
- The older years count only plants still on the 2025 form.

**Next:** ask Idaho Power which source sets its wind and battery rows. Then repeat the comparison when 2026 filings add more Southwest plants and any NV Energy costs.
