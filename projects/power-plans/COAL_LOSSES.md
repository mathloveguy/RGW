# Which utilities burned coal when their own power was cheaper?

23 December 2026. AI check of public filings, without independent review. Nothing has been sent to any utility or regulator.

**Southern Company, Duke Energy in the Carolinas and TVA did, for most of 2023 and 2024.** In the months when coal lost money, its fuel cost $1.76 billion more than the same power was worth at the hourly marginal cost these utilities report to the federal government. Allowing for the higher price of running more gas plants instead leaves about $1.4 billion.

**This is a cost gap, not proof of waste.** Some of the coal was probably under contract, and some units may have been needed for reliability. Coal also saved these utilities far more in 2022, when gas was expensive. The filings we could read do not show how much of the gap was avoidable. That is the question to ask.

## The gap, 2023 and 2024 together

| Utility | Coal power in losing months | Coal fuel cost above marginal cost | After allowing for costlier gas | Spring and autumn part of the gap |
|---|---:|---:|---:|---:|
| Southern Company | 41 TWh | **$768 million** | $602 million | $357 million |
| Duke Energy (Carolinas and Progress) | 29 TWh | **$606 million** | $487 million | $269 million |
| Tennessee Valley Authority (TVA) | 26 TWh | **$388 million** | $296 million | $183 million |

LG&E and KU in Kentucky show the normal gap for a coal-heavy system: about $4 per MWh in losing months. Southern's was $19, Duke's $21 and TVA's $15. Santee Cooper and Seminole, which also burn coal, lost little.

A second yardstick gives a similar answer. Valued at the fuel cost of Georgia Power's and Duke Energy Carolinas' own combined-cycle gas plants, the gap is about $900 million at Southern and $450 million at Duke. Those plants often had little room to run more, so the hourly figure is the better guide.

The gap follows gas prices. In 2022 coal at the same three groups cost about $3.8 billion less than marginal cost. By 2025 the losses had fallen to $113 million at Southern, $97 million at Duke and $20 million at TVA.

## Two plants to ask about first

**Bowen (Georgia Power) cost $50–54 per MWh in fuel, while Southern's marginal cost averaged $31–33 over the same hours.** It lost money in 23 of 24 months, $432 million in all.

- Georgia Power's own federal filing gives the same fuel cost: $54.5 and $51.0. Its combined-cycle gas plants cost $29 and $27.
- Old contracts do not obviously explain it. In the fuel receipts, 91% of Bowen's 2023 contract coal and 86% of its 2024 contract coal came under contracts that first delivered that same year, at $5.03 and $5.17 per MMBtu. They could be renewals, or yearly entries for longer deals.
- In spring and autumn, two or more of its four units were on together in 76% of hours.

**Roxboro (Duke Energy Progress) cost $48 per MWh against a marginal cost of $25–26.** It lost money in 23 of 24 months, $239 million in all. It burns no gas, so the comparison is clean. Contracts explain more here: 42% of its 2024 contract coal came under agreements that began in 2022, at $5.07.

## What is already known

Georgia regulators have looked at this. In the 2026 fuel case, about [$152 million of potentially uneconomic coal dispatch](https://dailyenergyinsider.com/hearing-summaries/52188-georgia-power-seeks-monthly-fuel-rate-decrease-as-commissioners-press-on-data-center-cost-allocation-hedging-losses/) over three years was identified. In May the commission [rejected a motion](https://www.gpb.org/news/2026/05/29/georgia-psc-backs-disputed-georgia-power-fuel-deal-amid-data-center-cost-concerns) to withhold a tenth of it. Our Bowen figure is larger. We could not open the testimony to compare methods, and news and advocacy sources disagree on who produced the $152 million.

We found no similar public estimate for Duke or TVA in 2023–2024. Our search was short, and the North Carolina docket site is blocked here.

## What to ask

At the next fuel cases in Georgia and North Carolina, and of TVA's board:

1. What coal price did you use when deciding to run each unit, and what did you actually pay?
2. How many tons were you obliged to take or pay for in 2023 and 2024? What would it have cost to defer or resell them?
3. Which units had to run for reliability, in which hours?
4. Will you idle coal units in spring and autumn when forward gas prices are below coal's break-even?

The issue has not gone away. In January–August 2026 Bowen paid about $3.56 per MMBtu for coal. At its 2024 efficiency, that breaks even at a marginal cost of about $35 per MWh. Roxboro paid about $4.13, which breaks even at about $44.

## Emissions

The coal burned in losing months of 2023–2024 emitted about 96 million tonnes of CO₂. If gas plants had made all of that power, emissions would have been roughly 58 million tonnes lower at the stack. That is an upper bound. It ignores methane leaks from the gas supply, and not all of the coal could have been replaced.

## How it was calculated

For each plant and month, we compared the coal's fuel cost with its output times the utility's hourly marginal cost.

- **Marginal cost:** "system lambda" from FERC Form 714, the utility's own cost of supplying one more MWh.
- **Coal cost:** fuel burned (EIA-923) times the average delivered price over six months. Where the company's FERC Form 1 gave a lower cost for the year, we used that.
- **Gas burned in coal boilers is excluded**, along with its share of output. At Duke's Belews Creek it was about two-thirds of the fuel. Counting it would raise Duke's gap.
- **Costlier gas:** if coal had stopped, gas plants would have run harder. We used each month's own pattern of marginal cost against gas output to price that. About 10% of the replaced power was beyond the most gas the area ran that month, and was priced at the level only 1% of hours exceeded.

**What could make the gap too large:** contract penalties, start-up costs, reliability needs, fixed rail charges, and Duke's marginal cost being set by coal it had already discounted. **What could make it too small:** only fuel is counted, not maintenance, allowances or ash handling.

**TVA is the least certain.** At Cumberland, its largest losing plant, price records cover only 33–39% of the coal burned, and TVA files no Form 1. Alabama's Gaston plant is also uncertain because about half of its fuel is gas.

A plant-by-plant [table](coal_losses.csv) covers 2021–2025. To rebuild it, run [`coal_losses.py`](coal_losses.py).

```bash
python coal_losses.py CACHE_DIR coal_losses.csv
```
