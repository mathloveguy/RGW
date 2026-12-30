# Ancillary costs: how much of $5 per net tonne is left for capture?

AI desk study, 31 December 2026. Numbers are 2025 USD. Run `python3 ancillary.py` to rebuild `ledger.csv` and `items.csv`; sources are in `sources.csv`. No expert review and no measurement. Tags: [S] read in an opened source, [D] derived in the script, [A] assumed, [U] unverified.

## Findings

1. **Any route that handles CO2 as a gas and injects it into a saline aquifer has no documented way to fit.** At 1 Mt/y, compression to 15 MPa is $7.9/t for a bare compressor in a 2006 model and about $14 for a complete plant with dehydration, from NETL's 2023 vendor-quoted case, both at $0.03/kWh [D]. NETL's best modeled storage formation is $6.29 more [S]. Only a thermodynamic (unbuildable) compression floor plus the lowest storage figure in the literature stays under $5, leaving $2.0 for capture [D].
2. **Water-dissolved injection into basalt does not fit either on present evidence.** Carbfix states "less than $25/ton" for its whole chain including capture [S], per ton of a CO2-H2S mixture [U, abstract via search]. My partial floor (compression to 2.5 MPa plus pumping 25 t of water) is $6.4 before wells and monitoring [D]. This is an equipment-cost result: reversible energy alone would be $1.35 [D].
3. **Forming mineral or bicarbonate in place removes compression, transport and wells, but measurement becomes the barrier.** The cheapest single developer answer for weathering or ocean alkalinity MRV is about $5.3/t [S, read off a figure]; averages are $20-42 for mineralisation, $29 for ocean alkalinity and $55 for weathering [S]. It fits only if MRV falls to about $0.5-1/t, which nobody has shown.
4. **Biomass burial does not fit.** The authors' own range for the whole chain is $10-50/tCO2 (2022$); the vault alone is $13-20 [S, model estimate].
5. **The $5 buys very little hardware.** With $3/t for the plant's capital, tax, insurance and maintenance, total plant cost may be only about $23 per annual tonne of capacity at the study's 7.5% capital recovery factor, $19 at 9.8% and $30 at 5.0% [D].

## The four storage modes

Ancillaries exclude the capture plant itself. "Left for capture" = 5 x net factor - ancillaries, per gross tonne. Net factor is 0.97 for the floor and 0.85 for typical.

| Mode | Floor ancillaries $/gross t | Typical | Left for capture (floor / typical) |
|---|---|---|---|
| (i) saline, thermodynamic compression floor (not buildable) | 2.82 | 9.14 | +2.03 / -4.89 |
| (i) saline, modeled compressor, lowest literature storage | 9.14 | 27.81 | -4.29 / -23.56 |
| (i) saline, modeled compressor, NETL best site | 14.41 | 27.88 | -9.56 / -23.63 |
| (ii) dissolved CO2 into basalt | 6.66 (partial) | about 26 (Carbfix bound, includes capture) | -1.81 / not comparable |
| (iii) formed in place, documented MRV (lowest answer / weathering mean) | 5.49 | 56.05 | -0.64 / -51.80 |
| (iii) formed in place, **if** MRV were $0.50 (target) | 0.73 | 1.85 | +4.12 / +2.40 |
| (iv) biomass burial | 11.16 | 46.79 | -6.31 / -42.54 |

Floors in mode (i) use the bare compressor; typical values use the complete NETL plant. All rows are [D] from tagged inputs, with [A] choices stated in `ledger.csv`. Plant owner's costs, contingency and insurance on the capture plant come on top.

## Items

