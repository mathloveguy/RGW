# Can wider cold channels fit the hot gas allowance?

[Material comparison](README.md) · [Gas distribution](ports.csv) · [Cost cases](gaps.csv)

**The two distribution networks alone can exceed the proposed allowance.** Under the assumptions below, keeping 0.005 L/kg for them would require at least 39 individually isolated openings per module for 1 mm slits. The [priced case](../pressure/PULSE.md) has seven inlet and residue openings combined. Test a larger share of the volume for distribution before pursuing a mechanism to vary the gap.

## A distance bound on gas volume

Assume each module contains parallel gas paths identical in flow per kilogram at each instant. Each path traverses the full sequence of sorbents. Let its length be at most L and the depth of coating served on each side be at most d = 117.4 µm from the [slab calculation](../pressure/LAMINATE.md). Treat flow as steady at the instant of interest. Give feed and residue separate ducts with no local storage, uniform gas density within each network and a **35 m/s ceiling throughout**. Extending the bore limit to internal ducts is a test assumption. Model active density at most 1,000 kg/m³. The 69,962 kg in one module must occupy at least B = 69.96 m³.

Consider just one network. Let s be the length of a gas route between its opening and the mouth of its slit. A kilogram served via a route of length at most x must be within x + L + d + rᵢ of some opening center, where rᵢ encloses the opening. Even without subtracting overlaps, the fraction of mass so served is at most

    F(x) = min(1, c × 4π/(3B) × Σᵢ (x + L + d + rᵢ)³).

Use c = 1 for full spheres. Use c = ½ only for centers on the boundary of a convex shell, since each supporting half-space can contain at most half its sphere. Integrating 1 − F(x) over x ≥ 0 gives a lower bound on mean path length. Equal flow per kilogram makes this a flow-weighted bound too. In any duct segment of length ds carrying volume rate Q at speed at most u, the volume is at least Q ds/u. Sum over all segments or streamlines, accounting for a shared trunk once at its combined flow. Thus the network volume is at least inlet flow times mean path length divided by u. Add the two bounds using each network's own peak.

The [peak table](../pressure/results/pulse.csv), last row, and [mixed bore selection](../pressure/model/bores.py) at 35 m/s give 13.459 m³/s feed through 385, 385, 303 and 334 mm bores. Residue peaks at 10.166 m³/s through 385, 334 and 334 mm. For L = 1 mm the full-sphere bound gives 1.031 and 1.153 m respectively, hence **0.01045 L/kg**, rising to **0.01361 L/kg** with half spheres. Keeping both in 0.005 L/kg instead would require peak speeds of at least 73 or 95 m/s. These volumes precede any extra stub outside the modeled path, product branch and internal pore gas. Higher density, larger distributed apertures, a moving manifold, significant gas compression or different flow allocation changes the problem.

[Enumerate the inlet and outlet counts](port_bound.py). Give every opening a 385 mm diameter while pricing each as the cheapest 6-inch assembly in the 6–16 inch set. Even full spheres require at least 39 combined openings per module to fit 0.005 L/kg. Under [the same installation and ownership factors](../pressure/SWITCHING.md) that costs **$0.780/t** before product valves, actuation energy or renewals. Substituting this for the entire $0.372/t gas-switching line gives $6.19/t with long-lived media. The estimate assumes one dedicated assembly per opening. External distribution shared behind an isolating valve must count its gas inventory too.

## Reallocate the 0.020 L/kg

Allow 0.014 L/kg for manifolds, only slightly above the half-sphere bound, and 0.006 L/kg for the slits. This leaves **1.409 µm** hot clearance with zero support thickness. The [0.25 m stub sensitivity](../pressure/results/complete.csv) alone adds 0.002445 L/kg if outside the ducts. No actual manifold layout is known to fit.

