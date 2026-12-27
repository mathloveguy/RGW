# Can a wet charge deliver at pressure?

[Decision](README.md) · [Measurements](DATA.md) · [Water association](WATER.md) · [Cost](COST.md)

**The independent-site model gives some flow at pressure. The wet equilibrium data do not determine even whether that flow starts.** In all tables bar means absolute pressure. A 9 bar wet header does not establish 9 bar CO₂ partial pressure. A hot closed-vessel pressure is also different from the pressure at which a useful amount can leave.

## Repeated heating and discharge

Use 30.75 mol% CO₂, 5.95% water and 63.3% inert at 1 bar and 40 °C. Keep the gas occupying 2.125 L per kg of solid at the end of release. Prescribe a **300 s ramp to 140 °C and 600 s hold**. Charge the same mass of solid again, including all retained CO₂ and H₂O. Assume perfect inert rejection without product loss. Stop adsorption at 95% integral inlet CO₂ capture. The adsorption front has a 10 s empty-bed time and 2,862 W/m³/K cooling to 40 °C.

| Wet header, bar | Flowing CO₂ partial pressure, bar | Delivered CO₂, mol/kg | Vapor, mol/kg | Charging, s |
|---:|---:|---:|---:|---:|
| 9 | 7.707–7.962 | 0.725 | 0.118 | 207 |
| 10 | 8.601–8.789 | 0.677 | 0.108 | 193 |
| 10.5 | 9.048–9.196 | 0.651 | 0.103 | 186 |
| 11 | 9.494–9.597 | 0.622 | 0.098 | 177 |
| 12 | 10.388–10.396 | 0.555 | 0.086 | 158 |

[Header sweep](results/header.csv) and [time tests](results/release.csv). The 10.5 bar margin is small compared with model uncertainty. At 9 bar flow begins about 278 s into heating, at 133 °C. Only 0.137 mol/kg has left at the end of the ramp. Varying the hold to 90, 180, 300 and 1,800 s gives 0.515, 0.649, 0.701 and 0.726 mol/kg respectively. A 60 s hold lost the required adsorption cut at cycle three. The results exclude cooling and switching time.

* With 24, 48, 96 and 192 cells and simultaneous time refinement the 9 bar results are 0.705, 0.725, 0.734 and 0.738 mol/kg. At 11 bar, 96 cells gives 0.633 versus 0.622. Raising the required adsorption recovery to 96% gave no qualifying cut from startup for any of the eight base pressures. The three [Brevik-based feeds](DATA.md) also failed that startup search at 9 bar and 95%.
* At 11 bar and 135 °C with fourfold cooling, a **smaller physical hot gas space** of 0.425 L/kg gives 1.422 mol/kg. Keeping 2.125 L/kg loses the cut in cycle two. Simply recovering some gas after release does not shrink the space that must be pressurized.
* A 1.5× increase of both hot CO₂ affinities gives 0.655 mol/kg at 9 bar. Applying it also to cold adsorption gives 0.915. These simple stresses omit mutual effects. [Associating water with CO₂](WATER.md) can reverse the pressure result.

## Purge and drying test

The inlet gas in 2.125 L/kg would contain 0.05166 mol/kg of inert. At 0.725 mol/kg delivered CO₂ and 30 ppmv final water, only 0.000341 mol/kg inert can accompany the product. This requires excluding **99.34%** of that initial inert. The actual spatial gas profile is unknown.

As a limiting test, displace a perfectly mixed gas space at 1 bar and 40 °C with pure CO₂, neglecting adsorption. The residual inert falls as exp(−N) after N volume changes. N = 5.02 requires 0.410 mol/kg of CO₂ and vents about **0.354 mol/kg CO₂** including initial gas. Even 100% initial capture could lose only 0.038 mol/kg at the stated output and 95% net recovery. At exactly 95% initial capture there is no loss budget. Test a recovered rinse, a measured displacement front or isolated solids transfer. Do not count a once-through mixed purge as free.

At 30 °C and 9 bar, ideal saturation gives 4,719 ppmv water, about 1.94 kg/t CO₂. The 500 ppmv limit permits 0.205 kg/t if all other impurities are zero. A controlled outlet into a header can retain total pressure during cooling and condensation. Cooling the isolated gas cannot accomplish the same duty. See [checks.py](model/checks.py) and the [two-membrane calculation](TANDEM.md).

