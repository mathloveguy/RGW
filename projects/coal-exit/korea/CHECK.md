# Independent recomputation and challenge (2 January 2027)

AI check, script written blind from the input CSVs. No new sources.

## Faults first

1. "Dates alone leave 870 to 1,800 Mt" is unsupported. Dates set no floor. 867 Mt is an imposed target path. 1,795 Mt assumes a cap at 2025 output; without it the same dates allow about 2,060 Mt at 74% and 2,230 Mt at 80%.
2. "Until about 2035" needs 73.8% in 2035 against an assumed 74%, a past annual rate, not a physical ceiling.
3. "At 30% the target is missed in every row": with 78 TWh gas and zero other emissions (the low input), the sector is 88.0 Mt, under 88.3.
4. "The limit moves the most in every column" holds centrally only: in the ministry column its low end (55 Mt) is below that of closing the 21 newer units (82 Mt).
5. The model closes two units in 2027; the government is reported to say seven (CL05).
6. README has an unfinished sentence ("Nineteen dates..."); `closing_dates.csv` marks 20 as published.

## Agreement and differences

With the model's conventions, my script gives totals of 1,795 / 1,377 / 1,055 / 867 Mt (model: 1,795 / 1,376 / 1,054 / 867). The 2035 running rates (28%, 22%, 11%) agree.

Blind differences above 2%, all from conventions:

| Item | Blind | Model | Cause |
|---|---:|---:|---|
| GW 2027; 2028 | 37.6; 36.5 | 38.8; 38.1 | Model keeps three over-age units without dates to end-2028 |
| GW 2038 | 21.6 | 19.1 | I used published 2038 dates for group B; model clips them to end-2037 |
| Falling-rate path | 1,032 | 1,054 | I started from 2025, the model from 2026 |

## Variants (blind convention, central inputs, Mt for 2027-2040)

"Last year" is the last year 170.8 TWh is possible.

| Variant | Last year | Max output | Same rate | Falling rate |
|---|---:|---:|---:|---:|
| Base | 2035 | 1,809 | 1,376 | 1,032 |
| East coast 30% to mid-2027 or to 2030 | 2035 | 1,809 | 1,376 | 1,032 |
| Private east-coast plants 30% throughout | 2031 | 1,688 | - | - |
| All east-coast plants 30% throughout | 2030 | 1,634 | 1,376 | 1,032 |
| 16 units idle every winter | 2031 | 1,712 | 1,376 | 1,032 |
| 60% ceiling | 2029 | 1,620 | 1,376 | 1,032 |
| 80% ceiling | 2037 | 1,838 | 1,376 | 1,032 |
| Group A two years late | 2035 | 1,809 | 1,456 | 1,097 |
| Group C closes at start of year | 2035 | 1,705 | 1,307 | 990 |

"Private" is Anin, Blue and Bukpyeong; "all" adds Samcheok Green and Donghae. Which units the line limits was not checked.

Target path under other cases: 949 Mt (gas 78 TWh), 739 (70 Mt target), 729 (gas 161 TWh), 601 (both tight).

## Bases

- The 2035 target is reported **net** (RU10); removals, capture and co-firing are ignored.
- 170.8 TWh (all coal, KEPCO basis) is divided by 39.51 GW, while KPX counts 41.27 GW. Part of the gap is Taean 1 (closed end-2025). Using 41.27 GW lowers the rate to 47% and the same-rate total by about 4%.
- 2026 output is estimated higher (186.4 TWh). At that level the last year is 2031. Write "2025 output", not "today's output".

## Survives every variant

2025 output stays possible through at least 2028, even with a 60% ceiling and the east-coast cap to 2030. The falling-rate and target paths are well below the maximum path. A 30% rate misses the 70 Mt end of the target.

## Safe wording

"If plants can run at 74%, as in 2018, the roadmap's closing periods still allow 2025-level coal output until about 2035; with a 60% ceiling, only until about 2029. Illustrative cumulative paths range from about 870 Mt (meeting the weaker 2035 target) to about 1,800 Mt (holding 2025 output while capacity allows). These are not bounds."

Unsafe: "dates alone leave between 870 and 1,800 Mt"; "physical ceiling"; "missed in every case".

## What changed after this check

Added by the session that ran the study. The README no longer calls the paths bounds, no longer says "physical ceiling", "every row" or "every column", and now leads with the 60% and winter variants too. Three over-age units now close at the end of 2027 instead of 2028, which moves the same-rate path from 1,376 to 1,370 Mt and the falling-rate path from 1,054 to 1,049 Mt. `model.py` now writes a table of ceilings ([ceilings.csv](results/ceilings.csv)). Group B units with 2038 dates stay clipped to the roadmap's end-2037 window. After the source audit, draft 11th-plan gas figures were replaced with the final ones, which moves the target path from 867 to 873 Mt and the 2035 running rates by up to one point, and a 2030 test was added. The figures in the tables above are from before these changes.
