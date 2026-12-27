# Can the same coating admit gas and retain little of it?

[Inverse calculation](pore_budget.py) · [Thresholds](pore_budget.csv) · [Material screen](../mobile/) · [Heat carrier](FOIL.md)

**The 0.2 mm path in the low-cost eight-bed case conflicts with the reference pore-transport law.** Even allowing coating thickness to change at fixed uptake time, the effective diffusivity coefficient would have to rise by about 405 times. With the reference coefficient the longest path is about 10 µm. At that endpoint a 6 µm aluminum carrier adds 140% to the sensible heat capacity. All three estimates are conditional on the specified footprint, routing, density and rate model. They are not bounds on other adsorption or transport mechanisms.

## Link the two earlier assumptions

[Hughes et al., equations 20–22 and Table 1](https://escholarship.org/content/qt7349t41m/qt7349t41m_noSplash_c459b923821961b1df3eddbd57e5f112.pdf#page=11) add reaction time and a particle diffusion time proportional to squared radius divided by particle porosity times effective diffusivity. The diffusivity parameter was fitted to breakthrough at one temperature. The [inherited implementation](../humid/model/front.py) takes D = 4.11 × 10⁻¹² √T in m²/s, T in kelvin. The fit does not establish the same law at low porosity, high pressure or with the target cooperative material. Treat it as a comparison.

Use 1 L of particle envelope per kg, including accessible **mobile** macropores, and give the bound phase no extra void. Let φ be the fraction of that envelope occupied by those macropores. Their free gas occupies φ L/kg. This explicitly assumes the gas in those pores experiences the same pressure swing and rebinds as in [the cost model](METHOD.md). Micropore uptake already measured in the bound phase cannot be counted a second time. A different measured transient or excess-adsorption convention would require redoing this inventory.

Let t be coating thickness divided by the [reference slab depth](../pressure/LAMINATE.md) at the effective kinetic diameter, for which the earlier model used porosity 0.5. Preserving the same diffusion time with a diffusivity coefficient multiplier b requires t² = 2bφ. The original 0.5 porosity cannot be granted as free mobile gas inside a total allowance near 0.03 L/kg.

## Solve for the missing diffusivity

Keep the allocated duct volume, ports, proposed total free volume, nominal flow and pressure budget fixed. Call the volume left for slits and pores A in L/kg. Let c be the slit volume required at the original thickness. For uniform parallel slits of path length L and total one-sided support area S, pressure drop scales as L²/(S gap³) at fixed gas flow. Increasing thickness by t divides S by t, so the required slit volume becomes c t^(−2/3). The linked condition is

    φ + c (2 b φ)^(−1/3) ≤ A.

The left side is strictly convex. At the minimum its slit term is three times the pore term. The lowest multiplier consistent with this screen, and the associated geometry, satisfy

    φ = A/4,      t = (4c/(3A))^(3/2),      b = 128 c³ / (27 A⁴).

The [script](pore_budget.py) checks both identities at the computed solution. Because c scales as L^(2/3), the required multiplier scales as L². Holding the budget fixed, the maximum path with b = 1 is L divided by the square root of the required multiplier. At fixed original thickness the multiplier is at least 1/[2(A−c)] when A > c. A nonpositive residual already rules out the fixed geometry.

| Cycle, 0.1% feed reserve | A, L/kg | Fixed-depth multiplier | Best multiplier | Path at b = 1, µm | Depth there, µm | Required area, million m² |
|---|---:|---:|---:|---:|---:|---:|
| year | 0.009071 | 1,107 | 448 | 9.45 | 3.61 | 60.6 |
| shift | 0.009508 | 789 | 405 | 9.93 | 3.62 | 64.5 |
| fluid | 0.009561 | 767 | 401 | 9.99 | 3.46 | 70.3 |

This analytical comparison freezes the duct allocation. It neither resizes the vessel for the larger support nor charges the heat to cycle it. The updated designs below do both. They retain the generous 1 mm local reach for computing the port-distance allowance and assign 10% extra duct volume over that geometric lower estimate. There is no proof such a short distribution network exists.

## Reprice after linking the geometry

The `short`, `medium` and `fast` cases in [the optimization](financed.py) use φ = 0.003, paths of 10, 50 and 200 µm and multipliers of 1, 25 and 400 respectively. This choice holds L²/b constant. The kinetic diameter remains the **equivalent** one for the reference rate law. Actual slab depth is that diameter times √(2bφ/20). Recompute support area, slit volume, shell volume and the heat capacity of a 6 µm carrier from that depth. The pore gas counts toward the total gas inventory but is already in the particle envelope. Reserve 30 s for switching and renew the shell at 210,000 cycles. The heat carrier must fit the same installed thermal budget. Gas transfer into a material, active density and pore accessibility are assumptions, and raising the fitted coefficient has no demonstrated manufacturing route.

A decisive experiment would measure uptake time versus coating thickness and the transient unbound gas inventory on the **same** conditioned coupon. Separate the chemical intercept from the thickness-squared slope. Combine that slope with a pressure-drop measurement on a populated support before extrapolating to an entire kiln.

## How small is too small for the flow model?

The gap and the gas path length are different dimensions. In the 16-depth `bundle` design the path is 10 µm long but the computed gap is just **50.8 nm**. Even putting all residual mobile space into the slits gives only 65.4 nm. No-slip continuum pressure loss is a poor model at this scale. [The microchannel review, §3.1 and Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC10384330/) gives air near atmospheric pressure a representative mean free path around 70 nm and describes the slip and transition regimes. Dividing that proxy by 50.8 nm gives a gap-based Knudsen number about 1.38. The proxy does not measure this wet mixture. A kinetic calculation and a coupon test are needed before assigning pressure drop or heat transfer. No savings from assumed wall slip are included.

A second screen **does not use a pressure-drop correlation**. Require a minimum open gap g. With one-sided reference support area S₀ over mass M, let c₀ = 1000 g S₀/M in L/kg for g in metres. At the same diffusion time, the combined occupancy satisfies

    φ + c₀ / √(2 b φ) ≤ A.

The convex left side is minimized when the slit term equals twice the pore term. Hence φ = A/3 at the limiting b, and b ≥ 27 c₀²/(8 A³). For the original `shift` budget the largest possible gap at b = 1 is **53.0 nm**, regardless of channel length. Even a 0.7 µm gap requires b ≥ 174.6. For the revised `bundle` routing the corresponding figures are 66.1 nm and 112.1 times. These are fixed-envelope, uniform-area statements. The 0.7 µm choice puts the air proxy at Kn = 0.1, still far from a demonstrated no-slip regime. [A rinse test](RINSE.md) buys a larger gas envelope at a cost in product and heat.
