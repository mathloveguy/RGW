# Can the bed make 66 bar?

[Decision](README.md) · [Previous design](../humid/DESIGN.md) · [Wet gas](results/wet.csv) · [Closed charge](results/closed.csv)

**An isolated bed with the proposed packing cannot.** The design calls for 2.42 mol CO₂/kg delivered at 66 bar absolute after heating from 34 to 145 °C. It allows 3 mol/kg total available capacity. Even releasing it all falls short of opening the outlet. A pressure transfer from another bed changes that balance.

## Count free gas before counting product

[Hughes et al., Table 1](https://escholarship.org/content/qt7349t41m/qt7349t41m_noSplash_c459b923821961b1df3eddbd57e5f112.pdf#page=14) give 68% void and particle density 1,000 kg/m³. These imply 320 kg of solid per m³ and 2.125 L/kg of external gas space. As a cross-check, the [Milner supporting information, pp. S34–35](https://ndownloader.figshare.com/files/9320071#page=34) gives 0.63 g over 5.25 inches in a tube with 0.25 inch OD and 0.035 inch wall. Internal volume is 2.19 cm³, implying 288 kg/m³ and **2.475 L/kg** at the same estimated particle density. Keep the smaller project value. Exclude additional accessible intraparticle gas and pipe volume.

Use the [isochoric adsorption compressor balance](https://doi.org/10.1016/j.susmat.2016.09.001). For a rigid bed with no incoming gas during heat-up, per kg of solid,

    delivered CO₂ ≤ q_rich − q_lean − V × (c_hot − c_cold)

Here q is absolute adsorbed CO₂ in mol/kg, V is external volume in L/kg, and c is CO₂ in mol/L of free gas. The right side must be positive to sustain withdrawal. This test precedes all heat, desorption kinetics and purge checks. Never charge gas twice if an isotherm already includes a gas volume.

* Grant a void filled with pure CO₂ at 1 bar and 34 °C at no cost, 0.08359 mol/kg, even though the real charge also contains nitrogen and oxygen. At 66 bar and 145 °C the dry gas requires 4.48168 mol/kg. Required swing for 2.42 mol/kg of product is **6.818 mol/kg**. Holding swing at 3.00 instead requires V ≤ **0.280 L/kg** or at least 781 kg/m³ with unchanged particle density, before heat-transfer hardware.
* At V = 2.125 L/kg, a 2.42 mol/kg release reaches at most 38.55 bar dry, and a 3.00 release reaches 46.85 bar. These ceilings neglect all re-adsorption. At 1.000 L/kg the same 3.00 could exceed 66 bar but only 0.930 mol/kg would be deliverable at pressure.
* With 0.0352 mol H₂O per mol CO₂, the 66 bar HEOS mixture needs 4.351 mol CO₂/kg in the void and a **6.687 mol/kg** total swing. In all 16 cases covering three real-fluid models and ideal gas up to 15 mol% water, the hot gas alone requires more than the entire 3.084 mol/kg initial CO₂. At the wettest point ideal gas needs 3.43 mol/kg. The high water fractions can exceed saturation. [Hou et al., Table 1](https://spiral.imperial.ac.uk/server/api/core/bitstreams/3a67a1aa-6837-4798-9962-2ce5afede921/content#page=19) measured 9.45 mol% water at 150 °C and 71.97 bar and 4.46% at 125 °C and 73.21 bar in saturated vapor. Neither is an exact kiln point.

[fluid.py](model/fluid.py) uses [CoolProp 7.2.0, Span–Wagner for pure CO₂](https://coolprop.org/fluid_properties/fluids/CarbonDioxide.html). HEOS mixtures, Peng–Robinson and Soave–Redlich–Kwong with default interactions test sensitivity in a forced vapor phase. They do not establish a stable phase. Water fraction in the gas space can differ from the net water ratio. Steam dilution may help total pressure but lowers CO₂ fugacity and requires removal. Admitting inert gas to raise pressure compromises purity.

## Define the point of delivery

The [nine-bed charge](PULSE.md) prices 66 bar **inside** the hot adsorber. At the modeled peak, the product valve loses about 0.0918 bar. Holding that loss and mole ratio fixed for a diagnostic gives the following [three interpretations](results/outlet_basis.csv).

| Requirement | Necessary bed total, bar absolute | Wet outlet total, bar | Outlet CO₂ partial, bar | CO₂ in the original void, mol/kg |
|---|---:|---:|---:|---:|
| Bed reaches 66 bar | 66.000 | 65.908 | 63.667 | 4.351 |
| Outlet total reaches 66 bar | 66.092 | 66.000 | 63.756 | 4.357 |
| Outlet CO₂ partial pressure reaches 66 bar | 68.415 | 68.323 | 66.000 | 4.529 |

The last two rows are necessary pressure targets at the assumed pressure loss. They were not used as equilibrium points in the cost ledger. Meeting either would require rechecking the material, flow, pressure loss, equipment and cost at the new condition. Fugacity, CO₂ partial pressure and total pressure have different meanings. At 66 bar in the bed, gas-phase CO₂ fugacity is about 57.66 bar.
