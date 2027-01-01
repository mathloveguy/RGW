# Are the study's costs too high? A test against projects that really operate

> **Later findings (1 January 2027):** the registry has now issued 9,005 credits to Halifax, and a rebuild finds that one model about twice too high; no general correction follows ([calibration note](../calib_e20/README.md)).

AI model results from desk work, 1 January 2027. Nothing measured by us, nobody contacted, no expert review. **A price is not a cost.** US dollars per net tonne of CO2. Tags: [S] opened source, [N] sibling note, [D] computed, [A] judged, [U] recalled or seen only in a search summary. `python3 -B operating_e20.py` (about 11 s) rebuilds [projects.csv](projects.csv) and [bridge.csv](bridge.csv); links and refusals are in [sources.csv](sources.csv).

## Findings

1. **Published documents do not settle it.** Neither operator has published audited costs. Between about half and seven tenths of the gap between our models and the contract prices stays unexplained: 58% (Halifax) and 71% (river) after like-for-like steps, 48% and 53% only if three further adjustments that no document supports for these tonnes are also granted.
2. **Part of the gap is a mismatch.** Our figures were for smaller operations and count refusals and failures; the prices do not. Correcting that closes **42%** of the gap at Halifax and **29%** for the river [D]. The size comes from the contracts; how cost falls with size is our assumption.
3. **The remaining models are still 3.6 and 4.5 times the prices.** Either they are too pessimistic, or the prices are below cost, or both.
4. **For the river it cannot be told either.** The contract price would be hard to reconcile with the yield measured on the Kvina, but the contract is for Nova Scotia (and perhaps other sites), not for the Kvina, and CarbonRun's founder puts the method's current cost at about the price.
5. **We found no sign that all the study's levels are too high, and no proof that they are not.** No correction factor is justified.
6. **The $20 answer for durable removal from ordinary air at real places does not change.** In a what-if that divides them by the worst ratio (5.9), its expected figures stay at $60 or more; a larger error is not ruled out by this.

## What is documented

