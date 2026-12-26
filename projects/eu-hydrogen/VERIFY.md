# The legal reading holds, but the Texas price evidence was wrong and the third-country claim was too firm

25 December 2026. A second AI check of [README.md](README.md) and [COMMENT.md](COMMENT.md), without independent review. Nothing has been sent.

**Superseded in part on 26 December 2026.** This check covered the first version of the comment. A later specialist-style AI read found that version's main request wrong (a minimum carbon price does not keep cheap gas out) and the sentence below that the flow condition "could almost never be met" false for zones whose prices are often equal. The comment was rewritten; see the [note](README.md#how-it-was-checked). The character count below refers to the first version.

**The comparison between current and draft law survives. Three things would have embarrassed a signatory and are now corrected:**

1. **The Texas prices were real-time, not day-ahead.** The legal test uses day-ahead prices. The share of hours at or below €20 falls from 32% to about 25%.
2. **The draft does not say what happens where there is no carbon price.** €20 is the natural reading, not the stated one.
3. **The "direction of the flow" point was misargued.** A physical reading would not reverse the rule. It could almost never be met.

A fourth claim, that nobody on the portal had raised these points, was overstated.

## The legal claims

Current law: Regulation 2023/1184 as published on EUR-Lex. Drafts: downloaded again from the portal, byte-identical to the first agent's copies.

| Claim | Verdict | Source text |
|---|---|---|
| Current limit is the higher of €20 and 0.36 × allowance price | **CONFIRMED** | Art 6: "lower or equal to EUR 20 per MWh or lower than 0,36 times the price of an allowance to emit 1 tonne of carbon dioxide equivalent during the relevant period" |
| Draft limit is €20 plus 0.36 × | **CONFIRMED** | Art 4(1a): "lower or equal to a value calculated as EUR 20/MWh plus the result of multiplying 0,36 by either of the following" |
| Now waives time matching only | **CONFIRMED** | Art 6: "The temporal correlation condition shall always be considered complied with if…". Arts 5 and 7 still apply, subject to Art 11 |
| Draft waives everything, including the contract | **CONFIRMED** | Art 4(1a): "may also be counted as fully renewable if that fuel is produced during a one-hour period in which…". No other condition. Recital 1: "without applying conditions on additionality, and temporal and geographic correlation". The contract is not named, but it exists only within the waived rules |
| Which price | **CONFIRMED** | Both: "the clearing price of electricity resulting from single day-ahead market coupling in the bidding zone", in the one-hour period of production |
| Rules apply outside the EU | **CONFIRMED**, already true | Art 1: "regardless of whether the renewable fuel of non-biological origin is produced inside or outside the territory of the Union". Art 2(1): "or an equivalent concept for third countries". Art 9: voluntary schemes |
| €20 applies with no carbon price | **NARROWED** | Art 4(1a)(b): "the applicable carbon price in third countries". Recital 1: "linking the applicable threshold to the price of emission allowances if applicable". See below |
| Qualifying power has zero emissions | **CONFIRMED** | 19515 annex, point 5: "shall be attributed zero greenhouse gas emissions". The same in 2023/1185 |
| 61 g gate drops only the no-support rule | **CONFIRMED** | Art 4(2a)(a)–(c) keeps the contract, Art 5(a), and Arts 6 and 7 |
| EU counted as one | **CONFIRMED** | Art 4(2a): "The emission intensity of the Member States shall be considered equal to the emission intensity of the Union." Table 5: 60.3 in 2024 |
| Existing plants on direct lines until 2040 | **CONFIRMED** | Art 11: "Article 3, point (b), and Article 5, points (a) and (b), shall not apply until 1 January 2040 to installations… that come into operation before 1 January 2030". Recital 3 says only "additionality" |
| Nuclear 10% against renewables 30% | **CONFIRMED** | 19515 annex, point 6: "investments exceeding 10 % of the investment that would be needed to build a similar new installation shall be treated as the start of operation". 2023/1184 Art 2(5): "exceeding 30 %" |
| Hours need not coincide, point 7(c) | **CONFIRMED**, not new | "where the number of full load hours is less than or equal to the number of hours in which the marginal price of electricity was set by installations producing renewable electricity or nuclear electricity in the preceding calendar year". The same test is in 2023/1185, point 6(b) |
| Broken reference | **CONFIRMED** | Draft 19592 cites "Part C of the Annex to… 2023/1185". Draft 19515 Art 3: "Delegated Regulations (EU) 2023/1185 and (EU) 2025/2359 are repealed." No redirecting clause. "Contradict" was too strong for a drafting gap |
| A physical reading of flow reverses the intent | **WRONG** | Art 7(1)(ba): prices "equal or decreased in a cascading manner… following the direction of the flow". Power normally flows towards higher prices, so the test would almost never be met |
| No impact assessment | **CONFIRMED** | "it did not need to be supported by an impact assessment or an open public consultation". It also cites a dedicated study and workshops, now mentioned |

**What must be true for the Texas example.** The Texas market must count as a competitive sector under the last part of Article 4(1a), its hub or zone as a bidding-zone equivalent, and a missing carbon price as zero. The first two look likely. If a missing price instead closed the route, the example would fail. If "either of the following" lets a producer choose the EU allowance price, the limit would be €46 and over three quarters of Houston day-ahead hours would qualify. The Commission's July 2023 questions and answers may address today's rule but could not be opened.

