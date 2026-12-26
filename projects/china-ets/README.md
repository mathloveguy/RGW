# China's national carbon market: what a plant keeps when it cuts a tonne

25 December 2026. AI readings of public rule texts, each derived twice, without independent expert review. **Nothing has been sent to any ministry, company or researcher.** A formula that pays little for a cut is not evidence that plants cut less; we measured no emissions.

**The question.** China's national market covered 8,194 Mt of CO₂e in 2024, of which steel, cement and aluminium were 2,888 Mt. Free allowances decide how much of the carbon price a plant actually feels when it cuts a tonne. We read the allocation rule and worked that out.

| Note | What it establishes | Main limit |
|---|---|---|
| [The incentive](INCENTIVES.md), with [`incentives.py`](incentives.py) | For steel, cement and aluminium, allowances equal a plant's own emissions within 3%. A cement line or smelter at the sector's balance value keeps about 0.15 allowance per tonne cut from its verified emissions, and 0.03 per tonne for halving its emissions (0.09 at most from any start). Steel ranges from nothing to about 0.34 at the balance value | A formula, not behaviour. The ministry has not published where plants sit in the band |
| [Two-page brief](outreach/BRIEF.md), [unsent notes](outreach/NOTES.md), [prior work](outreach/PRIOR_WORK.md) | The same finding for three kinds of reader. The principle is textbook economics; we found no earlier statement of these numbers | Many Chinese sources were out of reach |
| [Hostile review](outreach/REVIEW.md) | The reading of the rule holds. Lead with a request for data (the spread of plants across the band), not a formula change. A weak reward also limits the gain from under-reporting, which is the best argument we can see for the present design | An AI review. It advises holding everything until a Chinese-speaking market specialist has read the brief |
| [Draft comment](COMMENT.md) | A request for data first, then three proposals, for the next allocation-plan consultation: benchmark × output as the stated end point with a published schedule, whole-firm intensity per tonne of crude steel, and no loss of surplus at the 20% co-firing line | Unsent. The next window is probably July–October 2027 and may last about ten days. The review thinks early 2027, through specialists, matters more. Rewritten in part on 26 December after a specialist-style AI read found the main request weaker than announced policy |
| [Chemicals](CHEMICALS.md), with [`chemicals_documents.csv`](chemicals_documents.csv) | No published rule says whether N₂O will count when chemicals join by 2027. Nothing was open for comment on 25 December 2026 | No draft exists to read |
| [Other markets](OTHER_MARKETS.md), with [`other_markets.csv`](other_markets.csv) | Of 28 systems, only Mexico's pilot gives allowances equal to emissions as its main rule. Several Chinese local markets do so once a surplus or shortfall passes a cap | A screen. Most systems outside China were read only in search results |

Related: the same flaw in its pure form, for one gas in one city, is in the [Chongqing N₂O notes](../industrial-n2o/README.md). Aluminium's PFC constant is in [potent gases](../potent-gases/ALUMINIUM_PFC.md).

## What a later session can do

1. **About February 2027:** read the yearly work notice and data forms for any change in what chemical firms report.
2. **July–October 2027:** when the draft 2027 allocation plan appears, check whether the ±3% band, the 0.15 coefficient or the steel boundary changed, rerun [`incentives.py`](incentives.py), and update the [comment](COMMENT.md). Sending it is the repository owner's decision.
3. **Any time:** read Japan's top-up rule for exposed firms at source ([screen](OTHER_MARKETS.md)).
