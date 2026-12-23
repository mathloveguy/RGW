# Checking missing generation against utility records

Only **one of the 140 plant-months** in the [2021–September 2026 screen](PLANT_GAPS.md) has a numeric net generation entry on EIA-923 Page 4. Barry has ten for January 2023. In 126 cases generator rows exist without a value for the month. Another 13 have no matching generator rows. A second table alone cannot routinely fill a blank plant month.

Three additional 2023 sites have useful comparisons with annual records. Keep [eGRID2023 revision 2](https://www.epa.gov/system/files/documents/2025-06/egrid2023_data_rev2.xlsx) emissions fixed. Divide short tons of CO₂ times 2,000 by the alternate net MWh. These are **conditional rates**. The official rates and annual plant boundaries remain as published.

| Plant and EIA ID | Blank months | eGRID MWh | Alternate MWh | Published → conditional lb CO₂/MWh | Published above conditional |
|---|---|---:|---:|---:|---:|
| Barry AL 3 | Jan | 8,675,796.001 | 9,709,919 | 1,266.157 → 1,131.309 | 11.92% |
| Fort Myers FL 612 | Oct | 9,810,023.002 | 10,697,688.8 | 926.416 → 849.544 | 9.05% |
| Big Bend FL 645 | Feb, Jun, Jul | 4,821,327 | 6,669,991 | 1,368.753 → 989.387 | 38.34% |

Changing just these three denominators adds 3.770453 TWh. With all other records unchanged the US rate moves from 767.209 to 766.520 lb/MWh, FRCC from 782.262 to 773.795 and SRSO from 842.329 to 838.942. This arithmetic does not reallocate state estimates. [EPA describes the allocation difficulty on p. 18](https://www.epa.gov/system/files/documents/2025-01/egrid2023_technical_guide.pdf#page=29).

## Big Bend

Adding the missing months to the EIA total would overstate generation relative to the utility's annual record. [Tampa Electric's Form 1](https://www.psc.state.fl.us/library/Financials/EI806-DOCS/ANNUAL-REPORTS/EI806-23-AR.pdf) reports 5,402,838 MWh combined cycle, 1,242,778 steam and 1,015 combustion turbine. Their **6,646,631 thermal MWh** exceed EIA's annual thermal total of 4,806,129 by 1,840,502.

The utility's Schedule A4 station totals provide a separate monthly check. Use the actual months in [filing 04317-2023, PDF pp. 21–25](https://www.psc.state.fl.us/library/filings/2023/04317-2023/04317-2023.pdf#page=23), the July and revised April–June reports in [04962-2023, pp. 12, 30, 48, 66](https://www.psc.state.fl.us/library/filings/2023/04962-2023/04962-2023.pdf#page=12), and [November, 06736-2023, p. 12](https://www.floridapsc.com/library/filings/2023/06736-2023/06736-2023.pdf#page=12). Use the station total, excluding the separate solar row. Values below are rounded to whole MWh.

| Months | What the utility reports | Effect of substituting A4 for thermal MWh |
|---|---|---:|
| Feb, Jun, Jul | 653,917 + 558,529 + 761,481 | +1,973,927 |
| Jan, Mar, Apr | Lower by 1, 396 and 3,530 | −3,927 |
| May | 202,204 versus 292,465 | −90,261 |
| Nov | 643,130 versus 682,366 | −39,236 |

Substituting those eight months and leaving the other four as reported by EIA gives **6,646,632 MWh**, 1 MWh above the annual utility value at whole-MWh precision. For August–October and December, [Tampa Electric's actual unit report, p. 40, row 14](https://www.psc.state.fl.us/library/FILINGS/2024/01171-2024/01171-2024.pdf#page=40) gives 121,341, 116,303, 85,008 and 147,393.8 MWh at Unit 4. EIA Page 4 ST4 agrees to the nearest MWh in all nine reported months. The other units still need separate checks in those four months.

Two units account for most of the offset. Page 4 places 192,597 MWh at GT6 in May, the same figure A4 shows in June. A4 gives 102,397 in May and EPA reports 105,865.53 gross MWh at BB06. November ST1 gives 203,015 on Page 4 versus 163,778 on A4. These discrepancies merit a check of unit-month attribution. Gross and net meters can have different coverage.

For the plant rate, add the 23,360 MWh solar and storage group in Form 1 schedule 410 to the **utility’s annual** thermal total. EIA-860 identifies 19.8 MW PV and a 12.6 MW battery at ID 645. Separate solar IDs 64641, 65771 and 65772 are excluded. Form 1 exceeds the full Page 1 plant total by 71,023 MWh in 2024 and by 599,066 in 2022, another year with blank months.

## Barry and Fort Myers

**Barry.** In [EIA-923 final 2023](https://www.eia.gov/electricity/data/eia923/archive/xls/f923_2023.zip), all five Page 1 rows are blank in January. Ten Page 4 generator readings, including two negatives, total 1,034,123 net MWh. EPA reports 1,067,898.25 gross MWh. Every February–December generator sum agrees with Page 1 within 0.01 MWh. The annual Page 4 steam total of 2,392,275 MWh matches [Alabama Power's Form 1](https://elibrary.ferc.gov/eLibrary/filelist?accession_Number=20240418-8019). Form 1 exceeds Page 4 by another 539,017 MWh in combined-cycle generation. The sensitivity uses Page 4 only.

The remaining gap extends beyond January. [Unit 8 entered service on November 1](https://www.alabamapower.com/press-releases/2023/plant-barry-unit-8-now-serving-customers.html). The A3C1 and A3ST rows report zero in November and 423,630 MWh jointly in December. EPA unit 8 has blank operating time in all 720 November records and 278 of 744 in December. Its 466 reported December hours yield 283,475 gross MWh. Those partial records cannot establish the missing net output or complete emissions coverage. The [monthly extract](plant_months.csv) counts blanks explicitly. Form 1 and Page 1 annual totals agree within 0.04 MWh in 2022 and 2024.

**Fort Myers.** FPL's [actual performance report, p. 5, row 17](https://www.psc.state.fl.us/library/filings/2024/00261-2024/00261-2024.pdf#page=5) gives **873,578 net MWh in October at Fort Myers 2**. Each of the other eleven months agrees within 1 MWh with the EIA Page 1 combined-cycle sum (CA + CT). The annual 10,310,143 MWh agrees with [FPL Form 1, schedule 402](https://elibrary.ferc.gov/eLibrary/filelist?accession_number=20240416-8042). This October observation accounts for **98.41%** of the 887,665.8 MWh difference between annual Form 1 and eGRID. Adding that observation alone at fixed mass gives **850.664 lb/MWh**, close to 849.544 using the full Form 1 denominator.

Keep the other units separate. [Revised December A4, pp. 11 and 35](https://www.psc.state.fl.us/library/filings/2024/00388-2024/00388-2024.pdf#page=35) gives 387,076 MWh for peakers 3A–D over the year, versus 373,457 MWh on EIA's eleven reported months of GT. Form 1 lists 469.8 MWh more from black-start turbines. In [September](https://www.floridapsc.com/library/filings/2023/05746-2023/05746-2023.pdf#page=11) and [November](https://www.psc.state.fl.us/library/FILINGS/2023/06696-2023/06696-2023.pdf#page=11) EIA GT matches 3A–D exactly at 39,760 and 19,475 MWh. The additional 58 and 32 MWh on the separate A4 black-start line are absent from those totals. Assigning the entire annual difference to October would mix reporting boundaries. Annual Form 1 minus Page 1 is +4,492.6 MWh in 2022 and +794.278 in 2024.

## Other checks

The [annual comparisons](plant_annual.csv) cover 18 screened eGRID plants. Eleven have a selected FERC or EIA annual comparison, including the [two prior examples](PLANT_GAPS.md#two-annual-cross-checks). Seven have no matched alternative in these tables. Several comparisons show why an automatic adjustment would be unreliable.

- Coughlin's 145,651 MWh residual is 98.06% of January gross, in line with the other months. The 2022 annual discrepancy of −330,687 MWh remains open. At Northeastern the annual difference exceeds May's reported gross. At Guernsey, Schedule 6 gross less station use is 22,277 MWh **below** Page 1.
- Hunter Unit 2 filings by PacifiCorp and Deseret imply 1.331 and 2.032 TWh after scaling by their stated ownership shares. Full-plant estimates from Trimble County and Bonanza owner shares also disagree with adjacent years. The Bonanza comparison is thermal only. The script checks the ownership footnotes in the original filings.

Four later examples use calendar-year EPA mass and final 2025 EIA generation directly. These are separate from the published 2023 rates.

| Plant | Blank month | Annual alternative | Page 1 → alternate MWh | Implied lb CO₂/MWh |
|---|---|---|---:|---:|
| Barry | Jun | Form 1 | 12,486,289 → 13,509,463 | 1,015.128 → 938.245 |
| Woodsdale | Apr | Form 1 | 321,121 → 361,742 | 2,422.649 → 2,150.603 |
| Rowan | Jun | EIA Schedule 6 | 4,296,911 → 4,706,052 | 974.065 → 889.380 |
| Powerton | May | EIA Schedule 6 | 3,360,233 → 3,444,914 | 2,774.655 → 2,706.450 |

Rowan's 4,773,574 MWh gross minus 67,522 station use equals 4,493,050 sold plus 213,002 provided under tolling agreements. Schedule 6 and Page 1 agree within 0.1 MWh in 2022–24. At Powerton, 64,595 MWh of imports make resale alone unsuitable for net production.

## Reproduce

Run [the annual calculation](plant_annual.py) and [the monthly checks](plant_months.py) here without arguments to use the compact extracts. The monthly check compares the 48 plant-months to manually transcribed A4 totals and unit readings and both Florida monthly performance series. Verify those against the page references above. For a source rebuild use Python 3.14 and PyArrow 26.0.1 and put these public files under their original names in a scratch directory.

- [EIA-923](https://www.eia.gov/electricity/data/eia923/) final 2021–25 and September 2026 vintage, [EIA-860 2023](https://www.eia.gov/electricity/data/eia860/archive/xls/eia8602023.zip), [EPA CAMD 2023](https://zenodo.org/records/24649313/files/epacems-2023.zip). The [screen instructions](PLANT_GAPS.md#reproduce) give the input pins.
- [Original FERC XBRL 2023](https://zenodo.org/records/15264594/files/ferc1-xbrl-2023.zip?download=1) and the PUDL copies of [schedule 402](https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/stable/ferc1_xbrl/steam_electric_generating_plant_statistics_large_plants_402_duration.parquet) and [schedule 410](https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/stable/ferc1_xbrl/generating_plant_statistics_small_plants_410_duration.parquet). The script checks the original 2023 filings for the annual kWh values used and pins the adjacent-year extracts.

```sh
python3 -B plant_annual.py
python3 -B plant_months.py
python3 -B plant_annual.py "$DATA" --output "$OUT/plant_annual.csv"
cmp plant_annual.csv "$OUT/plant_annual.csv"
python3 -B plant_months.py "$DATA" --output "$OUT/plant_months.csv"
cmp plant_months.csv "$OUT/plant_months.csv"
```

The source comparisons are AI checks. Next check Fort Myers’ October peakers and black-start coverage, the other Big Bend units in the four remaining months and the reporting boundary for Barry Unit 8 before using any alternate rate as a plant performance measure.
