# Under China's 2025–2026 rule, a cement line or smelter at the sector balance value keeps about 0.15 allowance per tonne cut at unchanged output; a steel works there keeps from nothing to about 0.34, depending on where it cuts

25 December 2026, corrected on 26 December after a cold read. AI check of public documents by two sessions, without independent expert review. Nothing has been sent to anyone. **[S] means read only in search results.**

**The 2026 rule for these three sectors gives allowances equal to a plant's own emissions, plus or minus at most 3%.** So a cut also removes most of the matching allowances. A cement line within 10% of the sector's balance value (行业平衡值) keeps 0.12–0.18 allowance per tonne cut at unchanged output, worth 11–16 yuan at today's price of about 89 [S]. An output benchmark would leave one whole allowance. Both rules give more allowances for more output, so neither rewards producing less at the balance value. For aluminium the rule rewards only cuts in anode carbon: the perfluorocarbon charge is a fixed factor, and purchased electricity is outside the market. Beyond 20% better than the balance value the formula slightly penalises further cuts. The three sectors emitted 2,888 Mt CO₂e in 2024.

**Three limits on that finding:**

- Most power-plant cuts do earn the full price. The weak signal covers about 2.9 of the market's 8.2 Gt.
- The reversal is real in the formula, but probably no ordinary cement line or smelter is there today.
- Steel works differently, because its score covers only two processes. A steel firm that cuts every process in proportion earns the same 15%, but most real cuts earn more or less.

## What the rules say

Page numbers are those printed in the [final plan](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk03/202609/W020260903551498752549.pdf).

| Clause | Chinese | Meaning |
|---|---|---|
| Allowances, p. 9 | A=E×（1+α）; E "根据当年度核查结果确定" | E is the same year's verified emissions |
| Table 3, p. 11 | 0.15X (-20%＜X＜20%); 0.03 (X≥20%); -0.03 (X≤-20%) | X = (balance value − own intensity) / balance value |
| Balance value, p. 10 | "碳排放配额总量与应清缴配额总量（经核查排放量）相等时对应的" intensity | Set so that each sector's allowances equal its emissions |
| Steel, p. 11 | "重点工序（炼铁、烧结工序）排放总量与炼铁工序产品产量的比值" | Intensity covers only ironmaking and sintering, but E is the whole firm |
| Special cases, p. 13 | "年度核定配额量与其经核查的实际碳排放量相等" | Allowances equal emissions |
| Co-firing, pp. 13–14 | "超过 20%的发电机组" | Biomass or green hydrogen/ammonia above 20% of the year's heat |
| Shortfall cap, pp. 8–9 | "使其配额履约缺口率不超过 20%" | A power firm is topped up to 80% of its emissions |

