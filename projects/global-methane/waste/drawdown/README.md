# Does restoring drainage recover more methane?

**Test maintenance savings first. Budget no incremental methane revenue from a water-level alarm alone.** At Emerald Park, Wisconsin, methane flow rose both in absolute terms and relative to three stable peers after 23 of 54 large drawdowns (43%). This also happened in 334 of 873 stable intervals (38%). Large refills gave the opposite of the expected median response. These comparisons overlap and come from one site.

| Change in liquid height | Gas pairs | With 3 peers | Median ΔCH₄, scfm | Median ΔCH₄ less peer change | Both positive | Both negative |
|---|---:|---:|---:|---:|---:|---:|
| Fall ≥20 ft | 54 | 54 | 0.00 | +1.16 | 23 | 18 |
| Rise ≥20 ft | 52 | 50 | +2.66 | +3.69 | 25 | 17 |
| Stable, absolute change <5 ft | 886 | 873 | 0.00 | 0.00 | 334 | 341 |

Only 49 of 54 large drawdowns had positive recorded pumping in the ending month. Using gas readings within 14 days of each liquid reading instead, 19/40 large drawdowns and 205/523 stable intervals had both increases. In 2023, 60 valid observations across 13 wells showed at least half the screen submerged. Of nine matched drops across that threshold, two had both increases. The [full results](matched.csv) include a 10 ft sensitivity and annual splits. The thresholds are exploratory.

## Which events merit review?

In [2022, pp. 126–147](https://cms3.revize.com/revize/muskegowi/Migration/Documents/Departments/Public%20Works/Refuse%20and%20Recycling/Emerald%20Park%20Landfill/End%20of%20Year%20Reports/EPL_Annual%20Report%202022.pdf#page=126) the operator marked pumps inoperable 55 times at 15 wells. These are repeated observations. **38 cited force main pressure** across 11 wells, including eight in July and nine in December. Check shared discharge constraints before attributing each alert to a failed pump. Seventeen of the 55 rows also show positive monthly gallons. The status at inspection and the counter interval describe different periods.

Of 52 flags with usable levels, 28 were followed by another flag in the next calendar month, 13 lacked a usable next month within the year, and 11 had no next flag and positive gallons. Only three of those 11 combined falling water with both methane increases, one of six pressure cases and two of five others. The narrower gas timing leaves two of nine. A disappearing flag cannot establish a repair date.

One [documented float pump replacement on 30 March 2022, note 5](https://cms3.revize.com/revize/muskegowi/Migration/Documents/Departments/Public%20Works/Refuse%20and%20Recycling/Emerald%20Park%20Landfill/End%20of%20Year%20Reports/EPL_Annual%20Report%202021.pdf#page=305) illustrates the danger. On 16 March and 29 April liquid heights were 114.3 and 79.3 ft. Methane rose from 36.61 to 70.74 scfm between 2 March and 4 May. Yet at that same well the pump was flagged inoperable with zero recorded gallons on 30 June and 25 July, water rose 6.6 ft and methane rose again from 34.59 to 59.51 scfm between 2 June and 1 August. See [gas p. 103](https://cms3.revize.com/revize/muskegowi/Migration/Documents/Departments/Public%20Works/Refuse%20and%20Recycling/Emerald%20Park%20Landfill/End%20of%20Year%20Reports/EPL_Annual%20Report%202022.pdf#page=103) and liquid p. 138. Valve adjustments, variable vacuum and neighboring wells complicate attribution.

**Pilot decision.** Compare flags against the usual maintenance queue in shadow mode. Require time-stamped work orders, discharge pressure, actual pumping and metered labor or energy savings. Exclude already planned repairs. Test sustained total header gain, paid outlet delivery and [whole-site emissions](../validation/) separately. The records establish none of those outcomes.

## Audit and reproduction

| Year | Labeled lines | Absent or invalid date | Missing or unusable reading | Depth check failed | Multiple valid rows in month, all removed | Retained / wells | Adjacent / eligible / gas pairs |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2021 | 599 | 34 | 4 | 39 | 0 | 522 / 57 | 425 / 374 / 373 |
| 2022 | 714 | 22 | 35 | 38 | 0 | 619 / 62 | 527 / 518 / 509 |
| 2023 | 691 | 0 | 2 | 7 | 10 | 672 / 59 | 590 / 553 / 518 |

- Read liquid tables on PDF pages 242–260, 126–147 and [114–125](https://cms3.revize.com/revize/muskegowi/Departments/Landfill/Reports/2023/EPL_Annual%20Report%202023.pdf#page=114) respectively. Include blank labeled lines in the starting count. Allow a trailing date hyphen, reject malformed dates, explicit obstructions and missing measurements. Require nonnegative depth to water and liquid height summing to total depth within 0.11 ft. The 2023 gallons table on pp. 126–130 lacks 13 retained well-months. Missing gallons remain blank. Keep revision suffixes after dropping site and well prefixes. Reject ambiguous label matches.
- Compare consecutive months within year, 14–46 days apart with ≤1 ft total depth change. Use the last initial gas reading strictly before the first liquid date and first strictly after the second, each within 35 days. Gas can cross New Year. These 1,400 brackets can include multiple interventions. Median gas span for large drawdowns was 58 days. The alternative uses nearest dates within 14 days, including same day, earlier timestamp on ties, with distinct increasing gas dates.
- Multiply gas scfm by methane fraction before differencing. Match three other wells with the same two liquid months **and** the same gas endpoint months, stable liquid heights and no recorded stuck, pulled or inoperable pump at either end. Rank by absolute initial methane flow gap then normalized label. Subtract their median change. Apply the same leave-one-out comparison to stable wells. Summaries after the gas pair count require all three peers. Zero counts as neither sign. No independence, randomized assignment or annualization assumed.

Run the four download commands under [triage reproduction](../triage/README.md#reproduce) to populate `$work`. From this directory, with Python 3.10+ and Poppler, run

```sh
python3 -B paired.py "$work" "$work/local-pairs.csv" > "$work/aggregate.csv"
diff matched.csv "$work/aggregate.csv"
```

The [script](paired.py) uses the sibling gas extractor to verify all four report hashes. It prints exclusions to stderr. Omit the second argument to skip the new local detail file. Keep identifiers and source records local.
