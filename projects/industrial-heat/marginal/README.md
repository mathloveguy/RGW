# Does price-driven heat storage raise marginal CO₂e?

**P5 · In NREL's Cambium 2023 Mid-case, heat storage added to a heat pump and dispatched only to cut energy cost raises 2025 short-run marginal CO₂e in 8 of 18 US regions, by 1.0–7.2%. On both marginal metrics it lowers CO₂e in all 18 regions in 2030 and 2035.** On the same hourly rates, a carbon price of at most $5/t removes every 2025 increase while the storage keeps at least 95.9% of its cost saving. For a gas-backed thermal battery, the sign in 2025 depends on the emissions metric and the gas price.

**Measured plant data do not reproduce the timing behind the 2025 increase.** The same schedules can instead be scored with marginal factors estimated from measured 2025 CO₂ of fossil units. In all eight regions with a 2025 increase, they then change CO₂ by −2.3% to +2.7%. Storage losses alone add 2.1–2.4% to electricity use. Timing therefore adds −4.5 to +0.5 points. On Cambium's rates it adds +0.8 to +5.0 points in six of these regions, and about −1.3 and −0.5 points in ISONE and PJM West. On MISO's and NYISO's observed 2025 prices, timing adds −1.9 to +0.4 points. Removing the remaining increase there takes a carbon price of $47/t or more. On Georgia Power's 2025 industrial time-of-use tariff, the storage cycles only on summer weekdays. It then changes CO₂ by +0.7% on Cambium's SRMER, −0.8% to +0.2% on measured factors and +1.2% to +2.9% on the two long-run rates. Florida Power & Light's tariff prices on-peak hours on every weekday. There the change is +3.8% on Cambium's SRMER and −0.4% to +0.1% on measured factors. In those six regions Cambium puts a margin of 700–990 kg/MWh in night hours, while the measured night factors are 350–750 kg/MWh. Under Cambium's low gas price scenario the 2025 increases fall from eight regions to four. They depend on Cambium's modeled rates and gas prices. On 2010 data both regressions find a 23–30% night excess in the upper Midwest, near the published 30%, and none there in 2025.

The plant is synthetic, and the measured factors are statistical estimates for fossil units only. None of this establishes an investment, a dispatch rule in use or a measured change in emissions.

## The test

