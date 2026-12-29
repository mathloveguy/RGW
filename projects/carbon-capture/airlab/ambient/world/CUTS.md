# Can separate high-pressure withdrawals rescue a water swing?

[Decisions](README.md) · [Model](METHOD.md) · [Pressure proof calculations](cuts.py) · [Limits](cuts.csv) · [Nine-point experiment](BENCH.md)

**For the proposed isothermal responses, pressure selection alone fails the $5 test.** Even granting reversible compression, free water, zero voids, no equipment charges, $58.50/MWh and $0.30/kg replacement after 25,000 cycles, the bounds are $6.06/t at 25 °C and $5.75/t at 45 °C. They allow multiple pressure cuts, including hypothetical cuts above the highest measured uptake pressure. The results depend on an experimentally testable integral. They do not depend on extending a Toth fit to high pressure.

## First check

At 25 °C, (15.6466 ln(101325/p) + 61.991) kWh/t goes from pure CO₂ at p Pa to 15 MPa. At p = 5,000 Pa this requires **109.07 kWh/t** and costs $6.38/t at the low tariff. At 45 °C granting the entire 80% RH vapour pressure as extra pure CO₂ pressure still gives $5.53/t. At $85.10/MWh, compression from 1 atm alone costs $5.28/t. See [floor.csv](floor.csv). To pay for electricity alone at $58.50/MWh the dry compression inlet would have to reach 22.60 kPa. A high pressure reading has value only with enough gas delivered at that pressure.

## A bound for any number of cuts

Consider one isothermal stroke from equilibrium qᵈ,wᵈ at 42 Pa CO₂ and 15% RH to a wet release at fixed 80% RH. Assume a common equilibrium, a nondecreasing wet CO₂ isotherm qw, and withdrawal in descending pressure order without additional carbon supply. At pressure p the total already released at or above p cannot exceed the positive part of qᵈ − qw(p). This includes arbitrarily fine reversible cuts. It excludes using a stored nonequilibrium state, a different activity, external work or another stream to force high-pressure discharge. Background gas is inert. Cap pressure credit at 1 atm and use the same pure delivery model as [the other comparisons](../README.md).

Put P₀ = 5,000 Pa, H = ln(0.80/0.15). The [dry supporting plane](METHOD.md) leaves a remaining area A at P₀, in mol/kg. The following expression uses **two observable branches** and needs no integration toward zero CO₂.

    A = ∫(w(42 Pa,a) − wᵈ) d ln a  −  ∫(qᵈ − qw(p)) d ln p
           a = 0.15 to 0.80               p = 42 to 5000 Pa

These integrals traverse a path from dry to wet at 42 Pa, then up the wet branch. They evaluate the potential difference above its dry tangent plane. At P₀ exp(x) the remaining area equals A − ∫₀ˣ[qᵈ − qw(P₀ exp(s))]ds and must be nonnegative. Stop at the first zero of the integrand if it changes sign. Monotonicity makes the positive part vanish thereafter. Hence the total useful log-pressure lift of all high cuts obeys

    Σ Yᵢ max(0,ln(pᵢ/P₀)) ≤ ∫₀^∞ [qᵈ − qw(P₀ exp(s))]₊ ds ≤ A.

The first inequality follows by integrating the cumulative release above each threshold. For finite pressure credit the same proof stops at the highest credited pressure. The [constructed response](transition.csv) gives A = 0.28452 or 0.20161 mol/kg at 25 or 45 °C. An actual isotherm can change A.

Grant every cut an additional pressure v equal to all available vapour at 80% RH, with perfect condensation. Set L = ln[(101325 − v)/P₀]. Above P₀ and below the pressure cap, the gain over baseline is proportional to f(x) = ln[(P₀ exp(x)+v)/(P₀+v)]. Since f is convex, f(x) ≤ x f(L)/L on [0,L]. Give lower cuts the baseline for free. For total delivered moles m per kg the equivalent amount that can enjoy the entire compression saving is bounded by

    a* = min(qᵈ − qw(P₀), A/L),      saving fraction ≤ min(1, a*/m).

Take c₀ as the electricity cost from P₀+v, c₁ from 1 atm and r = 0.30 × 1000/(25000 × 0.0440095). The cost per tonne obeys

    cost ≥ c₀ + [r − (c₀ − c₁) min(m,a*)]/m,      0 < m ≤ qᵈ.

This function is monotone on each side of a*. Compare m = a* and m = qᵈ. Since c₀ > 5 and c₁ < 5 at $58.50/MWh, a necessary condition is a* ≥ r/(5 − c₁) = 0.19852 mol/kg. This immediately supplies an experimental threshold.

| Temperature | A required | A from reconstruction | a* from reconstruction | Maximum dry water for $5 under endpoint fits | Minimum cycles at $0.30/kg under reconstruction |
|---|---:|---:|---:|---:|---:|
| 25 °C | 0.59229 | 0.28452 | 0.09536 | 2.9974 mol/kg | 52,042 |
| 45 °C | 0.58168 | 0.20161 | 0.06881 | 0.7173 mol/kg | 72,128 |

For fixed endpoint fits, lowering the dry water increases A by H times the change. Under the 45 °C zero-CO₂ baseline this would require displacement of about **1.00 mol water/kg** upon loading at 42 Pa. That is about **180 mg per 10 g of medium**, observable without a high-pressure test. The separate [nine-point check](BENCH.md) makes no zero-CO₂ extrapolation. These necessary conditions give all remaining money to the medium. Five complete 8,760-hour years at two hours per cycle allow at most 21,900 strokes even without weather exclusions. A different operating life, wet chemistry or pressure conversion needs explicit repricing.
