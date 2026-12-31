# Cheapest published air-CO2-removal costs, as of 31 December 2026

This is a reading of published sources by an AI, with no expert review. `claims.py` rebuilds `claims.csv` (51 rows, with scope notes), `ledger.csv` and `sources.csv`. Tags: [S] read in a source opened this session, [A] assumed, [D] computed, [U] unverified. Links are in `sources.csv`; the key is given in brackets.

## Findings

**No source found shows a measured, all-in, net removal cost at or below $5/t.** For direct air capture (DAC) we found no audited measured cost per net tonne at all. What exists is prices, models and developer statements. Figures below $20/t do exist, but each is a best case, a partial cost, a rejected method or a reversible land route (flagged below).

| Benchmark | $/t | Ratio to $5 | What is inside |
|---|---|---|---|
| Lowest disclosed average price, any durable method: biomass direct storage | 61 | 12x | Price, not cost [S, cdrfyi] |
| Lowest DAC contract price: Google–Holocene | about 280 without subsidy; buyer pays 100 | 56x; 20x | Delivery by early 2030s. The $180 US tax credit comes on top of the $100. Price, not cost [S, googleblog, trellis] |
| DAC disclosed average price | 516 | 103x | Publicly disclosed prices; averaging period not shown [S, cdrfyi] |
| Lowest peer-reviewed long-run DAC forecast (Fasihi, 2050) | EUR 32, about 37 | about 7x | Capture only, free waste heat, Morocco wind/solar/battery [S, fasihi]; FX 1.15 [A] |
| Lowest long-run DAC forecast **with storage**, setting aside item 11 below (Young, lower bound) | 100 (2019 USD) | 20x | Needs 15–19% learning rates, 50% less energy, cheap energy [S, young] |
| Median long-run DAC with storage (Sievert, 1 Gt) | 341–374 | 68–75x | 2022 USD, 7% discount rate; 90% intervals span 226–835 [S, sievert_full] |
| Lowest developer claim for DAC (Prometheus; Global Thermostat) | under 50 | under 10x | Capture only; no storage; not audited. The Global Thermostat preprint itself gives about $100 for energy plus capital at moderate prices [S, prometheus, eisenberger] |
| Reforestation credits, average traded price, H1 2026 | 9.12 (rated BB or lower); 28.55 (BBB or higher) | 1.8x; 5.7x | Price, not cost; reversible, class C [S, sylvera_q2] |

Other disclosed averages from CDR.fyi: biochar $136, BECCS $220, enhanced weathering $352, alkalinity enhancement $395, direct ocean removal $1,331 [S]. The all-durable average fell from $490 (2023) to $320 (2024) [S, cdrfyi2024]; the home page now shows $335 [S, cdrfyi]. Only 1.9 of 50.8 Mt contracted had been delivered [S, cdrfyi].

## FLAG: every claim found at or below $20/t

1. **Ocean iron fertilization, $7 per tonne of carbon = $1.9/t CO2** (Emerson 2024, peer-reviewed model) [S+D]. Assumes best-case productivity and export, and **no verification cost**. The preprint states that overhead, administration, regulatory compliance and nutrient robbing are also left out [S, emerson_pre]. Worst case is $1,500/t C.
2. **The same with verification: $21–24/t C = $5.7–6.5/t CO2** (aerial–ship) [S+D]. These are the published abstract's figures; the preprint's $23–25/t C would be $6.3–6.8. This is the lowest modeled figure that includes verification, but it has the same exclusions, and every parameter is at its best value at once. Even so, 65% of the exported carbon returns to the air. The intermediate case is $23–26/t CO2. Durability is shorter than geological storage, and the result is not field-validated at this cost.
3. **Ocean fertilization "under $10"** (State of CDR 2026) assumes high export efficiency; the low-efficiency end exceeds $10,000 [S, socdr10]. Ward 2025 gives about $200 first plant, $180 mature, and $25 to $53,000 from best to worst case, varying monitoring and ocean losses together [S, ward].
4. **Afforestation/reforestation, $5–53/t** (wider literature $0–240) [S, socdr10]. Implementation and opportunity cost only; no monitoring or transaction cost; reversible (durability class C). Busch 2024 models 24 Gt over 30 years below $20/t [S, busch]. Credits are listed from $6.94 [S, carbonmark].
5. **Soil carbon, down to minus $45/t** [S]: relies on crop-yield revenue, which the $5 test excludes. Class C.
6. **Biomass burial, $10–200/t** [S]: excludes monitoring; durability still needs proof.
7. **Coastal wetland restoration from $11/t** (grey literature) [S]; class C.
8. **Lackner 2013: $1–2/t** is the cost of the **thermodynamically required energy only**, not a plant [S, lackner].
9. **Fan and vacuum electricity about $10/t** (400 kWh/t at $25/MWh) is one component of a DAC plant [S, eisenberger].
10. **NASEM 2019 "$18/t"** lower bound, generic solid sorbent: $18 in the first version, $25 in the published one. The report, as quoted in the preprint, calls the lower bound "perhaps not realistically achievable" and favors $88–228 [S, eisenberger; the report itself would not open].
11. **DAC with storage at $16/t (2–123), and $36/t (7–236) for solid sorbent** (Sievert 2024, single learning rate, 1 Gt). The authors show these only to reject the method: it lets mature parts such as compressors keep getting cheaper. Their own result is $341–374 [S, sievert_full].

