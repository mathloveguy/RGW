# What verification of large greenhouse-gas quantities costs

Evidence extraction, 31 December 2026, AI desk work. No expert review. `python3 verification.py` rebuilds [verification.csv](verification.csv) and [sources.csv](sources.csv). Tags: [S] read in an opened source, [D] derived, [U] unverified. Costs are in the source's currency and year.

## Findings

- **Verification well under $1/t is routine for large metered emitters.** It costs a few cents or less. Whole compliance MRV is about EUR 0.1-0.4/t for the largest EU installations.
- **It is not routine for stored CO2.** Field monitoring of geologic storage at about 1 Mt/y is about $1-4/t, before any registry or verifier.
- **No documented case of an in-place removal verified below $0.50/t at 1 Mt/y or more was found.**

## Documented costs

| Programme | Scale | Per tonne | What it covers |
|---|---|---|---|
| EU ETS, 2023 data | all stationary | EUR 0.2-0.8 | all MRV [S] |
| EU ETS | largest installations | EUR 0.1-0.4 | all MRV [S] |
| EU ETS | below 25 kt/y | EUR 3-7 | all MRV [S] |
| EU ETS | at 1 Mt/y | EUR 0.009 | verifier fee: all-size average EUR 9,000 / tonnes [D] |
| UK phase III, 2015 report | above 500 kt/y | GBP 0.03 | weighted compliance cost [S] |
| UK phase III | below 25 kt/y | GBP 2.83 | same [S] |
| US Subpart RR, saline reference site | 1.84 Mt/y | $0.13-0.17 (2008$) | reporting cost, ex-ante [D] |
| Commercial storage monitoring | about 1 Mt/y | $1-4 | monitoring only [S] |
| Sleipner / Quest | about 1 Mt/y | EUR 2.0 / CAD 1.5-2.0 | monitoring only [S] |

Sources and quotes:

