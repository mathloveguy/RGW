# A hot release measurement that could change the decision

[Conditional bounds](lift.csv) · [Reproduce](lift.py) · [Material and energy checks](DATA.md)

Suppose a laboratory can release the adsorbed carbon with **free heat at 80 °C**, cool the gas for free and choose a different collection pressure for each increment. Could paying only for the final pressure rise to atmospheric pressure rescue the $5 target?

For a reversible, thermally shifted Langmuir family at the **60.7 kJ/mol** heat used in [Shen et al., Table 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC13500661.1/41467_2026_75916_MOESM1_ESM.pdf#page=55), the answer is **no at $85.10/MWh**. Even granting a separate frictionless compressor for each infinitesimal parcel, electricity to reach 100 kPa costs at least **$6.43/t** at 95% release. This test omits heat cost, collecting the air, cooling, all equipment and dense-phase delivery. It checks a proposed thermal substitute for carrier gas. The real material may show a different affinity shift when water activity, electrical field or chemistry changes.

## Derivation for heterogeneous, noninteracting populations

Take cold air at T = 298.15 K, 100 kPa, 420 dry ppm CO₂ and 80% RH. Then p₀ = 40.935 Pa CO₂. Population i starts no more loaded than its equilibrium at p₀. Let u ∈ (0,1] be the fraction of **that population's initial loading** still present. Assume monotonic release of each population, no new carbon supply, no carbon transfer between populations, no regeneration gradient except heat, and a reversible isotherm at fixed background conditions. Gas is ideal. Water removal and gas isolation are free. Product from each increment is collected pure at partial pressure p and compressed at T to P. The model provides no additional work from heat engines or other resources.

Write pᵢ(T,u) for the equilibrium pressure at that loading. If the isotherm is concave through the origin, reaching fraction u of the initial loading requires pᵢ(T,u) ≤ u p₀. More generally take

    pᵢ(T,u) ≤ p₀ u^(1/N).

A Hill population with steepness nᵢ ≤ N satisfies this. The equilibrium pressure is proportional to the occupancy odds raised to 1/nᵢ. Reducing the occupancy by factor u reduces its odds by at least that factor. For N → ∞ only monotonicity is needed.

At regeneration up to U = 353.15 K, write D = 1/T−1/U. Bound the logarithmic isosteric pressure shift at each loading by Hᵢ(u)D/R. A constant positive adsorption heat magnitude Hᵢ gives the usual van ’t Hoff shift. The same expression works with a loading-dependent heat averaged along the isostere in inverse temperature. Spontaneous release requires

    ln p ≤ ln p₀ + (ln u)/N + Hᵢ(u) D/R.

Let wᵢ be the initial molar inventory shares with sum one, bᵢ the fractions left at the end, b = Σ wᵢ bᵢ, and H̄ the **released-mole-weighted** mean of the bounds Hᵢ(u). Integrate RT ln(P/p) from bᵢ to 1 over each population. Since φ(x) = 1−x+x ln x is convex, Σ wᵢ φ(bᵢ) ≥ φ(b). Per mole delivered,

    W ≥ RT [ ln(P/p₀) − H̄ D/R + φ(b)/(N(1−b)) ].

The inequality even allows recovery of ideal expansion work if a parcel arrives above P. Its loading term is sharp in the low-occupancy Hill limit with equal depletion fractions and reversible pressure tracking. Applying terminal pressure to the entire product would overcharge a variable-pressure design. An average adsorption heat over a different loading window is insufficient evidence for H̄.

## Numbers and the next measurement

Assume b = 0.05 and H̄ = 60.7 kJ/mol. The pressure columns additionally require a uniform isosteric shift ceiling and the same depletion fraction in every population.

| Cold curve | Highest starting pressure, Pa | Highest pressure at 5% left, Pa | Reversible kWh/t to 100 kPa | Power alone, US $/t | Least H̄ consistent with a $5 pressure bill, kJ/mol |
|---|---:|---:|---:|---:|---:|
| Concave, N = 1 | 1,855 | 92.7 | 75.57 | 6.43 | 77.81 |
| N = 2 | 1,855 | 414.7 | 68.98 | 5.87 | 71.10 |
| Any monotone curve | 1,855 | 1,855 | 62.39 | 5.31 | 64.40 |

Even the N = 1 pressure bill falls to $4.42/t at the [New Mexico mean](../energy/README.md), leaving only $0.58/t for everything else. Merely raising the adsorption heat worsens the heat bill unless another mechanism supplies the pressure shift. Paying for Joule heat at 60.7 kJ/mol already costs $32.60/t for that term alone without heat recovery. These are separate checks.

## Why check a nonlinear humidity or field response?

The workbook itself gives a reason to test the assumptions. Match Fig. 3C release peaks in columns O–R to the nearest interpolated temperatures in S–U. The one electrical temperature trace is a proxy for both electrical runs. Assume the outlet is at inlet pressure, the CO₂ reference is 400 ppm and the plotted temperatures are representative. A uniform 60.7 kJ/mol shift could then multiply pressure by at most 47.8 at 80.9 °C.

| Trace | Temperature proxy, °C | Peak C/C₀ | Ratio to uniform thermal ceiling | Uniform H needed even at release onset, kJ/mol |
|---|---:|---:|---:|---:|
| Conventional heating, dry | 80.5 | 86.06 | 1.84 | 70.4 |
| Joule heating, dry | 80.9 | 147.57 | 3.09 | 78.4 |
| Joule heating, humid uptake | 80.9 | 288.95 | 6.05 | 89.0 |

[Peak calculations](peaks.csv) · [Source and code](README.md). Even the externally heated control exceeds this simplified ceiling. **A peak alone cannot be attributed to electrical assistance.** A high-affinity fraction, varying isosteric heats, changing water content, unresolved hot regions, concentration normalization and transient flow all warrant checks. The peak test assumes a uniform upper bound and cannot establish the average H̄ in the work bound.

**Proposed discriminating test.** Measure isosteres during a sweep-free pressure staircase at 25, 60 and 80 °C. Match the carbon loading and water activity in one series, then intentionally vary humidity in a separate series. Compare contacts open, externally heated, and electrically driven samples at matched internal temperature profiles. Settle each pressure on both sorption branches and separately record transient peaks, integrated recovered carbon, water, loss of active phase and signed input power. A peak in a flowing argon stream cannot establish the equilibrium pressure at 5% remaining. Calculate the recovered-mole average of ln p directly. Against the N = 1 thermal envelope, a change in geometric mean collection pressure of **at least 2.93×** is needed just to fit the US $5 compression allowance. If such an effect appears, account for its driving energy and verify the full cycle again.
