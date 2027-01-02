# Where will 2027 decisions fix the most coal-power CO2?

Written 2 January 2027 from public pages, then corrected after a [second AI check](CHECK.md). No expert review. Inputs are in [decisions.csv](decisions.csv), sources in [sources.csv](sources.csv) and the arithmetic in [tonnes.py](tonnes.py).

**The most tonnes sit with decisions in China and India. Korea's 12th Basic Plan has the clearest 2027 window.** India's state electricity regulators are the most open route we found in a high-tonnage country. They hear coal contracts case by case, accept written evidence and have refused one. The only case we found listed for 2027, in Madhya Pradesh, follows an order that already approved the amount, though not the bid documents that set supply dates.

**Our US coal work concerns a small share of the problem, though not a trivial one.** The United States produced about 7% of the world's coal power in 2025 (derived: 739 of 10,476 TWh, [Ember](https://ember-energy.org/latest-insights/global-electricity-review-2026/2025-in-review/)) and has 8.5% of coal capacity (derived from [Global Energy Monitor](https://globalenergymonitor.org/sites/default/files/2026-05/GEM-Boom-and-Bust-Coal-2026.pdf)). China produced 55% (stated) and India about 14% (derived). Yet closing dates moved by US utilities and states rank fifth here by annual tonnes, above India's planned plants. They drop in the Gt column mainly because we assume each date moves by three years.

## The decisions

Tags: (s) stated by a source, (d) derived, (a) assumed. We measured nothing ourselves. All Mt and Gt figures are derived, and every Gt figure rests on at least one assumption.

- Mt a year = GW × capacity factor × 8.76 × tonnes of CO2 per MWh. Example, India's planned plants: 24.0 (s) × 0.61 (s) × 8.76 × 0.90 (a) = 116 Mt.
- Gt to 2040 = Mt a year × running years ÷ 1,000. For the same row: 116 × 9 (a) = 1.04 Gt.

**The Gt column shows exposure, not what a decision can change.** It counts gross emissions from the plants or hours concerned. Other coal partly replaces a cancelled plant, so the net effect is usually smaller. Read figures to within a factor of two or three. Rows overlap, so do not add them.

| Decision and who takes it | 2027 timing | GW | Mt/yr | Gt to 2040 | Can outsiders comment? |
|---|---|---:|---:|---:|---|
| **China**: contract volumes and capacity payments (national planners) | Rules for 2028, late 2027 (a) | 360 TWh (a) | 306 | 4.0 | When drafts are published; Chinese |
| **China**: new permits, and permitted units not yet started (provinces) | All year | 90 (a) | 281 | 3.1 | No route found |
| **India**: raise the 97 GW coal target (central authority, ministry) | No date found | 47 (d) | 227 | 1.8 | On draft plans; English; none open |
| **Korea**: yearly coal output, closing dates, reserve (ministry) | Draft promised for January | 39.5 (s) | 143 | 1.4 | **Yes**, hearing and impact assessment; Korean |
| **India**: coal at the planning stage; state regulators rule on part of it | Case by case; one hearing listed for 19 January, need already approved | 24 (s) | 116 | 1.0 | **Yes**, on state petitions |
| **Indonesia**: coal plants built for industry (president) | No date found | 10.7 (s) | 66 | 0.7 | Consultation held November 2025 |
| **Japan**: free carbon allowances; old units after 2030 (METI) | No date found | 16 (d) | 67 | 0.7 | Comment portal; Japanese |
| **Poland**: speed of decline, no end date | None found | 27 (s) | 82 | 0.5 | No route found |
| **Turkey**: coal price guarantee after 2030 | No date found | 10 (a) | 46 | 0.5 | Project reviews and courts |
| **Kazakhstan**: national coal project | Contracts through 2027 (a) | 6.9 (s) | 36 | 0.4 | No route found |
| **South Africa**: five old stations after March 2030 (Eskom) | Under review in November; outcome not found | 8 (a) | 37 | 0.4 | No route found; English |
| **US**: dates moved by utilities and states | Case by case | 31 (d) | 122 | 0.4 | Yes |
| **Indonesia**: unbuilt coal in the grid plan (PLN) | No date found | 4.4 (d) | 24 | 0.2 | No route found |
| **Germany**: end lignite in 2035, not 2038 | Late spring or early summer | 14 (s) | 69 | 0.2 | No route found |
| **Vietnam**: revised power plan (prime minister) | Draft out 25 November 2026 | 3.8 (s) | 18 | 0.2 | Consultation; may have closed |
| **Pakistan**: switch imported-coal plants to Thar lignite | No date found | 4.6 (s, mostly from a search excerpt) | 16 | 0.2 | Not confirmed |
| **Bangladesh**: power plan to 2050 | No date found | 4.0 (s) | 16 | 0.1 | Not confirmed |
| **Philippines**: exemptions from the coal moratorium | All year (a) | 2.4 (s) | 12 | 0.1 | Not confirmed |
| **US**: federal orders keeping units open | Expire February to March; renewable | 6.9 (d) | 30 | 0.1 | Rehearing and courts |
| **Australia**: Eraring beyond April 2029 (owner) | No date found | 2.9 (s) | 13 | 0.04 | On system plans |
| *Net, not comparable with the rows above:* **India**, minimum running level, 55% to 40% (central and state regulators) | No date found | 125 TWh (s) | 96 avoided | 1.3 avoided | On draft rules; English; none open |

