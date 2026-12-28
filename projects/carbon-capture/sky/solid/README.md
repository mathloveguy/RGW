# Can a fast solid capture most of the CO₂ in outdoor air?

**The COF-1000 outdoor result is promising for speed. It does not establish concentrated delivery.** Applying the campaign's uptake to a 420 ppm stream at the reported flow gives **20.5% single-pass removal**. A design worth testing would rotate material against the air flow to preserve loading and clean the exhaust. Even at an assumed $1/kg and five-year life, that design would leave at most **$0.47/t** for everything after media.

Use the [air benchmark](../../AIR.md) and [Keith et al., Tables 1 and 3](https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf#page=10). One percent of $113 is **$1.13 per tonne of atmospheric CO₂**, in the reference dollar basis, at $30/MWh, 90% utilization and 15 MPa delivery. Retain the 400 ppm, 74.5% reference alongside the 420 ppm sensitivity. Neither powder passes this service test. Run `python3 -B solid.py` to reproduce [contact.csv](contact.csv), [thermal.csv](thermal.csv) and the printed checks.

## What reached the sorbent

- [Zhou et al., COF-1000, Fig. 2](https://yaghi.berkeley.edu/pdfPublications/26COF1000.pdf#page=3) report 1.31, 1.71, 2.02 and 2.19 mol/kg at 0, 25, 50 and 75% relative humidity in 400 ppm breakthrough tests. Thirty simulated-air cycles at 50% RH averaged 1.90 mol/kg with nitrogen regeneration. A separate 200-cycle simulated test addressed stability.
- [Outdoor measurements, Fig. 4 and pp. 5–6](https://yaghi.berkeley.edu/pdfPublications/26COF1000.pdf#page=5) averaged **1.44 mol/kg per cycle** over 50 cycles. Plotted examples include 426 and 428 ppm. The reported 22.1 mmol/g/day converts to 0.973 **g/g/day**, consistent with 1.44 every 93 min. The adjacent 0.97 wt%/day appears off by a factor of 100.
- [Methods, p. 7](https://yaghi.berkeley.edu/pdfPublications/26COF1000.pdf#page=7) give 4 mg, 50 standard cm³/min for 30 min, 40 min under nitrogen, 13 min cooling and 10 min background measurement. Regeneration temperatures were 60 °C at the wall and 41 °C centrally. Air was pumped and regulated upstream. No passive airflow or specific bed pressure follows.

Using 22.414 L/mol standard volume, 1.5 standard litres at 420 ppm contains 28.107 µmol CO₂. The reported mean corresponds to 5.760 µmol uptake. Their ratio is a dose calculation holding uptake fixed across concentrations. It gives 21.5% at 400 ppm. Neither is a measured campaign average removal fraction. At 420 ppm, capturing 74.5% in 30 min needs 14.54 mg if every gram retains the mean uptake. Treating successive contacts as removing equal fractions instead gives six contacts. Dilute tail kinetics remain unknown.

## A falsifiable experiment

Test a four-position countercurrent sequence against four fixed sections with the same total material and airflow. The most recently regenerated section polishes the exhaust. Each section moves toward the inlet before regeneration. Compare at equal delivered purity, humidity and pressure drop. Include an independent blank and close both water and carbon inventories over repeated cycles.

For an ambitious 90% of uptake recovered into a separate product, require 74.5% *net* of inlet CO₂. With 420 ppm, 50 standard cm³/min and 4 mg per section, a section must yield 5.184 µmol product every **7.43 min** at the assumed loading. Four positions give 29.71 min on air. The 53 min regeneration and cooling allowance needs eight more section equivalents, assuming continuous background monitoring. Quantify integrated outlet CO₂ against **72.3 ppm** at constant molar flow. Verify product recovery separately, including any purge and off-spec fractions. Missing either threshold rejects this operating point. The fixed-section estimate needs eight successive contacts at the same net target.

Media price ceiling = $1.13 × delivered mol/kg/cycle × cycles × 44.0095 / 10⁶. Grant zero financing, support, degradation and other costs.

| Basis | Maximum media $/kg |
|---|---:|
| COF-1000, 50 outdoor cycles, all uptake sold | 0.00358 |
| Same loading and 93 min schedule repeated for five years | 1.82 |
| Proposed 12-section inventory at 90% product recovery for five years | 1.71 |
| COF-999, 1.28 mol/kg and five cycles/day repeated for five years | 0.523 |

The proposed rotation at a hypothetical $1/kg consumes $0.661/t. Even assigning the balance solely to air movement permits **22.2 Pa** across the whole train at 70% fan efficiency and 25 °C. The benchmark compressor alone at 132 kWh/t would exceed the entire target. Neither the price nor multiyear productivity is measured.

## What leaves the sorbent

COF-999 has better documented purge and heat inputs. Keep them separate from COF-1000. [Zhou et al., Fig. 4](https://yaghi.berkeley.edu/pdfPublications/24CO2COF.pdf#page=5) report 100 outdoor cycles, 410–517 ppm, 28–51% RH, averaging 1.28 mol/kg. [Methods, p. 8](https://yaghi.berkeley.edu/pdfPublications/24CO2COF.pdf#page=8) give 73 mg and typically 90 min of nitrogen at 50 standard cm³/min. Pooling the entire dry purge and granting complete recovery gives only **465 ppm** CO₂. A concentrated product would require different regeneration or separate collection and a measured recovery fraction.

[Single-component data, p. 2](https://yaghi.berkeley.edu/pdfPublications/24CO2COF.pdf#page=2) give 0.91 mol/kg at 0.4 mbar CO₂ and 25 °C, with estimated isosteric heat 53 kJ/mol. A dry, reversible, constant-slope extrapolation to 60 °C gives 3.78 mbar at that loading. Desorption through that point to a fixed 95% CO₂ receiver needs below 3.98 mbar total. Even ideal isothermal work at 25 °C for only the CO₂ to 1 bar costs $2.59/t. This tests a single vacuum pressure. The wet isostere, hysteresis, variable pressure withdrawal and condensable sweeps need separate data. The illustrative 95% purity does not certify benchmark delivery.

## When humidity helps

The same source gives 0.09 kg water/kg solid at 50% RH and 49 kJ/mol water. Apply the two adsorption heats as hypothetical regeneration averages to 1.28 mol/kg, assume 1.5 kJ/kg/K for the solid and a 35 K rise. At full recovery of captured CO₂ the duties in GJ/t are **1.204 for CO₂**, **4.346 times the fraction of that water inventory cycled**, and **0.932 times the unrecovered sensible fraction**. At 25% water swing and 80% sensible recovery the total is 2.48 GJ/t. The entire target allows only $0.456/GJ before delivery. Water uptake alone does not quantify its swing.

For a paired dry/humid experiment, hold adsorption heat per mole and solid heat per cycle S fixed. Humidity reduces heat per tonne only if additional cycled water in mol/kg is below S × (q_humid/q_dry − 1) / 49. Inserting [400 ppm breakthrough capacities](https://yaghi.berkeley.edu/pdfPublications/24CO2COF.pdf#page=3) of 2.05 and 0.96 as optimistic repeatable loadings gives **0.243 mol/kg** at 80% sensible recovery, just **4.87%** of the measured water inventory. Replace both capacities with actual cycle deliveries and measure water on the same runs. This tests whether retaining hydration can save heat without sacrificing the product.