| | Halifax (Planetary) | Kvina river (CarbonRun) |
|---|---|---|
| Verified | [625.6 t](https://www.planetarytech.com/planetarys-summer-2025-update/), 2024 operations; uptake modeled [S] | [76.69 t](https://isometric.com/writing-articles/how-the-worlds-first-river-alkalinity-enhancement-credits-were-quantified) from 1,480 t of extra limestone, 97 days of 2025 [S] |
| Forward contract | [$31.3M for 115,211 t](https://frontierclimate.com/portfolio/planetary), 2026-30: $272 average | [$25.4M for 55,442 t](https://frontierclimate.com/portfolio/carbonrun), 2025-29: $458 average; starts with Nova Scotia, not a Kvina price |
| Monitoring | included in the price [S] | included in the price [S] |
| Cost statement | none for actual cost; a [grant record](https://search.open.canada.ca/grants/record/nrc-cnrc,172-2025-2026-Q2-1032025,current) gives a *target* below $250 "with the most efficient feedstock" [S] | "about US$460" [currently](https://www.scotiabank.com/ca/en/about/perspectives.articles.impact.2025-04-dalhousie-carbonrun-river-rocks-carbon-dioxide.html), said by CarbonRun's founder, a Dalhousie researcher, quoted by a bank that funds the monitoring work; no project named; not an account [S] |
| Public and research money | CAD 455,300 for this site; Dalhousie University did tracer tests and modeling [S] | CAD 674,880 in three federal awards; [$1M](https://frontierclimate.com/writing/carbonrun) from Stripe; a bank grant to Dalhousie for the monitoring method [S] |
| Investors | [over CAD 22M](https://betakit.com/?p=378767) raised by 2024 [S] | amount not found |
| Site and alkali | power-station outfall; who pays the host or what the alkali costs is not stated | added to an existing liming programme |

No source links a grant to particular tonnes, so "subsidized price" is an inference.

## The bridge

Model: [pruned_e20](../pruned_e20/README.md), rows `magnesia` and `river`, central odds. Steps are cumulative; their order affects their size.

| Step | Halifax | Share of gap | River | Share of gap | Support |
|---|---:|---:|---:|---:|---|
| Model as published | 1,470 | | 2,690 | | |
| Contract's yearly size | 1,090 | 32% | 2,060 | 28% | size documented, scaling judged |
| Permission held, refusals not counted | 1,080 | 1% | 2,050 | 0% | documented for the small trials only |
| No failure or early stop | 968 | 9% | 2,050 | - | partly documented |
| Capital and studies written off | 922 | 4% | 1,980 | 3% | judgment |
| Overhead carried elsewhere | 880 | 3% | 1,690 | 13% | judgment |
| Monitoring paid by others | 845 | 3% | 1,650 | 2% | contradicted by the buyer's page |
| Contract price | 272 | **48% unexplained** | 458 | **53% unexplained** | |

The 7.5% capital charge matters little: capital is about 5% of the Halifax model and 2% of the river's. At the tonnage really verified the models give about $3,300 and $13,400.

**What is left is alkali and crew.**

- **River (yield from Norway, price from a Nova Scotia contract).** Kvina yielded 0.052 net t per tonne of extra limestone. At $458 that pays **$24 per tonne of limestone for everything**: stone, haulage, dosing, staff and monitoring, if Nova Scotia did no better [D]. It is one 97-day first season. Our model assumes about $57 for the stone alone [A]. Norway's [2005 programme](https://nasco.int/wp-content/uploads/2020/02/CNL0534.pdf) works out at very roughly £100 a tonne [D: £4M over the 40,000 t "required", not the amount used]. The price would cover our model's costs only at about 0.24 t per tonne, 4.6 times Kvina's yield. We found no published Nova Scotia yield.
- **Halifax.** The model needs 1.4 t of magnesia per net tonne at an assumed $467 each. An operator plan for a UK pilot lists [supplier magnesium hydroxide](https://assets.publishing.service.gov.uk/media/6281f2ed8fa8f5561bd6b806/planetary-hydrogen-phase-1-report.pdf) at about £830 (ex Rotterdam) to £1,200 (delivered) a tonne [S], about $1,300 or more per tonne of CO2 before any other cost [D; exchange rate U]. The same table gives natural brucite at US$699 a tonne before shipping. These are small-pilot offers in the UK for magnesium hydroxide, not what Halifax buys (magnesium oxide, per the registry operator). They suggest that $272 needs much cheaper material than this, or a loss; they do not show which. Our other lines alone come to $323, so our crew cost may also be too high. Better uptake cannot close this gap: it would exceed what magnesia can chemically absorb.

## Are the study's levels too high?

Our figure against the best comparison for other operations ([projects.csv](projects.csv)):

- Slurry in caverns, Kansas (85,041 t issued [N]): $420 counting any storage, against a $382 contract average: 1.1 times. Counting only proven 1,000-year storage, $840: 2.2 times.
- First large capture machine: $916, against the $822 [sellers say they need](https://trellis.net/article/carbon-removals-survey-buyers-sellers/): 1.1 times.
- Climeworks' Mammoth: the operator's figure of about $1,000 is inside our range for a full plant ($570-2,200), far below our range as it runs ($8,000-31,000) [N].
- Buried wood (class B): $157, against Graphyte's stated $100 for a different design: 1.6 times.
- Ethanol-plant CO2, ADM (not air capture): $75, against $73.61 of reported project spending.

(The Vaulted ratio is 2.2 on the stricter reading.) These show no general bias, but they are weak tests: our ADM model was built from ADM's own report, the survey records wishes, and the rest are prices or company statements.

- The large excess is in **bought alkali put into water**: 3.6 times (outfall) and 4.5 times (river) if the prices cover full cost, less if they do not. Neither model was independently rebuilt.
- **Magadi and Rosignano** buy no alkali, so the largest doubtful line does not carry over. Crew, monitoring and permission lines do, and have not been tested.

**Effect on $20.** Dividing by 5.9 is a stress test, not an estimate. Magadi would be $95, Rosignano $103, the capture machine $156 and the Qingzhen heap $60. To reach $20 they would have to be 28, 30, 46 and 18 times too high. Arithmetically the same division would also put ethanol CO2 (not air capture), buried slash, the best Acre forest design (not durable) and the wastewater paper case (no site) under $20 ([bridge.csv](bridge.csv)). **That is not a finding that any of them passes:** nothing supports applying the factor to them, and ADM's reported spending argues against it for ethanol.

## For the summary

"For two projects that add alkali to water and have verified tonnes, the study's models come out five to six times the forward-contract prices (not costs); size, permits and failures explain only 29-42% of the gap, published documents cannot say whether the models are too high or the prices below full cost, and no correction is applied (a what-if division by 5.9 would still leave the real-place expected figures for durable removal from ordinary air at about $60 or more)."

## Limits

- Web pages were read through a page-reading tool. Contract averages hide yearly prices, and delivery under these contracts is not shown.
- No input was changed after the first result; only check rows, labels and sources were added.

## Independent check (1 Jan 2027, second AI session)

**Confirmed.** The script reruns byte-identically. Re-read: 625.6 t (Tufts Cove, 2024); 76.69 credits from 1,480 t of extra limestone over 97 days (Kvina); $31.3M / 115,211 t, 2026-30 = $272 and $25.4M / 55,442 t, 2025-29 = $458, both Frontier buyers, monitoring included; the below-$250 target; the about-$460 statement; Norway's NOK 45M and 40,000 t; the magnesium hydroxide offers. Bridge shares, the 3.6 and 4.5 ratios, $23.7 per tonne of limestone and the stress divisions recompute. Other pages were not re-read.

**Changed.** "About half unexplained" -> 58% and 71% after like-for-like steps (48% and 53% only with unsupported adjustments). "River evidence leans towards a price below cost" -> cannot be told, because yield and price come from different places. The $460 is attributed to CarbonRun's founder. The UK offers are marked as a different product, place and scale. The $20 what-if is worded as arithmetic, not a pass. The summary sentence is rewritten.

**Verdict: undetermined, no correction factor justified.** The size of the residual tempts the reading "models too high", and our crew and alkali inputs are judgment. Against it, both sellers are early and grant-supported, and a forward price need not cover cost. Neither reading has an account behind it. "Explained share" depends on the order of the steps and on an assumed cost scaling stretched to several sites' worth of tonnes.