Just above $20: dunite weathering $29–70/t, before monitoring (the paper tests $5–20 more) and at 25 °C rates; $84–232 with a temperate factor [S, mannheim]. Vesta claims "as little as $35" for olivine sand, with no basis given [S, vesta].

None of these is a demonstrated all-in DAC cost. Items 4–7 are land or biomass routes, outside engineered air capture.

## Is there a floor?

Two published arguments disagree.

- **Thermodynamics does not forbid $5.** Lackner's abstract puts the required energy "as small as $1 to $2 per metric ton" [S].
- **Empirical separation experience says far higher.** House et al. 2011 (PNAS) extrapolate the Sherwood plot (cost rises as concentration falls) to a total system cost "on the order of $1,000 per tonne" [S, house_pubmed]; the Dahmus–Gutowski pollutant constant of $0.001 per kg of mixture gives about $2,500/t, and an acid-gas fit more than $1,100/t. They expect more than 400 kJ of work per mole and second-law efficiency below 10% [S, house]. These are analogies, not physical limits.
- The repository's own bound for a purchased-energy sorbent plant with 15 MPa output is $5.37/t (`../../airlab/`), from AI calculation.

A system line matters regardless of capture: compression typically costs $10–30/t, onshore storage with monitoring "a few dollars to less than" $25, offshore $5–55, and pipelines a few dollars per tonne per 100 km [S, socdr10]. **A route that delivers compressed gas to geological storage already exceeds $5 before capturing anything**, on these typical figures. Only routes that skip that chain (mineral, ocean, biomass) or cut it far below typical can qualify.

## Levers the literature credits, with effect sizes

| Lever | Quantified effect | Source |
|---|---|---|
| Learning and scale (20 years of deployment) | DAC capture 222 → 54 EUR/t, 2020–2050 (−76%) | Fasihi [S] |
| Same, with storage | First plant $1,300–3,100 → $170–730 at Gt/y (solid sorbent; different cases, not one trajectory) | Young [S] |
| Free waste heat | 54 → 32 EUR/t in 2050 (−41%) | Fasihi [S] |
| Cheaper capital | Capital recovery 12.5% → 7.5%: $232 → $168 (−28%) | Keith [S] |
| Mature-plant financing and contingency | $168 → $126 (−25%) | Keith [S] |
| No compression, free oxygen | $168–232 → $94–130, different configuration | Keith [S] |
| Investment grants (a transfer, not a cost cut) | Median first-plant cost −68% | Young [S] |
| Coordinated policy and finance | Status quo $300–400 versus $200 or less | BCG 2023 [S] |
| Sorbent and mechanical upgrades | Capture more than doubled and operating cost more than halved in upgraded units (developer statement) | Climeworks via press [S] |
| Sorbent lifetime and price | Said to be central; **no number verified** | Azarabadi and Lackner [U] |

Setting aside the single-rate curves in item 11, the most optimistic published DAC estimate that already includes these levers is still about seven times $5, and without storage. Do not multiply the percentages: they come from different plants and overlap.

## 2025–2026 reality check

- **Climeworks Mammoth:** 675 t net removed in the first half of 2026 (119 t a year earlier) [S, cleanthinking]. Doubled, that is about 1,350 t/y [D]. The 36,000 t/y design is gross; Climeworks gives 20,000–22,000 t/y net for the full plant [S, cleanthinking], so output is about 6% of it. Only 12 of 72 containers are built, so it is roughly 37–40% of the installed net share [D]. Operating cost per tonne is said to have more than halved, but no figure was disclosed [S, energyconnects]. Two upgraded containers reportedly reach design performance.
- **Stratos (500,000 t/y design [U]):** over 2,000 t captured during commissioning; calciner structural repairs; cost has risen; full start-up targeted around end 2026 [S, oxy_q3, third-party transcript]. An older estimate put its cost at $400–500/t, later plants under $250 [S, payne].
- **Exits:** Noya shut down and Climeworks laid off 10% in May 2025 [S, mittr].
- **Policy:** a DOE list reported in October 2025 showed both large US DAC hubs as terminated; DOE did not confirm it [S, heatmap]. The US 45Q credit is up to $180/t for DAC [S, wef]; it is a transfer and excluded from the $5 test. EU certification rules for DAC with storage were reported adopted in February 2026 [U].
- **Targets:** the US Carbon Negative Shot goal is under $100 per net tonne including storage, 20 times this study's target [S, doe_cns]. BCG puts today at $600–1,000 [S].

