# The reading of the rule survives; the brief should lead with a request for data, ask one specialist whether the point is already known, and wait before any note to government bodies

25 December 2026. Hostile review of [BRIEF.md](BRIEF.md), [NOTES.md](NOTES.md) and [COMMENT.md](../COMMENT.md) by an AI session, without independent review. Nothing has been sent. The comment was rewritten in part on 26 December; this review covers the earlier text, and its point numbers are the old ones. **[S] means read only in search results.**

**The central claim holds.** In the plan's own words, E is "根据当年度核查结果确定" (set by the same year's verification), p. 9. The annex tables repeat it: "⑦水泥熟料生产线核定配额＝②水泥熟料生产线碳排放量×（1+⑥…系数）", and the compliance duty is the same item ② (p. 26). So surplus is exactly α × E.

## The rule, point by point

| Question | Answer in the [plan](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk03/202609/W020260903551498752549.pdf) |
|---|---|
| Which emissions | Same year, same boundary for allowances and surrender. Purchased electricity and heat are outside (pp. 4–5), so a smelter's power use earns nothing here |
| Balance value | Worked out after the year from all firms' verified data ("当年度碳排放核查结果"), p. 10. A plant's own data enter only through its share |
| Outside the band | The plan's own equation uses Eᵢ × 1.03 and Eᵢ × 0.97, p. 10 |
| Steel | Scored on ironmaking and sintering per tonne of iron, charged on the firm (pp. 11, 25) |
| 20% shortfall cap | Power firms only (pp. 8–9) |
| Later adjustment | Only if the verified result changes (p. 16). Half of last year's emissions is advanced, then settled "多退少补"; this affects timing, not the total |
| Carry-over | Conversion rule dropped. 2025 and 2026 allowances stay valid for later years (p. 17) |
| Worked example | **None for the coefficient.** The numerical examples (pp. 28–29) concern settling debts and delivery, so there is nothing official to reproduce |

## Findings, most serious first

