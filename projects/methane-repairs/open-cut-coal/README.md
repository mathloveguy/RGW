# When does another gas hole change a methane decision?

**Preserve the forecast before the new gas results arrive.** Count how many locations support the seams and depth ranges that contribute the most to projected emissions. Compare those forecasts with later drilling before updating the model. Record the mitigation decision that followed.

| Open decision, checked 21 December 2026 | What the evidence changes | Next check |
|---|---|---|
| [Maules Creek, NSW](https://www.ipcn.nsw.gov.au/cases/maules-creek-continuation-project), written comments close **13 January 2027** | [Two samples in one hole](MAULES.md) cover the deepest band contributing 18.24% of the extra **fugitive** CO₂e in the 2025 schedules. Two more holes are proposed. | Check coverage, name the published April 2025 table as the benchmark for the new holes, reconcile identifiers and replace the schedule with the current plan. Fugitives are about 4% of the mine's Scope 1, and conditions B38, B39(e) and D10 already cover part of the request. Review the final B38–B45 text and the first annual comparison. |
| [Australian Method 2 review](https://consult.dcceew.gov.au/review-of-nger-method-2-for-estimating-fugitive-emissions-from-open-cut-coal-mines), feedback by **29 January 2027, 5 pm AEDT** | [Holding out entire wells](GALILEE.md) exposes a different error from withholding individual samples. [Placement](PLACEMENT.md) shows how an extraction change can reverse which observation would narrow uncertainty most under a stated bound. | Seek a mine with pre-drilling forecasts, later assays, locations, affected tonnes and an independently verifiable revision. |
| [Hunter Valley Operations](https://www.ipcn.nsw.gov.au/cases/hvo-north-and-south-open-cut-coal-continuation-projects) | [The two named zones](HVO.md) give a favourable 7.58% of Scope 1 under proportional recovery. Reproducing 11% requires further assumptions. | Look for actual commencement, trial scope and annual gas balances. Distinguish gross gas from methane, timing and destruction. |

Checked 24 December 2026: both deadlines are unchanged. The [Maules Creek case page](https://www.ipcn.nsw.gov.au/cases/maules-creek-continuation-project) shows 11:59 pm on 13 January 2027; public hearings ended on 11 December. New responses posted there include a [22 December Planning Department letter](https://www.ipcn.nsw.gov.au/sites/default/files/2026-12/Response%20to%20request%20for%20further%20information%20from%20DPHI_Redacted.pdf); a text search of it found no mention of fugitive gas, gas content or boreholes. The [online form](https://www.ipcn.nsw.gov.au/form/Maules-Creek-Continuation-Project) requires an Australian state and a street address, and the [submission guidelines](https://www.ipcn.nsw.gov.au/sites/default/files/2025-03/Public%20Submission%20Guidelines_APPROVED.pdf#page=7) say emailed submissions are not accepted. A submitter outside Australia should ask the Commission (ipcn@ipcn.nsw.gov.au) how to lodge well before the deadline. The [Method 2 consultation](https://consult.dcceew.gov.au/review-of-nger-method-2-for-estimating-fugitive-emissions-from-open-cut-coal-mines) shows 5:00 pm AEDT on 29 January 2027.

## Evidence for the Australian consultation

The [discussion paper, pp. 2–5](https://storage.googleapis.com/files-au-climate/climate-au/p/prj40a2397da99ab900780b4/page/fil40ab85fc09974ea6c3830_Discussion_paper_minimum_number_of_boreholes.pdf#page=2) describes at least three Type holes per gas domain, iterative expert review and potential further sampling. Each Type hole supplies many samples. One example examines a t-based uncertainty curve after random thinning. Additional methods are already contemplated. A pooled statistic alone cannot evaluate transfer to an unseen location.

### 1. What can trigger a further round?

* **Inadequate initial evidence or a spatial gap.** [CoalBed §3.1 and §9](https://majorprojects.planningportal.nsw.gov.au/prweb/PRRestService/mp/01/getContent?AttachRef=SSD-63428218%2120251103T212046.666+GMT#page=20) describes further sampling after reviewing an earlier campaign at Maules Creek. The study separately recommends two additional holes in the northern pit even after finding domain-wide sample sufficiency. The [Department, §308](https://www.ipcn.nsw.gov.au/sites/default/files/2026-11/Assessment%20Report_1.pdf#page=78) supports the additional spatial coverage. Whether these locations can test the most consequential depths is a distinct question.
* **A possible bias near a structure and a change of plan.** In [July 2024, printed p. 29](https://www.planning.nsw.gov.au/sites/default/files/2025-06/ieapm-hunter-valley-operations-202407.pdf#page=40) an NSW panel flagged a roughly 2 km gap near the Hunter Valley Dyke and possible heat effects on an adjacent hole. It suggested another test about 400 m northwest of the dyke. In [February 2026, p. 6](https://www.planning.nsw.gov.au/sites/default/files/2026-08/ieapm-advice-on-hunter-valley-operations-continuation-project.pdf#page=6) the same panel withdrew that recommendation after the pit changed to avoid Domain 1. This is evidence of a changed recommendation. It does not show the proposed hole was drilled.

### 2. Which data are being held out?

Take three equal-sized holes with 40 readings each, using the same two values 1 and 3 in arbitrary units. Both examples have sixty of each and the same pooled mean.

| Number of high readings in holes A, B, C | Hole means | RMSE predicting each unseen hole mean from the other two |
|---|---|---:|
| 20, 20, 20 | 2, 2, 2 | 0 |
| 0, 20, 40 | 1, 2, 3 | 1.225 |

For any sample size, uniform thinning without location labels draws a hypergeometric count of high values from the same population. Every pooled mean, variance and t-based uncertainty curve has the same sampling law. For the second arrangement, leave-one-hole-out errors have magnitudes 1.5, 0 and 1.5. Their root mean square is √1.5. The example isolates a limitation of pooling. Existing geological and expert checks can use information that this curve discards.

In the [Galilee reanalysis](GALILEE.md), test error for a depth and location model increases from 1.442 to 1.754 m³/t on withholding wells instead of intervals with matched fold sizes. A wider filter gives the same direction. These deep gas data illustrate validation design. They cannot specify the number of holes required in a surface mine.

### 3. What could an estimator report?

| Stage | Smallest addition to the supporting record |
|---|---|
| Before testing | Freeze the dated model, gas basis, strata, planned tonnes and expected gas content, methane fraction, emission factors and ranges by test hole. Label extrapolation and planned versus accessible strata. |
| After testing | Report each hole's contribution to signed error, absolute error, interval width and coverage. Preserve excluded observations with reasons. Show separate results for new locations, familiar locations and structural anomalies. |
| Before accepting a model | Compare validation distances with those in the intended extraction volume. Identify whether a changed distribution of gas is material for emission factors, schedule, avoidance or capture. State a prospective rule for extending sampling and show how a different rule would have changed actual drilling and prediction errors. |
| After a mine-plan change | Reweight by the tonnes affected each year. Retain earlier predictions, show whether uncertainty changes a decision and document the action or reason for inaction. |

[The conditional placement calculation](PLACEMENT.md) is one way to examine design sensitivity. It requires assumptions additional to the public evidence. There is no supported universal spacing, percentage reduction, implementation or measured abatement here.
