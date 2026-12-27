# Does a finer design search change the decision?

[Decision](README.md) · [Stages](STAGES.md) · [Cooling and fabrication](TANDEM.md)

**At the stated prices, the common-pressure design with new cooling still exceeds $5.84/t even in a favorable relaxation.** Sharing existing cooling equipment changes the answer to an open question. This is a conditional cost calculation for one architecture. It says nothing definitive about solvents, mechanical heat recovery, pressure cascades or other sites.

## Relax the design

Give every infinitesimal CO₂ cut its own reversible sharp step. Dry the original wet feed free of charge without removing inert gas. Deliver all CO₂ without leakage into a **common header** at P = 1–70 bar. Use common isothermal adsorption at A = 30–65 °C and desorption at T = 90–151.04 °C. Keep the 20% driving margins on each end, 30 °C sink and 151.04 °C steam. Require effective hot fugacity ≥ 0.80 P. A [pure CO₂ property check](model/sensible.py) gives minimum 0.831 on integer temperatures and pressures. This is a condition on the hot gas, with no guarantee for steam-rich mixtures.

For x mol removed per mol raw feed, dry CO₂ fraction is (0.3075−x)/(0.9405−x). Its negative logarithm increases. Every finite section sized for the outlet requires at least the average over that section. Integrating from 0 to 0.292125 gives a mean of 1.78579717. With absolute temperatures in the inverse terms, the mean isostere magnitude in kJ/mol satisfies

    h ≥ R [ln(0.8 P / 0.8²) + 1.78579717] / (1/A − 1/T).

Assume the heat per mole is at least this value and all reaction heat needs external supply and rejection. Allow up to 2.42 mol/kg delivered, at least 1.5 kJ/kg/K active heat capacity and no water swing, pressure drop, inert purge, shell, drying hardware, waste or downtime. Grant a 360 s cycle, $6/kg at ten-year replacement, $500 per installed kW/K, [low compressor and benchmark staffing assumptions](COST.md) and the [specified cooling charges](TANDEM.md#heat-rejection-and-optimization). For the solid inventory the design class assumes a cycle no faster than 360 s. A separate test deletes every solid purchase.

With v the unrecovered sensible fraction, required heat is at least h/44.0095 + s v GJ/t where s = 1.5(T−A)/(44.0095 × 2.42). Thermal conductance includes the balanced recuperator C(1/v−1) and reaction surfaces K h [1/(A−30) + 1/(151.04−T)]. K is mol/s and C = 1.5 K/2.42 kW/K. Omit all trim surfaces. Purchased heat starts at 1.34352 GJ/t. Apply the direct-emission allowance through 1.52831 GJ/t. For v the variable cost is a positive multiple of 1/v plus a piecewise linear function. Test both stationary points, the steam boundary and the largest permitted v.

## Cover the continuous ranges

[bound.py](model/bound.py) splits pressure into 1 bar intervals and each temperature into intervals of 0.25 K. In each box use the low pressure end for lift and high end for compression electricity, equipment and cooling. Reversible compression work decreases with inlet pressure at fixed temperature because the pressure derivative of Gibbs energy is positive volume. Use the largest inverse-temperature difference, smallest sensible span and largest exchanger approaches, even though they need different corners. These choices lower cost and relax the emission constraint. Retain the least value across all potentially feasible boxes. No point in the box need attain that value.

| [Conditional lower estimates](results/bound.csv) | USD/t |
|---|---:|
| Main case | 6.243 |
| All solid supplied free | 6.137 |
| No charge for cooling the incoming kiln gas | 5.909 |
| Both concessions together | 5.803 |
| Existing cooling available, pay only variable costs | 5.077 |
| No step driving margins | 5.627 |
| Reference exchanger price of $2,062/kW/K | 9.258 |

The main estimate increases from $6.127 at 1 K to $6.202 at 0.5 K, $6.243 at 0.25 K and **$6.263 at 0.125 K**. A separate AI calculation verified the 1 K result by numerical quadrature and direct optimization over heat input. These are floating-point estimates. A value below $5.84 leaves the possibility open without establishing a design.

For [shared cooling](results/shared.csv), [shared.py](model/shared.py) retains 12 integer-spaced cut endpoints, 0.0352 mol net water per mol CO₂ and 143.1 W/kg/K. It charges the thermal contact inventory, with two sides on the recuperator, and drops the independent duration requirement. It bounds the sensible heater and cooler terms using ln(1 + v x) ≥ v ln(1 + x). At 0.25 K the result is $5.49. At 0.125 K it is $5.51. This small interval of economic interest merits a [physical design test](TANDEM.md), especially for pressure recovery, mass transfer and the price of a qualified thermal surface.
