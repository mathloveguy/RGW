# Can we recover pressure from the water that comes off the bed?

[Results](README.md) · [Measured inputs](../wear/README.md) · [Thermodynamic reference](../physics/README.md)

**The proposed intervention is entirely downstream of the sorbent.** Allow a sealed loaded cartridge to warm. Withdraw a sequence of cuts at declining pressure. In each line, cool the water-rich gas at nearly constant total pressure before its compressor. Once liquid drains, a larger fraction of this pressure belongs to CO₂. Delay combining the streams until their pressures match. Holding the bed trajectory and final inventory fixed isolates the value of this change.

The comparison grants zero pressure loss to all piping and condensers. If gas in the early line leaks to the late one, the gain may disappear. If the temperature of the cold end rises above the local dew point, the compressor has to move the water too. Every kilopascal and every mole of water at that junction matters.

## 1. Data available to constrain the model

| Input | Evidence used | Limits |
|---|---|---|
| Dry resin | [Low et al., 2023, tables 5–7 and supporting data 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10726313/) | Unary, equilibrated samples. CO₂ has 324 points at 15, 25, 35, 60, 70, 80 and 120 °C up to about 100 kPa. Water has 138 points near 15, 25 and 35 °C. |
| Wet binary sample | [Young et al., 2021, Fig. 7](https://doi.org/10.1039/D1EE01272J), [direct PDF](https://pure.hw.ac.uk/ws/portalfiles/portal/51268670/d1ee01272j.pdf#page=13) | 24 resolved markers at roughly 10–100 kPa for a challenge set. High pressure, with the lowest pressure points too crowded to read. |
| Air-side rates | [Rezo et al., Table 4 and §§2.3–3.3](https://doi.org/10.1002/ceat.70349) | A 223.8 g bed, conditioned ambient air, 46–50 Pa CO₂, 15–35 °C, 20–80% RH. Effective rates depend on the geometry and fitting procedure. A 420 ppm dry feed at 100 kPa has slightly less CO₂. |
| Lifetime | [Measured exposure and replacement economics](../wear/README.md) | Reported cycle losses and conditions differ across studies. Never infer useful life from the count of simulations. |

The original [Low archive](https://doi.org/10.1021/acs.jced.3c00401.s002) carries [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Fetch it separately for noncommercial reproducibility. The archive is excluded here. Check applicable data rights before commercial use and recalibrate on the actual lot. The [marker readings](markers.csv) are approximate extractions from Young et al., reproduced with attribution under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Allow about 1 kPa and 0.04 mol/kg for manual reading alone. That is a reading resolution, without experimental uncertainty.

## 2. Why an extra mass measurement matters

Single-gas results do not determine the response to two gases. The following four explicitly defined models obey equilibrium reciprocity and agree **exactly** on the two unary axes. None has been validated for wet desorption. All pressures below are in kPa. Use kelvin, R = 0.008314462618 kJ/(mol K), x = (1/T − 1/298.15)/R and a = pᵥ/pₛ(T), the activity of water vapor. pₛ comes from the [IAPWS saturation equation](https://iapws.org/public/documents/6dGkr/Supp-sat.pdf). Approximate fugacities by partial pressures.

Let zᵢ = p꜀ exp(bᵢ + Hᵢ x), u = pᵥ exp(b₁ʷ + H₁ʷ x), l = k a and y = K aᵐ exp(δ x). Define the equilibrium potential in mol/kg

    Ψ = Σᵢ Mᵢ ln[1 + zᵢ (1 + y)] + Mʷ ln[1 + u/(1 − l)].

The first log represents empty sites, carbon alone and a joint state. The second sums a first water layer and geometrically decaying subsequent layers. Each log is a log sum of positive multiples of exponentials of log pressures. Its Hessian in the two log pressures is a covariance matrix. Thus the total response is positive semidefinite and the crossed derivatives agree. The powers are hypotheses about a joint statistical weight. They do not identify a molecular reaction.

    cᵢ = Mᵢ zᵢ (1 + y)/[1 + zᵢ (1 + y)]             c = Σᵢ cᵢ
    w₁ = Mʷ u/(1 − l + u)                           w = w₁/(1 − l) + c m y/(1 + y)

| Index | Meaning | m | K | δ, kJ/mol | Mean absolute error on the 24 wet markers, mol/kg |
|---:|---|---:|---:|---:|---:|
| 0 | Independent | 0 | 0 | 0 | 0.319 |
| 1 | One water per associated site | 1 | 8 | 0 | 0.293 |
| 2 | Two waters per associated site | 2 | 16 | 0 | 0.319 |
| 3 | Stronger temperature response | 1 | 8 | 30 | 0.216 |

**These discrepancies are large.** The measurements sometimes show lower loading at higher humidity. The simple joint models cannot reproduce this at fixed temperature and CO₂ pressure. The favorable and adverse scenarios constitute design stresses. They are neither confidence limits nor rigorous bounds on actual performance.

At 25 °C and 50% RH, models 1 and 2 both multiply the dry affinity by five, at **every** CO₂ pressure. At 42 Pa they yield the same c = 1.346 mol/kg but w = 4.106 versus 5.183 mol/kg. This follows because the associated water count doubles. For 10 g dry material the mass difference is about **194 mg**. Models 1 and 3 give identical CO₂ and water at 25 °C and disagree upon heating. A second temperature is essential. See the [numerical predictions and observed markers](checks.csv).

[Fit](fit.py) uses nonnegative least squares on a common grid of log affinities −9 to 9 and enthalpies 20–150 kJ/mol in steps of 10. It minimizes the sum of squared carbon residuals plus 0.04² times the sum of squared capacities. The water residuals are divided by 0.5 + observed uptake to reduce domination by the highest activities. Only the adsorption branches are used. This is an effective interpolation, with nonunique latent populations.

[Leaving out whole temperatures](errors.csv) gives a harder check than randomly hiding points. The training mean absolute errors are 0.019 and 0.052 mol/kg for carbon and water. With 120 °C left out, the carbon error rises to 0.303 mol/kg over pressures ≥1 kPa. With the coldest water isotherm left out, the worst water error exceeds 3.8 mol/kg. The focused error column uses p < 60 Pa at low carbon temperatures, p ≥ 1 kPa otherwise, and a > 0.30 for water. Discarding hot wet data from a future calibration would be particularly costly.

## 3. Open contact with the atmosphere

Use total pressure P, dry mole fraction 420 ppm, pᵥ = a pₛ and p꜀ = 0.000420(P − pᵥ). Capture fraction is removed CO₂ divided by the carbon admitted, including startup. Use a fixed 476 kg/m³ packed density, void fraction 0.36, 0.6 mm assumed spherical bead diameter and a 10 Pa duct allowance. All results concern short beds without measured screens or distribution losses.

[Air solver](face.hpp) divides a one-dimensional bed into perfectly mixed axial volumes with upstream fluxes. Air holdup in transit is ignored. For a step, let F be moles of dry carrier per kg in a cell. The outgoing amount of component j is F pⱼ/(P − p꜀ − pᵥ). The difference between inlet and outlet equals the inventory increment. A backward Euler step imposes

    Δqⱼ = [kⱼ Δt/(1 + kⱼ Δt)] (qⱼ*(p꜀,pᵥ,T) − qⱼ,old).

Take k꜀ = 0.0239 exp[−9.58/(RT)] and kᵥ = 0.0053 per second. They are rounded effective values from Rezo et al. Even the tested contactor showed discrepancies at high humidity. These rates have not been measured at every velocity here. The independent linear driving forces are a kinetic approximation. Equilibrium consistency alone does not prove their validity.

The outlet gas reaches cell temperature. Use the approximate adsorption heat balance

    (Cbed + Cgas,in) (T − Told) = Cgas,in (Tin − Told) + 82 Δc + 44 Δw.

Heat capacities are in kJ/(kg dry bed K). Gas terms use 0.040, 0.034 and 0.029 kJ/(mol K) for CO₂, vapor and air. The initial carbon and water inventories contribute their gas heat capacities to the dry resin correlation in the [material note](../wear/README.md). No wall heat loss or metal is included. This local temperature approximation uses constant heats, whereas regeneration uses integrated state energies. Do not use the adsorption temperature trace as a measured heat-recovery resource.

Dry carrier balance couples the two species. The solver substitutes temperature from the heat balance and solves for the two partial pressures together. A 75% cumulative uptake target leaves a small margin for the subsequent air purge. The controller throttles once if the instantaneous uptake fraction falls below its set point after the first 90 s. The end of the step crossing the cumulative target is interpolated. The maximum time is six hours. A cycle too slow to reach useful loading within this time can still supply a smaller output.

For gas velocity u and bed thickness L, the standard [Ergun equation](https://pages.mtu.edu/~fmorriso/cm310/new09fluids.pdf#page=16) is used in its two-term form:

    ΔP = 150 μ(1−ε)² L u/(d² ε³) + 1.75 ρ(1−ε) L u²/(d ε³).

Here μ = 1.85×10⁻⁵ (T/298.15)^0.72 Pa s, density follows the ideal mixture and fan efficiency is 0.70. Importantly, the flow per dry kg scales as u/L. In this particular model, multiplying u and L by the same factor z preserves the contact trajectory. The viscous and inertial fan terms scale as z² and z³. Installed area for a fixed inventory scales as 1/z. An optimum between them exists for any positive panel cost. This scaling would break with velocity-dependent rates, bypass, heat-transfer area effects or appreciable pressure gradients.

## 4. Closing the cartridge

The [cycle](cycle.hpp) deliberately grants perfect equilibration before heating. It cools and redistributes the carbon and water at the end of contact. The bulk inventory includes gas during regeneration. On cooling, the whole residual is carried into the next air step as inventory per kg. We approximate the small gas charge during repressurization as inert. A finite feed void correction has scale V p꜀/(RT), about 0.000021 mol/kg at 25 °C, and about 0.00078 mol/kg of water at 50% RH. A real device must also count manifolds, lines and trapped air in support plates.

Set V = 1/476 − 1/1123.1 = 0.00121 m³/kg using packed and skeletal densities. The distinction between absolute and excess loadings is neglected. Count CO₂, water and inert gas with the latter representing almost all of the dry air. Give the inert a Henry slope of 9×10⁻⁵ exp(16 x) mol/(kg kPa), an order estimate from the low unary air-gas loadings in [Low et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC10726313/). The equations for inventories are

    N꜀ = c + V p꜀/(RT)          Nᵥ = w + V pᵥ/(RT)
    Nᵢ = [Kᵢ(T) + V/(RT)] pᵢ.

Start with the estimated inert inventory at ambient conditions. Evacuate isothermally until its **partial** pressure reaches 2 kPa. This loses water and CO₂, both booked as discards. The compressor treats all three gases. Stabilization heat supplied by the surroundings at ambient temperature is tabulated as first_kJ. Hold the remaining inventory fixed and raise temperature. A closed vessel allows vapor pressure to contribute to the useful outlet pressure. Only states with adequate total pressure can initiate the assigned cut. No sweep steam enters the vessel.

At each hot withdrawal the change is dNⱼ = −pⱼ dλ for each gas, where dλ is the swept volume per kg divided by RT. This is the composition of a perfectly mixed headspace. [The solver](bed.hpp) integrates in swept volume using an implicit midpoint rule. Solving the two inventory equations with V/(RT) increased by Δλ/2 determines both midpoint partial pressures without prescribing the composition. The linear inert equation is integrated analytically. In the limit of small steps, the lost amount is integrated exactly once. The total pressure cutoff is refined inside its final step.

The state energy in kJ/kg relative to the ideal gaseous components is

    U = 32300/T + 0.001135 T² + 0.994 T + Σ Nⱼ Cₚ,ⱼ (T−298.15)
        − ∂Ψ/∂x − 16 Kᵢ pᵢ − V Σ pⱼ.

The dry heat capacity law is extrapolated below 25 °C. The partial derivative holds absolute gas pressures fixed. Each occupied carbon site contributes its Hᵢ, each associated site contributes m times the saturation slope plus δ, the first water layer contributes H₁ʷ and subsequent layers contribute the saturation slope R T² d ln pₛ/dT. This follows by differentiating the partition function. The last volume term removes ideal gas flow work from the stored energy. Count external heat as ΔU plus the integrated ideal outlet enthalpy. Refrigeration, detailed reactor walls, sorbent movement, gradients and leak rates have yet to be priced. The unpriced cooldown to ambient and chosen turnaround make this an optimistic process screen.

A release from a nonuniform real bed may differ greatly from this mixed equilibrium calculation. Iterate lean carbon and water inventory until both change by less than 0.0003 mol/kg, up to 16 complete passes. Charge the residual mismatch against recovery before accepting. An iteration count is a numerical quantity with no implication for service life.

## 5. Pricing the same exhaust four ways

For a group with G moles of noncondensables, water ratio r mol per mole of noncondensables, pressure p and condenser temperature Tₖ, set s = pₛ(Tₖ), P = 101.325 kPa and b = max(p, min(P, s(1 + 1/r))). Use Tₖ equal to the higher of 25 °C and five kelvin above ambient. Ideal isothermal work with immediate water knockout is

    W/(G R Tₖ) = (1 + r) ln(b/p) + ln[(P−s)/(b−s)]     if p < P.

The second log is zero when b = P. Use b = P if r = 0. Below the dew point pressure, volume per gas mole is (1+r)RTₖ/p. Above it, saturated vapor occupies RTₖ/(p−s) per mole of noncondensables. Integrating V dp proves the expression. For p ≥ P no expansion credit is taken. In particular, a high steam fraction at low total pressure can still be extremely costly if the cold end cannot condense it. No latent heat is sold or reused at a higher temperature.

* **One** throttles every hot cut to the final total pressure, combines the exhaust and cools before compression.
* **Two and three** choose at most one or two additional common inlet pressures from 3, 5, 8, 12, 18, 25, 35, 50, 70, 85 and 101.325 kPa. Every slice joins the highest eligible line without raising its pressure. A line sees the mixture of its own cuts.
* **Variable** recomputes ideal work separately on each infinitesimal outlet, approximated by the numerical slices. The gains may require a compressor with an impractical range. Condensation after mixing can also change the result.

Every option pays for the same cold purge. Grouping happens after withdrawal. The ideal limit assumes negligible mixing losses while feeding the different pressure lines and no liquid carryover. For each condition the two- and three-line choices have perfect information about that discharge. Measured controls must be locked using earlier data.

All CO₂ product counts are on a dry-mole basis before unmeasured dehydration or polishing losses. The 99.5% dry screen only limits inert dilution. It supplies no pipeline quality certificate. Reversible **pure CO₂** work above one atmosphere is priced separately using the [25 °C reference](../physics/README.md). This common benchmark does not include the effects of the remaining inert fraction or heat rejection in hot weather. Reprice, certify gas specifications and subtract emissions and losses before comparing to a verified removal contract.

## 6. Exclusion codes

| Code | Interpretation |
|---|---|
| 1–4 | Local thermal state outside the numerical guard, excessive activity, possible condensation or failed nonlinear solve |
| 5 | No sampled contact endpoint satisfying target |
| 6–8 | Inadmissible wet state or insufficient starting pressure |
| 9–11 | End pressure tolerance, cycling convergence or flash solve failure |

Other exclusions are peak air-contact temperature above 65 °C, closed total pressure over 250 kPa, CO₂ pressure above 100 kPa, dry purity below 99.5%, recovery below 74.5% after the closure allowance, or failed energy checks. These are model selection rules. They are **not operating limits or pressure ratings**. In numerical failures the option earns zero production, without a claim of physical impossibility. All accepted cases still require materials compatibility, dynamic testing and an equipment-specific safety assessment.

## 7. Air purity and saturation checks

The dry criterion applies to a **blended, buffered cycle** after compression, before unpriced polishing. In [model 1 on A](purity.csv) the first numerical slice is 88.44% CO₂ on a dry basis. The 35 kPa line as a whole reaches 99.83% and the combined product 99.90%. Discarding every slice below 99.5% would lower recovery to 73.15%, failing the requirement. The first slice depends on integration resolution. Its size is not an instrument sampling period. Count actual gas storage and mixing or test an explicit recycle with all its losses. At unchanged yield, only about **1.14 mL** of additional air at 25 °C and 100 kPa per 10 g cartridge can join the cycle before the ideal blended product fails even this dry specification. That allowance covers all leakage, dead lines and displaced air together. It does not cover extra moisture.

The initial water inventory also bounds every isothermal withdrawal, even when a component partial pressure rises. At unit water activity the uncoupled layers alone require at least 13.7909 mol/kg from 5–120 °C. On each 0.25 K subinterval, [the calculation](gas.py) multiplies the lower saturation pressure by the lower first-layer affinity, at opposite ends. Coupled water and free vapor add nonnegative terms. The cartridge cannot cross saturation with less than 13.75 mol/kg at the end of contact because subsequent removal can only reduce its inventory. The training set peaks at 9.884 mol/kg among successful solves. Apply the conservative inventory filter to weather predictions too. Hot outlet condensation in a **separate** cooler is intentional. This argument is conditional on the specified material model.
