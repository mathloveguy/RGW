# Design checks for transferring the cost estimate

These checks test how to use the [cost reconstruction](README.md). They are conditional on the chosen equipment, financing and product boundary. Experimental validation remains open.

## What the units mean

[Revision 1, §§4.1–4.3](https://www.osti.gov/servlets/purl/2520078#page=35) and [equipment list B-15](https://www.osti.gov/servlets/purl/2520078#page=124) pair each fan with two welded, stiffened carbon-steel vessels. The model has 185 operating fans and one spare, 370 vessels without reserve vessels, two large isolation dampers per vessel and one off-gas isolation valve per vessel. The plant has ten 760 m³ gas buffers, one product compressor, one aftercooler, one triethylene glycol dryer, one vacuum compressor and one electric boiler. These costs include different spares by account. [Appendix B](https://www.osti.gov/servlets/purl/2520078#page=125) also lists a cooling tower, two operating circulating pumps and a spare, backup electrical equipment, transformers, switchgear and a distributed control system.

Selected entries from [rev_units.csv](rev_units.csv) give 2025 installed TPC averages for 1-EB. They already include capital contingencies, before owner costs. Use either an equipment count or its capacity normalization.

| Account | Basis | 2025 US dollars per unit |
|---|---|---:|
| 15.1 vessel | One 12 ft vessel, inclusive of assumed construction | 56,587 |
| 15.1 vessel | Per m² total frontal area at 0.290 m depth | 5,386 |
| 15.4 ducts and dampers | Per vessel served | 289,478 |
| 15.5 fans | Per operating fan with spare allocated | 366,012 |
| 15.4 and 15.5 | Per m³/s incoming air at reported density | 21,582 |
| 15.7 and 15.9 steam | Per kWe of boiler demand | 423 |
| 15.12 vacuum | Per kWe of vacuum demand at this specific duty | 43,034 |
| 15.10 buffer | Per m³ of installed storage | 2,752 |
| 15.2 and 15.3 product compression | Per kWe with aftercooler | 4,289 |
| 15.11 dryer | Per t/y of delivered CO₂ | 38 |
| 9 cooling | Per kW of operating heat rejection | 344 |
| 11 electrical | Per kWe of operating load | 346 |
| 12 and 15.8 instrumentation | Per t/y of delivered CO₂ | 213 |

These prices have a narrow application. [Exhibit 3-7 and §3.5.2](https://www.osti.gov/servlets/purl/2520078#page=32) scale like-for-like units, then multiply by count when adding modules. For example the vessel exponent is 0.60 over 100–120 ft³ in that study. Power exponents for product and vacuum compressors are 0.41 and 0.61, over 1,500–1,900 kW and 400–600 hp respectively. Fan power and air duct flow have exponent 0.80. The ranges describe scenarios in the NETL study. The authors make no claim that they are limits of validity. Even its 17.56 MW fan load falls slightly below the listed 18–20 MW band. The listed boiler correlation refers to 0-EB and an older feedwater range. A shallow cassette, different fan pressure, wet vacuum service, lower delivery pressure or very different scale requires a fresh design and quote. The model itself [leaves hardware and layout as open questions](https://www.osti.gov/servlets/purl/2520078#page=81).

## Throughput and material

With a packed mass `B` kg, dynamic loading `q` mol/kg of the **whole packed body**, cycle `τ` hours and uptime `u`, the ideal loading-limited annual product before losses is

~~~text
t/y = B × q × 0.0440095 × (8,760 u / τ) / 1,000 .
~~~

[Inventory reconciliation](inventory.csv) uses packed density once. Treating 24 lb/ft³ as a bulk density is consistent with the source's volumetric and mass prices to rounding. Multiplying by a second solid fraction would change the result materially.

- For the [older 0B monolith](https://www.netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSorbentSystem_070822.pdf#page=46), applying its printed 3.3 h cycle and 1.2 mol/kg to [0B-EB's purchased 62,203 ft³](https://www.netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSorbentSystem_070822.pdf#page=85) at 85% uptime returns 80,691 t/y. Reaching 100,000 t/y that way requires 1.487 mol/kg or 24% more inventory. This is a cross-case inconsistency under the stated interpretation. The accounting replay preserves the reported denominator. Do not infer the number of electric vessels from the natural gas case.
- In [Revision 1 Exhibit 2-2](https://www.osti.gov/servlets/purl/2520078#page=26) the cylindrical geometry implies 39,753.7 ft³, essentially the 39,754 ft³ costed in the appendix. At 0.8 mol/kg and 1.11 h the corresponding ideal throughput is 102,209 t/y. This leaves little margin for undelivered capacity, longer purge and thermal transients. Using 24 lb/ft³ exactly gives $9.186/kg at $100/ft³. NETL uses approximately $9.3/kg in the discussion. Dollar accounts follow purchased volume.

In [media.csv](media.csv), let `F` be initial fill cost, `D` disposal per full inventory, `f = 1.093 × 0.0707`, and `L` the lifetime in equivalent continuous operating years. With two months of fresh reserve and one month of full-output startup material and disposal, the annual charge is

~~~text
f F + [u (F + D) + f (F/6 + (F + D)/12)] / L .
~~~

Pricing all 432.8 t at $9.708/kg makes the first term alone $3.25 per tonne of annual product. With all other equipment and services free the maximum delivered price is $1.145/kg at one online year and $4.54/kg at five online years. The latter represents about 39,459 cycles at 1.11 h/cycle. Fractional annual replacement approximates steady operation across many modules. For very long lifetimes a dated replacement schedule and residual value are needed. Zero replacements is explicitly separate.

## Capital, staffing and electricity ceilings

The [cash-flow method](methods.md#from-installed-plant-to-annual-cost) implies an annual burden per dollar of installed TPC `P`. This is the contribution of `P` alone with all independent inputs set to zero.

~~~text
k = f × (1 + 0.02 + 0.005 + 0.15 + 0.027
         + 0.5 × 0.0076 × 1.25 + 0.0114 / (12 u))
    + 0.0076 × 1.25 + 0.02 + 0.0114
  = 0.134238 / y .
~~~

Thus each $1M of TPC costs $1.342/t at 100 kt/y. The whole $500,000 annual budget supports $3.72M TPC, 1.07% of the 1-EB installed value. At the same total 3,888 m² of front faces, spending everything on shells allows only $958/m². Spending everything on a continuously staffed post with start-up, burden and overhead pays 0.768 of one 24/7 position. A pilot will generally need a different staffing and idle-cost model.

The [limit calculations](thresholds.csv) give 58.75 kWh/t at $85.10/MWh from the energy bill alone. Including just startup electricity reduces this to 58.31 kWh/t. A 1,545 kW product compressor at this throughput consumes 115.04 kWh/t. It would exhaust the budget at $43.46/MWh without paying for the machine. Retaining its delivery boundary while changing the sorbent leaves this constraint in place.

## Flow resistance

From [Exhibit A-4](https://www.osti.gov/servlets/purl/2520078#page=94), 34,993,760 kg/h at the rounded inlet density of 1.2 kg/m³ is approximately 8,100 m³/s or 2.171 million m³ per product tonne. At 895 Pa and 17.56 MW this implies a lumped wire-to-air ratio of 0.413. Off-cycle throttling, flow and pressure conventions are included in that ratio. Use vendor performance maps for an actual fan. At unchanged throughput, assigning **all** $5/t to the fan bill allows 40.2 Pa at the implied efficiency and 97.4 Pa with perfect conversion. Duct and damper loss alone in the study is 895 − 295.5 = 599.5 Pa.

There is also a potential decimal discrepancy. [Exhibit 2-2](https://www.osti.gov/servlets/purl/2520078#page=26) prints a 0.048 ft cell diameter and Reynolds number 249. [Section 4.5](https://www.osti.gov/servlets/purl/2520078#page=37) describes a Hagen–Poiseuille calculation. For a straight circular passage of length 0.95 ft, superficial velocity 8.14 ft/s, open fraction 0.65, velocity in the passage `v = 3.817 m/s`, and [15 °C standard-air viscosity](https://ntrs.nasa.gov/api/citations/19630003300/downloads/19630003300.pdf#page=26) of 1.7894 × 10⁻⁵ Pa s, use `ΔP = 32 μ v L / d²`.

- At 0.048 ft, the passage Reynolds number is about 3,745 and even the superficial-velocity value is 2,434. The nominal laminar extrapolation gives 2.96 Pa and falls outside the reliable laminar regime.
- At **0.0048 ft**, the value in the [earlier study's Exhibit 5-6](https://www.netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSorbentSystem_070822.pdf#page=46), the predicted bed drop is 295.67 Pa. The passage Reynolds number is about 375 and the superficial one is 243. This diameter is consistent with the reported pressure loss. The cost calculation keeps the published duty.
- At otherwise unchanged velocity and porosity with free headers, a 40.2 Pa allowance implies diameter at least 3.97 mm. Wall area per volume for ideal round channels, `4 ε/d`, would fall to 37% of that at the pressure-matched 1.46 mm. Keeping loading, mass transfer and working time unchanged requires new evidence. [hydraulics.csv](hydraulics.csv) shows both readings.

## Wet vacuum and product purity

[Exhibit A-4 stream 4](https://www.osti.gov/servlets/purl/2520078#page=94) carries 2,726 kmol/h, 11.2 mol% CO₂, at 91 °C and approximately 40 kPa. The supplied regeneration steam is 88 °C and 0.59 bar. These pressures correspond to different locations. The [equipment schedule](https://www.osti.gov/servlets/purl/2520078#page=127) rates the vacuum compressor at 127.4 m³/min **at 100 kPa**, while the power table gives 385 kW. Do not use this discharge flow as a suction capacity.

[Vacuum calculations](vacuum.csv) illustrate the importance of condensers. Isothermal ideal compression of a fixed all-vapor flow requires `n R T ln(100/40)`. With the whole hot stream that would be 2.10 MW. Cooling the suction gas to 29 °C first and allowing water to condense at 40 kPa, with [NIST water vapor pressure](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Type=ANTOINE&Units=SI), reduces the gas to 339 kmol/h and the corresponding fixed-vapor calculation to 217 kW. Roughly 43 t/h of water must be removed in this example. These are illustrative paths. The study [includes intercoolers and knockouts](https://www.osti.gov/servlets/purl/2520078#page=36). Verifying 385 kW for a new arrangement requires actual stage temperatures, interstage liquid balances, cooling and heat rejection, noncondensables and machine efficiencies. [B-14](https://www.osti.gov/servlets/purl/2520078#page=123) records −17 GJ/h unaccounted in the overall energy balance. The published system duty is suitable for costing checks and cannot validate a detailed heat balance.

The source assumes no oxygen in the regeneration gas. A simple [void inventory](void_air.csv) shows why the dead-air step matters. Filling only the stated 65% bed void with ambient air at 15 °C and 101.325 kPa gives about 30.62 kmol of dry non-CO₂ gas per full-array cycle. Desorption supplies about 338.82 kmol of CO₂. If all initial inert gas follows the product, dry purity is about 91.7%. Achieving 99% dry CO₂ requires rejecting at least 88.8% of that initial inert inventory under these assumptions. The 99.95% dry comparison requires 99.45% rejection. The tabulated final product is about 99.95% CO₂ **including** water, so matching that stream is more stringent. Measure gas holdup, staged evacuation, leakage, off-spec cuts, product recovery and recycle under a complete cycle. These estimates assume the feed mole fractions at switching, no extra plenum volume and no CO₂ loss in purge.

[Water balance B-13](https://www.osti.gov/servlets/purl/2520078#page=122) draws about 478 US gallons/min. The [site split in Exhibit 3-1](https://www.osti.gov/servlets/purl/2520078#page=28) assigns half to municipal supply. The implied purchased flow is 344,160 gallons/day, consistent with the cost ledger. Groundwater pumping appears separately in auxiliary electricity.

## Another contactor design

[Young et al., One Earth (2023)](https://doi.org/10.1016/j.oneear.2023.06.004) provide an independent US-priced first-of-a-kind estimate for a 960 t/y thin-plate plant. [Supplement Table S1](https://ars.els-cdn.com/content/image/1-s2.0-S2590332223003007-mmc1.pdf#page=2) gives 2019 direct and installed costs. [Tables S12–S13](https://ars.els-cdn.com/content/image/1-s2.0-S2590332223003007-mmc1.pdf#page=9) and [Figure S8](https://ars.els-cdn.com/content/image/1-s2.0-S2590332223003007-mmc1.pdf#page=21) describe 36 contactors with 30 plates apiece and nominal air flow 2.56 m³/s per contactor. This study modeled a different design and scale.

At 1.24 m equivalent plate diameter, 20 mm depth, 40% void and 880 kg/m³ pellet density, the inventory is 13,773 kg. At $7.641/kg this reproduces the $105,000 first charge to 0.3%. [Table S1 footnote e](https://ars.els-cdn.com/content/image/1-s2.0-S2590332223003007-mmc1.pdf#page=3) explains that this media price is extrapolated from a laboratory price. We use the equivalent plate area only for the inventory calculation and an internal-area normalization. It is different from the outdoor frontal area in the NETL calculation.

[Installed components](module.csv) and [normalizations](module_dimensions.csv) use 2019 annual mean to 2025 index ratios. The installed total excluding first charge and heat source is about $6.74M **before** additional EPC, contingencies and owner costs. Installed switching valves alone average $42,934 per contactor served. Blowers average $24,101 per fan. Installed vacuum equipment averages $267 per annual tonne. [Table S5](https://ars.els-cdn.com/content/image/1-s2.0-S2590332223003007-mmc1.pdf#page=4) applies annual maintenance of 1.5% of TPC. Even applying it only to this narrower installed subtotal gives $105/t at the 960 t/y stated scale.

The published second vacuum unit has $65,000 installed and $748,000 in the EPC column, a factor of 11.51 despite [Table S2](https://ars.els-cdn.com/content/image/1-s2.0-S2590332223003007-mmc1.pdf#page=4) stating a 15% EPC allowance. The product compressor also departs from 1.15. We preserve the published figures for audit and use the **installed** column. The source's alternative heat pump is given only as an EPC price. It stays separate. No Young component is added on top of a matching NETL item.