| Statement | Problem | Fix |
|---|---|---|
| Changes 1–3 to the formula came first in the comment | The [March 2025 Q&A](https://www.mee.gov.cn/ywdt/zbft/202503/t20250326_1104767.shtml) commits to keeping "所有企业配额盈缺率控制在较小范围内" for 2025–2026. The 2025 note rests that on an approach approved by the State Council. Asking first to drop the limits invites a refusal | Data request first. A fallback inside ±3% added |
| "Divide by the plant's own intensity" | Correct, but opaque. It is the same as giving 15% weight to an output benchmark and 85% to own emissions | Restated as A = (1 − λ)E + λ × benchmark × output. The Q&A already describes a baseline of average or advanced intensity |
| "Tighten step by step" listed as a possible cure | Scaling allowances by *t* gives a reward of 1 − t(1 − 0.15) at r = 1: 0.15, 0.19 at 5% tighter, 0.24 at 10%. A tighter total alone barely helps | Said so. A plain benchmark does cure it |
| "At most 0.09 for halving" | True only for a plant that starts well above the balance value. From the balance value it is 0.03 | Both given |
| Nothing on data fraud | **The best argument for the present design.** Under-reporting a tonne pays exactly what cutting one pays: 0.15 now, λ later. The launch phase exists to fix data | Added as a cost |
| Cement "near r = 1.0–1.1" from a regional sample | The sample lies almost wholly above 1, so it cannot represent the sector | Cut from the brief. Replaced by a result that needs no sample: with every line in the band, the emission-weighted average is exactly 0.15, because balance forces the weighted mean of r to 1 |
| Co-firing presented only as a loss | The ministry calls equal allocation support ("进一步支持生物质掺烧等降碳工艺的应用与发展") and its report calls the move from 10% to 20% encouragement | Both sides given. Still a real loss for a unit in surplus |
| What is planned was understated | The [work plan](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk03/202503/W020250326367625819894.pdf) promises "对标行业先进水平优化配额分配方法" from 2027 (p. 6) | Quoted in brief and comment |
| Note to NCSC asked what is "being assessed" | Asks a government centre to disclose internal work | Now asks for published statistics |
| Note 1 to Transition Asia: "seen only in search summaries" | Tells the reader we did not read them | Moved to second. Read the report first |
| Comment asked about captured CO₂ and the 20% cap | Capture is an accounting-guideline matter. Too many requests | Cut; the finding stays in [INCENTIVES.md](../INCENTIVES.md) |

The other figures match `incentives.py`, rerun today.

## Does a cut today cost the plant tomorrow?

**Not under this rule.** Next year's balance value comes from next year's data. A lasting cut earns its 0.15 every year. If the sector improves, the plant's r drifts up, its surplus shrinks and its reward per tonne rises a little.

**The next rule may change that.** If a benchmark or cap for 2027 onward uses 2025–2026 emissions of the plant itself, a cut now lowers its later allowances and waiting pays. A sector benchmark dilutes this by the plant's share. No document we read says which data will be used.

**Spread.** We found no official figure for how many plants or tonnes sit at any r. A search summary says about half of steel firms have a surplus.

## What a hostile expert would say

| Objection | How the brief answers |
|---|---|
| "The design is deliberate: 稳起步." | Agreed and quoted. The brief is about what follows it |
| "Allowances are linked to output (与其实际产出量动态挂钩)." | True at constant intensity. But the per-tonne-product rate is the plant's own, so it falls when the plant improves |
| "Firms respond to surplus rates, rank and reputation, not marginal formulas." | Possible; we have no evidence either way. Now excluded in the first paragraph |
| "The surplus rate does rise with each improvement." | Yes, up to 3%. The absolute surplus peaks at r = 0.8 |
| "A new method is coming, so this is moot." | Perhaps. The 2025 opinions put total caps first on sectors with stable emissions by 2027. If the 2027 draft uses a benchmark, **drop the coefficient point** (point 2 in the 26 December text); a cap alone does not replace it, and the data request stays |
| "A higher reward means larger transfers." | Yes. No rule within ±3% of emissions can pay well for deep cuts; that is the bound |
| "This is obvious." | Likely to a market designer. The brief says so |

## Is it new?

Ten more searches in Chinese and English found no statement of the 0.15, the bound or the reversal. One post comparing the two allocation methods ([ccedia.com](https://www.ccedia.com/finance_detail/1572160975837495296.html)) states the slope and the cut-off. The search summary adds that extra reward ends beyond 20%, but we cannot tell whether the post says so [S]. It is near enough that **"reversal" should never be presented as a discovery**. Articles by the ministry's planning academy (CAEP) defend the method as rewarding better firms [S]. No result came from Tsinghua, IEA, Oxford, CREA, LSEG or Sinocarbon.

## Which request could succeed

| Request | Works? | Chance (our judgement) |
|---|---|---|
| **Publish the spread of X and the share at ±3%** | Costs nothing, breaks no commitment, and decides whether the rest matters. The ministry already ranks power units by surplus rate | **Best** |
| Steeper slope inside ±3% | 0.2X over ±15% gives 0.20 at r = 1; 0.3X over ±10% gives 0.30. But plants between the new and old edges fall to ±0.03, and halving still earns 0.03 from r = 1. Precedent: the 2025 draft had 0.1X over ±30%, the final 0.15X over ±20%. We do not know why it changed | Fair |
| Weight λ on an output benchmark, rising | Fixes the signal. Needs wider limits. If the balance value stays after-the-year, the sector still balances exactly; if set in advance, it does not | Fair from 2027, none before |
| Co-firing keeps its 20% surplus | Works if shares can be verified, which the ministry doubts | Low to fair |
| Steel on one boundary | Has losers. Whole-firm emissions per tonne of crude steel needs no new data (Annex Table 2-2 collects both); a boundary by process would need verified data for every process | Low for 2027 |

**Information is more useful than a formula change now.** It is also the only request that stays valid whatever the 2027 method is.

## Timing

A comment counts formally only in a window: 29 September–13 October 2025 and 27 July–5 August 2026 were the last two. By then the text is nearly settled; the 2026 draft became final without a formula change. The ministry set up the 2026 drafting group in October 2025, nine months before the draft, and consulted institutes, provinces and associations first. **So the useful period for the 2027 plan is probably now to spring 2027, through specialists.** Chemicals may share the 2027 cycle ([CHEMICALS.md](../CHEMICALS.md)); no draft exists.

## Recommended order

1. **Hold everything** until one Chinese-speaking person who knows the market has read the brief. This is the gap that matters most.
2. **Note 1, Tsinghua**, January 2027, without the brief. It asks only whether the algebra is right and known.
3. **Note 2, Transition Asia**, after reading its August report.
4. **Note 3, NCSC** (or CAEP), only once a specialist has confirmed the algebra. Update the Chinese draft first.
5. **GIZ, EDF, ICAP and CREA:** only if one of the first three finds it useful.
6. **The comment**, in the 2027 window, rewritten against the actual draft and in Chinese. If the formula has gone, send only the data request or nothing.

## How it was checked

- **Read at source:** the 2026 plan (body and annex notes), both explanatory notes, the March and November 2025 Q&As, the 2025 work plan, the July 2026 notice and reply, and the allocation and outlook sections of the 2026 market report. The 2025 plan and draft were searched for limits and coefficients.
- **Calculated here:** 1 − 0.95 × 0.85 = 0.1925 and 1 − 0.90 × 0.85 = 0.235; at r = 1 a slope λ within the band pays λ, and the band edge is 0.03/λ (15% for 0.2, 10% for 0.3). The average: Σ E(1 − r) = 0 gives Σ E·0.15(2r − 1)/ΣE = 0.15.
- **Read only in search results:** everything about CAEP, Transition Asia, ccedia.com and firms' surpluses.
- **Unknown:** the spread of plants, the 2027 method and its base data, why the coefficient changed in 2025, and whether comments from abroad are weighed (the notice invites "各机关团体、企事业单位和个人").
