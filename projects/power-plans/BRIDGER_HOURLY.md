# What would cover an earlier exit at Jim Bridger?

**Historical screen for units 3 and 4 · 20 December 2026**

[The follow-up dispatch test](BRIDGER_BID.md) prices a single feasible schedule, fixes the initial battery inventory and tests fuel commitments.

Ask PacifiCorp for hourly wind and solar profiles, charging rights, winter fuel delivery and a delayed wind case. In [the filed comparison](BRIDGER.md), the retirement variant adds 492 MW of new gas relative to the preferred plan. Could a complement of that size close the gaps in an illustrative replacement portfolio?

**The result depends on where power comes from and what can charge the battery.** On 2024 hours, with a 600 MW four-hour battery and equal annual wind and solar energy, a site weather proxy needs 553 MW more firm supply. A profile based on the much wider PacifiCorp East fleet needs 484 MW. Disallowing charging from firm supply raises the requirements to 616 and 544 MW. Neither then clears 492 MW. These are stress comparisons for bids. The utility's actual additions have different operating dates, delivery limits and duties.

## What the calculation holds fixed

Serve the estimated historical net output of PacifiCorp’s 66.67% share of units 3 and 4 **in each hour** using dedicated resources. This asks how a stand-alone package could reproduce an observed energy schedule, with zero shortfall, even during high output. A real system can substitute resources across hours, share reserves, export surpluses or need additional capacity when the old units were offline. These differences can work in both directions.

* Give this package 751.445 MW of wind, the [Base SC selection in the Bridger area](PACIFICORP_UNITS.md), plus an illustrative three 150 MW solar blocks and four 150 MW / 600 MWh batteries. [Volume I, p. 129](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=147) describes those block sizes. Verify that resources are incremental. Counting the wind twice in SC would overstate supply. Assume lossless transmission, unrestricted curtailment, no outages, full usable battery energy, 85% AC round-trip efficiency and equal initial and final charge in each year.
* **Minimum firm MW** allows unlimited annual MWh behind the extra supply, including use for recharge. **Minimum external MWh** allows unlimited MW and uses renewable surplus for recharge. The minima can require different schedules. Do not price a single bid using both minima together.
* Treat 492 MW as perfectly dependable in every hour for this comparison. The filing does not guarantee this capacity in 2031. Inferring system need would require the actual load, outage, fuel and transfer model.


## The same energy in different hours

| Year | Target GWh | Wind + solar GWh | Local firm MW | Regional firm MW | Local storage at 492 MW, MWh | Regional storage at 492 MW, MWh |
|---|---:|---:|---:|---:|---:|---:|
| 2022 | 3,601 | 3,742 | 450 | 422 | 1,776 | 1,492 |
| 2023 | 2,727 | 3,238 | 505 | 469 | 2,605 | 1,935 |
| 2024 | 3,082 | 3,596 | 553 | 484 | 8,283 | 2,143 |
| 2025 | 3,242 | 3,687 | 494 | 438 | 2,466 | 1,694 |

Each wind and solar profile is energy-matched separately within each year. The MW columns use 2,400 MWh of storage. The last two columns instead hold battery power at 600 MW and firm supply at 492 MW and solve for battery energy.

**A check for January 2024.** From January 1 at 18:00 through January 4 at 09:59 Mountain standard time, the 64-hour target averages 656.46 MW and the local wind and solar proxy gives 70.33 MW. Even with lossless use of a full 2,400 MWh battery this needs at least 656.46 − 70.33 − 2,400/64 = **548.63 MW** from elsewhere. Including losses gives 552.86 MW. At a fixed 492 MW the limiting interval changes to 129 hours starting January 18 at 23:00. The battery requires 8,283 MWh, about 13.8 hours at full power. This is an inventory swing across hours with varying demand and recharge.

Across the four years the target totals 12.65 TWh. The local package offers 14.26 TWh before curtailment and losses, yet needs at least **3.49 TWh** of external energy with four-hour storage. With eight hours that falls to 3.03 TWh and the worst firm-power requirement falls to 521 MW. With a hypothetical 100 hours and unchanged efficiency the results are 1.79 TWh and 228 MW. Giving long-duration storage the same efficiency is an optimistic isolation of duration. Wind alone without storage leaves 6.51 TWh to supply. The reported CO₂ attributed in proportion to ownership over these years sums to about 13.53 Mt. That total cannot be claimed as avoided. Replacement generation, dispatch elsewhere, starts, methane and construction all matter.

## Longer weather history