## Model details

1. [Hughes et al., Table 1, Eqs. 6–22](https://escholarship.org/content/qt7349t41m/qt7349t41m_noSplash_c459b923821961b1df3eddbd57e5f112.pdf) and [SI Table S3, Fig. S10](https://ndownloader.figshare.com/files/27140806#page=7) supply the dry two-site Sips model, linear driving force rates and contactor proxies. Use 320 kg/m³ bulk, 68% external void, 54 W/m²/K × 53 m²/m³ and assumed 0.5 intrapellet porosity. Use the midpoint of the [350–700 µm lab range](https://ndownloader.figshare.com/files/9320071#page=33). The rates and geometry are not a measured kiln pair.
2. [front.py](model/front.py) marches 48 well-mixed cells in series in 1 s steps. At lagged temperature it solves gas fractions implicitly with constant inert flux, negligible flowing gas inventory and saturation drainage. Each loading closes a fraction 1−exp(−k Δt) of the local gap. Move the pure-water curve by 47 kJ/mol with an assumed 0.01/s rate. Cap the curve above the final reading. Use 71.5 kJ/mol CO₂, 43 kJ/mol drain condensation, 1.5 kJ/kg/K solid plus 75 J/K per retained mol water, and 32 J/mol/K gas. The sensible gas term uses local inlet moles. This is an approximate heat balance. The code checks both species and its discretized heat equation.
3. The dry control reproduces **2.69 mol/kg** versus 2.7 full breakthrough in Milner Fig. 7. At 10%, 50% and 90% of inlet flow the calculated crossings are 98, 114 and 141 standard bed volumes, versus approximately 108, 119 and 155 on the plot. The earlier modeled onset and the [wet mass discrepancy](DATA.md) limit predictive use.
4. Hot capacity is uncertain. At 1 bar the literal dry fit gives 0.418 and 0.201 mol/kg at 100 and 120 °C, versus approximate plot readings 0.49 and 0.233. Its physical-site saturation term collapses at high temperature. For the base case keep the chemical term, rescale the physical term to match 0.49 total at 100 °C and shift that term in pressure at constant 71.5 kJ/mol above 100 °C. This uses an average heat as a proxy. At 9 bar, changing the shift to 50 or 85 gives 0.593 or 0.772 mol/kg delivered. Using the literal extrapolation gives 0.883.
5. [release.py](model/release.py) mixes the rich charge at 40 °C then solves each 2 s heating step for sorbed moles plus ideal hot gas pV/RT. When pressure exceeds the set point, the two species leave in proportion to their end-step partial pressures. There is no inert, sweep or liquid in the hot cell. Re-equilibrate the entire residual uniformly onto the cooled solid. Require both inventory changes below 0.0002 mol/kg. Reaching a periodic solution is a numerical test, with no evidence of chemical stability, sufficient heating rate or useful life.

## Separate steady screening calculation

[cycle.py](model/cycle.py) replaces the ramp with a constant hot outlet composition. It solves for z, mol H₂O/mol CO₂ released, using pCO₂ = P/(1+z), pH₂O = z pCO₂ and the net uptake ratio in the next charge. Restrict z by inlet water and saturation. The effective gas volume now represents **inventory returned** to the next charge. At zero, pressure recovery would have to be perfect. At 9 bar and full returned volume the computed swing is 0.726 mol/kg. Separate AI replay checked the CO₂ throughput, water balance and 23.54 kJ/kg cooling.

Of [1,080 trials](results/grid.csv) at 135–145 °C, 753 met the ratio tolerance of 0.0002, 288 lost a qualifying cut and 39 were unresolved. The [152 stresses](results/stress.csv) include controls with different feeds and targets. The adsorption search interpolates the first downward crossing of the requested cumulative fraction after a qualifying cut, or stops if no cut is found by four empty-bed times. The peak includes the full step containing the cut. A failed start or root search does not exclude a different cyclic state. Only converged kiln rows enter [steady costs](results/ranked.csv).

## Does the installed surface sustain the ramp?

[heated.py](model/heated.py) repeats the independent-site calculation with a heat balance at every heating step. Supply at most γ(Tsteam−T) W/kg using 151.04 °C steam and never ramp faster than 100 K in 300 s. Solve simultaneously for T, changing gas and solid inventories, and release. Keep total heating time at 900 s in this table. The net thermal load per kg equals the increase in sensible heat plus 71.5 and 47 kJ for each mole lost by the CO₂ and water **solid** inventories. Releasing the internally returned gas again costs heat. There is no charge for metal, hot gas sensible heat, loss through insulation, cooling time or valves.

| Header / gas space | γ, W/kg/K | Time to 140 °C | Lowest flowing pCO₂ | CO₂ delivered | Reaction + power only | Partial cost with heater |
|---|---:|---:|---:|---:|---:|---:|
| 9 bar / 2.125 L/kg | 8.94 | 882 s | 7.45 bar | 0.704 mol/kg | $10.11 | $41.29 |
| 9 bar / 0.425 L/kg | 8.94 | 850 s | 7.42 bar | 0.865 | $5.70 | $31.58 |
| 10.5 bar / 2.125 L/kg | 8.94 | 900 s | 8.81 bar | 0.615 | $11.66 | $47.09 |
| 10.5 bar / 2.125 L/kg | 35.78 | 352 s | 9.02 bar | 0.652 | $11.34 | $51.49 |
| 11 bar / 2.125 L/kg | 8.94 | 139.94 °C at 900 s | 9.27 bar | 0.580 | $12.38 | $49.85 |

[42 cases](results/heated.csv). The 10.5 bar claim depends on heating rate. At 35.78 W/kg/K a doubled grid gives 0.662 mol/kg and 9.018 bar minimum. The fastest 9 bar case requires a peak 87 W/kg/K and reproduces the prescribed ramp. The last column prices actual external heating with no recuperation. The narrower energy test removes all sensible duty without charging for its recovery, then counts only purchased reaction heat and compression electricity. It drops below $5.84 in some small-volume cases. The equipment and media eliminate that margin.

For each fixed module use the larger of its peak required heating conductance and adsorption cooling conductance. Assume the same wall serves both and multiply by the full solid inventory, including adsorption time. Apply [low prices](COST.md), interpolating power and compressor cost between 10 and 11 bar. At 9 bar, full volume and base γ the inventory is 1,265 tonnes and the surface duty is 11,313 kW/K. Fabrication costs $1.83/t, installation $0.33, initial fill $0.61 and later purchases $3.76. Even deleting all sensible heat at no capital cost leaves **$18.44/t**. The continuous configuration priced in [ranked.csv](results/ranked.csv) uses separate stations and different residence times.

## Can pressure recovery reduce internal recycling?

Instead of letting the residual high-pressure inventory cool onto the solid, keep the bed hot and withdraw more gas at declining pressures. This can save heat while increasing compression work. In the [equilibrium water model](WATER.md), [cascade.py](model/cascade.py) starts each cycle from the residual at the final header. It integrates equilibrium withdrawals to that header and tests an optional high-pressure cut at every 0.25 bar. Each fraction is cooled at maintained total pressure, with water and inerts removed free of charge. Sum the two dry CO₂ quantities times their respective compressor work. For ideal continuous collection, assign each parcel its higher and lower quarter-bar endpoint work to bracket the **interpolated** work curve.

Charge only reaction heat, including hot gas that must return, at 71.5 kJ/mol for CO₂, 47 for unary water and the selected association heat for associated water. Credit perfect sensible heat recovery. These tests use the same mass balances but omit surface cost, finite heating rate, purge, dewatering and operating labor. The heat proxies are not differential calorimetry.

| Minimum across 40 converged rows of 45 attempts | Kiln, 5.95% water | Dried to 0.925% |
|---|---:|---:|
| First take at 10.5 bar if available, then lower header | $7.36 | $6.49 |
| Optimize both header pressures on the grid | $6.93 | $6.24 |
| Favorable endpoint of continuous energy estimate | $6.07 | $5.35 |
| Same calculation adding only low compressor capital | $7.15 | $6.38 |

[Main](results/cascade.csv) and [lower final pressures](results/residual.csv). The dry-side best two-header estimate uses 6 then 2 bar. The continuous energy minimum at 1 bar terminal pressure has a range of **$5.35–5.43/t**, a 1.19 mol/kg outlet, only 16% of it available at 10.5 bar, and 1.73 GJ/t heat even before sensible duty. Adding compressor capital at 0.29090 times compression power cost shifts the minimum to 1.5 bar terminal pressure. The low-pressure trick still fails the price and uncaptured gas-heat tests. The two cuts do not represent an experimentally observed sequence.
