# 22 million carbon credits depend on which past years count

23 December 2026. AI check of public data, without independent review. Nothing has been sent to the company, the registry or any buyer.

**What happened.** Ascend's plant near Pensacola, Florida makes adipic acid, a nylon ingredient, and N₂O forms as a by-product. Since 2021 it has earned 22.3 million carbon credits for destroying more of it. That is the largest industrial N₂O project we found in the US registries.

**The cut from recent years is real on paper.** Reported N₂O fell from an average of 6.3 million tonnes of CO₂-equivalent a year in 2016–2020 to 1.2 million in 2022–2023. The credits, 4.7 million a year, are in line with that drop.

**But the plant had done much better before, without credits.**

| Years | N₂O reported, million tonnes CO₂e a year | Credits |
|---|---:|---|
| 2011 | 8.6 | None |
| 2012–2015 | 3.3 | None |
| 2016–2020 | 6.3 | None |
| 2022–2023 | 1.2 | 4.7 million a year |

In 2015 the plant destroyed 91% of its N₂O. By 2020 it destroyed only 70%, [according to EPA data reported in the press](https://insideclimatenews.org/news/18022022/florida-ascend-plant-super-pollutants/). The credit project began in January 2021.

**The baseline years decide most of the credits.** The [registry's US rule](https://climateactionreserve.org/wp-content/uploads/2020/10/Adipic-Acid-Production-Protocol-V1.0.pdf) compares a project with at least the five calendar years before it starts, and bars data from before 2015. We estimated how many of the 2022–2023 credits the plant would have earned under other baselines:

| Baseline | Share of the credits issued |
|---|---:|
| The plant's own 2015 rate, 91% destroyed | 18–41% |
| At least 90% destroyed, as the same registry [requires in China](https://www.climateactionreserve.org/wp-content/uploads/2024/12/ENG_China_Adipic_Acid_Production_V1.0_12.6.2024.pdf) | 23–49% |
| Average reported emissions in 2012–2015 | about 45% |

So roughly half or fewer would have been issued in each case.

**What this does not show.** It does not show that anyone broke the rules or let the equipment slip to earn credits. We do not know why emissions were high in 2011, or why performance fell after 2015. Changes in production may explain part of it. Without credits, the plant might also have stayed at its 2020 level. In that case the credits reflect real extra cuts.

## What to ask

1. **Climate Action Reserve:** Will the US rule adopt the 90% floor already used in China, or count a plant's best past year? What baseline rate was approved for this project (CAR1480)?
2. **Companies that bought these credits:** Ask for the approved baseline and the plant's yearly destruction rates since 2011. About 9.5 million credits had been used by June 2026, leaving 12.8 million.
3. **Ascend:** What destruction rate will the plant commit to after the credits end, in about 2031?

## How it was checked

[`adipic_baseline.py`](adipic_baseline.py) uses the emissions and credits in [n2o_plants.csv](n2o_plants.csv). See the [main note](README.md#how-it-was-checked) for their sources.

- **Main assumption.** The N₂O formed before treatment is not public for 2022–2023. The ranges use the 86,000–132,000 tonnes implied by the four years with a published destruction rate: 2015, 2018, 2020 and 2021.
- **CO₂ equivalence.** The registry [switched from 298 to 265](https://www.climateactionreserve.org/wp-content/uploads/2022/07/2022-GWP-Update-Memo_07.13.22.pdf) in July 2022. We use 265. At 298, the three shares become 20–47%, 26–55% and 51%.
- **Not opened.** The rule, the press article and the registry's project files were read only as search results, because those sites are blocked here. The approved baseline rate would settle most of the uncertainty.
