# What would have to cost less?

[Decision](README.md) · [Thermal design](STAGES.md) · [Membranes](TANDEM.md) · [Lower estimates](BOUND.md)

**Procuring a system for $5.84/t is unsupported.** At the best point of the extended temperature search, even an exchanger supplied for free would leave **$5.89/t** if the project builds the cooling system and buys the assumed ten-year solid. Only the shared-cooling case warrants a further price test under these assumptions.

## Joint temperature and pressure search

Keep the two [water-selective membranes](TANDEM.md), 20 °C feed precooling, 2,000 ppmv in the sweep and 200 ppmv water in the product. Vary the common adsorption temperature from 32 to 50 °C and the hot temperature from 125 to 150 °C in 1 K steps. At each of seven net water ratios between 0.028 and 0.050, recompute the best cuts for five or twelve sections, examine 15–70 bar in 1 bar steps and optimize sensible recovery. Recompute contact times, steam and cooling approaches, [pure CO₂ fugacity](results/states.csv), effective lift, gas losses and inventory. Hold the exhaust at 40 °C in the plant heat balance, allowing ideal internal heat transfer to reach that state. This is a discrete design search with local refinement in heat recovery.

| [Selected points](results/temperatures.csv) | Five solids | Twelve solids |
|---|---:|---:|
| Operating temperatures | 35 / 144 °C | 35 / 144 °C |
| Header pressure | 48 bar | 55 bar |
| H₂O per CO₂, mol/mol | 0.0352 | 0.0352 |
| Bed capture before losses | 95.296% | 95.295% |
| Mean isostere | 61.63 kJ/mol | 61.41 kJ/mol |
| Sensible heat recovery | 94.34% | 94.02% |
| Before gas handling and utility cooling | $5.22/t | $4.98/t |
| With spare cooling capacity | $6.47/t | $6.22/t |
| With new cooling system | $7.77/t | $7.52/t |

The twelve-section design needs 26,130 kW/K of thermal conductance, 368 t of active material and a 1,099 s cycle. It needs roughly **244,000 cycles** from a $6/kg lot to last ten years. At $500 per installed kW/K the modeled equipment costs $13.06m, or $1.211/t plus maintenance and ownership costs. The initial solid costs $0.178/t and later lots $0.145/t. A separate AI reconstruction matched $7.5221 and $6.2232. Pressure vessels, controls, switching, bed purge recovery, incremental refrigeration and proving the 20 °C supply remain open costs.

## Test a pair of quotes

Keep that 55 bar operating point and **existing spare cooling**. Each installed dollar per kW/K adds $0.00327190/t including equipment upkeep. Other costs excluding thermal equipment, media and open items are $4.26436/t. Current prices cannot fit the remaining $1.57564/t. Apply this inequality to matched bids.

    0.00327190 × thermal price + B × media price + open items ≤ 1.57564

| Calendar life | B for media in $/kg | Maximum installed $/kW/K with $6/kg media | Maximum if open items cost $0.25/t |
|---|---:|---:|---:|
| 2 years | 0.21206 | 92.70 | 16.29 |
| 5 years | 0.09298 | 311.07 | 234.66 |
| 10 years | 0.05381 | 382.89 | 306.48 |

