# Which Indian states are buying more coal power than their own plans need?

Written 2 January 2027 from public pages, then corrected after a [second AI check](CHECK.md). No expert review. See also [states.csv](states.csv), [sources.csv](sources.csv), [TWO_CASES.md](TWO_CASES.md) and, for the national plan, [NATIONAL_TARGET.md](NATIONAL_TARGET.md) and [UNSTARTED.md](UNSTARTED.md).

**Gujarat has the largest gap we found.** Its utility plans to buy 4,000 MW of coal power. The newest central study, dated June 2026, finds 847 MW of additional need by 2035-36 and does not list the purchase as planned. The difference is 3,153 MW. In October 2026 the state said the tender was coming soon. We could not confirm that it is live, and we found no regulator case.

**Madhya Pradesh has no gap. Its need is approved, but the supply dates are not fully settled.** On 31 December 2026 the regulator approved 2,800 MW in principle: 900 MW that the February 2026 study lists as planned, plus the 1,900 MW it finds additional. The bid documents ask for 800 MW from 2033, earlier than the study needs it, and the order says supply dates must match expected demand. Those documents and the contract terms are still pending, with a hearing listed for **19 January 2027**.

**So we found no case where a purchase is clearly above published need and that need is still open before a regulator.** Uttar Pradesh is still buying, within its April 2026 study. Rajasthan's regulator refused a purchase above need.

## How to read the comparison

India's Central Electricity Authority (CEA) publishes a resource-adequacy report for each state. It splits new coal in two:

- **Planned**: plants the state utility told CEA about, sometimes including its own open tenders. This is an input.
- **Additional**: what the model then adds. This is the result.

Gap = tendered MW that is not in the planned list, minus additional MW to the end of the report. A tender listed as planned shows no gap by construction. That does not prove need.

Tags: (s) stated by a source, (d) derived, (a) assumed, (x) search excerpt only. CEA figures are (s), read in the reports. Gaps are (d). Tender MW are mostly gross; plants deliver about 5% to 6.5% less (d).

## The states

| State | Coal since 2024, MW | CEA report | Additional coal, MW | Gap, MW | Status |
|---|---|---|---:|---:|---|
| **Gujarat** | 4,000 planned tender (s) | June 2026 | 847 | **+3,153** | Announced as coming soon; no case found |
| Haryana | 1,600 state units, announced (x) | Dec 2025 | 0 | +1,600 | No petition found |
| Rajasthan | 3,200 (s) | June 2025 | 1,905 | +1,295 | **Refused** Nov 2025; withdrawn June 2026 |
| Telangana | 800 or more, state venture (s) | Jan 2026 | 0 | +800 | No open case found |
| Assam | 3,200, Adani, 6.30 (x) | July 2025 | 2,829 | +371 | Cleared |
| **Madhya Pradesh** | 4,000 signed, about 5.83 (x); 2,800 approved (s) | Feb 2026 | 1,900 | 0 | Need approved; bid terms pending, hearing 19 January |
| Maharashtra | 3,200, Adani, 5.30 to 5.39 (x) | April 2026 | 2,200 | none; both are planned | Signed |
| Bihar | 2,400, Adani, 6.075 (x) | July 2026 | 0 | 0; planned | Signed |
| Andhra Pradesh | 1,600 tender (s) | March 2026 | 3,328 | 0; planned | Approved Aug 2026 |
| West Bengal | 4,800 in four steps (x) | Dec 2025 | 5,251 | −451 | Case numbers not found |
| Punjab | 2,400 state and private (x) | July 2025 | 3,070 | −670 | No case found |
| **Uttar Pradesh** | 1,500, Adani, 5.383 (s); 4,000 tender (s) | April 2026 | 10,688 | −6,688 | **Tender open** |
| Tamil Nadu | Tender, size not confirmed (x) | April 2026 | 8,000 | not derived | Bids were due July 2026 (x) |
| Karnataka, Odisha, Chhattisgarh | No tender found; light search | Jan 2026, Nov 2025, Feb 2026 | 0, 0, 800 | not derived | |

Prices are INR per kWh. The CSV adds price parts, delivery years and each state's best argument. Rajasthan and Assam dates are PDF file dates.

**Ten of these reports are from 2026, and six are from 2025.**

## Gujarat: the case to watch

