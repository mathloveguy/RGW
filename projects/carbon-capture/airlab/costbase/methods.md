# Cost method and audit trail

This document explains how to regenerate the [reference plant comparison](README.md). Values are US dollars in the stated year. Every denominator is a metric tonne of CO₂ delivered at the stated plant boundary, except where an upstream or storage sensitivity is explicitly identified.

## Primary plant data

The main source is K. Patel et al., [*Direct Air Capture Case Studies, Sorbent System (Revision 1)*](https://www.osti.gov/servlets/purl/2520078#page=2), DOE/NETL-2024/4526, cover dated February 11, 2025. The cost estimate uses May 2023 dollars. The direct PDF contains a preliminary disclaimer page. Printed page numbers and exhibit labels identify the tables even if a PDF viewer handles this offset differently.

| Inputs | Printed page and source | How the calculation uses them |
|---|---|---|
| Geometry, price, loading, lifetime, heat and water | [13–14, Exhibit 2-2 and discussion](https://www.osti.gov/servlets/purl/2520078#page=26) | 370 vessels, 12 ft diameter, 0.95 ft depth, 24 lb/ft³ packed density, 0.8 mol/kg working capacity, 1 h adsorption, 0.11 h desorption, one operating year of life, $100/ft³ |
| Tariff and financial conventions | [16–20, §§3.3–3.5](https://www.osti.gov/servlets/purl/2520078#page=29) | $66.93/MWh, 1.093 as-spent multiplier, 0.0707 fixed charge, three-year construction |
| Duties and emissions | [35–42, Exhibits 5-16–5-30](https://www.osti.gov/servlets/purl/2520078#page=48), [81–83, Exhibits A-4–A-6](https://www.osti.gov/servlets/purl/2520078#page=94) | [duties.csv](duties.csv) stores auxiliary kW before rounding to MW, cooling load, operating air and steam flows, and dryer CO₂ vents |
| Equipment and spares | [109–123, Exhibits B-13–B-21](https://www.osti.gov/servlets/purl/2520078#page=122) | Fan quantities, ten buffer vessels, cooler, dryer, vacuum discharge, water balance and transformer context |
| Plant, owner and operating cost tables | [140–144, C-13–C-16](https://www.osti.gov/servlets/purl/2520078#page=153), [144–148, C-17–C-20](https://www.osti.gov/servlets/purl/2520078#page=157), [148–152, C-21–C-24](https://www.osti.gov/servlets/purl/2520078#page=161) | [revision.csv](revision.csv) groups accounts 1–14 by subtotal, keeps account 15 at subaccount level and records each construction stage in thousands of dollars. [duties.csv](duties.csv) includes owner and operating control totals. |
| Reported levelized results | [47–48, Exhibits 5-34 and 5-35](https://www.osti.gov/servlets/purl/2520078#page=60) | Main comparison for all three cases. The ±50% capital estimate range omits performance and energy-price uncertainty. |

NETL [declines to classify the estimate as a first-of-a-kind or mature nth-of-a-kind cost](https://www.osti.gov/servlets/purl/2520078#page=56). These are conceptual engineering estimates. The reports retain optimistic layout and financing assumptions.

The historical comparison uses Fout et al., [NETL, initial sorbent study](https://doi.org/10.2172/1879535), case 0B-EB in September 2019 dollars. [Exhibits 6-2 to 6-7](https://www.netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSorbentSystem_070822.pdf#page=76) supply the rates. [Exhibits 6-8 to 6-11](https://www.netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSorbentSystem_070822.pdf#page=81) supply [plant.csv](plant.csv), first charge, staffing, annual expenses, owner costs and cost per tonne. [Section 3.6](https://www.netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSorbentSystem_070822.pdf#page=33) gives the charge convention. Compared with this historical version, Revision 1 adds water co-adsorption, sensible heat and gas conditioning, changes geometry and cycles, and increases the assumed sorbent price. Escalating only the old total misses those effects. Our 2019 replay yields $465.35/t before transport and storage versus the report's $465.4/t. Our 2025 reprice of that older system is $635.45/t. The newer case 3-EB is the nearer indirect steam comparator at $903.94/t in 2025.

## Money and energy

[indices.csv](indices.csv) records the original index level, 2025 annual mean and ratio. Values were read December 29, 2026 from BLS and BEA series hosted by the Federal Reserve Bank of St. Louis. Use the cost month, or the quarter containing that month for quarterly data. Where a cost has only a year, average the 12 monthly or four quarterly index levels first. Use the arithmetic mean for 2025 in all cases. Revisions to historical published series can change later reconstructions.

| Series | Assignment | Sep 2019 → 2025 | May 2023 → 2025 |
|---|---|---:|---:|
| [WPU11](https://fred.stlouisfed.org/data/WPU11) | Machinery and equipment, also used for materials | 1.29756 | 1.07147 |
| [WPU11411501](https://fred.stlouisfed.org/data/WPU11411501) | Direct purchased equipment in compressor and vacuum accounts | 1.54220 | 1.11878 |
| [PCU236211236211](https://fred.stlouisfed.org/data/PCU236211236211) | New industrial buildings, a proxy for field work plus all of accounts 13–14 | 1.42987 | 1.00625 |
| [CIU2013000000000I](https://fred.stlouisfed.org/data/CIU2013000000000I) | Manufacturing compensation for the operating wage | 1.22738 | 1.07406 |
| [GDPDEF](https://fred.stlouisfed.org/data/GDPDEF) | General proxy for consumables, initial charge, land and storage services | 1.23700 | 1.05684 |

The table also retains other annual vintages for repricing a reference whose only time stamp is a year. The escalation mix is an analytical choice. Field labor is proxied by the output price of industrial construction, which also reflects materials and margins. The wage index includes benefits. We apply its *growth* to the historical base wage and retain the published burden percentage. Neither a local craft wage negotiation nor a specialty sorbent quote is implied. Single-index variants reprice **all installed capital only** by a single series, while leaving operating wages, consumables and electricity on the same updated basis.

The [EIA electricity annual, Table 2.4](https://www.eia.gov/electricity/Annual/table.php?t=epa_02_04.html) reports 8.51¢/kWh in the 2025 industrial column for the total US electric industry. We charge each metered kWh once. A specific contract would require interval demand, connection and standby costs, substituting its complete bill for this mean. [EIA industrial gas prices](https://www.eia.gov/dnav/ng/ng_pri_sum_a_EPG0_PIN_DMcf_a.htm) give $5.00 per thousand cubic feet and [EIA delivered heat content](https://www.eia.gov/dnav/ng/ng_cons_heat_a_epg0_vgth_btucf_a.htm) gives 1,037 Btu per cubic foot. Using the [IT Btu conversion](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b8), one thousand cubic feet contains about 1.0941 GJ HHV. Fuel costs $4.57/GJ before conversion losses. The gas-only ceiling is a comparison for heat supply. No gas is purchased in the three electric-boiler cases.

## From installed plant to annual cost

The direct equipment, material and field labor columns define the bare erected cost. The source adds engineering and construction management, process contingency and project contingency to reach total plant cost (TPC). In [accounts.py](accounts.py), each row's TPC is multiplied by the ratio of escalated to original bare components. This keeps the source engineering allowances and contingencies embedded once. All original installed rows receive one common normalization so that rounding of the grouped rows leaves the published TPC unchanged. In 1-EB, $226.789M bare, $45.358M management, $13.918M process and $43.275M project sum to $329.340M, within $1,000 of the reported $329.339M.

The following equations infer rates from the source tables to make cost changes reproducible. The rates match this plant at capacity factor `u = 0.85`. Their transfer to a differently staffed, scaled or utilized plant requires independent engineering. All operating expenses below are annual and already reflect utilization. Avoid a second capacity factor on either annual expenses or the 100,000 t denominator.

~~~text
P = installed TPC
L = 8 simultaneous operating positions × 8,760 h × $41/h × 1.30
M = 0.0076 P                            maintenance labor
A = 0.25 (L + M)                        administration and support
F = L + M + A + 0.02 P                  fixed cost with property tax and insurance
V = 0.0114 P + water + chemicals + electricity + fresh media + disposal

Startup = 0.5 (L + M + A) + V / (12 u) + 0.02 P
Stock = (initial media cost + annual chemicals / u) / 6
Overnight = P + Startup + Stock + initial media cost + land
            + (0.005 + 0.15 + 0.027) P
As spent = 1.093 × Overnight
Gate = (0.0707 × As spent + F + V) / 100,000
~~~

- The eight positions comprise one skilled operator, three operators, two foremen and two laboratory or similar positions on each shift. Continuous coverage totals 70,080 paid position-hours/y before relief arrangements. One position requires several employees. The base 2023 hourly wage escalates to $44.04 in 2025 before the 30% burden.
- Annual electricity is the sum of kW × 7,446 h × tariff. The reported annual water and treatment chemical dollars are used because the printed daily rates are rounded. The dryer glycol first charge belongs to the equipment and the waste stream is separately priced.
- The three systems buy 39,754 ft³ of fresh medium initially. Baseline annual makeup is 0.85 fills and disposal costs $0.86/ft³ before escalation. The stock term represents two months of full-output fresh material and chemicals. This interpretation matches each published 60-day inventory to the nearest $1,000. Startup also includes one month of full-rate consumables, material maintenance and waste.
- Land is $156,000 in the revised source and $125,000 in the older source before repricing. Site improvements and buildings are separate TPC rows. The three owner fractions after land cover spares, other owner costs and financing fees. Annual capital recovery is separate from the upfront fee.
- In the stress case the annualized rate becomes `0.08 / (1 − 1.08⁻²⁵)`, about 0.09368, applied to as-spent capital. We assign one annual calendar fill and disposal even at 85% utilization. Those time-based consumables enter startup at one twelfth of the calendar amount. The extra closure accrual is `0.10 P / 25` each year with no investment earnings. These are explicit sensitivities, with no salvage value. An investment decision would require dated cash flows, tax and depreciation schedules, financing and legally binding closure estimates.

## Reconciliation

[rev_checks.csv](rev_checks.csv) compares installed, inventory, overnight, as-spent, fixed, variable and electricity totals to the published figures. The largest absolute differences in the three replays are under $700 overnight, $13 fixed O&M and $500 annual variable O&M. An extra 1 kW implied by electricity billing in 2-EB and 3-EB accounts for about $498/y of the variable difference. The model uses the sum of published component powers.

- In 1-EB and 2-EB the rounded as-spent multiplier produces $0.143M more than each published as-spent amount. A less rounded multiplier could account for this. Applying the printed rates gives gate costs within $0.14/t of the main comparison.
- In 3-EB, [C-22](https://www.osti.gov/servlets/purl/2520078#page=164) prints $384.661M overnight and $422.052M as spent. Multiplication by 1.093 gives $420.435M. [C-24](https://www.osti.gov/servlets/purl/2520078#page=165) reports $798/t. [Exhibit 5-34](https://www.osti.gov/servlets/purl/2520078#page=60) reports $796.2/t, consistent with the explicitly rebuilt $796.14/t. We use the stated formula and retain the discrepancy. The differences are too small to change the $5/t decision.
- [rev_allocation.csv](rev_allocation.csv) uses the linearity of the above model at fixed duty. Run one disjoint group at a time with all other terms set to zero, assigning its dependent costs with it. The program checks the sum of all groups for capital, fixed, variable and total cost. The result is an accounting allocation, with no attribution of shared staff or controls to an individual vessel.

## Storage boundary and omissions

[Revision 1, §5.3.6 and Exhibit 5-51](https://www.osti.gov/servlets/purl/2520078#page=74) distinguishes a dedicated line and sink from the generic large-source assumption. In [screen.py](screen.py), we read the two curves visually to about $5/t at 0, 50, 100 and 500 miles. We use 2023 dollars and the May 2023 general factor. The 1 Mt/y storage case is left unpaired with plant cost to avoid reducing transport cost at fixed 100 kt/y production. [Section 5.3.5](https://www.osti.gov/servlets/purl/2520078#page=73) itself estimates about $621/t for 1-EB at 1 Mt/y on the original tariff and cost basis. The [older Illinois comparison, Exhibit 3-7](https://www.netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSorbentSystem_070822.pdf#page=32) has $2.07/t transport and $8.32/t storage in 2018 dollars. Its unrounded sum escalates to $13.09/t. Select one transport scenario for a given delivery path.

These estimates omit end-to-end certification and additional monitoring requirements outside the selected storage service, emissions penalties, any extra polishing needed to meet a real product specification, site permits or interconnection expenses beyond allowances, quantified emissions from supply chains and downstream services, and uninsured long-tail liabilities. The baseline follows the source exclusion of decommissioning and salvage. Neither the reference nor the stress test establishes a fully priced or verified removal project.