| Item | Lowest documented $/t | Typical or upper | Source | Tag |
|---|---|---|---|---|
| Compression to 15 MPa, 1 Mt/y, bare compressor | 7.9 (105 kWh/t at $0.03) | 11.0 at $0.06 | McCollum & Ogden | D |
| Same, complete plant with dehydration | 13.9 (83 kWh/t from 0.16 MPa, $0.03) | 16.4 at $0.06 | NETL 2023 | D |
| Transport, 100 km | 0.7 at 40 Mt/y; 1.7 at 4.3 Mt/y | about 4.4 at 1 Mt/y | IPCC; NETL; McCollum | S/D |
| Transport, capture on the storage site | 0 (10 km: 0.4) | | | A |
| Saline storage plus monitoring, before today's US rules | 1.02 | | IPCC 2005 | S |
| Saline storage, onshore, good reservoir, 50-y monitoring | 2.1 (open) | 10.3 (closed) | GCCSI 2025 | S |
| Saline storage with US permit, financial assurance, 50-y care | 6.3 (best site) | 10.2 at 1.4 Mt/y | NETL | S |
| Monitoring of geologic storage (not added to NETL storage: overlaps) | 0.17 | 83 | IPCC; LSE | S |
| Registry issuance | 0.23 (Verra) | 0.85 (Puro, 1-2 Mt/y), plus 0.28 on retirement unless waived | fee schedules | S |
| Registry, Isometric example at 50-75 kt/y | | 8.0 | Isometric | S |
| MRV, mineralisation (type not stated) | 20 | 42 | LSE, one data point each | S |
| MRV, ocean alkalinity | 5.3 (one answer) | 29 (mean of 2) | LSE | S |
| MRV, enhanced weathering | 5.3 (one answer) | 55-270 (means) | LSE | S |
| Biomass burial, whole chain | 11 | 55 | Zeng & Hausmann | S |
| Biomass residue, $40-70 per dry ton | 26 | 46 | Billion-Ton 2023 | U for $40 |

## 1. Conditioning, transport, storage

