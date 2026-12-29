# How much transport can a denser sheet afford?

A denser sheet displaces trapped air. It also puts more reaction sites behind each square millimetre of opening. The same macropores must supply more CO₂ at just 41 Pa. The [wall transfer](../cassette/PLAN.md) in the previous comparison assumed kinetics were unchanged. Here is a separate test of that assumption.

## Mean step response and a useful exact identity

Consider half of a planar porous wall, thickness L. Measure x from the exposed face inwards. Let c be gas concentration in the connected pores in mol/m³ of gas, ε the gas fraction, ρ the dry mass per wall volume and q the uptake in mol/kg. For spatially uniform coefficients use

    ε ∂c/∂t + ρ ∂q/∂t = D ∂²c/∂x²
    ∂q/∂t = k [Q(c) − q]
    −D c′(0,t) = h [b−c(0,t)]        c′(L,t) = 0.

Initially empty at constant temperature, the sheet receives a step in bulk concentration to b. Assume Q(c) = M c/(K+c), monotone filling to equilibrium and no changes in transport properties. Define I(x) = ∫ (1−c/b) dt over t ≥ 0. Integrating the conservation law through the step gives

    −D I″ = ε + ρ Q(b)/b = A
    D I′(0) = h I(0)                   I′(L) = 0
    I(x) = A [L/h + (Lx−x²/2)/D].

The spatial mean of I is thus τ = A [L/h + L²/(3D)]. This uses both the gas inventory and the much larger sorbed inventory. The result does not require local equilibrium during the step. The kinetic equation gives an independent relation for the spatially averaged uptake deficit J = ∫ [1−mean(q)/Q(b)] dt. Its first contribution is exactly 1/k. The other is the mean area under the local equilibrium deficit. Since

    1−Q(c)/Q(b) = (1−c/b)/(1+c/K),

monotone filling yields **1/k + τ/(1+b/K) ≤ J ≤ 1/k + τ**. The bounds coincide for linear adsorption. A fast chemical step alone cannot remove the second term. Conversely τ is an upper allowance for the transport contribution under these assumptions. A sufficient factor to restore the baseline mean time 1/k₀ is k/k₀ ≥ 1/(1−k₀τ) if k₀τ < 1. This is a mean criterion. Early breakthrough and the 90% tail still matter.

## Simulation inputs and numerical check

Use the [Taylor dispersion fit for CO₂ in air](https://cir.nii.ac.jp/crid/1390001205895053184) D₀ = 5.75 × 10⁻¹⁰ T¹·⁸¹ m²/s at 101.325 kPa. Assume inverse pressure scaling. Approximate a network of cylindrical pores by adding ordinary and Knudsen diffusion resistances, D = (ε/τₚ) / (1/D₀ + 1/Dₖ), Dₖ = (2r/3) √[8RT/(πM_CO₂)] with molar mass in kg/mol. Here τₚ is an effective pore resistance factor. All geometry and film inputs are design cases. Use [218](../../sky/heatpump/admitted.csv) carbon equilibrium and kinetic response with temperature dependence from the [air law](../../sky/amine/face.hpp). The comparison treats the target rate at a point as an **intrinsic** rate before adding the gas path. If an experiment already includes that resistance, infer an intrinsic value first.

At 25 °C, 100 kPa, 80% RH and 420 ppm dry, the 200 µm, 550 kg/m³ wall with 75 nm connected radius, resistance factor 3 and external film coefficient 0.05 m/s gives τ = 326.55 s. At the target intrinsic rate, the uptake reaches half capacity after **624.8 s**, against 567.2 s for the point target. Reducing the radius to 20 nm, increasing the resistance factor to 6 and reducing film transfer to 0.01 m/s extends it to **1,087 s**. A 1.5× faster chemical response in the 75 nm scenario reduces it to 443.3 s. These cases do not establish that a wall retains water resistance at that porosity.

The [solver](film.py) integrates the two coupled fields by backward Euler on 16 finite volumes at 5 s, with the half-cell and external film resistances in series. The local kinetic update is implicit. Newton iteration on the gas field uses the tridiagonal Jacobian. Gas entering through the exposed face is reconciled against both inventories. For the central geometry, [32 volumes and 2.5 s](resolution.csv) give 623.9 s to half capacity and 2,053 s to 90% versus 2,056 s in the first calculation. Finite-grid areas use the left time endpoint through the common stop. They have a small time-step and truncation error. The continuous identity applies to the infinite-time solution.

[All 225 responses](transient.csv) · [Plate and flow trade-offs](geometry.csv). The isothermal step omits local heating, water blockage, resin swelling, polymer diffusion outside the connected pores, nonuniformity and external flow changes. The annual simulation uses an effective rate sensitivity based on both step times, without equating that approximation to an exact solution of a wet nonisothermal wall.
