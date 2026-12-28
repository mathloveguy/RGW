# Selecting the pressure and air controls

[Physical equations](MODEL.md) · [Operating assumptions](ACCOUNTING.md) · [Locked comparison](TRIAL.md) · [Top five designs by screen](shortlist.csv)

## What was searched

Use a scrambled five-dimensional Sobol sequence with seed 2081 for 512 parameter sets. For point (a,b,c,d,e) choose initial u/L = 2 × 7.5ᵃ per second, hot temperature 85 + 35b °C, final total pressure 2.5 × 16ᶜ kPa, late velocity factor 0.30 + 0.67d and a throttle trigger at instantaneous recovery 0.28 + 0.60e. Pair every controller with its fixed-speed control. The **only** difference within this pair is whether it can throttle after 90 s.

Each runs at an artificial pressure of 100 kPa, 420 ppm dry CO₂, five temperatures from 15 through 35 °C, five relative humidities of 20, 35, 50, 65 and 80%, and four binary interaction hypotheses. This yields **102,400** simulated cases. The ice-free climate grid is deliberately independent of any actual site's frequency distribution. The two and three pressure choices in this first search are reselected after seeing each equilibrium release. This grants perfect information. Only the [separate weather comparison](TRIAL.md) freezes the settings.

[Exclusions](cases.csv) retain the full count. 74,438 cases pass. Of the remaining 27,962, there are 12,324 without an acceptable air endpoint, 4,660 without lean-inventory convergence, 3,412 with insufficient starting pressure, 5,066 above the pressure screens and 2,500 outside the dry quality screen. A convergence failure is unresolved physics or numerics. It earns zero output here without proving that a real material would fail.

## What was optimized

Treat each climate in a material model as 1/25 of the available calendar, even if it cannot run. Require at least 20 accepted climates for **each** material hypothesis. For each feasible control and each price case, average variable charges by accepted product mass, retain the fixed annual costs on idle days, and choose **one common bed thickness** in the interval 6–30 mm to minimize the highest subtotal among the four material hypotheses.

The [contact equations](MODEL.md) imply each variant's score is constant + A L² + B L³ + C/L. The maximum of these convex functions is convex. The numerical thickness search exploits this property. Each design's score is in sample. No claim is made that this finite candidate set solves the continuous engineering problem. The 0.6 mm particle and dry density give only ten nominal diameters at the thin limit. Validate the pressure law and flow distribution there.

## Decision

| Price case | Best fixed speed, one line | Best fixed speed, three | Best throttle, one | Best throttle, three |
|---|---:|---:|---:|---:|
| Engineering | $78.35 | $74.79 | $79.41 | $76.12 |
| Stretch | $14.30 | $13.52 | $14.36 | $13.45 |
| Energy only, no heat recovery | $41.77 | $39.01 | $39.95 | $37.87 |

All numbers are **partial USD per gross tonne**, at 15 MPa with the idealized pressure and purity convention. See [components](selection.csv). The best engineering score contains $6.19 electricity, $34.65 heat, $30.88 media and $3.07 area per tonne. The best stretch score contains $4.14 electricity, $7.47 heat, $0.79 media and $1.05 area. Rounding can change their sum. The adverse modeled interaction in these winning cases is the independent one.

The spread between the two best stretch fan controllers is too small to justify depending on precise airflow control. The engineering result favors a higher-throughput bed even at additional fan expense. Retain fixed speeds for the next comparison and test a cheaper pressure arrangement first. **Differences between independently optimized columns cannot be booked as the saving from a valve.** The [same-bed file](same_bed.csv) reprices each winning three-line control at unchanged feed and release.

## Numerical checks and measurements to replace

In the [central assay](assay.csv) the nominal 28 cells, 10 s air step and 5% withdrawal step were refined once to 56 cells, 5 s and 2.5% with tighter cycling convergence. The model-1 A yield changes from 1.1485 to 1.1514 mol/kg, and three-line ideal work from 35.56 to 34.93 kWh/t. A separate half-rate assumption changes the yield to 0.801 mol/kg and raises heat from 8.56 to 11.40 GJ/t. The B yield changes from 1.072 to 1.074 under mesh refinement and to 0.950 at half rate. This checks numerical sensitivity at one condition. No field confidence interval follows.

All central carbon and water balance arithmetic residuals are below 4 × 10⁻¹¹ mol/kg, before the independently tabulated lean-inventory mismatch. Separate AI calculation reproduced the nominal A three-line work and the associated cooler heat from the stored slices. It also identified the importance of the pooled dry specification and the altered middle pressures. No independent engineering review, physical run or net removal has occurred.
