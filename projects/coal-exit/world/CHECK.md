# Adversarial check of README.md, 2 January 2027

An AI check from public pages, not expert review.

**Arithmetic:** all Mt/yr, Gt, openness scores and case sizes were recomputed from decisions.csv without running tonnes.py. They match the README.

## Source checks

| Claim | Result |
|---|---|
| World coal 10,476 TWh; China 55% | Confirmed (Ember) |
| US 739 TWh | Not printed; follows from +85 TWh, +13% (derived) |
| US 8.5% of capacity | Confirmed: 187,216 / 2,202,528 MW |
| China 274 GW, about 42% | Confirmed (scenario with output flat) |
| India "24 GW of tenders" | **Differs:** "candidate capacity ... at various stages of planning" (PIB) |
| India 97 GW; "105 GW or even 150 GW" | Confirmed (PIB; OilPrice citing Reuters) |
| Rajasthan 3.2 GW: 18 November 2025, central authority's lower figure, review rejected May 2026 | Confirmed; a fresh petition was allowed |
| 125.1 TWh from 40% minimum load | Confirmed (CSE); its 92–101 Mt is net |
| Korea 28 GW / 106 Mt | Unit groups confirmed (13.6, 6.8, 19.1 GW); both figures are derived |
| Indonesia 10.7 GW captive | Confirmed |
| Japan 16 GW | Derived; GEM implies subcritical units are at most about 30% |
| Poland 27 GW | Confirmed |
| Germany 14 GW, late spring or early summer 2027 | Confirmed (lignite only) |
| South Africa 8 GW | **Differs:** wording of a parliamentary question about all coal to be decommissioned by 2030, not a figure for the five stations |
| South Africa, decision due September 2026 | Confirmed as announced; since slipped (below) |
| Vietnam 3.8 GW; draft of 25 November | Confirmed; the draft's 2030 coal cap rises only from 31.1 to 32.3 GW |
| US federal orders 6.9 GW | Confirmed: eight coal entries sum to 6,931 MW |

## Status found

- **Eskom:** no outcome found. Engineering News, 11 November 2026, reports the review still in governance, to be released before year-end. Search excerpt only; [page](https://www.engineeringnews.co.za/article/eskom-to-outline-case-for-coal-life-extensions-before-year-end-following-fleet-and-system-review-2026-11-11) could not be opened (403).
- **Uttar Pradesh 1.5 GW:** no longer pending. [ORF, 25 April 2026](https://www.orfonline.org/research/energy-news-monitor-volume-xxii-issue-39) reports the regulator approved the supply agreement. The order itself was not read.
- **Madhya Pradesh 3.2 GW:** already awarded, 1.6 GW each to [Adani](https://www.adani.com/newsroom/media-releases/adani-power-secures-loa-for-total-1600-mw-capacity-from-mppmcl) (search excerpt) and [Torrent](https://powerline.net.in/2025/09/02/torrent-power-secures-loa-for-1600-mw-coal-based-thermal-power-project-in-madhya-pradesh/) in 2025. Petition 121/2025 seeks tariff adoption; no order after November 2025 was found.

## Corrections needed, most important first

1. **The 24 GW is not tenders.** It is planning-stage candidate capacity, not all of it for state regulators. It also overlaps the 22.9 GW "not yet under way" inside India's target row. Relabel row, example and CSV.
2. **Update the state cases.** Two "pending" tenders are approved or awarded, which narrows the opening.
3. **One row is net, the rest gross.** The 96 Mt running-level row is CSE's net avoided CO2. Say so, or it cannot be ranked with the others.
4. **The US sentence omits that US utility and state decisions are fourth by annual tonnes** (122 Mt, above India's 116 and Korea's 106). They drop in the Gt column mainly because three years is assumed.
5. **The Rajasthan case size is too large.** The central authority still found 1.9 GW of need, so the excess was about 1.3 GW: about 56 Mt, not 139.
6. South Africa's GW tag and timing, as above.

## Challenge to the ranking

- **Gt "through a decision" mixes unlike quantities.** China permits, India's target and unbuilt plants are mostly output that would be met by other plants, often coal, if not built. Closure-date rows (Poland, Germany) count whole-fleet output although only the timing shift is at stake. China contracts count curtailed energy (displaceable), and India running level is net. The README's caveat does not fix the order; it is a screen of exposure, not of leverage.
- **Openness is generous and thin.** "Likely 2027 window" is awarded to India's tenders although no open notice was found, and to Vietnam although the window may have closed. One refusal is counted as precedent although the stated ground was mainly the central authority's figure. Data access, the thing an outsider most needs, is not scored.
- **US fairness.** 7% of generation is fair as a statement of scale. It is not a verdict on the repository's US work, which targets public utility plans: score 3 of 4 here. The dismissed 4.1 GW is larger than the 3.2 GW Indian "one case". Compare like with like: one addressable case against one addressable case.
- **Missing decisions:** none large was verified. Worth a look, unchecked: India's plant-by-plant environmental clearance hearings, and the EU carbon-market review (smaller coal share, English consultation).

## Author's reply

Corrections 1, 2, 3, 5 and 6 are accepted and now in the README, both CSV files and the script. Points where we differ or add something:

- **Germany is not counted as whole-fleet output over time.** Its row covers only 2036-2038, the three years between the two end dates. The point does hold for Poland, whose row is the remaining output of the fleet under an assumed straight-line decline.
- **US rank (correction 4).** Fourth by annual tonnes was right for the first version. The Korean row now covers the whole fleet, because the open question there is yearly output, so it rises from 106 to 143 Mt and the US row is fifth.
- **Madhya Pradesh is awarded but not clearly closed.** The awards date from August and September 2025. A source of December 2025 still listed the case as awaiting the regulator, and no final tariff order was found.
- **Openness scores are kept.** The 2027 point is for a decision likely that year, not for an open comment notice. The README now says so, and calls India's 4 soft.
- **4.1 GW against 3.2 GW is not like with like.** The first is nine US units whose closing dates moved; the second is one 25-year contract. With the US inputs in decisions.csv, closing all nine two years earlier is about 32 Mt. The 1.3 GW Indian excess is about 56 Mt over nine years. The README now compares one case with one case.
