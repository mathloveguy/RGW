# Check capture during a cycle

[Decision](README.md) · [Seven-bed budget](GATE.md) · [Nine-bed price and lifetime](PULSE.md) · [Reproduce](REPRODUCE.md)

**A $5.815/t calculation fell to about 88.4% net removal when the model put the layers in series.** The final layer cannot use all 598 seconds at the assumed outlet concentration. The front reaches it late. Redistributing active material and increasing inventory permits 95% in the model. These are simulated profiles with imposed temperatures, water response and 66 bar hot equilibrium. They do not establish that a real solid can release this gas.

## Two checks of the seven-bed point

1. At the assumed constant equilibrium, the [supply and rate inequalities](BORES.md) require at least 659 s versus 598 s allowed. The independent calculation grants perfect removal of incoming CO₂ and credits the entire hot gas inventory up front.
2. Relax the constant equilibrium by [simulating gas flow](model/bed.py) through twelve layers. Keep the nominal allocation proportional to each section's CO₂ duty. Each layer contains m well-mixed cells in series. Ignore gas transit time within a time step. Use equally staggered beds sharing the inlet flow. The model is a one-dimensional isothermal stress, with instantaneous gas partitioning and no pressure drop along the bed.

Per mole of inlet gas, let x be the dry CO₂ left, F the conditioned inlet CO₂, I = 0.633 inerts, G = 1.003123 gross product multiplier and W = 0.001297 tail water. Force water uptake proportional to instantaneous CO₂ uptake, with no independent delay. Then

    water = W + z (x − F + 0.95 × 0.3075 G)
    cold CO₂ partial pressure = x / (I + x + water) bar
    equilibrium q = 3 r / [1 + (step / partial pressure)^30]

Here z = 0.0352 and r is retained capacity. At each cell solve the monotone CO₂ balance for the outlet by bisection. Divide the switched feed evenly across the modules active at each instant. Apply the [previous linear driving force law](../humid/model/front.py) at the local outlet composition, with 227.81 s and 118.30 s characteristic times. The additional rate limit is local heat conductance times the temperature approach divided by the local reaction enthalpy. Keep temperature fixed even at this limit. On the hot hold take the smaller of the kinetic and thermal rates, integrating the constant-rate segment and exponential tail. Add the heel when the solid cools. Iterate until successive solid states agree within 10⁻⁷ mol/kg.

The net proxy is 0.95 × modeled delivery divided by the targeted delivery at the same raw flow. Away from 95%, membrane and drain losses are frozen, so the failure magnitude is approximate. The design search instead adjusts feed per kg until the original net specification holds, retaining the original dryer basis. It scales the amount of solid to keep total kiln throughput unchanged.

| [Nominal seven-bed test](results/bed.csv) | CO₂, mol/kg | Net proxy |
|---|---:|---:|
| 1 cell per layer, 150 steps | 2.2574 | 88.62% |
| 4 cells, 600 steps | 2.2541 | 88.49% |
| 8 cells, 1,200 steps | 2.2523 | 88.42% |
| 16 cells, 1,200 steps | 2.2513 | 88.38% |

[The first and last layers](results/profiles.csv) average 2.47 and 2.06 mol/kg. At the end of the [cold trace](results/trace.csv), instant removal has fallen to 63%. Removing the thermal cap and imposing perfectly constant feed at four cells gives only 88.96% net. At unchanged times, reducing feed per kg restores 95% near **2.085 mol/kg**. With [more material](results/fixed.csv) the price becomes $5.939/t before peak port sizing.

## Redistribute the solid

The [search](model/columns.py) varied module counts, period, cold and hot fractions, and relative section masses. For a section ending at cumulative cut j, put u = j/95 − 0.5. Multiply its previous mass by exp(βu) and renormalize. A cold step shift exp(−a−bu) adds (a+bu) times the temperature lift to its enthalpy while holding the hot step fixed. Evaluate the heat by actual moles lifted from each section, including the refill. Reprice recovery at fixed dwell and calendar dates. Alternate coordinate moves, then repeat the [promising cases](results/columns.csv) at higher resolution. Neighboring prices have discrete changes in port sizes. This search supplies examples only.

The nine-module case uses β = −0.2875, a = 0, b = 0.08, 989.07 s uptake and 395.73 s release in a 1,780 s period. At ten cells per layer it reaches 95% with 622 t, delivering 2.323 mol/kg at a modeled $5.807/t using average branch duties. [Python replay](results/peaks.csv) matches the separate compiled time march to better than 10⁻⁶ mol/kg. Offgas peaks at 10.15 m³/s per module versus 9.17 expected. Withdrawal reaches 0.481 m³/s versus 0.199 expected. [Instantaneous gas and utility branches](model/peaks.py) bring this point to **$5.904/t**. See [the trace](results/redesigned_trace.csv) and [loading by layer](results/redesigned_layers.csv).

The calculation has no coupled heat-up, high-pressure uptake, spatial water activity, pellet deformation, adsorption heat feedback or wet gas flow validation. It assumes loading stays in place during sensible recovery and nearly uniform layer temperatures. Reducing feed per kg preserves kiln throughput only by adding inventory. If the requirement is 2.42 mol/kg itself, neither retuned point qualifies.
