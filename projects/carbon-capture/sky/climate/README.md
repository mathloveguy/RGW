# What the weather can supply

[Hourly inputs](year.csv) · [Resource tests](windows.csv) · [Station comparison](paired.csv) · [Code](window.py) · [Air delivery boundary](../physics/README.md)

Heating the entire air feed to help a dry adsorbent can be expensive. At 420 ppm and 74.5% per-pass removal, approximately 72,620 kmol of dry air passes for every tonne of CO₂ taken up. A one-kelvin rise costs about 2.1 GJ/t before recuperation. At the median 2024 Daejeon station hour, heating to **15% RH** at unchanged water content would need about **56 GJ/t**. This estimate concerns bulk heating alone. A selective surface or regenerative exchanger has a different heat balance.

## 2024 observations and grids

| Record | Usable hours | ≤15% RH | 15–35 °C and 20–80% RH | Humidity can supply the reversible work to 5 kPa | With a 17 mol/mol limit | Full evaporation passes the additional cooling test |
|---|---:|---:|---:|---:|---:|---:|
| Daejeon station | 8,425 | 4 | 2,986 | 1,295 | 1,100 | 220 |
| Daejeon grid | 8,784 | 0 | 1,867 | 337 | 273 | 41 |
| Phoenix station | 8,694 | 2,411 | 2,964 | 7,379 | 7,342 | 5,558 |
| Phoenix grid | 8,784 | 1,725 | 3,092 | 6,879 | 6,796 | 4,739 |
| Singapore grid | 8,784 | 0 | 1,957 | 2 | 0 | 0 |

The three humidity tests use the **whole** year of available observations, separately from the two operating windows. Each hour is considered on its own. A cycle needs time and may run across different conditions. Fraction of hours is neither a duty cycle nor an emissions benefit. Cold hours use liquid-water reference properties even below freezing for the ideal comparison. No ice-fed process is asserted.

A weather grid can materially change a decision. The Daejeon grid runs **13.85 percentage points wetter** on average during matched hours. Both grid and station show almost no unconditioned 15% RH operation. Even at the Phoenix site, just 1,509 hours meet that humidity on both series. Use the actual intake sensor for site selection.

## Reversible finite-air test

Consider one mole of dry air with x = 420×10⁻⁶ CO₂, recovery y = 0.745 x and initial water w = pᵥ/(P−pᵥ). The reservoir for added water is vapor at the same temperature with partial pressure s = 0.80 pₛ(T). Assume a cyclic isothermal process with no other work source. Recover pure CO₂ at 5 kPa and return the remainder of the air at pressure P. All pressures are absolute. Define

    g(d,w) = (1−x) ln(1−x) + (d−1+x) ln(d−1+x) + w ln w − (d+w) ln(d+w).

This is the ideal mixing term for d dry moles and w vapor moles, with inert inventory fixed. If b moles of water join the exhaust, the net free energy change in units RT is

    F(b) = g(1−y,w+b) − g(1,w) + y ln(5000 Pa/P) − b ln(s/P).

For a work-free claim, F ≤ 0 is necessary. Because F′ is the log ratio of outlet water partial pressure to s, F is minimized at b* = max(0,(1−y)s/(P−s)−w). The first screen tests F(b*). The second caps b by 17y, an illustrative swing of 7.65 mol water for 0.45 mol CO₂ per kg of material. This amount is an assumption. No measured cyclic water balance establishes it. The root on the decreasing branch gives minimum water. At 25 °C, 15% RH, 101.325 kPa, this finite-flow result is **3.379 water molecules per CO₂**. The [fixed-reservoir calculation](../physics/water.csv) charges a constant chemical potential difference and needs somewhat less.

The last column also requires that **all** 17 mol be transferable without falling below freezing or exceeding 80% RH in an approximate water-only adiabatic balance. Use a sensible heat capacity of 29.1 + 33.6(w+b) J/K and latent heat of 45,050 − 42 T(°C) J/mol. This stricter operating scenario omits heat of adsorption, material heat capacity, transient storage and external heat exchange. It diagnoses cooling risk. It is not a thermodynamic impossibility test. A process that spends electricity or uses a different reservoir needs a different F.

## Data, license and reconstruction

[POWER Hourly](https://power.larc.nasa.gov/docs/services/api/temporal/hourly/) delivered NASA [POWER](https://power.larc.nasa.gov/) fields from MERRA-2, SYN1DEG and POWER. Gridded dry bulb, humidity, surface pressure and all-sky horizontal shortwave are keyed to UTC hours 0–8783, starting 2024-01-01. These include a leap day. Request coordinates are Daejeon 36.35°N 127.38°E, Phoenix 33.43°N 112.01°W, Singapore 1.35°N 103.82°E. Keep point observations separate from gridded estimates. The station alternatives replace temperature and humidity only, so pressure remains a grid proxy.

* [NOAA Integrated Surface Database](https://www.ncei.noaa.gov/products/land-based-station/integrated-surface-database) station 47133099999 is labelled TAEJON, KS, at 36.3°N, 127.4°E. Use whole-hour FM-12 reports only. Require both temperature and dew point flags in {1,5}, a physically ordered pair and a unique pair in the hour. Relative humidity is the ratio of saturation pressures over water using the [WMO Magnus approximation](https://www.weather.gov/media/epz/mesonet/CWOP-WMO8.pdf#page=119).
* The [wind dataset](../wind/README.md) supplies Phoenix station USW00023183. Add seven hours to [LCDv2 local standard time](https://www.ncei.noaa.gov/oa/local-climatological-data/v2/doc/lcdv2_DOCUMENTATION.pdf#page=3) and retain matching 2024 UTC hours. No previous-year fill, interpolation or correction of a grid to the station.
* No independent station cross-check is supplied for Singapore. One year cannot quantify interannual variability, site-specific urban effects or a multi-year annual guarantee.

Run `python3 -B window.py` offline. To rebuild the input table in this directory use `python3 -B obtain.py /path/to/cache daejeon phoenix singapore isd` with an empty existing cache directory. The original URLs are generated by the script. Check [SHA-256 digests](digests.txt), then run `python3 -B sample.py /path/to/cache`. Revised archives or metadata can change a digest. Investigate before replacing the snapshot.
