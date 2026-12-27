# A pressure and heat test for a second sorbent

[Project](README.md) · [Cement cost basis](CEMENT.md) · [Calculation](materials.py)

**Follow-up.** [Wet-cycle modeling](humid/README.md) leaves 9 bar CO₂ delivery unresolved at kiln humidity. [Including fabrication, installation, delivery equipment and sorbent replacement](humid/COST.md) raises the original dry estimate to $7.82/t before several plant costs.

**Test dmpn–Mg₂(dobpdc) for sustained release at 9 bar CO₂ and 140 °C.** The proposed design transfers hot lean solids' sensible heat to incoming loaded solids, cools and dries the pressurized product, then compresses to 15.27 MPa. It would avoid the low-pressure compressor stages only if desorption occurs at pressure. No cited test delivers that combination.

## Recheck the published heat estimate first

[Milner et al. (2017), supporting information §6, p. S30](https://escholarship.org/content/qt68k0p0pz/qt68k0p0pz_noSplash_de1d1d1ad8929dd0220f25f4f2c08410.pdf#page=43) give a dry working capacity of 2.91 − 0.49 = 2.42 mol CO₂/kg solid between 40 °C at 0.15 bar CO₂ and 100 °C at 1 bar CO₂. They estimate 88 kJ/kg solid for heating and use 71.5 kJ/mol as the average isosteric heat across the working interval.

| Calculation per kg of solid | Printed | Using mol CO₂ as the basis |
|---|---:|---:|
| Desorption, kJ | 136 | 71.5 × 2.42 = 173.03 |
| Including heating, kJ | 224 | 261.03 |
| Total per tonne of CO₂, GJ | 2.10 | 261.03 / (2.42 × 44.0095) = **2.45** |

Figure S8 derives heat at fixed CO₂ loading from isotherms. The printed 136 happens to match 71.5 × (2.42 / 1.27), where 1.27 is moles of CO₂ per mole of framework. The reason for the discrepancy is unconfirmed. Independently dividing 88 by 2.42 and adding 71.5 gives the same 107.86 kJ/mol CO₂ as the table. The [related patent application, Example 1](https://patents.google.com/patent/CA3053527A1/en) reports about 2.4 MJ/kg with the same inputs. Use the higher calculation pending clarification. The difference adds $1.52/t if all incremental heat is purchased at the screening price. This is a unit check on an estimate, not calorimetry.

## Two conditions that must hold together

Assume, favorably, that the full 2.42 mol/kg is still available at 140 °C and 9 bar, the mean heat remains 71.5 kJ/mol and heat capacity averages 1.5 kJ/kg/K. Keep the same compression model and 1.344 GJ/t steam-equivalent allowance as in [the cement screen](CEMENT.md). This extrapolates both a different gas and a new pressure. It does not establish 95% recovery on a wet kiln stream.

1. **Pressure.** At the residual loading of 0.49 mol/kg, the equilibrium pressure must reach at least 9 bar. From 1 bar at 373.15 K, the ideal-gas Clausius–Clapeyron estimate requires an average heat magnitude **at this loading** of at least `R ln(9)/(1/373.15 − 1/413.15) = 70.41 kJ/mol`. This assumes a reversible isostere. Equality provides no driving force. Using [pure CO₂ fugacities](properties.py) instead of pressures gives 70.02 kJ/mol. The underlying fits in Figures S7–8 use 40–60 °C. Verify the high-temperature isostere, hysteresis and release rate directly. The 71.5 average over loadings cannot establish this condition.
2. **Energy.** At 9 bar, modeled compression alone costs $2.906/t. Heating requires `[71.5 + (1 − r) × 1.5 × 100 / 2.42] / 44.0095` GJ/t. At 75% sensible recovery, utilities cost $5.67/t. The $4.94 gross test permits at most **64.12 kJ/mol** mean heat at that recovery, already below the assumed 71.5. At 90%, the permitted mean rises to **73.42** and modeled utilities fall to **$4.75/t**. These are different constraints on the shape of the isotherms.

At 90% recovery, **0.422 GJ/t** must still be supplied beyond the assumed surplus heat. Uncaptured gas exceeds the [0.185 GJ/t direct-emissions allowance](CEMENT.md#heat-available-to-a-new-process). Any qualifying replacement heat must also fit the economics.

## How little room remains at 90% recovery

Each column below spends the **entire** remaining margin on one item. These allowances cannot be combined. No quote or sorbent price is implied.

| Target | Left after utilities | Maximum total overnight investment | Maximum exchanger price at 10.5 W/m²/K | Minimum full cycles at $1/kg sorbent |
|---|---:|---:|---:|---:|
| $4.94/t gross | $0.19/t | $2.06m | $4.78/m² | 49,305 |
| $5.84/t kiln service | $1.09/t | $11.77m | $27.39/m² | 8,611 |

The exchanger model needs 4,511 kW/K. The lifetime calculation divides 1,000,000/(44.0095 × 2.42) kg of solid cycled per tonne by the margin and assumes constant capacity. Even $1/kg is only a stress case. Include attrition, cooling, moving solids across pressure boundaries and replacement downtime in a real design.

**Water can decide the test.** Another 0.0436 GJ/t consumes the gross margin. At an illustrative 40 kJ/mol net cost for cycling water, that permits only 0.048 mol H₂O per mol CO₂, or **0.209 g water per 100 g solid per cycle**. The service margin permits 1.197 g/100 g. [Figures 6–8 and S38](https://escholarship.org/content/qt68k0p0pz/qt68k0p0pz_noSplash_de1d1d1ad8929dd0220f25f4f2c08410.pdf#page=7) show extra mass under humid conditions and short high-temperature cycling. A mass increase can include retained water. The reported 97% after 100 cycles with 140 °C regeneration is diamine loading. Neither observation measures cyclic water release at 9 bar. [Separate SO₂ saturation tests](https://doi.org/10.1021/jacs.2c07498) also make pretreatment a cost question.

**Next evidence.** Seek raw paired CO₂ and H₂O outlet balances at the target pressure and a wet breakthrough curve down to 5% residual kiln CO₂ flow. Require retained working capacity through repeated cycles, residual loading, temperature history, pressure losses, actual heat recovery and installed cost. Reject the stated design if the delivered dry loading falls short of 2.42 mol/kg unless a revised balance closes. A companion control at 1 bar and 100 °C would isolate how much capacity is lost by raising pressure. Recalculate all inputs together before claiming a cost reduction.