PacifiCorp describes 18 weather years from 2006–23 in [Volume III, Appendix H](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_III_Draft.pdf#page=123). For these years separately, ask the same wind and solar package to support a **flat 349 MW** block, the approximate power of the unit 3 conversion in Base SC. This demanding energy test would require delivery even during the [modeled conversion outage](BRIDGER_COST.md). It does not estimate the unit's capacity value or production.

A four-hour, 600 MW battery still needs up to **277 MW** additional firm power across those 18 years. The binding 112-hour interval begins January 11, 2019 at 16:00. Solar and wind averaged 55.16 MW. Doubling battery duration reduces the worst case to 261 MW. With 100 hours it falls to 64 MW. In 2024–25, outside the calibration period, corresponding worst values are 254, 231 and 17 MW. These are historical maxima with no probability attached.


## Data construction and limitations

1. Match [EPA unit IDs](https://www.epa.gov/power-sector/power-sector-data-crosswalk) BW73 and BW74 to EIA generators 3 and 4 at plant 8066. The [2025 EIA-860](https://www.eia.gov/electricity/data/eia860/) owner table reports a 0.6667 share in each. Use it throughout. Multiply [EPA hourly gross MW](https://zenodo.org/records/24649313) by operating time and allocate each [EIA-923](https://www.eia.gov/electricity/data/eia923/) Page 4 generator-month’s net MWh in proportion to those gross MWh. Positive monthly net-to-gross ratios range from 0.8210 to 0.9312. Across the two units EIA’s annual totals are 5,401,634, 4,089,726, 4,623,039 and 4,862,985 MWh in 2022–25. The resulting hourly net targets are estimates. Use EPA hourly CO₂ mass directly.
2. Local weather comes from [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api), using ERA5 from ECMWF / Copernicus Climate Change Service, available via Open-Meteo under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Contains modified Copernicus Climate Change Service information. The authors alone are responsible for the analysis. Neither the European Commission nor ECMWF is responsible for any use of this information. Use the plant coordinate 41.7378, −108.7875, sampled at 41.75, −108.75. Align 100 m instantaneous wind at hour start and mean shortwave radiation over the following hour to Mountain standard time. A grid cell is a proxy for conditions at a plant, not a project layout.
3. For scaled wind speed v, use 0.8 times (v³ − 3³)/(12³ − 3³), clipping the ratio to [0,1], with zero output from 25 m/s. For solar use scaled horizontal irradiance/1,000 capped at one. Calibrate the two scales on 2006–23 to deliberately favorable output factors of 39% and 28%. These approximate the 2031 new wind and solar categories for Base SC dispatched under MN, dividing annual GWh by installed MW × 8.76. The power curve and weather adjustments are assumptions. Reaching the target takes a **33.6% uplift in wind speed** and **33.5% uplift in irradiance**. With no wind uplift the historical wind factor is 23.7%, external energy rises to 5.25 TWh and additional firm capacity reaches 573 MW in 2022–25. Neither profile is an estimate of the yield at a contracted project.
4. The regional profile uses [EIA-930 PACE](https://www.eia.gov/electricity/gridmonitor/knownissues/xls/PACE.xlsx) adjusted wind and solar generation. Clip negatives to zero and scale each source separately to reproduce the local annual energy, capping at nameplate MW. This retains fleet timing and smoothing, and may also reproduce curtailment. Subtract eight hours from UTC hour ending for MST hour beginning. Demand is adjusted column O.

## Dispatch and reproduction

For each hour let x = target − renewable output − firm MW. With battery power P and usable capacity E, require x ≤ P. Define storage draw to be x when positive, otherwise 0.85 × max(x, −P). Feasibility with curtailment and cyclic storage requires nonpositive total draw and no circular interval drawing more than E. Necessity follows by summing over any interval. For sufficiency, at each boundary take the largest positive cumulative draw over intervals ending there, or zero. This is the space needed below a full battery. It evolves by adding draw and flooring at zero. Nonpositive total draw means one cycle suffices to compute it. The interval bound keeps the battery nonempty. Bisection gives minimum firm power to 0.0001 MW. For minimum external energy, greedily store usable surplus and meet deficits from the battery up to the power limit. Deferring a discharge can save at most that same MWh later. The [separate linear optimization](bridger_replay.py) checks both 2024 solutions and charging restrictions from the same inputs.

Use Python 3 and NumPy, plus SciPy for the separate check. The [service script](bridger_service.py), [hourly inputs](bridger_hourly.csv.gz) and [case results](bridger_service.csv) work offline.

```sh
python3 -B bridger_service.py --out /tmp/bridger.csv
python3 -B bridger_replay.py bridger_hourly.csv.gz
python3 -B coal_history.py /tmp/coal-history /tmp/history.csv.gz
```

The optional last command rebuilds the input. [Source code](coal_history.py) gives the URLs, expected names and SHA-256 hashes for the crosswalk, EIA-860, EIA-923 and EPA archives, PACE and [TVA](https://www.eia.gov/electricity/gridmonitor/knownissues/xls/TVA.xlsx). Supply 2022–25 files for each annual EIA-923 and EPA series. Save the two Open-Meteo responses under PREVIOUS and OPEN_METEO as previous.json and bridger.json. The API generation time changes. Compare decompressed rows for weather revisions. Years before 2022 have weather only.

**Interpretation.** This is a constructed AI analysis with an independent numerical method on shared inputs. No independent human expert review, validation against utility dispatch forecasts, binding resource offer or emissions impact has been established.
