# What did three emergency coal orders contribute on January 24?

[All 11 units kept open by federal order, hour by hour](FEDERAL_ORDERS.md)

**Midcontinent Independent System Operator (MISO) · December 20, 2026.** Request the hourly net injections and a rerun without the three ordered resources, both together and individually. Two public arguments about Winter Storm Fern rely on numbers with different meanings. One reports power produced. The other compares mixed daily quantities with an operating margin. Neither measures how much load would have been lost.

## What actually ran

[FERC, NERC and the Regional Entities, printed p. 25, note 67](https://www.ferc.gov/sites/default/files/2026-09/26_Winter%20Assessment_0910_0.pdf#page=28) say MISO did not measure the orders' direct impact. The review cites a **1,190 MW peak on February 8** for the group and refers to three units. The [underlying orders](https://www.energy.gov/ceser/2025-doe-202c-orders) cover six physical coal units at three sites. Four generated during January 24.

| Unit | January 24 gross hourly range, MW | January–September 2026 net MWh | Same nine months, direct metric t CO₂ |
|---|---:|---:|---:|
| Campbell 1 | 218–226 | 987,419 | 1,059,155 |
| Campbell 2 | 0 | −8,019 | 0 |
| Campbell 3 | 430–626 | 2,753,071 | 3,006,486 |
| Schahfer 17 | 372–373 | 310,812 | 349,410 |
| Schahfer 18 | 0 | −14,134 | 0 |
| Culley 2 | 52 | 71,710 | 96,258 |
| Six combined | **1,078–1,274** | **4,100,859** | **4,511,308** |

January 24 combined output averaged 1,207 gross MW and emitted 28,237 metric tons of direct CO₂. Over the January 20–February 10 review period, hourly **gross** generation peaked at 1,305 MW in the hour beginning February 6 at 08:00 EST. The February 8 maximum was 1,301 MW. Net injections are unavailable in the plant records at this resolution. Scaling operating units by each month's EIA net divided by EPA gross and spreading idle units' negative net amounts evenly gives estimated peaks of 1,177 MW on February 6 and 1,174 MW on February 8. The adjustment explains much of the size difference, but the peak date remains unresolved. Check the review's resource IDs, metering point, time intervals, averaging and source data before comparing numbers.

## Two dispatch intervals to replay

[MISO's detailed declaration times, slide 11](https://cdn.misoenergy.org/20260217%20RSC%20Item%2005%20Winter%20Storm%20Fern%20Report741721.pdf#page=11) show North and Central Max Generation Step 2c from **06:01–12:00** and **17:00–21:00** EST on January 24. Count the entire first hour to avoid inferring minute-level output. These are two selected intervals within a longer series of warnings, events and a system-wide cold alert.

| Hours beginning, EST | Campbell gross MWh | All six gross MWh | Largest combined hourly MW | Four-hour battery rating to reproduce that combined block, MW |
|---|---:|---:|---:|---:|
| 06–11 | 4,340 | 6,887 | 1,274 | 1,721.75 |
| 17–20 | 3,103 | 4,802 | 1,241 | 1,241 |

The last column is the larger of the peak and energy divided by four, assuming a full battery at the start of **each** block, four usable AC hours and no within-block recharge. Without any recharge between blocks the energy alone would require 2,922.25 MW at four hours. These are gross output replication exercises. **Do not use them to size a procurement.** They ignore net station use, the rest of the fleet, transmission, other hours, reserves, failure risk and the source of charging energy. An actual replacement may need to cover only part of that energy or sustain service for much longer.

[Grid Strategies, Table 4 and note 25](https://www.niskanencenter.org/wp-content/uploads/2026/03/Niskanen-Grid-Strategies-Fern-Report.pdf#page=7) adds 650, 285 and 30 MW, then compares 965 MW with spare supply throughout the event. Its inputs mix daily figures, including an average. [MISO's slide 5](https://cdn.misoenergy.org/20260217%20RSC%20Item%2005%20Winter%20Storm%20Fern%20Report741721.pdf#page=5) shows the real-time online margin with a 2,500 MW south-to-north transfer dropping below 965 MW near 04:15 and 11:45 EST. At both points the blue line is below one fifth of the distance between zero and 5,000 MW. The dotted decision-time margins use different information. A low online margin can coexist with offline capacity and emergency options.

[The independent market monitor, slide 62](https://cdn.misoenergy.org/20260324%20Markets%20Committee%20of%20the%20BOD%20Item%2009%20IMM%20Quarterly%20Report746764.pdf#page=62) evaluated the **pricing** of 5,000 MW of emergency supply at 08:00. Alternative ramp-limited supply falls below the target at five and ten minutes and clears it at 30 and 60 minutes. That exercise gives a reason to model advance notice. It does not test retirement. [Slide 64](https://cdn.misoenergy.org/20260324%20Markets%20Committee%20of%20the%20BOD%20Item%2009%20IMM%20Quarterly%20Report746764.pdf#page=64) also reports 67% availability of 7.7 GW of cleared Midwest winter load-modifying resources. Require demonstrated delivery before assuming enrolled demand response can fill the gap.

## Why seller transactions cannot replace metering

[FERC's explanation, paragraph 97](https://www.ferc.gov/sites/default/files/2026-03/RM23-9-000.pdf#page=59) calls for signed real-time adjustments to day-ahead sales. In public Electric Quarterly Reports (EQR), the four selected seller locations have hourly trades dated the previous day and five-minute trades dated the day of delivery. Summing the two types of ENERGY rows gives the following test.

| Seller location | January EQR MWh | January EIA net MWh | February EQR MWh | February EIA net MWh |
|---|---:|---:|---:|---:|
| CONS.CAMPBELL1 | 155,951 | 155,951 | 127,545 | 127,545 |
| CONS.CAMPBELL3 | 315,487 | 431,520 | 196,907 | 267,158 |
| NIPS.SCHAHP17 | 169,714 | 172,064 | 149,300 | 150,816 |
| SIGE.10CULGN2 | 9,714 | 9,338 | 14,606 | 14,160 |

Campbell 1 agrees within 0.2 MWh both months. Campbell 3 has a 116,033 MWh January gap. [Consumers' corporate report](https://www.sec.gov/Archives/edgar/data/811156/000081115626000032/cms-20260930.htm) gives other owners 4.80% and 1.89% of Unit 3. Even assigning 93.31% of January net generation to Consumers gives about 402,651 MWh, well above these seller rows. Request the actual allocation and the bridge from meters to settlement. The EIA-860 wholesale reporting field matches Schahfer 17, is blank for Campbell and omits “10” from Culley's label. Treat the latter matches as provisional. Indiana's EIA month uses facility reporting while EQR has an Eastern time label.

In the six morning hours combined, Campbell 1 and 3 have $1,301,358.05 of hourly charges and −$2,290,253.40 of five-minute adjustments, or **−$988,895.35** across the two seller locations. Over the whole day they sum to **+$2,122,386.96**. Other accounts, owners, hedges, non-energy products, costs and recovery are outside these rows. Neither number is a plant profit or loss. Do not interpret the quantity gap as an outage, a reporting error or an avoided emission.

## What would settle the question?

Replay commitment before scheduling, a short-notice outage, and an orderly retirement separately. Hold weather, non-target outages, gas and import constraints, the January 24 market disruption, reserve rules and emergency tools constant. Start early enough to model startup, fuel, response limits, recharge and rebound. Report reserve violations, location and magnitude of unserved energy, redispatch, imports, replacement emissions, costs and who pays. Include the actual schedule as the control and quantify interactions by comparing individual and joint removals.

Run `python3 miso_orders.py` on [528 winter hours](miso_order_hours.csv) and [54 unit-months](miso_order_months.csv). The six hourly unit columns are gross MWh in the EST hour beginning at the timestamp. To regenerate, use `--sources /path/to/data --save /path/to/output` with the two 2026 archives in the [Campbell methods](CAMPBELL.md). Shift the [Jasper and Warrick counties](https://faqs.in.gov/hc/en-us/articles/115005225448-Indiana-Time-Zone-Information) records forward one hour from CST only for the synchronized winter series. See [unit ratings](miso_ratings.csv) and [NIPSCO](NIPSCO.md).

Run `python3 miso_energy.py` on the [monthly totals and January 24 breakdown](miso_energy.csv). Do not add the day's detail to the month. Use `--download --save /path/to/output` to regenerate via [public FERC data](MICHIGAN_SALES.md) with curl and PyArrow. The code checks the 2026Q1 object tag and includes all distinct transaction IDs at each selected account. The two months and one day use overlapping records. These are AI calculations using public data.
