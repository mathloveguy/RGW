# Can chilled water bridge the hot hours?

[Linear program](reservoir.py) · [Costs](reservoir.csv) · [Hourly sequence](../weather/chronology.csv) · [Outage construction](../weather/CALENDAR.md)

**These storage cases remain above $8.80 per tonne.** They use one chiller and tank investment across three years and the same shutdown start dates each summer. Storage makes little difference when weather gaps coincide with assumed high loads. The favorable interpolation case needs a large tank. The result applies to the selected designs, valve settings and schedules.

| Bed | Weather gaps | No tank, $/t | $30/kWh tank, $/t | Chiller with tank, MW | Tank, MWh | Tank water, m³ | $60/kWh tank, $/t |
|---|---|---:|---:|---:|---:|---:|---:|
| year | Annual maximum | 9.692 | 9.672 | 61.9 | 8.98 | 999 | 9.692 |
| shift | Annual maximum | 9.737 | 9.717 | 60.1 | 9.02 | 1,004 | 9.737 |
| year | Interpolated | 9.568 | 8.810 | 27.5 | 374.93 | 41,725 | 9.462 |
| shift | Interpolated | 9.619 | 9.402 | 51.0 | 98.00 | 10,906 | 9.574 |

[DOE's thermal storage fact sheet, p. 5](https://www.energy.gov/sites/default/files/2021/03/f83/Thermal_Energy_Storage_Fact_Sheet.pdf#page=5) puts typical chilled-water tank installation at $100–200 per refrigeration ton-hour for a 14 °F rise. Dividing by 3.517 gives about $28–57 per thermal kWh. The two round price stresses and $500 per thermal kW of chiller capacity use the project's dollar convention without a price-index correction. Check possible overlap between chiller plant and storage installation, land and connections. A zero price in the CSV disables storage.

## Sequence and optimization

* Use [the checked NOAA series](../weather/) for Alpena in 2022–24, one row per local standard hour starting at zero on January 1. [Reconstruct](../weather/chronology.py) the 2022 three-stop plan with week-long minima, then repeat the same start dates and extend the longest stop by a day in 2024. Keep 7,446 service hours in each year. Missing hours get either that year's highest observed wet bulb or linear interpolation with nearest endpoints at the year boundary. Neither gives a guaranteed extreme or an actual kiln schedule.
* Use continuous heat profiles for `year` and `shift` at the original dose. Keep the installed bed, peak compressor and mean dryer assumptions fixed. Choose a minimum water rise of 2, 4 or 6 K for valve size. Within each hour allow time shares on the lower convex envelope of feasible refrigeration duty and pump power from that minimum through 11.11 K. Use the larger of the mean reaction heat and simultaneous cold peaks for the full hour. Allow fast changes and full cooling-water availability.
* For a common storage header use 7 °C supply and 14 °F rise, 995 kg/m³ and 4.18 kJ/kg/K. Evaporate at 2 °C, use one third of Carnot cooling performance and the same tower-based condenser rule as the annual calculation. Apply the hottest condenser setting during shutdowns. Use a 100 ft head and 80% pump efficiency on production and stored withdrawal. This colder common loop costs more power than the separate temperature levels used in [the direct chiller calculation](periods.csv). Compare only within each row of the table.
* Pay for chiller nameplate P and tank capacity E once. Let g be production up to P, u withdrawal delivered, d the selected cooling load and S stored energy. In one-hour steps impose 0 ≤ u ≤ d, g ≥ d−u, and 0 ≤ S ≤ E. Use S′ = 0.999 S + g − d + u − u/0.95. Start and end each year empty. The retention, discharge efficiency, constant head and usable temperature range are assumptions. Pump power, losses and all charging hours enter the bill, with no free off-hour fill.
* Minimize annualized installed cost plus average electricity and cooling over the three years with SciPy HiGHS. The calculation checks primal residuals within 0.000002 in model units. Hourly feasibility does not establish instantaneous flow handling, achievable stratification or suitable heat exchangers. No site, cost quotation or avoided emissions have been verified.