The CSV adds each row's likely alternative, deadline and missing evidence.

## What the table does not show

- **China's main plans are already out.** The [energy plan for 2026–2030](https://energyandcleanair.org/chinas-new-energy-plan-leaves-emissions-loose/) repeats that coal use should peak in the period but sets no numerical cap on coal power (s). Yearly rules and provincial permits remain.
- **More Chinese plants do not mean equally more CO2.** If all 274 GW in the pipeline were built and output stayed flat, average use would fall to about 42% (s).
- **India's rows overlap.** The 24 GW is [candidate capacity "at various stages of planning"](https://pib.gov.in/PressReleasePage.aspx?PRID=2225430), not a count of state tenders. It largely overlaps the target row.
- **India's target is moving up.** The central authority's head said in October that 97 GW may become 105 or even 150 GW (s). Its [national plan](../india/NATIONAL_TARGET.md) takes most coal as given and does not settle that need.
- **Vietnam's draft changes less than its row suggests.** It raises the 2030 coal ceiling by about 1.3 GW (d).

## Rankings

**By annual tonnes (gross):** China's contract rules, China's permits, India's target, Korea, US utility and state dates, India's planned plants.

**By openness:** US federal orders and India's state cases score 4 of 4. US state cases score 3. Korea, Vietnam, South Africa, Turkey, the Philippines, Australia and India's two national decisions score 2. All others score 0 or 1. One point each goes for a comment route, a decision likely in 2027, use of English, and a past challenge followed by a refusal or reversal. These are our judgments. India's 4 is soft, with one refusal and no confirmed case where need is still undecided. Data access is not scored.

**By size of one case:** 1.3 GW of Indian coal not contracted is about 56 Mt. A 1 GW US plant closed two years earlier is about 8 Mt.

## Five questions worth a desk study

"One case" is an assumed example an outsider could address, not a forecast. We give no odds of success.