The claim under test is that a thermal store charged when electricity is cheap cuts emissions. [Hittinger and Azevedo (2015)](https://doi.org/10.1021/es505027p) found the opposite for bulk electricity storage doing price arbitrage. Across the 20 eGRID subregions they modeled, net CO₂ came to 104–407 kg per MWh delivered ([PubMed abstract](https://pubmed.ncbi.nlm.nih.gov/25629631/)). The [sibling P3 result](../README.md) uses national average rates and flags marginal rates as the next check.

- **Grid data.** [Cambium 2023](https://docs.nlr.gov/docs/fy24osti/88507.pdf) Mid-case covers all 18 GEA regions for solve years 2025, 2030 and 2035. Each solve year supplies a price and three emission rates for the same 8,760 hours. The price is the end-use marginal energy cost. The rates are short-run marginal (SRMER), long-run marginal (LRMER) and average for load (AER), each as CO₂e including precombustion at AR6 GWP100. Cambium's prices resemble day-ahead prices but are smoother, with spikes removed and a $0 floor (§5.6). The documentation says its SRMER is not meant for real-time operational decisions (§5.5). Here it serves to compare modeled futures.
- **Load.** A flat 1 MW of process heat runs for a full year. The storage state is cyclic, so the last hour feeds the first.
- **Plants.**
  - **E (heat pump only).** A heat pump makes up to 2 MW of heat with a constant COP of 2.5. A 12 MWh store takes and returns up to 1 MW, at 98% each way, and loses 0.1% of its contents per hour. A constant COP cancels out of the percentage changes.
  - **H.** Plant E plus a 90% gas boiler.
  - **B (thermal battery).** A 99% electric boiler makes up to 4 MW of heat. A 24 MWh thermal battery takes 3 MW at 99% and returns 1 MW at 95%, losing 0.05% per hour, with the gas boiler as backup. All of these parameters are synthetic, not product data.
- **Gas.** Gas costs $5/MMBtu, with $3 and $8 as variants. Its CO₂e uses Cambium's power-plant fuel factors (Table 5) for combustion and upstream emissions.
- **Dispatch and accounting.** Dispatch minimizes energy cost alone with perfect foresight. Ties are common because Cambium prices repeat and floor at $0. So each emissions figure is the exact range over every dispatch within 10⁻⁷ of the minimum cost. That range never exceeds 1.11 percentage points in the table below.

## Heat pump: change in annual CO₂e from adding storage

Negative values are reductions. The break-even column gives the lowest carbon price, found to within $1/t, at which cost-plus-carbon dispatch no longer increases that metric.

| Region | 2025 SRMER | 2025 LRMER | 2025 AER | 2030 SRMER | 2035 SRMER | Cost saved, 2025 | Break-even $/t, 2025 SRMER / LRMER |
|---|---:|---:|---:|---:|---:|---:|---:|
| CAISO | -4.8% | -15.3% | -29.9% | -8.4% | -14.1% | 31.8% | 0 / 0 |
| ERCOT | -44.7% | -10.2% | -20.0% | -49.2% | -53.4% | 56.3% | 0 / 0 |
| FRCC | +3.3% | +1.8% | -5.3% | -44.1% | -42.0% | 27.9% | ≤2 / ≤19 |
| ISONE | +1.0% | -2.1% | -8.8% | -18.0% | -26.1% | 17.6% | ≤1 / 0 |
| MISO Central | +5.4% | +1.3% | -6.7% | -21.7% | -29.2% | 14.0% | ≤3 / ≤3 |
| MISO North | -11.6% | +0.1% | -11.4% | -28.3% | -34.4% | 30.0% | 0 / ≤1 |
| MISO South | +4.8% | -7.1% | -10.8% | -31.4% | -38.9% | 14.9% | ≤3 / 0 |
| NYISO | +3.1% | -0.9% | -5.1% | -14.1% | -20.9% | 11.5% | ≤2 / 0 |
| Northern Grid East | -6.8% | -3.2% | +8.1% | -8.8% | -14.7% | 21.0% | 0 / 0 |
| Northern Grid South | -6.9% | -14.8% | -23.1% | -6.6% | -12.4% | 32.8% | 0 / 0 |
| Northern Grid West | -7.0% | -1.1% | +13.9% | -7.8% | -9.7% | 17.5% | 0 / 0 |
| PJM East | +6.7% | +1.0% | -4.9% | -16.5% | -24.4% | 11.6% | ≤4 / ≤7 |
| PJM West | +1.7% | -0.4% | -10.7% | -25.2% | -31.1% | 18.8% | ≤1 / 0 |
| SERTP | +7.2% | +2.7% | -6.5% | -23.4% | -25.1% | 12.6% | ≤5 / ≤21 |
| SPP North | -20.9% | -0.1% (tie) | -10.6% | -35.1% | -39.8% | 39.9% | 0 / 0 |
| SPP South | -27.1% | -5.7% | -21.1% | -40.4% | -45.1% | 44.5% | 0 / 0 |
| West Connect North | -9.3% | -22.7% | -20.2% | -13.6% | -20.3% | 31.2% | 0 / 0 |
| West Connect South | -5.5% | -20.8% | -21.6% | -10.6% | -24.3% | 34.5% | 0 / 0 |

- **The metric decides the sign in 2025.** Average rates show a reduction in every region with an SRMER increase. They show increases in Northern Grid East and West, where SRMER falls. LRMER shows increases in five regions.
- **A simple check points the same way.** In MISO Central, MISO South, NYISO, PJM East and SERTP, each day's eight cheapest hours have higher mean SRMER than its eight dearest in 2025. The difference is +18 to +116 kg/MWh. It is negative in every region in 2030.
- **Comparison with the bulk-storage result.** Divide each 2025 increase by the electricity the delivered stored heat would have needed directly, that is, discharged heat over COP. The result is 14–152 kg/MWh, below the bulk-storage range. A 4% round-trip loss with small standing losses wastes less than electrical storage. The 2030 reversal follows Cambium's growth in $0-price hours. In PJM West, for example, they rise from 47 to 1,793.
- **The increase is cheap to avoid here.** At the break-even price each 2025 case keeps 94.8–100% of the cost saving and ends 0.01–1.54% below the no-storage CO₂e. This reflects many near-tied hourly prices in Cambium. With observed MISO and NYISO prices and measured factors, the break-even rises to $47/t or more ([below](#measured-marginal-co-for-the-same-schedules)).

## Does the sign survive the variants?

| Storage variant, heat pump | 2025 regions up, SRMER / LRMER | 2035 regions up, SRMER / LRMER |
|---|---:|---:|
| Base, 12 h | 8 / 5 | 0 / 0 |
| 4 h | 6 / 3 | 0 / 0 |
| 24 h | 8 / 4 | 0 / 0 |
| Lossless | 6 / 1 | 0 / 0 |
| 0.5%/h standing loss | 8 / 9 | 0 / 0 |
| +$20/MWh on every price | 8 / 4 | 0 / 0 |
| Air-source COP | 8 / 5 | 0 / 0 |
| Day-ahead, empty at midnight | 8 / 5 | 0 / 0 |
| Day-ahead, half full at midnight | 8 / 8 | 0 / 0 |

SRMER rises in 2025 under every storage variant in MISO Central, MISO South, NYISO, PJM East and SERTP. In FRCC, ISONE and PJM West, the increase depends on storage size or losses. Cambium's low gas price scenario turns NYISO, FRCC, ISONE and PJM West to reductions ([below](#what-would-change-the-answer)).

The two day-ahead rows drop perfect foresight. [`dayahead.py`](dayahead.py) schedules each day from that day's 24 prices alone. The store starts and ends each day at the same fixed midnight level, so the days join into a schedule the full-year model could also choose. The same eight regions show SRMER increases in 2025. Each increase moves by −0.9 to +0.2 points from its full-foresight value. The schedules keep 76–99.7% of the full-foresight saving in 2025. In 2030 SRMER still falls in every region. Northern Grid West's LRMER rises by about 0.5% in 2030, against a 1.2% fall with full foresight.

The air-source variant derives COP from the 2012 ERA5 air temperature at each region's representative city ([Open-Meteo archive](https://open-meteo.com/en/docs/historical-weather-api)). It uses 0.5 × Carnot to a 95 °C sink and ranges from 1.49 to 3.40. Weather data by Open-Meteo.com, from ERA5. Cambium's hours behave like local standard time, since the solar dip centres near hour 11 in CAISO, ERCOT, FRCC and West Connect South. Temperatures are aligned the same way. A region spanning two time zones may be off by one hour.

## Gas backup and the thermal battery

| Plant | Gas $/MMBtu | Year | SRMER up / down | LRMER up / down | Worse than gas alone with storage, SRMER / LRMER |
|---|---:|---:|---:|---:|---:|
| H | 5 | 2025 | 8 / 10 | 3 / 14 (1 tie) | 6 / 2 |
| H | 5 | 2030, 2035 | 0 / 18 | 0 / 18 | 0 / 0 |
| B | 3 | 2025 | 1 / 17 | 11 / 7 | 1 / 11 |
| B | 5 | 2025 | 2 / 16 | 11 / 7 | 2 / 9 |
| B | 8 | 2025 | 11 / 7 | 10 / 6 (2 tie) | 16 / 11 |
| B | 5 | 2030 | 1 / 17 | 0 / 18 | 2 / 0 |
| B | 8 | 2030 | 1 / 17 | 0 / 18 | 11 / 0 |
| B | 8 | 2035 | 1 / 17 | 0 / 18 | 6 / 0 |

- **Plant H** uses at least 95% electric heat without storage and 100% with it. Its storage effect therefore follows plant E. Even without storage, its 2025 SRMER CO₂e exceeds gas alone in eight regions, from +2% in MISO North to +24% in MISO Central.
- **Plant B.** In 2025 the battery raises electric heat from 1–51% to 4–90% at $5 gas. Under SRMER it lowers CO₂e in 16 regions. Under LRMER it raises CO₂e in 11 and ends above gas alone in nine. In SPP North the two metrics give about −51% and +30–41%. At $8 the electric boiler wins most hours even without storage. SRMER then rises in 11 regions, and 16 end above gas alone. From 2030 the storage effect is a reduction in at least 17 regions on both metrics. At $8 the electrified system can still exceed gas alone on SRMER.

## Measured marginal CO₂ for the same schedules

Here the cost-only schedules of plant E, from Cambium 2025 prices, are scored with marginal factors estimated from measured data. The schedules and prices stay as before; only the emissions rate changes.

**Plant-level CEMS data, 2025.** [`cems_mef.py`](cems_mef.py) sums the hourly gross load and measured CO₂ of every reporting fossil unit in a group of states. The data come from EPA's [Clean Air Markets Program Data](https://campd.epa.gov/) bulk files. Following [Siler-Evans, Azevedo and Morgan (2012)](https://doi.org/10.1021/es300145v), the factor for each hour of day and season is the slope of the hourly change in CO₂ on the hourly change in load. The seasons are May–September and October–April. A second slope regresses levels across days, so it also reflects which units are committed.

| Cambium region | Units summed | Cambium SRMER | CEMS, hourly changes | CEMS, levels | Extra electricity from storage |
|---|---|---:|---:|---:|---:|
| SERTP | Georgia and Alabama, 214 units | +7.2% | −1.7% | −0.4% | +2.2% |
| SERTP | Georgia, Alabama, North and South Carolina, 393 units | +7.2% | −0.9% | +0.4% | +2.2% |
| MISO South | Louisiana and Arkansas, 110 units | +4.8% | +0.6% | +1.9% | +2.2% |
| PJM East | Pennsylvania, New Jersey, Maryland and Delaware, 290 units | +6.7% | −0.7% | +1.5% | +2.1% |
| MISO Central | Indiana, 106 units | +5.4% | +2.1% | +2.7% | +2.2% |
| NYISO | New York, 211 units | +3.1% | +0.3% | +0.4% | +2.3% |
| FRCC | Florida, 204 units | +3.3% | −2.3% | −0.6% | +2.1% |
| ISONE | Connecticut, Massachusetts, Maine, New Hampshire, Rhode Island and Vermont, 141 units | +1.0% | −1.3% | −0.2% | +2.4% |
| PJM West | Ohio and West Virginia, 146 units | +1.7% | +0.9% | +2.2% | +2.2% |

- **Timing.** A flat factor would make each change equal to the extra electricity. The difference is the effect of timing. Measured factors give −4.5 to −0.3 points in SERTP, MISO South, PJM East, NYISO, FRCC and ISONE. They give −1.3 to 0.0 points in Ohio and West Virginia and −0.1 to +0.5 points in Indiana. Cambium's SRMER gives +0.8 to +5.0 points in SERTP, MISO South, PJM East, MISO Central, NYISO and FRCC. In ISONE and PJM West its increase also comes from losses, with timing at about −1.3 and −0.5 points. There the measured levels factor gives −0.2% and +2.2%, against Cambium's +1.0% and +1.7%. Indiana is coal-heavy, averaging 729 kg/MWh gross, yet still shows only a small timing penalty.
- **Night margin.** In the six regions where Cambium's timing adds to the increase, its 2025 SRMER averages 700–990 kg/MWh in hours 0–5, close to coal. The measured factors in the same hours are 350–690 kg/MWh outside Indiana, closer to gas plants, and 660–750 kg/MWh in Indiana. In ISONE and PJM West, Cambium's night rates are 460–880 kg/MWh and the measured ones 320–750. Cambium's rates include upstream emissions, which add about 40% to gas combustion CO₂ at its Table 5 factors. Even so, a gas combined cycle burning 6.5 MMBtu/MWh would come to about 480 kg/MWh CO₂e. In Georgia and Alabama, the highest measured factor is the summer 18:00 hour at 707 kg/MWh.
- **Positive control.** Both regressions find a night margin where one was published. Siler-Evans et al. report a marginal CO₂ factor about 30% higher at midnight than at noon for MRO, the upper Midwest, in 2006–2011. [`control_mro.py`](control_mro.py) repeats their 24 hour-of-day regressions on 2010 CEMS data for Minnesota, Wisconsin, Iowa, Nebraska and the Dakotas, 274 units. The factor at midnight is 1.23 times that at noon. Hours 0–5 average 1.30 times hours 10–14. The levels regression, pooled by hour of day, gives 1.29 and 1.25. On 2025 data for the same states, 261 units, the ratios are 0.97 and 1.04 for hourly changes and 1.02 and 1.03 for levels. Both regressions can therefore detect a coal night margin, and that one has gone.
- **Earlier years in the P5 states.** On 2015 data, Georgia and Alabama units already showed lower factors at night than in the evening, 613 against 704 kg/MWh, and Indiana 754 against 800. Timing then adds −3.9 to −0.1 points on Cambium's 2025 prices.
- **Pooled footprint.** Flows between neighboring states escape a state group. Pooling all 20 states wholly or mostly on Eastern time, from Maine to Florida and west to Michigan, gives 1,488 units averaging 527 kg/MWh gross. With these factors, the SERTP, PJM East and NYISO schedules change CO₂ by −0.2% to +0.5%, +0.3% to +0.7% and +0.2% to +1.0%. Timing adds −2.4 to −1.2 points, against +0.8 to +5.0 on Cambium's rates. Night factors are 440–630 kg/MWh, averaging 498 against 548 in hours 16–21.
- **Bins.** [`bins_check.py`](bins_check.py) repeats the runs for every state group except the wider Southeast one with 12 monthly bins in place of two seasons. Each change moves by at most 2.1 points, and most move down. New England's move up, by 0.3 and 0.5 points, and still leave timing at −3.3 and −2.0 points. The largest timing penalty becomes +0.7 points, in Indiana on Cambium's prices. On observed prices it is +0.3 points.
- **Limits.** The data cover only fossil units in the listed states. Flows from outside each footprint, hydro, nuclear and renewables do not enter, although the pooled footprint above captures flows among Eastern-time states. The factors are per gross MWh, a few percent below a per-net-MWh value, and count combustion CO₂ only. Bins by hour and season smooth over daily variation. The table above uses Cambium's modeled 2025 prices. A state group is not the Cambium region. For example, SERTP also contains TVA, and Ohio and West Virginia stand in for PJM West.

**Observed prices as well, MISO and NYISO 2025.** [`observed_dispatch.py`](observed_dispatch.py) replaces Cambium's prices with 2025 day-ahead prices. For MISO these are ex-post LMPs at three trading hubs, from MISO's public market reports via [`miso_prices.py`](miso_prices.py). For NYISO they are zonal LBMPs in three zones, from NYISO's public monthly archives via [`nyiso_prices.py`](nyiso_prices.py). The derived price files stay outside the repository. Their SHA-256 digests are `dd2a1e039820f5a94bf7e747e085b1a8fe563528a2eb73967d2880ed30c5b33e` (MISO) and `7d4ae3d99a1404b63d9db9413c5b2202b3b52bec5c8b62d30b1608a40d83fd44` (NYISO). Each run is scored with the CEMS factors of the same states.

| Hub; units | Cost saved | Extra electricity | CO₂, hourly changes | CO₂, levels | Cheap-8 minus dear-8 factor |
|---|---:|---:|---:|---:|---:|
| Louisiana; Louisiana and Arkansas | 24.1% | +2.4% | +0.9% | +2.0% | −24 kg/MWh |
| Arkansas; Louisiana and Arkansas | 20.3% | +2.4% | +0.9% | +2.0% | −24 kg/MWh |
| Indiana; Indiana | 23.5% | +2.3% | +1.8% | +2.7% | −8 kg/MWh |
| NYISO Capital zone; New York | 19.1% | +2.3% | +0.6% | +0.4% | −21 kg/MWh |
| NYISO New York City; New York | 17.3% | +2.3% | +0.5% | +0.5% | −22 kg/MWh |
| NYISO West zone; New York | 16.1% | +2.3% | +0.6% | +0.4% | −20 kg/MWh |

Averaged over the year, each day's eight cheapest hours have a slightly lower measured factor than its eight dearest. Timing therefore adds −1.9 to +0.4 points beyond the losses. Shifting the price clock an hour either way moves each MISO change by at most 0.2 points. In New York it moves the hourly-changes result by up to 1.0 point, to between −0.3% and +1.5%, and the levels result by up to 0.3 points. Timing stays negative in every New York clock check. Savings exceed those on Cambium's prices, which were 14.0% in MISO Central, 14.9% in MISO South and 11.5% in NYISO. No hub or zone price was at or below $0 in 2025.

Removing the remaining increase is no longer cheap. The lowest carbon price at which cost-plus-carbon dispatch ends at or below the no-storage CO₂ is $47–550/t. At that price the schedule keeps 67–99.5% of the saving. In New York it is $47–124/t. With Indiana's levels factor it exceeds $2,000/t. The increase now comes mostly from losses, which timing cannot remove. On Cambium's data the same test needed at most $5/t.

**A real retail tariff, Georgia Power 2025.** Cambium's hourly prices stand for the marginal cost of supply, but a customer in the Southeast pays a utility tariff. [`tariff.py`](tariff.py) dispatches plant E on Georgia Power's [TOU-GSD-17](https://www.georgiapower.com/content/dam/georgia-power/pdfs/business-pdfs/tariffs/2025/tou-gsd-17.pdf) schedule for commercial and industrial customers, effective with April 2025 bills. Its energy charge is 16.6¢/kWh from 2 to 7 p.m. on summer weekdays, 9.2¢ in the two hours either side and 3.5¢ in every other hour. Summer runs from June to September. Demand charges are $23.02/kW of on-peak demand in summer and $7.71/kW of monthly maximum demand. The [time-of-use fuel rider](https://www.georgiapower.com/content/dam/georgia-power/pdfs/tariffs/tou-fcr.pdf) adds 5.1¢ on-peak and 3.7¢ otherwise for primary-distribution customers. The available rider takes effect in June 2026 and stands in for the 2025 one. Demand charges enter the certified LP as monthly peak variables. The comparison scores the same schedules with Georgia and Alabama CEMS factors, Cambium's 2025 SRMER and LRMER for SERTP, and Southern Company's 2025 build margin from [`mbers.py`](mbers.py).

| Tariff terms | Bill saved | Extra electricity | Cambium SRMER | CEMS, hourly changes | CEMS, levels | Cambium LRMER | Build margin |
|---|---:|---:|---:|---:|---:|---:|---:|
| Energy and demand charges | 14.1% | +0.5% | +0.7% | −0.3% | −0.2% | +1.2% | +2.9% |
| Energy charges only | 11.1% | +0.4% | +0.7% | −0.8% | −0.6% | +1.4% | +1.3% |

The tariff varies by hour only on 85 summer weekdays, so the store cycles on those days and idles otherwise. Between 37% and 47% of the added load falls in hours 0–5 EST. Dropping the fuel rider raises the saving to 21.9% but leaves the dispatch and CO₂ unchanged. With North and South Carolina units added to the factors, the measured changes lie between −0.55% and +0.18%. Each emissions range is at most 0.02 points wide, because standing losses favor charging close to use. On Cambium's own SERTP prices, the same storage raised SRMER-scored CO₂e by 7.2%. That increase depends on hourly price signals that this customer does not face. The long-run metrics point the other way. In summer, Southern Company's build margin averages 132 kg/MWh in the on-peak hours and about 230 in hours 0–5 EST, where much of the added load falls. The build-margin score rises by 1.3–2.9%, and Cambium's LRMER by 1.2–1.4%. With demand charges the build-margin increase holds when its clock moves an hour, at +1.4% to +4.5%. With energy charges only it spans −0.5% to +3.3%. Limits: one utility and one tariff are tested. Demand is metered over 30 minutes but modeled hourly. A Cambium year starts on a Sunday, as REopt.jl notes, so Cambium's rates are rotated by three days to put its weekdays on the 2025 calendar. Without the rotation, SRMER gives +0.8% and LRMER +1.0%.

**A second tariff, Florida Power & Light 2025.** [`fpl_tariff.py`](fpl_tariff.py) repeats the test on FPL's optional [GSLDT-1](https://www.fpl.com/rates/pdf/electric-tariff-section8.pdf#page=38) schedule for large demand customers. FPL's [February 2025 rate table](https://www.fpl.com/content/dam/fplgp/us/en/rates/pdf/bus-eff-feb-2025.pdf) gives energy at 7.14¢/kWh on-peak and 4.78¢ off-peak, including fuel, environmental and storm charges. On-peak demand costs $14.96/kW a month, including the clauses that the tariff bills on it ([sheet 8.030](https://www.fpl.com/rates/pdf/electric-tariff-section8.pdf#page=7)). Maximum demand costs $0.80/kW. On-peak runs from noon to 9 p.m. on weekdays from April to October, and from 6 to 10 a.m. and 6 to 10 p.m. on weekdays from November to March. That is 2,191 hours in 2025. The plant's 0.4 MW baseline is below the schedule's 500 kW threshold. The sheet admits such customers by agreement, with a minimum bill that neither case reaches. Florida CEMS factors, Cambium's FRCC rates and FPL's 2025 build margin score the schedules.

| Tariff terms | Bill saved | Extra electricity | Cambium SRMER | CEMS, hourly changes | CEMS, levels | Cambium LRMER | Build margin |
|---|---:|---:|---:|---:|---:|---:|---:|
| Energy and demand charges | 33.4% | +1.3% | +3.8% | −0.4% | +0.1% | +0.9% | +5.8% |
| Energy charges only | 9.9% | +1.2% | +2.2% | −1.5% | −0.2% | +0.7% | +3.7% |

Here the store carries the whole on-peak load on every weekday of the year. Most of the saving comes from on-peak demand charges. Unlike Georgia's summer-only windows, this tariff keeps Cambium's short-run increase: +3.8%, against +3.3% on Cambium's own FRCC prices. Florida's measured factors give −0.4% to +0.1%, so timing adds −1.7 to −1.1 points beyond the 1.3% losses. On Cambium's SRMER it adds +2.5 points. With energy charges only, measured timing adds −2.8 to −1.4 points. The build margin rises by 4.5–7.6% with demand charges, whichever way its clock moves an hour, and Cambium's LRMER by 0.7–0.9%. On Cambium's FRCC prices the build-margin sign depended on the clock. Dropping the fuel charge raises the saving to 50.1% and moves each CO₂ result by at most 0.4 points. Limits: the rating periods and clause rules come from the tariff sheets effective in 2026, while the charges are February 2025 values held for the year. January's charges differ by less than 1%.

**Long-run check: build margins, 2025.** Climate TRACE publishes hourly [build-margin rates](https://registry.opendata.aws/mbers-open-data/) (MBERs) by balancing authority, free and without license restrictions. A build margin is a long-run rate, so it tests Cambium's LRMER column, not SRMER. [`mbers.py`](mbers.py) scores plant E's schedules on Cambium's 2025 prices with the 2025 MBER of one balancing authority per region. Each series moves from UTC to the clock of the region's CEMS runs, Central Standard Time for MISO South and Eastern elsewhere. The pairings are Southern Company for SERTP, MISO for both MISO regions, PJM for both PJM regions, Florida Power & Light for FRCC, and NYISO and ISO-NE.

| Cambium region (MBER area) | Cambium LRMER | Build margin | Clock moved ±1 h | MBER, hours 0–5 / 10–14 / 16–21 |
|---|---:|---:|---:|---|
| SERTP (Southern Company) | +2.7% | −10.3% | −13.9% to −3.9% | 232 / 77 / 216 kg/MWh |
| MISO South (MISO) | −7.1% | −6.5% | −10.1% to −0.9% | 193 / 89 / 203 |
| MISO Central (MISO) | +1.3% | +9.6% | +4.1% to +15.3% | 191 / 88 / 186 |
| PJM East (PJM) | +1.0% | +1.0% | 0.0% to +2.7% | 296 / 217 / 287 |
| PJM West (PJM) | −0.4% | +4.2% | +2.8% to +5.8% | 296 / 217 / 287 |
| NYISO | −0.9% | +0.8% | +0.7% to +1.1% | 259 / 271 / 275 |
| ISONE | −2.1% | +0.7% | +0.3% to +1.6% | 260 / 220 / 270 |
| FRCC (Florida Power & Light) | +1.8% | −2.3% | −8.0% to +5.7% | 330 / 79 / 285 |

The two long-run series disagree in sign in five of the eight regions: SERTP, PJM West, NYISO, ISONE and FRCC. In all but FRCC the build-margin sign holds when its clock moves an hour either way. Build margins are lowest at midday in every area but NYISO, and they change steeply around sunrise and sunset. An hour's clock error therefore moves the score by up to 8 points, far more than for the CEMS factors. With 2024 MBERs every sign at the aligned clock is unchanged, but ISONE's and MISO Central's turn negative with the clock an hour later. Magnitudes move by up to 7.2 points, most in MISO Central, from +9.6% to +2.4%. Each range at one clock is at most 0.11 points wide. The Cambium LRMER values reproduce the main table. The 2025 long-run sign therefore depends on which long-run dataset is used. It also rests on the alignment of Cambium's hourly clock, which the CEMS runs assume and this check inherits. On MISO's and NYISO's observed prices, the build-margin change is −5.0% at the Indiana hub, +0.3% and −3.5% at the Louisiana and Arkansas hubs and −0.5% to +0.2% in New York. An hour's shift moves the MISO hubs by up to 5.5 points. Limits: one balancing authority stands for each region, and a build margin is not the same construct as Cambium's LRMER.

**Balancing-authority data, 2024.** [`observed_mef.py`](observed_mef.py) uses [EIA-930](https://www.eia.gov/electricity/gridmonitor/) hourly generation by fuel with EIA's 2023 U.S. average factors (2.31, 0.96 and 2.46 lb CO₂/kWh for coal, gas and petroleum; [EIA FAQ 74](https://www.eia.gov/tools/faqs/faq.php?id=74&t=11)). Neither of its two estimators can test timing:
  - **Regression on fossil output.** Storage raises CO₂ by 1.0–2.6% in all 13 mapped regions, each within 1.4 points of its extra electricity. With fuel-average factors, the slope is just the gas factor in every hour in CAISO and Florida Power & Light. It is nearly flat in NYISO.
  - **Regression on demand.** This reproduces Cambium's SRMER sign in 11 of 13 regions. But bins of 13 and 33 kg/MWh at 18:00 and 15:00 in NYISO's winter, and five negative bins, show confounding by solar, wind and imports.

## Checks

- **Optimality.** Every LP is certified without trusting the solver status. [`storage.py`](storage.py) measures primal residuals. It builds a Lagrangian lower bound from the equality duals over the variable bounds. Every cost and emissions-range solve passes this check. The largest recorded gap between cost and bound across the 324 main cost solves is 1.2 × 10⁻¹⁰ dollars.
- **Independent replay.** [`replay.py`](replay.py) is a separate heat-flow formulation solved by HiGHS's interior-point method. It reproduces the 2025 heat-pump changes to 0.1 point and the cost savings exactly in five regions. Those are MISO Central (+5.37%), FRCC (+3.24%), ISONE (+1.00%), ERCOT (−44.65%) and CAISO (−4.80%).
- **Cyclic toy.** [`toy_cyclic.py`](toy_cyclic.py) replays the first RGW 24-hour planning example, which started and ended each day empty. With a cyclic state the cost-only result is unchanged at $312.55 and 5.822 t CO₂, above gas alone (5.333 t). The 30% emissions cap is now met without gas by charging in the clean last hour for the next dirty hour. That cuts the capped cost from $615.79 to $541.21, by 12.1%. Exact arithmetic confirms both capped optima.
- **Solver tolerance.** HiGHS's default feasibility tolerance equals the check's 10⁻⁷ residual limit. One daily LP in the day-ahead variant landed just above it. A solve that fails the residual check is now repeated with 10⁻¹⁰ tolerances, and the check itself is unchanged. Rerunning MISO Central and SERTP 2025 after the change reproduced every saved value exactly. The day-ahead script also asserts that each joined schedule costs at least the full-year optimum.
- **CEMS aggregation.** No state file repeats a facility, unit, date and hour. Annual CO₂ sums are 43.1 Mt in Georgia, 48.0 in Alabama, 36.4 in Louisiana, 30.5 in Arkansas, 74.9 in Pennsylvania, 12.5 in New Jersey, 10.4 in Maryland, 2.2 in Delaware and 65.3 in Indiana. Summer gross load peaks at hours 14–19 and bottoms at hours 2–3, consistent with local standard time. New York's units emit 29.9 Mt on 67.4 TWh gross, Florida's 88.5 Mt on 200.4 TWh, New England's 25.4 Mt on 56.0 TWh and those of Ohio and West Virginia 112.7 Mt on 170.1 TWh. An hour is kept when every state's file has a row for it, whether or not a unit operated. A first version required an operating unit in every state. It kept only about half of New England's hours, because Vermont's units ran in 4,954 hours. The corrected reader reproduces the Georgia and Alabama, PJM East and MISO South results byte for byte and leaves the upper Midwest control ratios unchanged. Their summer output peaks at hours 16–19 EST, and NYISO's summer day-ahead prices peak in the hours beginning 16 and 17. In Georgia and Alabama the CEMS factor averages 528 kg/MWh in hours 0–5 and 609 in hours 16–21. The 2024 EIA-930 fuel-mix estimate for Southern Company gives 627 and 609.
- **Tariff.** June–September 2025 has 87 weekdays, less Independence Day and Labor Day, so 85 days give the 425 on-peak and 340 shoulder hours that [`tariff.py`](tariff.py) counts. By hand, the energy bill without storage is $283,307 at those counts, and the LP's energy-only saving of $31,457 is 11.1% of it, as reported. Billing each optimal schedule directly by the tariff's rules, with monthly maxima taken from the hourly load, reproduces the LP cost to the cent: $344,811.46 without storage and $296,266.38 with it. The no-storage demand charge of $61,504 equals four summer months at $23.02/kW and eight others at $7.71/kW on 400 kW.
- **FPL tariff.** April–October 2025 has 154 weekdays, less three holidays, and November–March 107, less three. At 9 and 8 on-peak hours a day that gives the 2,191 hours counted. By hand, a constant 0.4 MW costs $188,025.33 in energy and $75,648 in demand charges, 12 × 0.4 MW × $15,760, as the LP reports. The script bills every optimal schedule directly by the tariff's rules and asserts agreement with the LP cost to within one part in a million.
- **Cambium clock.** All CEMS, tariff and build-margin pairings assume Cambium's hourly series are on local standard time. [REopt.jl](https://github.com/NatLabRockies/REopt.jl/blob/master/src/core/electric_utility.jl), which uses the same endpoint, rotates whole days to align weekdays and shifts no hours. In 2030, the cheapest 5% of Cambium hours center at 10.1–11.1 h in SERTP, MISO, PJM East, FRCC and CAISO. On local standard time that is 1.2–2.6 hours before solar noon at a large city in each region (Atlanta, New Orleans, Indianapolis, Philadelphia, Miami and Los Angeles), consistent with net load bottoming in the late morning. Neither check proves the clock. The CEMS results move by at most 0.2 points per hour of shift in MISO and 1.0 point in New York, but build-margin results move by up to 8 points.
- **Inputs.** [`cambium_manifest.csv`](cambium_manifest.csv) lists the SHA-256 of all 216 hourly series retrieved on 13 December 2026 KST. The three scenario manifests list 54 series each. The fetch script checks that each reply names the requested region and has 8,760 values. A sample reply reported the GWP set [1, 29.8, 273]. [`observed_inputs.csv`](observed_inputs.csv) lists the sources, sizes and SHA-256 digests of the EIA-930, CAMPD and MBER files and the four tariff documents.

## Reproduce

Run from the repository root. The fetch, temperature and price scripts query public APIs. Downloads take about 30 minutes, and all solves about 30.

```bash
python3 projects/industrial-heat/marginal/fetch_cambium.py --cache /tmp/cambium
python3 projects/industrial-heat/marginal/temperature.py --cache /tmp/temps
python3 projects/industrial-heat/marginal/cambium_test.py --cache /tmp/cambium
python3 projects/industrial-heat/marginal/cambium_test.py --cache /tmp/cambium --years 2025 --gas 3 --out projects/industrial-heat/marginal/gas3_2025.csv
python3 projects/industrial-heat/marginal/cambium_test.py --cache /tmp/cambium --years 2025 --gas 8 --out projects/industrial-heat/marginal/gas8_2025.csv
python3 projects/industrial-heat/marginal/cambium_test.py --cache /tmp/cambium --years 2030 2035 --gas 8 --out projects/industrial-heat/marginal/gas8_2030_2035.csv
python3 projects/industrial-heat/marginal/sensitivity.py --cache /tmp/cambium --temps /tmp/temps
python3 projects/industrial-heat/marginal/summarize.py
python3 projects/industrial-heat/marginal/replay.py --cache /tmp/cambium "MISO Central" 2025 FRCC 2025
python3 projects/industrial-heat/marginal/toy_cyclic.py
python3 projects/industrial-heat/marginal/dayahead.py --cache /tmp/cambium --years 2025 2030 2035
for s in "High renewable energy cost:2030" "Low natural gas prices:2025" "High natural gas prices:2025"; do
  n=${s%%:*}; y=${s##*:}; f=$(echo "$n" | tr 'A-Z ' 'a-z_' | sed 's/renewable_energy_cost/re_cost/; s/natural_gas/ng/')
  python3 projects/industrial-heat/marginal/fetch_cambium.py --cache /tmp/cambium --scenario "$n" --years $y --metrics energy_cost_enduse srmer_co2e lrmer_co2e --threads 1 --delay 1
  python3 projects/industrial-heat/marginal/cambium_test.py --cache /tmp/cambium --scenario "$n" --years $y --rates srmer_co2e lrmer_co2e --plants E H --out projects/industrial-heat/marginal/$f.csv
done
python3 projects/industrial-heat/marginal/scenarios.py high_re_cost.csv low_ng_prices.csv high_ng_prices.csv
```

For the measured-data checks, download the files in [`observed_inputs.csv`](observed_inputs.csv) to `/tmp/obs` and compare digests. Then run:

```bash
python3 projects/industrial-heat/marginal/observed_mef.py --cache /tmp/cambium --eia /tmp/obs/EIA930_BALANCE_2024_Jan_Jun.csv /tmp/obs/EIA930_BALANCE_2024_Jul_Dec.csv
python3 projects/industrial-heat/marginal/cems_mef.py --cache /tmp/cambium --campd /tmp/obs/emissions-hourly-2025-ga.csv /tmp/obs/emissions-hourly-2025-al.csv
python3 projects/industrial-heat/marginal/cems_mef.py --cache /tmp/cambium --campd /tmp/obs/emissions-hourly-2025-{ga,al,nc,sc}.csv --out projects/industrial-heat/marginal/cems_results_sertp4.csv
python3 projects/industrial-heat/marginal/cems_mef.py --cache /tmp/cambium --campd /tmp/obs/emissions-hourly-2025-la.csv /tmp/obs/emissions-hourly-2025-ar.csv --region "MISO South" --shift --out projects/industrial-heat/marginal/cems_results_miso_south.csv
python3 projects/industrial-heat/marginal/cems_mef.py --cache /tmp/cambium --campd /tmp/obs/emissions-hourly-2025-{pa,nj,md,de}.csv --region "PJM East" --shift --out projects/industrial-heat/marginal/cems_results_pjm_east.csv
python3 projects/industrial-heat/marginal/cems_mef.py --cache /tmp/cambium --campd /tmp/obs/emissions-hourly-2025-in.csv --region "MISO Central" --shift --out projects/industrial-heat/marginal/cems_results_miso_central.csv
python3 projects/industrial-heat/marginal/cems_mef.py --cache /tmp/cambium --campd /tmp/obs/emissions-hourly-2025-fl.csv --region FRCC --shift --out projects/industrial-heat/marginal/cems_results_frcc.csv
python3 projects/industrial-heat/marginal/cems_mef.py --cache /tmp/cambium --campd /tmp/obs/emissions-hourly-2025-{ct,ma,me,nh,ri,vt}.csv --region ISONE --shift --out projects/industrial-heat/marginal/cems_results_isone.csv
python3 projects/industrial-heat/marginal/cems_mef.py --cache /tmp/cambium --campd /tmp/obs/emissions-hourly-2025-{oh,wv}.csv --region "PJM West" --shift --out projects/industrial-heat/marginal/cems_results_pjm_west.csv
for r in SERTP "PJM East" NYISO; do python3 projects/industrial-heat/marginal/cems_mef.py --cache /tmp/cambium --campd /tmp/obs/emissions-hourly-2025-{me,nh,vt,ma,ri,ct,ny,nj,pa,de,md,dc,va,wv,oh,mi,nc,sc,ga,fl}.csv --region "$r" --shift --out "projects/industrial-heat/marginal/cems_results_eastern_$(echo "$r" | tr 'A-Z ' 'a-z_').csv"; done
python3 projects/industrial-heat/marginal/cems_mef.py --cache /tmp/cambium --campd /tmp/obs/emissions-hourly-2015-ga.csv /tmp/obs/emissions-hourly-2015-al.csv --out projects/industrial-heat/marginal/cems_results_2015_sertp.csv
python3 projects/industrial-heat/marginal/cems_mef.py --cache /tmp/cambium --campd /tmp/obs/emissions-hourly-2015-in.csv --region "MISO Central" --shift --out projects/industrial-heat/marginal/cems_results_2015_miso_central.csv
python3 projects/industrial-heat/marginal/control_mro.py /tmp/obs/emissions-hourly-2010-{mn,wi,ia,ne,nd,sd}.csv
python3 projects/industrial-heat/marginal/control_mro.py /tmp/obs/emissions-hourly-2025-{mn,wi,ia,ne,nd,sd}.csv
python3 projects/industrial-heat/marginal/miso_prices.py --out /tmp/obs/miso_hubs_2025.csv
python3 projects/industrial-heat/marginal/observed_dispatch.py --prices /tmp/obs/miso_hubs_2025.csv --campd /tmp/obs/emissions-hourly-2025-la.csv /tmp/obs/emissions-hourly-2025-ar.csv --mber /tmp/obs/USA_MISO.csv
python3 projects/industrial-heat/marginal/observed_dispatch.py --prices /tmp/obs/miso_hubs_2025.csv --campd /tmp/obs/emissions-hourly-2025-in.csv --hubs INDIANA.HUB --shift 0 --mber /tmp/obs/USA_MISO.csv
python3 projects/industrial-heat/marginal/cems_mef.py --cache /tmp/cambium --campd /tmp/obs/emissions-hourly-2025-ny.csv --region NYISO --shift --out projects/industrial-heat/marginal/cems_results_nyiso.csv
python3 projects/industrial-heat/marginal/nyiso_prices.py --out /tmp/obs/nyiso_zones_2025.csv
python3 projects/industrial-heat/marginal/observed_dispatch.py --prices /tmp/obs/nyiso_zones_2025.csv --campd /tmp/obs/emissions-hourly-2025-ny.csv --hubs CAPITL N.Y.C. WEST --shift 0 --mber /tmp/obs/USA_NYISO.csv
python3 projects/industrial-heat/marginal/tariff.py --cache /tmp/cambium --campd /tmp/obs/emissions-hourly-2025-ga.csv /tmp/obs/emissions-hourly-2025-al.csv --mbers /tmp/obs
python3 projects/industrial-heat/marginal/mbers.py --cache /tmp/cambium --mbers /tmp/obs
python3 projects/industrial-heat/marginal/mbers.py --cache /tmp/cambium --mbers /tmp/obs --mber-year 2024
python3 projects/industrial-heat/marginal/tariff.py --cache /tmp/cambium --campd /tmp/obs/emissions-hourly-2025-{ga,al,nc,sc}.csv
python3 projects/industrial-heat/marginal/fpl_tariff.py --cache /tmp/cambium --campd /tmp/obs/emissions-hourly-2025-fl.csv --mbers /tmp/obs
ln -s /tmp/cambium /tmp/obs/cambium && (cd /tmp/obs && python3 "$OLDPWD/projects/industrial-heat/marginal/bins_check.py" "$OLDPWD/projects/industrial-heat/marginal")
```

The fetch script uses the endpoint and parameters that [REopt.jl](https://github.com/NatLabRockies/REopt.jl/blob/master/src/core/electric_utility.jl) uses for Cambium, without smoothing. Each region is selected by one representative city coordinate.

## What would change the answer

- **Observed prices and marginal rates.** The CEMS checks above cover all eight regions with a 2025 increase, and the MISO and NYISO checks cover three of them with observed prices. Still missing are observed PJM prices, which PJM's terms keep out of a public result (below), and a marginal series that includes storage, renewables and flows from beyond the pooled Eastern-time footprint. The Southeast has no organized wholesale market, so a customer there faces a utility tariff such as the Georgia Power one above. Other sources do not qualify as they stand:
  - **NYISO's implied rate is circular.** NYISO's public [Real-Time Implied Marginal Emission Rate](https://mis.nyiso.com/public/P-72list.htm) converts each zonal price into a heat rate, (LBMP − VOM)/fuel price, then multiplies it by 0.059 t CO₂/MMBtu. In all 3,300 five-minute rows for 11 December 2026, the implied fuel price changed only at the 10:00 gas-day boundary, apart from a few Long Island intervals. Within a zone and gas day, the rate therefore rises with price by construction. Any price-driven schedule would appear to cut CO₂.
  - **PJM's Data Miner 2 prices and five-minute marginal rates** are not used. The marginal rates come from marginal units, so they are not a price transform. As read on 13 December 2026, PJM's [Data Miner page](https://www.pjm.com/markets-and-operations/etools/data-miner-2) says its data are "for internal use only". It prohibits redistributing information contained in or derived from Data Miner without an active PJM Membership, at least Associate level. The linked [terms of use](https://www.pjm.com/-/media/DotCom/etools/edatafeed/data-license-agreement-edata-feed-data-miner-2.pdf) (PDF dated 22 September 2022, sha256 46f98056…6f45) are looser. They allow publishing derivatives of the data and forbid only non-members from republishing the data itself. Under the stricter page wording, even a published conclusion would be derived information. A PJM-based result would need a member or PJM's written permission.
  - **Climate TRACE's [MBERs](https://registry.opendata.aws/mbers-open-data/)** test the LRMER column, not SRMER. On them the 2025 long-run sign flips in five of eight regions (above).
- **Grid trajectory and gas price.** The 2030 reversal rests on Cambium 2023's build-out under federal policy as of September 2023. Three of Cambium's own scenarios test parts of this for plant E ([`scenarios.py`](scenarios.py)):
  - **High renewable and battery costs, 2030** (ATB conservative projections). Zero-price hours fall in 16 regions, by up to three-quarters, for example from 571 to 205 in SERTP. Storage still lowers SRMER and LRMER in all 18 regions, by 5.4–51.8% and 0.4–15.0%.
  - **Low natural gas prices, 2025** (AEO2023 high oil and gas resource). SRMER increases fall from eight regions to four: MISO Central +0.4%, MISO South +0.9%, PJM East +0.2% and SERTP +2.3%. FRCC, ISONE, NYISO and PJM West turn to reductions. LRMER rises in FRCC, MISO Central, MISO North and Northern Grid West.
  - **High natural gas prices, 2025** (AEO2023 low oil and gas resource). SRMER rises in nine regions, by +0.2% in Northern Grid West to +17.9% in SERTP. MISO South, PJM East, MISO Central, NYISO and ISONE rise by 10.7–16.5%.
  - The 2025 increase therefore depends on the relative price of gas and coal in the model. The measured night factors above are lower than Cambium's, and the positive control shows the regression would register a coal night margin.
  - Cambium 2023 predates later changes to federal tax credits. None of these scenarios is a forecast of today's policy.
- **Tariff and site.** Two retail tariffs are modeled, Georgia Power's TOU-GSD-17 and FPL's GSLDT-1 above. A tariff priced on summer afternoons alone cuts Cambium's increase to +0.7%, while year-round weekday windows keep it at +3.8%. Measured factors give at most +0.2% on both. Other utilities' windows, real-time pricing tariffs and process temperature limits are not modeled. No public archive of Georgia Power's 2025 real-time prices was found. Nor are equipment curves, available capacity and backup rules. The gas factor uses Cambium's power-plant upstream values, while industrial delivery can add distribution leakage.
- **Accounting choice.** The sign changes between SRMER, LRMER and AER. Choose the metric according to the claim before running the dispatch. Cambium suggests LRMER, or an SRMER-to-LRMER blend, for long-lived interventions.

[Back to industrial heat](../README.md) · [RGW projects](../../GLOBAL.md)
