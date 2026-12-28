# Can the product compressor pay for the missing heat?

[Stage properties](stages.csv) · [All shortest paths](cost.csv) · [Best by constraint](best.csv) · [Thermodynamics](stage.py) · [Accounting](value.py)

**The compressor alone does not bridge the joint foil deficit within this pressure grid.** At $4/MWh, a $4/t partial budget leaves room for a $1/t reserve out of $5. The [limiting 7269 record](../foil/README.md) misses the partial budget by $0.221/t, equivalent to **55.21 kWh/t**. Even generous heat reuse in a search over real-fluid compression paths saves at most **42.76 kWh/t** against the prior 82.65 kWh/t compression proxy. Treat this as a conditional exclusion. It does not cover other refrigeration systems, other inlet or final states, a continuous choice of pressure or different heat sources.

## Replace the compressor charge before taking its heat

Use dry pure CO₂ at 101,325 Pa and 25 °C. Reach 15 MPa, 25 °C in at most eight pressure increases. Reset each outlet to 25 °C at constant pressure and start the next stage from that state, even when it is a liquid. Cooling to 25 °C is granted without utility cost in all weather. The wet vacuum train, drying and all other gas conditioning are separate. Use 80% isentropic efficiency and 95% motor efficiency. Treat liquid pressurization at the same assumed efficiencies for comparison.

For each increasing pair among 49 geometrically spaced pressures including both endpoints and two near the 25 °C saturation pressure, calculate the inlet enthalpy h and entropy s. Use [CoolProp 7.2.0, HEOS carbon dioxide](https://coolprop.org/fluid_properties/fluids/CarbonDioxide.html). At outlet pressure P the fluid enthalpy is h′ = h + (h(P,s)−h)/0.80. Electric input per tonne is (h′−h)/(0.95 × 3,600) when h is in J/kg. Rejected heat is (h′−h(P,25 °C))/3,600 in kWh thermal per tonne. This includes near-critical enthalpy changes and any condensation. It can exceed shaft work when inlet gas is converted to a denser lower-enthalpy outlet. Do not count an equal-temperature heat sink as useful at arbitrary temperature.

## A favorable upper allowance on avoided electrical work

Consider replacing a heat pump supplying the surface of a bed, at fraction 0.5 of ideal heating COP. Use kelvin. Let A be the ambient source minus 5 K, T the heating surface and S the compressor gas temperature minus 3 K. Buying a unit of heat costs 2(1−A/T) electric units at the original boundary. On each interval upper-bound the useful part of the donor by the following rules.

* For passive transfer, choose any T ≤ min(S, maximum surface temperature) that maximizes positive avoided cost.
* For the optional additional heat pump, lift from S to T if A < S < T. A unit of delivered heat now costs 2(1−S/T). The donor supplies 1 minus that fraction. Electricity avoided per donor unit is therefore **2(S−A)/(2S−T)**. This is increasing in T and S in the admitted temperature range, where T < 2A. Permit the most favorable passive or lifted transfer. No further cascades.
* Upper-bound the value at each donor temperature over all eligible air temperatures from 5 to 45 °C. For each 1 K interval take A at the low endpoint and the maximum bed temperature plus 8 K at the high endpoint, using [the temperature rule](../target/recipe.hpp). The surface never exceeds 128 °C. Cap donor valuation above 131 °C. Use enthalpy differences over intervals no wider than 2 K and round the hot endpoint up to the next whole degree for the credit. Grant the higher value to the entire interval.

Each heat portion receives its own best possible sink weather, with no restriction on the number of sinks, simultaneous demand, delay or storage. Allow all useful heat to displace purchases and ignore hardware and pumping. This favors recovery. The result is an upper allowance for the stated paths. No stage is awarded free flow work. The comparison holds the wet process fixed, credits only the tracked heating service and excludes changes in auxiliaries or downstream use.

The objective is electrical work minus that credit on each edge. Dynamic programming on increasing pressures minimizes the sum. Define D(0,0) = 0 at the inlet, other initial costs infinite. At stage j and pressure index v take the minimum of D(j−1,u) plus the edge objective for each u < v. Since each cooler resets the next inlet state, prior edges influence a new stage only through their accumulated objective and last pressure. Report the least of the terminal costs at 1–8 stages. Use both a 150 °C outlet screen and a relaxed high ceiling. These are mathematical limits, never equipment ratings.

| Favorable valuation | Stages | Motor kWh/t | Heat out, thermal kWh/t | Avoided kWh/t | Net kWh/t | 7269 worst subtotal floor | 218 worst subtotal floor |
|---|---:|---:|---:|---:|---:|---:|---:|
| No recovery | 8 | 89.70 | 156.76 | 0 | 89.70 | $4.249 | $4.426 |
| Passive | 5 | 102.98 | 169.38 | 60.30 | 42.68 | $4.061 | $4.238 |
| Allow one extra lift | 5 | 102.98 | 169.38 | 63.09 | 39.89 | $4.050 | $4.227 |

Both temperature screens select the same paths. The favored heat-reuse path has absolute pressures 0.287, 0.813, 2.075, 5.296 and 15 MPa, peak discharge 117.9 °C. This is a candidate for a supplier to challenge with a real pressure map and matched heat demand. The 63.09 credit alone appears sufficient. It requires about 20.33 kWh/t more electricity than the original proxy. The combined change still falls short. The script gives the most favorable delivered-to-credited mass ratio across histories to any gain. All energy comparisons hold credit per attempted tonne consistent.

A redesign could change the external thermal duty itself. See [the enclosure test](../skin/README.md). For a real assessment, meter the wet train separately, include all conditioning and losses, account for refrigerant and pressure constraints and match each source to an actual sink in time.

## Reproduce

From here use `python3 -B stage.py` with CoolProp 7.2.0 and NumPy, then `python3 -B value.py` with the standard library. The second command alone uses the 1,275 archived transitions. All pressure grid choices and assumptions are in the scripts.