**The coal allocation rests on an older, high-demand scenario.** In July 2025 a central committee recommended coal supply for the 4,000 MW ([minutes](https://coal.gov.in/sites/default/files/2025-08/04-08-2025a-wn.pdf)). The request cited CEA's previous study. That study's base case needed 17,905 MW of coal by 2034-35. Its "Alternate Resilient" case, with high demand and late renewables, needed 24,574 MW. The tender fits the second figure, not the first. CEA itself recommended the allocation, citing that case.

**The [June 2026 study](https://cea.nic.in/api/dashboardReports/view-pdf/en/400ee134-98ff-40f5-8400-cff4a3fe8d9f) needs 19,590 MW in 2035-36.** That is above the old base case and well below the high case. It also shows average coal use falling from 64.8% to 49.7% of capacity.

**The tender's stage is unclear.** In July 2025 the utility told the committee that bidding was at an advanced stage. A [government release](https://desitalkchicago.com/gujarat-govt-fully-prepared-to-meet-rising-power-demand-cm-bhupendra-patel-ensures-uninterrupted-electricity-supply/) of 21 October 2026 said the tender would issue soon, for supply from 2030-31. A trade advertisement of 6 November lists revised bid terms.

**The purchase may still be right:**

- Gujarat reported a record peak of 29,822 MW on 16 October 2026, 36.6% above October 2025.
- CEA's own survey expects faster growth than the utility: 57,220 MW against 44,441 MW in 2035-36. The survey covers the whole state, so scope differs.
- The study also leaves about 6,000 MW in 2035-36 to short and medium-term purchases.
- The state has also asked for more than 5,000 MW from central coal stations by 2031-32, so it expects a larger need.

**Run at the study's 49.7% use, 3,153 MW would emit about 12 Mt of CO2 a year** (d, with 0.90 t/MWh (a)). This is not a saving.

**What a reader can check with public documents:**

1. Which CEA study do the bid papers cite, the old high case or June 2026?
2. The power ministry's July 2025 rule says a state's coal allocation "should not be more than the additional coal-based capacity requirement" in its study (quoted in the [Madhya Pradesh order](https://mperc.in/uploads/petition_document/23ed966705d1eaabb9a489adb708aa07.pdf)). Does a newer study change anything?
3. What demand does the tender assume: the utility's forecast used in the study, or a higher one?

## Madhya Pradesh: need approved, bid terms open

The approval covers 900 MW from April 2028, then 800, 500 and 600 MW from 2033, 2035 and 2036. Two points are worth knowing:

- **Timing.** CEA needs 64 MW in 2033-34, but the order allows 800 MW from April 2033. It noted the difference and cited unit sizes and competition. It also directed that early capacity must not create an unavoidable financial burden (paragraph 27), so the date can still be questioned.
- **Demand.** The study uses the utility's forecast of 35,093 MW for 2035-36. CEA's own [national plan](https://cea.nic.in/api/dashboardReports/view-pdf/en/d15c29d1-2222-48d4-9702-f92448818086) uses 28,345 MW. The utility is 24% higher.

The best argument for it is the evening peak: 17,500 to 18,000 MW of expected demand in October 2026 against 13,375 to 15,251 MW available.

**The same forecast question applies in Uttar Pradesh** (39% above CEA for 2035-36) and Assam (80%). Boundaries differ, so these are questions, not errors. Uttar Pradesh's study also expects 4,575 to 7,500 MW of surplus coal capacity from November to April in 2027-28.

## Can outsiders file?

Sometimes. The Prayas group filed in Rajasthan before the refusal (x), and Telangana's regulator has published comment deadlines. Madhya Pradesh accepts Hindi or English, but objections follow a published notice, and we found none for this petition. We could not confirm Gujarat's or Uttar Pradesh's rules.

## Prices for firm alternatives

These services differ, so match hours and availability before comparing.

| Offer | Price | What it covers |
|---|---|---|
| New coal, 2025 bids | 5.30 to 7.27/kWh (s) | Dispatchable, usually 25 years; the fuel part can change (a) |
| Solar with 6-hour storage, SECI | 3.12 to 3.13/kWh (s) | 1,200 MW solar; 600 MW can shift to evening. Not all night |
| Renewables with 4-hour storage, SECI, Dec 2026 | 6.12 to 6.15/kWh (s) | Firm and dispatchable; delivery hours not read |
| Round-the-clock renewables, SECI, Aug 2026 | 5.25 to 5.26/kWh (x) | All-day supply; availability terms not read |
| 2-hour battery, Maharashtra, Sept 2026 | INR 238,000/MW a month (s) | Rent only; charging power is extra |
| 4-hour battery, West Bengal, Aug 2026 | INR 435,000 to 439,000/MW a month (x) | Rent only |

## Weakest inputs

- **Gujarat's tender status** rests on one press release, one trade advertisement and a search excerpt of a regulator's order.
- **Haryana and Telangana** rest on news of announcements, not contracts. **Assam** rests on a 2025 study.
- **Most tariffs** come from excerpts, and sources differ slightly.

**Could not open:** regulators' sites for Gujarat, Telangana, West Bengal, Rajasthan and Assam, and the Uttar Pradesh order lists.

**Inputs changed after a first result:** Gujarat moved from "no tender found" to the largest gap. Andhra Pradesh's additional need moved from 2,260 to 3,328 MW. Madhya Pradesh moved from 3,200 to 6,800 MW. The top coal price moved from 6.30 to 7.27.

## Next step

Read the Madhya Pradesh regulator's next order on the bid documents, after the hearing listed for 19 January, for the supply dates. Find Gujarat's bid notice or a regulator's order on its bid documents, and see which CEA study it cites.