- [NPC 2019 ch. 7](https://www.energy.gov/sites/default/files/2022-10/CCUS-Chap_7-030521.pdf), p. 7-1: saline storage "range from $1 to $18 per tonne" (2013$); most sites $7-13; Southeast US projects $3-6. The $1 is not an NPC estimate: Table 7-2 takes it from IPCC 2005, which predates US Class VI rules. Remediation is excluded.
- [IPCC 2005, Table TS.9](https://www.ipcc.ch/site/assets/uploads/2018/03/srccs_technicalsummary-1.pdf) (2002$): storage $0.5-8, monitoring $0.1-0.3 extra, pipeline $1-8 per 250 km.
- [Global CCS Institute, Dec 2025](https://www.globalccsinstitute.com/wp-content/uploads/2025/12/Cost-of-CO2-Storage-1225.pdf): onshore open aquifers $2-15; up to 1 Mt/y per well; accuracy -50% to +100%; dollar year not stated, 2024 assumed [A].
- [NETL 2023](https://www.osti.gov/servlets/purl/2007619), Exhibits 5-32 to 5-37 (Dec 2018$): compression of pure CO2 from 23.5 to 2,215 psia with glycol drying costs $16.1/t at 0.55 Mt/y ($20.3 in 2025$), about $14.1 at 1 Mt/y and $12.2 at 2.1 Mt/y [read off figure]. I kept its capital charge (6.05%) and replaced the power price.
- [NETL 2024 poster](https://www.osti.gov/servlets/purl/2484162) (2023$, 4.3 Mt/y, 30 years injection, 50 years post-injection care): best formation Frio2, Texas, $5.97; Mount Simon 3 $7.43, from $5.49 (all inputs optimistic) to $10.06 (all pessimistic).
- [NETL transport and storage guideline](https://netl.doe.gov/projects/files/QualityGuidelinesforEnergySystemStudiesCarbonDioxideTransportandStorageCostsinNETLStudies_073124.pdf): transport 100 km $1.58-2.42 (Exhibit 3-1); combined $10.00-16.48 (Exhibit ES-0-1); Mount Simon 3 storage $9.65 at 1.42 Mt/y against $7.48 at 4.53 Mt/y (Exhibit 3-6). The model uses a 10.77% real return on equity ([manual](https://www.osti.gov/servlets/purl/2496286)).
- [Carbfix](https://www.carbfix.com/carbfix2): under $25/ton at Hellisheidi, which stores about 12,000 t CO2 and 6,000 t H2S a year. If CO2 carried the whole cost, that would be up to $37.5 per tonne CO2 [D]. The paper with the breakdown returned HTTP 403. A [modeling study](https://doi.org/10.1038/s41598-022-24623-6) (abstract) needs at least about 24 t water per t CO2.
- Northern Lights: no published tariff found.

**Getting storage below $1:** only the bottom of IPCC's 2005 range does it ($0.85 for injection, $1.02 with monitoring), with no stated site or scale. The lowest current estimate is about $2 (GCCSI).

## 2. MRV and registries

[Mercer, Burke and Rodway-Dyer (LSE, 2024)](https://researchonline.lse.ac.uk/id/eprint/129071/3/Towards-improved-cost-estimates-for-monitoring-reporting-and-verification-of-carbon-dioxide-removal-.pdf), small survey and purchase-proposal samples, 2024 prices: DACCS average GBP 2 (Grantham) or 63 (Frontier); enhanced weathering GBP 42 (Grantham) or 205 (Frontier, 2024); mineralisation GBP 15.2 (Frontier) and 32 (Grantham), single data points; ocean alkalinity GBP 22 (Grantham); direct ocean capture GBP 24 (Grantham). Range bars for weathering and ocean alkalinity reach down to about GBP 4. All are developer statements, not audited costs. MRV exceeds 50% of total cost in some ocean alkalinity, weathering and soil cases. One axis says "per tonne of carbon", but the report compares the same figures with UK and EU allowance prices (GBP 41 and 58), which are per tonne CO2, so I read them as per tonne CO2.

Field monitoring of injected CO2 is far cheaper: [IEAGHG 2020](https://publications.ieaghg.org/technicalreports/2020-01%20Monitoring%20and%20Modelling%20of%20CO2%20Storage.pdf) lists $1.23/t from invoices at a Michigan site (2.2 Mt; wells and staff excluded) and CAD 1.5-2.0/t at Quest.

A [preprint](https://arxiv.org/pdf/2610.28973) reports a model that cuts weathering soil samples by 28-98% on test fields.

Fees: [Puro](https://puro.earth/fees) also charges EUR 1,400 a year and a EUR 12,000 flat fee for small volumes; [Verra](https://verra.org/documents/verra-program-fee-schedule-v1-2/) USD 0.23 (I did not check that it has a suitable methodology); [Isometric](https://isometric.com/pricing) charges buyers.

## 3. Life-cycle net factor

- [Deutz & Bardow 2021](https://www.nature.com/articles/s41560-020-00771-9) (abstract, measured plant data): capture efficiency 85.4% and 93.1%; with low-carbon energy, adsorbent up to 45 and construction up to 15 gCO2e per kg captured.
- [Terlouw et al. 2021](https://psi.ch/en/media/63137/download) (model): up to 97% with a low-carbon grid and waste heat; 79-91% for stand-alone solar. Carbon-intensive grids give net emissions.
- So 0.97 is a best case and 0.85 a working value [A]. Cheap ancillaries do not survive a fossil-powered supply.

## 4. Overheads omitted from headline costs

[NETL cost method](https://netl.doe.gov/projects/files/QGESSCostEstMethodforNETLAssessmentsofPowerPlantPerformance_022621.pdf): project contingency 15-30% for early estimates, plus process contingency that rises for immature equipment. Owner's costs include 2% of total plant cost (TPC) pre-production plus six months of labor, 0.5% spares, 2.7% financing, 15% other (permits, studies, legal), and land at $3,000 an acre. The lumped percentages add to about 20% [D]. Overnight cost, with contingency, is then 1.38-1.72 times installed cost [D]. Property tax and insurance are [2% of TPC a year](https://netl.doe.gov/projects/files/CostAndPerformanceBaselineForFossilEnergyPlantsVolume1BituminousCoalAndNaturalGasToElectricity_101422.pdf) (sec. 2.7.2), which alone is $0.40 per tonne for every $20 of TPC per annual tonne. Maintenance of 2% is my assumption. Plant decommissioning is not priced [U]. Interest during construction is also excluded.

## 5. Financing

| Real rate / life | 15 y | 20 y | 30 y | 45 y |
|---|---|---|---|---|
| 2% (concessional) [A] | 7.8% | 6.1% | 4.5% | 3.4% |
| 4.28% (regulated gas network) [S] | 9.2% | 7.5% | 6.0% | 5.0% |
| 7.5% (study baseline) | 11.3% | 9.8% | 8.5% | 7.8% |
| 12.5% | 15.1% | 13.8% | 12.9% | 12.6% |

[Ofgem RIIO-3](https://www.ofgem.gov.uk/sites/default/files/2025-12/RIIO-3-Final-Determinations-Finance-Annex.pdf), Table 16: 4.28% CPIH-real for gas networks with regulated revenue. A first-of-a-kind air capture plant would not get that. NETL's utility case uses a real CRF of 6.30%.

The study's "7.5%/y capital recovery factor" equals a 7.5% rate only for an infinite life; with a 20-year life it implies a rate near 4% [D, table].

## Levers

| Lever | Evidence | Effect |
|---|---|---|
| Put capture on the storage site | air is available there [A] | saves $0.7-2.6 per 100 km [S] |
| Never make pure compressed CO2 | compression is $7.9-14 [D] | largest single saving |
| Scale the storage hub | NETL Exhibit 3-6 | $9.65 to $7.48 from 1.4 to 4.5 Mt/y (2023$) [S] |
| Shorter site and post-closure phases, less seismic | NETL sensitivity | $7.43 to $5.49 (all inputs together) [S] |
| Closed, metered in-place reactor instead of open fields | DACCS MRV is far below weathering MRV [S] | the step to $0.5-1 is untested [A] |

## Limits

Compression is bracketed, not settled: NETL's quote starts at 0.16 MPa, so air capture at 0.1 MPa would cost slightly more, and a 2 Mt/y plant is about $11.6. Scale differs between rows. Storage figures assume mostly US onshore geology. Not priced: remediation, legacy wells, state stewardship fees ($0.03-0.08 in Ohio and Colorado [U]), grid connection, and burial MRV (GBP 8 in the LSE survey). Currency rates are European Central Bank annual averages: 1.2785 USD/GBP (2024), 1.130 USD/EUR (2025) [S].

## Independent check (31 Dec 2026, second AI session)

**Held:** script, README and CSVs agreed. Recomputed before reading the script: capital recovery table (one rounding), plant cost of $23/$19/$30, and reversible pumping energy. Mode sums and overnight multipliers were rechecked only after reading it. Re-read and confirmed: NPC, both NETL storage sources, NETL cost method, LSE, Ofgem, Puro, Isometric, Carbfix page. Currency rates were right.

**Corrected (old to new):** lowest storage 1.36 to 1.02, and its label, which wrongly claimed permit, assurance and 50-year care; complete compression plant added at 13.9-16.4 beside 7.9-11.0; dehydration "not priced" to included; lowest in-place MRV 21 to 5.3, because 21 was a mean of one, not a minimum; lowest geologic monitoring 2.6 to 0.17; lowest transport 1.7 to 0.7 per 100 km; burial floor 13.3 to 11.2; Carbfix unit to gas mixture; 5.1% to 5.0%.

**Effect:** no mode moves under $5. In-place storage with documented MRV misses by $0.64 before any capture cost, not by $16, and rests on one self-reported answer per method.

**Not checked:** Zeng & Hausmann Tables 3-4 (bot check; [abstract](https://doi.org/10.1186/s13021-022-00202-0) read via PubMed), Verra schedule (HTTP 403; a search summary dates v1.2 to 15 Sept 2026 at $0.23), Carbfix cost breakdown, Deutz & Bardow, Terlouw's percentages, the Billion-Ton figures.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Residue burial.** The $55 typical total here is withdrawn. It used a net factor from air-capture machines and left out decay methane and monitoring. Rebuilt: $72-91 central for buried wood (about $180 if branches decay as in landfill tests), $158 for straw in a dry, lined cell, and $47 best with bought residue ([biomass rebuild](../replication/biomass/README.md)). Burial still does not fit under $5.
- **Rebuilt by a second model.** Per tonne stored at 1 Mt/y ([after-capture rebuild](../replication/ancillary/README.md)): compression $15-19 (floor 12), not 7.9-13.9; storage about $9 (5-12), not 2.1-6.3; compress-and-inject $17-33 in all, before registry fees. The $7.9 is a bare compressor, the $13.9 uses $30/MWh power and a lower capital charge, and the $2.1 is a site several times larger. In place, monitoring and fees are $2-6, and $8-17 at 100,000 t/y. The conclusion holds: compress-and-inject routes exceed $5 after capture alone, in-place ones need not.
- **In-place monitoring.** The survey value of $5.3 and the $0.50 target are replaced by published prices: $2.4-5.7 per tonne at 1 Mt/y and $11-17 at 100 kt/y ([mrv](../mrv/README.md), [verification](../evidence/verification/README.md)). At 1 Mt/y this leaves between -$0.8 (tailings, Isometric) and +$2.4 (metered reactor, Puro) per gross tonne for capture, not -$0.64 [D]. In-place storage is not excluded by monitoring alone at that scale. It is at 100 kt/y.
- **Registry levy.** Verra's $0.23 was not shown to cover a durable method that buyers accept. Puro costs about $1.0 and Isometric $3.0 at 1 Mt/y ([verification](../evidence/verification/README.md)). The $0.75 "target" row therefore has no published price behind it.
