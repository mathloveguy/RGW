# Which utilities pay for demand response but report no use at peak?

22 December 2026. AI check of public data, without independent review. Nothing has been sent to any utility or regulator.

**Nine large US utilities reported no demand response at their yearly peak hour in any year from 2019 to 2025.** Together they had 4,869 MW enrolled and spent $394 million on it in 2025. That is 15% of the national total and 22% of its cost. Demand response pays customers to cut electricity use when the grid is short.

**Calling these programs more often would save little fuel.** They are worth their cost mainly if they replace new power plants or batteries. That is what regulators should ask the utilities to show.

| Utility | Enrolled, 2025 | Used at peak, every year since 2019 | Cost, 2025 | Cost per kW enrolled |
|---|---:|---:|---:|---:|
| Florida Power & Light | 1,748 MW | none | $121 million | $69 |
| Duke Energy Florida | 1,141 MW | none | $97 million | $85 |
| Duke Energy Carolinas | 813 MW | none | $68 million | $84 |
| Minnesota Power (ALLETE) | 279 MW | none | $11 million | $40 |
| Tampa Electric | 235 MW | none | $34 million | $145 |
| Ameren Missouri (Union Electric) | 227 MW | none | $13 million | $58 |
| Baltimore Gas & Electric | 187 MW | none | $39 million | $209 |
| Wisconsin Power & Light | 134 MW | none | $9 million | $66 |
| Mississippi Power | 104 MW | none | $2 million | $16 |

**Others show it can be used.** In 2025 TVA and Northern States Power in Minnesota reported using nearly all of theirs at peak, 2,208 MW and 908 MW. PacifiCorp reported 493 of 504 MW.

**Nationally, enrollment has not grown in a decade.** It was 31.2 GW in 2014 and 32.0 GW in 2025. Utilities used 42% of it at peak in 2025 and spent $1.8 billion.

## Zero at peak does not prove waste

Enrolled customers also serve as emergency backup, and cheap backup has value even when idle. The federal survey only asks about one hour a year. Duke shows the difference. A [published account](https://www.canarymedia.com/articles/enn/commentary-demand-response-could-have-prevented-blackouts-in-north-carolina) says Duke Energy Carolinas called about 200 MW during the December 2022 storm, when it also cut power to some customers. Its 2022 survey entry leaves peak use blank. Its yearly peak that year was in summer.

## Its value rests on avoiding new plants, not saving fuel

We used each utility's own hourly marginal cost to test a simple change: call every enrolled MW in the 50 costliest hours of the year.

| Utility | Cost, 2025 | Fuel saved by 50 hours of use, 2025 | Range, 2021–2025 |
|---|---:|---:|---:|
| Florida Power & Light | $121 million | $5.2 million | $2.4–7.9 million |
| Duke Energy Florida | $97 million | $7.4 million | $4.1–11.0 million |
| Tampa Electric | $34 million | $0.7 million | $0.5–1.5 million |
| Duke Energy Carolinas | $68 million | $10.6 million | $2.6–25.0 million |

These are high estimates. They assume everyone responds and nobody uses the energy later. If customers shift the use to other hours of the same day, FPL saves $0.9 million. At FPL's 2025 peak hour, extra power cost only $21 per MWh, about the same as in a typical hour. That is a likely reason the program was not called.

**Avoided construction is worth far more.** A new four-hour battery at [$1,820 per kW](../power-plans/battery_costs.csv) costs roughly $160–200 per kW a year, assuming a 9–11% annual charge. If FPL's 1,748 MW replaced batteries one for one, it would avoid about $290–350 million a year for $121 million. If it replaces nothing, customers get emergency backup and little else.

## Florida is the clearest case to pursue

The three Florida utilities spent $252 million in 2025. State regulators have already published much of the answer.

- FPL told commission staff in May 2026 that it [interrupted no customers for excess load](https://www.floridapsc.com/pscfiles/library/filings/2026/02858-2026/02858-2026.pdf) in 2025 in its residential or business On Call programs.
- The commission's [November 2026 review](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Review.pdf) says demand response was only partly activated because enough generation was available at the yearly peak. It also says the state would keep a reserve margin of at least 22.1% through 2035 without it.

So customers may be paying for both the backup and the plants that make it unnecessary. That is a statewide figure, and one utility's margin could be tighter. FPL [plans about 7,450 MW of batteries](https://www.psc.state.fl.us/library/FILINGS/2026/02640-2026/02640-2026.pdf) by 2035. The question for regulators is how much larger that plan would be without demand response.

## Questions a regulator or consumer advocate can ask

1. On which dates since 2019 was each program called, for how many MW and hours?
2. What was the measured response in the latest test or event, compared with the enrolled amount?
3. How much new generation or storage does the resource plan avoid because of this program?
4. If it avoids nothing, what else justifies the cost?

Michigan is another place to ask. Consumers Energy had 694 MW enrolled and used 80 MW at its 2025 peak, while [federal orders](../power-plans/FEDERAL_ORDERS.md) kept its Campbell coal plant open to meet demand.

## Limits

- The fuel estimate uses the cost of one more MWh. It leaves out start-up costs, which would raise savings, and the price drop from a large cut, which would lower them.
- The battery comparison assumes equal reliability per kW. Programs with limits on hours or customer opt-outs may count for less.
- Utilities report these figures themselves. Some of the nine wrote zero and others left the field blank. FPL's was blank in six of the seven years. The [table](demand_response.csv) counts blank years.
- Some reports are not measurements. Three FirstEnergy utilities in Ohio gave the same figure for seven years. FPL reported 539 MWh of residential savings for 2025 despite telling the commission that it interrupted no On Call homes for excess load.
- Costs include administration and, in some cases, price-based programs. They are not all payments for standby.
- Prior work found the same national gap. [ACEEE](https://www.aceee.org/blog/2017/02/demand-response-programs-can-reduce) reported in 2017 that 28 large utilities could cut about 10% of peak demand but cut about 4%. The new part is the seven-year utility list and its cost.
- We read the Florida and Duke documents through search results because the sites are blocked here. Open them before quoting. We did not find Tampa Electric's or Duke Energy Florida's call records.

## Reproduce

[demand_response.py](demand_response.py) reads PUDL's copy of EIA's annual survey (Form 861) and writes [demand_response.csv](demand_response.csv), covering the 70 utilities with 100 MW or more. [demand_response_value.py](demand_response_value.py) prints the fuel estimates from FERC Form 714. We compared the nine utilities' 2022, 2024 and 2025 entries with EIA's original files.

**Next:** open Duke Energy Florida's [May 2026 answers to commission staff](https://www.floridapsc.com/library/FILINGS/2026/02863-2026/02863-2026.pdf). Staff asked whether it interrupted any residential load management customers in 2025, but the search result cut off before the answer. Then get Tampa Electric's record, measured response, and the capacity each Florida plan credits to demand response.
