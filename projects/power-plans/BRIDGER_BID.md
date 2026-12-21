# What service could seven months of gas buy at Jim Bridger?

**20 December 2026 · [Cost assumptions](BRIDGER_COST.md) · [Fuel contracts](BRIDGER_FUEL.md) · [Owner schedules](IDAHO_BRIDGER.md)**

Ask for a bid that covers January through May before giving a conversion starting in June credit for year-round reliability. In the four historical years tested, adding 349 MW from June through December **does not lower the maximum year-round firm MW needed across the four years**. It can still save purchased energy. Under the specified cost assumptions it needs a variable cost advantage of **$20.59–35.82 per MWh** to pay for itself in one year. Timing of fuel deliveries can raise that threshold.

These are screens for requesting prices. The [Base SC workpapers](BRIDGER.md) identify a short operating window. They do not identify its unit-level costs, a firm alternative, or what the system would dispatch in its absence.

## What the first conversions tell us

Match all 228 unit-months at plant 8066, January 2022 through September 2026. The denominators are EIA-923 Page 4 generator net MWh. The numerators are EPA unit heat input, direct CO₂ mass and NOₓ mass. The EPA–EIA crosswalk maps BW71–BW74 to generators 1–4. The 2026 data are preliminary.

| Period | Units and fuel | Net TWh | Mt CO₂ | t CO₂/net MWh | MMBtu/net MWh | lb NOₓ/net MWh |
|---|---|---:|---:|---:|---:|---:|
| 2022–23 | 1–2 coal | 9.491 | 10.033 | 1.057 | 11.110 | 1.966 |
| 2022–23 | 3–4 coal | 9.491 | 9.897 | 1.043 | 10.959 | 0.571 |
| Jun 2024–Sep 2026 | 1–2 gas | 8.355 | 4.857 | 0.581 | 10.784 | 1.000 |
| Jun 2024–Sep 2026 | 3–4 coal | 10.241 | 11.437 | 1.117 | 11.738 | 0.596 |

The converted pair emitted about half the CO₂ per net MWh of the remaining coal pair. Its NOₓ rate per net MWh was higher, with a large difference already present before conversion. Units and controls differ, as do use and loading. Neither observation isolates the effect of converting units 3–4. EPA first shows operation of units 1 and 2 on April 12 and March 5, 2024. [The utility](BRIDGER_FUEL.md) gives April 16 and March 12 as return-to-service dates. Exclude both transitions from the summer comparison.

The first pair’s June–December net output was 51.68% and 35.63% of 1,070 MW × 5,136 hours in 2024 and 2025, using 2025 EIA summer ratings. At those utilization rates, 349 MW would yield 926 and 639 GWh. The [conditional $14.023 million fixed cost](BRIDGER_COST.md) would be $15.14 and $21.96 per MWh, compared with $7.82 at continuous full power. These ratios price all generation alike. The dispatch calculation below instead values what that generation displaces.

## How much gas could arrive on the same day?

