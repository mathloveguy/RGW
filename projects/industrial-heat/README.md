# When does thermal storage raise emissions?

**P3 · Check the daytime electrical limit before recommending a full overnight charge.** In this synthetic process, 50 kW more daytime headroom changes the annual effect of storage from −60.9 to +43.4 tonnes of CO₂. Full charging costs less than running without storage in both cases. A larger daytime heat pump contribution leaves less gas for storage to replace.

## Equal heat, different dispatch

A repeating cycle delivers 1 MW of useful heat from 18:00 to 06:00 UTC, then 3.25 MW from 06:00 to 18:00, or 51 MWh per cycle. All heat is interchangeable at the required temperature. The heat pump's coefficient of performance (COP) is 2 at night and 3 by day. Electrical headroom after other loads is 1 MW at night and either 1 or 1.05 MW by day. Equipment can use all of it. Gas backup is 90% efficient. Assumed energy prices are £35 and £100 per MWh of electricity respectively and £45 per MWh of fuel. Gas combustion adds 180 kg CO₂ per MWh of fuel.

The store starts and ends each day empty. It takes up to 12 MWh of heat over the first shift and returns 95% on the second, including all losses. Each shift runs at a constant rate. No interday carry, simultaneous charging and discharge, demand charges or investment costs are modeled.

Without storage, daytime heat from electricity costs £33.33/MWh and backup costs £50/MWh. Use electricity first. Stored heat costs £35/(2 × 0.95) = £18.42 per MWh delivered. It displaces expensive gas first, then daytime electric heat. **Both segments save money**, so the least-cost schedule fills the store. The alternative called “backup only” stops once gas use reaches zero.

For 1 MW by day, assume night and day electricity rates of 300 and 200 kg CO₂/MWh. This deliberate stress case gives the following daily totals.

| Schedule | Night electricity (MWh) | Day electricity (MWh) | Gas input (MWh) | Energy cost | CO₂ (kg) |
|---|---:|---:|---:|---:|---:|
| No storage | 6 | 12 | 3.333 | £1,560 | 4,800 |
| Backup only | 7.579 | 12 | 0 | £1,465.26 | 4,674 |
| Full | 12 | 9.2 | 0 | £1,340 | 5,440 |

## Check against 365 historical cycles

Only the electricity intensity varies with historical data. For each cycle ending in 2025, average the 24 half-hourly national values per shift. Each row compares the same heat service and electrical limits with and without storage. Positive changes mean more modeled CO₂.

| Day cap (MW) | Night COP | Heat returned | Schedule | Saved per day | Days with more CO₂ | Annual change (t CO₂) |
|---:|---:|---:|---|---:|---:|---:|
| 1.00 | 2 | 95% | Full | £220 | 99 | −60.9 |
| 1.05 | 2 | 95% | Full | £190 | 246 | +43.4 |
| 1.00 | 2 | 95% | Backup only | £94.74 | 0 | −144.1 |
| 1.05 | 2 | 95% | Backup only | £37.89 | 0 | −57.6 |
| 1.00 | 2.5 | 95% | Full | £262 | 11 | −117.8 |
| 1.00 | 3 | 95% | Full | £290 | 0 | −155.7 |
| 1.00 | 2 | 100% | Full | £240 | 84 | −69.9 |

**Why the sign changes.** Let $C$ be available daytime MW, $g=3.25-3C$ the initial backup heat rate, $n,d$ the night and day kg CO₂/MWh and $\eta$ the fraction returned. When $0<g<\eta$ and night COP is 2, full charging changes daily CO₂ in kg by

$$
12\left[\frac n2-200g-\frac d3(\eta-g)\right].
$$

Using annual shift means 129.923 and 123.710, the zero occurs at **1.029193 MW**. The two full-charge schedules actually use identical energy. The higher cap changes the no-storage comparator. This threshold depends on every stipulated load, efficiency and emissions factor.

## Reproduce

Run [`python3 projects/industrial-heat/dispatch.py`](dispatch.py) from the repository root. It checks cyclic storage, useful heat, caps and cost at all three breakpoints by rational arithmetic. It also compares the meter differences against the displaced-heat equation and checks zero at the exact threshold.

