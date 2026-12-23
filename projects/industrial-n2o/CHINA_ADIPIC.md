# China's first nylon N₂O credits: 13 tonnes destroyed per credit, but untreated days matter most

23 December 2026. AI check of public documents, without independent review. Nothing has been sent to any company, registry or regulator.

On 15 December 2026 the Climate Action Reserve issued its first credits in China: 1.08 million, for three adipic acid plants that destroy N₂O. The project developer, ClimeCo, [announced them](https://www.prnewswire.com/news-releases/climeco-cuts-superpollutant-emissions-at-the-source-with-companys-first-carbon-projects-in-china-302970979.html) two days later. We read the verification reports.

**1. The cut is far larger than the credits.** The three plants destroyed 54,000 tonnes of N₂O on counted days, equal to 14.3 million tonnes of CO₂, in five to eight months. That is 13 tonnes for every credit. The reports say none of these lines had treatment before. The [rule for China](https://www.climateactionreserve.org/wp-content/uploads/2024/12/ENG_China_Adipic_Acid_Production_V1.0_12.6.2024.pdf) still assumes that 90% would have been destroyed anyway, and credits only what goes beyond that. The same registry's US rule let [a Florida plant](ADIPIC_BASELINE.md) count from 80.54%.

**2. Days without treatment decide the yearly total.** On counted days, two plants destroyed 99% and released under 2 kg of N₂O per tonne of product. But at Shenma, venting on other days could raise the average to about 27–30 kg. Every 1% of output released untreated adds 2–3 kg.

| Plant | Days in period | Days below 90% destroyed | Destroyed on counted days | N₂O released, kg per tonne of product | Same, with days not counted (estimate) |
|---|---:|---:|---:|---:|---:|
| Haoyuan line 1, Fuyang | 156 | 1 | 99.2% | 1.9 | 3 |
| Shenma lines 3–4, Pingdingshan | 159 | 18 | 99.3% | 1.8 | 27–30 |
| Zhonghao line 1, Tangshan | 234 | 35 | 95.4% | 13.5 | 29–55 |

Without treatment, the plants would release 220–291 kg per tonne.

**3. The rule barely rewards fixing this.** A day below 90% earns no credits, and nothing is deducted. At Zhonghao, an average day without treatment would release about 36,000 tonnes of CO₂-equivalent and cost the project about 1,950 credits. Over the period, the uncounted days at the three plants may have released 0.8–1.7 million tonnes in total. The reports do not state the amount.

## Why this matters now

China plans to bring N₂O per tonne of adipic acid down to leading international levels [by 2030](https://www.mee.gov.cn/ywdt/zbft/202508/t20250830_1126406.shtml), and intends to write emission and monitoring standards. A national [technical guideline](https://openstd.samr.gov.cn/bzgk/std/nd?no=2984) takes effect on 1 May 2027. These plants show what a limit could require. It should cover the whole year, including days when the equipment is off. A limit of 5 kg would allow only about 1% of output to go untreated.

Credits stop once destroying N₂O becomes a legal duty. Earlier Chinese projects lost their reason to run when [credit sales ended](README.md), so a legal limit is what would make this cut last. The verification reports say no law requires treatment. They do not mention the 2025 plan or the guideline.

## What to ask

1. **China's environment ministry and standard writers:** Will the limit be a yearly average that includes venting and shutdowns?
2. **Climate Action Reserve:** Will reports state how much N₂O was released on days not counted? Could a project below a set share of treated days lose credits?
3. **ClimeCo:** What caused 16 days in a row below 90% at Zhonghao in December 2025, and 12 days of venting at Shenma in October?
4. **Buyers of these credits:** Do Shenma's lines 1 and 2, which are outside the project, destroy their N₂O? What happens when the credits end?
5. **Satellite teams:** Can they observe the three sites? [Recent work](https://arxiv.org/abs/2610.07542) measured 2 to 56 tonnes of N₂O an hour at three other Chinese sites. These plants would release about 4–6 tonnes an hour untreated, and far less than 1 when treated. So a clear pass could show whether the equipment is running.

**Two gaps in the public papers**
- Three venting days are not on the lists of days below 90%: 27 October and 3 November at Shenma, and 27 September at Haoyuan. At most this affects about 7,000 credits.
- Credits are capped at past production. The December 2024 rule sets the cap from the two highest months in five years. Haoyuan's papers give only its design capacity of 160,000 tonnes. The verifier cites a November 2026 update to the rule, which we could not find and which may allow this.

## How it was checked

[`china_adipic.py`](china_adipic.py) reproduces the figures from [`china_adipic.csv`](china_adipic.csv), copied from the project data reports for [Zhonghao](https://thereserve2.apx.com/mymodule/reg/prjView.asp?id1=2050), [Shenma](https://thereserve2.apx.com/mymodule/reg/prjView.asp?id1=2059) and [Haoyuan](https://thereserve2.apx.com/mymodule/reg/prjView.asp?id1=2062). Credits match the registry's list of 23 December 2026. Baselines equal 10% of the N₂O formed, as the rule requires.

- **Days not counted.** The low estimate assumes normal output during the listed venting times only. The high one assumes that all N₂O escaped on every day below 90%. Output may have been lower at those times. Zhonghao's report does not make clear whether its 1,266 tonnes already include some venting.
- **What caused the cut.** The equipment started 5–16 months before the first counted day. We did not test whether the plants would have installed it without credits.
- **Read only in search results:** the Chinese plan, the guideline's title and dates, ClimeCo's announcement and the satellite paper.
