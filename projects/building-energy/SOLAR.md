# P6 · Can metering distinguish a solar hot-water fault from changing weather?

**Pump power alone missed the entire observable part of a valve closure.** On 14 sufficiently sunny days inside the incident, the solar system drew power but the exchanger showed little evidence of heat transfer. A rule using both fluid temperatures flagged all 14. It also flagged all eight qualifying days during a separate pump failure in an earlier year. Persistent warnings occurred only inside the two logged incidents.

The electricity comparison is less decisive. Per gallon, measured electricity fell **38.4%** across the valve repair. The weather screen rejected this comparison and every placebo date. A drop on the meter alone cannot quantify savings from this repair.

## Site and evidence

NIST ran a real, instrumented house in Gaithersburg, Maryland with simulated household activity. Solar collectors supply a glycol loop. An exchanger heats water in a preheat tank upstream of a heat pump water heater. The [equipment description and incident notes](https://pmc.ncbi.nlm.nih.gov/articles/PMC5865221/) and the two [NIST logs](https://pages.nist.gov/netzero/data.html#known-data-gaps-and-issues) identify a pump electrical failure on 24 August–3 September 2013 and a closed solar heat exchanger valve on 19 February–17 March 2015. The endpoints can include partial days.

The tests use Healy et al., [Year 1](https://doi.org/10.18434/T4/1503134) and [Year 2](https://doi.org/10.18434/T46W2X), with [data documentation](https://doi.org/10.6028/jres.122.014). The two releases cover different years at one site. Equipment and operating details changed between them.

## What would have warned an analyst?

Use hourly averages. Require 24 distinct local hours with complete irradiance and at least two bright hours, defined by collector-plane irradiance of at least 500 W/m². In **every** bright hour require nonnegative pump power, water temperatures in 0–100 °C and glycol temperatures in −40–150 °C. Mark other days unassessed. The same days are available to both rules.

- **Power** flags a day when no bright hour has at least 100 W of solar pump power.
- **Transfer** requires at least one bright hour meeting that power threshold with both a potable water temperature rise and a glycol temperature drop across the exchanger of at least 0.3 °C. Flag when no such hour exists.
- **Persistence** requires flags on consecutive assessed days at most seven calendar days apart. Count the second and each subsequent qualifying day. A cloudy or missing day supplies no vote.

The 2015 episode informed the rule. Thresholds were fixed before downloading the 2013–14 readings. The earlier incident type and dates were known. For the following scores, exclude both boundary dates and restart the sequence in each period.

| Period | Assessed / calendar days | Power flags | Transfer flags | Persistent transfer days |
|---|---:|---:|---:|---:|
| Year 1, strictly inside pump incident | 8 / 9 | 8 | 8 | 7 |
| Year 1, outside | 229 / 354 | 1 | 2 | 0 |
| Year 2, strictly inside valve incident | 14 / 25 | 0 | 14 | 13 |
| Year 2, outside | 222 / 338 | 1 | 1 | 0 |

[Chronological replay](transfer.py) also processes every day **without the incident dates**. Both first boundary dates flag, bringing the first persistent transfer warnings forward to **25 August 2013** and **20 February 2015**. This gives eight and fourteen persistent days, respectively. No persistent warning fell outside the episodes. Power alone still missed the valve incident. Of three isolated transfer flags outside the incidents, 18 July and 26 September 2013 coincide with logged sensor or plumbing work. The 28 May 2015 flag remains unexplained. Only 451 of 692 outside days were assessable. Unlogged issues are possible.

The check has a physical reason. In the paired windows below, 25 bright powered hours before restoration had a median water rise of 0.093 °C and median glycol inlet minus outlet of −20.949 °C. The 41 such hours after had medians of 1.633 and 4.864 °C. The internal potable-water volume channel was positive on eight of twelve pre days. Powered equipment and water movement can coexist with failed solar heat exchange. With a blocked loop a probe can read stagnant fluid. Differences alone do not measure heat flow. The independent Coriolis rate channels begin in June, after this incident.

## What would a bill comparison show?

[The fixed comparison](solar.py) uses 14 days each side of a seven-day exclusion, pairing days 21 days apart. For 17 March 2015 the windows are 28 February–13 March and 21 March–3 April. Drop the whole pair if either day is excluded. This removes 8 March (23 local hours with a counter reset) and 12 March (another valve event), together with 29 March and 2 April. No imputation.

| Retained service and weather | Before | After |
|---|---:|---:|
| Matched days | 12 | 12 |
| Hot manifold volume, US gallons | 817.54 | 816.46 |
| Heat pump water heater, kWh | 71.93 | 39.29 |
| Solar pumps including standby, kWh | 9.31 | 10.69 |
| Combined electricity, kWh | 81.24 | 49.98 |
| Mean daily collector-plane irradiation, kWh/m² | 3.04 | 4.43 |
| Mean outdoor temperature, °C | 1.33 | 7.45 |

Use each day's last cumulative counters. The apparent reduction is one minus the ratio of post to pre kWh per gallon. Summing the separate hourly average powers instead gives **38.56%**, close to **38.40%** from the counters. Both are based on the same instrumentation.

The [minute replay](service.py) matches all 24 end-of-day volumes and both electrical counters. Weight the manifold hot and cold temperatures by each increment of hot volume. The hot mean goes from 51.04 to 50.57 °C and the cold mean from 11.57 to 12.95 °C. Electricity per gallon-degree of temperature difference falls **35.39%**. Using the previous sample's temperatures gives **35.63%**. This service proxy cannot resolve within-minute variation, stagnant cold plumbing, end-use mixing or stored heat. It does not establish equal delivered service.

### Can a weather distribution rule rescue short comparisons?

We fixed the screen and dates after reading metadata and logs, before downloading meter values. Use 20 sham dates beginning 21 April 2015, stepping by 14 days while the windows fit. The same test applies to the real event. Require at least ten pairs and total volume within 5% of baseline. Then add a maximum absolute distance of 0.25 between the two empirical distributions of daily irradiation. Finally impose the same limit separately on daily mean air temperature. Use all retained days, with each day weighted equally in the distributions. The threshold is a screening choice.

| Screen | Sham dates retained | Absolute change ≥10% | Largest absolute change | Restoration retained |
|---|---:|---:|---:|---|
| Volume and day count | 20 | 12 | 83.67% | Yes |
| Also irradiation | 4 | 2 | 83.67% | No |
| Also air temperature | 0 | 0 | Undefined | No |

The **12 January 2016** placebo passes the solar-only addition exactly at 0.25. Mean irradiation is 2.16 versus 2.13 kWh/m² per day. Outdoor temperature falls from 5.99 to −2.40 °C and electricity per gallon rises 83.67%. On **21 April 2015**, volume alone would retain a 23.36% apparent saving. The windows overlap. These are real changes without the nominated repair, and cannot estimate an error rate. At the restoration itself the two distances are 0.417 and 0.500. Rejecting everything supplies no estimate of accuracy.

Across the whole second year the analysis excludes nine logged days (12 March, 30 May–1 June, 24 and 26 August, 20–22 October), two clock changes and two more incomplete days on 25–26 January 2016. The fault test uses its own observable-channel criteria to avoid excluding the very equipment events it examines.

## Reproduce

Download unmodified files into separate directories. Retain NIST's filenames. The scripts require Python 3.10+ and check input hashes.

| Directory | Files |
|---|---|
| year1 | [DHW-hour.csv](https://s3.amazonaws.com/nist-netzero/2014-data-files/DHW-hour.csv), [SHW-hour.csv](https://s3.amazonaws.com/nist-netzero/2014-data-files/SHW-hour.csv), [event log](https://s3.amazonaws.com/nist-netzero/Log_NZERTF_Year1_ForDataRelease.xlsx) |
| year2 | [DHW-hour.csv](https://s3.amazonaws.com/nist-netzero/2015-data-files/DHW-hour.csv), [SHW-hour.csv](https://s3.amazonaws.com/nist-netzero/2015-data-files/SHW-hour.csv), [OutEnv-hour.csv](https://s3.amazonaws.com/nist-netzero/2015-data-files/OutEnv-hour.csv), [event log](https://s3.amazonaws.com/nist-netzero/Log_NZERTF_Year2_ForDataRelease.xls) |
| year2, optional service check | [DHW-minute.csv](https://s3.amazonaws.com/nist-netzero/2015-data-files/DHW-minute.csv), full file or byte range 0–75497471 |

From the repository root, with the directories above available, run

```sh
python3 projects/building-energy/solar.py year2
python3 projects/building-energy/transfer.py year1 year2
python3 projects/building-energy/service.py year2 year2/DHW-minute.csv
```

The logs are for inspection. The date lists are explicit in the scripts. Year 1 has an extra midnight row on 1 July 2014, outside its stated year. The replay omits that row. This AI analysis has no operator validation or measured impact. Two incidents on one apparatus cannot establish sensitivity, specificity or the suitability of the cutoffs elsewhere.

**Next test.** Freeze the warning rule on a second system with independently labeled incidents and normal pump cycling. Report missing coverage, delay and nonincident warnings. For attribution, obtain synchronized flow and temperature measurements on both sides and comparable tank states across the measurement boundary.
