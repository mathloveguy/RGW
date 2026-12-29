# The least expensive purchased-power case after partial compression

**Even the lowest available energy price in the 42-location panel exceeds the $5/t budget for the following reference process.** It uses a dry CO₂/N₂ product, a reversible separation stage and a reversible gas compressor. The result is conditional on the chosen product, utility supply and equation of state. It is useful because it does not depend on the purchase price, loading or lifetime of an amine.

[All 168 price tests](delivery.csv) · [Calculation](delivery.py) · [Atmospheric product](MARGIN.md) · [Separation derivation](../boundary/README.md) · [Full plant](../service/README.md)

## Give the plant more favorable conditions than its design

Use a cyclic separator operating on 420 ppm dry air, without net withdrawals of chemical or environmental exergy beyond the purchased utilities. For each year grant the lower limit of vanishing CO₂ recovery and the most favorable eligible hour for each step independently. Charge nothing for water removal, pressure loss, any equipment or continuing from 2 to 15 MPa. Ignore the finite throughput required to amortize investment. Test two fixed dry fractions p of 0.95 and 0.995.

1. Apply the dilute ideal-mixture work RT d(p,0.000420)/p per mole CO₂ at the intake pressure, with the other components lumped into one species. Grant compression to 120 kPa for free. All intake pressures in the eligible data are below this.
2. At fixed composition p, integrate the dry-gas pressure step from 120 kPa to 2 MPa at constant T. For a stream containing p CO₂ and 1−p nitrogen, the work in MWh/t CO₂ is [g(T,2 MPa) − g(T,120 kPa)]/(p × 0.0440095 × 3.6 × 10⁶), using molar Gibbs energy in J/mol. Use [CoolProp 8.2.0](https://coolprop.org/fluid_properties/Mixtures.html), HEOS, gas branch, at each distinct observed temperature from 5–45 °C. As a check, independent Simpson quadrature of v dP over log pressure at 5 °C gives 39.4641 versus 39.4644 kWh/t at 99.5%. At 95% it gives 41.4383 versus 41.4385.
3. Price the sum at the lowest cost per MWh of work available from metered electricity or the local **delivered** heat proxy at up to 393.15 K. Allow the best Carnot factor in the series. The [regional table](README.md) has 42 power and 17 gas observations. A missing heat series permits an electricity-only comparison. It does not imply that another heat service cannot be purchased.

| Lowest price case | Separation kWh/t | Partial compression kWh/t | Energy $/t | Maximum electricity $/MWh for $5 |
|---|---:|---:|---:|---:|
| Cairo 2023, 95% | 110.46 | 41.45 | 5.371 | 32.91 |
| Cairo 2025, 95% | 110.58 | 41.50 | 5.376 | 32.88 |
| Cairo 2023, 99.5% | 113.05 | 39.47 | 5.392 | 32.78 |
| Cairo 2025, 99.5% | 113.17 | 39.52 | 5.398 | 32.75 |

Cairo 2025 at 99.5% has room for only **71.5%** of this already truncated reversible compression duty after buying separation at $35.35/MWh. A smaller compressor or better energy recovery cannot supply the missing work inside this cycle. If the route ends at atmospheric pressure, use the separate [hourly capital test](MARGIN.md). Recalculate if electricity is supplied at lower cost, chemical work is consumed, gradients such as unsaturated air drive the cycle or the carbon is stored as a solid.

This is an engineering screen of specified stages. The ideal atmospheric separation law and real binary gas compression are separate approximations. A different impurity mixture, nonisothermal outlet, pressure-coupled reactor, combined heat and power or mineral product calls for a complete exergy balance at its own boundary. No globally universal impossibility or statistical confidence interval follows from these 42 price proxies.

Run `python3 -B delivery.py` with CoolProp installed and the supplied hourly histories and price table.
