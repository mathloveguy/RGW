# Could lake water replace the tower for 50 MW?

[Temperature counts](temperatures.csv) · [Calculation](lake.py) · [Outage dates](../weather/CALENDAR.md)

**Keep a deep intake as a site-specific option.** Summer observations near Alpena do not support a firm 15.6 °C supply. Even 22 °C requires backup in the fixed shutdown case if a lake exchanger needs a 3 K approach. With a spare tower, a separate lake pump at 30.48 m head and that exchanger would **add $0.136/t** before intake construction or any savings from less refrigeration.

## What the instruments saw

[Berkeley Lab, pp. 24 and 34](https://eta-publications.lbl.gov/sites/default/files/2025-06/itv_m_v_holcim_ats_2025.06.09_0.pdf#page=24) documents Lake Huron cooling in a pilot at the Alpena cement works. Its annual simulation uses the Thunder Bay buoy and falls back to daily lake-wide surface temperatures outside buoy season. Neither measures the plant's intake year-round.

Use two seasonal NOAA records. [Thunder Bay 45162](https://www.ndbc.noaa.gov/station_page.php?station=45162) lists a sensor 1 m below the surface in 20 m of water. [Alpena LPNM4](https://www.ndbc.noaa.gov/station_page.php?station=lpnm4) is a [river-mouth gauge](https://tidesandcurrents.noaa.gov/benchmarks/9075065.html) with a listed sensor datum 6.4 m below MLLW. The station metadata do not establish the sensor depth at every date. Their difference cannot be attributed to depth alone.

Apply the same three 2022 weekly-minimum outages each year, keeping 7,446 hours of service. Count June–September operating hours in which **at least one observation** exceeded the lake inlet limit. A 3 K approach makes the three limits 12.6, 19 and 22 °C. Missing hours stay unknown.

| Station and year | Sampled / scheduled | Lake peak °C | Supply >15.6 °C | >22 °C | >25 °C |
|---|---:|---:|---:|---:|---:|
| Buoy 2022 | 1,628 / 1,628 | 22.1 | 1,626 | 863 | 3 |
| Buoy 2023 | 1,626 / 1,628 | 22.5 | 1,624 | 579 | 9 |
| Buoy 2024 | 1,586 / 1,604 | 23.3 | 1,586 | 897 | 82 |
| Gauge 2022 | 1,624 / 1,628 | 18.8 | 1,624 | 0 | 0 |
| Gauge 2023 | 1,628 / 1,628 | 21.0 | 1,628 | 21 | 0 |
| Gauge 2024 | 1,598 / 1,604 | 19.1 | 1,598 | 1 | 0 |

Even with direct lake water, the buoy exceeded 15.6 °C in 2,254, 2,533 and 2,461 sampled hours before outages. **Any** allocation of the year's downtime leaves at least 940, 1,219 and 1,123 such hours respectively. Hourly peaks test temperature exposure. They cannot establish full-hour refrigeration energy.

For an independent year-round check, [NWS Buffalo](https://www.weather.gov/buf/LakeTemp) publishes [daily readings](https://www.weather.gov/buf/LakeErieSeptember) at 30 ft at the [Buffalo water plant on Lake Erie](https://buffalowater.org/quality/treatment/watertreatmentprocess/). All 1,096 dates in 2022–24 have entries. Annual counts above 15.6 / 22 / 25 °C are **138 / 75 / 0**, **128 / 55 / 0** and **157 / 72 / 2 days**. These unofficial whole-degree Fahrenheit readings are a different lake's intake example. They cannot fill Alpena gaps or resolve hourly maxima.

## Isolated loop economics

For 50 MW at 8 K rise on each side, take water heat capacity 4.18 MJ/m³/K. The lake circuit requires **1.495 m³/s**, 129,187 m³/day or 40.08 million m³ per 7,446 operating hours. This is throughput. Once-through return would put 50 MW into the receiving system at an 8 K outlet rise before mixing. Actual flow availability, screening, fouling, thermal plume and recirculation need site evidence.

Use [the project price basis](../screen.py) and [tower accounts](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=90). Keep the process pump and valves on both sides. Credit 180/(632 × 1.055056) of $674,328 water, $581,474 chemicals and 810 kW fans and groundwater pumping for **$0.470/t**. This assumes fully variable charges on the displaced heat, spare existing tower capacity and no new chiller savings. Other heat rejection remains separate.

With 80% efficiency each metre of additional total lake-circuit head H costs 18.33 kW or $0.009625/t. Intake depth alone does not determine H. Equal water rises in counterflow give a constant approach A and conductance 50,000/A kW/K. Borrow the [favorable $150 per installed kW/K](../pressure/PULSE.md) and [equipment carrying charge](../pressure/model/common.py). This gives an annualized allowance for all other lake costs, in November 2022 USD per captured kiln tonne, of

    0.47015 − 0.009625 H − 0.93912 / A

At 3 K, break-even head is **16.32 m** before any other outlay. At 10 m just $0.061/t remains, equivalent to **$0.49 million** installed with no other cost. At 30.48 m parity needs at least 5.31 K, limiting lake water to 10.29 °C for 15.6 °C supply.

[Enwave reports 4 °C water through a 3 km intake in Toronto](https://www.enwave.com/enwave-commissions-expansion-of-world-renowned-deep-lake-water-cooling-system-internationally-recognized-by-the-united-nations-in-partnership-with-toronto-water). If a comparable source held 4 °C at the exchanger, 15.6 °C supply permits 11.6 K. At 30.48 m the remaining installed budget is **$0.77 million**. This nominal Lake Ontario example supplies no evidence of spare capacity or comparable construction cost at Alpena. Test coincident intake temperatures, spare flow and measured head before crediting an annual saving.

Run `python3 -B lake.py` for costs. Add `--fetch` to rebuild the table or `--raw DIRECTORY` with the six [NDBC historical files](https://www.ndbc.noaa.gov/data/historical/stdmet/) and twelve NWS pages named January.html through December.html. Use [WTMP](https://www.ndbc.noaa.gov/faq/measdes.shtml) in °C excluding 999.0, taking the maximum per local standard hour (UTC−5). CSV columns prefixed `gt` use raw water thresholds in °C. AI calculation, without performance validation.
