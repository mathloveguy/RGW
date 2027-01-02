# Korea's coal exit: the dates are set by period, the tonnes are not

Work of 2 January 2027, before the draft of the 12th Basic Plan for electricity appeared. AI calculation with separate AI checks ([recomputation](CHECK.md), [source audit](AUDIT.md)). No expert review, no contact with anyone.

## Answer

On 16 December 2026 the Korean government published a roadmap that plans to end commercial operation of all 60 coal units (39.5 GW) by 2040, keeping up to nine as an emergency reserve. We found no sign that it is legally binding. It gives closing periods. We found no yearly limit on how much coal the remaining plants may burn. A yearly emissions path for the whole power sector exists since 2023, but it covers all fuels and does not hold back any plant.

**For several years, the closing dates alone would not force coal use down.** The plants still open could make as much electricity as the whole fleet made in 2025 until about 2035, if they ran at the rate the fleet reached in 2018 (74%). At a highest rate of 60%, or with 16 units idle every winter, that holds until about 2029 or 2031.

Four ways to run the same roadmap. These are illustrations, not forecasts or bounds.

| Same closing dates, coal plants run... | Coal CO2, 2027-2040 | Range of inputs |
|---|---:|---:|
| at 2025 output for as long as a 74% rate allows | 1,795 Mt | 1,559-2,046 |
| at the 2025 running rate (49%) | 1,370 Mt | 1,310-1,567 |
| less each year, reaching 30% in 2036 (the ministry's reported expectation is below 30%) | 1,049 Mt | 851-1,152 |
| on a yearly path that meets the weaker end of the 2035 target | 873 Mt | 840-969 |

Ranges combine low and high values in [inputs.csv](inputs.csv). They are not probabilities.

The gap between the first and last row is about 920 Mt, or six years of Korea's coal-plant emissions in 2025. What decides where Korea lands is fuel prices, the carbon price, how fast clean supply grows, and rules that are not yet written.

## Why this matters now

The roadmap leaves the date and replacement of each unit to the 12th Basic Plan. The minister has promised a draft for early to mid January 2027. An environmental assessment and a public hearing must follow before the plan is confirmed ([status and routes for comment](STATUS.md)).

2026 showed that output and closing dates can come apart:

- Coal plants made 155.9 TWh in January-October, 11.1% more than a year earlier, after a Middle East conflict raised gas prices and nuclear output fell.
- The 80% limit on coal plants during the winter dust season was lifted early, on 16 March. It is back this winter.
- Three units due to close in 2026 were extended to 2027 and 2028.

The reverse also happened earlier. Between 2018 and 2025 coal capacity rose from 36.9 to 41.3 GW while coal output fell from 239 to 171 TWh. Output did not simply follow capacity.

## The 2030 target bites first

The 2023 national plan gives the power sector 145.9 Mt in 2030. After the 11th plan's gas output (161 TWh) and 5-15 Mt for other plants (assumed), 83 to 95 TWh of coal fits. The 11th plan itself counts on 110.5 TWh. With 32 GW of coal open that year, these are running rates of **29-33% and 39%**. The fleet ran at 49% in 2025 and is heading for about 54% in 2026.

So a rate that reaches 30% only after 2035 comes too late for 2030. A straight line from the 2025 rate in 2026 to 30% in 2036 would still be at 42% in 2030.

The sector path for 2026 is 211.8 Mt. Our rough total for 2026 is 229 Mt ([rough_2026.csv](results/rough_2026.csv)). Sector definitions may differ, so this is a question for the official yearly check, not proof of a miss. The climate law asks for an extra reduction plan when a sector misses its yearly target ([audit, item 14](AUDIT.md)).

## "Below 30%" may not be enough for the 2035 target

Press reports say the ministry expects coal plants to run below 30% of capacity after 2035. The national target for 2035 allows the whole power sector 70.0 to 88.3 Mt (reported as a net figure). About 26 GW of coal would still be open that year.

| Gas output in 2035 | Running rate left for coal (88.3 Mt) | (70.0 Mt) | Power sector if coal runs at 30% |
|---|---:|---:|---:|
| 74 TWh (the 11th plan's figure for 2038) | 28% | 19% | 92 Mt |
| 107 TWh (straight line between the 11th plan's 2030 and 2038) | 22% | 13% | 104 Mt |
| 161 TWh (the 11th plan's figure for 2030, and about the 2025 level) | 11% | 2% | 125 Mt |

The table sets aside 5 Mt for oil, waste and other plants (assumed). At a 30% rate even the weaker target is met only if gas falls to about 74 TWh and the other plants emit under 2 Mt. A government scenario from 2025 put coal at 42-50 TWh in 2035, close to the middle row. The 12th plan's gas figure is not published, and its demand forecast is higher than the 11th plan's.

Holding coal down without more clean supply would push output to gas. To meet the weaker 2035 target with gas on the middle row, other supply would have to grow by about 29 TWh a year from 2025 to 2035. Nuclear and renewables together grew by about 11 TWh a year from 2020 to 2025.

## What each choice moves

CO2 avoided in 2027-2040, in Mt, if clean supply replaces the coal. If gas replaces it, the saving is about 55% of the figure, before methane leaks.

| Choice | Plants hold 2025 output | 2025 rate | Falling to 30% |
|---|---:|---:|---:|
| Yearly path in line with the 2035 target, kept | 922 | 498 | 176 (51-185) |
| All 21 newer units close three years earlier | 312 | 208 | 127 (82-133) |
| The 39 older units close one year earlier | 40 | 71 | 54 |
| The first 23 units close two years late | 0 | -80 | -67 |

With central inputs the yearly path moves the most in every column. If plants already run as little as the ministry expects, closing the newer units sooner can matter as much. Closing the older units sooner moves least, because the newer plants have room to run more.

**The reserve.** Nine units (8.9 GW) may stay after 2040. At 100 hours a year they would emit 0.7 Mt a year, at 1,000 hours 7.5 Mt, and at a 30% running rate 20 Mt. No hour or tonne limit has been published. The special act leaves the rules to a decree. One local paper reports that the plan also foresees periodic running in July-September ([status](STATUS.md)). Full output through all of those three months would emit about 17 Mt, so "reserve" alone does not mean low use.

## Would a limit survive the next gas shock?

A bare number runs a real risk of being suspended. The Netherlands, Japan and Korea each lifted a limit on running coal plants when gas ran short. The Dutch one was a statute. Korea's own winter limits of 2022-23 were kept, at least on paper. Closures already carried out held. A release rule with a size set beforehand has weak to moderate support. The evidence is a handful of unlike cases ([LIMITS.md](../LIMITS.md)).

## Would a yearly limit weaken supply at the peak?

A yearly limit caps energy, not the number of plants available on a given evening. This table asks how long every open coal unit could run at full output if the year's allowance were spent only in December-February and July-August (152 days, our choice of peak months).

| Yearly limit that fits the | Coal open | Coal allowed | Full output, all units, on each of the 152 days |
|---|---:|---:|---:|
| 2030 target | 32 GW | 83-95 TWh | 17-19 hours |
| 2035 target, weaker end, 107 TWh of gas | 26 GW | 51 TWh | 13 hours |
| 2035 target, stricter end, 107 TWh of gas | 26 GW | 29 TWh | 7 hours |

If every open unit were available and no coal ran in the other seven months, a yearly limit would leave room for winter and summer evenings in 2030, and much less at the stricter end in 2035. Two things count against it. Other supply would have to cover the remaining months without coal. And running hardest in winter collides with the fine-dust scheme, which this winter (December 2026 to March 2027) shuts at least 15 public units. This table was added after the separate checks. It is division, not a reliability test: it ignores outages, start-up times, minimum output and grid limits ([peak_months.csv](results/peak_months.csv)).

## What the evidence supports asking for

1. Publish yearly coal and gas output and CO2 for 2027-2040 beside the closing dates, and show that 2030 and 2035 fit the national target. This is cheap and makes every other choice checkable.
2. If the path becomes a limit, set it in yearly tonnes or TWh so that operators choose the hours, and decide beforehand what releases it, by how much, and whether the excess comes off later years.
3. Give each of the first 23 units a last date, not only "when the replacement starts".
4. Set a yearly hour or tonne limit and an end date for the reserve, and keep it out of normal sales.
5. Treat gas conversions already built separately from those not yet contracted. No public unit-by-unit reliability test was found for any of them ([replacement evidence](REPLACEMENTS.md)).

## Strongest arguments against

- **Security and cost.** In 2026 more coal was the answer to scarce, expensive gas. In September coal cost 94 won per kWh with carbon and gas 162. Moving output to gas then would have cost about 149,000 won per tonne avoided, about five times the allowance price.
- **The market may do the job.** The auctioned share of allowances rises from 15% in 2026 to 50% in 2030, and renewables are growing. Coal output fell from 2018 to 2024 with only voluntary and seasonal limits. The voluntary April-November cap for public plants began in 2021, was suspended in 2022 and ended in 2024.
- **The 2035 target may already be the limit.** The yearly sector path to 2030 already exists and a miss calls for an extra plan. If that path is extended and enforced, a separate coal limit adds less.
- **The carbon market may offset part of it.** Allowances that coal plants do not use can be used elsewhere unless the cap is tightened.
- **The highest row is unlikely.** It needs 74% from every plant, while private east-coast plants were reported in 2026 to run at 20-30%, later at just over 30%, behind a power line due in June 2027.

## Limits of this work

This is arithmetic on averages, not a simulation of the power market. It does not test reliability, regional grids or cost. Emission factors are 2020-2022 averages. With them the 11th plan's own 2030 figures come out 13-23 Mt above its target, so the plan must assume something cleaner, such as co-firing; our 29-33% may be too strict by that much. The target is a net figure, and removals, carbon capture and co-firing are ignored. The roadmap names no units in the reports we read, so groups were assigned by age. Nineteen of the 39 older units have no published date and use the end of their 30-year life, or end-2027 for three that are already older. The ministry's 30% figure is known only from press reports. 2026 output is likely to be about 186 TWh; at that level the 74% case would hold only until about 2031.

## Reproduce

`python3 model.py` (standard library, under a second) reads [units.csv](units.csv) and [inputs.csv](inputs.csv) and writes [results/](results/). Sources: [status](sources_status.csv), [operation](operation.csv), [replacements](sources_replacements.csv).

## Next step

Read the 12th plan's draft when it appears (promised for early to mid January). Look first for yearly coal TWh, gas TWh in 2030 and 2035, unit dates, and the reserve's hour limit. Put its figures into `inputs.csv` and `units.csv`, rerun, and compare 2030 with 145.9 Mt and 2035 with 70.0-88.3 Mt. Also read the official check of the 2025 and 2026 sector targets.