[Shift sums](gb2025.csv) come from [NESO Historic GB Generation Mix](https://www.neso.energy/data-portal/historic-generation-mix/historic_gb_generation_mix), retrieved 13 December 2026 KST. Supported by National Energy SO Open Data under the [NESO Open Data Licence](https://www.neso.energy/data-portal/neso-open-licence). The file stores sums of 24 half-hour values per shift. Divide by 24 for g CO₂/kWh, numerically equal to kg CO₂/MWh. [Rebuild](prepare.py) with `python3 projects/industrial-heat/prepare.py fetch > /tmp/gb2025-check.csv` and compare with the saved file. The query returned 17,520 distinct consecutive UTC timestamps without gaps. Revisions may differ.

**Limit and next test.** National average rates provide an accounting sensitivity. They cannot identify the marginal generators that respond to charging. Repeat with a paired marginal series and tariff, allowing within-shift dispatch. Check actual process temperatures, heat-pump performance, available capacity and backup use before drawing conclusions about a site. No investment or measured reduction is established.

## Marginal rates across US regions

**P5 · [Hourly marginal-rate test](marginal/).** This test pairs NREL Cambium 2023 hourly prices with marginal CO₂e for 18 US regions, under hourly cyclic dispatch. Cost-only storage for a heat pump raises 2025 short-run marginal CO₂e in eight regions, by 1.0–7.2%, and lowers it in every region by 2030. Day-ahead scheduling keeps the same eight regions. Cambium's gas price scenarios move the count to four or nine. Scored with measured 2025 plant CO₂ from EPA's CEMS data, price-driven timing adds at most 0.5 points beyond storage losses in all eight regions, against up to 5.0 points on Cambium's rates. On 2010 data the same regressions find a 23–30% night excess in the upper Midwest, near the published 30%, and none there in 2025. A carbon price of at most $5/t removes each modeled 2025 increase. On observed MISO and NYISO prices with measured factors, removing the remaining, loss-driven increase takes $47/t or more. Average and long-run marginal rates can reverse the sign, and Climate TRACE's hourly build margins disagree in sign with Cambium's long-run rates in five of eight regions, although they are very sensitive to clock alignment. For a gas-backed thermal battery the sign also depends on the gas price. The page also replays the first planning example with a cyclic store. On Georgia Power's 2025 industrial time-of-use tariff with demand charges, the storage cycles only on summer weekdays and changes CO₂ by +0.7% on Cambium's SRMER, −0.3% to +0.2% on measured factors and +1.2% to +2.9% on long-run rates. Florida Power & Light's tariff prices on-peak hours on every weekday. There the storage carries all on-peak load and changes CO₂ by +3.8% on Cambium's SRMER, −0.4% to +0.1% on measured factors and +0.9% to +5.8% on long-run rates. Alabama Power's tariff adds winter mornings. There the change is +1.0% on Cambium's SRMER, −0.3% to +1.4% on measured factors, depending on the states pooled, and +0.1% to +0.5% on long-run rates. Entergy Arkansas's tariff, in MISO, charges mainly for weekday daytime demand. For plants of 2 MW or more the storage changes CO₂ by +1.1% to +1.8% on Cambium's SRMER, +0.9% to +2.0% on measured factors and +5.3% to +12.4% on long-run rates, because its peak window covers the hours when long-run rates are lowest. Measured fossil factors do not reproduce Cambium's 2025 decreases in CAISO and ERCOT either, giving +1.8% to +2.6%. Counting CAISO's intervals of system-wide curtailment as zero-emission brings CAISO to −4.7% to −5.3%, matching Cambium's −4.8%. On CAISO's observed 2025 day-ahead prices, with each actual hour's curtailment, it gives −4.1% to −5.8%. Real-time prices confirm oversupply in only about a third of the curtailed intervals; counting only those gives −0.6% to −2.8%. On PG&E's B-20 tariff the change is +2.3% to +2.4%: its charge on maximum demand in any hour spreads recharging over night hours as well, and the storage-oriented Option S does the same. SCE's real-time TOU-8-RTP gives +2.1% to +3.0% with its demand charges and −4.5% to −4.8% on its hourly energy prices alone. With the stricter count of curtailment, the two tariffs give +0.6% to +1.7% with their demand charges and −0.4% to −1.6% on energy prices alone. Exempting midday from SCE's charge on maximum demand restores the decrease only when the plant can import more: 0.0% to −0.2% at the base 0.8 MW and −3.1% to −5.1% at 1.6 MW, a design variant that leaves the larger heat pump uncosted. PG&E's Option S, which exempts midday from only one of its two such charges, stays at +2.6% to +2.9% at any capacity. The decreases rest on many small curtailments. Weighting each by its volume, the CAISO decrease is −2.9% to −4.3% if such plants add 10 MW together, −0.8% to −2.3% at 100 MW and −0.6% to +0.8% at 1,000 MW, so it vanishes with adoption. CAISO's 2023 and 2024 curtailment records give the same pattern, ending at +0.1% to +0.9% at 1,000 MW, and its System curtailment stayed at 0.27–0.62 TWh a year over 2023–2025 while ISO battery capacity passed 13 GW. In 2025 batteries charged at a curtailment-weighted 63% of their monthly peak rate during it, but 89% of it fell on days when they stored at least 90% of their monthly maximum, so daily storage energy, not charging power, appears to be the limit. The 2023 records fit neither limit. Modeling the solar-versus-storage race ([`caiso_race.py`](marginal/caiso_race.py)) reproduces 2023→2024 halving and 2024→2025 doubling out of sample and shows that holding 2025 System curtailment flat requires 5.5–7.3 GWh/day of new storage per GW of new solar (1.4–1.8 GW of 4-hour batteries per GW solar; 6.8–8.8 without local bottlenecks), while spring evening/night residual load caps daily battery cycling near 141 GWh/day; under 1:1 or CPUC PSP-like build-outs, 1,000 MW of added heat-pump load shifts back to −5.5% to −25.4% CO₂. Auditing Berkeley Lab's [OEDI 8783](https://data.openei.org/submissions/8783) hourly solar dataset ([`oedi_curtail.py`](marginal/oedi_curtail.py)) shows it reproduces CAISO *Total* (Local+System) curtailment (`r = 0.99965`), contains raw SCED telemetry/ramp artifacts and 155,904 negative plant-hours in ERCOT, and omits wind curtailment (leaving ERCOT TX CEMS CO₂ at +2.1% to +7.0% at ≥10 MW and at most −4.3% to −2.4% at ≥500 MW, vs Cambium's −44.7%). On 2,179 real PG&E California distribution feeders ([`pge_circuits.py`](marginal/pge_circuits.py)), 58.7% of dedicated Commercial/Industrial feeders peak at midday vs 2.6–5.2% of Yolo/Agricultural feeders; a top-200-hour circuit scarcity adder preserves the CO₂ decrease on 100% of tested feeders (0/274 reversals, −3.3% to −5.4%), whereas whole-curve quadratic circuit pricing reverses 84–87% of dedicated C&I feeders (53–55/63, median +5.25%, up to +13.21%). PJM's terms bar non-members from publishing results derived from its prices.

[Back to RGW projects](../GLOBAL.md)
