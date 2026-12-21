# Which methane is available for drainage at Hunter Valley?

**Ask for a zone and year breakdown before using the 11% figure.** Two calculations restricted to the named zones give about **7.6% of project Scope 1** under favourable assumptions. Including all seven production rows gives **10.75%** in one calculation. A different gas inventory, preferential recovery of methane or other mitigation could alter the result. The panel's underlying model was unavailable for this check.

## Decision and comparison

[The NSW panel's 3 February 2026 advice, pp. 4–5](https://www.planning.nsw.gov.au/sites/default/files/2026-08/ieapm-advice-on-hunter-valley-operations-continuation-project.pdf#page=4) discusses 30% gas drainage in Zones 3 and 4 of Domain 3 and full methane conversion to CO₂. It gives a 27% fugitive reduction and an 11% life-of-mine Scope 1 reduction. The amended baseline already excludes Domain 1. Crediting its removal again would double count.

[The August 2025 EMM assessment, Table D.1](https://majorprojects.planningportal.nsw.gov.au/prweb/PRRestService/mp/01/getContent?AttachRef=SSD-11826681%2120250807T013253.725+GMT#page=98), gives **6,019.5 kt CO₂e of extraction fugitives** within **15,104.2 kt CO₂e of Scope 1** across HVO North and South in Scenario 3. A 27% cut to the first is 1,625.3 kt CO₂e or 10.76% of the second. The two percentages agree after rounding. The issue is the quantity of methane available **in the stated zones**.

The [NSW decision](https://www.ipcn.nsw.gov.au/cases/hvo-north-and-south-open-cut-coal-continuation-projects) and [South consent B1–B5, p. 11](https://www.ipcn.nsw.gov.au/sites/default/files/2026-09/Development%20consent%20HVO%20South%20%28SSD%2011826621%29.pdf#page=11) require a Domain 3 study and trial. The [reasons, printed p. 22](https://www.ipcn.nsw.gov.au/sites/default/files/2026-09/Statement%20of%20Reasons%20for%20Decision%20HVO%20Continued%20Operations%20Project%20%28SSD%2011826681%20%26%20SSD%2011826621%29.pdf.pdf#page=25) describe this process. The [operator's December plan, §1.2.1.2](https://www.hvo.com.au/wp-content/uploads/2026/12/Rehabilitation-Management-Plan-3.pdf#page=19) indicates a 1 January 2027 intended start. The case page also lists an appeal. Actual commencement and the effect of litigation on timing remain unconfirmed. B1 runs from commencement of development under the consent, subject to any different agreement with the Planning Secretary. The consent date alone cannot set a deadline.

## Two checks

**1. Read the annual chart.** In [Figure 3.12](https://majorprojects.planningportal.nsw.gov.au/prweb/PRRestService/mp/01/getContent?AttachRef=SSD-11826681%2120250807T013253.725+GMT#page=53), measure the combined height of the two target zones as a fraction of each year's stacked bar. Multiply by that year's Table D.1 extraction emissions. Ignore the shaded earlier proposal. This allocates approximately **4,232 kt CO₂e**, or 70.3% of the extraction total, to the targets.

For a deliberately favourable case, treat that whole pool as methane that would otherwise reach the atmosphere. Drain 30% of that methane and oxidise it all. Use the report's [methane factor of 28, Table 2.1](https://majorprojects.planningportal.nsw.gov.au/prweb/PRRestService/mp/01/getContent?AttachRef=SSD-11826681%2120250807T013253.725+GMT#page=23). Full oxidation of a tonne of fossil methane releases approximately 44/16 tonnes of CO₂. The maximum net saving on those assumptions is

    4,232 × 0.30 × (1 − 2.75/28) ≈ 1,145 kt CO₂e.

That is **19.02% of extraction fugitives, 7.58% of Scope 1**. This calculation leaves native CO₂ unchanged and gives no credit for displacing other fuels. Power demand, leaks and incomplete combustion could reduce benefits. Draining a fraction of total gas could recover a different fraction of the methane.

[The annual series](zones.csv) comes from PDF vector paths. Its scale check uses 213 drawing units for 1.2 Mt CO₂e. Each complete bar agrees with its published year to within 10 kt. As a stress case, add four units to the **combined** target height in every year, shrink the full bar by four units and clip the fraction at one. Even then the favourable result is **8.66% of Scope 1**. This perturbation has no statistical confidence interpretation.

**2. Rebuild a production proxy.** For each row of [Table 3.10, PDF p. 51](https://majorprojects.planningportal.nsw.gov.au/prweb/PRRestService/mp/01/getContent?AttachRef=SSD-11826681%2120250807T013253.725+GMT#page=51) with run-of-mine (ROM) tonnage, multiply million tonnes by m³ of gas per tonne and by methane volume fraction. The target rows give

    39.0 × 5.73 × 0.573 + 31.4 × 6.57 × 0.455 = 221.9139 million m³ CH₄.

Multiply by 0.6784 kg/m³ at standard conditions to get kt CH₄, then by 0.30 and (28 − 2.75) to estimate the net change in kt CO₂e. Keep the other assumptions fixed.

| Production rows included | CH₄, million m³ | Net change, kt CO₂e saved | Share of extraction fugitives | Share of Scope 1 |
|---|---:|---:|---:|---:|
| Domain 3, Z3 and Z4 | 221.91 | 1,140 | 18.94% | 7.55% |
| All printed ROM rows | 316.08 | 1,624 | 26.98% | 10.75% |

The second row reproduces the rounded percentages. This coincidence cannot tell us what the panel did. The 27% figure could also describe the **methane component of the treated zones** since 0.30 × (1 − 2.75/28) is 27.05%. Applying that percentage to the whole mine would require a separate justification.

The ROM proxy **does not reconcile to the inventory**. Adding native CO₂ to all seven rows gives 6,499 kt CO₂e, about 8% above Table D.1. The [measurement determination, §§3.21–3.23](https://www.legislation.gov.au/F2008L02309/2026-07-01/2026-07-01/text/original/pdf#page=145), gives the conversion factors and distinguishes stratum mass, below-floor releases and prior recovery. The public ROM rows omit the mass under the floor. They need not represent every gas-bearing stratum or the annual extraction mix. Do not average the two checks. They use the same assessment.

## What would change this conclusion?

* To reach exactly 27% of project extraction emissions by oxidation alone would require **64.37 kt of otherwise released CH₄ destroyed**. That is **42.76% of the target ROM proxy's methane**. If 30% refers to raw gas volume, the recovered mixture would need to average about **73.6% methane** under the proxy, assuming complete destruction. Either a richer stream or a larger eligible gas inventory is testable.
* Rounding alone is insufficient. To round to **both** 27% and 11% (nearest integer) takes at least max(0.265 × 6,019.5, 0.105 × 15,104.2) = 1,595.17 kt CO₂e. The unperturbed chart would require at least 41.8% methane destruction even at the all-methane limit.
* A year-by-zone balance could distinguish gross gas volume, methane recovery, gas sent to flare, methane destroyed and net CO₂e. The [applicant's July response to hearing questions, Q3](https://www.ipcn.nsw.gov.au/sites/default/files/2026-07/Applicant%20Response%20to%20Public%20Hearing%20Questions%20on%20Notice.pdf#page=8) explains why the assessment did not credit a pre-drainage benefit. Neither this reconstruction nor the panel scenario measures performance.

## Why timing belongs in the study

The chart places 1,462 kt of the 4,232 kt target pool in 2027–29, or **34.5%**. Apply the gas mix in Table 3.10 separately to the two chart segments to illustrate how the decision changes. With methane and carbon dioxide percentages m and c, use m × 0.6784 × 28 / (m × 0.6784 × 28 + c × 1.861) as the fraction of the segment's CO₂e due to methane. This assumes the released gas has the reported average composition. The true mix can change with depth, time and well selection.

| First affected extraction | Treat both zones as all methane | Apply the two printed gas mixes |
|---|---:|---:|
| 2027 | 1,145 kt CO₂e (7.58%) | 1,050 kt CO₂e (6.95%) |
| 2030 | 749 kt CO₂e (4.96%) | 688 kt CO₂e (4.55%) |

Percentages are of the original full-life Scope 1 total. Both cases assume an immediate, sustained 30% recovery of otherwise emitted methane for eligible years, with no ramp. These are examples. They hold the assessment schedule fixed and make no prediction of approvals, site access or start dates. A trial start does not imply full deployment.

**Check gas units.** The [NSW EPA guide, §2.2.1](https://www.epa.nsw.gov.au/sites/default/files/2026-10/26p4666-ghg-mitigation-guide-for-nsw-coal-mines.pdf#page=17) describes one potentially feasible setting with more than 5 m³/t of methane, thick seams and suitable recovered gas composition. The two reported total gas averages exceed five. Their implied methane averages are only 3.28 and 2.99 m³/t. Local peaks, permeability, seam thickness and the delivered mix require testing. The guide's example cannot determine feasibility for the two zones.

**Information to seek before trial design is fixed.** For each zone and extraction year, request the undrained CH₄ and CO₂ by stratum (including below-floor gas), tonnes due for extraction, the fraction accessible before mining, and the dates by which wells must operate. Require the trial to record selection criteria, a comparable undrained area or measured pre/post gas content, metered standard volume, composition, capture uptime, methane slip, combustion efficiency and energy consumption. Reconcile net changes with both project totals, report uncertainty and avoid giving credit for gas that would have stayed underground. Include unsuccessful wells and distinguish a test at a favourable location from a production-weighted rate. A direct measurement or traceable model can replace the digitisation.

## Reproduction

Use the [amendment PDF](https://majorprojects.planningportal.nsw.gov.au/prweb/PRRestService/mp/01/getContent?AttachRef=SSD-11826681%2120250807T013253.725+GMT) as `assessment.pdf`, Poppler's `pdftotext`, Python 3 and pypdf (checked with 6.16.2). From this directory run

```sh
python3 hvo.py assessment.pdf > /tmp/hvo-zones.csv
diff -u zones.csv /tmp/hvo-zones.csv
```

[The script](hvo.py) checks the PDF digest, tables and bar alignment, then writes annual data to stdout and scenario totals to stderr. The CSV retains more digits for audit than the chart supports. A separate AI extraction using chart fill patterns instead of stroke paths obtained 756/1,078 drawing units for the two zones before annual calibration. This is a consistency check on one document. Independent engineering review, the panel's assumptions and measurements from the trial remain outstanding.