- [European Commission SWD(2026) 616](https://climate.ec.europa.eu/document/download/99598752-a214-4e89-bddd-6aeb10a96d0d_en?filename=swd_2026_616_part_5_en.pdf), pp.46 and 168-176: "a range of 0.2 to 0.8 euro/tonne CO2"; "for the largest installations the range is 0.1-0.4 EUR per tonne of CO2"; "for verification 9 000 EUR". These are survey estimates.
- [UK cost of compliance report](https://assets.publishing.service.gov.uk/media/5ccb1d40e5274a34eb6b991f/Cost_of_Compliance_Report.pdf): "large emitters above 500kt CO2e typically experience costs of GBP 0.03 per tonne".
- [Federal Register 75:75073](https://www.govinfo.gov/content/pkg/FR-2010-12-01/pdf/2010-29934.pdf), Tables 4-5: saline site 1,842,885 t, $318,000 then $240,000 a year. EPA verifies these reports itself; no third-party fee is included.
- [IEAGHG 2020-01](https://publications.ieaghg.org/technicalreports/2020-01%20Monitoring%20and%20Modelling%20of%20CO2%20Storage.pdf): projects of about 1 Mt/y "appear to have converged on monitoring costs of $1-4 million USD per year".
- [CARB 2007](https://ww2.arb.ca.gov/sites/default/files/barcu/regact/2007/ghg2007/isor.pdf), p.64: medium-complexity facilities $7,000-50,000 a year for reporting and verification; refineries "$50,000 to over $300,000". [CARB 2018](https://ww2.arb.ca.gov/sites/default/files/barcu/regact/2018/ghg2018/isor.pdf): $5,155 a year added per newly subject entity, mostly verification.

## Registry list fees

One project, one verification a year, USD per tonne [D from published schedules]. Only Isometric includes the verification body.

| Registry | 100 kt/y | 1 Mt/y | 10 Mt/y |
|---|---|---|---|
| [Climate Action Reserve](https://climateactionreserve.org/how/program/program-fees/) [U, 403] | 0.21 | 0.20 | 0.20 |
| [Verra](https://verra.org/wp-content/uploads/2026/09/Verra-Program-Fee-Schedule-v1.2.pdf) | 0.26 | 0.23 | 0.23 |
| [Gold Standard](https://globalgoals.goldstandard.org/fees/) | 0.28 | 0.25 | 0.25 |
| [American Carbon Registry](https://acrcarbon.org/wp-content/uploads/2026/04/ACR-Fee-Schedule-April-2026.pdf) | 0.32 | 0.30 | 0.30 |
| [Puro.earth](https://puro.earth/fees) (EUR x 1.130) | 4.54 | 1.02 | 0.45 |
| [Isometric](https://isometric.com/pricing) | 6.00 | 3.00 | 3.00 |

**Buyer acceptance.** [Microsoft's delivered-credit table](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/msc/documents/presentations/CSR/2026-FY25-California-AB-1305-Regulation.pdf) shows Puro and Isometric for durable projects, and Verra for tree planting [S]. That is one buyer's record, not an acceptance rule. Frontier's rules were not checked. A cheap levy helps only if the registry has a suitable method that buyers accept; this was not established for Verra, Gold Standard, ACR or CAR.

**Verifier fees for removals.** No published day rate or typical fee for a durable-removal audit was found. Older Australian land-project estimates (AUD 9,000-13,250 per audit) and CDM transaction costs (EUR 0.1/t for very large projects) were seen only in search summaries [U].

## Government procurement

- [Canada](https://www.canada.ca/en/treasury-board-secretariat/news/2026/11/government-of-canada-establishes-national-standing-offers-for-canadian-carbon-dioxide-removal-credits.html): suppliers "must follow rigorous scientific protocols and undergo independent verification and certification"; at least $10 million of purchases by 2030 [S]. No registry or verification budget is stated.
- US DOE purchase prize: third-party verified removal is required [U]; rules and verification budget not read.

## Lowest documented values

| | 1 Mt/y | 10 Mt/y |
|---|---|---|
| Verifier fee, metered combustion | about EUR 0.01 [D] | below that [D, no size-specific source] |
| Whole compliance MRV | GBP 0.03 (above 500 kt) | no separate figure; same band |
| Storage monitoring | $1-4; reporting-only estimate $0.13-0.17 | no documented case found |
| Removal registry usable today | EUR 0.90 plus auditor (Puro) | EUR 0.40 plus auditor (Puro) |

Korea ETS verification fees and EPA Class VI or 45Q per-tonne verification costs were not found.

## What makes the cheap cases cheap

The sources tie low unit cost to volume. The EU report says cost per tonne falls as installations grow, and combustion is mostly calculated from fuel use and emission factors. The likely further reasons are our reading, not a measured decomposition: existing commercial meters, one site, mature rules and standard forms, and no counterfactual baseline.

An in-place removal programme would need the same things:

1. A metered quantity that is itself the credited quantity (a closed reactor or injection stream), not a small change in a noisy stock.
2. Megatonnes per site or per audit.
3. A fixed, standard method, with audits sampling records and no bespoke model review.
4. A levy far below Isometric's $3: a public or compliance programme, or a negotiated price.

Open fields, cropland and tailings fail the first condition. Their sampling cost has no analogue in the compliance programmes.

## Are the MRV note's figures high, low or right?

- **List prices ($2.4-5.7/t at 1 Mt/y): right as today's prices, high as a floor on resource cost.** The fee inputs reproduce (Isometric $3, Puro EUR 0.90). They are market prices, not the measured cost of verifying.
- **At-cost model ($1.5-3.0/t): not contradicted.** Its 600 auditor hours at $173 are about $0.10/t at 1 Mt/y, roughly ten times the average EU verifier fee. So the audit is unlikely to be understated if a removal audit can be made routine. Staff, sites, sampling and bias drive the total, and these sources do not test them.
- **"Below $0.50 needs a near-zero fee": right for durable registries today, too strong as a general limit** for metered streams.
- **Geologic storage is the warning.** A metered injection stream is cheap to count, but proving it stays underground has cost $1-4/t at 1 Mt/y at commercial sites. Whether 10 Mt/y brings that to $0.1-0.4 is an assumption that scaling would have to show.

## Independent check (31 Dec 2026, second AI session)

- **Rerun:** `verification.py` reproduces both CSVs byte for byte.
- **Confirmed (9):** EUR 0.1-0.4/t for the largest installations, 3-7 below 25 kt, 0.2-0.8 overall, and EUR 9,000 average verification cost (SWD(2026) 616 part 5, pp.168-176; a survey average of respondents, and the totals include some free-allocation costs); Verra $0.23 levy, $750 account, $2,500 verification request; Gold Standard $0.25 cash, $1,000 and $2,000; American Carbon Registry $0.30 activation, $1,500 account; Puro EUR 4.00, 0.90 and 0.40 tiers plus EUR 1,400; Isometric $6 at 100-150 kt and $3 above 500 kt; storage monitoring "$1-4 million USD per year" at about 1 Mt/y, Sleipner about EUR 2.00/t, Quest CAD 1.5-2.0/t (IEAGHG 2020-01).
- **Corrected:** none.
- **Read with care:** Isometric's biosphere pathways are cheaper ($5 falling to $2/t above 350 kt), and its band follows the previous year's issuance. Verra, Gold Standard and ACR also charge about $0.02/t for retirement, and Puro EUR 0.25/t unless waived; the table leaves these out.
- **Could not open:** Climate Action Reserve (403, not retried; stays [U]). The UK, US and California rows were not rechecked.
