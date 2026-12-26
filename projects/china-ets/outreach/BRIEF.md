# Under China's 2025–2026 launch-phase rule, a cement line or smelter at the sector balance value gains only about 0.15 allowance per tonne cut from its verified emissions

25 December 2026, revised the same day after a [hostile review](REVIEW.md). On 26 December a specialist-style AI read added the aluminium note under formula 1, and a second AI check brought changes 2 and 3 into line with the [comment](../COMMENT.md). Prepared and checked by AI sessions. **No human expert has reviewed it and it has not been sent to anyone.** It concerns this year's carbon-market reward at unchanged output, not fuel savings, reputation, other policies or expected future rules.

## What the rule says

Clauses are from the [September 2026 plan](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk03/202609/W020260903551498752549.pdf), which says the industrial method is unchanged from 2025.

- **§3(二)1:** A = E × (1 + α). Allowances A follow the plant's own verified emissions E for the same year ("根据当年度核查结果确定").
- **§3(二)2, Table 3:** α = 0.15X for |X| < 20%, and ±0.03 beyond. X is how far the plant's intensity is below the sector balance value, which is worked out after the year so that the sector's allowances equal its emissions.
- **§3(二)3:** steel's X uses only ironmaking and sintering; E is the whole firm.
- **§3(三)1(1), (9):** a power unit with more than 20% of its heat from biomass, or from green hydrogen or ammonia, gets A = E.

**This is a stated launch-phase choice.** The ministry [said in March 2025](https://www.mee.gov.cn/ywdt/zbft/202503/t20250326_1104767.shtml) that limits on the coefficient would keep every firm's surplus or shortfall small ("将所有企业配额盈缺率控制在较小范围内"), and later that this serves "[稳起步、稳运行](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202509/W020250930578708018273.pdf)" (a steady start and steady running). Cleaner plants do get higher surplus **rates**, up to the limit.

## Three formulas

Let r be intensity divided by the balance value. Reward means the gain in allowances minus emissions per tonne cut. The balance value is held fixed, which fits a plant with a small share of its sector. In fact it is worked out after the year so that the sector's allowances equal its emissions, so the sector as a whole gains no net allowances however much it cuts ([why](../../ALLOCATION_RULES.md#a-balance-value-computed-from-the-sectors-own-emissions-pays-a-large-plant-less)).

1. **Cement and aluminium, inside the band:** reward = **0.15(2r − 1)**. If every line is inside the band, the emission-weighted average is 0.15, whatever the spread. Beyond r = 0.8 it is **−0.03**; beyond r = 1.2, +0.03.

   **For aluminium, formula 1 pays only for cuts in anode carbon.** The accounting guideline counts the two perfluorocarbons as output times a fixed factor, so cutting them changes no reported tonne and earns nothing, and purchased electricity is outside the market ([PFC note](../../potent-gases/ALUMINIUM_PFC.md)).
2. **Any rule A = E(1 + α) with |α| ≤ c, for a cut of a fraction f:** average reward **≤ c(2 − f)/f**. With c = 0.03, halving emissions earns at most 0.09 per tonne from any start, and 0.03 from the balance value.
3. **Steel:** reward = **0.15[m·r/k − (1 − r)]**, where k is the two processes' share of the firm's emissions (about 0.44, our estimate) and m the share of the cut that appears in them. With m = 0 and r = 1, it is zero.

| r (1 = balance value) | Reward now, allowances per tonne | Yuan at 88.88 [S] |
|---:|---:|---:|
| 1.10 | 0.18 | 16 |
| 1.00 | 0.15 | 13 |
| 0.90 | 0.12 | 11 |
| below 0.80 | −0.03 | −3 |

At the same output, a benchmark times output would give 1.

## What this does not show

- **Most power-sector cuts earn the full price,** since power uses output benchmarks. Power was 5.3 of the market's 8.2 Gt in 2024. Exceptions include special-case units, gas units in shortfall and firms at the 20% shortfall cap.
- **The reversal may apply to few plants.** We found no published spread of intensities.
- **The design is due to change.** The [2025 work plan](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk03/202503/W020250326367625819894.pdf) promises, from 2027, allocation set against advanced levels ("对标行业先进水平") and a gradually tightening sector total. The August 2025 opinions of the two central offices also call for caps by 2027 in sectors with stable emissions and for a rising paid share. A plain benchmark would remove the problem. Tightening alone would not: scaling these allowances down by 5% raises the reward at r = 1 only from 0.15 to about 0.19.
- **We estimate no avoided emissions.** The three sectors' 2,888 Mt are emissions covered, not avoidable.

## What could change, and the costs

**1. Publish the spread first:** the share of emissions by X and at the ±3% limits. It decides whether the rest matters, and which remedy can work. For one formula applied to every plant under a ±3% limit, the average reward cannot exceed about 0.8 × 3% ÷ the spread ([proof](../../ALLOCATION_RULES.md), assuming a bell-shaped spread): 0.24 if intensities have a standard deviation of 10% of the balance value, 0.12 at 20%. Where plants are alike, a larger coefficient inside the present limit would raise the average reward; where they differ widely, only a wider limit can.

**2. Add weight to an output benchmark:** A = (1 − λ)E + λ·BP·Q, with Q output and BP the balance value. The reward is λ everywhere. λ = 0.15 is close to today's rule, so the gain comes from raising it. The end point should be λ = 1, with the yearly values published in advance. Costs: the ±3% limits must widen; the cleanest plants get larger surpluses (15% of emissions at r = 0.5, against 3%); and under-reporting a tonne pays more, by the same λ. **Within ±3%,** 0.2X over ±15% would give 0.20 at r = 1, but nearly nothing to more plants at the edges.

**3. Use one boundary for steel's intensity and its allowances.** Annex Table 2-2 already collects whole-firm emissions and crude-steel output. Cost: losses for some mills, and rules so that buying in coke, lime or pellets does not pay.

**4. Let co-firing units keep their 20% surplus above 20%.** The ministry [presents equal allocation as support](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202607/W020260727570785615470.pdf) and calls high shares hard to verify (难以核查). It does help a unit in shortfall, but one with a surplus loses it (about 0.43 million allowances a year in our 600 MW example at the benchmark).

## What is and is not new

**Not new** ([earlier work](PRIOR_WORK.md)): the rules; that allocation tied to own emissions weakens incentives; a proposed crude-steel denominator. **Not found in our searches:** formula 1 with its reversal, the bound, the near-zero reward for other steel cuts, and the loss at 20%. Specialists may well know them.

## How it was checked

We read the plan and the linked ministry documents. One AI session derived the results, a second re-derived them and a third reviewed this brief; [`incentives.py`](../incentives.py) reproduces the main numbers (`python3 -I incentives.py`), the review shows the 0.19 and the 0.15 average, and [`allocation_rules.py`](../../allocation_rules.py) gives the 0.24 and 0.12. The price and the iron output behind k are from search results [S]. [Full algebra and limits](../INCENTIVES.md).
