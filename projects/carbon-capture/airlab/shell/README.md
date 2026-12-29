# Can a water-repellent film rescue a water-loving amine?

**Test a change in the sorption chemistry before paying for a passive outer skin.** A vapor-permeable skin can delay equilibration. At equilibrium, both sides have the same water chemical potential if there is no source, sink or sustained gradient of temperature. Low solubility *inside the skin* does not reduce the final water activity seen by a connected, unchanged core. A permanently sealed water boundary, disconnected pores, a modified interface or a transient cycle requires separate analysis.

[Transient bound](bound.csv) · [Sheet scenarios](sheet.csv) · [Reproduce](film.py) · [Carrier and targets](../sites/README.md)

## How much selectivity is needed during uptake?

At 25 °C, 100 kPa, 420 ppm CO₂ dry and 80% relative humidity, pᶜ = 40.935 Pa and pʷ = 2,535.94 Pa. Water has **61.95 times** the available partial pressure. Let C and W be the target carbon loading and maximum total water per dry finished kg. Require xC new carbon to reach the core. Let β be the time and area average of the water pressure immediately inside a uniform film divided by pʷ. Use the interface vapor pressure in equilibrium with the film, even if no macroscopic gas gap exists.

For a dry, carbon-free start, inert film and constant external partial pressures, a necessary condition is

    α = Pᶜ/Pʷ ≥ x(C/W)(pʷ/pᶜ)(1−β).

| Target | x | Minimum α if β ≤ 0.10 | Minimum average interior RH if α = 1.24 |
|---|---:|---:|---:|
| 7269 | 0.50 | 145.9 | 79.39% |
| 218 | 0.50 | 40.7 | 77.81% |
| 7269 | 0.90 | 262.6 | 79.66% |
| 218 | 0.90 | 73.3 | 78.78% |

The last column gives a **necessary** condition for staying below W with the indicated film. If a water-loving core already exceeds W at these activities, the film alone cannot protect it in the well-mixed, locally equilibrated limit. Slow sorption inside a real core can allow high interior activity with little uptake. In that case compare uncoated dynamics before crediting any improvement to the film.

### Proof including lag and reverse flux

Use coordinates z = 0 at the air face and z = d at the core. For either species write J = −D ∂c/∂z positive inward, ∂c/∂t = −∂J/∂z, c = S p at each interface and P = DS. Assume constant positive D and S in each film, no advection, interspecies transport coupling or reactions there. Let q be the total inventory behind the skin per kg, A the area per kg and X = A ∫₀ᵈ (z/d)c dz part of the film inventory. All communication with the core occurs through those faces. Integrating by parts gives

    dq/dt = A J(d)
    d(q + X)/dt = (A P / d)(p_out − p_in).

This identity uses signed fluxes and remains exact during startup. Nonnegative concentration gives 0 ≤ X ≤ total film inventory. Hence the final core carbon is at most (A Pᶜ/d)pᶜ t when starting empty. Final total water is at least (A Pʷ/d)pʷ(1−β)t. Eliminate A t/d to obtain the bound. A long water breakthrough lag can leave water stored in the film, still charged to W.

For a preloaded system add q₀ + X₀ to each right side. Retaining W/2 in the core initially doubles the selectivity requirement at given β and carbon increment. If the film itself provides useful carbon, allow a separately measured inventory for that carbon in the inequality. For spatially varying feed replace the pressure differences by appropriate area/time averages. If β ≥ 1 the water bound is vacuous. It becomes an error to treat outward vapor as fresh water uptake. At cyclic steady state, on a fixed geometry with P uniform through the thickness at each time, ∮P(t)(p_out−p_in) dt = 0 for each species. Include cooling and idle exposure as well as desorption. A water inventory carried through every cycle contributes to total W, while only the cycled amount contributes to desorption.

## What existing films do

