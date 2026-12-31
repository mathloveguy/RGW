# Blind rebuild of the after-capture costs

**This is a blind rebuild by a second AI session, desk work only.** No measurement, no expert review. The figures were frozen in [frozen.csv](frozen.csv) at 04:19:21 KST on 31 December 2026, before any file of the study was opened. The task brief had quoted the study's headline ranges, so the answers to be tested were known, though not their inputs.

`python3 -B replication.py` rebuilds [results.csv](results.csv) and [comparison.csv](comparison.csv) and stops if results differ from the frozen file. Sources: [sources.csv](sources.csv). Units are 2025 USD per tonne of CO2 stored, with capital charged at 7.5% a year. Tags: [S] read in an opened source, [D] derived, [A] assumed, [U] unverified.

## Verdict (as corrected by the independent check below)

**Sentence for the summary:** at 1 Mt per year, costs after capture alone exceed $5 for routes that compress and inject CO2 (about $17-33 per tonne stored) but need not for routes that store it in place (about $2-6, so sometimes above $5); at 100,000 t per year monitoring and published durable-registry fees together exceed $5 (about $8-17). All [D] from desk inputs.

1. **Compress and inject at 1 Mt: holds.** The lowest frozen total is $17.3; with free electricity and no storage cost, low compression is still $9.1 [D].
2. **In place: holds with conditions** (below). Central at 1 Mt is $6.0, above $5. At 100,000 t the registry fee is needed: monitoring alone is $3.5 in the low case [D].
3. **Restate the study's ranges:** compression about $15-19 (floor $12, high $24), storage about $9 (range $5-12) [D].

## Comparison

| Line, $ per tonne stored [D] | Study | Frozen low / central / high | Reconciled |
|---|---|---|---|
| Compression and drying, 1 Mt | 7.9-13.9 | 12.0 / 19.1 / 23.7 | 12-19 |
| Pipeline, 1 Mt (5 / 20 / 50 km) | not in the statement | 0.3 / 1.2 / 2.9 | 0.3-1.2 |
| Geological storage, 1 Mt | 2.1-6.3 | 4.9 / 8.6 / 10.3 | 4.9-11.5 |
| Overhead and decommissioning, 1 Mt | not priced | 0.2 / 0.8 / 2.1 | 0.2-0.8 |
| **Compress and inject, 1 Mt** | 10-20 (sum) | **17.3 / 29.6 / 39.0** | 17-33 |
| Compress and inject, 100,000 t | none | 59 / 98 / 124 | 59-98 |
| **In place, 1 Mt** | 2.4-5.7 | **2.1 / 6.0 / 20.0** | 2.4-6.0 |
| **In place, 100,000 t** | 11-17 | **8.3 / 14.4 / 31.0** | 8.3-17 |

Registry fees would add $1.0-3.0 to injection at 1 Mt [D]. [ledger.csv](ledger.csv) holds the reconciled ranges as partial costs, without capture and without a net factor.

## How the figures were built

