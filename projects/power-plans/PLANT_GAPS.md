# When annual power plant CO₂ and generation cover different months

**20 December 2026 · [Two examples for EPA](EGRID_NOTE.md) · [Data](plant_gaps.csv) · [Matched TVA comparison](TVA_OBSERVED.md) · [Michigan case](DTE_BLUE_WATER.md)**

Check the months on both sides of a plant's emissions rate. In 2023 at Martin Lake, Texas, all three generators have a blank January in EIA’s monthly data. EPA includes January CO₂ in its annual emissions. Another schedule in the same EIA archive provides an annual electricity balance. Using it lowers the implied annual rate from **2,472 to 2,355 lb CO₂/MWh**. The effect on the whole US rate from this plant alone is only 0.10 lb/MWh. The issue matters especially for comparisons of individual plants.

EPA [explains the missing generation issue on p. 18](https://www.epa.gov/system/files/documents/2025-01/egrid2023_technical_guide.pdf#page=29). EIA estimates generation by state and fuel and accurate attribution to individual generators is difficult. This check measures consequences of that documented limitation and suggests a flag. The alternate denominators still need reconciliation with the operators. Leave official factors intact when citing them.

[Three more annual comparisons](PLANT_ANNUAL.md) use utility filings and the EIA generator table. At Big Bend the three missing months contain 1,973,927 thermal MWh, but differences in reported months offset about 133,424 MWh. Fort Myers 2 accounts for 873,578 MWh in October, 98.41% of the annual discrepancy. Only one of the 140 flagged months has numeric generation on EIA Page 4.

## Two annual cross-checks

Use [EPA eGRID2023 revision 2](https://www.epa.gov/system/files/documents/2025-06/egrid2023_data_rev2.xlsx), PLNT23. Hold plant CO₂ fixed, multiply short tons by 2,000 and divide by net MWh. Independently sum the hourly EPA facility records including the omitted month. Both annual masses equal the published values within 0.001 short ton.

| 2023 | Martin Lake, TX 6146 | Woodsdale, OH 7158 |
|---|---:|---:|
| Missing month in EIA Page 1 | Jan | May |
| EPA gross MWh that month | 644,310.64 | 26,695.34 |
| EPA short tons CO₂ that month | 703,479.274 | 27,226.260 |
| Annual short tons in eGRID | 13,996,318.363 | 200,793.481 |
| eGRID net MWh | 11,322,156 | 166,823.004 |
| Alternate annual net MWh | 11,886,821 | 192,403 |
| Published lb/MWh | 2,472.377 | 2,407.264 |
| Conditional annual lb/MWh | 2,354.930 | 2,087.218 |
| Published above conditional | 4.99% | 15.33% |

* **Martin Lake.** [EIA-923 final 2023](https://www.eia.gov/electricity/data/eia923/archive/xls/f923_2023.zip), Page 4, shows a dot at units 1, 2 and 3 for January. February–December sum to the eGRID denominator. The nonutility Schedules 6–7 workbook, columns I, L and P, gives 13,061,939 gross less 1,175,118 used at the plant, exactly the 11,886,821 MWh sold for resale. Other flows are zero. The 564,665 MWh difference is smaller than January EPA gross output. The same comparison against Page 1 differs by 0.478 MWh in 2022 and −142.996 in 2024. The Texas sector 2 steam increment for the same fuels is 923,122 MWh in January, larger than reported gross output. Assigning it to this plant is unjustified.
* **Woodsdale.** [FERC Form 1 schedule 402, PUDL copy](https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/stable/ferc1_xbrl/steam_electric_generating_plant_statistics_large_plants_402_duration.parquet) lists Duke Energy Kentucky, C000291, Woodsdale CT. Both 2023 filings give the same net kWh excluding plant use. Divide by 1,000 and count once. FERC and EIA-923 Page 1 agree within 0.003 MWh in 2022 and 2024. May 2023 has 210 hours of positive operation. A rule requiring operation in every hour would miss this case.
* **Regional scope.** Replacing only Martin Lake’s denominator changes ERCT from 733.862 to 732.995 lb/MWh and US from 767.209 to 767.106. These calculations hold every other plant and all emissions fixed. The annual balance and EPA reports have distinct reporting boundaries. Agreement with a plausible gross output does not prove monthly net energy.

## How far does the mismatch extend?

The [plant screen](plant_gaps.py) starts with named EIA-923 Page 1 plants totaling at least 100,000 net MWh for the reporting period. Flag a month only when **every** row has a dot in its net generation field. Require positive reported EPA CO₂ at the same facility number, state and month. Sum mass as reported. Sum gross MW times operating time only where available. Missing operating time or on-line gross load leaves gross generation blank. Blanks in CO₂ during operation are counted separately. Compare names and unit scope before any use. Some gaps coincide with testing, a retirement or a boundary change. These are candidates for inspection, with no inference of undercounted emissions.

| Coverage | Candidate site-months | Facilities | Reported CO₂ in those months, Mt |
|---|---:|---:|---:|
| 2021 | 15 | 14 | 0.968 |
| 2022 | 21 | 16 | 1.729 |
| 2023 | 25 | 19 | 4.732 |
| 2024 | 15 | 15 | 2.331 |
| 2025 | 36 | 31 | 5.455 |
| 2026 through September, provisional | 28 | 23 | 4.391 |

The combined screen yields 140 site-months at 98 distinct IDs. Sample composition differs across years, especially the provisional year. These counts cannot establish a trend. A separate check caught two mismatches in our own [TVA rates](TVA_OBSERVED.md). Excluding February 2025 from both sides for Kingston and Southaven changed the coal pair from 1.085 to 1.053 and the gas combined-cycle group from 0.392 to 0.386 metric t/MWh. This affects a diagnostic comparison only.

### A reproducible eGRID sensitivity

[Plant results](gap_egrid.csv) · [Regional results](gap_regions.csv). Of 19 flagged 2023 facilities, EPA [explicitly excludes Frontera, Table 5-2](https://www.epa.gov/system/files/documents/2025-01/egrid2023_technical_guide.pdf#page=42). At the remaining 18, published net generation matches Page 1 within 0.269 MWh, and total CO₂ matches the full EPA year to 0.001 short ton. All 18 rates reproduce to 0.001 lb/MWh. The national table and all 27 subregional totals reconcile to the summed plant rows within 0.01 MWh and 0.01 short ton. No separate plant 99999 appears in PLNT23.

For scale, narrow the screen to one blank month, positive facility operation in every hour of that month, and no flagged empty operating, on-line gross or on-line CO₂ fields. Nine sites meet these conditions. Their gap months account for 3.438 Mt of reported CO₂. **Omitting only those months’ CO₂ from the numerator** leaves the US rate at 765.401 versus 767.209 lb/MWh and NWPP at 624.777 versus 631.735. This mixed-period diagnostic quantifies the sensitivity. Do not use it as an annual correction. Restoring metered net generation and keeping all emissions would answer a different question. The program also prints a broader plant diagnostic. It cannot detect partial-unit omissions, zeros or entirely absent plants.

### Keep EIA's two uses of 99999 separate

In [2024 EIA-923](https://www.eia.gov/electricity/data/eia923/archive/xls/f923_2024.zip) code 99999 is a state and fuel increment. In the [annual CO₂ workbook](https://www.eia.gov/electricity/data/emissions/xls/Emissions2024.xlsx), rows under 99999 can include a whole year of activity. Taking the 10 facilities with at least 2 TWh and just one blank month, none of the 10 IDs appears by name in the CO₂ sheet. Group once per state using the union of sector, prime mover and fuel keys, including shared Louisiana keys.

The [nine groups](eia_increment.csv) reconcile 55.952 TWh of named generation plus 4.691 TWh of increments to 60.644 TWh in the emissions workbook, within 0.036 MWh per group. Heat input reconciles exactly. The annual estimate rows carry **28.222 Mt** of CO₂ for those groups. Adding their generation to the named records, treating the annual CO₂ as missing-month emissions, or adding plant estimates to state totals would mix incompatible quantities.

## Reproduce

Run from this folder. First two commands use the compact checked-in extracts. For source extraction use Python 3.14 and PyArrow 26.0.1 for the Form 1 check. Place public files in a scratch folder. Use the [EIA archives](https://www.eia.gov/electricity/data/eia923/) `f923_2021.zip` through `f923_2026.zip` with the September 2026 vintage, [EPA CAMD hourly archives](https://zenodo.org/records/24649313) `epacems-2021.zip` through `epacems-2026.zip`, and the linked Form 1, eGRID and EIA emissions files. The [source hashes](dte_sources.sha256), [hourly archive pins](michigan_cems.py) and script checks guard against revised inputs. The later programs read the saved extracts beside the scripts. Compare regenerated files before replacing them.

```sh
python3 -B plant_gaps.py
python3 -B gap_egrid.py
python3 -B plant_gaps.py --sources "$DATA" --save "$OUT"
python3 -B gap_egrid.py --book "$DATA/egrid2023_data_rev2.xlsx" --save "$OUT"
python3 -B plant_balance.py "$DATA"
python3 -B eia_increment.py "$DATA/f923_2024.zip" "$DATA/Emissions2024.xlsx" > "$OUT/eia_increment.csv"
```

The highest-value check is an independently confirmed annual net figure and reporting boundary for each candidate. Ask EPA for a coverage indicator and a reconciliation rule. Track any response or release change separately from effects on actual investment and emissions.