1. **India: which states are contracting more coal than the central authority says they need?** The separate [Indian study](../india/README.md) takes this up.
   *Why:* Rajasthan's regulator refused 3.2 GW in November 2025 and rejected a review in May 2026. The outside group [Prayas](https://energy.prayaspune.org/our-work/policy-regulatory-engagements/submission-to-rerc-regarding-ruvitl-procurement) had filed evidence. One case: the 1.3 GW above the authority's estimate of 1.9 GW, 56 Mt to 2040.
   *Against:* The [main stated ground](https://solarquarter.com/2026/05/19/rerc-rejects-ruvitl-review-plea-on-3200-mw-coal-based-rtc-power-procurement-in-rajasthan/) was the authority's own lower figure, not Prayas's case. The opening has narrowed: Bihar and Assam were cleared, [Uttar Pradesh's 1.5 GW was approved](https://www.orfonline.org/research/energy-news-monitor-volume-xxii-issue-39), and Madhya Pradesh's 3.2 GW is awarded to [Torrent](https://powerline.net.in/2025/09/02/torrent-power-secures-loa-for-1600-mw-coal-based-thermal-power-project-in-madhya-pradesh/) and [Adani](https://www.adani.com/newsroom/media-releases/adani-power-secures-loa-for-total-1600-mw-capacity-from-mppmcl), with no final tariff order found.

2. **Korea: how much coal may the remaining plants burn each year?**
   *Why:* The roadmap sets closing periods, and we found no yearly limit. With the same dates, the [Korean note](../korea/README.md) gets from about 0.9 to 1.8 Gt in 2027–2040, depending on how hard plants run. A hearing must follow the draft. One case: 5 GW closed two years earlier, 36 Mt.
   *Against:* Fuel prices, demand and nuclear output may matter more than the plan. Hearings come late.

3. **India: what does running coal units at 40% really cost, and where would it absorb the most solar?**
   *Why:* One [Indian study](https://cdn.cseindia.org/attachments/0.10239500_1787220412_flex-to-fix-report-final-optimised.pdf) puts the net gain at 92–101 Mt a year (s). One case: a tenth of that for five years, 48 Mt net.
   *Against:* The central authority uses plant data outsiders cannot see. Batteries may absorb the same solar first.

4. **China: in which provinces did contracted coal run while wind and solar were curtailed?**
   *Why:* Most tonnes, and drafts are sometimes opened for comment. We claim no movable tonnes.
   *Against:* We found no case of outside comment changing a rule. The last carbon-market window lasted [nine days](https://en.sxcoal.com/news/detail/2082276972573175809) (d).

5. **South Africa: is each of the five old stations needed after 2030?**
   *Why:* Eskom [promised an evidence-based decision](https://techcentral.co.za/eskom-to-decide-fate-of-older-coal-stations-by-september/280540/) by September and reported a 6 GW surplus (s). One case: 1.6 GW closed two years earlier, 15 Mt.
   *Against:* The decision may already be made, no comment route was found, and past blackouts favor delay.

**Left out:** Indonesia's industrial coal plants. Tonnes are large, but data are poor and no consultation is open.

## Weakest inputs

- **CO2 per MWh** is assumed for every country except Korea, Indonesia's industrial plants and India's running-level row.
- **China's 360 TWh** is half of a doubled six-month estimate that includes unreported curtailment. Not all could have displaced coal (s).
- **Running years** are assumed almost everywhere and drive the Gt column.
- **India's 47 GW** uses the midpoint of a spoken range and assumes it is counted from March 2023. An earlier version said 53 GW and 257 Mt, which counted about 6 GW twice. The row leaves out plants already awarded. Adding the 22 GW awarded but not started would give about 70 GW and 335 Mt a year, above China's contract rules.
- **Turkey's 10 GW** is a guess.
- **South Africa's 8 GW** comes from a parliamentary question about all coal due to close by 2030, not the five stations.
- **"No route found"** means a short search found none. India's environmental hearings and the EU carbon-market review were not examined.

Could not open: IEA Coal 2026, Carbon Brief on China's coal plan, EIA's retirement page, and several Indian and South African news pages. The sources file marks rows that rest on a search excerpt.

**Next step:** read Korea's draft when it appears, looking first for yearly coal output. For India, look for a petition where need is still undecided, starting with Gujarat's planned 4,000 MW tender ([Indian study](../india/README.md)). Check whether Eskom has published its review.
