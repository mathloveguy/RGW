# Round passages with separate gas contacts

[Joined results](README.md) · [Code](lattice.py) · [Axial mixing](AXIAL.md) · [Reproduction](REPRODUCE.md)

The point of changing the shape is to use both the width and the height of the solid near each small opening. At fixed uptake time a slit costs volume proportional to its width. A circular passage costs volume proportional to its diameter squared, with a radial diffusion penalty. The difference matters at a mobile volume of only a few hundredths of a litre per kg.

## A bound on the lateral diffusion time

Run 0.70 µm diameter straight bores on a triangular lattice parallel to the metal collector. Each has a regular hexagonal cell. Length along the flow is 50 µm in total. Within the active material take 0.0047 L of mobile pores per kg, inside a 1 L/kg envelope. Let f be the additional bore volume per active envelope volume. Compute transverse diffusion to the bore wall with a reflecting hexagon boundary. Grant a uniform local gas composition in each contact.

In µm let a be the bore radius and h half the lattice pitch. Equating the hexagon area to πa²(1+1/f) gives 2√3 h² = πa²(1+1/f). Let R(θ) be the distance to the hexagon boundary and mᵢ the angular mean of Rⁱ. On a half-sector R = h sec θ for 0 ≤ θ ≤ π/6. Integration gives

    m₂ = 2√3 h²/π
    m₄ = (2√3 h⁴/π) (1 + 1/9)
    m₆ = (2√3 h⁶/π) (1 + 2/9 + 1/45).

Let u solve −Δu = 1 in the material, u = 0 at the bore and normal derivative zero on the outer boundary. Its spatial mean is the mean response time of the linear diffusion step multiplied by diffusivity. This follows by integrating the decaying concentration deficit from unit initial condition over time. Integration by parts gives ∫u = ∫|∇u|².

**Upper bound.** Use radial flux j = (r² − R²)/(2r) in the radial direction. It has divergence 1 and zero normal component on the hexagon. The difference from −∇u is orthogonal to ∇u by integration by parts, so ∫|j|² bounds ∫u from above. Integrating over radius and applying Jensen's inequality to log(R²/a²) with weights R⁴ gives

    mean u ≤ 2 [m₄ (log(m₆/(m₄a²))/8 − 3/16) + m₂a²/4 − a⁴/16] / (m₂ − a²).

**Lower bound.** For a ≤ r ≤ √m₂ the flux across the parts of the circle inside the cell has magnitude at least π(m₂ − r²), the minimum area remaining outside. Those arcs have length at most 2πr even where the circle crosses a side. Cauchy–Schwarz and integration in r give

    mean u ≥ [m₂² log(m₂/a²)/4 − m₂(m₂−a²)/2 + (m₂²−a⁴)/8] / (m₂−a²).

The code checks that the upper bound is within 5% of the lower at each selected point. The upper bound divided by the pore fraction φ gives an equivalent resistance for the reference material coefficient. Equate that to the [reference sphere](PORES.md) value d²/(60 × 0.5). Use d = √(30 upper / φ) in the time law. This matches a bound on one mean time. It does not bound a nonlinear adsorption trajectory or establish transfer through a manufactured wall.

## Can gas reach the solid?

Use the same manifold and 0.25 m port stub proxy as for the slits. Replace the entire slit volume with f L/kg. For each active vessel divide total bore volume by length to obtain opening area. With velocity u and viscosity 17.5 µPa s use the nominal circular-passage pressure drop 32 μ u L / (2a)². Keep 20% of residual head outside this calculation. Rarefaction, short entrances, wall roughness, water and particles all require measurement. The [collector calculation](STACK.md) uses a fixed 176 µm of active material per face of 6 µm foil. Retain the heat penalty, 30 s transfer time and renewal assumptions. The 0.10 W/m/K screen on through-stack conductivity is a design ceiling on what we ask of the material, not a demonstrated value.

The [single-path bound](AXIAL.md) and staged results answer different questions. In the first, all 50 µm share a straight path with axial diffusion. In the second, split the same bore volume and cumulative length between perfectly mixed zones in series, proportional to the material in each. Within each zone the inlet passes a common mixed composition. Assume no backflow across zone boundaries. Each kinetic cut has 1, 2 or 12 such zones. At fixed inlet volume flow the nominal sum of the bore friction losses stays unchanged. Some implied runs are extremely short, so losses at the interfaces could dominate.

### Minimum link budget under a specified isolation rule

For a constant-property connecting duct with velocity v, length l, diffusivity D and no reaction, the steady one-dimensional solute flux per unit gas flow is y₁ + (y₁−y₂)/(exp(vl/D)−1). Require the sum of reverse coefficients for N links to be at most 0.0001 by assigning each Pe = log(1 + N/0.0001). This is a design rule for unit concentration differences, not a solved coupled cascade. Use nominal inlet volume rate Q in every link and one velocity head at 1.25 kg/m³ per link. At a remaining pressure budget P the total link volume must obey

    V ≥ N² Q D Pe × 1.25/(2P).

Indeed V ≥ Q D Pe Σ(1/vᵢ²) and 1.25 Σ vᵢ² ≤ 2P. Apply Cauchy–Schwarz. Equal velocities attain the model minimum. Reducing downstream volume flows changes both reverse mixing and pressure. Friction, dead ends, flow redistribution, gas accumulation, practical minimum lengths and changes in temperature have not been resolved. A nominal fit is only a screen on the scale of the remaining space. Wall fabrication, seals and the actual separator assemblies need an installed price.

## Interpreting the comparisons

* [Fixed bed](lattice.csv) replays the first optimized coordinates at 144, 12 and 24 zones. Each row resizes active mass to preserve the annual inlet at the new dose. [Staged](staged.csv) reoptimizes with 12 mixed zones, including the link reserve during search.
* [Higher capacity](rich.csv) and [outage-constrained](weekly.csv) repeat that 12-zone search with saturation at 3.8 mol/kg. [Siegelman et al., pure-CO₂ desorption isobars and Figure S10](https://escholarship.org/content/qt924957dz/qt924957dz_noSplash_ecb16894f35e298ccfdecd03699ebc8f.pdf#page=14) describe full capacities around 3.5–4.0 mmol/g for a family of diamine-appended materials. [The volumetric check](PACKING.md) lowers the high endpoint at the selected density. This motivates the scale alone. No cited solid combines this with the required isotherm steps, wet working capacity, density, reaction heat, low porosity, rapid release at 66 bar, cycle life and price. The code scales the saturation and lean loading together. The activation time and heat per mole are held fixed. The energy and kinetic limits still apply at each instant.
* The price includes separate peak checks of both dryers and the same six splitter stages plus two mixed receivers. The mixing sensitivity still uses the nominal product pulse. Compare a $6/kg solid to pricing proportional to saturation capacity, which gives $7.60/kg at 3.8 mol/kg. The latter sensitivity only reprices the media. The price ceiling assigns all remaining dollars to media. Every cost row omits the installation cost of the inter-zone links and other unpriced equipment. `preliminary_ok` excludes the separate `link_fits` and `single_path_fails` indicators.

The [intermediate weather design](temperate.csv) joins the same material and 12 contacts to a less fragmented calendar. Its reported subtotal uses the coolest hours to allow comparison on the same basis. The [separate shutdown test](STOPS.md) reports costs for the constructed calendars. For 2024 the number of stops required by the price test drops from 49 to 23.
