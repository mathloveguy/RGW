# How many stops does the target price require?

[Model](stops.py) · [Cost bounds](stops.csv) · [Schedules](windows.csv) · [Hourly weather](../weather/chronology.csv) · [Earlier peak test](../weather/CALENDAR.md)

**For the $5.379/t bed the minimum is 49 stops in 2024.** The corresponding minima are 36 in 2022 and 24 in 2023. These are exact within the selected price model, assuming perfect foresight, independent calendars and costless shutdown and restart of any whole-hour duration. They are a warning about using the cheapest hours to price fixed industrial service. This bed also has an unresolved [gas distribution problem](FACES.md).

| Alpena weather | Minimum number, high capacity | Cost of a schedule attaining the minimum, $/t | Three week-minimum stops, $/t | Three fixed stops, $/t |
|---|---:|---:|---:|---:|
| 2022 | 36 | 5.774 | 9.386 | 9.386 |
| 2023 | 24 | 5.782 | 9.251 | 9.422 |
| 2024 | 49 | 5.802 | 9.322 | 9.463 |

The three constructed schedules at the minima all use 8.018 MW of chiller capacity and water valves sized to a 1.5 K minimum rise. The best of 7,446 arbitrary hours would buy different hardware. The three-stop prices use the earlier schedules chosen for peak relief. Fixed dates come from 2022. Each price allows the cooler and valve capacity to be reselected with the other bed parameters held fixed. No kiln shutdown record is inferred.

## Lower bound and construction

1. Use the [hourly series](../weather/), assigning missing values the observed annual maximum. Always operate 7,446 hours. Recalculate the heat split and the fixed-cost portion of the two-film, six-split receipt train. Use $500 per thermal kW of chiller investment plus pumping, tower and refrigeration power. Verify the 2024 three-stop price against the bed calculation.
2. If the warmest operating wet bulb is t, replace the other operating hours by the 7,445 coolest values in the year. For any fixed equipment and admitted rise, warming a bin cannot lower the modeled pumping plus chilling cost or required nameplate. The raw chilling load grows, the hot auxiliary fraction stays between zero and one, and transferring duty from auxiliary to raw chilling cannot save power because raw evaporation is colder. Reoptimizing on the relaxed calendar thus gives a lower price bound. Raise t only while that bound stays at or below $5.84.
3. Every hotter hour must be off. One outage would span the first through last such hour. For k outages the shortest total length is obtained by omitting the k−1 longest internal gaps, or equivalently joining the shortest gaps until the off-hour budget is exhausted. No off interval wraps around New Year. This gives a lower bound on k, allowing ties.
4. To exhibit a calendar, extend the resulting intervals into adjacent warm hours until the off-hour count is exact. Reprice the actual remaining histogram. If too costly, decrease the peak threshold and repeat. The resulting count is an upper bound. A match certifies the minimum. [The saved intervals](windows.csv) are zero-based half-open local standard hours from January 1.

For the high-capacity bed the cutoff is 18.2 °C all three years. Even **one** hour at 18.3 °C with the other hours optimistically chosen costs $5.948, $5.952 and $5.972/t respectively. The three constructions close the gap. For the original 3 mol/kg staged bed the 2024 count is bracketed between 46 and 52. The high-capacity design trained on three longer stops costs $6.709/t on its 2024 calendar. Even the arbitrary-hour relaxation on that particular design costs $5.905/t.

## Change the bed to reduce the number of stops

The [intermediate design](temperate.csv) optimizes against a different calendar. Construct a 2024 schedule by covering hours above 19.6 °C as above. Search with 24 °C nominal cooling supply and the same 3.8 mol/kg, pressure, heat, transfer time and 12 mixed contacts. The same threshold calculation on the resulting bed admits service up to 20.0 °C. Even one hour at 20.1 °C is too expensive under the relaxation.

| Year | Fewest stops on original high-capacity bed | Fewest on intermediate design | Cost of intermediate witness, $/t |
|---|---:|---:|---:|
| 2022 | 36 | 20 | 5.698 |
| 2023 | 24 | 13 | 5.702 |
| 2024 | 49 | 23 | 5.718 |

All three new witnesses select the same 5.133 MW chiller and 1.5 K minimum water rise. Reoptimizing lowers both the number of idealized stops and the witness price in all three years. The predicted price in the 7,446 coolest hours rises to $5.455/t in 2024. The three-stop transfer remains expensive at $9.324/t. The intermediate geometry still permits less than 3 nm of full-face space per side in [the generous volume check](junction.csv). The shutdown counts are conditional on buying all the other assumptions of the bed model. They establish no weather forecast, host commitment or cost of stopping a real kiln.
