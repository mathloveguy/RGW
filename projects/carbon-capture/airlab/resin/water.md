# Can a large humidity gain coexist with a small water inventory?

**Decision for the first run.** Include 60% RH in the experiment. For a common-capacity Langmuir description of 218 at 25 °C, a material meeting the water limit must already hold **at least 2.252 mol CO₂/kg at 60% RH** at the same 40.935 Pa CO₂ partial pressure. Its rise to 2.361 at 80% RH can be at most 0.109. The corresponding allowed rise for 7269 is just 0.024. Both allowances grant zero water at the low-pressure reference. A measured baseline tightens them.

[Calculation](linkage.py) · [Thresholds](linkage.csv) · [Candidate builds](README.md)

## A finite-pressure measurement with no extrapolation to zero

Fix temperature, dry material, mechanical boundary and all spectator chemical potentials. Let p denote CO₂ fugacity, approximated here by partial pressure, and a denote water activity. Use logarithmic coordinates u = ln(p/p₀) and v = ln(a/a₀). Absolute CO₂ and water inventories per kg c and w are the slopes of one convex equilibrium potential Ψ with respect to u and v. This follows by taking the supremum of `u c + v w − A` over material states, where A is the reduced free energy with fixed spectator terms eliminated. Consequently Ψ has path-independent changes, and each loading is nondecreasing in its own coordinate at fixed other coordinates.

The earlier project argument in `sky/physics/HUMIDITY.md` considers water-driven release. Here the direction is humidity-enhanced CO₂ uptake. The same state-function principle underlies [binary gas adsorption consistency tests](https://csuohio.elsevierpure.com/ws/portalfiles/portal/39756506/Measurement%20and%20Analysis%20of%20Oxygen_Nitrogen_5A-Zeolite%20Adsorption.pdf#page=11). Integrating around the rectangle [p₀,p₁] × [a₀,a₁] gives

```text
Δ = ∫ₚ₀ᵖ¹ [c(p,a₁) − c(p,a₀)] d ln p
  = ∫ₐ₀ᵃ¹ [w(p₁,a) − w(p₀,a)] d ln a
  ≤ [w(p₁,a₁) − w(p₀,a₀)] ln(a₁/a₀).
```

The signs follow from subtracting the low-activity horizontal increment from the high-activity one. The inequality uses only monotonicity of water on each vertical line. Changing CO₂ uptake with humidity while assigning identical water uptake at every CO₂ pressure generally violates the equality. A finite contact-time gain could instead be kinetic.

Use absolute inventories with a common baseline. In a fixed gas volume, ideal free CO₂ cancels horizontally at matched p. If the water cap is quoted for sorbed water only, add the measured gas-blank increment on the right. For a common 2 L/kg void, 60–80% RH and 3,170 Pa saturation pressure, this increment in the endpoint water difference is only 0.00051 mol/kg. A swelling volume, moving boundary or changing inert partial pressure requires explicit correction. Hysteresis or chemical damage calls for a separate path-specific test.

## Two ways to use it

1. **Model-free lower area.** Measure equilibrated CO₂ at the same series of p values on both humidity levels, e.g. 1, 2, 4, 7, 10, 15, 23, 32 and 40.935 Pa. Use more points where unresolved curvature matters. For every adjacent pair multiply `ln(pᵢ₊₁/pᵢ)` by the high-RH lower confidence bound at pᵢ minus the low-RH upper confidence bound at pᵢ₊₁. Sum all terms including negative ones. Monotonicity makes this a lower bound on Δ when the intervals hold simultaneously. If it exceeds the right side using the water cap and the low-end water lower bound, the proposed join is inconsistent. If it does not, the data are inconclusive. Check the full rectangle directly with additional water readings at both fixed pressures.
2. **Parametric threshold.** If the saturation Q is common to both humidity levels and only affinity varies, `c(p,a) = Q K(a) p / (1 + K(a) p)`. For `δ = 1 − p₀/p₁` and `qᵢ = c(p₁,aᵢ)`, integration gives `Δ = Q ln[(1 − δ q₀/Q)/(1 − δ q₁/Q)]`. Put `H = [W_cap − w(p₀,a₀)] ln(a₁/a₀)`. A necessary lower-RH loading is

```text
q₀ ≥ (Q/δ) [1 − (1 − δ q₁/Q) exp(H/Q)].
```

Here p₀ = 1 Pa and p₁ = 40.93488 Pa. Q comes from the stated 80% half-pressure and target loading. The numerical examples omit the small free-gas correction. Under a measured low-end water baseline equal to half the cap, 218 would require 2.309 at 60% and 2.121 at 25%. For 7269 the corresponding values are 2.500 and 2.462. With humidity-dependent saturation, cooperative transitions or competitive displacement, use the measured area test.

**Stress case.** Impose a 60%/80% CO₂ ratio of 0.93/1.21 on a synthetic pair of Langmuir curves ending at 218. This ratio echoes the [Pal breakthrough observation](evidence.md), without treating the paper as equilibrium data. Even if the low-end water baseline vanished, the required 80% inventory would be at least **6.318 mol/kg water**. The conservative monotone sum over 32 equal log-pressure intervals on those same synthetic curves gives 5.553. Both exceed 1.617. Thus a strongly humidity-activated film needs a different isotherm shape or a kinetic explanation to remain viable. The calculation says nothing adverse about the original measurements.

Run `python3 -B linkage.py` to regenerate the table. The function `lower_area` accepts pressure nodes and paired simultaneous inventory bounds for the nonparametric check.
