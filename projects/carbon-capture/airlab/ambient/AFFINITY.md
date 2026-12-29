# Inverse design for a pressure-following collector

[Solar test](SOLAR.md) · [Exact price optimization](affinity.py) · [Material specifications](affinity.csv) · [Higher-temperature alternative](CASSETTE.md)

**Decision.** At $85.10/MWh, 95 °C regeneration and 80% compression efficiency, the hypothetical 218 carbon loading could coexist with a $0.30/kg replacement budget and a $1/t reserve only under severe thermodynamic conditions. For a 3 mol/kg material with Hill exponent 4, the least binding magnitude in this model is **126.92 kJ/mol**, with a cold half-pressure of **29.52 Pa**. The associated standard entropy change would be about **−358 J/(mol K)**. Measuring the temperature-dependent isotherm is essential. Quoting a strong adsorption energy alone misses this constraint.

## Derivation

Assume an effectively single transition with full capacity Q mol/kg dry complete medium, fraction occupied x in the equilibrated cold state, and a temperature-independent Hill exponent n. Work with a reversible step model, constant binding magnitude H per mole of CO₂, fixed water chemical effects and low-pressure gas activity. This explicitly relaxes the shape in the [earlier Langmuir recipes](SOLAR.md). The [constant-outlet affinity result](../../sky/target/AFFINITY.md) treats a prescribed swing. Here optimize both the **starting affinity** and **cutoff** while allowing pressure to fall continuously during discharge.

Write ℓ(z) = ln[z/(1−z)] and T₀ = 298.15 K. The equilibrium model and the available pressure lift at current occupancy z are

    ℓ(z) = n ln[p / P₅₀(T)]
    P₅₀(T₀) = p₀ exp[−ℓ(x)/n]
    u = (H/R) (1/T₀ − 1/Tₕ)
    U(z) = ln[p(z,Tₕ)/p₀] = u − [ℓ(x) − ℓ(z)]/n.

Adopt the [pressure budget](HUMIDITY.md) p₀ = 40.935 Pa and U* = 11.7761. Set compression cost c = e K/(1000 η) dollars per tonne per log unit at tariff e and reversible-work efficiency η. Allow B = $5/t, reserve o for all expenses beyond media and power. The remaining value per tonne at occupancy z is

    B − o − c [U* − U(z)] = (c/n) [λ − ℓ(x) + ℓ(z)]
    λ = n [u − U* + (B−o)/c].

For λ ≤ 0 there is no budget even for an infinitesimal cut. For λ > 0, recover every increment of positive value and stop exactly when its marginal value is zero. This grants separate pressure handling for each cut with no switching, leakage, finite gas volume or heating expense. Set d = 1 − exp(−λ). The final occupancy z₀ and net dimensionless value J are then

    z₀ = x (1−d)/(1−x d)
    J(x,λ) = ∫[z₀ to x] [λ − ℓ(x) + ℓ(z)] dz
           = x λ + ln(1 − x d).

The primitive of ℓ is z ln z + (1−z) ln(1−z). Hence J′ = λ − d/(1−x d) and J″ = −d²/(1−x d)² < 0. The maximizing cold fraction with a minimum specified uptake q_min is

    x* = max(q_min/Q, 1/d − 1/λ),      q_min < Q.

The largest medium price that N cycles could repay, in USD/kg, is

    m_max = (N Q M_C / 1000) (c/n) J(x*,λ).

Since the derivative of J with respect to λ at fixed x is x − z₀ > 0, invert by monotone bisection for a quoted price. Any fixed affinity or less flexible discharge can only reduce attainable value under these assumptions. Emptying the bed fully would include increments of negative value. Multiplying the initial pressure by a large swing overstates the revenue available for replacements.

This optimization presumes that u ≤ U*. Above the delivery requirement one would need to cap the pressure credit or account for recovered work. The [output](affinity.csv) flags extrapolations with within_delivery = 0. Effective activities should replace pressures for a real nonideal gas mixture. These models do not cover a varying heat of adsorption, changing cooperativity, phase segregation or an independently driven coupled water reaction.

