# Wet-bulb hours near a Great Lakes cement plant

[Hourly counts](wet_bulb.csv) · [Regenerate](weather.py) · [Capture duty](../pressure/PULSE.md)

**Alpena recorded at least 7,664 hours at or below 17.74 °C in each of 2022–2024.** That could cover the 7,446-hour duty if kiln operation coincides with the cool periods. Even granting every missing hour ideal conditions, at least 1,703 operating hours per year must exceed 10.8 °C in those years. The distinction matters for the cold end of the process.

The [Amrize Alpena plant](https://alpena.amrize.com/about-us) produces cement in Alpena, Michigan. [EPA's analysis, pp. 11–12 and Fig. 3](https://www.epa.gov/sites/default/files/2017-08/documents/19_mi_so2_rd3-final.pdf#page=12) places the airport weather station about 12 km west of the works then identified as Lafarge. The airport is an inland weather proxy. The shoreline plant's local humidity, cooling equipment, heat commitments and operating calendar remain unknown.

| Airport and year | Usable hours | Missing hours | ≤10.8 °C | ≤17.74 °C | 7,446th coolest, °C | Observed max, °C |
|---|---:|---:|---:|---:|---:|---:|
| Alpena 2022 | 8,727 | 33 | 5,679 | 7,757 | 16.6 | 25.7 |
| Alpena 2023 | 8,673 | 87 | 5,656 | 7,897 | 16.3–16.6 | 25.4 |
| Alpena 2024 | 8,752 | 32 | 5,510 | 7,664 | 17.2–17.3 | 25.7 |
| Alpena 2025 **partial** | 5,587 | 3,173 | 3,479 | 4,740 | ≥15.1 | 27.1 |
| Indianapolis 2022 | 8,694 | 66 | 4,622 | 6,575 | 19.9–20.0 | 27.3 |

Assume tower water at the greater of 15.6 °C and wet bulb plus 4.8 K. The 15.6 °C floor needs a wet bulb at most 10.8 °C. For a 34 °C bed, log mean temperature difference L = 1.5 / ln(4/2.5) K and water rise R = 20 × 5/9 K, the wet-bulb ceiling for direct bed cooling is 34 − 4.8 − R / (1 − exp(−R/L)) ≈ 17.74 °C. Feed cooling has a different duty.

Keep annual operation fixed at 7,446 hours even in the leap year. With M missing hours, the 7,446th coolest lies between observed ranks 7,446 − M and 7,446, assigning every gap to the cold or warm end respectively. The upper rank is unknown if fewer hours were observed. At least 7,446 − M − (observed hours ≤10.8 °C) must be warmer. These bounds require no imputation. Treat the coolest-hour schedule as a favorable limit. The counts omit chronology and cannot establish feasible shutdowns. For even operation over known weather, weight each bin by its share of usable hours. This assumes gaps are representative. **Exclude Alpena 2025 from annual pricing** because September through December have no numeric FM-15 wet bulbs.

## Source and checks

Kantor, Casey, Menne and Buddenberg (2023), [Local Climatological Data, Version 2](https://doi.org/10.25921/96dw-mb77), NOAA NCEI. Accessed 27 December 2026. Station-year CSVs for Alpena County Regional Airport, USW00094849 ([2022](https://www.ncei.noaa.gov/oa/local-climatological-data/v2/access/2022/LCD_USW00094849_2022.csv), [2023](https://www.ncei.noaa.gov/oa/local-climatological-data/v2/access/2023/LCD_USW00094849_2023.csv), [2024](https://www.ncei.noaa.gov/oa/local-climatological-data/v2/access/2024/LCD_USW00094849_2024.csv), [2025](https://www.ncei.noaa.gov/oa/local-climatological-data/v2/access/2025/LCD_USW00094849_2025.csv)) and [Indianapolis International Airport, USW00093819, 2022](https://www.ncei.noaa.gov/oa/local-climatological-data/v2/access/2022/LCD_USW00093819_2022.csv).

Use only FM-15. The [LCDv2 field guide](https://www.ncei.noaa.gov/oa/local-climatological-data/v2/doc/lcdv2_DOCUMENTATION.pdf#page=4) gives station CSV wet bulbs directly in °C to one decimal. Count once per local standard hour. Require a plain numeric value without flags and check that dew point ≤ wet bulb ≤ dry bulb. No nonblank wet bulb failed. No filling from special reports, other report types or adjacent hours.

* Alpena 2024 had 24 absent hours, seven blanks and one conflicting pair at 21:54 on March 9 (−1.0 and −1.5 °C). Drop that hour. The two identical −1.7 °C values at 01:54 on November 3 count once. Include February 29, so the year has 8,784 hours.
* Alpena 2025 had 89 absent hours and 3,084 hours with no wet bulb. All three repeated hours on September 2 had blank wet bulbs.
* All 450 Indianapolis bins match the separate 2022 cooling calculation. The control and the other Alpena years had no duplicate FM-15 hours.

Run `python3 -B weather.py` with internet access or `python3 -B weather.py --raw /path/to/station-files` with the five original CSVs. Python standard library only. The script checks source SHA-256 values, prints coverage and rebuilds the histogram. AI calculation on public data. No site performance or emissions measurements.
