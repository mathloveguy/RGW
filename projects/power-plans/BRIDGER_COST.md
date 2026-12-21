# What is a one-year Jim Bridger 3 conversion worth?

**20 December 2026 · AI check of public model outputs.** Ask for direct retirement and conversion on the same date, with January–May replacement capacity, a schedule of remaining capital recovery and gas commitments, and consistent costs at final exit. Two specific items can materially affect the comparison.

[Historical dispatch and break-even bids](BRIDGER_BID.md) · [Existing gas reservations](BRIDGER_FUEL.md) · [Idaho Power shares the site](IDAHO_BRIDGER.md)

## The gas unit has at most seven months of service

[Draft Volume I, p. 165](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=183) sets January 1 as the conversion selection date and keeps the unit offline until June 1. In Base SC, expansion workbook 342767, Portfolio Data L2666:L2667 adds 349 MW in 2031 and removes it in 2032. Even with uninterrupted operation from June 1 through December 31, the upper limit on that rating is 5,136 hours × 349 MW = **1,792,464 MWh**. The conversion itself cannot cover winter 2030–31 after coal stops. Ask how the unit is accredited during the outage, whether the dispatch model enforces it, and what will cover a late restart.

[Meeting 6, slide 41](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/PacifiCorp_2027_IRP_PIM_6.pdf#page=41) distinguishes existing lateral capacity from the need to arrange gas transportation. [Volume III, Appendix J, p. 139](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_III_Draft.pdf#page=141) defines generic fixed O&M to include applicable gas transport and capitalized fixed O&M. The public summaries do not reveal a separate Bridger 3 conversion invoice, annualized unit build charge, transport term or cancellation amount. Zero cost cannot be inferred.

**Decision threshold.** Express all costs in equivalent 2031 dollars. If the alternative earns the same capacity and reliability value, each $1 million of extra net fixed commitment requires at least **$0.558/MWh** in displaced variable cost advantage, rising to $1.116/MWh at half of that maximum generation. More generally, multiply net savings per MWh by actual output and add the separately valued firm service and other avoided commitments. That is the ceiling on net fixed costs. Include post-retirement payments and residual value on both sides. There is no published unit output or matched 2031 comparison from which to infer the actual ceiling.

### A conditional fixed-cost estimate

Under MN dispatch, the 2031 converted-fleet fixed line in Cost Summary H20 is $102.594M on 2,205.507 MW in Base SC versus $68.213M on 1,588.507 MW in BDG Retire. The difference is 617 MW, consistent with 349 MW of Bridger 3 and 268 MW of other conversion capacity. To isolate the latter, use the Base HH design’s difference between SC and MN dispatches. Generator_by_Category, Coal-Conversions, columns AC and L give 90.242 MW and $6.855M of difference. Pricing 268 MW at that same $75,965/MW leaves **$14.023M** on the fixed line in 2031, equivalent to $7.82 per MWh at maximum output. The same calculation using each year's contemporaneous rate leaves effectively zero residual in 2032–33, when only the 268 MW remain. This is conditional on the extra capacity carrying a uniform rate and all other conversion charges matching. The estimate cannot establish all-in capital cost, avoidability or a gas contract. The unexplained capacity difference itself needs reconciliation.

## A $401.48M present-value difference in retirement charges

In the two forced variants, the system retirement lines differ only in one year. BDG Retire shows $678.814M and BDG GCV shows $22.803M in Cost Summary K26 and K28 for 2034. The $656.011M difference has a present value of $401.481M at 6.33% over eight years. It appears in each of the five operating futures. This is a **portfolio** difference. Ask which liabilities follow each unit, which are common, what remains after 2046, and whether the forced exit and gas cases use the same treatment of unrecovered capital, decommissioning and reclamation.

| Retire minus conversion, $M present | LN | MN | MM | HH | SC |
|---|---:|---:|---:|---:|---:|
| Published unadjusted ST gap | +23.32 | −195.27 | −132.35 | +16.66 | +309.88 |
| Gap excluding that retirement difference only | −378.16 | −596.76 | −533.83 | −384.82 | −91.60 |

The second line is an accounting sensitivity with all other entries fixed. Reducing the retirement differential by just 5.81% in LN or 4.15% in HH would erase the respective cost advantage of conversion. The SC threshold is 77.18%. The draft forces different coal exit dates and different replacements, so none of these values is the economics of a one-year conversion.

**Confirm the year labels.** Build Costs L12 labels the same retirement charge 2033. That sheet's E4:X4 runs 2026–45 while Cost Summary D5:W5 runs 2027–46. Generator, battery and retirement entries match by position after units conversion, carrying into the later year. Transmission matches by calendar label over the 19 years shared. Changing only the year of the retirement differential from 2034 to 2033 increases its present value by $25.41M. Ask for the actual cash-flow dates and treatment of 2046 additions. Stale labels or timing conventions could explain this pattern. It does not establish a pricing error. The same distinction affects Base SC’s aggregate $46.822M retirement line, labelled 2032 in Build Costs and 2033 in Cost Summary. No unit-specific attribution follows.

Run `python3 -B bridger_cost.py /path/to/2027.zip` with [the December 15 archive](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/studies-support/2027%20IRP%20Draft%20Workpapers.zip) and the project's pacificorp_audit.py on the import path. The [reproducer](bridger_cost.py) checks both forced designs across all markets and the selected SC and HH runs used above. No independent human review or decision change is established.
