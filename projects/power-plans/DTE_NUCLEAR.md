# Fermi 2 and the 2027 equipment decision

**DTE U-22168 · 20 December 2026 · [Annual check](dte_nuclear.csv) · [Capture](DTE_CAPTURE.md) · [Reproduction](DTE_BLUE_WATER.md#reproduction)**

Before placing long-lead orders in 2027, identify the cost of holding the 2036 option and the next cancellation date. Request separate cases for a plant that continues at existing power and a plant whose operation ends at its current license date. The second case has by far the larger effect on the annual clean energy balance. Keep the coal exit, reliability and delivered load fixed. Ask for the incremental cost, CO₂ and delivery dates of replacement energy under each option.

## What is already in the plan?

* [Manning p. 183](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=183) assumes continued operation throughout. [Pratt pp. 337–340](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=337) identifies Fermi 2 as DTE's sole nuclear station, reports a 24-month refueling cycle since 2022, and discusses a potential second renewal. The [NRC license](https://www.nrc.gov/facilities-safety/facility-finder/reactors/ferm2) expires on March 20, 2045. The testimony says DTE had yet to seek that renewal. No inference about eventual approval or an actual shutdown follows.
* [Pratt pp. 348–353](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=348) anticipates a 177 MW extended power uprate, long-lead orders in **2027**, engineering through 2029, license amendment review, work in the 2034 and 2036 outages, and spring 2036 completion. The uprate licensing decision and a subsequent operating license renewal are distinct. DTE seeks no uprate-specific cost approval here. Ask how much of the 2027 spend would remain usable under a delay.
* [Table 11 p. 270](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=270) selects 177 MW in 2036, with additions modeled January 1. [Pratt pp. 355–356](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=355) describes the absence of other new nuclear in the proposed plan. Line 19 in [A-2.5](https://openmpsc.com/files/86/a00cs00002JuLXIAA3.pdf#page=128) is treated here as Fermi generation. Ask DTE to confirm its composition.
* DTE already doubled uprate costs in sensitivities. Selection moved to [2040 in REF26](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=229), [2042 in MIRPP1](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=238) and [2040 in MIRPP2](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=248). These reoptimizations change costs and timing together. No matched license-limited case was identified.
* [Revised A-3 pp. 26–27](https://openmpsc.com/files/bb/a00cs00002UqezzAAB.pdf#page=26) shows $7,118.62/kW × 177,000 kW, about $1.260bn. Request a common dollar year and scope with Pratt’s roughly $1bn estimate. [Revised Busse pp. 11–14](https://openmpsc.com/files/bb/a00cs00002UqezzAAB.pdf#page=11) assumes a production credit on incremental nuclear output. Ask for the modeled annual credits in each timing case and the case without them.

## What would need replacing?

Use the same [fixed-entry test](DTE_CAPTURE.md) as for capture. Let M equal clean MWh less target times weather-normalized sales. If nuclear line 19 is N, the minimum nuclear energy or substitute needed is max(0, N − M). For a separate joint stress, reduce line 20 to continuous output of the 138 MW cogenerator, counting all of it as qualifying. Calculate the shortfall once after both changes because both draw on the same margin.

| Year | Plan nuclear TWh | Margin TWh | Nuclear or substitute needed, TWh | Gap at current license end, TWh | Same license case with only cogen on line 20, TWh |
|---|---:|---:|---:|---:|---:|
| 2040 | 9.214 | 3.637 | 5.577 | 0 | 9.286 |
| 2043 | 10.576 | 4.216 | 6.360 | 0 | 8.691 |
| 2044 | 9.180 | 2.185 | 6.995 | 0 | 10.769 |
| 2045 | 10.576 | 2.928 | 7.648 | **5.005** | 17.848 |
| 2046 | 9.105 | 1.544 | 7.561 | **7.561** | 20.648 |

**License case.** Allow continuous 1,394 MW (1,217 MW 2025 nameplate plus 177 MW) for all 79 days through March 20, 2045. Even that generous allowance gives only 2.643 TWh. Assume zero thereafter with no replacement. The table reports conditional annual planning gaps. Banking, alternate eligibility, transfers, new resources, redispatch and regulatory flexibility could change the answer. Annual MWh cannot establish hourly reliability or actual emissions.

**Uprate alone.** With continued operation, subtract at most 177 MW times all hours of the year from the nuclear row beginning in 2036, leaving all else fixed. The margin absorbs that full subtraction every year except 2046, when the maximum modeled gap is 6,472 MWh. That would require losing over 99.58% of a full 177 MW year. This narrow result does not value dependable capacity, replacement fuel, cost or any impact on the base plant's operation.

## Check the timing with monthly data

[Manning pp. 212–213](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=212) describes monthly output targets and forced-outage modeling. Average line 19 over odd years 2031, 2033 and 2035 is 9,025,640 MWh. For odd years 2037–45 it is 10,576,110. The increase, **1,550,470 MWh**, is 50 MWh short of 177 × 8,760. Using all odd years from 2027 before the change gives 99.57% of that continuous increment. Between leap years 2032 and 2036 the difference represents 8,003 full-power hours. These differences mix changes at the original plant with the uprate. Ask for separate monthly series incorporating spring commissioning, shared outages and existing equipment performance.

As a scale check, actual [EIA nuclear net output](dte_history.csv) in 2014–25 ranged from 6.071 to 9.948 TWh. Four of twelve years fell below the 2046 threshold of 7.561 TWh. Operations, refueling schedules and capacity differ across years. This is a historical stress comparison without a probability estimate. Data through September 2026 are partial. Form 1 and EIA annual totals agree within 3 MWh in 2021–25.