Apply the [no-slip pressure-drop screen](../pressure/LAMINATE.md) with a uniform gap h and channel volume V. Use 12 μ Q L²/(V h²), conservatively assigning the full inlet or release rate along the entire path. Cold viscosity is 17.5 µPa s and hot viscosity is a 25 µPa s sensitivity. Of 1,000 Pa fan allowance, the priced branches take 609.6 Pa on the raw-flow basis. This leaves 418.2 Pa at conditioned flow, even granting zero loss to the distributors. The fixed path limit falls from 1.388 mm with 0.015 L/kg of channels to **0.351 mm** after reallocation. Roughness, slip, entry losses, heat transfer, space for twelve layers and manufacturing tolerance could all matter at this scale.

Test a gap wider during cold uptake, with the extra gas volume displaced at low pressure and absent from the isolated hot inventory. Keep the original cycle period and grant identical uptake, heat transfer and complete cold recycle. Use a [rigid shell](../pressure/model/vessel.py) sized to the largest volume. Charge the extra hot drop at the [local compression price slope](../pressure/model/complete.py), a 1 kPa recycle blower at 70% efficiency and net electrical work per stroke volume of 1 bar equivalent over the complete cycle. A 65 bar equivalent is a separate dissipation stress. Neither value establishes the work of an actual mechanism.

| Path | Cold gap | Extra hot drop | 210,000 cycles, $/t | Ten years, $/t | If displaced gas vents, recovery |
|---|---:|---:|---:|---:|---:|
| 0.20 mm fixed, fan saving | 1.41 µm | <0.001 bar | 5.770 | 5.840 | unchanged |
| 10 mm changing, minimum gap | 13.14 µm | 0.124 bar | 5.793 | 5.863 | 94.981% |
| 10 mm changing, fan saving | 23.00 µm | 0.124 bar | 5.780 | 5.850 | 94.965% |
| 25 mm changing, minimum gap | 24.20 µm | 0.773 bar | 5.810 | 5.880 | 94.963% |

Costs assume the gas returns. The final column is a separate loss sensitivity. Fan-saving rows credit all unused fan allowance at the [project power rate](../pressure/model/switching.py), including shared cooling. The 23 µm case is the cheapest 10 mm case among the minimum gap and integer µm gaps up to 100. The 0.20 mm ten-year result leaves **3.2 Pa** equivalent for all additional fan resistance. There is no evidence of that margin in a real device.

In the minimum-gap 10 mm case, the additional 0.04996 L/kg costs $0.0050/t in shell, $0.0022/t in lost pressure and $0.0010/t in motion and return. At 65 bar equivalent the subtotal becomes $5.854/t even at long life. At 1 bar equivalent the remaining budget buys just **$0.140/m²** of new hardware across 2.68 million m². If a water-equivalent volume also follows the 111 K swing, its sensible heat is 0.230 GJ/t. Only 4.2% of that can remain unrecovered at the project's heat and cooling rates before using up the margin, even ignoring recovery equipment.

## Why the cold gas must be counted

At the [original terminal mean](../pressure/PURITY.md), each extra litre displaced at 1 bar and 34 °C contains 0.03916 mol gas with 24.83% CO₂ and 74.20% inerts. For a vent that replaces ordinary tail gas, deduct the tail CO₂ that would have left with the same inerts, 0.02244 mol per mol inert. At the 10 mm minimum this leaves **189 extra t CO₂/y** lost. Over 99.76% of that incremental loss must be avoided to retain the nominal result without retuning. The original numerical margin is only 0.44 t/y. These estimates hold the bed response fixed. Recycling gas alone does not establish its recapture.

**Next decision.** Measure the isolated volume and pressure loss of the entire flow path per kilogram, together with the terminal gas distribution. A larger manifold share also changes [purity and retained CO₂](../pressure/PURITY.md). No listed cost includes routing construction, a motion mechanism, its cycle life or a verified wet balance. The slight model discounts cannot demonstrate the target. A design that removes distributor gas from the hot inventory could change the comparison, provided the return, extra pressure loss, heat and installed cost are all measured.
