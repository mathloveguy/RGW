# China's five-year plan aims to form 30 million tonnes of abatement capacity for all non-CO₂ gases; cutting adipic acid N₂O to 30 kg a tonne could take more than that alone

25 December 2026. AI check of public documents, without independent review. Nothing has been sent to anyone.

**If "leading" means 30 kg a tonne or less, and the 30 million tonnes has to cover every tonne cut at adipic plants, most of their N₂O must already have been destroyed in 2025. Nothing we have read shows that. But capacity is not a cut: running units that already exist may count as no new capacity, and then both goals could be met. One figure is a capacity goal for 2030, the other a year's emissions (121 million tonnes of N₂O from adipic acid in the 2021 inventory); the ratio shows scale, not a shortfall.**

- **Goal 1.** The [N₂O action plan](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk03/202508/W020250829664854719353.pdf) of August 2025 says N₂O per tonne of adipic acid, nitric acid and caprolactam will keep falling and "达到国际领先水平" (reach the internationally leading level) by 2030. It gives no number (printed p. 3).
- **Goal 2.** The [climate plan for 2026–2030](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk03/202607/W020260729367834048261.pdf) of July 2026 says "形成 3000 万吨二氧化碳当量减排能力": form 30 million tonnes of CO₂e of abatement capacity, across methane, N₂O and fluorinated gases together (printed p. 5 and Box 1, p. 7). We read it as tonnes a year; the text does not say.

## The sizes

| Mt CO₂e a year, at 265 | Amount | Times goal 2 |
|---|---:|---:|
| Adipic acid N₂O in the [official inventory](HUAFENG.md#what-chinas-national-inventory-implies-for-2021), 2021 | 121 | 4.0 |
| The same factor (242 kg a tonne) at 2025 output | 165–170 | 5.5–5.7 |
| Rise in adipic N₂O, 2024 over 2019–23, [published budget](TOPDOWN.md) | 62 (55–70) | 2.1 (1.8–2.3) |
| Cut to reach 30 kg a tonne at 2025 output, [readings A and B](NATIONAL.md) | 96–168 | 3.2–5.6 |
| Same, reading C (furnaces at Chongqing work fully) | 36–71 | 1.2–2.4 |
| Cut to reach the EU benchmark, readings A and B | 113–186 | 3.8–6.2 |
| Same, reading C | 53–88 | 1.8–2.9 |

**What "leading" could mean.** The EU's [benchmark for 2026–2030](https://eur-lex.europa.eu/eli/reg_impl/2026/1412/oj) is 1.40 allowances per tonne of acid, all gases, so at most 5.3 kg of N₂O; its best tenth of plants average 0.34 (1.3 kg). China's [credited lines](CHINA_ADIPIC.md) released 2–14 kg on counted days; if the other days were vented, two of these three lines could average 27–55 kg (our estimate). [Korea's one plant](KOREA_ADIPIC.md) is on an inventory line of 3 tonnes in all for 2024. We use 30 kg as a lenient test value, our choice: 300 kg formed with 90% destroyed, the default figures in [Chongqing's guideline](ROUTES.md). A looser definition would need a smaller cut.

**If the 30 million tonnes is read as the whole yearly cut at adipic plants, reaching 30 kg a tonne needs 73–76% of the gas to have been destroyed already in 2025** (82–84% for the EU benchmark), at 2025 output and 270–300 kg formed per tonne, with the whole 30 million tonnes going to adipic acid. At the 220–257 kg some plants report, reaching 30 kg would need about 66–72% (our arithmetic; not printed by the script). The official inventory implies 10–19% for 2021 (270–300 kg formed; our inference, since the inventory does not mention destruction). At 270–300 kg our readings give 10–36% for 2025, or 57–69% in the most favorable case. If every plant formed only 220 kg, the most favorable case would be 61–73%, so its best end would fit inside the 30 million tonnes.

## What this does not show

- **Capacity is not a cut.** The plan does not define 减排能力 (abatement capacity). If existing units stood idle in 2025, running them could cut a lot and add no new capacity ([second check](TARGETS_VERIFY.md)).
- **Goal 2 may be a floor.** Box 1 ("推动形成", through major projects) is narrower than the goal on p. 5. Cuts from standards, markets or idle units may fall outside it.
- **No split by gas found.** [Q&A](https://www.mee.gov.cn/ywdt/zbft/202607/t20260729_1163115.shtml) and [graphic](https://www.mee.gov.cn/zcwj/zcjd/202607/t20260729_1163116.shtml) on the climate plan give none, nor [Vice-Minister Li Gao on 21 October](https://www.mee.gov.cn/ywdt/xwfb/202610/t20261021_1184298.shtml), which ties it to projects ("通过工程实施"). The [Q&A on the action plan](https://www.mee.gov.cn/ywdt/zbft/202508/t20250830_1126406.shtml) omits "国际领先"; it and an [expert commentary](https://www.mee.gov.cn/zcwj/zcjd/202508/t20250830_1126407.shtml) give no expected cut, plant count or definition.
- **Goal 1 has no number,** so nothing is contradicted.
- **The ministry may hold newer data.** China's next transparency report, due by 31 December 2026, should go beyond 2021.

**Worth asking:** how much of the 30 million tonnes is for adipic acid, and what intensity is leading?

## How it was checked

- **Read at the source on 25 December 2026:** the action plan; the goals, section 3 and Box 1 of the climate plan; the EU adipic row; the inventory figure.
- **Calculated:** [`targets.py`](targets.py), from [`national.py`](national.py).
- **Second check:** [TARGETS_VERIFY.md](TARGETS_VERIFY.md).
- **Not done:** a search of provincial documents for a split by gas.

**Cold read, 26 December 2026.** An AI in the role of a ministry official found no arithmetic error (the script reproduced every figure then on the page) but a title that set a capacity goal against a past year's emissions, a lead that said the goals fit "only if" most gas was already destroyed although this folder's own second check says capacity is not a cut, a test value called the "loosest" without support, and an omitted estimate (27–55 kg with uncounted days at two credited plants). All are corrected above after the lead ran the script and read the cited passages. Open, not applied: the table mixes reported, extrapolated and scenario figures in one column; the 121 million tonnes carries no uncertainty; the plan's Chinese sentence naming the gases is not quoted; and the ministry's approval in principle of the second transparency report (15 October 2026) is not mentioned. A short second AI check then found that the lead's added sentence on lower formation figures compared a threshold at 220 kg with readings at 270–300 kg (on one basis, the most favorable reading's best end fits), and that "add" and "to be built" stated as fact what the plan leaves undefined; both are corrected. The plan's text was not reopened, and the corrections made after the second check were not checked again.
