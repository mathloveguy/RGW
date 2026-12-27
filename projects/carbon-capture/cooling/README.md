# Cooling the same nine beds through a year

[Capture comparison](../README.md) · [Original cycle](../pressure/PULSE.md) · [Cost cases](cases.csv) · [Calculation](loop.py)

**A variable water flow cuts the modeled operating and valve subtotal by $0.179/t** compared with the best fixed temperature rise tested on the same weather. Annual cost still reaches **$5.901/t** on ten-year media before buying the chillers. At the single NETL design temperature the subtotal looks much better, $5.624/t. That temperature would be available in only 4,622 of 8,694 reported hours at the example airport.

Hold the [PULSE duty](../pressure/results/pulse.csv) fixed at nine beds, 34 °C adsorption, 145 °C release, 20 °C conditioned feed, 95% modeled net kiln recovery and 15.27 MPa final delivery at 30 °C. Retain the original heat allocation and thermal equipment charge even at colder inlet temperatures. Assume access to spare cooling infrastructure and price chiller energy only. The model assumes the colder loop can throttle to reproduce the original local uptake rates. All amounts use November 2022 USD per original kiln tonne captured.

## Separate a source correction from a design saving

[NETL Exhibit 5-53](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=87) reports **585 GJ/h for the capture system**. [Exhibit 8-2](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=147) gives **632 MMBtu/h or 666.8 GJ/h for the cooling tower**. The latter matches the whole-plant heat rejection used by [the earlier calculation](../humid/TANDEM.md). The larger 730 GJ/h in [Appendix B, B6 account 9](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=220) is an equipment rating.