## What was not established

- Publisher pages for Keith (403) and several paywalled papers: Fasihi is abstract-only, so its discount rate, lifetime, capital cost and dollar year are unknown here. A hosted copy of the open-licensed Keith article was used.
- Azarabadi and Lackner 2019: truncated abstract only. Dahmus and Gutowski: their numbers are taken through House. NASEM chapter and the IEA 2025 commentary did not load.
- No current price or cost statement was verified for Phlair, Octavia, Avnos, RepAir, Mission Zero or Spiritus; Heirloom's $100 target is [U].
- CDR.fyi averages mix years, volumes and contract types, and cover disclosed prices only.
- Dollar years differ (2016–2026). Table values are as published; `ledger.csv` restates some to 2025 dollars with assumed CPI factors.
- The search for very cheap claims was short. Absence here is not proof that none exists.

## Independent check (31 Dec 2026, second AI session)

**Re-opened:** CDR.fyi, Holocene, Young, Sievert, Keith Table 2, Mammoth, Ward, State of CDR chapter 10, the Eisenberger and Mannheim papers; abstracts of Fasihi, Emerson, Lackner and House.

**Held:** no measured cost at or below $5; all ten CDR.fyi method prices; Fasihi EUR 54/32; Young $100–1,350; Sievert $341–374; 675 t net at Mammoth; the carbon-to-CO2 conversions; forestry $5–53; storage-chain costs. Brief searches found no erratum or retraction.

**Corrected:**
- Holocene $100 → $100 plus a $180 tax credit, about $280 unsubsidized.
- Mammoth 3.8% and 22% (net against gross) → about 6% and 37–40% (net against net).
- Mannheim DAC $245–1,076 "no subsidy" → after the tax credit.
- Dunite $29–70 "including MRV assumptions" → excluding MRV.
- Ward's $25–53,000 → a joint best-to-worst case, not monitoring alone.
- NASEM $18 → $25 in the published version, second-hand.
- Sievert → full text read, 2022 USD.

**Added:** Sievert's rejected curves, reforestation credits, Busch, Vesta, Emerson's exclusions.

**Not checked:** Fasihi and Emerson's journal version (publisher 403; for Emerson's full text the preprint was used, whose best cases are $23–25/t C; the published abstract, re-read later the same day through OpenAlex, gives $21 and $24, so the table's $5.7–6.5/t CO2 stands); the full text of House (bot check), so $2,500 and $1,100 rest on the first session; the Prometheus and Payne pages (403; a second trade report repeats the Prometheus claim); IEA, BCG, policy items and company exits.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Ocean iron.** The published $1.9 and $5.7-6.5 with verification take every input at its best. The [ocean rebuild](../replication/ocean/README.md) puts the lowest defensible figure at about $16 and the central at $161, counting what is still out of the air after 100 years. The $3.58 for electrochemical iron covers hardware only; on the study's central physics it is $261.
- **Biomass burial.** The published $10-200 leaves out monitoring. Rebuilt with decay methane and monitoring, buried wood is $72-91 central (about $180 if branches decay as in landfill tests) and $25-47 best, class B ([biomass rebuild](../replication/biomass/README.md)).
- **Magnesia looping.** The $100-540 carried in `claims.csv` is a published forecast at 1 Gt a year. At 1 Mt a year the [looping rebuild](../replication/looping/README.md) supports neither its low end nor its midpoint: $681 central and $222 best for magnesia, $421 and $186 for calcium.
- **Settled figures for comparison.** The study's own machine cases are now $249 central and $184 best for the calcium loop, and $371 and $165 for solid amine, all-in ([calcium loop](../replication/reconcile_machine/README.md); [amine](../replication/reconcile_amine/README.md)). The plain reading is about $250, range $165-390 ([frontier](../frontier/README.md)). Both best cases lie above the lowest forecast ($124) and below the medians ($372-408). The after-capture rebuild gives compression $15-19 and storage about $9 per tonne stored ([after-capture rebuild](../replication/ancillary/README.md)), inside the ranges in this note.
- **Dollar year.** The forecasts are in the price year of each paper. In 2025 dollars the [dollar-year audit](../basis/README.md) gives $124 for Young's lowest value (from $100, 2019 dollars) and $372-408 for Sievert's medians (from $341-374, 2022 dollars). The $516 is an average of past transactions and is not converted. This note keeps its unescalated figures.
- (1 Jan 2027 session) A market record for the $20 target exists ([claims_e20](../claims_e20/README.md)); figures to follow.