For example, ten-year media, **$300/kW/K installed** and at most **$0.25/t** of open items would sum to $5.819/t. This is a spending allocation with only $0.021/t left. No supplier price, physical assembly or measured cycle supports that combination. It allows $7.84m for all thermal equipment, about $6.64m purchase before 18% installation. At [0.56 W/m/K in uniform fixed slabs](TANDEM.md#two-ways-the-equipment-assumptions-fail) even the generous area estimate of 94,572 m² implies an installed limit near $83/m². The original reference is $320/m².

## Challenge the assumptions that enable 55 bar

At 144 °C, pure CO₂ occupying 2.125 L/kg at 55 bar amounts to **3.68 mol/kg**. The assumed difference between the maximum 3.0 and delivered 2.42 mol/kg is only 0.58. At least 84.2% of that gas inventory must avoid reloading onto the solid even before allowing for incomplete kinetics. The cost minimum assumes **none** has to reload. The [pressure and transfer stress](results/trade.csv) holds z fixed at 0.0352 and re-optimizes pressure and temperature.

| Fraction of that pressure-dependent gas inventory returned | Selected pressure | Shared cooling | New cooling |
|---|---:|---:|---:|
| 0 | 55 bar | $6.22 | $7.52 |
| 1% | 50 bar | $6.37 | $7.67 |
| 5% | 35 bar | $6.78 | $8.09 |
| 10% | 25 bar | $7.13 | $8.43 |
| 20% | 17 bar | $7.58 | $8.86 |
| 100% | No eligible point | — | — |

Returning 5% and imposing a 50 µm product film with 5,100 s/m external resistance raises the shared case to $7.25/t. The corresponding thermal price ceiling is just $77/kW/K before unpriced items. Measure useful delivery, recycle, inert ingress, power and heat **in the same cycle** before developing a thermal surface around a 55 bar target.

## Can a cheaper exchanger change the operating point?

**Follow-up.** The [pressure and timing study](../pressure/README.md) replaces the $0.25/t placeholder below. The 66 bar design falls short on hot gas inventory and exceeds the price limit with the original pressure equipment. These rows retain the earlier assumptions for comparison.

Repeat the search at **$300 per installed kW/K**, now minimizing shared-cooling cost directly. Keep twelve sections, z = 0.0352, the optimistic membrane, 20 °C precooling without active refrigeration and the same media. Re-optimize pressure, both bed temperatures and sensible recovery for each gas return fraction. Keep $0.25/t for all remaining items. These [screening budgets](results/margin.csv) come from [margin.py](model/margin.py).

| Hot void inventory reloaded | Header | Budget including $0.25/t | Room against $5.84/t |
|---|---:|---:|---:|
| 0 | 66 bar | $5.787 | $0.053 |
| 0.2% | 64 bar | $5.820 | $0.020 |
| 0.3% | 63 bar | $5.837 | $0.003 |
| 0.4% | 63 bar | $5.853 | −$0.013 |
| 1% | 58 bar | $5.945 | −$0.105 |

**The margin depends on two unverified services.** The best row requires 34 and 145 °C beds, 94.77% sensible recovery and a way to handle 4.48 mol/kg of hot gas in addition to the 2.42 mol/kg swing. The return fraction refers to hot void gas that must bind again, not a permitted vent fraction. Recover it without losing CO₂ or contaminating the product. Measured imperfect recovery could rule out this case before a fabrication study.

The other service is a cold supply. Removing 0.0915 GJ/t below 30 °C with refrigeration at one third of Carnot performance adds $0.366/t in electricity and variable heat rejection alone. Even spending the whole $0.25/t allowance on this service leaves **$5.903/t** before any other missing item. Keeping the allowance for the other items instead gives **$6.153/t**. No chiller capital is included.

The 66 bar budget allows $9.39m installed on 31,292 kW/K, or **$7.96m for fabrication and purchase** at an 18% installation allowance. With annual upkeep this costs $1.175/t. At 0.56 W/m/K the [fixed-slab check](TANDEM.md#two-ways-the-equipment-assumptions-fail) requires at least 106,147 m², limiting installed cost to $88.44/m². The 387 t solid inventory costs $0.188/t initially and $0.152/t in renewals at $6/kg and about 232,000 cycles per lot. These are procurement limits. No measured 66 bar solid cycle, compatible thermal surface, demonstrated membrane separation at this pressure or itemized pressure vessel bid supports this budget.

### How long must the solid last?

At the fixed 66 bar point, remove the $0.152/t renewal charge and add $0.18761/t discounted at 6.56% for every replacement before year 30. At $6/kg the total including the $0.25/t allowance is **$6.786 for two years, $6.034 for five, $5.857 for eight and $5.835 for nine**. Nine years is the first passing whole-year interval, about 209,000 cycles. At five years, the delivered price must fall to $4.01/kg. These thresholds omit changeout downtime and disposal.

[Recalculation](model/audit.py) with 8,192 membrane intervals instead of 512 changes areas by less than 0.0003% and closes the CO₂ balance. This checks the numerical integration only. At the same pressures and temperatures, adding product-side resistance of 100, 500 or 2,000 s/m and retuning sensible recovery gives $5.806, $5.893 or $6.786/t respectively. At 5,100 s/m the model loses the driving force. A wet permeance measurement under compression would test this assumption.
