# Can faster cycling or a thinner bed be enough?

[Calculation](floor.py) · [Numerical bounds](bounds.csv) · [Isotherms](../amine/MODEL.md) · [Replacement](../wear/README.md)

**The reference room-temperature response misses $5/t even with free regeneration energy under the specified price and rate limits.** This bound covers varying cycle lengths and all positive bed thicknesses and fixed air velocities in a packed-bed model. A low floor cannot demonstrate feasibility.

| Response ceiling | Idle per cycle | Media, face and fan floor at $12/MWh | Including ideal electric work | Including ideal work at $30/MWh |
|---|---:|---:|---:|---:|
| Reference, all fitted sites and fast contact | 0 s | $2.32 | $4.63 | $8.49 |
| Reference, room equilibrium | 0 s | $8.35 | $10.66 | $14.73 |
| Same | 900 s | $14.17 | $16.48 | $20.80 |
| 7269, reference prices | 0 s | $2.78 | $5.09 | $9.00 |
| Same | 600 s | $4.72 | $7.03 | $11.13 |
| 7269, stretch prices | 600 s | $0.55 | $2.86 | $6.56 |

Rounded USD/t. The reference price is $7.64/kg for two years of unimpaired operation, $30/m² face, 7.5% capital recovery. Stretch terms are $0.30/kg, five years and $5/m². With reference pricing even the putative 7269 operating at half speed would miss $5 at $12/MWh under the all-electric comparison. Price, life and transport rates must be measured together.

## Assumptions

Each bed has a recoverable carbon inventory x between 0 and M mol/kg. Require dx/dt ≤ min(f, a(M−x)) during contact and −dx/dt ≤ b x during release. Here f is all inlet CO₂ per dry kg per second. Rates a and b are upper bounds on effective relaxation. Only periods during which neither operation occurs count as idle τ. If preheat already releases gas, it cannot also count as idle. Exclude bypass production and uncharged starting inventory. For a bed with mobile void gas the bounds must cover the same inventory across **both** operations. Rapid emptying of free gas is not automatically governed by the sorbed-phase rate.

Grant the reference all-sites case 4.667 mol/kg and the fastest model air rate up to 65 °C. The room case uses the one-water model at 25 °C, 50% RH, 420 ppm dry and 1 atm, 1.345 mol/kg and 0.000501/s. Both assume b = 0.010/s. Synthetic 7269 gets all 2.939 mol/kg, half its nominal air rate at 25 °C and b = 0.003/s. These ceilings on the effective inventory must be checked. Room parameters need not bound other humidity or temperature histories.

The first price column grants the full dry-air CO₂ concentration even in humid air. The last two also impose [isothermal binary separation at ≥74.5% recovery and pure delivery to 15 MPa](../physics/README.md), about 191.97 kWh/t. Here electricity supplies all work and fan pressure drop dissipates separately. Additional energy from heat, water activity gradients or chemical reagents changes the argument. Do not add these charges to an existing process work ledger.

## A bound for arbitrary cycle lengths

For a closed series of contact intervals [lᵢ,hᵢ] followed by releases to lᵢ₊₁, set

    w(x) = 1 / min(f, a(M−x)) + 1 / (b x).

Assume each contact increases net inventory and each discharge decreases it. Integrating the derivative inequalities bounds total time below by Σᵢ (τ + ∫[lᵢ,hᵢ] w(x) dx). Indeed, the release primitive is evaluated from lᵢ₊₁ to hᵢ. The sum of all lower endpoint values is unchanged by cyclic permutation. Internal reversals cannot improve the bound because each primitive still advances by at most one unit per second. Credit all cyclic uptake as product.

At proposed average production v in mol/(kg s), output minus v times elapsed time is bounded by the sum over charges of

    ∫[lᵢ,hᵢ] (1 − v w(x)) dx − vτ.

The integrand is concave because w is convex. Its positive region is an interval. Its largest integral over an interval equals the integral of the positive part. Thus the best relaxed rate is the supremum of v satisfying

    ∫[0,M] max(0, 1 − v w(x)) dx > vτ.

Repeating a single interval with derivative limits attained approaches the optimum. Alternating different intervals cannot exceed it. With τ > 0 the root is unique. With τ = 0 evaluate 1/min w directly at x = max(M−f/a, M√a/(√a+√b)). With no supply cap this gives M/(1/√a + 1/√b)².

For positive idle, split at M−f/a. In the supply-limited region take x > v/[b(1−v/f)] with v < f. In the other region solve x² − (M−v/a+v/b)x + vM/b < 0. Integrate the constant and logarithmic terms over each contributing part. The code checks a limiting expression and an interior repeated interval. This is internal mathematical checking only.

## Eliminate thickness and velocity

Let s = u/L be face speed divided by thickness. Then f = s c/ρ for dry inlet molarity c and packing density ρ = 476 kg/m³. The productivity bound R(s) in kg CO₂/(kg year), at 90% availability, is nondecreasing and becomes constant at s ≥ a M ρ/c. For annual media charge p per kg and annual face charge A per m², a lower cost in USD/t is

    1000 [p + A/(ρ L)]/R(s) + e V [10 + α s L² + β s² L³]/(3.6 × 10⁶ η).

Here e is dollars/kWh, V is the dry air volume per tonne at **100% capture** and η = 0.70. Use the [Ergun model](../amine/face.hpp) with 0.6 mm beads, 0.36 void, 1.85 × 10⁻⁵ Pa s and favorable 1.14 kg/m³ density. α and β multiply the linear and quadratic velocity terms. Retain 10 Pa beyond the bed. Granting full capture for minimum flow and 74.5% for minimum separation relaxes both terms. Simultaneous attainment is unnecessary for a bound.

For fixed positive s the expression is a constant plus D/L + B L² + C L³. Its unique optimum solves 2B L³ + 3C L⁴ = D. For each interval of s use its **right endpoint** for productivity and **left endpoint** for fan expense to lower-bound the optimum. At zero fan coefficient allow infinite L. Compare with a value of this relaxed expression at the right endpoint. Split the interval with smallest lower bound until the global difference is ≤$0.002/t. Speeds beyond saturation cannot improve the minimum.

Run `python3 -B floor.py` here with the standard library. The relax_lo and relax_hi columns bracket only the numerical minimum of this relaxed formula. They use ordinary floating point. Replace the rate ceilings, price, downtime and geometry before excluding a real design.
