# What did utilities actually pay for new wind and solar?

22 December 2026. AI check of public filings, without independent review.

**New wind costs more than it did two years ago. Solar does not.** Utilities that finished wind farms in 2025 paid an average of $2,199 per kW, up from $1,609 for those built in 2023. Solar averaged $1,555 per kW in 2025, about the same as in 2023. These are costs that owners reported to federal regulators for named plants, before tax credits. Use them to test the prices in a utility's plan.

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

## Where this matters now

**Idaho Power, before 11 February 2027.** Its 2025 plan assumes a plant cost of $2,690 per kW for new wind and $1,490 for solar, in 2026 dollars. Each has another $191, apparently for transmission. Four new wind farms owned by other northwestern utilities cost less:

| Wind farm | Owner | Built | MW | $/kW |
|---|---|---:|---:|---:|
| Rock Creek II | PacifiCorp | 2025 | 403 | 1,917 |
| Rock Creek I | PacifiCorp | 2025 | 195 | 1,953 |
| Clearwater | Portland General Electric | 2024 | 208 | 2,013 |
| Beaver Creek | Puget Sound Energy | 2025 | 248 | 2,402 |
| **Weighted average** | | | **1,054** | **2,057** |

After 2.3% inflation, Idaho Power's assumption is 28% above this average. It may have good reasons, such as actual bids or tariffs. If not, its model may choose too little wind when comparing [coal exit options](IDAHO_BRIDGER.md). We added [a question](IDAHO_FEEDBACK.md) to the unsent draft. The effect on its plan is unknown without a new model run.

**DTE Electric, before 4 February 2027.** DTE's newest gas plant, Blue Water, went into service in 2022 at $757 per kW. Its [current plan](DTE_2026_IRP.md) puts the next two at $2,786 and $3,571 per kW. General inflation explains only a small part of that. DTE's own two solar parks built in 2025 cost $1,707 and $2,099 per kW. Cost per kW alone does not rank them, because gas and solar supply different energy at different hours.

## Checks

- **Berkeley Lab.** Its market reports give about $2,100 per kW for wind in 2025, and $1,610 for solar in 2024. The filings give $2,199 and $1,611. For 2025 solar it has about $1,690, above the $1,555 here. It puts the most expensive wind region at $2,840, in the mid-Atlantic grid. The one plant here from that grid, Appalachian Power's Top Hat, cost $2,740.
- **NREL's cost baseline.** Converted to 2025 dollars, NREL has solar at $1,531 and wind at $1,956 to $2,031. The filings are 2% higher for solar and 8% to 12% higher for wind.
- **Earlier filings.** Of 141 plants built by 2023 that we found in both years' filings, 137 had costs within 5% of the year before.

[renewable_costs.py](renewable_costs.py) rebuilds the figures.

## Limits

- Only eleven wind farms were finished in 2024 and 2025. Without the most expensive one, their average falls from $2,177 to $2,127 per kW.
- The data cover plants owned by utilities that file this form. Most US wind and solar belongs to other companies and is not included.
- Reported cost usually leaves out grid upgrades beyond the plant. Some plants were bought from developers, so the figure is the purchase price. Late 2025 plants may still add costs.
- Future plants face different tariffs and tax-credit rules.
- Idaho Power's figures and Berkeley Lab's come from search results that quote their documents. Neither site could be opened from this session. Check [Appendix C of the 2025 plan](https://docs.idahopower.com/pdfs/AboutUs/PlanningForFuture/2025IRP/2025%20IRP%20Appendix%20C.pdf), [Berkeley Lab's wind figures](https://eta-publications.lbl.gov/sites/default/files/2026-08/figure_file_land-based_wind_energy_technology_update_2026_edition.pdf) and [its solar slides](https://eta-publications.lbl.gov/sites/default/files/2026-10/utility_scale_solar_2026_edition_slides.pdf) before quoting them.
- The older years count only plants still on the 2025 form.

**Next:** read Idaho Power's Appendix C cost table and find where its wind price comes from. Then compare the cost assumptions in the other audited plans with plants in the same region.
