# Where can the trapped gas go?

[Decision](README.md) · [Pressure balance](PRESSURE.md) · [Timing model](transfer/README.md)

## Recover pressure between beds

In a favorable dry isothermal ladder with equal free volumes, let H and L be hot and initial CO₂ densities and n the number of contacts per direction. At each full equalization the donor and receiver leave with the same density. Constant transfer at successive contacts gives a residual increment of (H−L)/(n+1). The [plant model](model/plant.py) sends that increment back to adsorption, charges both capacity and heat, and counts two additional paths if n is positive. The initial heel, heat sequencing, transitions through the phase boundary and finite pressure differences are idealized. This construction provides a comparison against real-gas energy accounting.

For explicit dynamic routes the model also reserves gas flow time. Let d be the density increment. Sum the donor and receiver log ratios ln[H/(L+d)] and ln[(H−d)/L]. For a final blowdown add ln[(L+d)/L]. Multiply by free volume per module and divide by nominal volumetric capacity through an 8-inch branch at 30 m/s. This gives the minimum time in that flow convention, ignoring all valve and pipe resistance. The priced low-pressure outlets each operate once, while each pressure exchange leg is used n times. These schedules require simultaneous availability and cannot establish purity.

## Add energy and valve timing

The [dry adiabatic transfer calculation](transfer/README.md) gives a more demanding test of the 66 bar reference. The simplest no-reload branch needs about 238 pair connections per direction. A separate candidate recovers 2.11 MW from the hot product, permits selective reload across the twelve layers and approaches the phase step to within 0.5 K. It needs **92–93 contacts per direction** at a final pressure difference of 100 Pa. The new calculation prices the latter using the [simulated branch paths](transfer/branches.csv).

[Integrate flow through both valves](model/pressure_path.py) with the added sensible energy of the loaded stream. Scale the [64-point durations](results/adaptive.csv) by active mass per module. For mean count k, contact allowance t, dead time b, h shared headers and N beds of period T, grant each donor up to min(hT/N, kt) − kb flow seconds per cycle. Assume perfectly pooled usage and average work across layers. Each branch operates 2k/h times per cycle. Sweep headers and parallel valve bodies. The assumptions omit header volume, interlocks, packed losses and scheduling conflicts.

| [Priced route](results/network.csv) | Contact allowance | Replacement limit | $/t |
|---|---:|---:|---:|
| 24 modules, zero dead time | 0.5 s | 1 million | 10.825 |
| Same, 0.1 s unavailable | 0.5 s | 1 million | 11.548 |
| 24 modules, zero dead time | 0.5 s | 5 million | 8.564 |
| Same, valves last forever | 0.5 s | None | 7.988 |
| Best tested count, 8 modules | 3 s | 1 million | 8.350 |
| Discounted shell, 8 modules | 3 s | 1 million | 7.456 |

At 0.5 s and 24 modules the earlier placeholder gave $5.791/t. Removing the placeholder and correcting the media date gives $5.578. The new calculation adds $1.234 for shells, $0.604 for main paths and $3.409 for the transfer system. The winning shared branch in this test would see about 4.03 million open-close pairs per year. No site service record supports that assumption. The separate [237.55-contact cost](CONTACTS.md) uses different reaction bookkeeping. These prices are alternatives.

More importantly, the 92–93-contact construction requires effectively frozen loading through the transfers. The [kinetic check](transfer/validate.txt) gives about 0.107 mol/kg further uptake on one side and 0.060 release on the other, compared with 0.0162 mol/kg planned reload. The ideal path is not a verified cycle.

## Accept a lower-pressure fraction

[Discrete withdrawal](model/blowdown.py) sends the end-of-cycle gas to compressor inlets at lower pressures. At each integer pressure, dynamic programming minimizes weighted compression work subject to every outlet remaining below the donor pressure. Use the [same compression model](../humid/results/gas.csv), proportional equipment and variable cooling. Actual multi-inlet compressors, liquid handling, storage and synchronization could cost more.

At 66 bar and 145 °C, 2.125 L/kg and 2.42 mol/kg cannot charge the initial bed. With one ideal transfer only 9.13% could leave at 66 bar. Three lower inlets at 1, 6 and 17 bar add $3.46/t. At **0.25 L/kg** with no transfer, 78.62% leaves at 66 bar. Inlets at 1, 9 and 30 bar add $0.590/t. Continuously variable inlets give an energy-and-equipment increment of about $0.31–0.33/t. [Table](results/blowdown.csv) uses a tonne passing through the bed, while the plant multiplies by the gross flow ratio.

## Purge is a separate constraint

For the original void, a tail-rich charge with 97.77% inert gas requires at least 4.72 perfectly mixed voids of pure CO₂ for displacement if the entire 300 ppmv impurity reserve goes to inerts. The calculated outlet carries 0.312 mol CO₂/kg. Even assigning the whole remaining recovery allowance of 0.119 mol/kg to that outlet, at least 61.7% must return. [Four well-mixed cells in series](results/purge.csv) cut vented CO₂ to 0.101 mol/kg. No outlet here accounts for all leaks and purges. The smaller nine-bed proposal requires its own measured inert displacement balance.