**One more gap.** The 60.3 g value comes from the new draft method. The act cited in Article 4(2a) gives no EU value and does not describe how to count imports.

## The numbers

| Number | Verdict | Check |
|---|---|---|
| Comparator 11.3 kg per kg | CONFIRMED | 94 × 120 / 1,000 = 11.28 |
| 70% saving needs at most 65 g/kWh | CONFIRMED | 0.3 × 11.28 / 52.5 = 64.5 g |
| 61 g is a break-even test | CONFIRMED | 94 × 65% efficiency = 61.1. The 18 g limit is likewise 28.2 × 65% = 18.3. The link is an inference |
| Plant costs €93–102 | CONFIRMED as estimates | Allowances €73.43. Gas €41.3/MWh at 56%; coal €12.7/MWh (about $100 a tonne) at 40%; lignite €12 assumed. Reasonable for 2025. Heat revenue and shutdown costs are left out |
| European hour counts | CONFIRMED | 8,760 hours each, no duplicates or blanks. Local time changes counts by at most two. **Sweden and Italy are national series, but the rule applies per zone** |
| Houston, 32% of hours, day-ahead | **WRONG** | The file's own [README](https://github.com/j-salha/ercot-electricity-analysis) says "15-minute settlement prices for the HB_HOUSTON hub, aggregated into hourly averages". It also lacks 122 hours. A complete real-time file gives 2,809 of 8,760 |
| Houston, day-ahead | **about 25%** | A [published summary](https://github.com/YJDCB/ercot-houston-market-analysis) of ERCOT's yearly day-ahead file: lower quartile $22.55, lowest −$0.10. The limit is $22.60 at $1.13 per euro. In a [June–August file](https://github.com/jliang120/GridShock), 18% of day-ahead hours qualify, against 23% in real time |
| US gas $3.52 | CONFIRMED | Mean of EIA's 12 monthly values: $3.53 |
| 15-minute prices since October 2025 | CONFIRMED, second-hand | The Commission's news item in search results; read directly only in the notes of a [forecasting project](https://github.com/antEVgre/Elprisprognos) that uses the data |
| Size table | Recomputed | Only the Texas row changes: 0.8 added and 0.5 replaced, instead of 1.1 and 0.6 |

## Fairness

- **The self-limiting argument is stronger than the note said.** The electrolyser's own demand helps set the price. If the price still ends below the limit, the plant serving that demand normally bid below the limit. In the EU this excludes most fossil plants at any volume. It leaves plants kept running below cost and stored hydropower that must be replaced later. In Texas it does not help, because gas plants can bid near €20.
- **The 160 g/kWh figure is weak evidence.** It is a one-year hourly regression by RGW, unreviewed. It covers €0–50, not the exact band, and counts cross-border changes as carbon-free. The comment now calls it "my regression".
- **The draft's own safeguards** are now stated: competitive markets only, with a link to the carbon price.

## What others have said

The portal showed 7 submissions on 19592 and 5 on 19515 on 25 December, the same as before. All were read, with their four attachments (of these, the two from Phoenix Energy Hydrogen are the same text; the 30-page Desertsolar paper was searched, not read in full). Submitters: Disa and Phoenix (both initiatives), Axpo, Desertsolar and four private individuals.

**Phoenix comes close to the first two points.** It asks to "avoid price-based eligibility where the operation demonstrably causes incremental fossil generation" and to "provide comparable, transparent treatment of third-country bidding zones, price and emissions data". Axpo supports the direct-line change that the comment questions.

## The comment, sentence by sentence

It is 3,762 characters, within the 4,000 limit, and discloses AI assistance. Statements of law rest on text read in full. These do not:

| Sentence | Rests on |
|---|---|
| "a quarter of day-ahead hours", "almost never fell below zero" | A third party's summary of ERCOT data |
| "my estimate of EUR 93-102" | Assumed efficiencies and lignite cost |
| "about 20 kg", "about 96 g/MJ", "about 8 kg" | An assumed 52.5 kWh per kg. At 50–55: 19–21, 92–101 and 8.0–8.8 |
| "some plants run below cost to avoid shutdowns" | General knowledge, consistent with the German data. No source read |
| "My regression on 2025 German data" | [RGW's own work](../industrial-heat/marginal/DE_STROMNEV.md), not rerun here |
| "per 15 minutes since October 2025" | Search results and one project's notes |
| "Power normally flows from low to high prices" | General market knowledge. Exceptions exist |

**Before signing,** the owner should be comfortable calling the estimate and the regression "my", and should check the portal again for new submissions.

## How it was checked

- **Read in full:** both drafts' articles and recitals, draft 19592's memorandum, Regulation 2023/1184, and all portal texts.
- **Read in part:** the 19515 annex (points 1–10 and the electricity section), Regulation 2023/1185 (points 5–6 and Part C), the 2024 amendment.
- **Calculated:** a rerun of [h2_rules.py](h2_rules.py) with both price files, and separate checks of time zones, duplicates and missing hours.
- **Not checked:** the literature figures marked [S] in the README, including the 10–30 kg range, 4.2 GW and life-extension costs. None is in the comment.
- **Unknown:** ERCOT's original day-ahead file, which plant set the price in Texas, and how certifiers treat producers with no carbon price.
