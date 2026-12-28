# How a humidity ramp can rule out a pressure claim

[Budget](README.md) · [Data origin](../moisture/README.md) · [Code](support.py) · [Results](compatibility.csv) · [Pressure and price](gates.csv)

**Proposed test.** Hold CO₂ partial pressure fixed near its outdoor value. Measure the extra water held by a moisture-swing material over a series of humidity steps. Integrate that extra water against log humidity. The area constrains the pressure and quantity of CO₂ the material can release. It can also reveal inconsistent loading baselines before commissioning a vacuum system.

The result below concerns the same solid at stable equilibrium and one temperature. It does not require a particular surface chemistry. Earlier work already studies the [thermodynamic cycle of moisture swing adsorption](https://doi.org/10.1016/j.ces.2024.119809). The specific calculation here joins a pressure-dependent limit, a measurement using relative water uptake and a downstream electricity test. No priority claim is made.

## Variables and boundary

Let u = ln(p/p₀) and v = ln(a/a₀) for CO₂ fugacity p and water activity a, where the dry starting state has p₀ and a₀. Approximate fugacity by partial pressure for this low-pressure calculation. H = ln(a₁/a₀) is the change to the wet reservoir. Hold temperature, mechanical boundary, all spectator chemical potentials and sorbent inventory fixed. Count mol/kg dry sorbent. Use one common loading reference including any pre-existing bicarbonate.

Write A(z) for the sorbent free energy in units RT per kg, after subtracting the reference chemical potentials times their inventories and eliminating spectator terms at fixed potentials. z labels possible material states with CO₂ and water inventories c and w. For a rigid material one may use a Helmholtz potential in a fixed volume including its internal pores, with the free gas blank treated consistently. The dimensionless grand-pressure function per kg is

    Ψ(u,v) = sup_z [u c(z) + v w(z) − A(z)].

This function is convex, since it is a supremum of affine functions. At equilibrium its supporting slopes are the loadings c and w. A change of loading zero shifts Ψ by an affine function. All the differences below are invariant if that shift is common to all runs. The construction is invalid for independently reset uptake origins. Subtracting a pressure-dependent blank can invalidate convexity for excess adsorption. Use absolute inventories or include the blank in the bound.

## Test 1. An equilibrium inequality

Let the dry reference have inventories c₀,w₀. Define two areas, in mol/kg,

    S = ∫₀ᴴ [w(0,v) − w₀] dv
    D(U) = ∫₀ᵁ [c₀ − c(u,H)] du.

For any nonnegative U, **S ≥ D(U)**. To prove it, integrate the slopes along (0,0) → (0,H) → (U,H). Subtract c₀U + w₀H. The result S − D(U) is nonnegative by the supporting plane at (0,0). Convexity on each line gives the integrals even with isolated jumps, using one-sided limits. At the dry endpoint the starting state must be an actual supporting state. Hysteresis requires a separate investigation.

Because c(u,H) is nondecreasing in u, S ≥ U[c₀ − c(U,H)]. The full integral is stronger, and its lower bound needs only upper bounds on wet uptake over each interval. At known wet pressure endpoints the monotone right-end rule supplies those bounds. Use the same CO₂ partial pressures in both runs. Constant ppm on a changing wet basis is generally inappropriate.

## Test 2. A withdrawal bound even when pressure varies

Start with the same equilibrated dry solid. Admit water from a reservoir at v = H and return any excess water at that same chemical potential. Permit only isothermal heat exchange at the reference temperature. There is no added shaft or electrical work, no change in spectator potentials, no unaccounted pressure or mixing credit from a trapped gas, and no other stream. Withdraw Y moles of CO₂ per kg, with pressure p(n) at each differential withdrawal dn. Define

    E = ∫ ln[p(n)/p₀] dn = Y ln(p_geometric/p₀).

For the ending state f, the free energy balance gives
    A_f − A_i ≤ H(w_f − w₀) − E.

Use the initial equilibrium value Ψ(0,0) = −A_i and the definition Ψ(U,H) ≥ U(c₀−Y)+H w_f−A_f. Combining these expressions gives

    E ≤ S − D(U) + UY     for every U ≥ 0.

At U = 0, E ≤ S. Taking the minimum over U accounts for the potential left in the material at a partial withdrawal. None of these statements promises reversibility. For a single chosen U, equality would require ending at its supporting equilibrium and losing no work. Pressure in the logarithm refers to CO₂ partial pressure at the material boundary. Use molar weights when averaging the logarithm.

Meter every exception to this balance. Extra work W in J/kg increases the right hand side by at most W/(RT). Count incoming water at v above H and outgoing water at v below H as additional potential supplies, using their molar flows times the activity log difference from H. Include any air displacement, carrier purge, liquid dilution, thermal gradients, exchanged ions, emptied free volume and sorbent depletion similarly. If some CO₂ is discarded, include its signed contribution to E. An unmeasured discard at low partial pressure can make the apparent recovered fraction violate the bound. A gas stream humidified by evaporation into dry air can have substantial uncounted exergy. Do not use the isolated-material inequality to reject a device using additional inputs.

## A numerical discrepancy worth testing

Use [Guzzo, Wade and Schulze (2025)](https://doi.org/10.1016/j.cej.2025.163024) on Fiban A1. Their [supplement, Tables S5 and S6](https://ars.els-cdn.com/content/image/1-s2.0-S1385894725038586-mmc1.docx) supplies the [dry and wet CO₂ points](../moisture/fiban.csv). Use the dry 409 ppm measurement at 25 °C and 15% RH, c₀ = 0.8168. Compare to nominal 80% RH, with common carrier pressure approximated by 100 kPa. The last wet **uptake** is 0.364 at 57,527 ppm. The nominal difference is 0.4528 mol/kg. A closed release of that amount into a gas at 5.753 kPa CO₂ has not been measured.

| Wet endpoint | Right-end lower D | Left-end upper D | Required mean extra water at least |
|---|---:|---:|---:|
| 504.9 Pa | 1.3715 | 1.4387 | 0.8193 mol/kg |
| 917.5 Pa | 1.6724 | 1.7468 | 0.9991 mol/kg |
| 5,752.7 Pa | **2.5036** | 2.6717 | **1.4956 mol/kg** |

Now attempt to combine independently fitted curves. At zero CO₂, Eq. 11 and Table 3 give a water uptake whose antiderivative against log activity is

    B(a) = 6.1 ln[(1 + 7.2 × 0.76a)/(1 − 0.76a)].

For each humidity let c(p) = q b p / [1 + (b p)^t]^(1/t), using Table 4 and p in Pa. The dry triplet (q,b,t) is (0.82,3.30,1) and the wet one (0.40,0.70,0.38). A common equilibrium potential would give

    S = B(0.80) − B(0.15) + ∫_{p→0}^{p₀} (c_wet − c_dry) d ln p − w₀ H.

This identity follows by integrating around the rectangle starting at negligible CO₂. The calculation extrapolates both pressure curves toward zero. Holding dry water constant at the zero-CO₂ fit gives w₀ = 3.535 and **S = 2.185**. The reported 15% desorption water point at zero CO₂, 3.47, would give **2.293** if unchanged at 409 ppm. Both are below 2.504. Using the fitted wet CO₂ curve rather than the monotone data gives D = 2.555 with the fitted dry loading. The discrepancy cannot be resolved by counting numerical integration steps.

**Interpretation.** These particular joins cannot all be exact equilibrium descriptions of one material under the stated approximations. This is a test of a compound modeling assumption, not proof that any individual experiment is wrong. Only 0.1905 mol/kg more mean excess water would cover the first gap. A change of loading zero, path dependence or the poorly measured very-low-pressure tail can also matter. An adversarial ±0.01 mol/kg perturbation to every carbon point still gives D ≥ 2.405. At ±0.03 it drops to 2.207, compatible with the second estimate. These are sensitivity bands, not statistical error bars. The experiment needs the water curve **at the CO₂ anchor**, including its own dry baseline, without extrapolation to zero CO₂.

## From pressure to a price

Let K = RT times the moles per tonne divided by 3.6 million. For a reversible selective withdrawal from p up to one atmosphere and the [pure-fluid reference](README.md) beyond it, the least work in kWh/t is W₀ − K E/Y, where W₀ is calculated from p₀. Assume that actual electricity equals this amount divided by a stipulated aggregate isothermal efficiency η, no additional pressure-generating energy, and an electricity tariff e in dollars per kWh. For target T and everything else costing B dollars per tonne, a necessary condition is

    ln(p_geometric/p₀) ≥ [W₀ − η(T−B)/e]/K.

This concerns separate streams compressed optimally. Mixing before compression can destroy the benefit. At 25 °C for 15 MPa delivery, $30/MWh and a $5 allowance, η = 0.70 requires 3.077 kPa if B = 0 and **6.485 kPa** if B = $0.50. The latter exceeds the last wet measurement. At a proposed Y = 0.45 mol/kg it needs E ≥ 2.280 before any allowance for residual potential or irreversibility. At 5.753 kPa even perfect availability of the whole cut leaves little room for equipment. Other pressure sources or cheaper power require repricing.

Run `python3 -B support.py` for the [rectangle tests](compatibility.csv), [fit sensitivity](fit_bounds.csv) and [cost thresholds](gates.csv). A blank upper pressure in the sensitivity table means no contradiction before the last measured point, and a blank pressure above 1 atm in the price table means the low-pressure approximation no longer applies. Neither table is a plant design.
