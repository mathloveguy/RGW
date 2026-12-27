# Can gas reach the proposed solid?

[Cost test](GATE.md) · [Flow and diffusion](LAMINATE.md) · [Bore search](model/bores.py) · [Axial uptake](COLUMN.md)

**The cost model needs 0.020 L/kg of mobile gas, including distribution.** The seven-bed point allows only 8.91 m³ across 446 t of active solid. A measured laminate would need drastic changes in packing before a price comparison is meaningful.

## Compare measured densities

[Milner et al., discussion of Fig. 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8221660/) give **0.94 g/cm³** for activated dmpn–Mg₂(dobpdc) crystals and 2.42 mol/kg from 0.15 bar at 40 °C to 1 bar at 100 °C. The latter is the historical basis for Q. The [LBNL/Mosaic coating C728S1139, Table 3-6](https://escholarship.org/content/qt6s587612/qt6s587612.pdf#page=31) reached 0.25 g/cm³. Its densest listed counterpart reached 0.37 g/cm³. These are separate data, used as bounding examples.

Give the entire 0.25 g/cm³ coating the crystal's performance. External space within that coating would be 1/0.25 − 1/0.94 = **2.936 L/kg** if voids alone explained the density difference. Even 1% of that volume accessible to compressed gas exceeds the screened 0.02375 L/kg economic limit. Binder, blocked pores, pore-gas conventions and crystal changes require direct measurements. Do not infer gas volume from bulk density alone.

For the hypothetical, much denser coating, use the [slab diffusion estimate](LAMINATE.md). At the original diffusion time, thickness is 117 µm and modeled support area 1.90 million m². Dedicating all mobile volume to channels gives a gap of 4.70 µm. Reserving a quarter for manifolds leaves **3.52 µm**. The no-slip plate calculation then gives **1.34 mm** permissible flow length with the nominal ports or about 1.32 mm with the revised ports. The manifold allowance corresponds to just 0.253 m flow-weighted average length when both streams travel at 30 m/s. Real surface texture, slip, lateral distribution and particle contamination need testing. See [geometry sweep](results/access.csv). No fabrication method has been validated.

Even assuming zero expense for the supports, extra cycling heat capacity of 2.66% of the active solid consumes the [revised operating margin](results/mixed_edges.csv). The [steel heat capacity proxy](VESSEL.md) gives that thermal mass at just **2.48 µm** continuous equivalent thickness over this area. This is an energy limit. It confers no pressure rating. A sparse stack with many flow-access layers per thermal section might reduce this burden, provided the effective through-thickness conductance holds.

## Do nominal ports give the right count?

[Walworth Class 600, p. 30](https://southwestvalveinc.com/wp-content/uploads/2021/10/Walworth-Trunnion-Ball-2016-2.pdf#page=30) lists 303, 334 and 385 mm bores for nominal 12, 14 and 16 inches. At 30 m/s, eighteen 385 mm openings pass 62.9 m³/s, below 67.29 required. Use catalog bores for feed and residue, with the original [actuator and cost basis](SWITCHING.md). This deliberately mixes several vendors to stress a physical dimension. There is no assembled quote.

Parallel ports share a common pressure drop. For nominal flow coefficient Cᵥ and area A, give each conductance proportional to

    [6.89476 / (0.0000630902 Cᵥ)² + 0.25/A²]^(−1/2).

Distribute flow in proportion to conductance, constrain each bore speed and enumerate combinations among six sizes from 6 to 16 inches. The pressure drop is a screening approximation. Body and trim performance in wet gas remain unverified.

| [Parallel port result](results/bores.csv), seven beds | Inlet per bed | Residue per bed | $/t before axial balance |
|---|---|---|---:|
| Nominal, 30 m/s | 6 × 16 | 4 × 16 | 5.771 |
| Actual bore, one size per line, 30 m/s | 11 × 12 | 6 × 14 | 5.837 |
| Mixed, 30 m/s | 4 × 12 + 4 × 16 | 1 × 12 + 5 × 14 | 5.815 |
| Mixed, 25 m/s | 1 × 14 + 7 × 16 | 3 × 14 + 3 × 16 | 5.913 |
| Actual bore, 35 m/s | 9 × 12 | 5 × 14 | 5.744 |

The 30 m/s mixed case has **105 main valves** including seven product valves. Combining the catalog weights gives 139 t for the 98 inlet and exit assemblies alone. Their heat capacity is omitted. A cooler body also holds denser gas. The [independent check](BORES.md) reproduces the cost but finds insufficient inlet capacity for the assumed fixed-endpoint trajectory.

## What the isolation stubs consume

For all 98 large ports the mixed case has 8.85 m² total open area. The catalog gives 0.838–0.991 m face-to-face lengths. Only the portion connected to the bed behind a closed seat contributes to its mobile inventory. Its length, any nozzle and the internal cavities are unknown.

Hold the internal 0.020 L/kg fixed and add separate unpriced full-bore stubs of equal equivalent length. Iterate the bed mass and operating point at the new gas inventory, assuming the stubs stay hot. [At 30 m/s](results/stubs.csv), 0.10 m per port gives $5.828/t, 0.20 m gives $5.841 and 0.50 m gives $5.879. A 35 m/s sensitivity with 0.50 m reaches $5.800. These prices still assume the specified swing and instantaneous delivery. The [column test](COLUMN.md) challenges both.
