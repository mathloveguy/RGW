# How much of a peak could a battery and two demand contracts cover?

**Todd County screening exercise · 20 December 2026**

Ask for bids that specify **how quickly loads can respond and when they must recover**. Ask for battery power and energy separately. On a replay of TVA demand peaks, a 500 MW battery and 310 MW of nominal demand response can look adequate with perfect foresight and fall hundreds of MW short under a forecast-based schedule. The immediate shortage in those scheduled cases comes from insufficient power at the right hour. Buying more duration alone misses that problem.

[TVA’s notice](https://www.govinfo.gov/content/pkg/FR-2026-12-11/pdf/2026-25259.pdf) gives approximate capacities. Here 1,550 MW of always-available capacity is a deliberately demanding benchmark. Credit a hypothetical 750 MW common block to leave **800 MW** to cover, or credit none to test **1,550 MW**. The notice neither specifies 800 MW of turbines nor gives 1,550 MW as a firm requirement. The cases below compare equal modeled peak service conditional on a chosen background supply. No local capacity credit or resource selection follows.

## How much extra firm power would the schedule need?

Each entry is the smallest extra constant MW that covers every hour with the indicated calls, taking the **worst year** across eight fiscal years. Extra supply can support recharge. A zero means no extra power on these particular demand shapes. A slash between MW and hours gives battery size and duration. All rows include both demand contracts unless marked otherwise.

| Illustrative gap | Battery | Perfect information | Day-ahead rule | Hourly update rule |
|---|---|---:|---:|---:|
| 800 MW | 320 MW / 4 h, no calls | 480 | 480¹ | 480¹ |
| 800 MW | 320 MW / 4 h | 254.50 | 480 | 500 |
| 800 MW | **500 MW / 4 h** | **77.92** | **300** | **322.50** |
| 800 MW | 500 MW / 8 h | 74.50 | 300 | 322.50 |
| 800 MW | 900 MW / 4 h, no calls | 0 | 0 | 0 |
| 1,550 MW | 1,000 MW / 4 h | 457.92 | 615.83 | 502 |
| 1,550 MW | 1,500 MW / 4 h | 161.25 | 282.50 | 190.71 |
| 1,550 MW | 1,500 MW / 8 h | 0 | 50 | 50 |

¹ No calls are scheduled, so the 320 MW battery follows the same physical rule under either forecast. The 320 MW power rating is in the notice. Its duration is assumed. The other sizes test scale, including one and two years of the 500 MW standard annual four-hour build limit in IRP Table E-11. The larger cases may exceed a build cap or require earlier procurement. This screen cannot establish the availability of offers, sites or transmission.

### The 500 MW, four-hour case

| Fiscal year | Perfect, MW | Day ahead, MW | Hourly update, MW |
|---|---:|---:|---:|
| 2019 | 0 | 300 | 42 |
| 2020 | 0 | 173 | 78.5 |
| 2021 | 0 | 300 | 159 |
| 2022 | 0 | 300 | 269 |
| 2023 | 77.92 | 300 | 252 |
| 2024 | 0 | 291 | 201 |
| 2025 | 0 | 0 | 322.5 |
| 2026 | 0 | 97 | 300 |

**A winter shortfall one can check by hand.** On 23 December 2022 from 17:00 to 23:00 Central, six one-hour needs before calls and storage were 620, 752, 800, 727, 389 and −93 MW. Their sum is 3,195 MWh. Suppose firm support F is below 80 MW. The 18:00 hour requires industrial response even with commercial relief. The 19:00 hour requires commercial response even with industrial relief. Given the windows and four-hour recovery rule below, the most net relief over these six hours is 660 MWh industrial (18:00–22:00) plus 67.5 MWh commercial (17:00–20:00). For example, industrial relief of 880 MWh returns 220 MWh by 23:00. Even a full battery can supply only 2,000 net MWh.

**F ≥ (3,195 − 660 − 67.5 − 2,000) / 6 = 77 11/12 MW.** The [saved schedules](tva_service.csv) attain the bound and the other seven years’ zeros. Allowing a second separated industrial call leaves the worst result at 77.92 MW. Removing all recovery lowers it to 27.60 MW but discards energy service. [FERC and NERC’s report, pp. 64 and 71](https://www.ferc.gov/sites/default/files/2024-02/24_Winter-Storm_Elliot_0207_UPDATE.pdf#page=64) documents actual firm load shedding on 23–24 December. Metered load is already affected. These six hours do not reconstruct the full emergency.

**A summer scheduling error.** At 16:00 Central on 19 August 2025 demand reached 32,126 MW. The day-ahead forecast missed by just 10 MW. The update rule used a recent −508 MW forecast error and called 90 MW commercial for 15:00–16:00. A subsequent −517 MW error made the next hour’s estimated need 790 − 517 + 22.5 = 295.5 MW, so it skipped industrial response. Actual need reached 800 plus 22.5 MW of demand returning, requiring 322.5 MW beyond battery power. The customer response made the peak worse. Test an option to delay recovery, and let operators choose a no-call fallback.

## What the contracts would have to deliver

[Final resource plan and data](https://www.tva.com/environment/final-2026-integrated-resource-plan), W3 revision 1, Demand-side H5:H7 and H23:H25 give 205 MW versus 515 MW of 2032 summer commercial/industrial response, the same 124.045 MW of thermostats and the same 1,042.633 MW of industrial growth response. The growth block goes to zero in 2033. It is already common to both plans in 2032. Test priced, voluntary extensions separately for later years. W4 H12 and H36 show **1,177 MW more** nameplate storage in 1C, much larger than 320 MW. The DR and storage calculation isolates components, so it cannot replay either complete plan.

The following procurement variant explains the 310 MW increment. Assume the tiers in Vol. 1 Table G-3 are mutually exclusive per product with zero allowed, expansion from 2030, five-year industrial and voltage-regulation terms and annual commercial terms.

* At 355 MW in 2031 (1A), 55 industrial plus 150 voltage plus 150 commercial is the only decomposition. In 2032, 205 MW leaves zero commercial.
* At 515 MW in 2030 (1C), industrial must be 275 MW. Voltage regulation must be 90 or 150 MW. The 575 MW total in 2033 requires 150 MW of voltage regulation, so 515 in 2032 includes 90 commercial.
* The modeled upgrade from 55 to 275 MW industrial plus 90 commercial costs about $39.34 million fixed in 2032 at G-3 rates. This includes repricing the initial 55 MW. Five industrial years plus one commercial year give $170.16 million undiscounted in 2026 dollars before variable payments. These are planning assumptions. Confirm actual products, recruitment, baselines and incentives.

For the screen, use two indivisible blocks with perfect winter and summer delivery. Industrial has 220 MW for 2–4 consecutive hours once per calendar day with 96 hours per October–September year. Commercial has 90 MW for 1–4 hours between 05:00 and 20:00 Central, once per day with 32 hours a year. Each block returns all displaced MWh uniformly over the next four hours. No emergency calls. The industrial terms use a [filed PowerFlex example, Item 1.01](https://www.sec.gov/Archives/edgar/data/1830029/000095017024091972/grdi-20240731.htm). [Peak Rewards](https://energyright.com/business-industry/demand-response/peak-rewards/) informs the commercial window. The one-commercial-call rule, rebound profile and cohort aggregation are test assumptions. No 2032 commitment is established.

## How to reproduce the stress calculation

[US EIA Form 930](https://www.eia.gov/electricity/930-content/about.html), TVA Published Hourly Data, Central hour ending, December–February and June–August for FY2019–26. All 34,992 hours align to UTC. Use adjusted demand O, reported demand I and day-ahead forecast H. Seven demand entries differ after EIA adjustment. The [extract](tva_peak.csv) retains all three because EIA revises the [live workbook](https://www.eia.gov/electricity/gridmonitor/knownissues/xls/TVA.xlsx). Exclude shoulder months and give these seasons the entire annual response budget.

For each season separately, fix other supply at the **realized seasonal peak minus the test gap**. The calculation deliberately uses the realized peak for calibration in all rules. Only the order and shape of needs vary. This is a historical stress exercise, with no prospective forecast of 2032 demand or outage probability.

Let r be hourly demand less that supply, net customer relief and additional firm supply F. For battery power B the constraint is r ≤ B. State is deliverable AC MWh, bounded by B times duration. The change in state in one hour is at most the smallest of −r, −0.85r and 0.85B. Starting full, this exactly represents feasibility. At each hour the greatest attainable state follows by serving positive r and charging from any headroom up to the power and energy limits. More stored energy cannot impair later coverage. Charge efficiency is 85% with all losses on charging (Table E-11 round-trip value). The battery carries charge between days. Each season has sixteen unconstrained hours for final rebound and recharge.

1. [Perfect information](tva_service.py) minimizes F jointly over both seasons with binary call starts and duration choices that overlap at least one positive need hour before calls or F. The solver reports bounds and replays each solution by physical dispatch. No tie-break minimizes calls. Use the schedules as feasibility witnesses only.
2. [Forecast rules](tva_forecast.py) minimize predicted uncovered MWh, then peak shortage, then energy shifted. The day-ahead rule starts the planning calculation full and uses the first four forecast hours as a proxy after midnight. The hourly rule uses the last completed hour’s measured error as a constant forecast correction, carries measured battery state and commits only starts one hour ahead from 01:00 onward. Its rule changes multiple assumptions at once. Neither optimizes future use of the annual call budget. Execute both with state carried over, freeze the calls and find the minimum F afterward. A schedule that anticipates a different peak can use calls outside the perfect-information search restriction.
3. A [separate AI replay](tva_replay.py) checked all eight 500 MW four-hour schedules and both forecast rules against the [forecast results](tva_forecast.csv) with separate arithmetic. For those 16 fixed call schedules the maximum hourly net need above 500 MW was already enough firm power to cover the full chronology. This property does not generalize to longer events.

From this folder, with NumPy and SciPy installed, run the following commands. The optional last command regenerates the EIA extract using the December 20 workbook. For a subsequent release use `--allow-update` and compare revisions first.

```sh
python3 -B tva_service.py --out /tmp/tva-service.csv
python3 -B tva_forecast.py > /tmp/tva-forecast.csv
python3 -B tva_replay.py
python3 -B tva_hours.py /path/to/TVA.xlsx /tmp/tva-hours.csv
```

No emergency import, temperature-dependent derate, transmission, pipeline, battery degradation or incremental charging emissions are estimated. Both benchmark and comparison can fail in a real emergency. [TVA’s December 4 winter request](https://www.energy.gov/documents/202-26-55-tva-application-cumberland-fossil) describes multi-day events and import constraints. Require updated seasonal accreditation and chronological simulations of outages, recharge, rebound, reserve margins and actual delivery before using any result for procurement.
