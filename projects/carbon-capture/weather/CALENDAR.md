# How much summer weather can planned stops avoid?

[Hourly source and 17.74 °C screen](README.md) · [Operating histograms](shutdown.csv) · [Rebuild](outages.py)

**Even three perfectly timed stops leave observed wet bulbs of at least 20.9–21.9 °C at Alpena.** Running the coolest 7,446 hours would require highly fragmented downtime. In 2022, 2023 and 2024 respectively, even treating missing hours as cool, staying at or below 17.74 °C takes at least **35, 23 and 52** separate outages. With missing hours charged at each year's observed maximum those counts rise to **45, 35 and 67**. Reaching the 7,446th coolest observed temperature with that charge takes **111, 95 and 97** outages, allowing ties. Indianapolis cannot meet 17.74 °C even with arbitrary stops.

## Peak observed wet bulb during service, °C

Stop for exactly 1,314 hours in a regular year or 1,338 in 2024. Each stop is one interval inside the year. The first three columns allow one-hour stops and restarts. The weekly case requires at least seven days per stop and between successive stops, a sensitivity chosen here. The three-stop 2023 solution otherwise relies on a 15-hour stop.

| Station and year | One | Two | Three | Weekly | Annual max | Observed hours above 17.74 °C, weekly |
|---|---:|---:|---:|---:|---:|---:|
| Alpena 2022 | 23.4 | 23.0 | 21.9 | 22.0 | 25.7 | 479 |
| Alpena 2023 | 23.7 | 22.1 | 20.9 | 22.1 | 25.4 | 236 |
| Alpena 2023, fixed 2022 dates | 25.4 | 25.4 | 25.4 | 25.4 | 25.4 | 447 |
| Alpena 2024 | 25.3 | 21.7 | 21.6 | 21.7 | 25.7 | 371 |
| Alpena 2024, fixed 2022 dates | 25.7 | 23.7 | 25.7 | 23.7 | 25.7 | 567 |
| Indianapolis 2022 | 25.8 | 25.7 | 24.6 | 24.6 | 27.3 | 993 |

The hindsight solutions minimize observed peak, with no guarantee of minimizing energy, cost or hours above a threshold. Fixed cases repeat each 2022 start month, day and hour, adding 24 hours to the longest stop in 2024. The weekly calendar transferred to 2023 loses all observed peak relief. Other equally good 2022 plans may transfer differently.

### Hindsight outages

Local standard time. Each endpoint gives month-day and hour. Resume service at the second endpoint.

| Site | Stops | Intervals |
|---|---|---|
| Alpena 2022 | One | 06-14 18 → 08-08 12 |
| | Two | 06-15 06 → 06-28 15 · 07-19 09 → 08-29 18 |
| | Three | 05-30 15 → 06-25 14 · 07-11 16 → 08-07 13 · 08-28 10 → 08-30 08 |
| | Weekly | 05-31 10 → 06-25 14 · 07-19 08 → 08-07 13 · 08-24 07 → 09-03 16 |
| Alpena 2023 | One | 07-14 09 → 09-07 03 |
| | Two | 06-24 08 → 07-06 04 · 07-25 16 → 09-06 14 |
| | Three | 05-31 02 → 05-31 17 · 06-24 14 → 07-05 17 · 07-25 14 → 09-06 14 |
| | Weekly | 06-22 13 → 07-10 19 · 07-22 14 → 08-09 20 · 08-19 15 → 09-06 21 |
| Alpena 2024 | One | 07-03 07 → 08-28 01 |
| | Two | 06-17 08 → 08-02 17 · 08-22 09 → 08-31 18 |
| | Three | 06-17 08 → 08-02 17 · 08-26 06 → 08-30 23 · 09-18 02 → 09-22 18 |
| | Weekly | 06-17 08 → 07-15 20 · 07-22 20 → 08-05 11 · 08-17 08 → 08-30 23 |
| Indianapolis 2022 | One | 06-13 06 → 08-07 00 |
| | Two | 06-13 10 → 07-20 14 · 07-22 14 → 08-09 04 |
| | Three and weekly | 06-12 13 → 06-22 17 · 07-05 08 → 08-08 18 · 08-27 10 → 09-06 14 |

## How to use the counts

Select a year, station and schedule column. Sum both `observed` and `gap` rows at each `wet_C` for pricing. Each populated column sums to 7,446 hours per station-year. Blank fixed-date columns in 2022 refer to the original plans. The [source rules](README.md) preserve the clock positions of absent, blank and conflicting hours. Every plan leaves gaps during operation. Even the shortest three-stop cover of the gaps alone exceeds the budget each year. Charging all gaps at the observed annual maximum therefore ties **every** schedule on design peak. This is a stress assumption. Missing values could be hotter. The observed-only peaks in the table are lower bounds.

Run `python3 -B outages.py` or supply `--raw /path/to/station-files` for the four checked files. The script matches the published annual bins, prints exact dates and verifies the service hours. To beat a proposed peak, every hour at or above it must be inside a stop. With up to k stops, the shortest cover spans the first through last such hour less the k−1 largest intervening gaps. For weekly stops enumerate cuts at gaps of at least 168 hours, counting each group for at least 168 hours. Ignoring any placement conflicts gives a lower bound. The script shows that beating each hindsight peak exceeds the budget and constructs a feasible schedule attaining it. Spare hours extend the shortest stops first. Slide each in turn to cover the most observed degree-hours above 17.74 °C, breaking ties early.

## Kiln service limits the interpretation

[Berkeley Lab's Alpena field study, pp. 35 and 82–85](https://eta-publications.lbl.gov/sites/default/files/2025-06/itv_m_v_holcim_ats_2025.06.09_0.pdf#page=82) reports 6,732–7,421 operating hours per kiln in 2023. Across all five kilns, only 15 hours showed zero production on all lines. The authors assume 8,745 operating hours and exclude missing production values. A single 7,446-hour capture train would miss at least **1,299 active hours** on that assumption. Even at 100% recovery while running, 95% annual recovery requires those missed hours to average at most 33.7% of mean active-hour CO₂ flow. Hourly emissions remain unknown. Serving 8,745 hours instead leaves at least the 16th hottest airport observation, **24.1 °C**, even with perfect scheduling.

The same study estimates 9.5 MW average heat recovery from a hypothetical combined stream at a 150 °C reference and 85% effectiveness. Steam already drives turbines. This case provides no evidence of spare heat at the [49.9 MW mean reaction duty](../pressure/PULSE.md) of the separate reference design. The [pilot used Lake Huron cooling](https://eta-publications.lbl.gov/sites/default/files/2025-06/itv_m_v_holcim_ats_2025.06.09_0.pdf#page=24). Full-scale water availability and the shoreline temperatures at the plant need separate evidence.
