# One landfill power lead to verify, no confirmed purchase

**Check JED first.** A 5% collection gain at this Florida landfill could clear the revised cost hurdle even at $65 per net MWh, with just $4,877/year to spare. Require evidence of both the incremental energy price and paid volume before spending. **Exclude Trail Ridge from the forward case** pending a replacement electricity contract and resolution of a competing gas project. **Hold Coopersville** pending actual coincident loads. No verified tonnes or commercial commitments.

[Three site screens](shortlist.csv) · [Reproduce](shortlist.py) · [Initial annual comparison](README.md)

## What changes the shortlist

Use $75/MWh energy revenue alone, $35/MWh variable expense and $75,000/year for the full incremental fixed and annualized capital burden. These are illustrative, with no subsidy, carbon payment or renewable certificate. Break-even is **1,875 additional paid MWh/year**, or 430.03 t CH₄ at the [EPA conversion](README.md#calculation). At $65 it rises to 2,500 MWh. Deduct any required premium, incremental transport, downtime or lost gas sales outside that budget.

| Scenario at 5% more collection | Pairs with room | Positive at $75/MWh | Feed to those engines, t CH₄/year |
|---|---:|---:|---:|
| Higher historical annual output, 85% uptime | 33 | 5 | 2,599 |
| Higher historical output in each month, 93% uptime | 43 | 6 | 3,047 |
| Same monthly test, 85% | 32 | 2 | 1,134 |
| Same monthly test, 80% | 27 | 2 | 1,134 |

The two passing sites in the 85% case have enough modeled room to use the full hypothetical increment even at 80% uptime. At **3% additional collection neither covers costs**. The 1,134 t of feed before commercial review equals only 0.007% of the global 16.27 Mt target, even if every tonne displaced an emission. There is no conversion from a rise in fuel consumption to verified emissions reduction here.

## Site decisions

- **JED, Florida, EIA 60701.** The [2025 OUC filing, p. 58](https://www.floridapsc.com/library/FILINGS/2025/03677-2025/03677-2025.pdf#page=58) lists Sims Energy and the JED LFGTE project for 9 MW, March 2017–February 2037. [The earlier filing](https://www.floridapsc.com/pscfiles/library/filings/2024/03281-2024/03281-2024.pdf#page=82) agrees. Our net limit is 8.4 MW. The November inventory lists six operating units. The [landfill operator](https://www.wasteconnections.com/jed-landfill/) already recovers gas. The [OUC site plan, §2.4.2](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2025/Orlando%20Utilities%20Commission.pdf#page=17) identifies the former CBI project as LMS Energy, consistent with EIA-923. It reports first delivery in December 2015, a minimum 9 MW and an option to expand to 25 MW. The [2026 plan, table 2-4](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Orlando%20Utilities%20Commission.pdf#page=13) still lists 9 MW. Check assignment, minimum deliveries, make-up and prepaid energy. Do not treat any of these capacities as a paid marginal sale. The filings do not establish incremental payment terms. A 5% gain gives **2,663 MWh/year, $63.17/MWh break-even and +$31,502/year at $75**. At $65, at least 93.9% of modeled extra output must be both generated and paid, assuming variable expenses scale down with production. If power is generated but curtailed without payment, charge its actual expenses separately. Request the settlement terms for the next MWh excluding any environmental attributes. Require metered intake above repairs and existing commitments.
- **Trail Ridge, Florida, EIA 57123.** A modeled 2,281 MWh gives +$16,238/year at $75 and **−$6,572 at $65**. [JEA's 2026 need study, §3.3.2.2](https://www.floridapsc.com/pscfiles/library/filings/2026/06174-2026/06174-2026.pdf) shows the existing power purchase expiring on 31 December 2026 and includes environmental attributes. Its second phase includes Sarasota, so do not assign that extra capacity to Trail Ridge. [Peoples Gas System, p. 21](https://www.floridapsc.com/pscfiles/library/filings/2025/06939-2025/06939-2025.pdf#page=21) lists a Trail Ridge renewable gas project. That is a competing-use signal, without proof of start-up. Falling net output from 31,357 MWh to 14,773 MWh could reflect a constraint or change of use. A positive forward power margin needs evidence of gas still available and a buyer after expiry.
- **Coopersville, Michigan, EIA 54756.** Counting annual capacity alone at 85% yields **+$8,395/year**. Allocating the same gas over the year and matching competing generation by month reduces room from 478 to 427 t, giving **−$544/year**, or −$23,461 at 80% uptime. This reversal is smaller than plausible price or operating errors. Do not infer profitability or an actual loss.

## Data quality and computation

Start with the [107 reconciled pairs](README.md). Exclude EIA 59392 for missing monthly data. Use the lower net limit from the original generator inventory and the [November 2026 preliminary EIA-860M update](https://www.eia.gov/electricity/data/eia860m/), counting only operating landfill IC units without a planned retirement year. One of the 106 pairs has zero eligible updated capacity. [EIA-923](https://www.eia.gov/electricity/data/eia923/) reports 104 pairs annually in both years. Only two have monthly respondent flags in both years and neither clears this hurdle.

**The public monthly shapes cannot validate a site.** In 2022 the two Florida plants' monthly fractions of annual production match to within 0.000000021 in absolute share in every month, despite very different annual production. In 2025 they match within 0.000000132. Both report annually. EIA [describes estimation for non-sampled monthly plants](https://www.eia.gov/electricity/monthly/pdf/AppendixC.pdf). Treat the calendar calculation as a stress test. Do not assert these are observed meter profiles or infer a cause for a specific monthly value.

For each month, deduct the higher of 2022 or 2025 generation from rated net MWh at assumed uptime. Floor prior generation and available room at zero. Spread all 2022 flared methane and the assumed extra collected gas pro rata by hours. Reserve room for those old flares first. Cap new intake at remaining room or incremental gas, whichever is lower. No transfer between months. Also cap total intake by the annual room after all monthly commitments and old flares, so an overfull month never inflates annual capacity. The annual-only case spreads the higher annual output over all hours. The 5% increment and monthly flare shape are unobserved. Firm power rights, current gas quality and coincident flows still need verification.

After the [four original downloads](README.md#reproduce), run from this directory.

```sh
curl -fsSL https://www.eia.gov/electricity/data/eia860m/xls/november_generator2026.xlsx -o "$work/november_generator2026.xlsx"
python3 shortlist.py "$work" "$work/candidates.csv"
cmp shortlist.csv "$work/candidates.csv"
```
