# Use the same dry exhaust twice

[Decision](README.md) · [New temperature search](DESIGN.md) · [Stage design](STAGES.md) · [Water association](WATER.md) · [Costs](COST.md)

**The new arrangement saves about $1/t on paper. It still misses $5.84/t.** It replaces product glycol dehydration with a second water-selective membrane. Both water and leaked CO₂ enter the residual gas. Using the residual gas twice couples the two membrane areas, the required bed capture and the final purity.

    Raw kiln gas → cooler and drain → feed membrane → adsorption sections
                                               ┌─→ wet CO₂ → cooler and drain
                                               │           → product membrane → compressor
    Stack ← feed membrane sweep ← product membrane sweep ← lean gas

The pressure headers, section materials, near-dry residue, heat transfer and ten-year solid life below are design requirements. The [measured candidate](DATA.md) has not delivered this service.

## Keep 95% of original CO₂

[tandem.py](model/tandem.py) starts with one mole of wet kiln gas. After condensation and membrane crossover, deliver 0.292125 mol of dry CO₂. Gross bed capture must cover that plus product-side membrane and condensate losses. Deduct feed losses before calculating the bed capture fraction. Check the outlet, exhaust and both drains against the inlet. No other losses are allowed. The impurity calculation still requires perfect bed inert rejection.

For each sheet integrate area and CO₂ crossover against water transferred x. With the pressure differences taken from process side to sweep, dA/dx = 1/(permeance × ΔpW) and dCO₂/dx = ΔpC/(selectivity × ΔpW). Start at the dry end of the product membrane and wet end of the feed membrane. Iterate both sheet boundary flows and both liquid losses together. There is no mechanical work credit for a partial pressure difference. Doubling 4,096 intervals to 8,192 changes areas by less than 0.001% at the two reference points.

