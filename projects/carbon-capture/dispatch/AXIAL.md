# Short gas paths can erase the concentration gradient

[Calculation](axial.py) · [Slit results](axial.csv) · [Round passages and staged alternatives](LATTICE.md) · [Cycle definition](METHOD.md)

The low pressure loss of a short passage comes with a penalty. Gas can diffuse from a rich section toward the lean end fast enough to level out the profile. At high recovery the exit must stay lean on average. Then the upstream sorbent cannot charge quickly enough at the low partial pressure.

**In the 16-depth case, a single unpartitioned slit would require axial diffusivity at most 5.96 × 10⁻⁹ m²/s** under the following model. At a bulk-gas proxy of 1.65 × 10⁻⁵ m²/s the maximum net uptake is 0.940 mol/kg per cycle against 2.372 required. Even reducing the proxy tenfold only reaches 0.945. This conflicts with interpreting the calculated $5.83/t as a working flow path. Independently, the [50.8 nm gap](PORES.md) is too small to rely on continuum pressure loss.

These are conditional necessary bounds. They apply to a particular passage, dose, kinetics, heat transfer and cyclic operation. They do not apply unchanged to separated contacts, changes in cross section, sorbent motion, countercurrent sweeping or gas jets. A low Pe does not rule out all possible contactors.

## Which diffusivity?

D here describes axial spreading of **gas in the passage**. It differs from diffusion into the solid. The [NASA report, printed pp. 247–248](https://ntrs.nasa.gov/api/citations/20170001813/downloads/20170001813.pdf#page=271) lists experimental comparison data for nitrogen and carbon dioxide at 298.2 K and 1.0132 bar, 0.165 cm²/s. Use that value as a scale and repeat with one tenth of it. Neither value is a measured coefficient for these wet confined streams. The required coefficient is reported directly so other transport data can be substituted. The CSV columns for uL and maximum D use units of 10⁻⁶ m²/s.

## A bound without solving the dispersive column

Assume an isothermal, uniform-area, one-bar passage with quasi-steady gas, no axial bypass, constant effective Fick coefficient D, nonnegative total molar convection and zero diffusive CO₂ flux at the exit. Axial position s runs from 0 to 1 and equals cumulative solid mass fraction. Let y be the CO₂ mole fraction. Use the same proportional water uptake Z, dry inert flow I, inlet CO₂ F, nominal tail water W and targeted gross removal T as the [column kernel](model.py). Fluxes are per common input basis. Put B = I + W + Z(T − F) and U = B + (1+Z)F. If J is the net axial CO₂ flux then total molar flux is B + (1+Z)J. At inlet superficial channel velocity u and length L,

    Pe = u L / D
    dy/ds = (Pe/U) [(B + (1+Z)J) y − J].

The mean of J at the exit must be at most F − T for the original dose. At the convective exit y = J / [B + (1+Z)J]. Concavity gives a mean exit fraction at most e = (F−T)/[B + (1+Z)(F−T)].

Write q for targeted mol/kg, C for capacity, H for the hot void inventory **plus** the lean equilibrium loading. Each element can gain at most C in the cold hold and lose at most H net. For the latter, the hot return before reloading is at most the greater of the previous cold-end loading and lean equilibrium. Add the entire heel on cooling. Thus the net gain on the first fraction s is at least max(−Hs, q − C(1−s)). This allows local desorption. Consequently

    mean J(s) ≤ F − (T/q) max(−Hs, q − C(1−s)) = Jmax(s)
    mean y(s) ≤ e + (Pe/U) ∫[s,1] Jmax(v) dv.

The second inequality drops nonnegative convective transport in the gradient equation. The integral splits at (C−q)/(C+H). The code evaluates the bound at each section's upstream end, favoring uptake throughout the section.

For a section with step pressure p in bar, order n, cold time constant τ and thermal uptake limit k, even an empty solid takes up at rate no greater than

    min(k, (C/τ) yⁿ / (pⁿ + yⁿ)).

The maximum ratio of this expression to y occurs at Hill occupancy r = min((n−1)/n, kτ/C). Hence the rate is at most b y with b = (C/τ) r / [p (r/(1−r))^(1/n)]. The finite time step's exponential update also respects this bound. Multiply by the cold hold time and cap at both C and k times that duration. Sum with the actual section mass fractions. If the result is less than q the path cannot reproduce the nominated dose. Invert this monotone test for the minimum Pe. No assertion of feasibility follows on the other side.

## What would change the decision?

Measure tracer dispersion and pressure loss simultaneously with the same flow per mass. A candidate outside the single-passage bound needs a different geometry or a changed uptake curve. A stack of isolated stages is one such change. Its links, stagnant zones, pressure losses and distribution cost must fit the remaining volume, head and dollar budgets. The [round-passage calculation](LATTICE.md) keeps these questions separate.
