# The EU's draft low-price test for renewable hydrogen may admit power from efficient gas plants where gas is cheap, and a carbon price would not change that

25 December 2026. An AI check without independent review. Nothing has been sent. Figures are model arithmetic, not forecasts. **[S]** marks what was read only in search results.

The Commission has two drafts open until 1 February 2027: [19592](https://ec.europa.eu/info/law/better-regulation/have-your-say/initiatives/19592_en), on when grid power counts as renewable, and [19515](https://ec.europa.eu/info/law/better-regulation/have-your-say/initiatives/19515_en), on the emissions method. **Both say no impact assessment was needed**, because the changes are technical. The first cites a dedicated study and stakeholder workshops.

**The main findings:**

1. **Outside the EU, the new price rule could count power from gas plants as renewable and zero-emission.** The formula adds 0.36 times the carbon price, which is what an efficient gas plant pays in carbon per MWh. So the carbon price cancels for an efficient gas plant (about 56%; less efficient plants pay more), and the rule screens such gas out only where its fuel and other running costs exceed €20 per MWh of power. That holds in the EU and fails where gas is cheap, with or without a carbon price. With no carbon price the limit appears to be €20/MWh. That is at or just below the 2025 average US fuel cost (€20–22), so only gas cheaper than average passes. The draft does not state this case expressly.
2. **Inside the EU, the formula points the right way.** The price limit is far below the typical fuel and carbon cost of lignite, coal and gas plants. German data still show some added emissions in such hours. On the central figure these are smaller than the emissions of the fossil hydrogen replaced (8.4 against 11.3 kg CO₂ per kg of hydrogen), if cross-border changes are counted as carbon-free and each kg replaces a kg of fossil hydrogen; the upper bound is far larger.
3. **The longer transition may matter more than the price rule**, but this note has not measured its effect. Others have already raised it.
4. **The two drafts do not fit together.** One relies on an act that the other repeals.

An [unsent comment](COMMENT.md), rewritten on 26 December, makes four requests: on the price rule outside and inside the Union, the 61 g rule and direct lines.

## What changes

The full table is in [changes.csv](changes.csv).

| Topic | Now | Draft |
|---|---|---|
| Low-price hours | Up to the *higher* of €20 and 0.36 × allowance price. Waives time matching only | Up to €20 *plus* 0.36 × carbon price. Waives every condition, including the power contract |
| New-plant and no-support rules | Exempt until 2038 if started before 2028 | Exempt until 2040 if started before 2030 |
| Existing plant on a direct line | Not allowed if over 36 months older | Allowed until 2040 for the same electrolysers |
| Matching | Hourly from 2030 | Hourly from 2035 |
| Country below 61 gCO₂e per MJ of electricity | No such rule | Subsidised plants allowed; the EU counts as one country |
| Nuclear (19515) | No contract route found | Same tests "by analogy" |

Unchanged: the 90% renewable and 18 g/MJ zone rules, and the avoided-curtailment rule.

**How the price rule reaches third countries.** Article 1 of the current act applies "inside or outside the territory of the Union". Article 2(1) and recital 3 allow equivalents to bidding zones. The draft adds "the applicable carbon price in third countries" and requires a competitive power market, which Texas appears to meet. Recital 1 links the limit to allowance prices "if applicable". So €20 with no carbon price is the natural reading. Two others are possible: no carbon price, no access; or, since the draft says "either of the following", a free choice of the EU allowance price, giving €46.

## Does a low price identify carbon-free supply?

**For lignite a carbon price makes it work; hard coal is above the limit even without one, at the European fuel cost assumed; for efficient gas only the gas price matters.** A plant with other running costs *f* and emissions *e* costs *f* + *e*P at allowance price P. The limit is 20 + 0.36P. Lignite (*e* = 1.1) falls under the limit only if P is below (20 − *f*)/(1.1 − 0.36), about €11 at an assumed *f* of €12. At €73.43 the limit is €46, against €93–102 for lignite, coal and gas. A higher allowance price widens the gap for coal and lignite and leaves it almost unchanged for gas, because a 56%-efficient gas plant emits 0.2016/0.56 = 0.36 t per MWh, the formula's own factor. So a minimum carbon price, which our first draft comment asked for, would not keep cheap gas out (found by a specialist-style AI read on 26 December; the comment was rewritten).

**Where gas is cheap, no.** A 56%-efficient gas plant costs €20 in fuel alone, before carbon and other running costs, when gas costs €11.2 per MWh of gas (lower heating value). US gas averaged $3.53 per million Btu in 2025, or €20–22 per MWh of power. West Texas gas was much cheaper [S].

| 2025 hours | At or below zero | Current limit | Draft limit |
|---|---:|---:|---:|
| Germany | 647 | 1,229 | 1,468 |
| Poland | 352 | 750 | 926 |
| France | 735 | 2,550 | 3,731 |
| Sweden (national series; the rule applies per zone) | 327 | 3,268 | 5,803 |
| Texas, Houston hub, day-ahead | very few | about 2,200 | about 2,200 |

**In Texas, about a quarter of day-ahead hours were at or below €20, apparently almost all above zero.** The lowest quarter ended at $22.55, against a limit of $22.60; the year's lowest price was −$0.10. Real-time prices, which the rule does not use, give 32%. At €46 more than three quarters would qualify. A €20 test already applies there. What is new is that no renewable contract would be needed. Until 2038, early plants are already exempt from the new-plant rule.

**In Germany, practice differs from theory.** Fossil plants run below cost to avoid shutdowns. RGW's [regression](../industrial-heat/marginal/DE_STROMNEV.md) gives these rates; the 70% saving needs at most 65 g/kWh.

| Extra power supplied at | g/kWh | kg CO₂ per kg H₂ |
|---|---:|---:|
| Germany, €0 or below | 62 | 3.3 |
| Germany, €0–50, cross-border changes counted as carbon-free | 160 | 8.4 |
| Germany, €0–50, if all from domestic fossil plants | 813 | 42.7 |
| Gas plant at the margin | 385 | 20.2 |
| Fossil comparator | – | 11.3 |

The 813 figure describes the *mix* of fossil plants that respond. It is an upper bound, not the expected effect. The regression does not isolate the €26–46 band, and does not apply to other countries.

## Other defects

- **61 g per MJ of electricity looks like a break-even test** (94 × 65% efficiency; our inference). The existing 18 g limit gives about 28 g per MJ of hydrogen, a 70% saving. At 52.5 kWh/kg, hydrogen made from average grid power at 61 g would be about 96 g per MJ, against a comparator of 94. The gate does not assign that value; it only lifts the ban on subsidised plants. Recital 2 asks only for "some" savings.
- **The EU passes as a block at 60.3 g in 2024**, although 13 Member States were at or above 61. Any one year below 61 counts for five more. The 60.3 follows the new draft's method; the act that Article 4(2a) cites gives no EU value. The effect is narrow: contracts, new plants, matching and location still apply. Only the ban on subsidised plants goes, and electrolysers started before 2030 are exempt from it anyway.
- **Broken reference.** Article 4(2a) uses the Annex of Regulation 2023/1185. Article 3 of draft 19515 repeals it, with no clause redirecting references. This is easily fixed.
- **Undefined terms.** Day-ahead prices have been set every 15 minutes since October 2025, but the rule needs one price per hour. The allowance price has no source or date. "Applicable carbon price" has no definition.
- **"Direction of the flow"** in Article 7(1)(ba). The draft says prices must be "equal or decreased" along the flow. Power normally flows towards higher prices, so on a physical reading only hours of equal prices would pass. Those are common between some zones: Spain and Portugal had equal prices in 89% of hours in 2025, Germany and the Netherlands in 13% (Ember's hourly file; equal means within €0.005/MWh; counted by one AI session and recounted by another). An earlier version said the condition "could almost never be met", which was wrong.
- **Nuclear gets an easier "new plant" test than renewables** (19515, point 6). Life extension costing over 10% of a new plant counts as the start of operation; renewables need over 30%. Extensions cost about $500–1,100 per kW [S]. At an assumed $8,000 per kW for new plants, many pass at 10% and none at 30%. The counter-argument is strong: without the extension the reactor would close.
- **Hours need not coincide** (19515, point 7(c)). Power counts as zero-emission if annual full-load hours do not exceed the hours in which renewables or nuclear set the price *last year*. The electrolyser may run at other times. This flaw already exists.

## Size

The figures are gross emissions, not the change caused by the draft. The two price-rule rows count all hours under the draft limit; the other rows assume 4,000 hours a year or a hydrogen volume. In Germany 1,229 of the 1,468 hours already pass today's price test, but today that test waives only time matching; the draft would waive every condition in all 1,468. In Texas, if the limit there is €20, the number of hours does not change (about 2,200); only the waived conditions do.

| Illustration, Mt CO₂ a year | Gross emissions added | Replaced at most |
|---|---:|---:|
| Price rule, 4.2 GW (EU committed capacity [S]), all in Germany | 1.0 (upper bound 5.0) | 1.3 |
| Price rule, 1 GW in Texas, a quarter of hours, gas at the margin | 0.8 | 0.5 |
| 1 GW on diverted existing plants, 4,000 hours, gas replaces them | 1.5 | 0.9 |
| 4.2 GW, 4,000 hours, strict reading | 0 | 3.6 |
| 4.2 GW, 4,000 hours, lax reading | 3–10 | 3.6 |
| 3 Mt hydrogen (one demand estimate [S]), strict reading | 0 | 34 |
| 3 Mt hydrogen, lax reading | 30–90 | 34 |

The lax reading uses 10–30 kg per kg: Zeyen et al. for Germany in 2030 without time matching, as quoted by EDF Europe [S]. Monthly matching should do better, and other grids are cleaner. **It is an outer bound, not the effect of this draft.** Tens of megatonnes require volumes far above what is committed.

## What others have said

All 12 portal submissions (7 and 5) were read on 25 December, with their attachments (one 30-page paper was only searched). **None makes these points in detail, but Phoenix Energy Hydrogen comes close.** Its attachment asks to "avoid price-based eligibility where the operation demonstrably causes incremental fossil generation" and for transparent treatment of third-country zones and prices. Disa asks for island exemptions. Axpo, with electrolysers beside existing hydropower, wants the direct-line change kept. Desertsolar wants the price rule widened. No large industry group or NGO had yet filed, so check again before sending.

Elsewhere, EDF Europe published a study against relaxing the rules, and Hydrogen Europe argued that additionality adds little [S]. A general comment on matching would add nothing.

## Strongest objections

- **The price rule limits itself.** An electrolyser bidding in the day-ahead auction is part of the demand that sets the price. If the price still ends below €46, the plant serving it normally bid below €46, which rules out most fossil plants. This holds for any volume. It does not cover fossil plants kept running below cost, stored hydropower that must be replaced later, or Texas, where gas plants can bid at €20.
- **The EU emissions cap** may offset added power emissions. It does not cover Texas.
- **Strict rules cost money.** One study puts hydrogen at €4.5 rather than €3.3 per kg under hourly matching [S]. If electrolysers are not built, nothing is replaced.
- **The Directive foresees changes by delegated act.** Article 27(6), last subparagraph, lets the Commission adjust the criteria for direct lines and grid power if a report due by 1 July 2028 finds that the rules fall short. The draft's memorandum relies on another power, the one for setting rules to comply with those criteria (as an AI session read it). So the comment asks which power the changes rest on; it does not say they are unlawful.
- **The draft itself limits the rule** to competitive markets and says it should reflect the carbon price, "to avoid creating negative incentives".
- **Exports from Texas may stay small**, so the first finding may matter little in tonnes.

## How it was checked

- **Specialist-style AI read, 26 December 2026** (not an expert review). It confirmed the reading of the draft and found the comment's main request wrong: the carbon terms cancel for efficient gas, so a minimum carbon price would not help. It added two arguments from the Directive itself (Article 27(6): grid power must be "produced exclusively from renewable sources"; a directly connected plant must come into operation "after, or at the same time as" the electrolyser) and recital 11 of the current act. The session lead re-read those three passages on EUR-Lex and rewrote the [comment](COMMENT.md). The legal arguments are an AI's reading and need a lawyer's opinion. A second AI check of the rewritten comment the same day confirmed its quotations and figures and changed five things, among them the lead's sentence that a delegated act "cannot set aside" the Directive's condition, which ignored the adjustment clause in the same paragraph; the lead re-read that clause and reworded the request. The portal's 4,000-character limit could not be confirmed.
- **Second AI check, 25 December 2026** ([VERIFY.md](VERIFY.md)). The Texas prices had been called day-ahead but were real-time: 32% of hours became about 25%. The first finding now says "could" and gives the other readings. The flow-direction point, the novelty claim, the title and the self-limiting objection were corrected. The legal comparison held.
- **Read in full:** draft 19592; the articles of draft 19515; [Regulation 2023/1184](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32023R1184) as published; Article 6 also in the [consolidated text](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02023R1184-20240610), where the 2024 amendment changed only the fuel's name.
- **Read in part:** the 19515 annex (points 1–12, electricity section, Table 5) and the two methods it replaces.
- **Calculated:** [h2_rules.py](h2_rules.py) (`python3 -I h2_rules.py`). Price hours were counted from [Ember's hourly file](https://storage.googleapis.com/emb-prod-bkt-publicdata/public-downloads/price/outputs/european_wholesale_electricity_price_data_hourly.zip) (SHA-256 `73e8d23c`, updated daily) and a [real-time Houston hub file](https://raw.githubusercontent.com/meltvar/ERCOT-BESS-Valuation/main/ercot_data/RTMLZHBSPP_2025.csv) (`d27154b2`). Day-ahead figures come from a [published summary](https://github.com/YJDCB/ercot-houston-market-analysis) of ERCOT's yearly file, not the file itself. US gas: [EIA monthly data](https://raw.githubusercontent.com/datasets/natural-gas/main/data/monthly.csv).
- **Assumed:** 52.5 kWh per kg (50–55 tested), plant fuel costs, $1.13 per euro (the 2025 average). At $1.05 the Texas share is below a quarter; at $1.18 it is above.
- **Read only in search results:** items marked [S].
- **Unknown:** the Commission's July 2023 questions and answers for certifiers, which may cover third-country prices, could not be opened; marginal emissions in the exact price band and in other countries; who set the price in the Texas hours; how many projects would use each route; whether the Commission holds unpublished analysis.

**Cold read, 26 December 2026.** An AI in the role of a Commission policy officer reproduced the tables with the script and found the title too absolute (the carbon price cancels only for a gas plant of about 56% efficiency), the size table reading as the draft's effect although it counts all qualifying hours (1,229 of Germany's 1,468 already pass today's price test, which waives time matching only), a claim about the longer transition that rested on an outer bound, an omitted result that favors the draft (the central German case is a net saving only if cross-border changes are carbon-free and the hydrogen fully replaces fossil hydrogen), and a sentence about coal that the script contradicts for hard coal. All are corrected above after the lead ran the script and checked each figure in its output. A short second AI check the same day confirmed the figures and corrected three of the lead's new framing sentences (the table header, what already passing today's price test means, and the conditions of the net saving). The legal texts were not reopened, and the corrections made after the second check were not checked again. Open findings on the unsent response are listed at the top of [COMMENT.md](COMMENT.md).