* Assume the high side starts saturated at 30 °C after draining. [NIST vapor composition](https://srdata.nist.gov/solubility/sol_detail.aspx?goBack=Y&sysID=62_34) at 31.04 °C gives 0.00183 g H₂O per standard litre at 25 atm, about 2,280 ppmv versus roughly 1,780 ideal. The source notes possible spray. Stress the ratio of saturation mole fraction to ideal at 1.0, 1.4 and 1.8. Approximate driving fugacity by pW divided by that factor. Charge dissolved carbon using the [NIST Henry coefficient](https://webbook.nist.gov/cgi/cbook.cgi?ID=C124389&Mask=10), 0.034 mol/kg/bar at 25 °C with 2,400 K temperature dependence, extrapolated linearly in pressure. A mixed equation of state is needed before design.
* [Azher et al., §2.2 and Figs. 6, 8 and 9](https://rest.mars-prod.its.unimelb.edu.au/server/api/core/bitstreams/07297c4f-10d1-55ca-bb6d-67b33d8e98ca/content#page=26) measured wet SPEEK in a low-temperature rig operating at 1–10 bar gauge. Approximate 30 °C readings at 41%, 62% and 81% relative humidity are 45,000, 73,000 and 170,000 Barrer H₂O with H₂O/CO₂ ratios 1,900, 2,100 and 3,900. Linearly interpolate against upstream water activity and clamp outside the data. Divide by hypothetical active thickness in µm to obtain GPU. Applying this to 28–32 bar, thin coatings and very dry gas is an extrapolation.
* [Sijbesma et al.](https://doi.org/10.1016/j.memsci.2008.01.024) report 1,500–2,500 GPU at 25 °C for a 5 µm coated fiber module. The calculation treats 5 µm without support losses as an optimistic limit. At [$50/m² feed-side](STAGES.md#keep-water-off-the-bed), $200/m² pressure-side and $10/m² films replaced every five years, both installed prices are assumptions. A [high-pressure natural gas study, §2.4.2](https://www.mdpi.com/2077-0375/10/12/413) uses $500/m² for its skid. [Shamu et al., Fig. 12](https://www.wetsus.nl/app/uploads/2019/12/Dehydration-of-supercritical-carbon.pdf#page=8) indicate about €1,520/m² for a different 130 bar service. No matched installed quote was found.

## Example before optimization

At 28 bar with five ideal sections, a 20 °C feed cooler, z = 0.036, 2,000 ppmv water in the sweep and a 200 ppmv product, the model requires **95.325% capture on conditioned feed**. Areas are 13,138 m² for feed and 352 m² for product. It uses 94.75% sensible recovery, 373 t of solid, 1,114 s per cycle and 19,333 kW/K. The [cost breakdown](results/sensitivity.csv) is in November 2022 USD per tonne of original CO₂ delivered.

| Service | $/t |
|---|---:|
| Compression electricity and installed compressor | 1.694 |
| Heat above host steam | 0.807 |
| Fabricated and installed thermal surfaces | 0.896 |
| Initial solid and subsequent lots | 0.181 + 0.147 |
| Initial membranes and film renewals | 0.067 + 0.023 |
| Operators and support | 1.398 |
| Maintenance, taxes and insurance | 0.473 |
| **Subtotal** | **5.685** |
| Gas handling electricity | 0.054 |
| Cooling water, treatment and power | 1.209 |
| Cooling equipment and upkeep | 1.323 |
| **With cooling system** | **8.271** |

A separate AI calculation reproduced the flows, 2.332 GJ/t heat rejection and cost. With the [reference exchanger unit cost](COST.md), the last total rises to $12.05. Two-year lots alone in place of ten-year lots give $9.23. Returning even 5% of the original gas space gives $10.27. The combined high-price stress is $41.80. None of these includes pressure vessels, switching hardware, purge recovery or any downtime penalty.

## Heat rejection and optimization

In the [NETL B6 model, Exhibits 5-53 to 5-57](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=87), 585 GJ/h is 4.566 GJ/t at the common kiln rate. Use [variable cooling cost](COST.md#operating-cost-test) of $2.367/t and transfer cooling-system account 9 to overnight cost as $14.799m × 671.212/480.070. Annualization and upkeep add $1.917 and $0.674/t at the reference duty. Assume linear scaling, without scale or spare-capacity penalties. The full transfer costs $1.086/GJ rejected. The shared case charges only variable cost.

[utilities.py](model/utilities.py) balances a boundary around the whole process. Count purchased and host heat, compressor and assumed fan work, feed cooling from 160 to 40 °C (0.307 GJ/t), the enthalpy decline of CO₂ from 40 °C gas to the 30 °C dense product (0.260 GJ/t) and condensate formation. Use [pure-fluid enthalpies](model/sensible.py), round inert gas to 60.52% nitrogen and 2.78% oxygen and neglect dilute mixing and solution heat. There is no second charge for adsorption heat. Assume 1 kPa total equivalent gas pressure loss at cooled feed flow and 70% blower efficiency. These values need a common pressure-drop and mass-transfer test.

The default has a sufficiently cold utility without refrigeration. Separately, charge cooling below 30 °C at one third of Carnot COP for evaporation 5 K below the target and condensation at 35 °C. The 20 °C feed case needs about 0.0915 GJ/t of cold duty before any heat integration. The extra electric load also increases heat rejection. No installed chiller cost is included.

| Feed cooler | Five sections, new cooling | Twelve sections, new cooling | Twelve, shared cooling |
|---:|---:|---:|---:|
| 20 °C | $8.27 | $7.97 | $6.65 |
| 25 °C | $8.32 | $8.02 | $6.72 |
| 30 °C | $8.37 | $8.07 | $6.78 |
| 40 °C | $8.50 | $8.19 | $6.92 |

[Search](model/optimize.py) and [group minima](results/tandem.csv). Search 9–70 bar in 1 bar steps, water ratios on a 0.002 grid, then refine within 2 bar and 0.003 at 0.0002 spacing. Re-optimize heat recovery including the utility penalty. The table uses rows selected for new cooling, then removes equipment cost for the shared column. At fixed 40/140 °C the best twelve-section case uses 32 bar and z = 0.0352. Its $5.394 subtotal leaves **$0.392/t after fan work** for all unpriced hardware and cooling. The maximum cooling budget is about $0.169/GJ before pressure vessels or purge. With supplementary refrigeration the best tested cooler temperature shifts to 30 °C. No pressure rating or source of cooling at 20 °C has been demonstrated.

## Two ways the equipment assumptions fail

**Gas film resistance.** [Shamu et al., Eq. 3 and Figs. 6–7](https://pure.tue.nl/ws/portalfiles/portal/144699979/1_s2.0_S2212982019301258_main.pdf#page=7) measured saturated CO₂ with PDMS. At 25 bar, 45 °C and Reynolds number about 1,050, the plotted non-membrane water resistance is roughly 5,100 s/m. That cell would be limited to about 222 GPU even at infinite membrane permeability. This resistance depends on geometry. It is a stress for SPEEK, not a measured limit on a different module.

[resistance.py](model/resistance.py) puts that resistance in series with intrinsic water transport, leaving CO₂ permeance unchanged. The effective water/CO₂ ratio falls too. At 28 bar and 5 µm, about **2,360 s/m** already exhausts the available CO₂ loss allowance, even granting perfect bed capture. At 5,100 s/m a 15 µm film requires 98.64% bed recovery and has no feasible heat budget in the selected stage design. A 50 µm film requires 19,619 m² of pressure-side membrane, costs $10.07/t including cooling and leaves an inert permeance allowance of just 0.37 GPU for a 1 bar gradient. This excludes all other impurity sources. See [108 stresses](results/resistance.csv). Nitrogen can cross against total pressure if its partial pressure is higher in the sweep. Oxygen, seals and entrained bed gas need their own measurements.

**Thermal conduction.** The $500/kW/K hypothesis at $320.47/m² requires U = 641 W/m²/K. Check a fixed slab with uniform heat generation and both faces at wall temperature. The mean excess temperature is q''' d²/(12 k) for thickness d and effective conductivity k. One face carries q''' d/2. Even giving both faces to a single counted partition, area must exceed both V/d and G d/(6 k), where G is required W/K and V is the volume between identical partitions. Optimizing d requires A ≥ √(VG/(6 k)). This favorable check ignores wall and contact resistance and allows all partitions to be active.

In the 28 bar example, 30,163 m² would require **k ≥ 4.13 W/m/K** if all 373 t sit between those partitions at 320 kg/m³. Putting only the 198 t of instantaneous thermal contact inventory there still requires 2.20 W/m/K. [Separate MOF-5 compact tests](https://public.websites.umich.edu/~djsiege/Energy_Storage_Lab/Publications_files/IJHE_thermal.pdf) give 0.10 W/m/K neat and 0.56 with 10 wt% expanded graphite at about 500 kg/m³. At 0.56 in our model, [geometry.py](model/geometry.py) gives 81,936 m² for full inventory or 59,732 m² for the smaller inventory. The latter raises the subtotal to $6.87 before cooling utilities. At full inventory the installed price would have to fall below $133/m² even before cooling. Neither conductivity has been measured for the proposed bed. A moving, convective or nonuniform design needs a separate test.

## Joint fabrication and replacement budget

Keep the twelve-section 32 bar, z = 0.0352 operating point fixed. Even assigning **zero cost to the exchanger and solid** leaves $6.49/t with a new cooling system. With spare cooling capacity and the variable cooling charge, the other items are $5.1687/t. That gives a testable procurement condition from [budget.py](model/budget.py).

    0.00232738 × installed USD/(kW/K) + B × delivered solid USD/kg + other USD/t ≤ 0.67130

The first coefficient includes the operating burden on 18,587 kW/K. For 363 t of media, B = 0.20934 for two-year purchases or 0.05312 for ten-year purchases, including first fill. Count pressure containment, seals, cleanup, any refrigeration, purge recovery and all remaining costs in the last term.

| Shared cooling, $6/kg solid | Maximum installed $/kW/K | Maximum installed $/m² at 0.56 W/m/K in fixed slabs |
|---|---:|---:|
| Two years, even with no other costs | No budget | No budget |
| Ten years, no other costs | 151.49 | 35.53 |
| Ten years, $0.25/t for remaining items | 44.07 | 10.34 |

The $0.25 is an illustrative allowance, with no evidence it suffices. At $100/kW/K with this allowance, the solid would have to cost no more than $3.55/kg for ten years. The [joint thresholds](results/budget.csv) show why improving only the sorbent is a poor first bet. These are necessary conditions at a fixed design. The [temperature search](DESIGN.md) improves these figures. The [continuous cost check](BOUND.md) relaxes the number of stages and temperatures.
