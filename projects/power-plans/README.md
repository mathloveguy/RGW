# Which electricity alternatives merit a closer look?

A public power plan can reveal which comparison is missing before a utility commits money. Start by comparing alternatives on the same accounting basis. One resource label can be misleading.

**P1 · A decision test using PacifiCorp's November 30, 2026 draft.** [Volume I, Table 9.1, printed page 182](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=200) evaluates these portfolios under common operating assumptions. Dollar values are present values in millions. Retain the utility's printed unit for CO₂.

| Selected design | 2027–46 CO₂ in thousand tons | System cost including risk and end effects | Cost of energy not served |
|---|---:|---:|---:|
| Base MN, preferred | 484,480 | 42,483 | 2.4 |
| No New Gas | 491,081 | 42,827 | 3.1 |
| Base SC | 341,241 | 44,581 | 3.4 |
| Base HH | 334,750 | 45,469 | 14.5 |

Under these assumptions No New Gas is worse than MN on all three displayed metrics. Its modeled CO₂ is 1.36% higher. The resource mixes change in several ways, so this cannot isolate the effect of one gas plant. SC delivers (484,480 − 341,241) / (484,480 − 334,750) = **95.7%** of HH's modeled reduction relative to MN. SC costs $888 million less than HH, yet $2,098 million more than MN. The last column is just one reliability indicator. The ratios here use the displayed totals. [Page 187](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=205) gives other percentages, potentially reflecting different weighting. That remains unresolved.

## Which lower-emission options also keep unserved-energy cost close to MN?

Of the 11 rows with emissions ranks in Table 9.1, five have lower total CO₂ than MN. None matches MN's modeled cost of energy not served (ENS). Subtract MN's $0.10 million from each entry in the column showing the change from the lowest ENS cost. In ascending order the premiums are **SC $0.96 million**, Hunter Retire $4.63 million, Bridger Retire $6.80 million, Bridger gas conversion $9.87 million and HH $12.04 million.

For any permitted ENS increase of at least $0.97 million and less than $4.62 million, **only SC qualifies** among these lower-emission rows, allowing $0.01 million for rounding the two differences. We chose this range for screening. PacifiCorp gives no such threshold in the table. ENS cost alone cannot establish reliability. Hunter Retire lacks a comparable adjusted system cost.

[The list on p. 181](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=199) omits SC. We retain it because [Table 9.13](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=235) includes it and Table 9.1 ranks it. We use the numeric ENS columns. [Page 185](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=203) describes MN as most reliable, while Table 9.1 ranks No Future Tech first on ENS cost. No WA Sale is explicitly ineligible. Recheck this comparison when missing cases are published.

## Does the weighting change the comparison?

**SC retains over 92% of HH's reduction under a second reading.** [Figure 9.5 and note 8](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=205) define the cost per ton using present-value emissions. Divide the **unadjusted** cost change in Table 9.1 (ST Value) by that price. Allow half a displayed unit of rounding in each. This puts the ratio of SC's to HH's implied weighted reductions between 92.89% and 98.28%. The conclusion depends on common units, the stated cost formula and the rounding assumption. It does not require an assumed discount rate.

| Against MN | CO₂ decrease from totals | Text | ST change ($m) | $/ton | Implied decrease (million weighted tons) |
|---|---:|---:|---:|---:|---:|
| HH | 30.91% | ~27% | 3,226 | 43 | 74.15–75.92 |
| SC | 29.57% | ~26% | 2,222 | 31 | 70.52–72.87 |
| Bridger gas conversion | 6.46% | 5% | 1,345 | 92 | 14.54–14.70 |

**Changing the denominator alone fails.** Treat the prose as rounded to the nearest percentage point. SC's raw reduction of 143.239 million tons would require a baseline at most 143.240 / 0.255 ≈ 561.73 million tons. Bridger's 31.307 million would require at least 31.306 / 0.055 = 569.20 million. The allowances include rounding both table totals. Looser approximations could change this test.

**Discounting can fit all three.** Run `python3 projects/power-plans/denominator.py` from the repository root. The [exact arithmetic](denominator.py) also constructs synthetic annual emissions that sum to the published totals and reproduce the rounded text. For this example only, MN has 277 million weighted tons, annual levels are constant within each decade and year-end weights use [the plan's 6.33% cost rate](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=184). Many profiles could fit. This establishes arithmetic compatibility only.

## What would resolve it?

The Volume I copy checked had SHA-256 `7cfda9da499144ed585949ff5a65459b3cad536d00e8676333077f4b444cfe20`. On 14 December 2026 KST the [release page](https://www.pacificorp.com/energy/integrated-resource-plan.html) still listed the November draft. [Volume I](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=237) and [Volume III, Appendix I](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_III_Draft.pdf#page=127) defer All Coal Retire. [Its definition allows gas conversion](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=195). When available, compare its CO₂, adjusted cost and ENS cost with MN and SC from that same release.

For the November percentages, look for [annual ST model CO₂](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=188) for MN, HH, SC and Bridger gas conversion, all dispatched under MN. I found no matching set in the draft volumes or [support index](https://www.pacificorp.com/energy/integrated-resource-plan/support.html). Nor do the decks of the [14 October](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/PacifiCorp_2027_IRP_PIM_10.pdf) and [18 November 2026](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/PacifiCorp_2027_IRP_PIM_11.pdf) public input meetings contain one, as checked on 14 December 2026 KST. The November deck's portfolio comparisons give annual cost changes by line item, including emissions cost, for the No Sale case only. The next meetings are tentatively set for 6–7 January and 17–18 February 2027. [Figure 9.23](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=230) compares preferred portfolios across vintages in CO₂e with a market purchase factor. It cannot supply those four series. Check 2027–46 sums, mass units, purchases and sales, then apply the disclosed annual weights and base date to both numerator and denominator. [Appendix M](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_III_Draft.pdf#page=343) points to filing workpapers. Revisit when those or a new case appear.

The [discussion of major spending on coal units](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=259) explains why a later comparison could matter. We have no evidence that a particular investment, retirement or operating decision changed.

[Back to RGW projects](../GLOBAL.md)
