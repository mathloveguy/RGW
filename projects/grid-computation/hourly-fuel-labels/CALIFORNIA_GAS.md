# EIA's hourly data counted battery charging as gas power in California

25 December 2026. AI check of public data, without independent review. Nothing has been sent to EIA or anyone else.

**Until 15 December 2025, EIA's hourly gas figure for California's main grid (`CISO`) was far too high, mostly at midday.** When batteries charged, reported gas rose by about the same amount. From 1 January to 15 December 2025, reported gas averaged 11.1 GW between 10 a.m. and 2 p.m. Smokestack records show 3.3 GW. On 16 December the error stopped. The earlier hours have not been corrected in the copy we read.

**Do not compare this gas column across that date, or use it for midday gas before it.** From January to November 2025 it adds up to 73.3 TWh. Monthly fuel reports from the same grid's plants show 53.3 TWh. Comparing 2025 with 2026 would show gas use collapsing at midday when most of the drop is a change in the books.

## Evidence

| Period | Rise in reported gas per MWh of battery charging | Midday gas reported, GW | Midday gas at smokestacks, GW |
|---|---:|---:|---:|
| 2022, July–December | 1.12 ± 0.03 | 9.9 | 6.6 |
| 2023, January–June | 0.95 ± 0.03 | 6.6 | 2.9 |
| 2023, July–December | 0.91 ± 0.02 | 10.3 | 5.9 |
| 2024 | 1.02 ± 0.01 | 9.7 | 3.9 |
| 2025, to 15 December | 1.07 ± 0.01 | 11.1 | 3.3 |
| 16 December 2025 to September 2026 | −0.02 ± 0.00 | 3.4 | 2.9 |

A correct gas column would score near zero in the second column.

**The change is visible from one day to the next.** Averages for 11 a.m.–3 p.m., in GW:

| | Reported gas | Smokestacks | Battery charging | Total generation | Demand |
|---|---:|---:|---:|---:|---:|
| 15 December 2025 | 13.1 | 4.3 | 7.2 | 21.9 | 30.2 |
| 16 December 2025 | 4.2 | 3.5 | 7.3 | 13.1 | 30.1 |

**Monthly fuel reports agree with the smokestacks.** Annual gas output, in TWh:

| | EIA hourly | EIA monthly fuel reports | Difference | Battery charging |
|---|---:|---:|---:|---:|
| 2021 | 79.0 | 79.2 | −0.1 | 1.2 |
| 2022 | 82.7 | 79.1 | 3.6 | 3.2 |
| 2023 | 87.7 | 77.7 | 10.1 | 5.6 |
| 2024 | 85.1 | 69.2 | 15.8 | 10.2 |
| January–November 2025 | 73.3 | 53.3 | 20.0 | 13.7 |
| January–August 2026 | 27.8 | 30.0 | −2.1 | 12.1 |

The totals drift apart from about June 2022, as California's battery fleet grew.

## Likely cause

**Gas appears to have been the number that made the books balance.** Until 15 December 2025 the fuels added up to demand plus exports. That demand figure already includes the power batteries draw. Subtracting charging again among the fuels, as a negative number under "other", left a gap, and gas rose by the same amount. Since 16 December, total generation has fallen short of demand plus exports by 6–9 GW at midday, close to the amount going into batteries.

This explains the pattern, but we have no statement from EIA or the grid operator. We do not know which of them made the change. Texas's batteries were also relabeled in EIA's data on 15 December 2025, which points toward EIA.

**Texas does not have this error.** The same test on its gas and coal columns scores −0.03 before the change and −0.04 after. Arizona Public Service and PNM also score near zero. Salt River Project scores 0.48 before and 0.28 after, which we cannot explain. The test does not work for the Midwest, where batteries are too small a share. These checks were run once and are not in the script.

**Charging is not the whole error.** Plant reports show batteries drew 13.7 TWh in January–November 2025, about two-thirds of the 20.0 TWh excess. Another 1–3 GW, present at night too, also disappeared on 16 December. We do not know what it was. Subtracting charging from reported gas therefore improves the old figures but does not repair them.

## What to do

- **For gas output before 16 December 2025,** use EPA's hourly smokestack data or EIA's monthly fuel reports.
- **For total generation,** note that the midday total dropped by about 8 GW overnight because charging is now subtracted. That is also a break in the series.
- **Batteries** are still inside "other". There is no separate California battery column.

**In this repository,** one early table used the gas column: the California row of the 2024 [hourly factors from grid-operator data](../../industrial-heat/marginal/README.md). That note had already ruled out both of its methods for testing timing, and the row now carries a warning. Later California results use smokestack data. The [battery note](../../power-plans/BATTERY_CHARGING.md) does not use this column.

## Is this new?

Partly known. Web search summaries say that EIA warns California's gas data before December 2023 are not comparable with later data, because the operator changed its method. They also say Grid Status publishes an adjusted gas series, and that one unreviewed GitHub post reports a midday gas excess for 2023–2025. We found no notice of the December 2025 change. We could not open EIA's own pages from this session.

## Limits

- Hourly charging is inferred from negative "other" output, assuming 300 MW of other sources. The yearly charging totals come from plant reports.
- Smokestack data leave out small plants and measure output before each plant's own use. Monthly fuel reports cover all plants, and are the better check on totals.
- We did not check what any emissions tracker publishes for California.
- EPA hourly data end on 30 September 2026. Monthly reports end in August.
- California's hourly labels ran one hour late until 1 December 2025. The script picks the best-fitting hour for each period.

## Reproduce

[`california_gas.py`](california_gas.py) reads public files from PUDL in about a minute and writes [`california_gas.csv`](california_gas.csv), one row per month since 2019.

```bash
python california_gas.py fetch DIR
```

```bash
python california_gas.py run DIR california_gas.csv
```

**Next:** open EIA's data notes for December 2025 from a network that allows eia.gov, and check whether trackers restated California's midday gas.