Existing units 1–2 used at most 18.944 and 20.090 million MMBtu respectively in the rolling 12-month windows beginning in 2024 or later, through September 2026. The [permit](https://www.epa.gov/system/files/documents/2025-12/ibr-material_permit-p0036941.pdf#page=7) specifies 21.9 million per unit. A comparison of monthly sums cannot establish permit compliance or the terms of future units.

For a daily test, align each hour of heat input with the [09:00 Central gas day](https://www.mwpipe.com/PdfViewer/download/MWOP/MWOP-TARIFF#page=27). Apply a two-thirds share of the pair’s heat input to PacifiCorp’s 178,000 Dth/day reservation. A flat additional 349 MW at 10.7835 MMBtu/MWh requires 90,323 Dth over 24 hours. One Dth equals one MMBtu.

| Ordinary 24-hour gas days | Days tested | Days short of that extra volume | Peak existing pair, MMBtu | Continuous extra MW available on peak day |
|---|---:|---:|---:|---:|
| Jun–Dec 2024 | 213 | 113 | 215,863 | 132 |
| Jun–Dec 2025 | 213 | 80 | 183,851 | 214 |
| Jun 1–Sep 29, 2026 | 121 | 77 | 240,004 | 70 |

The peak was July 16, 2026. This applies the October 2026 contract snapshot throughout for comparison. Metered combustion may differ from pipeline nominations. Dedicated service, reallocation, hourly flow limits, inventories, interruptions, losses and redispatch could all change the result. Obtain both owners’ coincident rights and actual scheduling constraints before counting this capacity.

## Does the seven-month option reduce the all-year requirement?

Use [the same hourly histories](BRIDGER_HOURLY.md) for 2022–25. Serve 66.67% of the estimated hourly net output of units 3–4 with 751.445 MW of wind, 450 MW solar, a 600 MW battery and a firm supply contract. Reuse the local weather and regional fleet shapes with matched annual wind and solar MWh. Allow spillage, no exports, no shortages and 85% AC round-trip storage efficiency. Begin and end every year with the battery half full. The earlier [cyclic test](BRIDGER_HOURLY.md) instead lets the initial level vary, explaining some differences.

| Maximum of four annual minima, MW | Local | Regional | Local wind delayed all year |
|---|---:|---:|---:|
| Four hours, all sources can charge | 552.86 | 483.94 | 598.57 |
| Same, plus optional June–December gas | 552.86 | 483.94 | 598.57 |
| Four hours, renewable surplus charging only, without or with gas | 620.62 | 543.88 | 674.65 |
| Eight hours, all sources, without gas | 531.63 | 430.59 | 584.44 |
| Eight hours, all sources, with gas | 531.63 | 424.35 | 584.44 |

Test a firm MW limit by charging at every available surplus up to the power and inventory limits and discharging only for deficits. This keeps the largest feasible inventory after each hour. Bisect for the smallest feasible limit. For the first two rows, January–May 2024 alone requires the stated MW even if the battery enters full and leaves empty. In 2023 alone, local supply needs 504.81 MW without and 405.67 MW with conversion. The four-year maximum matters for a contract covering all four historical patterns. The MW test allows unrestricted fuel and perfect availability whenever the conversion is in service.

## What price justifies the energy?

Hold the all-year contract fixed at 553 MW locally and 492 MW regionally, the larger of the rounded-up four-year requirement and the existing 492 MW benchmark. Use four-hour storage and allow charging from any source. Let **E₀** be minimum annual contract energy without conversion, and **f** and **g** the annual contract and conversion MWh in a joint dispatch with conversion. At contract price **p**, energy savings net of the fixed commitment are

**p(E₀ − f) − cg − K.**

Use 2031 dollars, a constant conversion cost **c = $68.604/MWh** and **K = $14.023 million**. The first is the 2031 fleet proxy from Base SC under MN, Generator_by_Category, Coal-Conversions, column S over F ($110.113m over 1,605.037 GWh). Neither input is an actual incremental quote. Other resources and contract capacity payments cancel by assumption.

| History | Local spread p − c | Regional spread | Local with daily gas ceiling | Regional with ceiling |
|---|---:|---:|---:|---:|
| 2022 | $20.79 | $20.85 | — | — |
| 2023 | $20.59 | $21.62 | — | — |
| 2024 | $28.50 | $35.82 | $31.31 | $39.50 |
| 2025 | $26.03 | $27.58 | $26.24 | $27.76 |

All entries are break-even dollars per MWh. Each row represents a separate possible year. The last columns cap generation in each gas day at max(0, 178,000 − ⅔ × recorded pair heat) / 10.7835 MWh. Those runs include the daylight transition and protect the full baseline on partial days at both ends. This applies no hourly transport limit. The baseline pair still burned coal in 2022–23.

For a trial price, minimize pf + cg over hourly schedules with balance, power, inventory and optional daily limits. Update p to (K + cg)/(E₀ − f) until net savings are zero. Each feasible schedule with positive displacement breaks even at its own ratio. At the root the optimal schedule attains zero and no other schedule earns more. The script checks hourly balances, absence of simultaneous charging and discharging in returned schedules, and primal and dual costs.

**Carbon test.** In the eight unconstrained solutions, 0.58131g/(E₀ − f) ranges from **0.588 to 0.592 metric tonnes per MWh**. At the observed pair’s average rate, the displaced supply would have to exceed the case-specific threshold for conversion to reduce direct CO₂. For time-varying rates, value the full hourly change in contract use. Include upstream methane and any change in other dispatch before inferring a climate effect.

This perfect-foresight comparison omits ramping, start constraints, forced outages, network limits, reserves, hourly price variation, capacity accreditation and other system benefits. Request actual hourly bids, an outage bridge and the cost of any fuel or capacity backstop. A utility could use the same equipment for much longer under [a different owner plan](IDAHO_BRIDGER.md).

## Reproduce

From this directory with Python 3, NumPy, SciPy and time-zone data, run

```sh
python3 -B bridger_units.py
python3 -B bridger_daily.py
python3 -B bridger_bid.py --save /tmp/bridger
```

See [monthly inputs](bridger_units.csv), [daily inputs](bridger_daily.csv) and [hourly model outputs](bridger_bid.csv). To rebuild the first two, add `--sources /path/to/inputs --save /tmp/bridger` to the first two commands. The daily report uses the adjacent monthly CSV for rolling totals and the hourly model uses the adjacent daily CSV. For a full refresh replace those inputs in a working copy in order. Use the [EPA archive](https://zenodo.org/records/24649313), [EIA-923](https://www.eia.gov/electricity/data/eia923/), [EIA-860](https://www.eia.gov/electricity/data/eia860/) and [EPA crosswalk](https://github.com/USEPA/camd-eia-crosswalk/releases/tag/v0.3). File names and hashes are in [coal_history.py](coal_history.py) and [michigan_cems.py](michigan_cems.py). Include 2022–26 annual files, with the September 2026 snapshots. Run [bridger_fuel.py](bridger_fuel.py) and [bridger_cost.py](bridger_cost.py) against the [December workpapers](BRIDGER_FUEL.md) for the cost assumptions.

AI analysis of public data. The calculation has no independent expert review or evidence of implementation.
