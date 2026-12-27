# How far can the original architecture move?

[Decision](README.md) · [Interval program](model/envelope.py) · [Numerical replay](model/replay.py)

**The conditional floor is $5.917/t for the reference family.** This answers whether fine pressure, swing and temperature tuning can overcome the gap at the assumed equipment prices. It does not rule out the radically different high-density, lower-cost [nine-module proposal](PULSE.md).

## Conditions

Keep the reference 320 kg/m³, up to 3 mol/kg swing, $6/kg media with a full ten years per lot, $300 per installed kW/K, conductance limited to 143.1 W/kg/K and the original kinetics. Use 12 serial layers, the original 0.8 driving factor on each side, 0.0352 water per CO₂ at 47 kJ/mol, full staffing, fixed gas valve exposure fractions and the separate reference steel barrel. For the first result use cuts at integer percentage points. Take hot fugacity at least 0.87 times total pressure and assume nonincreasing compression cost. The property table supports this for pure CO₂ at sampled points. That assumption is **not established in wet gas**.

Examine 15–70 bar, 32–50 °C cold, 125–150 °C hot and positive swings to 3 mol/kg. Each interval gets the most favorable endpoint separately for heat lift, heat-transfer driving force, sensible span, pressure metal, valve price class, specific inventory and compressor cost. Minimize the installed main-path cost over 4–100 modules. Drop installation on the pressure shell and use the lowest allowed price per pound at 920,000 lb. The pressure metal index is 140 MPa. Count neither drying, condensation, lost CO₂, purge, extra gas transfers, utility switching, supplementary cooling plant nor valve renewal. Grant free pressure recovery.

## Check the minimization

Let C be the solid heat-capacity rate, v the unrecovered fraction, s the full sensible duty per tonne, d reaction duty and g = 1000/143.1. Charge the greater of minimum kinetic inventory and minimum simultaneous reaction inventory. Recovering sensible heat requires C(1/v−1) conductance and twice that times g as active mass. Trimming needs C ln(1+v ΔT/approach) on each side. Replacing each logarithm with v ln(1+ΔT/approach) lowers it by concavity.

The cost per interval is bounded below by a constant plus A(1/v−1) + Bv + fuel × max(0,d+sv−host). On each side of the host-heat kink the minimizer is the square root of A over the applicable slope, clipped at the kink and permitted duty. The [results](results/envelope.csv) give $5.720, $5.833, $5.877 and $5.917 at progressively finer grids. The last pass checks 50,328,240 eligible boxes at 0.125 K and 0.05 mol/kg. The stored duty column is reaction only.

A [separate implementation](results/replay.txt) uses the closed kinetic optimum, a different cut dynamic program and derivative bisection. It reproduces $5.877135 at 0.25 K and 0.1 mol/kg. For continuous cuts, round the boundaries down to a 0.1 percentage-point mesh. The change in weighted endpoint penalty is at most the log-concentration span divided by 950. This allows a favorable continuous-cut value and gives **$5.873624**.

For the wet sensitivity lower the assumed fugacity ratio to 0.80, separate the 40 bar valve-class boundary and count the 1 kPa fan and just the first condensation to 20 °C. The replay yields $5.901 at 0.0352 water and $5.859 at 0.028. Neither bound applies if those assumptions or cooling duties change. These are floating-point checks of a conditional model. They give no universal thermodynamic or market price limit.
