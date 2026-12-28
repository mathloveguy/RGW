# One percent of what?

[Ambient air project](../README.md) · [Earlier comparison](../../AIR.md) · [Humidity test](HUMIDITY.md)

The inlet is ordinary outdoor air. Count a tonne only when its **atmospheric** carbon reaches the stated outlet after losses, averaged over repeated cycles with no depletion of a starting inventory. Whether that tonne remains out of the atmosphere after process emissions and storage is a separate question. None of these calculations verifies durable removal.

## Two reference points

* The [IEA's project estimate](https://www.iea.org/commentaries/driving-down-the-cost-of-carbon-removal-why-innovation-matters) is $500 to $1,900/t in a discussion of removals. Its 1% values are **$5 to $19/t**. Use $5 as a demanding front-end screen. A plant-gate cost below it still leaves transport, storage, verification and emissions to account for. The range describes heterogeneous projects. No single project supplies a denominator for a verified 99% saving here.
* [Keith et al. (2018), Tables 1 and 3](https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf#page=10) give an explicit technical reference, Case C at 15 MPa. Use $113/t and $124/t at $30 and $60/MWh respectively, in that study's 2016 dollars with $3.50/GJ gas, 90% utilization and 7.5% annual capital recovery. These are mature modeled costs. Their 1% levels are **$1.13 and $1.24/t**. Keep 400 ppm, 74.5% single-pass recovery, throughput, contaminant limits and water specification for a matched claim. The exact product specification must be confirmed for any procurement comparison.

The $5 and $19 cases are target sensitivities evaluated at a specified electricity price. They do not convert one study's currency year or scope into another's. No offset sales, commodity revenue, subsidies or free connected infrastructure are used to make a price pass.

Use 420 ppm as a round dry-air design point and vary it. [NOAA's atmospheric series](https://gml.noaa.gov/ccgg/trends/global.html) reports dry-air mole fractions. Confirm the local inlet with a measured blank and guard against nearby exhaust and rebreathing the product. A dry mole fraction x in moist air at total pressure P gives CO₂ pressure x(P − RH × saturation pressure). Use dry flow throughout the carbon balance.

## Three services

1. **Uptake.** Carbon entering a solid or solution over one exposure. The price of the collector alone is a component price.
2. **Concentrate.** Metered gas after regeneration, returned to atmospheric pressure with purity, moisture and recovery measured. A low partial pressure or a gas purge can hide substantial downstream work.
3. **Delivery.** Dry compressed CO₂ at 15 MPa. The calculation below uses pure CO₂ as a reproducible reference. An actual mixture requires phase and impurity checks.

## A reversible calculation

Use ideal dry gas at 1 atm and fixed temperature, treating all non-CO₂ species as one component. For one mole of CO₂ recovered, let inlet x, recovery r and product purity y be fractions. Define F = 1/(xr), P = 1/y and reject fraction z = (1/r − 1)/(F − P). With m(x) = x ln x + (1 − x) ln(1 − x), the increase in mixing free energy divided by RT is

    P m(y) + (F − P) m(z) − F m(x).

Each ideal mixture's Gibbs energy is the sum of its pure-component contributions and RT times the mixing function. The pure-component terms cancel by conservation. For y = 1, r approaching zero gives −ln x. With finite recovery and dilute feed the increment over this limit is 1 + (1 − r) ln(1 − r)/r to leading order in x. See [House et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3251141/) for the minimum-work framework and [the combined-process efficiency discussion](https://www.sciencedirect.com/science/article/pii/S2772656823000155) for accounting boundaries.

For dense delivery add the Gibbs difference for pure CO₂ from atmospheric pressure to 15 MPa at the same temperature. [The property calculation](fluids.py) uses [CoolProp HEOS](https://coolprop.org/fluid_properties/fluids/CarbonDioxide.html). At 25 °C separate integration of v dp, split at the vapor-liquid transition, gives 61.991028 kWh/t versus 61.991027 from the Gibbs difference. The low-pressure mixture calculation neglects fugacity corrections. Refrigeration, imperfect compression, purification and air-side losses are excluded.

| Dry air | Recovery | Separation to pure gas, kWh/t | Compression, kWh/t | At $30/MWh, $/t |
|---|---:|---:|---:|---:|
| 400 ppm, 20 °C | 74.5% | 128.55 | 59.73 | 5.65 |
| 420 ppm, 25 °C | Limiting small fraction | 121.66 | 61.99 | 5.51 |
| 420 ppm, 25 °C | 25% | 123.80 | 61.99 | 5.57 |
| 420 ppm, 25 °C | 74.5% | 129.98 | 61.99 | 5.76 |
| 425 ppm, 25 °C | 74.5% | 129.80 | 61.99 | 5.75 |

At 420 ppm and 74.5%, each tonne needs 1.777 million m³ of dry air at 25 °C. A 10 Pa pressure loss adds 7.59 kWh/t at 65% fan efficiency. Reducing recovery to 25% saves 6.18 kWh/t of reversible separation but adds 15.03 kWh/t of fan energy at the same pressure drop. Any large-flow design should price both effects together.

Under these boundaries with electricity as the only work source the break-even tariffs with **nothing left for hardware** are $26.05/MWh at $5 and $5.89/MWh at $1.13. At $30/MWh even reversible compression alone from 1 atm costs $1.86/t. Thermal or moisture-driven devices can substitute other free energy for electricity. The calculation imposes no universal dollar floor on such a device. Its reservoirs and other services must be metered.

## How much water would have to move?

With two isothermal water reservoirs of activities a and b, b > a, the maximum work per mole transferred from b to a is RT ln(b/a). To release pure CO₂ reversibly at partial pressure p, replace the final compression term with RT ln(p/1 atm). Dividing by RT ln(b/a) gives the least **net transfer** of water per mole of CO₂ for humidity-only separation using those reservoirs. Gross water adsorbed and fresh water withdrawal can differ.

At 25 °C, 420 ppm, 74.5% recovery and p = 5 kPa, humidity boundaries of 15% and 80% require at least 3.165 mol/mol, or 1.296 t water/t CO₂. Subsequent reversible compression still needs 109.07 kWh/t. As a check, 82.90 kWh/t of humidity work plus that compression gives the same 191.97 kWh/t. Liquid water at unit activity changes this bound. Air leaving at higher humidity, finite heat exchange and losses reduce the available work.

Run `python3 -B service.py` for [minimum work](minimum.csv), [price ceilings](ceilings.csv) and [water transfer](water.csv). Recovery 0 is the limiting ratio, with infinite feed. Negative residuals mean that the preceding charge alone consumes the budget. The small [property table](fluids.csv) can be regenerated with `python3 -B fluids.py` and CoolProp 7.2.0. Everything else in this calculation uses the standard library.

## A device-independent utility test under specified inputs

Take the same isothermal dry-air feed. Permit only electricity E in kWh/t and heat Q in GJ/t supplied at absolute temperature U, rejecting heat at ambient T. With no other exergy source or credit, available work cannot exceed E + (1−T/U) Q/0.0036. The required minimum W is in [the work table](minimum.csv). If electric and thermal prices are e in $/kWh and h in $/GJ, every such process costs at least

    W × min(e, 0.0036 h/(1−T/U))

for those utilities. This follows by pricing each unit of available work at the cheaper rate. It grants ideal conversion and zero equipment cost. Cold, humidity, pressure, chemical reagents and other free-energy inputs have to be included if present. A reported cheap tariff is not evidence that enough power or heat is available on that schedule.

At 25 °C ambient and 110 °C supply, the Carnot factor is 0.22185. With $30/MWh electricity, heat must cost less than $1.849/GJ to beat electricity per unit of *reversible work*. At $2/GJ, ideal integrated separation plus pressurization already costs at least **$5.759/t**. At $1/GJ that bound drops to **$3.115/t**. This does not exhibit a feasible process.

If instead dry CO₂ must first reach one atmosphere and a separate electric compressor supplies 15 MPa at 75% reversible efficiency with no heat credit, use the cheaper unit for separation only. At $1/GJ and the same tariff, even ideal separation plus that compressor costs **$4.589/t**. The residual $0.411/t must cover fan work, capital, losses, media and operations, before storage. See [the two price boundaries](exergy.csv), rebuilt by `python3 -B exergy.py`.
