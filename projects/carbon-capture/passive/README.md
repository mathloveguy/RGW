# Passive air capture still needs a low-cost release step

[Air benchmark](../AIR.md) · [Reproduce](passive.py) · 27 December 2026

**No pass at $5.65 per gross tonne from air.** An outdoor trial measured delivery into an alkaline pond. The authors' most favorable reported electricity endpoints for the conveyor and downstream extraction to 15 MPa already sum to **$5.89/t** at $30/MWh. A separate model below finds two ways to cut costs, shorter air exposures at higher wind and staged pressure release. Neither establishes a delivered price.

## What the outdoor yield can pay for

Use [Keith et al., Tables 1–3](https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf#page=10), case C, $113/t, 90% utilization, 7.5% capital recovery and 2016 dollars. With no fuel CO₂ to handle, 132 kWh/t of compression leaves $1.69/t. As a sensitivity, scale the mature **direct field cost** of the baseline compressor linearly with processed mass, from $15.5m for 0.98 Mt/y air capacity plus 48% fuel carbon to $15.5m/1.48. Charging $0.891/t for this alone leaves **$0.799/t**. This favorable transfer omits indirect costs and has no vendor confirmation.

[Flory et al. (2026), supporting information](https://doi.org/10.1021/acs.est.5c18177.s001), Fig. S15, compares a 4.2 m² pond to a control in Arizona in May 2024. Subtract control from treated at the five plotted markers. Approximate differences are 65, 68, 100, 85 and 133 g/day. Days 3 and 4 have no marker. Packet count rose from 256 to 330 and operation was interrupted. If markers average the preceding intervals, the seven days give about **779 g total less 128 g background = 651 g**. The [preprint, Fig. 8 and p. 10](https://arxiv.org/pdf/2508.02650#page=9) reports 782 g, numerically closer to the total. The chart alone cannot settle how the missing days were handled or whether the data changed. Repeating rates for 90% of a year illustrates the budget.

| Rate repeated | kg/year per pilot equivalent | Maximum installed spend per equivalent after compression power | Also charging compressor direct capital |
|---|---:|---:|---:|
| Five-marker mean, 90.2 g/day | 29.63 | $0.668 | $0.316 |
| Interval assumption, 93 g/day | 30.55 | $0.688 | $0.326 |
| Largest, 133 g/day | 43.69 | $0.984 | $0.466 |

Each ceiling is the remaining $/t times annual tonnes divided by 0.075. Even the larger rate yields only 10.4 kg/year per m² of pond. This area is neither total plant footprint nor air inlet area. No annual yield, 400 ppm feed with 74.5% single-pass recovery, closed solvent cycle or gas specification was demonstrated by this comparison. A [companion exposure study](https://doi.org/10.1021/acs.est.5c18524) found damage over four seasons under different service.

## Adjust exposure to wind

At 22 °C and 15% relative humidity use the published packet fit in Eq. S3, subtracting the fitted nonzero loading at time zero. Optimize mol/kg/h including a fixed 30 minutes for full release, zero handling delay and no aging. For incremental loading q and air time t, the optimum solves `(t + 0.5) q′(t) = q(t)`. The derivative numerator rises to the logistic inflection and falls thereafter. These are constant-wind calculations with adjustable time in air and liquid.

| Wind, m/s | Best air hours | Yield gain over a fixed 3.5 h in air | Resin alone, $/t |
|---:|---:|---:|---:|
| 0.7 | 3.06 | 4% | 3.46 |
| 1.6 | 2.04 | 44% | 2.40 |
| 5.0 | 1.40 | 92% | 1.80 |

Grant $1/kg dry resin and five years, dividing purchase price by cumulative output without financing. At 5 m/s the shorter cycle cuts resin from $3.45 to $1.80/t. A 20-minute release gives $1.64/t but would need **10.3 years** to fit $0.799/t even if nothing else cost money. Test actual liquid transfer, water use and lifetime at the increased cycle count.

## Price release separately

Table S7 in the same [published supplement](https://ndownloader.figshare.com/files/67452171#page=22) gives low endpoints of 160 or 6.2 kWh/t for area 100 and 190 for area 200 **including** compression. Combining them gives 350 or 196.2 kWh/t versus 188.33 allowed, before any capital. These are modeled endpoints at a different scale and may not coincide. Use them as a screen only.

A separate reconstruction starts from Eqs. S15–S19. Each mole released needs two bicarbonates. At 1.2 mol/L and even 100% conversion, a tonne needs 37.87 m³ of solution. At an assumed 4 MJ/m³/K, 30 to 95 °C and 95% heat recovery, electric sensible trim alone is 136.75 kWh/t. Adding even Table S3's 120 kWh/t compressor exceeds 190. Reconciling the low endpoint at this flow and temperature would require about 2.05 MJ/m³/K or a different heat balance. Reaction and water evaporation would need separate accounting.

For an equal-capacity countercurrent exchanger, let d be the unrecovered fraction. Sensible heat and exchanger cost are `A d + B (1/d − 1)`, with A the full heating bill and B the annualized cost per transfer unit. Use 450 W/m²/K and test $190/m² installed, a favorable scenario inspired by Tables S3 and S6. The minimum occurs at `d = min(1, sqrt(B/A))`. On the 37.87 m³ case, optimizing from 95% to 95.46% saves just $0.035/t, leaving $7.279/t for these two items.

## Withdraw early gas at higher pressure

For an illustrative sodium loop at 95 °C, let x be the share of sodium equivalents in carbonate and N = 1.2 mol sodium/kg water. Rich solution starts at r = 0.10. Use [Ellis (1959), pp. 288, 292–293](https://ajsonline.org/article/58749-the-system-na-sub-2co-3-nahco-3-co-2-h-2-o-at-temperatures-up-to-200-degrees.pdf#page=6) and [NIST Table 1 at 95 °C](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir5078.pdf) to estimate equilibrium pressures in atm.

    p_water = 0.97 × 84.608/101.325
    k = 0.063 exp[(15800 × 4.184/R)(1/373.15 − 1/368.15)]
    p_CO2 = 2 N k (1 − x)² / (x p_water)

This extrapolates Ellis's ionic strength 1 coefficient, holds water activity at 0.97 and neglects solvent mass changes. At 25 °C the assumed rich solution corresponds to about **16.9 kPa CO₂** using Ellis's Table 3. Whether the wetted resin can supply this is open. Require at least 1 atm total to condense each overhead separately and feed the reference compressor. The terminal x is then at most 0.330, or 0.222–0.448 when halving or doubling k. This test grants equilibrium, no noncondensables or gas losses, constant 1,000 kg solvent/m³ and negligible pressure drop.

Releasing the first gas at higher pressure carries less steam per mole of CO₂. For equal increments of x ending at 0.330, the steam ratio is the mean of `f(x) = p_water/p_CO2` at their right endpoints. Price electric heat for evaporation, reaction and optimized sensible trim with no overhead heat reuse. Use 2,269.5 kJ/kg steam and an approximate liquid-water reaction duty of 0.580 GJ/t from Ellis's 100 °C row, subtracting pure water vaporization. Include reference compression power and direct capital once.

| Equilibrium outlets | Evaporation, GJ/t | Priced subtotal, $/t |
|---|---:|---:|
| 1 | 3.960 | 74.32 |
| 2 | 2.919 | 65.65 |
| 4 | 2.452 | 61.75 |
| Continuous limit | 2.021 | 58.16 |

**Four pressures save $12.57/t** on these lines before extra vessels, condensers and controls. Excluded throughout are the contactor, operating staff, makeup, pumping, trim heater capital and remaining plant equipment.

The continuous row minimizes this restricted model. For a terminal y, every right-end sum is at least the integral since f increases. The variable cost is `(C + H L ∫ f dx)/(y − r)` over r to y. Here C is the optimized exchanger and sensible cost at unit swing, H is $/GJ and L converts the steam ratio to GJ/t. The derivative has the sign of `H L ((y − r) f(y) − ∫ f dx) − C`. This increases with y yet is negative at 0.330 (3.717 − 7.279). It remains negative as H falls because C/H cannot decrease when heat gets cheaper. Reoptimizing yields a heat price ceiling of just **$0.0176/GJ** to fit the target before excluded items. This assumes purchased heat introduces no additional on-site gas. Different chemistry, vacuum, latent heat recovery or a different compressor changes the test.

Run `python3 -B passive.py` with the standard library. Next measure cold delivery into concentrated brine and wet gas flow under controlled backpressure on the same loop. A full seasonal balance must include makeup water and the energy of gas cleanup. AI calculations only. No plant validation, expert review or measured climate effect.