## What to measure

Use Q = 3 mol/kg, q_min = 2.361345 mol/kg (218), Tₕ = 368.15 K, m = $0.30/kg, N = 25,000 thermal strokes. At e = $85.10/MWh, η = 0.8 and o = $1/t the optimized specifications are

| Hill n | Half-pressure at 25 °C, Pa | Recovered mol/kg | Minimum H, kJ/mol | −ΔS° at half, J/(mol K) |
|---|---:|---:|---:|---:|
| 1 | 11.07 | 0.458 | 132.06 | 367.2 |
| 2 | 21.29 | 0.668 | 129.03 | 362.5 |
| 4 | 29.52 | 0.967 | 126.92 | 358.1 |
| 8 | 34.76 | 1.367 | 125.47 | 354.6 |

As a check, the script independently integrates 512 midpoint values of outlet pressure, gas work and dollar margin between 1.39426 and 2.36134 mol/kg for n = 4. It recovers the $0.30/kg purchase allowance within $0.00001/kg. This checks the calculation only.

An exponent is an effective shape parameter. It gives no molecular chain length or proof that such a cooperative transition exists. Without the 218 loading constraint, at n = 4 the optimum cold loading is **1.825 mol/kg** and the minimum H falls only to **126.56 kJ/mol**. Even if cooperativity increases without bound, the onset term alone remains. For the constrained n = 4 case the corresponding H is 113.58 kJ/mol at $58.50/MWh or 136.54 at $127.60/MWh. Under ideal compression with no reserve it is 109.82 at $85.10/MWh. A positive reserve is an allocation, not a cost estimate.

At half occupancy the model implies the effective per-mole standard-state relation

    −ΔS° = H/T₀ + R ln[P₅₀(T₀)/(100000 Pa)].

For the 126.92 kJ/mol case, −ΔS° exceeds [ideal CO₂ entropy at 1 bar](https://webbook.nist.gov/cgi/cbook.cgi?ID=C124389&Mask=1) by about **144 J/(mol K)**. If interpreted as a true equilibrium of a dry host with one gas only, that implies substantial net ordering of the host plus bound species. This is a warning about latent assumptions. It is not a violation of the third law. Coupled solvent exchange, temperature-dependent activity coefficients and transitions in the host can change the interpretation.

As a physical comparison, [Kim et al., Fig. 2B and Figs. S19–S21](https://escholarship.org/content/qt4720551p/qt4720551p_noSplash_aa1684a90b7a0b34bc45ae8ede8fee81.pdf#page=6) report binding and entropy magnitudes of **99 ± 3 kJ/mol** and **223 ± 8 J/(mol K)** at 1 mmol/g for Mg₂(dobpdc)(3–4–3). These are differential values at a different loading. They cannot establish our pair of required half-pressure and slope. [Siegelman et al., Figs. 7–8](https://pmc.ncbi.nlm.nih.gov/articles/PMC8224824/) measure a strong enthalpy–entropy correlation in alkylethylenediamine-appended frameworks. The primary/secondary e-2 and i-2 variants have sub-mbar or near-mbar steps at 40 °C, and are informative controls for a hotter regeneration experiment. Their mass, humidity behavior, synthesis price and lifetime remain independent requirements.

## Next experiment

Fit adsorption and desorption on the **same supported medium** at fixed water chemical potential and more than one temperature. Use the full uptake curves to recover n and P₅₀, and fit constant-loading log pressure against 1/T, with confidence intervals. Verify actual pressure range and hysteresis instead of extrapolating one low-pressure slope. A descending-pressure discharge should be integrated with the measured dry gas molar flow and a common initial and final inventory. Independently measure water, phase change, calorimetry, heat capacity and irreversible thermal drift. Reject the pressure route if even the favorable confidence endpoint of the integrated margin cannot buy the supported medium. A result above the replacement cutoff only justifies the [contact and equipment test](CASSETTE.md).
