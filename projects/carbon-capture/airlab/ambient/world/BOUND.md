# How much work can the weather supply?

[Climate decisions](README.md) · [Calculation](reservoirs.py) · [84 site-years, two capacity scenarios](envelope.csv)

The previous [humidity calculation](../HUMIDITY.md) held temperature fixed in the work balance. Multiplying a daily RH swing by 365 can miss both subdaily changes and their relation to temperature. The following inequality handles any hourly sequence and any control policy inside the specified boundary. It does **not** apply to the [water-fed module](METHOD.md), which buys a second reservoir.

## Boundary

A fixed-volume module may exchange heat, CO₂ and water with one outdoor reservoir per eligible hour. Its internal material, walls, seals, vapour, auxiliary salt, thermal stores and conserved charges return to their initial states after a year. There is no other work or material input, including purchased liquid water. Ignore pressure harvesting, wind work, sky radiation, additional temperature sinks, sunlight, salinity gradients and storage drawdown. No ambient exchange or product delivery occurs outside the selected 5–45 °C and 5–95% RH box. Unsupported intervals still separate consecutive exposures. Supply air at 420 ppm dry CO₂. Replace its actual CO₂ partial pressure by the largest eligible value p₀ in the year, a favourable relaxation. Neglect feed depletion.

Release Yᵢ mol/kg in hour i at CO₂ partial pressure pᵢ. For a distributed pressure cut, average the logarithm with mole weighting. Use ideal log-fugacity ratios at low pressure. At the plant boundary, grant equilibration to 298.15 K at unchanged pressure with no harvested work. Account for all work after that boundary separately. The credited lift E = Σ Yᵢ ln(pᵢ/p₀) has units mol/kg. Multiplying by RT₀ gives J/kg at the reference temperature. The same inequality applies to an abstract work credit when explicitly expressed in these units and accounted at the exchange temperature.

## A cyclic inequality

Let βᵢ = 1/Tᵢ, aᵢ = RH as a fraction and c,w be the module's CO₂ and water inventories in mol per kg of dry medium. U and S denote total internal energy and entropy per kg of dry medium. With one heat bath, substitute the first law into the entropy balance for the streams entering and leaving at Tᵢ. For each interval this gives

    ΔS/R ≥ β ΔU/R − β μ_C(T,p₀) Δc/R − β μ_W(T,a) Δw/R + Y ln(p/p₀).

The favourable CO₂ replacement applies to ingress. The delivery term keeps the actual product chemical potential. Off-gas may return to the ambient reservoir at its ambient potential. Take water chemical potential from pure liquid at saturation plus RT ln a. Neglect the liquid pressure correction. Write h* for the reference enthalpy at T₀ = 298.15 K, using CO₂ gas and liquid water respectively. With constant heat capacities 37 and 75.3 J/mol/K, integration of d(βμ°)/dβ = h gives the nonlinear correction

    χᵢ(T) = −(cpᵢ/R)[ln(T/T₀) + T₀/T − 1].

Choose centring energies Hc,Hw and bound the ranges of c,w,U′ by C,W,D. All three ranges include ancillary storage. In particular D is the peak-to-trough excursion in a **centred** extensive energy, in J/kg. A small D needs an independent calorimetric justification.

    U′ = U − (h*C − Hc)c − (h*W − Hw)w
    X  = χ_C(T) + Hc(β − β₀)/R
    Z  = χ_W(T) + Hw(β − β₀)/R + ln a
    V(f) = Σ max(fᵢ − fᵢ₊₁, 0), including year end to year start

Terms constant in time disappear on summation. Thus E ≤ Σ[X Δc + Z Δw − β ΔU′/R]. Cyclic summation by parts gives Σ fᵢ Δcᵢ = Σ cᵢ₊₁(fᵢ − fᵢ₊₁). Subtracting each inventory minimum and dropping negative terms gives the useful inequality

    E ≤ C V(X) + W V(Z) + D V(β)/R.

Positive rises and falls sum to the same number around a loop. The sign on β therefore does not change its contribution. This relaxation lets the three stores switch independently, instantly and without loss. If instead every carbon loaded displaces exactly eight waters throughout the cycle, w = w₀ − 8c, the tighter expression is

    E ≤ min(C, W/8) V(X − 8Z) + D V(β)/R.

Eight is a test of a specified linkage. It is not a measurement of Fiban A1. Under this linkage the 2025 median V(X − 8Z)/(8 V(ln a)) is 0.901 for the first set of centring energies. The simultaneous temperature changes remove about a tenth of the variation one might have credited to RH alone. The sign need not be the same in other climates.

## From work to the maximum medium price

| Scenario | C (mol/kg) | W (mol/kg) | Hc (kJ/mol) | Hw (kJ/mol) |
|---|---:|---:|---:|---:|
| Fiban scale | 0.84 | 20 | 60 | 2 |
| [218 design target](../../../sky/materials/README.md) | 2.92135 | 1.61698 | 114.506 | 2 |

These are conditional whole-module limits. The first uses the reported carbonate capacity and a broad water swing on the scale of [Fiban's water measurements](METHOD.md). Neither set certifies the material at the entire 5–45 °C envelope. The arithmetic reports D = 0, 100 and/or 300 kJ/kg, a slope per 100 kJ/kg and the additional energy range needed to pay $0.30/kg for full delivery.

Let L = ln(101325/p₀), F = L + G/K with G = 61.991 kWh/t for [pure CO₂ from 1 atm to 15 MPa](../../../sky/physics/fluids.csv), K = 15.6466 kWh/t per log unit and M = 0.0440095 kg/mol. For mean credited lift u, positive residual budget and the E ceiling above, the purchase price per kg of dry medium for five exact weather repetitions satisfies

    price ≤ 5 E M [5 − e K (F − u)/1000] / (1000 u).

Here e = $58.50/MWh is the [favourable electricity comparison](../../energy/README.md). Purchased compression is reversible. The right side increases with u since e K F/1000 > $5/t. A 1 atm release ceiling therefore permits at most the value at u = L. The full column grants all the equivalent delivery work at u = F as a favourable sensitivity. It does not evaluate high-pressure ideal gas chemistry. No charge is made for vessels, land, water loss, maintenance, finance, thermal storage or replacement labour.

| Five-year upper price, D = 100 kJ/kg | 2023 median / best | 2025 median / best | 2025 points with at least $0.30/kg |
|---|---:|---:|---:|
| Fiban scale, 1 atm | $0.170 / $0.420 | $0.155 / $0.421 | 10/42 |
| 218 scale, 1 atm | $0.076 / $0.161 | $0.070 / $0.159 | 0/42 |
| Fiban scale, full | $0.409 / $1.026 | $0.376 / $1.030 | 31/42 |
| Fiban scale, full and linked | $0.139 / $0.351 | $0.129 / $0.352 | 4/42 |
| 218 scale, full and linked | $0.059 / $0.134 | $0.054 / $0.133 | 0/42 |

The maxima in these rows are Calama. High variation may coincide with cool air and low pressure. A conditional ceiling at Calama does not supply an operating cycle there. Real humidity can vary faster than the hourly grid and different parts of a plant may see distinct reservoirs. Both changes require recomputing the bound. A direct test would first measure moving water, CO₂ and calorimetric range on a *complete* coupon, then evaluate V from the temperatures and activities at its pores.
