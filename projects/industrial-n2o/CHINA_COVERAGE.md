# When does 90% treatment mean 90% of the gas?

An efficient unit can treat only part of a plant's gas. Compare the gas entering the equipment with **all N₂O formed during production**, including bypass and downtime.

## Three different denominators

China's [official standards register](https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=23143C5DDE4A94D4EC5D83CB13650BC5) lists GB/T 48419-2026 as a recommended technical guideline published 30 October 2026, effective 1 May 2027. A [participating university](https://cre.ucas.edu.cn/index.php/zh-CN/xyxw/12297-2026-11-06-00-47-58) describes its scope. The following clause details come from an [unofficial transcription](https://www.998pdf.com/84492.html). Check them against an authenticated copy before relying on the wording.

- **Catalytic decomposition.** Clauses 5.1.2.5 and 7.3 refer to 90% and average rates over effective operating hours, days and months. The annual formula appears to average each level equally. Two effective hours with 1 and 9 tonnes entering, at 100% and 80% destruction respectively, average 90% by time and 82% by mass. This discrepancy requires no downtime.
- **Recovery.** Clauses 5.2.2.9 and 7.4 compare product to gas entering the recovery unit. The [Dezhou example](DEZHOU.md) shows why the share routed to the unit matters. Recovered product may later release N₂O.
- **Credits.** The [Climate Action Reserve protocol](https://www.climateactionreserve.org/wp-content/uploads/2024/12/ENG_China_Adipic_Acid_Production_V1.0_12.6.2024.pdf), sections 5 and 7, addresses untreated gas, bypass and monitoring. Its credit baseline is at least 90% destruction. A day below the threshold does not earn credits. Absence from the credit calculation does not demonstrate absence of monitoring.

Clause 7.2 also appears to compare monitored inlet and outlet mass with electricity and steam adjustments. Its inlet is a different baseline from the crediting threshold. The text found does not establish a binding annual plant-wide requirement or decide project eligibility.

## What the missing production days could change

Use the [three project reports](CHINA_ADIPIC.md#how-it-was-checked). Let F denote gas formed on counted days (our assumption about what the reports cover; see the [plant note](CHINA_ADIPIC.md)), L the residual assigned to those days and U additional gas fully vented on excluded days. Destruction over **all** gas equals (F − L)/(F + U). It reaches 90% when U = (F − L)/0.9 − F.

| Project | Counted-day destruction | Excluded days | Fully vented gas that leaves 90% overall | Average per excluded day relative to a counted day | Overall at equal daily formation and full venting on excluded days |
|---|---:|---:|---:|---:|---:|
| Zhonghao | 95.36% | 35 | 1,627 t | 33.9% | 81.10% |
| Shenma | 99.28% | 18 | 1,361 t | 80.7% | 88.04% |
| Haoyuan | 99.16% | 1 | 1,533 t | 1,577% | 98.52% |

These are sensitivities over each reported period. Actual excluded-day output and partial treatment are unknown. If some of Zhonghao's 1,266 tonnes already includes bypass, adding that gas again would double count it. Use physical residual tonnes, keeping project electricity and steam adjustments separate. At Haoyuan the modeled threshold exceeds 15 times a typical day's formation, so one ordinary untreated day would not reverse the result.

Run `python3 china_adipic.py` with pandas for the table. [Data](china_adipic.csv) · [Calculation](china_adipic.py). The next useful check is a daily mass balance with gas formed, routed, bypassed, destroyed, recovered and vented, including days with zero credits. AI calculation and separate arithmetic check, 23 December 2026.
