# Under China's 2025–2026 launch-phase rule, a cement line or smelter at the sector balance value gains only about 0.15 allowance per tonne it cuts

25 December 2026. Prepared and checked by AI sessions. **No human expert has reviewed it and it has not been sent to anyone.** It concerns this year's carbon-market reward at unchanged output, not fuel savings, other policies or expected future rules.

## What the rule says

Clauses are from the [September 2026 plan](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk03/202609/W020260903551498752549.pdf), which says the industrial method is unchanged from 2025.

- **§3(二)1:** A = E × (1 + α). Allowances A follow the plant's own verified emissions E for the same year.
- **§3(二)2, Table 3:** α = 0.15X for |X| < 20%, and ±0.03 beyond. X is how far the plant's intensity is below the sector balance value.
- **§3(二)3:** steel's X uses only ironmaking and sintering; E is the whole firm.
- **§3(三)1(1), (9):** a power unit with more than 20% of its heat from biomass, or from green hydrogen or ammonia, gets A = E.

**This is a stated launch-phase choice.** The [2025 explanatory note](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202509/W020250930578708018273.pdf) says the limits keep surplus and shortfall rates in a small range, "实现稳起步、稳运行" (for a steady start and steady running). The coefficient expresses how advanced a plant's intensity control is, and cleaner plants do get higher surplus **rates** up to the limit.

## Three formulas

Let r be intensity divided by the balance value. Reward means the gain in allowances minus emissions per tonne cut.

1. **Cement and aluminium, inside the band:** reward = **0.15(2r − 1)**. Beyond r = 0.8 it is **−0.03**; beyond r = 1.2, +0.03.
2. **Any rule A = E(1 + α) with |α| ≤ c, for a cut of a fraction f:** average reward **≤ c(2 − f)/f**. With c = 0.03: at most 0.09 for halving emissions and 0.037 for a 90% cut. It holds even if the balance value moves.
3. **Steel:** reward = **0.15[m·r/k − (1 − r)]**, where k is the two processes' share of the firm's emissions (about 0.44, our estimate) and m the share of the cut that appears in them. With m = 0 and r = 1, it is zero.

| r (1 = balance value) | Reward now, allowances per tonne | Yuan at 88.88 [S] | With the change in fix 1, λ = 0.15 |
|---:|---:|---:|---:|
| 1.10 | 0.18 | 16 | 0.15 |
| 1.00 | 0.15 | 13 | 0.15 |
| 0.90 | 0.12 | 11 | 0.15 |
| below 0.80 | −0.03 | −3 | 0.15 |

An allocation fixed in advance of the plant's emissions, such as a benchmark times output, would give 1.

## What this does not show

- **Most power-sector cuts earn the full price,** since power uses output benchmarks. Power was 5.3 of the market's 8.2 Gt in 2024. Exceptions include special-case units, gas units in shortfall and firms at the 20% shortfall cap.
- **The reversal may apply to few plants.** On a regional sample [S], cement kilns sit near r = 1.0–1.1. We do not know the spread of steel intensities.
- **The design is transitional.** The ministry says it will [tighten step by step](https://www.mee.gov.cn/ywdt/zbft/202511/t20251119_1134197.shtml) (逐步适度收紧配额), [optimise allocation against advanced levels](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk13/202612/t20261218_1190114.html) (对标行业先进水平) and raise the paid share. A plain benchmark or auctioning could remove much of the problem. Firms may already be investing in expectation.
- **We estimate no avoided emissions.** The three sectors' 2,888 Mt are emissions covered, not avoidable.

## Three small changes and their costs

**1. Divide by the plant's own intensity and drop the ±3% limits** (X = (balance value − I)/I; α = λX). Then A = E + λ(BP·Q − E), with Q output and BP the balance value, and the reward is λ everywhere. At λ = 0.15 this **levels** the reward but does not raise its average; plants above the balance value earn less per tonne than now. A stronger signal needs a higher λ. Costs: the cleanest plants get much larger surpluses (15% of emissions at r = 0.5, against 3%); very high emitters face larger shortfalls (4.3% at r = 1.4, against 3%); clean plants gain more from extra output; and a balance value announced in advance would not balance the sector exactly.

**2. Use one boundary for steel's intensity and its allowances,** per tonne of crude steel. Cost: more data to verify, a loss for mills with more iron per tonne of steel, and rules so that buying in coke, lime or pellets does not pay. Changing only the denominator, with the same two processes on top, would by our algebra still leave other cuts unrewarded.

**3. Let co-firing units take the higher of verified emissions and the benchmark amount.** Cost: more free allowances, on fuel shares the [ministry calls hard to verify](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202607/W020260727570785615470.pdf) (难以核查). A safer version freezes the surplus at its 20% level.

At present, a unit with a surplus loses it on crossing 20% (about 0.43 million allowances a year in our 600 MW benchmark example); a unit in shortfall gains.

## What is and is not new

**Not new** ([earlier work](PRIOR_WORK.md)): the rules; that allocation tied to own emissions weakens incentives; capture not being deductible; a proposed crude-steel denominator. **Not found in our searches:** formula 1 with its reversal, the bound, the near-zero reward for other steel cuts, and the loss at 20%. Specialists may well know them.

## How it was checked

We read the plan and the linked ministry documents. One AI session derived the results and a second re-derived them; [`incentives.py`](../incentives.py) reproduces the numbers (`python3 -I incentives.py`). The price, the cement sample and the iron output behind k are from search results. [Full algebra and limits](../INCENTIVES.md).