* Independent water check from [Appendix D](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=232). With the 20 °F water rise, evaporation is 1.6% of circulation, blowdown one third of evaporation at four concentration cycles and drift 0.001%. On 63,216 US gpm this requires **1,349.24 gpm**, matching [D-8](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=235). Roughly half the 1,351 gpm total withdrawal is purchased, consistent with 972 thousand gallons/day in [Exhibit 5-57](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=90) and the half municipal supply in [Exhibit 1-3](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=33).
* Retain $674,328/year for water and $581,474/year for treatment chemicals, 1,310 kW circulation and 690 kW tower fans. Add 120 kW for groundwater. Spread over 7,446 hours of tower duty at $67.28/MWh. The rate falls from $0.51832 to **$0.46684/GJ**. At 287.08 GJ/h rejected this accounting change alone removes $0.11533/t. It saves no physical energy. The calculation backs out rejection from the [ledger](../pressure/results/ledger.csv) after separating the 1 kPa gas fan. Small cooling charges already inside other lines are left untouched.
* Six concentration cycles would require about 1,214 gpm at reference load. Scale only municipal water and groundwater pumping with makeup, holding treatment cost flat. Under even operation the extra annual cost of monitoring, treatment, fouling and downtime must stay below **$31,818** for this change to pay. [DOE guidance](https://www.energy.gov/cmei/femp/best-management-practice-10-cooling-tower-management) calls for a site water chemistry assessment. The water quality at a candidate site is unknown.

## Select the water flow

At each wet bulb, take tower outlet water at the greater of 15.6 °C and wet bulb plus 4.8 K, using the rounded NETL design approach. The old water warms from 30 to 31.5 °C against the 34 °C bed. To preserve its log mean difference L = 1.5 / ln(4/2.5) = 3.19 K, the highest acceptable inlet at a new rise R is

    S(R) = 34 − R / [1 − exp(−R/L)].

Use a cooler inlet directly, or refrigerate the missing part of the rise up to the full reaction load. For example, 11.11 K is available directly through 17.74 °C wet bulb. At 8 K the cutoff rises to 20.49 °C. This requires usable conductance at lower flow and control against overcooling. No extra thermal area saving is counted.

Enumerate 1.5 through 11 K in half-degree steps plus 11.11 K. For each minimum allowed rise, size the [cold valves](../pressure/UTILITIES.md) to the **10.151 MW peak per bed** at that rise. Choose the least electric cost each hour among permitted rises, then minimize total cost including the valves. A separate search fixes the rise for the year. Keep [steam peak pricing](../pressure/PULSE.md) unchanged. Use the 49.90 MW mean reaction duty for power. On 100 ft head from B6 account 9 with 80% efficiency, an 8 K rise uses 558 kW. Charge only power above the 353 kW already in the adjusted transfer. Hold head constant as a sensitivity. Real pump curves and valve openings matter.

The feed cooler reaches the lower of 30 °C and tower outlet plus 4.4 K before final chilling. Use [the original condensation function](../humid/model/utilities.py) for the remaining load to 20 °C. As a stress, cap the non-bed water supply at 25.6 °C to preserve a 4.4 K approach at the 30 °C product. On remaining duty after bed and final feed chilling, refrigerate the excess above 25.6 °C divided by the reference 11.11 K rise. Removing this entire stress gives $5.841/t on ten-year media, with the hot-weather product cooler unresolved. This fraction needs stream-specific heat profiles.

Use one third of Carnot COP, evaporating 5 K below the respective target and condensing at the greater of 35 °C and tower outlet plus 11.11 K plus 4 K. Add electric work to heat rejection. The other cooling charges continue to scale with thermal duty. The model does not resolve the tower's changing range, mixed returns, chiller hydraulics or seasonal fan curves.

## Annual exposure

[Indianapolis airport](https://www.ncei.noaa.gov/cdo-web/datasets/LCD/stations/WBAN%3A93819/detail) supplies an illustrative Midwestern year. Use 8,694 distinct hours with reported wet bulb from 2022. Leave 66 hours out. Keep 7,446 hours of full-rate kiln service in every case. For even operation, weight each valid hour equally to represent those 7,446 hours. For the favorable limit, grant all 7,446 coolest valid hours. That schedule would require the kiln to follow the same calendar without losing production. No captured gas is credited during an outage.

| Water strategy | Ten-year media | 210,000 cycles only | Largest hourly refrigeration load, MW thermal |
|---|---:|---:|---:|
| NETL design point repeated all year | $5.624 | $5.555 | 0 |
| Even, best fixed rise 7 K | $6.080 | $6.011 | 61.43 |
| Even, adjustable from 3 K | $5.901 | $5.832 | 62.31 |
| Even, adjustable, six concentration cycles | $5.868 | $5.798 | 62.31 |
| Even, adjustable, six cycles and 85 ft head | $5.835 | $5.765 | 62.31 |
| Coolest, best fixed rise 9.5 K | $5.749 | $5.680 | 7.20 |
| Coolest, adjustable from 8.5 K | $5.703 | $5.634 | 2.95 |
| Coolest, adjustable and six cycles | $5.670 | $5.601 | 2.95 |

The 85 ft and six-cycle ten-year case leaves only **$42,645 installed** for everything else. The refrigeration column uses mean reaction load. Brief overlap of six cold branches could lift the even adjustable estimate to 71.91 MW if each drew its peak simultaneously. The [cases table](cases.csv) gives both measures, keeping other loads steady. Neither sizes a certified unit.

**First practical test.** Check coincident kiln operation, spare cold capacity, wet bulb and pump curves. Even allowing the most favorable water flow for each hour, 3 MW of refrigeration covers only **7,513** observed hours in this model, 67 more than required. A measured seasonal outage pattern could remove the entire margin. The counterfactual coldest-hours result is a filter for sites with compatible production, spare capacity and no lost alternative use. Building new hardware changes the answer. Even a proportional [account 9](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=89) transfer adds $1.12/t at the original rejection duty. Accounts 3.2 and 3.7 would add $0.45 and $0.84/t if their entire costs scaled with rejection, an unverified allocation that also covers other uses. New chiller capital, altered piping, control, treatment and spare capacity have no quote. No material qualification, expert review or plant result follows.

## Reproduce

Run `python3 -B loop.py` here with Python 3.10 or later to rebuild [cases.csv](cases.csv) from [wet_bulb.csv](wet_bulb.csv) and sibling model files. To rebuild the histogram, run `python3 -B loop.py /path/to/LCD_USW00093819_2022.csv` with the [station file](https://www.ncei.noaa.gov/oa/local-climatological-data/v2/access/2022/LCD_USW00093819_2022.csv). Use [NOAA NCEI Local Climatological Data version 2](https://doi.org/10.25921/96dw-mb77), USW00093819, 2022, accessed 27 December 2026. Retain FM-15 rows with a numeric [HourlyWetBulbTemperature in °C](https://www.ncei.noaa.gov/oa/local-climatological-data/v2/doc/lcdv2_DOCUMENTATION.pdf), one per local standard hour. File SHA-256 `379065bfa1231ac9fbfe0560f4a3c667f8990ade9558a095f1420556040266ab`. The histogram contains counts only and cannot establish feasible outage dates.