The unit is a firm or integrated works for steel, a kiln line for cement and a potroom for aluminium. **The balance values for 2025** were 0.95 t per tonne of iron, 0.80 per tonne of clinker and 1.56 per tonne of aluminium. They were [published on 2 September 2026](https://www.ccn.ac.cn/carbon-market/carbon-emissions-trading/8602.html), eight months after the year ended.

**History.** For 2024, allowances [equalled emissions](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk03/202511/W020251118634892868994.pdf) (p. 4). The 2025 formula is the same as for 2026. The exemptions changed: the carbide-slag line for cement rose from 15% to 30%, and hydrogen-rich oxygen blast furnaces were added. The coefficient has moved before: the [autumn 2025 draft](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202509/W020250930578707122952.pdf) had 0.1X with a ±30% band, and the final plan has 0.15X with ±20%. The [July 2026 draft](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202607/t20260727_1162839.html) became final with no change to a formula, threshold or 2025–2026 benchmark. In [2023–2024](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk03/202410/W020241021392230468687.pdf) (p. 17) the biomass line was 10%, so 20% is an improvement.

**Nothing else in the plan restores the reward.** It sets no limit on selling a surplus. It drops the old conversion rule for carry-over, and 2025 and 2026 allowances stay valid for later years (p. 17), so a surplus can be banked.

## Cement and aluminium

Let *r* be own intensity divided by the balance value, *Q* output, *BP* the balance value and *N* allowances minus emissions.

1. E = r·BP·Q. Inside the band, N = 0.15·Q·BP·r(1 − r).
2. At fixed output, the reward for one tonne cut is −dN/dE = **0.15(2r − 1)**.
3. Outside the band N = ±0.03E, so the reward is +0.03 at r ≥ 1.2 and **−0.03 at r ≤ 0.8**.
4. N peaks at r = 0.8, at 0.024·Q·BP.

| r | Net position, % of emissions | Reward, allowances per tonne cut | Yuan at 62.36 (2025 average) | Yuan at 88.88 (22 December) [S] | Average reward for going from r = 1 to here |
|---:|---:|---:|---:|---:|---:|
| 1.30 | −3.0 | 0.03 | 1.9 | 2.7 | – |
| 1.10 | −1.5 | 0.18 | 11.2 | 16.0 | – |
| 1.00 | 0 | 0.15 | 9.4 | 13.3 | – |
| 0.90 | +1.5 | 0.12 | 7.5 | 10.7 | 0.135 |
| 0.79 | +3.0 | **−0.03** | −1.9 | −2.7 | 0.113 |
| 0.50 | +3.0 | −0.03 | −1.9 | −2.7 | 0.030 |
| 0.10 | +3.0 | −0.03 | −1.9 | −2.7 | **0.003** |

- **The most a cement line can earn is 1.7 yuan per tonne of clinker,** at r = 0.8 and 88.88 yuan [S].
- **For deep cuts the ±3% limit is the problem, whatever the coefficient.** Under any rule A = E(1 + α) with |α| ≤ *c*, a plant that cuts a fraction *f* of its emissions at fixed output gains at most *c*(2 − f)/f allowances per tonne cut. With *c* = 0.03 that is at most 0.09 for halving emissions, 0.037 for a 90% cut and 0.03 for a complete one, wherever the plant starts. Steel is included. For cuts below about a third the bound exceeds 0.15, so there the coefficient matters more. From the balance value itself, halving earns 0.03.
- **A large firm's own effect.** Its cuts lower the balance value. If all plants are inside the band, the reward is multiplied by 1 − w·r, where *w* is the firm's share of sector emissions: a 5% share loses about 5%. A firm inside the band loses more if some plants are outside (in the script's one example, a plant with 13% of emissions loses 20%, not 12%). If a whole sector cuts equally, nobody gains.
- **EU comparison (general knowledge).** Free allocation there follows a product benchmark and past output, updated when output changes. It does not depend on the plant's current emissions, so a tonne cut frees one allowance.
- **What this section leaves out.** These are one year's rewards, at unchanged output and at today's price. At the balance value, neither today's rule nor a benchmark rewards producing less: one more tonne of product at the plant's own intensity brings as many allowances as emissions. A plant above the balance value does gain a little by producing less (0.0165 × the balance value per tonne of product at r = 1.1, against 0.10 × the balance value under a benchmark); a plant below it loses. If the 2027 rule sets allowances from a plant's own 2025–2026 emissions, a cut now would also lower later allowances; no document we read says which data will be used ([review](outreach/REVIEW.md)). A changed rule could also change the price.

**Captured CO₂ earns nothing under the current accounting rules.** The guidelines for [steel](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202501/W020250124388842647934.pdf), [cement](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202409/W020240914705756032366.pdf), [aluminium](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202409/W020240914705758174865.pdf) and [power](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202606/W020260629673485282202.pdf) calculate emissions from fuel and materials and never mention capture or storage. In a reply to a legislator dated 27 July 2026, the ministry [said](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk13/202612/t20261218_1190114.html) it is still "积极探索CCUS项目纳入全国碳市场的潜在路径" (exploring possible ways to bring capture projects into the market). That could mean voluntary credits instead of a deduction. The gap itself is not new: ICAP reported in 2023 that captured CO₂ was not deductible [S].

## Steel

Let *k* be the share of a firm's emissions from ironmaking and sintering (about 0.44, our estimate), and *m* the part of a cut that appears there. The reward is **0.15·[m·r/k − (1 − r)]**.

| Where the cut appears | r = 1.1 | r = 1.0 | r = 0.9 |
|---|---:|---:|---:|
| All in ironmaking or sintering | 0.39 | **0.34** | 0.29 |
| Half there (roughly, coke saved in a blast furnace) | 0.20 | 0.17 | 0.14 |
| None: coking, pelletising, steelmaking, rolling, lime, power units not already in the power market | 0.015 | **0** | **−0.015** |

The table holds iron output fixed. If a works replaces hot metal with scrap and its ironmaking intensity is unchanged, emissions and allowances fall together and the reward is −0.15(1 − r): zero at the balance value, 0.015 at r = 1.1 and −0.015 at r = 0.9 (our derivation).

**By our estimate, 0.9–1.1 Gt of steel emissions is booked outside the two scored processes, and a cut made there earns almost nothing.** Much of it is furnace gas burned elsewhere in the works, so saving coke also reduces it. Hydrogen-rich furnaces became a special case because they can cut the whole works yet be "超标" (over the line) in ironmaking, one consultancy says [S].

## Power

**Crossing 20% co-firing wipes out the surplus.** Take a 600 MW coal unit running 4,500 hours, exactly at the benchmark without co-firing (0.7894 t/MWh, about 283 g of coal equivalent per kWh generated). Biomass counts as zero.

| Share of heat | Emissions, Mt | Surplus, million allowances | Million yuan a year |
|---:|---:|---:|---:|
| 10% | 1.92 | 0.21 | 19 |
| 20.00% | 1.71 | 0.43 | **38** |
| 20.01% | 1.70 | 0 | **0** |
| 50% | 1.07 | 0 | 0 |

The test applies to each unit's yearly average, so the whole year is affected. A unit that would still be short of allowances gains by crossing.

**The [2024 retrofit plan](https://www.ndrc.gov.cn/xxgk/zcfb/tz/202407/P020240715557072565689.pdf) [S] asks for the ability to co-fire only 10% or more**, which stays below the line. But it also aims for about 50% lower emissions per kWh by 2027. By co-firing alone, that means crossing it. Its grid priority and funding could offset the loss. Co-firing today averages 8–12% [S].

**Two other exemptions.** A firm at the 20% shortfall cap earns only 0.2 allowance per tonne cut. A gas unit in shortfall earns nothing, but one in surplus earns the full price.

## How much is affected

| Signal | 2024 emissions, Mt | Confidence |
|---|---:|---|
| About 9–21% of the price if inside the ±20% band, 15% at the balance value: cement and aluminium | 1,025 | The formula: high. Where plants sit in the band: not published |
| Mixed, 0–40%: steel | 1,862 | Medium; depends on *k* and *m* |
| Slightly negative: cuts outside the scored processes at cleaner steel firms | Not estimated; part of the 0.9–1.1 Gt outside the scored processes | Low; about half of firms have a surplus [S] |
| Negative: plants beyond r = 0.8 | Not published; probably small in cement and aluminium, unknown in steel | Low |
| Zero: special cases, gas units in shortfall | Not published | |
| 20%: power firms at the cap | Not published | |

- **One regional sample of kilns lies just above r = 1; it cannot represent the sector.** With ordinary limestone feed, process CO₂ is a fixed 0.535 t. The sample used 99–127 kg of coal equivalent per tonne [S], giving r = 1.01–1.11. Reaching 0.8 needs 60% less fossil fuel CO₂, for example from waste fuels, which count as zero. A line replacing about 30% of its limestone with carbide slag (电石渣) reaches about 0.80 if it uses about 95 kg of coal equivalent per tonne, the fuel use that puts an ordinary line at the balance value. Above the 30% line it becomes a special case and loses a surplus of about 0.019 allowance per tonne of clinker, or 2.6 million yuan a year for a 1.55 Mt line at 88.88 yuan [S] (our calculation).

These are emissions under a weak signal, **not** avoidable emissions.

## Is it known?

**The principle is textbook economics:** allocation that follows a firm's own current emissions weakens the reward for cutting them (Böhringer and Lange 2005; Rosendahl 2008; bibliographic records checked, texts not read). **We found no source, in English or Chinese, that works it out for this rule:** the marginal reward, the reversal, the general limit or the loss at 20% co-firing. Several analyses could be read only as search summaries, so an earlier statement may exist ([search record](outreach/PRIOR_WORK.md)). The closest:

- **Transition Asia (August 2026) already proposed dividing steel intensity by crude steel instead of iron** [S], to reward electric furnaces inside integrated works.
- A broker put the largest surplus or shortfall for cement at about 2 yuan per tonne of clinker [S], close to our 1.7 for the largest surplus and 2.6 for a shortfall at r = 1.2, at 88.88 yuan; the broker's price basis was not seen.
- The ministry [says](https://www.mee.gov.cn/ywdt/zbft/202511/t20251119_1134197.shtml) firms 20% better are capped ("配额封顶，盈余率为3%"), yet calls the design "明确的减排激励机制" (a clear incentive to cut). The ministry speaks of the surplus rate, which does rise with each improvement, up to 3%.

**The case for the present design is serious:**

- **2024–2026 is officially a launch phase.** The first plan's [note](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202509/W020250930578708018273.pdf) (pp. 23–25) wants time for new sectors to learn the rules and improve their data, with surpluses and shortfalls kept small.
- Its [July note](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202607/W020260727570785615470.pdf) (pp. 32–33) says high co-firing shares are "难以核查" (hard to verify), and presents equal allocation as support for co-firing. It does help a unit in shortfall.
- Firms may invest now because they expect tighter rules: the ministry's [2026 report](https://www.mee.gov.cn/ywgz/ydqhbh/wsqtkz/202609/W020260920730894576289.pdf) foresees gradual tightening from 2027 (p. 15). By 2030 the market is to rest mainly on absolute caps, with some allowances sold. A paid-allocation scheme is being drafted: a ministry reply dated 27 July 2026, [published on 18 December](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk13/202612/t20261218_1190114.html), says it is "编制有偿分配实施方案" and drafting bidding rules "为尽快实施有偿分配奠定坚实工作基础" (read in a saved copy). A paid share alone does not repair the reward: withholding a share p of the present allocation gives 1 − 0.85(1 − p) at the balance value, which is 0.19 at 5% and 0.235 at 10%.
- The [2025 work plan](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk03/202503/W020250326367625819894.pdf) (p. 6) promises allocation set against advanced levels ("对标行业先进水平") from 2027, which could make the formula point moot.
- **A weak reward also limits the gain from under-reporting.** A tonne left out of a report earns exactly what a tonne cut earns, so raising the reward raises the pay-off to data fraud as well. This is the best argument we can see for the present design, though we have not seen the ministry make it, and any proposal to raise the reward has to come with one on data checks. A toy model puts a number on it, under simple assumed costs and for a firm that weighs only expected money: with no enforcement, 0.15 is the best reward only if hiding a tonne is about three-quarters as easy as cutting one. With the regulation's own fine of 5 to 10 times the gain, cheating on a large scale stops paying at any reward once one falsified report in six to eleven is caught ([working](../ALLOCATION_RULES.md#if-reports-can-be-falsified-how-weak-should-the-reward-be), with a [second AI check](../ALLOCATION_RULES_VERIFY2.md); what counts as the gain is not defined in the text).

**So keeping surpluses and shortfalls small is a stated choice for the launch phase** ([brief](outreach/BRIEF.md)), and the weak signal follows from how it is done. But a small bill does not require a weak reward.

## The smallest fixes

**(a) Coefficient.** Divide by the plant's own intensity, and drop the ±3% limits:

> 碳排放强度偏离度 X =（行业平衡值 − 实际碳排放强度）/ 实际碳排放强度；α = λX，2027 年 λ 高于 0.15，并逐年提高至 1。

This makes A = E + λ(Q·BP − E) = (1 − λ)E + λ·Q·BP, a weight of λ on an output benchmark, and the reward is λ at every intensity. No shortfall can exceed λ. At λ = 0.15 the shortfall at r = 1.1 is 1.4% of emissions (1.5% now), and at r = 1.4 it is 4.3% (3% now).

**If every plant is inside the band, λ = 0.15 only levels the reward,** because the emission-weighted average is then already 0.15. If many plants are outside, today's average is lower (about 0.10 for a bell-shaped spread with a 20% standard deviation; [rules note](../ALLOCATION_RULES.md)) and λ = 0.15 raises it. Plants above the balance value would earn less than today (0.15 instead of 0.18 at r = 1.1). The gain comes from removing the reversal and then raising λ: 0.3, 0.5 and 1 would pay 27, 44 and 89 yuan at today's price. The limits must go too: a uniform reward of 0.15 stays within ±3% only between r = 0.83 and 1.25, and a higher λ narrows that range.

**It has costs.** The cleanest plants would get larger surpluses: 15% of emissions at r = 0.5, against 3% now. And if the balance value is fixed before the year, as firms need, a sector's allowances no longer equal its emissions exactly.

For steel, intensity must also cover the same boundary as E, per tonne of crude steel; Annex Table 2-2 of the plan already collects both numbers (columns ⑥ and ⑤). That hurts firms with more iron per tonne of steel, and needs a rule for bought coke, lime and pellets so that outsourcing does not pay.

**(b) Co-firing units.**

> 因掺烧生物质或绿氢、绿氨比例超过20%而适用特殊情形的机组，其年度核定配额量取经核查排放量与按基准法计算的配额量中的较高者。

Crossing would then never lower a unit's position. If verification is the worry, the surplus can be frozen at its 20% level: extra = Q × benchmark − 0.8·E/(1 − s), if positive, where *s* is the co-firing share.

**(c) Shortfall cap.** Fix the top-up per unit of output at last year's level, then phase it out. Each tonne cut then earns one allowance instead of 0.2, but a firm whose intensity worsens pays more.

## Next window

The last two drafts for industry opened on [29 September 2025](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202509/t20250930_1128741.html), closing 13 October, and 27 July 2026, closing 5 August. **The 2027 draft is therefore likely between July and October 2027, our inference.** An unsent draft is in [COMMENT.md](COMMENT.md).

## How it was checked

- **Read in full:** the final plan, draft, explanatory notes for 2025 and 2026, and the main text of the 2024–2025 industry and 2023–2024 power plans. The draft and final were compared by machine.
- **Read in part:** the four accounting guidelines (formulas and defaults; full text searched for capture and storage), the ministry's market reports and its 2025 interview. The balance values come from a copy on a carbon news site.
- **Read only in search results:** everything marked [S].
- **A cold read on 26 December.** An AI in the role of an economist who works on this market found the formula, the calculated tables and the bound right, and the page wrong or silent in eleven places, corrected after the lead checked each against the plan's page references in our review, the script and the rules note: the table rated as "high" a claim about where plants sit that our own review had ruled out; the cement paragraph left out carbide slag, which the script already computes; "λ = 0.15 only levels the reward" holds only if every plant is in the band; the page read as if banking had ended; and it did not say that the rewards hold output fixed (scrap replacing hot metal earns nothing at the balance value), cover one year and assume today's price. The exemptions in the history paragraph were first noted by an earlier specialist-style read; the lead saw the 30% and the furnace exemption in the saved plan and the 15% in the 2025 drafting note. A second check of these corrections found four sentences wrong or contradictory, now corrected: both rules, not only a benchmark, give more allowances for more output; a plant above the balance value does gain by producing less; what the ministry stated is small surpluses and shortfalls, not a weak signal; and one table cell still claimed to know where plants sit.
- **Calculated:** [`incentives.py`](incentives.py), run with `python3 -I incentives.py`. It confirms the formulas numerically, including the firm's effect on the balance value.
- **Weakest inputs:** *k* for steel multiplies the 2025 balance value by an estimated 2024 iron output (2025 output [S] ÷ 0.97) and divides by the market's 2024 steel emissions. The one-half for coke rests on a rough gas balance.
- **Third reading, 25 December 2026:** a search for earlier work ([record](outreach/PRIOR_WORK.md)) corrected the date of the ministry's reply on capture and added the two economics references and the ICAP report. The session's lead read the reply's date at the source.
- **Unknown:** the spread of intensities in all three sectors, how many firms use each exemption, and how capture will be treated.

**Second check, 25 December 2026** (separate AI session, which re-derived the formulas before opening the script):

- **Held:** every formula (re-derived), the ±0.03 reversal, the net-position peak, the 1 − w·r factor, the 2025 balance values, the ministry's emission totals (Table 2, p. 9 of its 2026 report), the cement and aluminium factors, and the 600 MW example.
- **Steel's *k*:** a separate carbon balance with the guideline's gas credit gives 0.94–1.02 t per tonne of iron, near the published 0.95. *k* comes out at 0.41–0.44, or 0.40–0.50 with a margin.
- **Changed:** fix (a) was presented as stronger than it is, since at λ = 0.15 it does not raise the average reward if every plant is inside the band. Fix (b) now covers only co-firing units, because the first wording would also have given surpluses to closed plants, new plants and waste-gas units. The ministry's December statement on capture, Transition Asia's earlier proposal and the 2025 change in the coefficient were added.
- **Added:** the general bound on deep cuts, proposed by the session's lead, then proved and tested numerically here. It holds even with the plant's own effect on the balance value.
- **Not settled:** the Transition Asia, broker and consultancy texts were not reachable, only their search summaries.
