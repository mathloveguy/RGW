# Waste methane recovery without subsidies

[Download the operator kit](Methane-Bid-kit.zip) · [Two-page operator brief](pilot/brief.pdf) · [Offline calculator](pilot/Methane-Bid.html) · [Start a local test](pilot/) · [Measurement protocol](validation/)

**Pilot decision.** Test existing landfill meters before buying equipment. Find drops worth checking on routine visits. Reserve existing gas uses and pay for incremental power only when independently measured whole-site methane falls. No operator has confirmed a bid, a trial or a reduction.

| Question | Evidence and decision |
|---|---|
| Which work orders merit review? | At one site, [ten alerts per month](triage/) anticipated 15 of 85 matched next-month repairs versus 11 using the largest flows. Weak transfer across years. Compare blind against an actual planner. |
| Is there a paying outlet? | [107 US matches](outlets/) yield 39 positive scenarios under a favorable annual model. With stricter [monthly limits](outlets/SHORTLIST.md), 5% extra gas and a $75,000 charge only two of 106 clear $75/MWh. Unverified prices and mostly estimated monthly profiles. |
| Can a cheaper service work? | [JED example](pilot/OFFER.md) at $65/MWh and 5% extra gas leaves $14,404/year to the operator and $5,200 to the contractor after assumed costs and allowances. At 3% the contractor loses $8,500. Verify contract and monitoring scope before offering terms. |
| Can a profitable trial raise emissions? | [Paired check](validation/) detects higher relative emissions in one of eight constructed cases despite identical positive mean surplus. Require independent replication. |
| Which alternatives should wait? | [Per-well control fees](field/) lose money in a historical late-winter comparison without credits. [Dissolved recovery](water/) is sensitive to flow, prior oxidation and avoidable power. A [receiving station](#can-existing-treatment-assets-earn-a-private-return) needs cheaper installation or stronger fees. |

## Global research boundary

**The additional 16.27 Mt CH₄/year remains unfilled.** This is the 2050 difference between two waste portfolios against a low-emissions proxy for delivered pledges. It is not a conversion of methane into 10% less warming. At unchanged service, the [noncommercial accounting](residual/) requires another 41.46% of remaining waste methane emissions after the technical tier. Even a high-cost extension adds only 1.855 Mt. Existing municipal solid waste alone contributes 16.14 Mt of residual emissions in this allocation, before access, baseline obligations or losses. A 50% cut across all residual solids would still require nearly the entire projected global wastewater volume at a concentration seen in methane-rich effluents. Retain the target as a stress test. Book zero demonstrated additional tonnes.

The separate [satellite check](plumes/) uses **Data by Carbon Mapper®** for noncommercial mitigation research under [its terms](https://carbonmapper.org/terms). Keep both research folders and their results out of commercial packages. The operator analysis uses a separate US public data calculation.

**Next independent work.** Repeat the ten-record test at a second facility against existing work orders, measure the available error budget from full-year records, and check for an energy-only marginal price in updated utility filings. For global scale, split residual domestic emissions between treatment facilities and inaccessible diffuse sources before assigning any recovery. Do not extrapolate one site to the world.

## Reproduce the operator kit

Run `python3 package.py /path/to/new-kit.zip` from here. It uses an explicit list of operator files and excludes site records, outputs from field runs and the two restricted research modules. Each module documents its own data sources and checks.

## Can existing treatment assets earn a private return?

**At a 10% capital charge, cap the installed bid at $2.36 million** for the historical Gresham study's throughput and prices. This is a 36.22% cut from its $3.70 million estimate even at an existing plant. A 30% saving still loses $24,412/year. Test the price and contracted waste volume together. A site may earn tipping fees without causing extra methane destruction.

[Oregon DEQ, Gresham feasibility study, table 9-2](https://www.oregon.gov/deq/FilterDocs/HauledWasteDEQACWA2015.pdf#page=35) evaluated a new receiving station and 395 kW of additional generation at a wastewater plant. Use the 2009-dollar capital estimate, $60,000 annual operation, $200,000 maintenance at years 10, 20 and 30 and 3,014,000 displaced kWh at $0.063. Remove the $1.573 million tax benefit and $20,800 annual renewable certificates. Compute capital recovery directly. The reported $133,000 annual gate revenue at $0.03/gallon implies 4.433 million **paid** gallons. Multiplying the entire 17,000 gallons/day design stream by 365 at that price would overstate the study's revenue by $53,150/year.

| Inputs, 30 years | Annual margin | Minimum fee per paid US gallon |
|---|---:|---:|
| Study volumes at 5% | +$6,291 | $0.02858 |
| Same at 10% | −$142,160 | $0.06207 |
| 10%, installed cost reduced 30% | −$24,412 | $0.03551 |
| 10%, $350,000 annual fee scenario | +$74,840 | $0.06282 |
| Same with 20% less paid volume and power | −$33,137 | $0.08937 |

[The later US DOE technical assistance profile, pp. 1–2](https://chptap.ornl.gov/profile/90/Gresham_WWTF-Project_Profile.pdf#page=2) reports approximately $350,000 tipping income and 12,000 gallons/day of fats, oils and grease. Assuming 365 receiving days implies $0.07991/gallon. The last two rows borrow this nominal price to stress an earlier proposal. They mix years, waste types and scopes and do not estimate realized profit. The later profile's $9.1 million total and whole-plant energy savings do not isolate the marginal receiving and generator project. The [city](https://www.greshamoregon.gov/environmental-services/water-services/wastewater-treatment-plant/) confirms full-scale use. Neither the gross energy figure nor fees alone establish net abatement. These liquid volumes cannot be substituted for mixed food waste tonnage.

## Supplier test

Quote receiving, metering and incremental power conversion separately. Price the option to reuse existing equipment and charge it for required repairs, spare capacity consumed and electricity it already produced. Require a floor on delivered **paid** volume, excluding disputed or diverted loads. Cap the fee at competing delivered disposal cost less transport and a customer saving. Decline if discounted cost exceeds the ceiling under adverse volumes. No government funding, environmental credits, free heat or gas sales enter this check.

Run `python3 screen.py bids.csv > results.csv`. Replace each row with a matched currency year and an incremental scope. Use constant real prices, annual end payments and net displaced electricity after parasitic loads, limited by on-site demand or priced export. Use only incremental fees net of hauling. Include labor, acceptance control, service, residuals, insurance and lost production in operating expense. Replace the decennial overhaul schedule in code for different terms. The capital ceiling equals discounted annual power and fee income less operating costs and overhauls. A negative ceiling rejects even free installed equipment. These are preliminary cash comparisons before tax, without salvage.

For climate accounting, trace the previous disposal route, displaced alternative use, gas capture and destruction, measured slip, transport and marginal power. Subtract emissions displaced by the previous use. Require a separately verified positive difference. Do not count gas already flared as new methane destruction or sell the same gas twice. No site credits enter the global calculation.
