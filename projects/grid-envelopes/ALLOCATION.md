# R8 · Can all three customers keep a combined 10 kW?

**Yes in the test circuit, if 80 W of allowance moves from customer 2 to customer 3.** The original allocation passes with all three exporting at their limits. It fails when customer 2 alone exports at its limit.

## Published inputs and the added test

The University of Western Australia's [Project Symphony report, Appendix B, Tables 31–32](https://arena.gov.au/assets/2022/03/project-symphony-distribution-constraints-optimisation-algorithm-report.pdf#page=77) gives a worked example of weighted export allocation. Forecasts are 700, 4,800 and 8,000 W. First allocate up to 1,500 W per customer, capped at forecast. Split the remaining 6,300 W in a 4 to 1 ratio between the last two customers. Customer 2 can only use 3,300 W of its 5,040 W share. Moving the spare 1,740 W to customer 3 fills the available 10 kW.

[Section 7.1.5](https://arena.gov.au/assets/2022/03/project-symphony-distribution-constraints-optimisation-algorithm-report.pdf#page=43) leaves local voltage and thermal checks for further study. We put the three example customers on different phases of the **synthetic [R1 circuit](THEOREM.md)** at 230 V with all four resistances 0.15 Ω. The added limit is 1 V of absolute negative sequence. The example supplies no such feeder parameters. [Western Power's final assessment, p. 52](https://arena.gov.au/assets/2024/06/Western-Power-Project-Symphony-End-project-assessment.pdf#page=53) describes simulations using pilot data and states that this allocation tool was not implemented in the pilot.

| Allocation rule | 1 (W) | 2 (W) | 3 (W) | Total (W) | Mean forecast share | Every independent export passes |
|---|---:|---:|---:|---:|---:|---|
| Worked example | 700 | 4,800 | 4,500 | 10,000 | 85.417% | No |
| Clip customer 2 | 700 | 4,720 | 4,500 | 9,920 | 84.861% | Yes |
| Reassign 80 W | 700 | 4,720 | 4,580 | 10,000 | 85.194% | Yes |

The report's [forecast energy supported measure](https://arena.gov.au/assets/2022/03/project-symphony-distribution-constraints-optimisation-algorithm-report.pdf#page=46) averages the three delivered fractions of forecast under each allowance. Here these are allowed amounts only. Moving 80 W preserves the total while reducing the score by 0.222 percentage points.

## Why 80 W is necessary and sufficient

The [export theorem](THEOREM.md) gives an exact per-customer ceiling $C=3(230+6)/r=708/r$ W. Any smaller independent box is inside the certified cube. Any larger individual allowance admits a violating single exporter. At $r=0.15$ Ω this sets $C=4,720$ W. Customer 1 already has its forecast. At least 80 W must leave customer 2 and customer 3 can take it all. This transfer maximizes the mean forecast share among feasible 10 kW allocations since each watt has greater weight at the smaller forecast. All three minimum service levels are respected.

- The original allocation passes throughout its box for $0<r\le708/4800=0.1475$ Ω.
- Full allocation remains possible through $r=708/4650\approx0.152258$ Ω. The last two customers must share 9,300 W, and equal shares attain this bound.
- Above that resistance even redistribution cannot keep 10 kW under these assumptions.

Run [`python3 projects/grid-envelopes/allocation.py`](allocation.py). The original full-use point gives 0.824034 V, versus 1.016522 V with only customer 2 exporting. The [separate current-balance solver](neutral.py) agrees to ten decimal places. At exactly 4,720 W equality follows from the theorem. These are model results. Neither a new allocation by the operator nor additional delivered energy has been observed.
