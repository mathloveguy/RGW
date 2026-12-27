# What replaces the $0.25 allowance?

[Decision](README.md) · [Original calculation](../humid/DESIGN.md) · [Peak flow](COLUMN.md) · [Code](model/plant.py)

**The original wet design spends $7.36/t before pressure transfer.** The 66 bar case also fails the [isolated-bed material balance](PRESSURE.md). This figure measures the budget gap if gas transfer were free.

## Keep the comparison fixed

Use [NETL CM95-B6](../CEMENT.md) as the same-service denominator. Target $5.84 in November 2022 per metric tonne captured from the original kiln, 954,035 t/y at 85% availability. The full-load rate is 128.13 t/h. Retain 95% net kiln collection, 99.95 mol% CO₂ with at most 500 ppmv water at 30 °C and 15.27 MPa absolute. The comparison stops before transport and storage. The distinct gross-unit $4.94 test remains unmet.

Use 8.84% capital recovery on overnight plant cost and 3.106% annual maintenance, tax and insurance. A $1m installed item therefore costs $0.1252/t. Use 6.56% real discounting over 30 years and exact renewal dates for consumables. Do not charge a second installed-capital allowance on first fill. Energy stays at $67.28/MWh and $4.61/MMBtu. Keep the original assumed 1.34352 GJ/t host heat. Allow at most 1.52831 GJ/t total under the original ideal gas heat and direct-emissions test.

| 66 bar, 34/145 °C, 24 modules | Change, $/t | Sum, $/t |
|---|---:|---:|
| Earlier estimate including open items | | 5.78729 |
| Remove placeholder once | −0.25000 | 5.53729 |
| [210,000-cycle limit](results/lifetime.csv) | +0.04626 | 5.58355 |
| [Pressure enclosures](VESSEL.md), $9.393m installed | +1.17618 | 6.75973 |
| [Feed, residue and product paths](SWITCHING.md), $4.757m installed | +0.60467 | **7.36441** |
| Replace three-path charge with two extra branches per module | +0.12392 | **7.48833** |

The subtotal through media includes $1.17548/t for fabricated thermal hardware, $0.18761 for first fill and $0.19829 for replacement. The latter is for purchases in years 9.055, 18.110 and 27.165. Changing a lot costs no downtime here. The shells last 30 years in this table. A [210,000-cycle shell sensitivity](cyclic/CYCLIC.md) adds $0.802/t. Pressure containment and cycle life are separate qualifications.

The last row assumes one use of each extra branch per cycle. It provides no pressure transfer schedule. Replace the entire gas-switching charge with the [appropriate timed case](OUTLETS.md) when testing a specific path. Do not add the $0.729/t twice. Other documents calculating a ten-year media case retain that comparator explicitly.

## Re-optimize before rejecting the idea

[Grid](results/grid.csv) uses the original $300 per installed kW/K, $6/kg media, earlier of ten years or 210,000 cycles, and the [earlier dryer](../humid/TANDEM.md). Neither price is a quote. The case labeled −1 for levels transfers all pressurized free gas instantaneously at zero cost. A zero is isolation. Positive values denote the [equal-volume ladder](OUTLETS.md). Cold and hot valve exposure fractions are fixed at the reference values in this grid.

| Favorable counterfactual | bar | $/t |
|---|---:|---:|
| Full pressure credit, 2.42 mol/kg, 24 units | 40 | 7.073 |
| Same, cheap shell transfer and undated valve list | 59 | 6.171 |
| Also allow different swing, original hardware prices | 40 | 7.037 |
| 25 equalizations, no transfer time, original hardware prices | 28 | 7.656 |

The [second search](results/routes.csv) varies unit count, pressure, humidity, swing, temperatures and cooling rise. It checks simultaneous thermal duty with the integer number of units active on each side, charges transfer time for explicit paths and charges the low-pressure valve branches once each. At the original gas volume the separate-shell case with coolant switching, 85 ft pump head and perfectly free pressure transfer costs **$7.174/t at 39 bar** or **$7.657 at 66 bar**. Even reducing head to 20 ft gives $6.863 at 39 bar.

At 0.25 L/kg, using a [common heat and pressure surface](WALL.md), 20 ft head, four ideal transfers and three lower outlets gives $6.053 at 59 bar. The light combined surface assumes a 275.9 MPa economic index, $6.23/lb and $150 per installed kW/K. Bill the larger of two price estimates only if one assembly covers both functions. The price cannot be used for separate purchases. The [wet 66 bar challenge](GATE.md) returns to separate purchases.

### Model details

At each heat recovery fraction the plant model sizes inventory as mass flow times cycle period. Reaction times use the slower of heat-transfer and kinetic limits, with a jointly optimized pair of contact times. Recovered sensible heat needs time on both sides. A purchased dollar of conductance is counted once. Heating and cooling the pressure wall increases the required sensible recovery. The separate-wall sensitivity scales thermal mass from a 1,200 s reference. The common-wall case uses the pressure metal directly.

Utility costs follow [water and steam switching](UTILITIES.md). The full plant cooling balance already includes an average pump. Add only excess equivalent pump power. Thermal circuits are distinct from gas valves. The assumed shared cooling plant, negligible product pressure loss, ideal recuperator sequencing, membrane scale-up, multiple sharp material steps and absence of extra purge losses are favorable. At the 40 bar cost-class boundary even a small pressure allowance could change valve prices.

The [search](model/explore.py) samples operating points, refines five good neighborhoods and revisits selected recovery fractions including media purchase dates. Prices are discontinuous in module count, valve bank, calendar date and active-bed count. These are tested designs, with no global minimum or synchronized operating schedule certified. See [interval estimates](BOUND.md) for a more restricted mathematical test.

## Could inlet heat buy a smaller exchanger?

In a separate [split preheater](model/inlet.py), heat a fraction u of the rich solid against kiln gas at 160 °C. Recover heat to the other fraction from the full lean stream. With heat capacity rate C, temperature span D and unrecovered fraction v, feed gas supplies u C D(1−v). Lean-to-rich conductance becomes C(1−u) ln[1+u(1−v)/v]/u. The lean trim cooler sees the larger residual temperature. Price the raw-gas exchanger by logarithmic mean temperature difference, including extra transfer time and fan work. Use average kiln heat capacity 91.15 kW/K, based on the original [kiln stream](../CEMENT.md).

[Cooling the gas by up to 60 K](results/preheat.csv) at $6,000 per installed kW/K and 500 Pa additional drop reduces the free-transfer 66 bar anchor from $7.364 to $7.164. This assumes the displaced gas heat is additional to the host steam opportunity and leaves total site heat rejection consistent. If the gross heat comes from the same source the resulting 1.649 GJ/t exceeds the limit. Even an aggressive $2,062 per kW/K and 250 Pa fails to reach the target. No credit for this option enters the final nine-bed result.
