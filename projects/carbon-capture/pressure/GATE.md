# A price below $5.84 on paper

[Decision](README.md) · [Gas access](ACCESS.md) · [Media evidence](ENDURANCE.md) · [Reproduction](REPRODUCE.md)

**$5.815/t is a specification for rejecting designs.** The [axial test](COLUMN.md) rejects the assumed throughput. There is no corresponding material, fabrication bid, qualified valve assembly or continuous process. The apparent saving is $0.025/t. Changing only the vessel and heat exchanger prices to the original equipment estimates puts this same dense design at **$6.745/t**. The proposed 320 kg/m³ packing cannot operate this cycle.

## Fix service first

Retain the [cement boundary](../CEMENT.md), 34–145 °C, 66 bar **total** hot pressure, 2.42 mol CO₂/kg delivered and 0.0352 mol H₂O per mol CO₂. At the dryer, use [Spycher saturation and liquid solubility](SLOPE.md), an unpriced 20 °C cold supply, a shared 30 °C sink, ideal external water transport and two 5 µm films. The differentiated layers must collect 95.377% on the conditioned feed to net 95% after the modeled membrane and drain losses. Allow no extra losses. The hot mixture is 63.76 bar CO₂ partial pressure. Packaging still includes drying and final compression to 152.7 bar, 30 °C. The specification requires at least 99.95 mol% CO₂ and at most 500 ppmv water. Model 200 ppmv water and reserve the rest for inerts.

Choose an isolated bed with no pressure transfer and no low-pressure product. Let the gas left behind return to the solid on cooling. Assume one wet composition, negligible intraparticle gas outside the loading convention and a CO₂-rich initial heel. The imposed vapor state gives 2.0474 mol CO₂/L at release. Subtract 0.0378 mol/L at the cold end. A mobile volume V L/kg therefore requires about **2.0096 V** mol/kg extra desorption on every pass. No gas is created during cooling.

For each material the [finite transition model](SLOPE.md) centers a Hill step between the cold outlet and hot product fugacities. For drive factor b, exponent n and fractional retention r,

    equilibrium swing = 3 r tanh(−n ln(b)/2)
    required swing = 2.42 + 2.0096 V
    minimum duty = gross × (H_CO₂ + 0.0352 H_water) × required / (44.0095 × 2.42)

The duty in GJ/t excludes sensible heat. At gross = 1.00312 and b = 0.8 the weighted heats are 61.55 and 58.16 kJ/mol. Water is raised to each section's required value with a 47 kJ/mol minimum. Use the project direct-emissions limit of **1.5283 GJ/t** with gas heat, of which 1.3435 GJ/t is host heat. This implies **V < 0.06546 L/kg** even with perfect sensible recovery, falling to 0.04407 if dryer resistance reaches 500 s/m. A different heat source changes the limit. See [capacity and heat limits](results/caps.csv).

## What would have to be built

Make three aggressive changes. Reduce V to **0.020 L/kg**. Postulate twelve different sharp steps with b = 0.90, n = 30 and no hysteresis. Use the [lowest historical vessel transfer](VESSEL.md), still pricing a separate pressure enclosure. No new charge is assigned to raw gas heat recovery in this case because it is unused.

* The assumed equilibrium swing is 2.756. Of the 2.460 mol/kg cycled, 0.040 goes into hot free gas. The sequence must sustain uptake in 598 s and delivery in 380 s. Mean heats are 59.28 and 55.90 kJ/mol. A finite cooling water rise of 1.5 K and 20 ft head are assumed. Recovery of 94.07% of solid sensible heat gives 1.5123 GJ/t at a 1,329.36 s period.
* Seven parallel modules contain **446 t** of active solid. Assume 1,000 kg/m³ before adding gas space. The 455 m³ of active bed leave no volume for structural supports. Every plant-scale module contains the twelve serial layers. A fixed 85% operating factor and continuous processing assume coordination without extra storage.
* The [first screen](results/candidate.csv) gave $5.771/t with nominal ports. The [bore check](ACCESS.md) adds $0.0439 for the revised gas paths. Keep the original nominal size for the small product outlet. No new subsidy, utility credit, labor reduction or external heat is used to close the gap.

| Item | Basis or installed amount | $/t |
|---|---|---:|
| Compression package and power | 66 to 152.7 bar | 0.476 |
| Drying membranes | Housings and renewals | 0.111 |
| Operators and overhead | B6 basis | 1.398 |
| Heat rejection and fan | Spare plant capacity | 1.227 |
| Purchased heat | Ideal conversion | 0.737 |
| Installed exchangers | 33,096 kW/K × $150 = $4.964m | 0.622 |
| First charge and replacements | $6/kg, years 0, 10, 20 | 0.216 + 0.175 |
| Pressure vessels | $0.817m installed | 0.102 |
| Gas isolation and operation | $4.094m installed, mixed inlet and exit bores | 0.519 |
| Cooling water and steam switching | $1.008m installed | 0.126 |
| Additional pumping | Above existing allowance | 0.105 |
| **Unrounded subtotal** | Original kiln CO₂ captured | **5.81463** |

The $150 per installed kW/K is a **procurement target**, including fabrication, setting and connections. It is half the previous stretch price. At the modeled minimum conduction area, $4.964m permits $74/m². If every thin laminate is a heat-transfer partition, the area and price limits [change drastically](ACCESS.md). Sorbent price is per installed kg active. No supplier has guaranteed that price, shaping, disposal or replacement work. Other exposures include purge, flow maldistribution, controls, auxiliary manifolds, insulation, pressure loss at the product valve, thermal cycling of hardware, plant outages and corrosion. At the 30 m/s screen all remaining capital must fit in **$203,000** if no additional running cost exists.

## How little can change

[One change at a time](results/mixed_edges.csv), with seven modules and other conditions retained, gives local thresholds. They cannot all be spent together.

| Variable | Proposed | Near $5.84/t |
|---|---:|---:|
| Mobile gas volume, L/kg | 0.020 | 0.02375 |
| Equilibrium swing retained | 100% | 96.98% |
| Installed thermal package, $ per kW/K | 150 | 156 |
| Active charge, $/kg | 6 | 6.39 |
| Capital fraction of reference shell cost | 24.85% | 31.0% |
| Extra occupied time, s per cycle | 0 | 25 |
| Pump head, ft | 20 | 21.6 |
| Effective water resistance, s/m | 0 | 81 |
| Hill exponent at b = 0.90 | 30 | 27.1 |

With [module count reconsidered](results/mixed_cost.csv), 5% terminal equilibrium loss gives $5.867, replacing only the shells every 210,000 cycles gives $5.866, mechanical refrigeration gives $6.181 and 500 s/m dryer resistance gives $6.016. Restoring only shell price gives $6.124 and restoring only the $300 thermal price gives $6.436. A joint stress with those prices, new cooling and chilling, 85 ft head, 10% additional thermal mass, 5% loss, 30 s dwell and 500 s/m gives $9.972. These are sensitivities for a hypothetical device, with no statistical confidence interval.

The [single-bore rows](results/qualified.csv) test alternatives with different heat recovery and material assumptions. They are earlier screens. The candidate above avoids collecting any gas below 66 bar and bills pressure and thermal equipment separately. Some other rows take credit for exceptionally cheap valve bodies, a common thermal and pressure surface or additional kiln heat. Their price cannot establish an operating design.
