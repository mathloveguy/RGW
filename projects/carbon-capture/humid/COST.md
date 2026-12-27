# What the $4.75 energy bill left out

[Decision](README.md) · [Sources for wet operation](DATA.md) · [Calculation](model/cost.py) · [Operating costs](model/burden.py)

**At 9 bar the original optimistic case costs $7.82/t before cycling water or buying separate heaters and coolers.** The $5.84 target refers to an original kiln tonne captured at the [CM95-B6 plant gate](../CEMENT.md), in November 2022 USD, at 95% recovery, 99.95 mol% CO₂, ≤500 ppmv water, 30 °C and 15.27 MPa. Cost excludes transport and storage. No grant, credit, coproduct sale or avoided-emission claim is used.

## Keep the old performance fixed first

Keep the [hypothesized](../MATERIALS.md) 2.42 mol/kg, 40–140 °C, 90% sensible recovery, 71.5 kJ/mol, 1.5 kJ/kg/K, 1.34352 GJ/t of unpriced steam equivalent and $4.37/GJ additional heat. Impose an optimistic six-minute full cycle and replacement every two calendar years. The comparison in this table uses the same high exchanger coefficient in both columns to isolate package, layout and sorbent prices.

| Cost per original tonne captured | Low | Two oil legs, higher prices |
|---|---:|---:|
| Compression electricity | $2.906 | $2.906 |
| Paid dry heat | 1.844 | 1.844 |
| Compressor, installed and annualized | 0.845 | 2.506 |
| Dryer, installed and annualized | 0.328 | 0.492 |
| Glycol makeup and disposal | 0.620 | 0.620 |
| Fabricated recuperator purchase | 0.731 | 2.923 |
| Installation and other included accounts | 0.132 | 5.484 |
| Initial solid | 0.058 | 0.291 |
| Subsequent replacements | 0.358 | 1.788 |
| **Dry subtotal** | **$7.82** | **$18.85** |
| **With native water, no separate drain at 40 °C** | **$7.95–8.77** | **$18.98–19.80** |

Water costs use one desorption per net molecule at 47 kJ/mol, with no latent heat recovery. At the low prices, even deleting all dryer and glycol costs gives **$6.87/t dry**. Optimizing just sensible recovery gives 87.52% and $7.78/t with the dryer. A longer cycle increases inventory. These are scenarios and incomplete subtotals, not universal cost floors.

## Where the prices come from

