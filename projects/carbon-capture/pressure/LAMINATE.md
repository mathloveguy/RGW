# Could tighter packing solve the pressure problem?

[Decision](README.md) · [Gas inventory](PRESSURE.md) · [Flow through pellets](FLOW.md) · [Calculation](model/laminate.py)

**A narrow gas gap competes with diffusion time, pressure loss and surface cost.** Test 0.25 L of gas per kg, just below the [0.280 L/kg dry limit](PRESSURE.md). That amount of free gas still has to be recovered after each cycle. Here each support has one active coating of thickness d on each side and one gas gap per repeating unit. Assume zero support, spacer and pipe volume and 1,000 kg of active solid per m³ of coating. The calculation applies to this particular geometry.

## Match the original cycle time

[Hughes et al., Eqs. 20–22 and §3, pp. 11 and 22](https://escholarship.org/content/qt7349t41m/qt7349t41m_noSplash_c459b923821961b1df3eddbd57e5f112.pdf#page=11) fit a chemical resistance plus a diffusion time r²/(15 D) for a sphere of radius r. As before, use D = 0.5 × 4.11×10⁻¹² √T m²/s and T in kelvin. Their diffusion data are at one temperature. Treat this transfer to a flat coating as a test of the previous assumptions.

For a slab closed at its support, the mean diffusion time satisfies D u″ = −1, u′(0) = u(d) = 0. Averaging u = (d²−x²)/(2D) gives d²/(3D). Matching the diffusion time of a 525 µm pellet gives **117 µm** of coating. With an external void of 0.25 L/kg the available gas gap is **59 µm**. These dimensions are comparable in scale to [published PSA laminate examples](https://www.diva-portal.org/smash/get/diva2%3A982848/FULLTEXT01.pdf#page=9). Those applications do not validate this service.

* For 387 t the nominal one-sided area of supports is **1.65 million m²**. The entire $9.39m installed thermal budget would allow **$5.69/m²** if each support were also an exchanger. The nominal $300/kW/K in the earlier design therefore requires a specific manufacturing solution.
* Integrating the plane Poiseuille velocity profile gives Δp = 12 μ Q L²/(V gap²) where Q is volumetric flow and V the active channel gas volume. With 9 of 24 units adsorbing, 17.5 µPa·s gas, a linear decline from 67.29 to 45.87 m³/s and the [remaining fan allowance](SWITCHING.md), Δp ≤ 645 Pa. At this small fractional drop a constant-density screen gives **8.24 cm** maximum flow length. Reserving one quarter of the void for manifolds reduces it to **5.35 cm**. These [estimates](results/channels.csv) omit turns, entry losses, fouling and uneven flow.

## Allow a different coating thickness

Fix 34 and 145 °C. Let f = q/3 for delivered swing q. Even from extremes of a first-order uptake curve, adsorption and desorption each need at least −ln(1−f) time constants. Add both chemical and diffusion time constants to get A + B d² with A = 109.24 s and B = 1.719×10¹⁰ s/m². This grants complete regeneration, no extra gas to cycle and no time to heat or cool.

The active mass is at least K times that cycle time divided by q, where K = 809 mol/s. Divide by 2,000 d to obtain area in m². Minimizing over d gives d = √(A/B) and a [minimum area](results/laminate.csv) of **753,000 m²** at q = 2.42. Even $88/m² would cost $8.29/t on these surfaces alone. The lower result at q → 0 is 369,000 m². A hundredfold increase in D cuts both area estimates tenfold.

A design with multiple gas-access layers between sparse thermal partitions would avoid charging every coating as an exchanger. It must still demonstrate through-thickness thermal conductivity, adhesion, permeability, gas displacement and usable loading on the same sample. The geometry calculation gives no mechanical or fatigue qualification.
