# Can several solids cut the heat requirement?

[Decision](README.md) · [Wet evidence](DATA.md) · [Cost basis](COST.md) · [Drying both streams](TANDEM.md)

**Reserve the strongest binding for the last, dilute fraction.** The calculation identifies properties that different materials in series would need. No such combination has been demonstrated. The 25–32 bar designs assume a large increase over the [modeled delivery pressure and swing](CYCLE.md).

## Select the cuts

For a sharp reversible step, put the cold transition at 80% of the CO₂ partial pressure at the section outlet and the hot transition at 125% of the chosen product fugacity. The required isostere magnitude for that section is

    H = R ln[fhot / (0.8² pcold,out)] / (1/Tcold − 1/Thot).

Use 40 and 140 °C. Use the [pure CO₂ fugacity](results/gas.csv) at the total pressure to size for a dry header, a proxy for the mixed-gas chemical potential. Assume the average reaction heat equals H. This omits hysteresis and water-induced step shifts. [staged.py](model/staged.py) minimizes weighted heat over successive cuts in whole percentage points. For endpoint j, minimize the previous cost to i plus (j−i) times the cost at j. Update gas and water fractions at each cut.

At 25 bar and 0.03 mol water removed per mol captured on the original feed, the best four sections end at **39, 66, 84 and 95%** of inlet CO₂. They need 55.58, 60.76, 68.07 and 80.05 kJ/mol respectively. A separate AI enumeration of all 134,044 four-section splits matched the minimum. A candidate for the rich section still needs a [desorption measurement](DATA.md#an-alternative-for-the-concentrated-first-section).

| 25 bar, no inlet dryer | One section | Two | Four | Twelve |
|---|---:|---:|---:|---:|
| Mean isostere, kJ/mol | 80.05 | 66.64 | 62.25 | 59.94 |
| Optimized low-price subtotal with thermal surfaces, $/t | 9.46 | 7.73 | 7.16 | 6.87 |

Assume 2.42 mol/kg delivered in 360 s, two-year $6/kg lots, no gas returned and 1.5 kJ/kg/K. The table includes the compressor, dryer, glycol and three thermal duties. Balancing only the recuperator against heat gives $5.14/t for four sections. The optimized $7.16/t includes the reaction heater and cooler. Both omit operating overhead and the cost of achieving the low water swing.

## Heat transfer and usable life

The four-section case can afford at most **$458 per installed kW/K** at 94.2% sensible recovery if $1/t covers everything else. This means $71/m² at 155 W/m²/K or 699 W/m²/K at the reference installed $320/m². The [reference](COST.md) gives $2,062/kW/K. These thresholds assume 18,394 kW/K of installed service. The $1 allowance is already smaller than benchmark staffing alone.

Apply the [kinetic proxy](CYCLE.md#model-details) to periodic isothermal contact. With time constants τA, τD and hold times a, d, the fraction η of ideal swing satisfies

    1/η = 1 + 1/(exp(a/τA)−1) + 1/(exp(d/τD)−1).

For 2.42 out of an assumed 3 mol/kg the fastest pair takes 429 + 299 seconds. Allow reaction heating and cooling to overlap these holds at 143.1 W/kg/K, sixteen times the base conductance per kg. Add residence for sensible exchange. Even with the $1 placeholder **no positive exchanger budget remains** at two-year life in this four-section case. Ten years raises the limit to $525/kW/K. The model tests $500/kW/K with ten-year life as a research target. [Published adsorption exchanger thermal masses](https://www.mdpi.com/1996-1073/13/5/1150) motivate a stress at 2.46 kJ/kg/K for different adsorbents.

## Keep water off the bed

If all remaining inlet water cycles, 0.03 mol/mol needs condensation to about **5.81 °C**. Instead cool to 20 °C, pass the feed across a water-selective membrane and use dry CO₂-depleted gas as the countercurrent sweep at equal total pressure. For feed water fraction p at the wet end, flow continuity requires p < z/(1+z), giving a precooling limit of **23.59 °C** at z = 0.03. Hotter gas would drive water the wrong way. Reheat to 40 °C. Assume an available sink and perfect gas heat integration.

[drying.py](model/drying.py) integrates both permeating species. Use 10,000 GPU and a water/CO₂ permeance ratio of 3,000 as hypotheses. [One membrane study](https://www.sciencedirect.com/science/article/pii/S0376738824009840) reports high water/nitrogen selectivity. That result does not establish CO₂ rejection. At 20 °C the model needs 21,893 m². It loses 0.0854% of original CO₂, requiring 95.081% capture on the remaining feed. The [$50/m² installed proxy](https://www.sciencedirect.com/science/article/pii/S2772656823000866) and $10/m² film every five years are assumptions. [Five-year life precedent](https://www.mdpi.com/2227-7080/4/2/14) is from a different membrane service.

At 25 bar with five sections the [conditional design](results/burden.csv) uses 93.3% sensible recovery and 1,030 s cycles. Ten years requires about **260,000 cycles**. The subtotal of $4.75/t includes the first membrane, compression, product drying, thermal surfaces and all solid purchases. Film renewals add $0.04, labor $1.40 and maintenance, taxes and insurance $0.58. Total **$6.77/t** before the cooling utility and pressure vessels.

## Re-optimize after charging operations

[search.py](model/search.py) varies pressure from 9 to 70 bar, 1, 2, 4, 5, 6, 8 or 12 sections, water ratio in 0.002 steps and sensible recovery in 0.001 steps with steam and duty boundaries included. It tries no membrane and locally refines the five-section result. For vented gas heat, the [direct-emissions allowance](../CEMENT.md#heat-available-to-a-new-process) caps total heat at 1.5283 GJ/t including host steam. Supply temperature and zero conversion loss remain optimistic.

| Precooling | Best five-section subtotal | Best twelve-section subtotal |
|---:|---:|---:|
| 20 °C | $6.67 | $6.40 |
| 25 °C | $6.78 | $6.51 |
| 30 °C | $6.92 | $6.64 |
| 40 °C | $7.13 | $6.85 |

[Winning rows](results/search.csv) exclude cooling utilities and any extra cost per section. Removing the emissions limit while assuming clean heat at the same price gives $6.04/t for twelve sections at 69 bar. This extrapolates the compressor model to near saturation. The [next design](TANDEM.md) replaces the product glycol system and calculates the heat sink.