* **Delivery.** [Trimeric, Table 2, pp. 6–10](https://www.osti.gov/servlets/purl/1635352#page=6) gives 4,946 kW for stages 3–8 from near 9.17 to 152.72 bar at 1 Mt per 8,760 h. This is 43.33 kWh/t, close to the [project estimate](../properties.py) of 43.19. If 1 Mt includes their 95% availability it would be 41.16. The model divides the pure CO₂ Gibbs difference at 30 °C by 0.69836. It assumes cooling and water removal **at maintained total pressure** with no pressure loss. The hot CO₂ partial pressure determines release. In a sealed vessel, cooling instead lowers the pressure.
* **Package.** Use 110% nameplate, $1,087/kW and 3× installed, or $550/kW and 2× in the low case. The $550 observation is for a much larger train. Trimeric Table 3 starts at $1,159/kW near 0.84 Mt/y. Add $1.5m dryer purchase without scaling up the 1 Mt/y package. Reprice by the [compressor PPI](https://fred.stlouisfed.org/data/PCU3339123339121), 347.150/254.800, and [machinery PPI](https://fred.stlouisfed.org/data/WPU11), 169.327/143.500, from August 2019. At 9 bar the low installed totals are $9.12m and $3.54m. Use $0.06728/kWh and a glycol proxy of $0.59 + $0.03/t from [NETL, Exhibit 5-57](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=90). High-pressure packages may not scale with power.
* **Fabrication.** [Veneman, chapter 6, Table 5 and D.8–12](https://ris.utwente.nl/ws/portalfiles/portal/6052413/thesis_R_Veneman.pdf#page=233) priced an oil-mediated solid amine exchanger including blower at $7m in 2012. It is a purchased-equipment estimate including fabrication, with no shop-labor breakdown. Use the [heat exchanger PPI](https://fred.stlouisfed.org/data/WPU10750103), 418.100/264.392, to get $271.59/m². Its 152 MW, 40,759 m² and 24 K give 155.38 W/m²/K and $1,748 per kW/K. The original design recovered 60%. Scaling by conductance to a different pressure, material and recovery is uncertain.
* **Installation.** The low case assigns all that performance to a single direct partition and adds 18% for installation. On 4,511 kW/K this means 29,034 m², $7.89m bought and $1.42m installed on top. The oil case divides the available temperature difference between two legs. Each needs twice the direct conductance, so aggregate conductance is four times the direct value. Apply 2.04 × 1.41 for installation, indirect costs and contingencies, extrapolating the source's plant factors. The second leg is inferred. The model does not charge a separate blower in these accounts.
* **Solid.** [Hughes et al., §3.5.3](https://escholarship.org/content/qt7349t41m/qt7349t41m_noSplash_c459b923821961b1df3eddbd57e5f112.pdf#page=31) use two years as an assumption. Their $6/kg is a zeolite comparison and $30/kg is a sensitivity. Both are tested as November 2022 price hypotheses. [Project manufacturing data, pp. 60–61, 79](https://escholarship.org/content/qt6s587612/qt6s587612.pdf#page=60) report about $8,800/kg at 1.5 L for Gen1, with considerable scale-up savings. Near-$30/kg estimates for a different generation do not establish a delivered Gen1 pellet price. No industrial offer or demonstrated replacement interval was found.

At 128.127 t/h, molar output K is 808.7 mol/s. A working swing q requires K/q kg/s of active solid. For a six-minute cycle that is 120.3 t in use at q = 2.42. The operating year is 8,760 × 0.85 hours, giving 954,035 t/y, 74,460 turns per year and 148,920 turns in two years. [NETL Exhibit 2-3](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=42) gives 8.84% for overnight equipment, a 30-year life and 6.56% real weighted cost of capital. For solid delivered at startup, multiply the present cost of purchases at years 0, 2, …, 28 by the 30-year capital recovery factor 0.077054 and divide by annual output. This counts each lot once. No salvage, bulk volume discount, disposal expense or downtime is credited or charged.

## Additional duties in the coupled calculation

Let C be the solid heat capacity flow, r the recuperated fraction, T the hot set point and A the mean temperature at the adsorption cutoff, in °C. For balanced counterflow, conductance is C r/(1−r). Set d = (1−r)(T−A). Heat capacity includes 0.075 kJ/K per mole of residual water as a sensitivity. The solid reaction duty B in kW covers fresh CO₂, net water and desorbing the returned void inventory again. External heat is B + C d. Heat that leaves in the hot product is not reused.

The model prices distinct ideal sections. The hot section needs B/(151.04−T) + C ln[1+d/(151.04−T)] kW/K with condensing steam. Trim cooling to 40 °C against a constant 30 °C sink needs C ln[(A+d−30)/10] plus the void reloading load divided by 10 K. The active adsorber's conductance follows its bed volume. Equivalent simultaneous inventory equals adsorption mass plus the other conductances divided by the assumed specific conductance of contacted material. For the direct partition both solid sides require inventory. This is a continuous equivalent with ideal heat matching. No kinetics guarantee the implied residence times.

The coupled grid uses 155.38 W/m²/K for all low-price duties. The two-leg stress uses 54 W/m²/K throughout at the same fabricated price per area. Varying area density provides the specified volumetric conductance. No geometry is qualified. [A different direct solids experiment](https://www.sciencedirect.com/science/article/abs/pii/S1750583620305661) reported only 8–10.5 W/m²/K. At 10.5, the original 4,511 kW/K needs about 430,000 m². [Makai, §6.4.4](https://tethys-engineering.pnnl.gov/sites/default/files/publications/Makai_Report_2021.pdf#page=72) estimated $524/m² for a thin-foil liquid exchanger including modules and end plates, projecting $285 with automation. Neither result supports extrapolating a cheap thin sheet to a pressurized bed.

## Operating cost test

A $1/t placeholder for everything else is inadequate if benchmark staffing carries over. [NETL Exhibits 5-53 to 5-58](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=87) give the following costs.

* $1,066,625/y for 2.3 operators per shift, plus 25% support, or **$1.398/t** at the kiln rate.
* Annual equipment burden equal to (11,089,624 taxes and insurance + 3,548,680 maintenance labor × 1.25 + 5,323,019 maintenance materials) / 671,212,000 overnight = **3.1061%**. Apply it only to modeled equipment. This transfers a ratio from the existing retrofit and does not define maintenance for the new process.
* An additional **$2.367/t** if all benchmark water, treatment, circulating pumps and tower fans transfer. Use zero, one quarter and one half to expose sensitivity. None is measured for this process.

Replace the placeholder with these costs, never add both. Remaining omissions include beds and pressure shells beyond the exchanger proxies, feed conditioning equipment, seals, valves, solids handling, cleanup, purge losses, pressure drop, dryer regeneration, cold utility below ambient, extra maintenance, installation at the actual site and availability losses. The unknown costs prevent a commercial estimate or a successful cost claim.

## What the wet cycle changes

For each of the 753 closed [steady cases](CYCLE.md#separate-steady-screening-calculation), minimize the partial cost over 0–99% sensible recovery and refine locally to 0.01 percentage point. These cases use the continuous inventory calculation above, separate from the prescribed 300 s ramp and hold. No release trajectory or site emissions pass is inferred.

| Returned hot gas, L/kg | Best header and temperature at low prices | CO₂ swing, mol/kg | Low subtotal | Best two-leg stress |
|---:|---|---:|---:|---:|
| 0 | 11 bar, 135 °C | 1.584 | $13.28 | $43.99 |
| 0.425 | 9 bar, 135 °C | 1.558 | $14.38 | $45.33 |
| 2.125 | 3 bar, 135 °C | 1.821 | $16.30 | $48.32 |

The [least expensive row](results/ranked.csv) assumes complete recovery of the hot gas inventory. Compression power costs $2.61, pressure equipment and glycol $1.71, heat $3.51, all thermal surfaces $3.37 and the solid $2.08, including **$1.79 for replacements**. It needs 602 tonnes of installed active solid and 2.146 GJ/t heat. At 9 bar and 140 °C the best low-price cases for the same three returned volumes cost $13.91, $14.81 and $19.82 respectively. The 11 bar case also fails the [direct emissions allowance](../CEMENT.md#heat-available-to-a-new-process) if excess gas heat is vented. Operating costs would increase these subtotals.
