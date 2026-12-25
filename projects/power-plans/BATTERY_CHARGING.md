# Do grid batteries cut carbon dioxide today?

25 December 2026. AI analysis of public hourly data, without independent review. Nothing has been sent to any utility or regulator.

**In California, probably yes. In Texas, probably little or not at all.** The clock is not the main reason. Batteries in both places charge mostly on sunny hours and discharge in the evening. But when a battery charges, another power plant usually has to run harder, at noon as well as at night. In Texas about four-fifths of that extra power is gas and most of the rest is coal. The energy lost in the battery then adds a little CO₂. On these two grids, a battery cuts CO₂ today mainly by soaking up wind or solar power that would have been thrown away.

**The test is how much of the charging is power that would have been wasted.** In Texas it takes about 21–23% to break even. Our best stand-in finds 5–18%. In California it takes 15–20%, and the same stand-in finds 41–81%.

This is the effect of using today's batteries a little more, on today's grid. It does not count the solar farms or avoided gas plants that batteries may make possible later.

## What was measured

October 2025 to September 2026. "Added" and "avoided" are model results, fitted to measured smokestack CO₂. They assume that no wasted wind or solar was used.

| Area | Charging in sunny hours | Charging 9 p.m.–6 a.m. | CO₂ added by charging, kg per MWh delivered | CO₂ avoided by discharging | Net rise | Net rise, second method | Wasted power needed to break even |
|---|---:|---:|---:|---:|---:|---:|---:|
| California (CAISO) | 96% | 3% | 378 | 322 | **57** | 59 | 15–20% |
| Texas (ERCOT) | 74% | 22% | 584 | 462 | **122** | 137 | 21–23% |
| Arizona Public Service | 94% | 1% | 476 | 399 | **76** | 233 | 16–55% |
| Salt River Project | 82% | 7% | 518 | 380 | **138** | 256 | 27–57% |
| PNM (New Mexico) | 97% | 1% | 467 | 387 | **80** | 229 | 17–55% |
| Tucson Electric | 90% | 2% | 488 | 386 | **102** | 226 | 21–52% |
| MISO (Midwest and South) | 38% | 58% | 738 | 611 | **127** | 184 | 17–24% |

"Sunny" means solar output above half of that day's peak. The first method compares each hour with the same hour a day earlier, the second with the hour before.

**With both methods, credit for wasted power changes the sign in California but not in Texas.**

| | No wasted power used | Fewer surplus hours | More surplus hours |
|---|---:|---:|---:|
| California: share of charging | 0% | 41% | 81% |
| California: net change, kg per MWh delivered | +57 to +59 | **−53 to −99** | **−178 to −250** |
| Texas: share of charging | 0% | 5% | 18% |
| Texas: net change, kg per MWh delivered | +122 to +137 | **+91 to +106** | **+16 to +30** |

We had no hourly record of waste for these 12 months. We used the number of surplus hours found for 2025 ([California](../industrial-heat/marginal/README.md), [Texas](../industrial-heat/marginal/ERCOT.md)) and assumed they were the hours when wind, solar and nuclear came closest to meeting demand. For California that is 1,030 hours of system-wide curtailment, or 2,394 hours with any. For Texas it is 140 hours with prices at or below zero at all four hubs, or 681 at the West hub.

## What would fix it

- **Moving Texas's night charging to ordinary sunny hours would change almost nothing.** Charging adds 477 kg per MWh at night and 490 in sunny hours.
- **Moving it into hours when wind or solar is being wasted would about cancel the rise.** Night charging is 22% of the total, close to the break-even share.
- **Coal is part of the Texas problem.** Coal plants supplied about 0.18 MWh of each extra MWh charged but gave back only 0.09 of each MWh discharged. The second method shows a smaller gap, 0.23 against 0.18.
- **MISO is the exception on timing.** Its batteries do 58% of their charging at night. Whether midday charging would help is unclear: the first method finds the same rate by day and night (638 and 637 kg per MWh), the second finds night dirtier (725 against 595). The fleet is small, at 1.2 GW.

## What this means for a utility plan

A plan that treats charging power as free solar would claim a cut of about 460 kg per MWh in Texas. Using the average power mix gives a cut of about 27 kg. The marginal measurement gives a rise of 122 before any credit for wasted power. Three questions separate them:

1. In which hours will the battery charge, and which plant serves that load?
2. What share of the charging would otherwise have been curtailed at that location?
3. Is the CO₂ claim about running the battery, or about the solar and gas plants that will or will not be built because of it?

