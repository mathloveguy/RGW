# What the record shows about $20 durable removal

> **Later findings (1 January 2027):** the two operating projects with verified tonnes are compared with the study's models in [operating_e20](../operating_e20/README.md), which adds CarbonRun's $458 forward-contract average (not listed here) beside Planetary's $272; the gap is undetermined and no correction is applied.

31 December 2026. AI reading of public pages, [checked and corrected](#independent-check-1-jan-2027-second-ai-session) by a second AI session, extending the [claims review](../claims/README.md). `python3 claims_e20.py` rebuilds [table.csv](table.csv) and [sources.csv](sources.csv), where the links are. Tags: [S] read in an opened page, [N] sibling note, [D] computed, [A] assumed, [U] search summary only. US dollars per tonne of CO2, in each source's price year.

**No ledger.csv:** every figure is a price, support payment, partial cost or model, none a cost per net tonne under this study's rules.

## Findings

1. **We found no durable tonne delivered or contracted at or near $20**, and no credible price at or below $50 for one. This is not proof of absence.
2. **Class A (1,000 years or more).** The lowest priced contract we could match to delivered tonnes averages **$272** (Planetary, ocean alkalinity: 6,424 t delivered, 115,211 t contracted) [D]. Vaulted's averages $382. Price ranges and offers are far lower: **$120-195** for bioenergy storage credits delivered within 12 months ([broker benchmark](https://www.senken.io/academy/carbon-credit-price)) [S], a **$130** median for ethanol-plant storage ([ClimeFi](https://www.climefi.com/blog-posts/bioethanol-ccs-and-the-near-term-cdr-trade-off), offers) [S], and "$100 to $300" ([Gevo management](https://www.fool.com/earnings/call-transcripts/2026/03/05/gevo-gevo-q4-2025-earnings-call-transcript), March 2026) [S]. US sellers can also earn tax credits, so these understate cost.
3. **Class B (100-1,000 years).** Cheapest prices with delivery behind them: biochar offered at **$87.48** (180 t in stock, [Carbonmark](https://www.carbonmark.com/post/carbon-removal-credits-buyers-guide), 16 December 2026) [S] and biomass burial at **$100** (Graphyte's statement, April 2024, [Canary](https://www.canarymedia.com/articles/carbon-capture/burying-plant-waste-removes-co2-from-the-air.-but-can-it-scale)) [S]. Multi-year biochar contracts reached **$80** ([Senken, citing Platts](https://www.senken.io/reports/carbon-removal-prices-2026-2040-en.pdf)) [S, second-hand].
4. **One operator has published its cost with a breakdown.** ADM's [final report to the US energy department](https://www.osti.gov/servlets/purl/2315702) (Table 1) lists **$73.61** per tonne injected at its Decatur ethanol plant, of which **$15.24** is operation [S]. That figure has no capital recovery rate; rebuilt under this study's rules it is about **$75 per net tonne** (67-85) [D on A, [hub study](../hub_e20/README.md); corrected 1 Jan 2027]. This is stored fermentation CO2, not air capture. No audited cost per *net* tonne was found, by any method.
5. **Public support for biogenic CO2 storage is about $137-185 per tonne**, apart from Denmark's small lots ($172 and $400). Credit sales often come on top.
6. **Real sales below $50 exist only for storage guaranteed for 50 years or more:** Puro's first auction in May 2019 averaged €26.92 (about $31 [D]), across mixed methods.

## A. Lowest prices and costs by method

"None" means I found none.

| Method (class) | Lowest delivered or contracted price | Evidenced cost | Public auction | Market average ([CDR.fyi](https://www.cdr.fyi/)) | Stated target |
|---|---|---|---|---:|---|
| Direct air capture (A) | $280 contract, of which the buyer pays $100 and a tax credit $180 [N]; $775 in 2020 [S] | none | none found | 516 | under $100 (US goal) [N] |
| BECCS, fermentation (A) | $120-195 benchmark; $130 median offer; $150 contract, FS in Brazil; $200 list price, [Gevo](https://gevocarbon.com/buy-now/) [S] | **ADM, below** | **Denmark $147, $149** support; Sweden below | 220 | Exergi under $100 [S] |
| Biochar (B) | $87.48 asking; $80-120 multi-year [S]; index $140 [D] | none | none found | 136 | none read |
| Buried or cast biomass (B) | $100, Graphyte; $126, 1,100 t [sold in Texas](https://www.carbonsequestration-inc.com/02202024) [S] | $105 for 100 t, Carbon Lockdown [U] | none found | 61 (sales behind it not found) | model $12-22, below |
| Bio-oil, slurry injection (A) | Vaulted $382 contract average [D]; 68,651 t delivered [S] | none | none found | none read | Charm $50 [U] |
| Enhanced weathering (A if it reaches the sea) | $270-500 contracts [S]; 2020 olivine prepayment $75, delivery not found [S] | none | none found | 352 | none read |
| Ocean, river, wastewater alkalinity (A) | $272 contract, Planetary [D] | none | none found | 395 | under $100 [S] |
| Waste mineralization, concrete (A) | $100 contract, CarbonCure 2020, delivery not found; may count avoided cement [S] | none | none found | 392 | none read |
| Other: biowaste, marine biomass, direct ocean removal | NULIFE $362 contract [D] | none | none found | marine biomass 250; ocean 1,331 | none read |

**Delivery.** Gevo owns Red Trail, the plant the [fermentation note](../biogenic_e20/README.md) costs at $74 expected. CDR.fyi shows 50.8 Mt contracted and 1.9 Mt delivered [S]. [Frontier](https://frontierclimate.com/portfolio) shows delivered tonnes by supplier (Vaulted 68,651; Planetary 6,424; Graphyte 450) but not the price of those tonnes [S]. Graphyte's total to all buyers is [36,693 t](https://www.cdr.fyi/supplier/graphyte) [S]. Most subsidies behind private prices are not disclosed. Gevo's plant earns the 45Z fuel tax credit, which cannot be combined with the $85 storage credit in the same year [S]. FS sold about [50,000 credits at $150](https://brasilenergia.azurewebsites.net/brasilenergia/rio-oil-gas-energy-2026/fs-quer-comecar-operar-planta-de-beccs-ainda-este-ano) and built with public development loans; we found no sign that injection has begun [S].

**The $61 average is an open lead.** It was [$74 in April 2026](https://cop31tr.com/cdr-brief-issue-5-cdr-credits-supply-gaps-and-the-shape-of-the-market/), while another report gives [$101 for 2024 and $127 for 2025](https://www.stateofcdr.org/asset/State-of-Carbon-Dioxide-Removal-Edition-3_June-2026.pdf) [S]. An average of $61 needs some disclosed burial price at or below $61, which we could not find.

**Auctions.**
- **Denmark NECCS, 2024** ([agency](https://ens.dk/en/press/three-new-ccs-projects-have-been-pledged-support-capture-and-store-biogenic-co2)) [S]: BioCirc DKK 968.5 per tonne for 130,700 t a year, Bioman 1,117.5, Carbon Capture Scotland 2,600; weighted $160 [D]. Paid only on stored tonnes, 2026-2032. BioCirc also sells to Microsoft.
- **Denmark's earlier fund, 2023:** Ørsted's [DKK 8.2 billion over 20 years for 430,000 t a year](https://industrydecarbonization.com/news/denmarks-ccs-strategy-deliver-or-pay.html) is $147 [D]; the same article reports about DKK 890, or $137. Credit sales come on top.
- **Sweden, reverse auctions:** the per-tonne bids were not published in what I read. Award divided by tonnes is about $183 (Stockholm Exergi, January 2025) and $162 (three municipal plants, October 2026) [D]. These are ceilings for 15 years of support covering capture, transport and storage, adjusted for other income. A [Nordic workshop paper](https://perspectives.cc/wp-content/uploads/2026/03/Helsinki_bioCCS_workshop_paper-1.pdf) says the first covers about a third of the cost [S]; the agency says it covers all of it.
- **US purchase pilot and Canada:** no clearing price found.

**Evidenced costs.** ADM's figures cover April 2017 to September 2022 and 2,829,554 t injected.

| ADM Decatur, second well | $/t | Tag |
|---|---:|---|
| All spending, with capital charged to under six years of output | 73.61 | S |
| Operation only | 15.24 | S |
| Study's rule: 7.5% of capital a year, plus operation | 39.2 | D |
| The same in 2025 dollars, per net tonne | 57.0 | D on A |
| Without $19 million of donated software and a training building | 51.9 | D on A |
| With the missing items added, without donated software and training building (corrected 1 Jan 2027) | 75 (67-85) | D on A |

Rows 1-3 are nominal dollars per tonne injected. Not counted: an older compressor still in use, registry fees, insurance, closure, and repairs after 2022. The report does not say whether all electricity is included. So $52-57 is partial and must not be set against full costs. *Correction, 1 Jan 2027:* with those items the [hub study](../hub_e20/README.md) gets $75, close to the [fermentation note's](../replication/fermentation/README.md) $77 for this plant. That note says no plant publishes its running cost; this table does.

- **FS, Brazil:** a BRL 552 million investment for 423,000 t a year is **$17.6** in capital charge alone, at full output [D on S, U].
- **Stockholm Exergi:** a SEK 13 billion investment ([annual report](https://www.stockholmexergi.se/arsredovisning-2025/files/PDF/annualreport_2025_en.pdf)) [S] for 800,000 t a year is **$122** in capital charge alone at the study's flat 7.5%, or $146 as a 25-year annuity [D]. It is a budget.
- **Swedish plant owners** estimated SEK 1,100-2,000 ($110-201) in [consultations](https://ec.europa.eu/competition/state_aid/cases1/202451/SA_107009_141.pdf) [S].

## B. Claims at or below $50

| Claim, $/t | What it is | Leaves out or weak point | Tonight's notes |
|---|---|---|---|
| Ocean iron 1.9; 5.7-6.5 with verification | model, every input at best [N] | overhead, compliance; not class A | [ocean rebuild](../replication/ocean/README.md): $16 best, $161 central |
| Ocean fertilization under 10 | model [N] | low-efficiency end over $10,000 | same |
| Chinese biochar [9.60](https://press-news.org/222072-biochar-from-energy-crops-could-remove-co2-at-9-60-per-ton-in-china.html) | 2026 model, press account only [S] | revenue treatment unknown; class B | [biomass rebuild](../replication/biomass/README.md), not this crop case |
| Wood vault [10-50 (mid 30); 12-22](https://repository.library.noaa.gov/view/noaa/58644/noaa_58644_DS1.pdf) | 2022 design estimate [S] | urban wood arrives free; no field cost | biomass rebuild: $72-91 central, class B |
| DAC 16; 18 | a rejected curve; a lower bound its authors doubt [N] | not plants | machine notes: $165 best or more |
| DAC under 50 | developer claim [N] | capture only | same |
| Dunite from 29; olivine sand from 35 | model; developer claim [N] | monitoring; warm-climate rates | [cropland rock](../replication/croprock/README.md): $127 best |
| Bio-oil 50 | company target [U] | not a result | [sweep](../sweep_e20/README.md) |
| **Puro 2019: €26.92, then €22.67** | **[real sales](https://www.linkedin.com/pulse/puro-auction-1-everything-happened-antti-vihavainen)** [S] | mixed methods; [50-year minimum](https://www.ieabioenergy.com/wp-content/uploads/2019/10/12_Tikkanen-Puro.pdf); volumes and per-method prices not found | not covered |

**Rejected.** One [repost site](https://gulfpress.net/technology/microsoft-buys-3-6m-metric-tons-of-carbon-removal-from-bioenergy-plant/) says Microsoft paid $30 million for 3.6 Mt, or $8.33 a tonne. The [original article](https://techcrunch.com/?p=3075667) gives no price. A [market-report page](https://dataintelo.com/report/mineralization-of-co2-in-concrete-market) puts concrete credits at $40-85 without a source, and such credits can count avoided cement.

The [claims review](../claims/README.md) lists further class C and partial-cost figures.

## C. Short-lived storage, for comparison (class C)

| Afforestation and reforestation credits | $/t | Source |
|---|---:|---|
| Rated BB or lower, H1 and Q3 2026 | 9.12; 12.80 | [Sylvera Q2](https://www.sylvera.com/blog/q2-2026-carbon-data-snapshot), [Q3](https://www.sylvera.com/blog/q3-2026-carbon-data-snapshot) [S] |
| Rated BBB+, H1 and Q3 2026 | 28.55; 23.47 | same [S] |
| Lowest listing, 2000 vintage | 6.94 | [Carbonmark](https://www.carbonmark.com/post/carbon-removal-credits-buyers-guide) [S] |
| All forest projects, 2025 average | 17 | [State of CDR](https://www.stateofcdr.org/asset/State-of-Carbon-Dioxide-Removal-Edition-3_June-2026.pdf), Table 4.3 [S] |
| Delivery within a year, €18-35 | 21-40 | [Senken](https://www.senken.io/academy/carbon-credit-price) [S, D] |

These are prices, not costs. Sylvera does not define its averages, and neither tracker says whether fees or a buffer are included. Senken excludes VAT and gives storage "up to 100 years". No separate natural-regeneration price was found. The cheapest forest average ($9) is about a tenth of the cheapest class B offer ($87), and a different product ([renewal](../renewal/README.md)).

## D. What this implies for $20

| Cheapest figure | Multiple of $20 [D] |
|---|---:|
| Biochar asking price (class B) | 4.4x |
| Graphyte burial (class B) | 5x |
| Bioenergy storage benchmark, low (class A) | 6x |
| Ethanol-plant storage, median offer (class A) | 6.5x |
| Danish auction support (class A, excludes other income) | 8x |
| Gevo BECCS list price (class A) | 10x |
| Vaulted contract average (class A) | 19x |
| DAC market average | 26x |

**Trend.** The all-durable average fell from $490 (2023) to $320 (2024) [N], and reads $335 now [S]. Averages move with the method mix, so this is not a learning rate. Puro's [index](https://puro.earth/buy-carbon-credits/removal-certificate-corc/carbon-removal-indexes/) stood at €130 in November 2026, down 3.5% since January but 17.5% in one month [S; signs checked against a search summary's October values, U]. In [CDR.fyi's survey](https://www.cdr.fyi/reports/durable-cdr-pricing-2026-2030-abridged-report.pdf), suppliers' "reasonable profit" prices rose in 2026 for biochar (10%), DACCS (11%) and BECCS (1%), before inflation [S], and it judges $100 broadly unlikely by 2030. I found no observed price learning rate. With published whole-system DAC rates of 5-10% per doubling ([N](../levers/learning/README.md)), going from $200 to $20 takes 22-45 doublings [D].

**How strong is this?** Moderate for credits sold publicly in Europe and North America. Weak for costs, private contracts and Asian domestic markets. Most new-method sales are [undisclosed](https://www.stateofcdr.org/asset/State-of-Carbon-Dioxide-Removal-Edition-3_June-2026.pdf) [S].

A real $20 route could be missing because [A]:

| Reason | Do tonight's notes cover it? |
|---|---|
| **A price is not a cost.** A cheap producer facing $100 buyers need not say so. ADM shows the gap: $15 operation, sold in a $100-300 market. The auctions rewarded low bids, but bids also reflect other income | [Fermentation](../replication/fermentation/README.md), rebuilt from inputs |
| **Someone else pays**, such as a fuel programme | [Yes](../biogenic_e20/README.md) for ethanol; not other fuels |
| **A waste owner saves money** by letting its waste absorb CO2 | [Yes](../effluent_sites/README.md) for wastewater, few sites readable; solid wastes only in [other notes](../sweep_e20/README.md) |
| **Too small** to carry registry costs | [Yes](../sweep_e20/README.md), as a cost limit |
| **Prohibited or research only**, such as ocean iron [U] | [Yes](../expected/README.md), modeled |
| **Sold only at home**, in China, India or Japan | No |

A strong test would match every registry issuance to a price, read operators' grant reports and tax filings, and ask sellers under confidentiality. None of this is evidence that such a route exists.

**Against tonight's models.** Nothing contradicts their conclusion. Danish support ($137-172) is near the [biogas figure](../biogenic/README.md) of $126-153, and Graphyte's $100 just above [buried wood](../replication/biomass/README.md) at $72-91. Ethanol-plant offers ($130) are about 1.6-2 times the [fermentation figure](../biogenic_e20/README.md) of $64-82, which neither confirms nor refutes it. *Correction, 1 Jan 2027:* ADM's report does not show that modeled running costs are too high; [rebuilt with the missing items](../hub_e20/README.md), ADM costs about $75.

## Gaps

Not found or not opened: Swedish bids, Gevo's realized price, US pilot and Canadian prices, ADM's buyers and prices for 280,449 credits issued in November 2026, the burial sales behind the $61 average, and Alberta's cost file for the Quest plant (fossil CO2). Asian domestic markets were hardly searched.

## Independent check (1 Jan 2027, second AI session)

**Confirmed.** The script reproduced both CSVs exactly. Source text matched for Carbonmark, Canary, Gevo's list price, both Danish and Swedish awards, Vaulted, Planetary, NULIFE, Stripe, the 2019 auctions, Exergi's investment, the consultation range, CDR.fyi and the forest prices.

**Corrected.**

| Item | Old | New |
|---|---|---|
| Lowest class A price | "no delivered price below $200" | benchmark $120-195 for delivery within a year, on a page already cited; median offer $130; contract $150 |
| Evidenced cost | "none from any operator" | ADM: $73.61 all spending, $15.24 operation |
| Lowest Danish support | $149 | $147, or $137 as reported (Ørsted) |
| Exergi capital charge | $146 | $122 at the study's flat rate |
| Graphyte delivered | 450 t (Frontier only) | 36,693 t (all buyers) |
| Gevo tax credit | not checked | earns 45Z on fuel |
| Lowest forest price | $9 average | also a $6.94 listing |

**Counterexamples.** None at or below $50 that is real and lasts 100 years. Lowest class A prices found: **delivered**, a $120-195 benchmark, and $272 as the lowest contract average matched to delivered tonnes (Planetary); **contracted**, $100 paid by Google to Holocene plus a $180 tax credit, and $150 at FS without a US-style credit. Vesta's $75 (2020) was a prepayment for an unproven method.

**Weak points.** The benchmark, median and management range come from sellers or brokers. ADM's table was read from an image; its totals add up. Its price years and net factor are assumed. Most web pages were read through a summarizing tool.

**Could not open again:** the wood-vault paper and Gevo's 10-Q (both 403), so those figures rest on the first session.

**For the summary page:** We found no durable tonne sold near $20; the lowest class A prices are about $100-150, often with subsidies on top, and the one operator cost report we found (ADM, ethanol CO2) works out at about $75 a net tonne (67-85) under our rules; $52-57 is its reported spending alone, a partial figure (corrected 1 Jan 2027).

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Red Trail moved.** The plant note's figure is now $79 expected, not $74, and its deployment range is $63-79, not $64-82 ([plant note](../biogenic_e20/README.md)).
- (1 Jan 2027 session) **Source audit.** Planetary's 6,424 t delivered is supplier-wide; the sources do not show it was delivered under the $31.3M contract, so $272 is not a matched contract price ([source audit](../evidence/verification_e20/README.md)).
