# Lake Magadi's soda brine piped to the sea: what is the expected cost?

AI model results from desk work: nothing measured by us, nobody contacted, no expert review. 1 January 2027, then [checked and corrected](#independent-check-1-jan-2027-second-ai-session) by a second AI session. Costs are 2025 US dollars per net tonne of CO2. Tags: [S] opened source, [N] study note, [D] derived, [A] assumed, [U] search summary only. `python3 -B magadi_e20.py` (about 40 s) rebuilds every CSV. All sources, including failures: [sources.csv](sources.csv).

## Findings

1. **It does not meet $20.** The design we would choose, 1 Mt a year, is expected to cost **about $560 a tonne** ($550-570 across three sets of permission odds) for about 78,000 expected tonnes a year [D on A]. No simulated outcome is at or below $100.
2. **It cannot be ranked against the Italian works.** Magadi's $560 lies inside that estimate's range ([$605, $500-1,130](../consent_e20/README.md)). With kinder brine chemistry it is $420, but that brine may last only about 13 years (5-27 across the source's range of deposit thickness), and repaying the capital in that time gives $585. Both are below the first large capture machine ([$916](../machines_e20/README.md)).
3. **The author's earlier rough figure of $110-230 is withdrawn.** It left out several costs, listed below.
4. **Even the floor misses $20:** $38 at 1 Mt a year and $30 at 3 Mt a year, with every input favorable.
5. **Permission odds have no data behind them**, but they hardly move the cost per tonne, because refusals are cheap. They move the tonnes.

## What is documented

**The brine is real and analysed.** [Eugster 1970](http://www.minsocam.org/MSA/OpenAccess_Publications/MSA_SP_3/MSA_SP3_215-236.pdf), Table 1, row M17.3: CO3 101,000 and HCO3 1,860 mg/kg, fluoride 1,640 mg/kg, density 1.280 [S]. That is 4.35 equivalents per litre, carrying 0.504 carbon per equivalent [D]. No arsenic value was found.

**The deposit and its inflow** (same paper, pp. 228-229): 3 billion tonnes, "probably a lower limit"; new input 0.5 Mt a year; springs 260,000 m3 a day, mostly recycled; the soda works took about a quarter of the new input [S].

**The soda works is shut by order.** Mining has been [suspended since 28 July 2026](https://www.tatachemicals.com/tata/sites/default/files/2026-08/tcml-press-release-regulatrory-response-to-closure-17-august-final-2026-1%29_0.pdf) by government directive [S, company]. A [press report of 8 September](https://www.standardmedia.co.ke/article/2001557373/govt-tata-chemicals-strike-deal-to-unlock-magadi-mining-standoff) says the suspension remains in force, naming gaps in local processing, royalties and community agreements [S, press]; we found no later restart. The government has said [two other companies will take over](https://www.businesstoday.in/latest/corporate/story/tata-chemicals-gets-relief-in-kenya-dispute-as-high-court-rules-it-lacks-jurisdiction-563438-2026-10-24) [S, press].

**Wildlife.** The lake is [unprotected and commercially mined](https://www.keybiodiversityareas.org/site/factsheet/6437). It held 23,250 lesser flamingos on average in January 1994-2001 and has an endemic fish [S].

**Permission precedents**

- **Against:** at Lake Natron, a similar lake in Tanzania, a soda plant proposed in 2006 was blocked in 2008, and a plan for up to 1 Mt a year was [stopped in 2025](https://www.downtoearth.org.in/africa/tanzania-halts-soda-ash-mining-to-save-worlds-lesser-flamingos) [S, press]. Kenya's Lamu coal plant [lost its licence in 2019, upheld in 2025](https://news.mongabay.com/short-article/2025/11/kenya-court-upholds-cancellation-of-1050-mw-coal-plant-license/), over its impact study and public consultation [S, press].
- **For:** Magadi has long been mined. Tanzania's inland Engaruka soda project has [paid compensation and gone to tender](https://www.riotimesonline.com/engaruka-soda-ash-tanzania-kenya-magadi-2026/) [S, press].
- **Alkali into the sea:** only pilots and research releases have been allowed [N, [consent note](../consent_e20/README.md)]. We found no Kenyan permit, and Kenya's discharge limits would not open.

**No pipeline survey, project or applicant was found.**

## The designs

Each is an operator's choice. Pipe: 572 km (500-680), from 440 km in a straight line [N, [soda lakes](../evidence/soda_lakes/README.md)].

| | Inflow only | 1 Mt a year | 3 Mt a year |
|---|---:|---:|---:|
| Design flow, million m3 a year | 2.4 | 53 | 192 |
| Soda removed, times the new input | 0.75 | 15 | 55 |
| Deposit lasts, years | not drawn down | 390 | 110 |
| Lake bed lowered, cm a year | 0 | 5 | 18 |
| Flow as a share of all spring water | 2 % | 56 % | 202 % |
| Fluoride sent to the sea, t a year | 3,100 | 69,000 | 250,000 |

- **Pipe:** $1.6 million per km ($1.0-2.6 million) at 38 million m3 a year. The anchor is Kenya's planned Mzima II water line: [220 km, 105,000 m3 a day, $389 million](https://www.investkenya.go.ke/mzima-ii-water-supply-pipeline) with stations and tanks [S], or $1.77 million per km [D]. It is a plan, not a built cost.
- **Lift:** 900 m (500-1,300) over the rift shoulder [A]; no route profile was read.
- **Strength:** 3.0 equivalents per litre (2.2-4.0). The lake brine is near saturation and could crystallize where the route is cool, so it is thinned [A].
- **Uptake:** the sea holds about 0.81 carbon per equivalent on a warm coast [N, A]; 80 % (55-94 %) of the exchange is completed [N]. The soda's own carbon is subtracted: 0.504 for the brine as analysed, 0.667 for dissolved trona, the solid soda mineral. That leaves 0.31 or 0.14, so **trona removes less than half as much CO2 per equivalent.** Pore brine might last about 13 years at 1 Mt a year if all of it were recovered [D on A], so 1 Mt a year uses a mix (0.60) and 3 Mt a year mostly trona (0.635).
- **Inflow only** uses 0.62, because brine left alone would take up CO2 itself while settling as trona.
- **Treatment** for arsenic or fluoride: $0.6 per m3 (0.3-2.0), needed in half of unconditional grants and in all conditional ones [A].
- **Payments** for the soda, the soda works, land and communities: $20 million a year (5-60) at 1 Mt [A]. The works' sales were about $63 million a year [U].
- **Monitoring and registry:** the consent note's functions, about $2.5 a tonne. **Net factor:** 0.94 (0.90-0.97) [D, A].
- **Halt after building:** 15 % chance, with capital still paid [A, on Magadi and Lamu].

All ranges: [inputs.csv](inputs.csv).

## Expected cost

Odds are granted / granted with costly conditions, in percent [A]. The central 3 / 7 for 1 Mt a year reflects the two stopped Natron plans, the present shutdown and the lack of any precedent for the sea outfall, against Magadi's unprotected, industrial status. The small design gets better odds and the 3 Mt design worse.

| Design | Central | Unfavourable | Favourable | Expected t a year, central |
|---|---:|---:|---:|---:|
| Inflow only | $2,160 (5/10) | $2,310 (1.5/3.5) | $2,130 (10/20) | 5,100 |
| **1 Mt a year** | **$559** (3/7) | $573 (1/2) | $552 (8/17) | 78,000 |
| 1 Mt a year, kind chemistry | $420 (3/7) | $437 (1/2) | $413 (8/17) | 69,000 |
| 3 Mt a year | $438 (1.5/3.5) | $465 (0.3/1) | $435 (4/10) | 119,000 |

- "Kind chemistry" means surface brine as analysed, piped undiluted all the way.
- **Draws at or below $20, $50 and $100: none, in every row.** At central odds nothing is removed in 86-95 % of draws.
- With consent certain (not the study's rule), 1 Mt a year costs $470.

**Chosen design: 1 Mt a year.** The 3 Mt design is cheaper per tonne on paper but needs twice all the spring water in the basin, so we do not treat it as available.

**What drives it** (10th to 90th percentile of each input): carbon already in the soda, $474-676; capital overrun, $471-664; brine strength, $665-481; share of uptake completed, $659-494; pipe price, $488-639. With consent held, the pipe is about $250 of the $470.

**Why the earlier $110-230 was too low.** It used a cooler sea, stronger undiluted brine, a smaller lake works, no capital overrun or interest during building, no payments for the soda, and no halts. Its main case used slightly *more* carbon-laden soda than this one, not less. Moving this note's inputs back step by step ([`thresholds.csv`](thresholds.csv), rows "bridge"; the order matters) takes $560 to about $200: no halts -$72, no payments -$30, no overrun or interest -$126, earlier lake works and outfall -$45, other costs -$32, warmer to cooler sea -$27, carbon +$21, strength -$46. The rest of the gap to $179 is the two scripts' structure. **Most of the rise rests on added judgment, not on new measurements**; interest during building and payments were real omissions. The inputs here were judged after that figure was known. The first full run gave the results above and no input was changed afterwards; the kind-chemistry case was added.

## What $20, $50 and $100 would need

**No single change reaches even $100** ([thresholds.csv](thresholds.csv)). With every capital line at zero, 1 Mt a year is still about $136. A free pipe gives $265. Kind chemistry beside the sea, with treatment, power, soda and payments all free, is still above $100. The lowest floor tried (3 Mt-size pipe, undiluted brine, every input favorable) is $21.6.

## Rule

- **Expected $20 at a documented site: no.**
- **Is it a documented site?** Yes in one sense: a real, named lake with published brine analyses and a deposit estimate. No in the sense that matters for supply: no project, route, permit, arsenic value or cost quotation exists. **Documented supply is zero.**
- **For the summary's short answer:** "Piping soda brine from Lake Magadi, Kenya, to the sea is expected to cost about $560 a tonne (roughly $420-590 depending on the brine), too close to the Italian works' $605 to say which is cheaper; no such project exists, and it is far above $20." If the summary's short answer gives a lowest real-site figure, it should give both and not rank them, and keep the Chinese [lime heap](../idle_lime_e20/README.md) ($352-707, present state unknown) in view.
- **The fact that would change the answer most:** how much brine as strong and as carbon-poor as the surface samples can be pumped for 30 years. If plenty, the expected cost is nearer $420; if not, $560 or more. It would not bring $20.

## Limits

- Most cost inputs are one AI session's judgment. The level could be wrong by a factor of two [A].
- Ecological loss, the crossing of community land and crystallization in the pipe are not priced.
- The brine analyses are more than 50 years old.
- The 1 Mt design needs a flow equal to 56% of all the basin's spring water. That water is mostly recycled, but whether it can be supplied was not shown.
- A stop-after-pilot option, which might lower the cost, is not modeled.

## Independent check (1 Jan 2027, second AI session)

The second session reviewed this note; it is a different model from the author, working from the same repository.

**Confirmed.** The script reruns byte for byte. Brine row M17.3 (4.35 eq/L, 0.504 carbon per equivalent, fluoride, density), the 3 billion tonnes, 0.5 Mt a year of new input, 260,000 m3 a day of spring water and the works' quarter share match Eugster 1970. The 440 and 572 km match the soda-lake note. Mzima II's 220 km, 105,000 m3 a day and $389 million match the page, which includes pumping stations, reservoirs and distribution and says a feasibility study is still under way. The expected cost is total cost over total tonnes across all draws; a refused attempt still pays its studies (a hand calculation gives the $559 from the consent-held rows). A court [ruled on 23 October 2026 that it had no jurisdiction](https://www.businesstoday.in/latest/corporate/story/tata-chemicals-gets-relief-in-kenya-dispute-as-high-court-rules-it-lacks-jurisdiction-563438-2026-10-24) [S, press].

**Corrected or added.** The explanation of the earlier figure (the carbon statement was backwards) and a step-by-step bridge to it; the 13-year brine life now has its range; the closure now rests on press reports; the spring-water limit is stated.

**Could not confirm.** The company's closure release refused a re-read (HTTP 406). Lift, outfall, lake works, staff, payments, overrun, halt and permission odds have no source; treatment's $0.5 per m3 is itself an assumption in the [hybrids note](../hybrids/README.md). The claim that no input was changed after the first run cannot be checked.

**Verdict.** $20 is not met. The level, about $560, is soft: uncertain by about a factor of two. "Too close to $605 to say which is cheaper" is right. The closure does not lower the cost: a government that suspended mining partly for lack of local processing may be less willing to let the soda go to sea [A].