- **Compression.** [NETL's industrial-source report](https://www.netl.doe.gov/projects/files/CostofCapturingCO2fromIndustrialSources_071522.pdf) gives two complete plants that only compress pure CO2: 649,255 t per year for $56.8M and 143,042 t per year for $24.7M (overnight cost, December 2018 $) [S]. They set the size exponent, 0.55 [D]. Electricity is 83 kWh/t from 0.16 MPa in the first and 113 kWh/t from 0.12 MPa in the second [D]. A rough five-stage calculation from 0.1 MPa gives 92-107 kWh/t [D, check only, not in the script], so 93 is not high. Atmospheric suction adds about 11 and 4 kWh/t [D]. The central power price is $67/MWh and the low $35, the value and the bottom of the sensitivity range in a [2025 NETL report](https://www.osti.gov/servlets/purl/2531164) [S]. The low case also strips out contingency and owner's costs.
- **Pipeline.** Chart reading from the [NETL transport and storage guideline](https://netl.doe.gov/projects/files/QualityGuidelinesforEnergySystemStudiesCarbonDioxideTransportandStorageCostsinNETLStudies_073124.pdf) for 100 km, then extrapolated to smaller flows and shorter distances [D].
- **Storage.** A straight-line fit to 15 NETL cases in the same guideline (Exhibit 3-6) gives $1.2M a year, plus $3.0M per injection well, plus $4.6 per tonne [D]. They include characterization, monitoring, 25-50 years of post-injection care and financial responsibility [S], converted to the 7.5% charge. The low case uses NETL's low-cost design and best reservoir.
- **In place.** Fees come from [Puro](https://puro.earth/fees) (EUR 0.90 at 1 Mt, EUR 4.00 at 100,000 t) and [Isometric](https://isometric.com/pricing) ($3 and $6) [S]. Sampling is one soil sample per hectare per year. The density is recommended in [Isometric's weathering protocol](https://registry.isometric.com/protocol/enhanced-weathering-agriculture/1.2) [S]; yearly repetition is [A]. A sample costs $62-150: [laboratory prices](https://www.udel.edu/content/dam/udelImages/canr/pdfs/extension/environmental-stewardship/fee-schedule-soil-lab.pdf.pdf) [S] plus field labor [A]. Uptake is 116 / 30 / 10 t CO2 per hectare per year [D from NETL / A / A]. Staff, modeling and audits cost $0.5M-2M a year at 1 Mt and $0.3M-1M at 100,000 t [A].

**Fixed and scaling shares, in place.** Fixed: 24% / 17% / 10% at 1 Mt and 36% / 42% / 32% at 100,000 t (low / central / high). The rest scales with tonnes.

## Where the two differ by more than a quarter, and whose input is better supported

- **Compression, low end (+52%).** The study's $7.9 is a 2006 correlation for a bare compressor and pump; drying is not among its cost terms [S]. NETL's complete plant is better supported. The $12 floor strips contingency and owner's costs and uses $35 power.
- **Compression, high end (+37%).** Both start from the same NETL case. The study uses $30/MWh and keeps NETL's capital charge factor of 6.05% [S]; at the study's own 7.5% it is about $15.5 [D]. This rebuild at $30 gives $15.6 [D]. The rest of the gap is the power price: $30 round-the-clock is favorable, $67 is a NETL input. The rebuild's price index (1.405) is above the plant-cost index (1.34, partly assumed); with that, central is $18.6, or $15.2 at $30 [D].
- **Storage, low end (+135%).** The study's $2.1 is from a [Global CCS Institute model](https://www.globalccsinstitute.com/wp-content/uploads/2025/12/Cost-of-CO2-Storage-1225.pdf): up to nine wells at 1 Mt per year each, and 82-108 Mt injected over 20 years even in its closed-boundary cases (Table S2), about 4-5 Mt per year [S]. It excludes intra-field lines and did not test permitting or liability. It is a large site, not a 1 Mt per year one.
- **Storage, high end (+36%).** The study's $6.3 is NETL's best formation at 4.3 Mt per year. NETL's smallest case is $9.65 (2023 $) at 1.42 Mt with two wells [S], about $9.45 at the 7.5% charge [D].
- **In place, 100,000 t, low end (-26%).** A smaller assumed fixed program and no per-site cost. Neither side is better supported.

The in-place agreement at 1 Mt is partly built in: both use the same fee schedules. The sampling models are independent.

## The two conditions on statement 2

- **Sampling rule.** At one sample per hectare per year and 10 t CO2 per hectare, the total is $20 at 1 Mt [D]. The study's lower figure needs far sparser pooled sampling.
- **Registry.** Fees carry the result. With [Verra's levy](https://verra.org/documents/verra-program-fee-schedule-v1-2/) of about $0.27 including transfer and retirement, the best case at 100,000 t would be $3.8 [D], and that omits a separate verifier's bill beyond the assumed audit budget. Verra's [agricultural weathering method](https://verra.org/methodologies/methodology-for-enhanced-rock-weathering-on-agricultural-lands/) is on hold, to be reassessed in Q3 2027 [U, search summary]. Other in-place pathways under Verra were not checked. So $3.8 is not a route available today.

## Weak points

- Storage at 1 Mt lies below NETL's smallest case (1.42 Mt) and drops to one well; with two wells it is $11.5 [D], the reconciled high. At 100,000 t it is a far extrapolation and should be read as "tens of dollars".
- No measured cost was obtained. Quest's cost reports did not open. A [CarbonSAFE engineering estimate](https://www.osti.gov/servlets/purl/1871212) for about 1 Mt per year at Decatur, with compression already built, gives $18-24 (2011 $ for storage) for operating, pipeline and storage [S], consistent with the totals here.
- Water-dissolved injection was not priced. Per net tonne, all costs are higher.

## Independent check (31 Dec 2026, second AI session)

**Confirmed** [S, D]: `results.csv` and `comparison.csv` reproduced byte for byte and matched `frozen.csv` before edits. Opened and matched: both NETL compression cases (cost, kW, TOC), the NETL storage exhibits and financing, the 2023 NETL compression case behind the study's $13.9, the McCollum cost terms, the GCCSI range and exclusions, Puro tiers and premiums, Isometric bands, and the CPI, compressor and deflator averages.

**Corrected (old to new):** storage reconciled high 8.6 to 11.5 (two wells); compress-and-inject high 30 to 33; compression verdict "12-19" now read as 15-19 central with a 12 floor; $35 power from [U] to [S]; "hub" claim now rests on injected tonnage; "no suitable Verra method" now "on hold" [U]; "monitoring alone" at 100,000 t to "monitoring and registry fees". `frozen.csv` and `results.csv` are unchanged.

**Effect on the machine totals** ([reconcile_machine](../reconcile_machine/README.md); `check` rows in `comparison.csv`): using these compression, pipeline, storage, registry and overhead figures raises the central all-in total by about **$11 per net tonne** (249 to 260), or $6 with compression at their $30/MWh. Documented rises about $5 (390 to 395, high inputs) and best about $4 (184 to 188, low inputs) [D]. Some overhead overlap is possible.

**Not checked:** the pipeline chart reading, laboratory prices, Isometric protocol text, the Verra fee page, the dollar-euro rate, and any measured project cost.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Expected values for the after-capture chain.** Before any capture, compressing and injecting is expected to cost $31 a tonne at 1 Mt a year and $99 at 0.1 Mt ([expected-cost note](../../expected/README.md)), against the $17-33 central range here at 1 Mt.
- (1 Jan 2027 session) **Ethanol CO2 (not air capture), rebuilt.** Expected about $75 at the best documented plant and $64-81 across deployments, with no documented supply at $50 or less ([plant note](../../biogenic_e20/README.md); [blind rebuild](../../replication/fermentation/README.md)). These include site lines this chain leaves out.
- (1 Jan 2027 session) **Injection cost, later comparison.** The $31 at 1 Mt a year is central compression plus injection per tonne stored. The [hub study](../../hub_e20/README.md) gets a floor of $17.9 with every input at its best and $38 at expected inputs, per net tonne; $20 is below the expected figure.
