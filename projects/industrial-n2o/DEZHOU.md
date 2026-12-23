# A listed Chinese company should report its N₂O separately: it may be half its emissions

23 December 2026. AI check of public documents, without independent review. Nothing has been sent to the company, its investors or a regulator.

**Hualu Hengsheng's climate figures do not show how much N₂O its Dezhou plant releases.** The company (Shanghai: 600426) can make 526,600 tonnes a year of adipic acid, a nylon ingredient. For 2025 it reported 50.3 million tonnes of CO₂e in direct emissions from its two sites, in one figure. A [satellite study](https://arxiv.org/html/2610.07542) measured about 19.6 tonnes of N₂O an hour at Dezhou's adipic acid site in August 2026. If that held all year, it would equal about 46 million tonnes of CO₂e.

**The evidence here is stronger than for [Chongqing](CHONGQING.md).** A second instrument found almost the same rate, 19.2 tonnes an hour, averaged over four days between June 2025 and May 2026.

| | N₂O, thousand tonnes a year | Million tonnes CO₂e |
|---|---:|---:|
| Satellite rate, if constant all year | 172 (155–186) | 46 (41–49) |
| Formed at full output (estimate) | 116–153 | 31–41 |
| Recovered and sold as laughing gas in 2025, company figure | 21 | 5.4 |
| Left to release at full output (estimate) | 95–133 | 25–35 |

- **N₂O could be about half of the reported total,** or more, if the company counts it in full. If it does not, the total is too low. The report extracts we found do not say which.
- **Recovery covers only 13–18% of what full output would form.** It is also not the same as destruction. Much laughing gas reaches the air when it is used, so counting it all as a cut may overstate the benefit.
- **The company could earn credits for real treatment.** Shandong has no regional carbon market, so the barrier that applies in Chongqing does not apply here. The [rule used by three other Chinese plants](CHINA_ADIPIC.md) pays only for destruction above 90%.

## The satellite rates look somewhat high

At both sites, the main satellite figure is about 12% above the most N₂O the plant should form at full output. At these rates all year, the two sites would release 0.66 million tonnes, but could form at most about 0.59. The low ends add up to 0.47, which fits.

So the finding of little treatment holds up, but the yearly totals should be treated as upper estimates. Higher output than the stated capacity, or more N₂O per tonne, could also explain the gap.

## What to ask

1. **Hualu Hengsheng and its investors:** How many tonnes of N₂O did Dezhou release in 2025? Is it in the 50.3 million tonnes? What share of the exhaust gas goes to the laughing gas unit, and what happens to the rest?
2. **Shandong's environment bureau:** Has the plant's N₂O been measured, and will it have to meet the planned national limit?
3. **The study's authors:** Can the rates be checked against output on those days?

## How it was checked

- **Read directly:** the satellite study.
- **Read only in search results:** the company's [2025 climate and governance report](https://stock.stockstar.com/notice/SN2026033000028161.shtml) (direct emissions, total and N₂O recovered) and its [capacity](https://static.cninfo.com.cn/finalpage/2025-08-23/1224557672.PDF). The report may include a breakdown that the extracts left out. Read it before contacting the company.
- **Calculated:** [`dezhou.py`](dezhou.py). N₂O formed uses 220–291 kg per tonne of product, from three other Chinese plants. CO₂ equivalents use 265, the factor the company used.
- **Assumed:** the study names the city, not the company. We know of no other adipic acid plant in Dezhou. The recovery figure covers both company sites.