## How sure is this?

- **A separate check agrees on Texas and California.** We let smokestacks respond to charging and discharging directly, instead of through other changes in demand. With no wasted power used, that gives a rise of 73–108 kg in Texas and 10–53 in California. With the 681-hour credit, Texas falls between no change and a cut of 30.
- **A second AI session made its own quick estimate for Texas.** It found a rise of 131 kg with the first method and 66 with the second, against 122 and 137 here. The direction agrees. The size depends on the model.
- **Other fits tell the same story.** Using only the 12 reported months moves the Texas rise to 129–141 kg. Using only data since 20 December 2025, or measuring California's need for power from its generation and imports instead of its demand, puts California between 5 and 50.
- **The Southwest is not settled.** The two methods differ by a factor of about two to three, because hydropower and imports blur the evening response. The direct check gives a rise of 160–270 kg for the region. We have no curtailment data for these utilities.
- **Sampling error is small next to these choices.** The 95% range for the first method is 116–129 kg in Texas and 21–85 in California.
- **The weakest point is the stand-in for wasted power.** If Texas batteries had done their 681 heaviest hours of charging entirely on surplus power, that would be 40% of the total and enough for a cut. Batteries behind a congested line in West Texas may do better than the state as a whole.
- **Removing the whole fleet is a different question.** Without any batteries there would be more surplus hours, so the average battery probably does better than the next one.
- **Batteries lose energy.** We used the efficiency in EIA's plant records: 83% in Texas and 87% in California. The hourly data show 78% and 86%. The lower figure would raise the Texas result to 161 kg. Salt River's two figures run the other way: 82% in plant records and 87% in the hourly data.
- **Only smokestack CO₂ is counted.** Methane leaks, other pollutants and very small plants are not. Some of the response is hydropower, which has to be made up at another time.

## Which hourly battery data can be used

The areas in the table, with Imperial Irrigation District, hold 79% of US battery capacity. Labels in EIA's hourly data ([Form 930](https://www.eia.gov/electricity/gridmonitor/)) need care:

- **California** reports no battery column. Its batteries are in "other", where charging shows as negative.
- **Texas** (until 15 December 2025) and **Arizona Public Service** put charging under "unknown energy storage" and discharging under "battery storage".
- **Public Service Company of Colorado cannot be used.** Its battery column reaches 1,372 MW, but it has 564 MW of batteries. It shows 2,176 GWh discharged from January to early December 2026, against 283 GWh through August in plant records.
- **NV Energy, New England and the Southwest Power Pool** report discharging but no charging. Florida Power & Light's record is patchy. PJM, New York and PacifiCorp's eastern area report nothing in the battery column.
- **Portland General and Idaho Power** report both. We left them out because we expected hydropower to blur the result, as it does in the Southwest. We did not test this.

**Do not use California's hourly gas column before 16 December 2025.** It [counted battery charging as gas](../grid-computation/hourly-fuel-labels/CALIFORNIA_GAS.md), which put midday gas at about three times the smokestack figure. We did not use it. California's hourly output and demand are also stamped one hour late until 1 December 2025, which we corrected. Its demand figure includes battery charging, unlike Texas's, and we allowed for that.

## How it was calculated

- **Battery use:** hourly net output from Form 930. Charging and discharging within the same hour cancel out.
- **CO₂:** hourly smokestack measurements from EPA for January 2025 to September 2026, summed by grid area. For California and the Southwest we used stacks across the whole western grid, so imports count.
- **Response:** for each season and three-hour block, a regression of the change in CO₂ on the change in demand left after wind, solar, nuclear and batteries. For areas in the western and eastern grids, changes in the rest of the grid are held constant.
- **Result:** each hour's rate times that hour's charging or discharging. The rise is the charging rate divided by efficiency, minus the discharging rate.
- **In Texas the parts add up.** Gas and coal together supply 0.99 MWh of each extra MWh charged.

The regression describes what usually happened when demand changed. It does not prove what each battery caused.

## What would change this

Hourly curtailment for 2026, by location, matched with where each battery sits. California's grid operator publishes a yearly workbook, and Texas releases plant-level data after 60 days. With these, the share of charging that used wasted power could be measured instead of approximated.

All results are in [battery_charging.csv](battery_charging.csv), where a positive `net_cut` is a cut. To rebuild it, run [`battery_charging.py`](battery_charging.py):

```bash
python battery_charging.py CACHE_DIR battery_charging.csv
```
