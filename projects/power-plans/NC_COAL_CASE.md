# What happened to the North Carolina coal-dispatch claim?

24 December 2026. AI reading of public records. This is not legal advice or expert review. Nothing has been sent to anyone.

**We still do not know how the Commission ruled. We could not open its order in docket E-2, Sub 1358, and found no party copy of the order, the company's rebuttal or the Public Staff's testimony.**

The Commission's document server (starw1.ncuc.gov) refused our one scripted request (HTTP 403). An ordinary browser session from our location got the same block page the same day. We did not try to get around it. The [docket search](https://starw1.ncuc.gov/NCUC/page/Dockets/portal.aspx), opened from a network the server accepts, is the next step. Our searches were short.

## What was claimed

Michael Goggin testified for the Southern Alliance for Clean Energy and Sierra Club on 2 September 2025 ([testimony](https://cleanenergy.org/wp-content/uploads/2025.09.02-PUBLIC-REDACTED-Direct-Testimony-of-M.-Goggin.pdf); page numbers are the printed ones).

- He tested each hour from April 2024 to March 2025 at Mayo and the four Roxboro units (pages 3 and 10).
- He counted net losses from units that Duke Energy Progress (DEP) marked "must-run" or otherwise ran uneconomically, after start-up costs (pages 3 and 10).
- He compared unit marginal cost with DEP's hourly system lambda, and checked against a day-ahead market price in the neighbouring PJM grid (pages 10–12).
- He asked the Commission to disallow the net losses. **The amount is blacked out** (pages 4 and 25).
- He also asked for changes to dispatch inputs and must-run use, no coal supply or transport contracts with minimum-delivery penalties, and better timing of unit tests (pages 4–5).
- He endorsed another party's proposal for sharing fuel costs between Duke and customers (page 24).

## Documents

| Document | Filer and date | Pages | What it says |
|---|---|---|---|
| [Direct testimony](https://cleanenergy.org/wp-content/uploads/2025.09.02-PUBLIC-REDACTED-Direct-Testimony-of-M.-Goggin.pdf), E-2 Sub 1358 | Goggin, 2 Sep 2025 | 3–5, 10–12, 24–25 | As above |
| [Hearing list](https://www.ncuc.gov/hearings/hearings.html) | Commission | — | Sub 1358 expert hearing set for 29 Sep 2025 |
| [Rate-case order](https://www.selc.org/wp-content/uploads/2026/11/2026-Duke-Energy-Progress-Rate-Adjustment-Order.pdf), E-2 Sub 1380 | Commission, Nov 2026 | 187, 189, 196 | Fuel factors approved in Sub 1358 took effect 1 Dec 2025 (a Duke witness's testimony, recited on page 187). Page 196 records a witness's acknowledgment that fuel-cost sharing proposals had been denied, including in Sub 1358 |
| [Carbon plan order](https://www.selc.org/wp-content/uploads/2026/11/2026-11-17-Carbon-Plan-and-Integrated-Resource-Plan-Order.pdf), E-100 Sub 207 | Commission, 16 Nov 2026 | 180, 185 | Accepts Duke's coal retirement analysis for planning. Requires an updated one with the next plan that keeps weighing coal risks |
| [Public notice](https://s3.amazonaws.com/ipublishmedia.marketplace.mcclatchy/AdvertImages/notices/IPL0370663/CLT_RAL_AP152941_DUKE_ENERGY_092026_3_COLS_X_14.25.pdf), E-2 Sub 1398 | DEP notice, 2026 | 1 | DEP's 2026 fuel case. Hearing 15 Sep 2026; new rates expected about 1 Dec 2026 |
| [Rate-case order](https://www.selc.org/wp-content/uploads/2026/11/2026-Duke-Energy-Carolinas-Rate-Adjustment-Order.pdf), E-7 Sub 1329 | Commission, Nov 2026 | 285 | Calls the order in Duke Energy Carolinas' (DEC) 2026 fuel case, E-7 Sub 1334, "forthcoming" |

## What was and was not decided

- **Decided:** new fuel factors in Sub 1358, effective 1 December 2025. The rate-case passage above also indicates that fuel-cost sharing was refused there.
- **Not known:** whether any coal cost was disallowed, what the Commission said about must-run or self-commitment, whether it ordered a report or study, what Duke or the Public Staff answered, and whether any settlement covered the point. New fuel factors do not show that the claim was rejected.
- **Not found:** a text search of the three November 2026 orders above found no mention of must-run units or an uneconomic-dispatch claim about these coal plants. The carbon plan order uses "uneconomic dispatch" for a transmission-modelling matter.

## Our figures beside his

[coal_losses.csv](coal_losses.csv) holds **calendar-year** rows, not monthly ones. **We cannot state a figure for April 2024 to March 2025.** We did not rerun the download script.

| csv row | Fuel cost per MWh | Lambda per MWh | Losing months | Cost above lambda, losing months |
|---|---:|---:|---:|---:|
| CPLE, Roxboro, 2024 | $48.15 | $26.27 | 11 | $148.2 million |
| CPLE, Roxboro, 2025 | $47.40 | $43.25 | 10 | $60.9 million |
| CPLE, Mayo, 2024 | $43.65 | $31.19 | 7 | $14.8 million |
| CPLE, Mayo, 2025 | $44.00 | $47.93 | 7 | $5.6 million |
| **Goggin, Mayo and Roxboro, April 2024 – March 2025** | | | | **blacked out** |

His period falls inside 2024–2025, and monthly losses are never negative in our method. So our method's figure for his period is at most $229 million for both plants ($209 million Roxboro, $20 million Mayo). This caps only our own measure. It is not a cap on his result or on any amount the Commission could disallow: it covers whole plants, not North Carolina's retail share, and hourly losses can exceed losses netted over a month.

The methods also differ. We net hours within a month, use average delivered coal prices, count fuel only and ignore start-up costs ([method](COAL_LOSSES.md)). His hourly test counts start-up costs. Both count must-run operation.

## What a reader could ask, and where

**First, read the Sub 1358 order.** Also check the orders and testimony in E-2 Sub 1398 and E-7 Sub 1334. We could not confirm whether either has been decided on 24 December 2026, or whether anyone raised coal commitment there. The [hearing list](https://www.ncuc.gov/hearings/hearings.html) marks the 2 June 2026 expert hearing in Sub 1334 as cancelled.

The next chances are the 2027 fuel cases. We found no docket numbers for them. [Rule R8-55](http://reports.oah.state.nc.us/ncac/title%2004%20-%20commerce/chapter%2011%20-%20utilities%20commission/04%20ncac%2011%20r08-55.pdf) (paragraphs b, c, f, h and i) sets the schedule. The dates below are our calculation from it; a Commission scheduling order controls. The Commission has approved the combination of the two utilities from 1 January 2027 (carbon plan order, pages 77 and 180); we did not check how that changes these cases.

| 2027 case | Test period | Company files by | Others file testimony by | Hearing |
|---|---|---|---|---|
| Duke Energy Carolinas | calendar 2026 | 23 February | 11 May | 1 June |
| Duke Energy Progress | April 2026 – March 2027 | 15 June | 31 August | 21 September |

**Fuel charges can now also change between the yearly cases (added 25 December 2026).** A 2025 state law, Senate Bill 266, lets Duke recover fuel costs at shorter intervals. In April 2026 Duke [asked for higher fuel charges from 1 June](https://www.wunc.org/2026-04-17/duke-energy-announces-plans-for-809-rate-hikes-in-june), partly for January's storms. The yearly dates above may therefore not be the only chance to raise the question. We have not read the law's text or found the docket. A search summary of Duke's rider sheet names an order of 8 May 2026 in "Sub 1358B"; we could not open the sheet.

**South Carolina reviews the same utilities' fuel costs, and its document server opens.** Testimony there says Duke may [adjust the coal price it uses to schedule plants](DUKE_COAL_PRICE.md), a method Duke Energy Progress began on 15 May 2023. That bears on question 2 below.

The company must show its fuel costs were reasonable and prudent (paragraph k). Useful questions:

1. In which hours was each coal unit marked must-run, and why?
2. What coal price was used to commit units, and what was paid?
3. What minimum-delivery or penalty terms applied?
4. What did the Commission order in Sub 1358, and has DEP done it?

Duke's next carbon plan is the 2027 one. The [2026 order](https://www.selc.org/wp-content/uploads/2026/11/2026-11-17-Carbon-Plan-and-Integrated-Resource-Plan-Order.pdf) (page 180) requires the coal retirement analysis with it. We did not find its docket number or filing date.

## Limits

- Fuel cost above marginal cost does not by itself show imprudence. Contracts, start-up costs, reliability and must-run needs are not public.
- The testimony is one side's case, and its key results are hidden.
- The two rate-case and carbon-plan sources are party-hosted copies of Commission orders.
- The posted rule text lists amendments through 2018. We did not check for later ones.
- Not finding a ruling in other documents is not evidence of what the ruling was.

## Second check, 24 December 2026

A second AI session compared this note with the local copies of the testimony, the three orders, the hearing list, the notice and the rule. This is an AI check, not legal review. It confirmed the testimony's figures and pages, the dockets, pages and dates of the orders, the rows behind the $229 million and the dates computed from the rule. It corrected five statements: the $229 million caps only our own measure; both methods count must-run operation; one fact on page 187 is a witness's testimony as recited; one phrase about contracts; and the planned combination of the two utilities was missing. Not rechecked: the server block, and the status of two other dockets.
