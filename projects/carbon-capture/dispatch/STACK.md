# Can several gas layers share a heat collector?

[Conductance and metal](decision.csv) · [Single-layer check](FOIL.md) · [Gas transport](PORES.md) · [Flow-direction check](AXIAL.md)

A thin active layer speeds up diffusion. Repeating a 6 µm metal sheet at every such layer can erase that benefit in sensible heat. Instead, put several parallel gas layers on each side of a shared metal sheet. The heat now crosses the intermediate material and then travels along the metal to collection lines. Both paths must be short.

## Accounting

Take a reference envelope of 1 L/kg active material, coating half-depth d in µm and n such depths per side. In the slit layout, gas-facing area is twice the single-sided projected area S in [package.csv](package.csv). The collector area in [decision.csv](decision.csv) is S/n. Do not divide the slit volume by n.

* Aluminum volume per kg is 6/(2nd) L. Increase the 1.5 kJ/kg/K heat capacity by 2.7 × 0.935 times that volume and pay for the additional shell space. Do not add the same material to the gas inventory. The [metal price and properties](FOIL.md) are only proxies.
* Reserve 30 s per cycle for transfers and settling. Charge for shell renewal after 210,000 cycles. The base 3 mol/kg assumption is retained without degradation. Require installed thermal conductance equal to active mass M times γ divided by 0.95. The listed effective UA is Mγ before that gross-up. Allow half of the 5% drop in useful driving force to each of the through-stack and in-plane paths.
* For uniform heating of a slab of half-span h in metres against a cooled face, the maximum drop is the volumetric source times h²/(2k). Take h = nd × 10⁻⁶ × (1 + V) with V the numerical mobile volume in L/kg. This deliberately rounds the path up by including external volume as well. For a source density of 1,000γ per kelvin, the effective through-stack k must be at least 1,000γh²/0.05 W/m/K. This k must include interfaces and intervening gaps.
* For the other direction the effective heat load per projected metal area per kelvin is w = Mγ/(S/n). With a 6 µm sheet at 229 W/m/K the maximum run p is √(0.05 × 229 × 6 × 10⁻⁶ / w). Budget one contact line every 2p. Divide all thermal equipment dollars remaining after raw metal by total line length for a ceiling per metre. No additional allowance for bonding, circulating fluid, distributors or controls is implicit in that ceiling.

## Linked model results

| Case | Change | Model subtotal, $/t |
|---|---|---:|
| short | One depth per side, reference pore transport | 6.660 |
| fast | One depth, 400 times the reference effective coefficient | 5.821 |
| bundle | 16 depths per side, reference coefficient | 5.828 |
| deep | 32 depths per side, reference coefficient | 5.823 |
| bundle_loop | 16 depths, two thermal resistances per recovery hold | 6.249 |
| bundle_year | 16 depths, three week-minimum stops in 2024 | 7.285 |

These are different optimized beds. They include the six-stage splitter sensitivity and mixed receivers. Both film flows were iterated except for `bundle_loop`, which uses the one-way peak correction. None includes a demonstrated gas distribution network. The $5.828/t case requires 4.05 million m² of aluminum, a 69.7 µm half-stack with effective k at least 0.00967 W/m/K, contact runs up to 2.26 mm, and about 897,000 km of lines. The thermal equipment budget after raw metal allows **less than one cent per metre** even before paying for the other thermal hardware. The separate $97,301 margin below $5.84/t would have to cover every omitted capital item at the assumed burden if there were no additional operating costs.

At 32 depths the extra saving is just $0.00488/t, at a required through-stack k of 0.0256 W/m/K and a nominal 46.7 nm gap. The axial uptake ceiling falls to 0.893 mol/kg against 2.357 required. It does not solve [back-diffusion](AXIAL.md), which independently conflicts with one continuous gas passage. A [different geometry](LATTICE.md) puts round bores parallel to the collector and prices an ideal sequence of independently mixed gas contacts. The first experiment should measure a populated stack's wet pressure loss, axial mixing, through-stack conductance, edge resistance and retained loading on the same specimen.
