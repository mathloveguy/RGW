# What a capture machine is expected to cost, failures counted

> **Later findings (1 January 2027):** the owner's target changed to 3 % of today's cost by situation; no examined design meets it, expected or if it works ([3 % summary](../target3/README.md)).
>
> **Later findings (1 January 2027):** none of the passive or alternative paper machine designs examined is clearly cheaper than this hydroxide plant, and none has a defensible path below $50 ([passive design note](../passive_e20/README.md)).

AI model results from desk work, 1 January 2027. **Nothing was measured by us. No expert review. A second AI session checked and corrected this note ([below](#independent-check-1-jan-2027-second-ai-session)). Operators' targets are not results.**

Costs are 2025 US dollars per net tonne of CO2 taken from ordinary air and stored for 1,000 years or more (class A), capital charged at 7.5% a year, no credits or revenue. "Expected" is expected yearly cost over expected net tonnes, with failed plants counted. Tags: [S] read in an opened source, [N] sibling note, [D] computed by [`machines_e20.py`](machines_e20.py), [A] assumed or judged, [U] unverified.

## Findings

1. **A first large plant ordered today is expected to cost about $900 per net tonne** (modeled; STRATOS-like hydroxide and kiln, 500,000 t/y nameplate, about 236,000 expected net t/y). Median $900, 10th percentile $580, 90th "no removal" (15% of draws never run). Fewer than 1 draw in 1,000 is at or below $300; 4% are at or below $500. **$20 is not reached.**
2. **Last night's $249 was a mature-plant middle figure.** As a paper "nth plant" with failures and ranges counted it is **$289**.
3. **The real plants cost far more than the models.** STRATOS is now estimated to cost about $3,600 per yearly tonne of nameplate, about twice the capital of the study's "documented" early plant. Mammoth, as it runs, rebuilds to thousands of dollars a tonne.
4. **At a real site, the lowest expected cost of durable removal from air is the Rosignano wastewater case, about $605** (500-1,130 across consent odds) for about 410 t a year. Nothing is removed there today, and consent is judged 88% refused. The first machine is higher but has no site; it offers about 600 times the tonnage. The only plants operating and storing are machines, at more than $1,000 a tonne. On paper the lowest is a large wastewater works not known to exist, $56.
5. **By 2035, published learning rates alone give about $820 (range $600-910).** Assuming that reliability also catches up gives $690 ($435-900), but nothing supports that step.
6. **How fast a plant ramps up matters.** If it needs three to five years to reach its steady output, $916 becomes $1,020-1,070. If early output is poor but climbs to 85%, it is about $750 ([checks.csv](checks.csv)).

## The modeled plant

| $ per net tonne [D] | Documented-worst | Central | Best defensible | **Expected** | Median | 10th / 90th | ≤$100 / $200 / $300 |
|---|---:|---:|---:|---:|---:|---|---|
| First plant today, hydroxide and kiln, 500,000 t/y | 3,060 | 753 | 259 | **916** | 900 | 578 / no removal | 0 / 0 / 0 |
| First plant today, solid sorbent, 36,000 t/y | no removal | 1,530 | 335 | **2,420** | 2,530 | 1,350 / no removal | 0 / 0 / 0 |
| nth plant, **paper case**, hydroxide, 1 Mt/y | 390 | 249 | 184 | **289** | 284 | 247 / 335 | 0 / 0 / 66% |
| nth plant, **paper case**, solid sorbent, 1 Mt/y | 1,020 | 371 | 165 | **460** | 453 | 368 / 571 | 0 / 0 / 0.4% |

- **Restatement.** The script adds the `line:` cells of [`reconcile_machine/quote.csv`](../replication/reconcile_machine/quote.csv) and [`reconcile_amine/quote.csv`](../replication/reconcile_amine/quote.csv) and recovers 390 / 249 / 184 and 1,020 / 371 / 165 ([restated.csv](restated.csv)). The nth rows' first three columns are those notes' own figures.
- **nth plant** means the middle assumptions were achieved: 90% use, mature capital, 2% chance of failure [A]. Storage and pipeline follow the [after-capture rebuild](../replication/ancillary/README.md).
- **First plant** takes its capital and use from real plants. Every input with its range and tag: [inputs.csv](inputs.csv).
- **Decisions made for the operator:** the cheaper design (hydroxide), a low-carbon power site, and today's real plant sizes. The sorbent plant is small, so its row is not a like-for-like design contest.

Main first-plant inputs (low / likely / high):

| Input | Hydroxide | Basis |
|---|---|---|
| Installed capital, $ per yearly tonne | 1,700 / 3,200 / 4,500 | STRATOS 3,600 [S]; low is the study's early plant [N] |
| Share of nameplate captured | 0.35 / 0.70 / 0.90 | design 0.9; running plants do 0.4 or less; no hydroxide data [A] |
| Upkeep, tax, chemicals, share of capital a year | 2.5 / 4 / 5.5% | US laboratory 4.1% [N] |
| Energy use against design | 1.0 / 1.3 / 2.0 | Mammoth uses about twice its plan [S, other technology] |
| Chance it never reaches steady operation | 15% | judgment [A] |

## Real plants

| Plant | Nameplate | Delivered | Capital | Rebuilt $ per net t |
|---|---|---|---|---:|
| [STRATOS](https://www.energyintel.com/000001a1-c75d-dd9b-adff-ef7d920f0000), Texas | [500,000 t/y](https://www.ogj.com/energy-transition/news/55361290/oxys-1pointfive-expects-stratos-dac-plant-online-in-second-quarter-2026) design [S] | [over 2,000 t captured into stock](https://www.fool.com/earnings/call-transcripts/2026/11/10/occidental-petroleum-oxy-q3-2026-earnings-call-transcript/); none reported stored [S] | $1.8bn, estimated construction cost [S] | at nameplate 520-710; at half 910-1,200 |
| [Mammoth](https://www.cleanthinking.de/climeworks-mammoth-durchsatz-kosten-2026/), Iceland | 36,000 gross; 20-22,000 net at full build; 12 of 72 units | 675 t net removed and stored, first half 2026; 119 t a year earlier [S, operator] | ["low triple-digit millions"](https://www.canarymedia.com/articles/carbon-capture/worlds-largest-direct-air-capture-plant-starts-sucking-co2-from-the-sky) [S, claim] | **as it runs 8,000-31,000**; full build 570-2,200 (never built) |
| Orca, Iceland | 4,000 t/y | not published for Orca alone; [the Iceland total](https://heimildin.is/FGY3) is about 860 t/y [S] | [$10-15m](https://www.bloomberglinea.com/2021/09/12/worlds-largest-carbon-sucking-plant-starts-making-tiny-dent-in-emissions/) [S, operator, 2021] | as it runs not separable, at least 1,200; nameplate 360-740 |
| Heirloom Shreveport, Louisiana | 17,000 t/y | none reported | [$475m](https://www.opportunitylouisiana.gov/project/heirloom-carbon-technologies) [S] | at nameplate 3,400-4,500 |
| Hinwil, Switzerland (closed) | 900 t/y | not published | $3-4m [N, press] | at nameplate 420-720, capture only |

**Orca.** Heimildin gives no tonnage for Orca alone. The 876 t (December 2023 to October 2024), about 860 t a year and best year of about 1,000 t are Climeworks' Icelandic total, which includes Mammoth from May 2024. Orca cannot have delivered more than that total, so $1,200 is a floor and there is no upper value. The Mammoth row uses a different figure (675 t in the first half of 2026), so no tonnage is used twice.

No rebuild was possible for these:

- **Heirloom Tracy, California** (about 1,000 t/y): no capital or delivered tonnes found [U].
- **Deep Sky, Alberta:** [2.96 certificates](https://registry.isometric.com/issuance/iss_1KW8ZDHGB1S0HPKN) for 18 April to 11 May 2026 [S]; no capital.
- **Octavia, Kenya** (1,000 t/y target), **CarbonBox, China** (600 t/y), **a Climeworks-NICE plant in Inner Mongolia** (50,000 t/y, reported under construction) and **Aramco's 12 t/y test unit:** no delivered tonnes or capital found [U].

The rebuilds add the study's own energy, upkeep and storage assumptions ([plants.csv](plants.csv)). Operators state no audited cost. Claims seen: about $1,000 a tonne for Climeworks today; STRATOS's cost increases raise its cost per tonne about 10% (no level given). Stated shortfall reasons: Iceland's weather and weak capture at Mammoth; structural repairs to STRATOS's calciner supports. STRATOS was first due at the end of 2024.

## Which route is lowest

| Route, class A from air | Expected | Net t/y | Standing |
|---|---:|---:|---|
| Rosignano wastewater ([consent note](../consent_e20/README.md)) | about 605 | about 410 | real works, nothing removed yet; consent judged 88% refused |
| First large capture machine | 916 | 236,000 | modeled new plant; none of its kind has stored CO2 |
| Farm microbes, if real ([field data](../microbial/fieldcheck/README.md)) | about 1,000 | not established | effect unproven |
| Mammoth as it runs (not an expected value) | 8,000-31,000 | 1,350 | operating |
| Paper: wastewater works, 200,000 t/y alkali | 56 | about 11,600 | none found |
| Paper: thin waste lime; lime pools | 109-162; 154-332 | none documented | hypothetical ([expected](../expected/README.md)) |
| Paper: film machine; leachate | 244; 280 | none documented | unbuilt or unproven |
| Paper: nth capture machine | 289 | 768,000 per plant | middle assumptions achieved |

Class B and C routes (biomass, forests) are cheaper and are left out here.

## What carries the machine's expected cost

Inputs are released one group at a time, from all-favorable ($259) to expected ($916) ([waterfall.csv](waterfall.csv)). Step sizes depend on the order.

| Step | Change | Running total |
|---|---:|---:|
| Installed capital | +185 | 444 |
| Construction delay | +21 | 465 |
| Share of nameplate captured | +167 | 632 |
| Upkeep, tax, chemicals | +92 | 724 |
| Energy use, price, carbon | +98 | 822 |
| Storage and monitoring | +20 | 843 |
| Chance of never running | +74 | 916 |

**Evidence that would move it most** ([levers.csv](levers.csv), each input held at its 10th or 90th percentile):

1. **A year of STRATOS's stored tonnes against nameplate.** Use of 0.49 gives $1,190; 0.80 gives $767.
2. **Audited installed capital and its scope,** for STRATOS or a second plant. $2,350 per yearly tonne gives $714; $3,900 gives $1,110. We do not know whether $1.8bn includes wells.
3. **Actual upkeep and energy use:** about $80-90 each.

Power and gas prices and storage matter little here.

## By 2035

Learning rates are those the [learning note](../levers/learning/README.md) read (capital 5-19% per doubling); none has been observed for air capture. Deployment starts at 0.55 Mt/y of nameplate, mostly the not-yet-running STRATOS, and reaches 0.6, 1.5 or 4.5 Mt/y. The top is [BloombergNEF's pipeline](https://www.energyconnects.com/news/renewables/2026/september/carbon-removal-pioneer-climeworks-increases-co2-capture-sixfold/), of which it expects much not to be built [S].

| Expected, new plant in 2035 | Slow (0.6 Mt, 5%) | Middle (1.5 Mt, 8%) | Fast (4.5 Mt, 15%) |
|---|---:|---:|---:|
| Cost learning only | 911 | 823 | 601 |
| Plus reliability catching up [A] | 896 | 690 | 435 |

Only the first row uses learning rates that were read. The second row assumes three doublings give a mature plant's reliability. Nothing supports that number. Deployment scenarios and the rate chosen for each are also judgment ([future_2035.csv](future_2035.csv)).

## Limits

- The failure chance, share of nameplate, delay and energy overrun are judgment. With no failures the first plant is $843; with 30% it is $1,020.
- One project (STRATOS) anchors the capital. The hydroxide design has no operating record.
- "Never runs" loses 50-100% of capital; permit refusals before building are ignored (small).
- The 7.5% yearly charge is kept although early plants may be retired sooner.
- Energy prices at real plants are assumed. Occidental and Climeworks statements came partly through a page-reading tool or third-party transcript. Sources and refusals: [sources.csv](sources.csv).

Run `python3 -B machines_e20.py` (about 25 seconds, seed 20261231). Ledger rows: [ledger.csv](ledger.csv).

## Independent check (1 Jan 2027, second AI session)

**Reproduced.** Two runs gave byte-identical CSVs. README figures matched them except two stale ranges, corrected: Mammoth at full build 630-2,400 to 570-2,200, and Orca at nameplate 420-840 to 360-740.

**Sources reopened** (through a page-reading tool; only the first lines of the STRATOS cost article are free).

- STRATOS: $1.8bn is an *estimated construction cost*, 40% above the 2023 estimate, not money shown as spent. Whether it includes wells is not stated. Over 2,000 t captured, storage not mentioned. Full start-up *begins* about the end of 2026, with 2027 a ramp-up year.
- Mammoth: 675 t net, removed and stored, confirmed. The yearly 1,350 t is that figure doubled.
- Orca: the $10-15m was a search summary. It is now read, as an operator statement that includes site and storage.
- Heirloom: $475m is a plan for the first facility, about 17,000 t a year. The state's project page names two facilities, so scope stays unclear.
- Tonnes and capital are the operators' own statements throughout, except the press count for the Icelandic total.

**Simulation** ([checks.csv](checks.csv)).

| Test, first hydroxide plant | Expected |
|---|---:|
| As published, output constant for life | 916 |
| Climbs to its steady output over 3 / 4 / 5 years, from 20% | 1,020 / 1,040 / 1,070 |
| Drawn output is only year one; climbs to 85% in 3 / 4 / 5 years | 743 / 748 / 753 |
| Capital centered on STRATOS's own 3,600 | 1,030 |
| "Never runs" removed; or low output cut off at 0.50 | 843; 858 |
| Energy overrun capped at 1.6 | 899 |
| Storage 25 / 35 / 50 with wells outside the capital | 936 |

- **Output does not improve in the model.** The range 0.35-0.90 is a steady value, already kinder than Mammoth's first years, so the ramp to it is a missing cost. The delay input covers part of it. $916 stands as the headline, inside about $750-1,070.
- **Capital** is a fair reading but leans favorable: its most likely value, 3,200, is below the only real plant.
- **Double counting: small.** "Never runs" and low output are separate draws, but both lean on the same troubled plants. Mammoth's high energy use is probably partly due to low output. Removing either overlap changes the result by less than 10%.
- **Storage** agrees with the [hub](../hub_e20/README.md) and [after-capture](../replication/ancillary/README.md) notes only if STRATOS's capital includes its compressor and wells. If not, see the table. The sorbent plant's 25-100 is low for 36,000 t a year, but storage is a small part of $2,420.

**nth plant.** The 390 / 249 / 184 and 1,020 / 371 / 165 match the [roadmap](../roadmap/README.md). $289 follows because the capital range leans upward. The after-capture note's own correction would put the middle case nearer $260.

**2035.** Capital rates of 5, 8 and 15% lie inside the 5-15% read for this design. The reliability catch-up was not read anywhere, so the headline now rests on the first row: $820 (600-910), not $690-820 (435-910).

**Ruling.** "Documented" covered three different things and is now split. No real site and no first plant comes in at an expected $300 or less. For the summary page:

> At a real site, the lowest expected cost we found for durable removal from ordinary air is about $605 a tonne, for about 410 tonnes a year at the Rosignano soda works in Italy, where nothing is removed today and permission would probably be refused; a first large capture machine is expected to cost about $920 ($750-1,070 depending on how fast it reaches steady output) for about 236,000 tonnes a year, and none of that kind has yet reported storing a tonne.
>
> On paper the lowest is about $56 a tonne for about 11,600 tonnes a year at a wastewater works larger than any we found, against about $290 for a mature capture machine storing about 770,000 tonnes a year.

**Not checked:** Deep Sky, Octavia, CarbonBox, the Gobi plant and Aramco; the full STRATOS cost article; real power and gas prices.

Corrected after the source audit (1 Jan 2027): the Orca tonnage is the Icelandic total, not Orca alone. Orca's as-run cost is now not separable, at least $1,200 (was $1,200-2,600). No expected cost moved.