* [Scholes, 2018, §2, Tables 3, 5, 7 and Figs. 2–3](https://doi.org/10.3390/app8050829) ([table](https://mdpi-res.com/d_attachment/applsci/applsci-08-00829/article_deploy/applsci-08-00829.pdf#page=5)). Teflon AF1600 gave 527 ± 18 Barrer for pure CO₂ at 0.987 atm and 425 ± 40 for water at 0.3 activity in nitrogen at 4 bar, both at 35 °C. The central ratio 1.24 combines separate feeds. A 43 μm PIM-1 composite gave 2,007 and 2,050 Barrer in the same comparison. Under mixed gas, carbon was favored over water for that composite only below 0.2 activity.
* [Scholes et al., 2015, Table 1 and Figs. 6 and 10](https://doi.org/10.1016/j.seppur.2015.04.023) ([author manuscript](https://minerva-access.unimelb.edu.au/server/api/core/bitstreams/3f978b7e-922c-580e-82ff-f94c16db680d/content)). At 35 °C in humid tests at 400 kPa, AF1600 gave roughly 490 Barrer for CO₂ and 470 for water near 0.75 activity, read to order tens from different plots. Hyflon AD60 favored water. The second scenario uses rounded AF1600 values. Neither experiment measures the target air mixture, thickness, substrate, age or regeneration temperature.

These are permeability comparisons, not a recommendation to apply fluorinated material. Measure both fluxes on the finished medium. A contact angle measures liquid wetting and cannot substitute for a vapor permeability ratio.
## Apply it to the proposed E wall

Coat both outer faces of the [200 μm sheet](../sites/LAB.md), 220 kg/m³ before coating, and close every exposed edge. For base mass μ = 0.044 kg/m², film density ρ = 1,840 kg/m³, both faces of thickness d, area A = 2/(μ+2ρd) per kg and base mass fraction m = μ/(μ+2ρd). Credit no carbon or water to the film. Grant instant internal equilibration, constant feed at every point and quasi-steady film flux during the air step. These remove almost all resistances except the film. Actual pores, defects, exterior depletion, heat, chemistry and diffusion limits require measurements.

Give the finished sheet exactly the previous carbon curve q = M p/(b+p), with b the [original half pressure](../../sky/materials/joint.csv) and M = C(1+b/pᶜ). There are enough proposed pairs after film dilution for this hypothesis, without evidence that the pairs achieve it. Independently give the base the [earlier fitted commercial resin water curve](../../sky/amine/MODEL.md) at 25 °C, with [parameters](../../sky/amine/layers.csv) from the [Low et al. data](https://doi.org/10.1021/acs.jced.3c00401.s002). This is a water-loving comparison. No such measurement exists here for E.

    Q(a) = 3.24482 U a / [(1−K a)(1+(U−K)a)]
    U = 3.16993 exp(−0.716346), K = 0.795183, a = p/3169.93 Pa
    water per finished kg = m s Q(a), with multiplier s = 1 in the base comparison.

Integrating dq/dt = (A P/d)(p_out−p(q)) from zero gives t = d I/(A P), where

    Iᶜ(x) = C [x − (b/pᶜ) ln(1−x)] / (pᶜ+b)
    Iʷ = ∫₀ᵂ dq / [pʷ − 3169.93 Q⁻¹(q/(m s))].

Use Iʷ = ∞ when water equilibrium is within the ceiling. Otherwise the necessary and sufficient permeability ratio to reach xC by the time W is reached is Iᶜ(x)/Iʷ **in this model**. To retain the intrinsic half-time limit τ, solve d(μ+2ρd) ≤ 2Pᶜτ/Iᶜ(0.5). A thinner film at fixed permeabilities fills both species faster. Use 1 Barrer = 3.3464 × 10⁻¹⁶ mol m/(m² s Pa). The first AF1600 values lead to the following at the greatest permitted thickness for each response.

| Carbon target | 7269 | 218 |
|---|---:|---:|
| Film per face | 78 nm | 145 nm |
| Film share of finished mass | 0.65% | 1.20% |
| Water equilibrium, mol/kg | 6.85 | 6.81 |
| Interior RH when water hits ceiling | 9.52% | 30.36% |
| Time until water hits ceiling | 2.45 s | 18.35 s |
| Carbon half time | 318 s | 567 s |
| Required α at half loading | 161 | 38.3 |
| Required α at 90% loading | 336 | 83.4 |
| Required α for one hour of exposure | 1,822 | 243 |
| Max water Barrer at 527 CO₂ Barrer for one hour | 0.289 | 2.17 |
| Max s for equilibrium pass on water alone | 0.0701 | 0.2374 |

The one-hour test holds both inlet pressures constant and grants the largest allowable d. It is an exposure stress motivated by feed delivery in the [coupon experiment](../sites/LAB.md), independent of its axial dynamics. The near-75%-RH permeability proxy shortens the time to the water limit to 2.06 or 15.42 seconds. Even if chemical modification removes 75% of the reference uptake across the entire water curve (s = 0.25), the first film and 218 would admit 1.70 mol/kg at equilibrium and cross the water ceiling after 86 seconds.

## Energy, price and a discriminating experiment

* If all 6.81–6.85 mol/kg of equilibrium water cycles along with all C, 44 kJ/mol water as an illustrative regeneration duty at [US$5.376/GJ useful heat](../energy/heat.csv), without heat recovery, gives **$14.66/t for 7269 or $15.50/t for 218** just for water. Scale by the ratio of water swing fraction to carbon swing fraction. Partial water regeneration can reduce the duty but raises the next cycle's starting inventory. This calculation does not set an unavoidable energy floor or include the remainder of the plant.
* At 5,000 complete cycles delivering C on every cycle, even spending the full $5/t on coating allows only **$0.061 or $0.058 per coated m²**, respectively, from 5 × 5,000 × 0.0440095 C/(1,000 A). This grants perfect recovery, no downtime penalty, no interest and free replacement labor. Charge both faces and discarded sheets.
* A molecular hydrophobe that changes the local free energy or closes condensation sites can escape this passive-film comparison. At 80% RH a complete-wetting Kelvin estimate for water gives a meniscus radius about 4.7 nm from −2γVₘ/(RT ln a), using [the water constants and pore caveats in the hybrid silica study](https://doi.org/10.1021/acsami.5c04491). The [B90 cells](../sites/LAB.md) are micrometers across. Check smaller throats and swelling before attributing excess water to capillary condensation. [Chen et al.](https://doi.org/10.1021/acsami.6c04052) report large suppression on coated MOFs under [different test conditions](../../sky/benchmark/README.md). [Lu et al.](https://pubmed.ncbi.nlm.nih.gov/43206633/) report a PDMS-derived interface changing water affinity on charged carbon cloth, with five months of operation and a 30-year service-life **target**. Neither result transfers a vapor selectivity or lifetime to E.

**First measurement.** Compare otherwise matched uncoated, one-thickness and double-thickness E specimens to a chemically modified but unsealed specimen. Use independent synthesis lots, skin-only blanks, total gravimetry plus outlet analysis and the [two-species protocol](../../sky/assay/README.md). Hold the same partial pressures for both a timed exposure and verified equilibrium, starting dry and then wet. Include edge leaks, film mass, cycle residuals and heated release. If only breakthrough shifts and total equilibrium water recovers the uncoated value after mass correction, stop the passive barrier route. If equilibrium changes, test lost accessibility, irreversible history, pore closure and the carbon response before crediting a chemical improvement.

Run `python3 film.py` in this directory. Pass the path to the earlier `sky` directory as the single argument if it has moved. Blank times denote no crossing in the chosen water model.
