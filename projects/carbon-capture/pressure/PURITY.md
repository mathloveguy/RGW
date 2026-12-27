# Can the nine-bed gas meet the impurity allowance?

[Decision](README.md) · [Timed design](PULSE.md) · [Calculation](model/inerts.py) · [Results](results/inerts.csv)

**The proposed volume leaves only about 46 ppmv for additional impurities.** This is a cycle-average inventory check. It assumes the gas can be collected and mixed, and each effect is evaluated separately. No measured product composition or transient purge recovery follows.

The [axial model](COLUMN.md) fixes the outlet water target at 200 ppmv and treats the initial free gas as CO₂-rich. Replace that initial gas for a diagnostic with the actual simulated cold composition. Run the 1,780 s case with 20 cells in each layer and 1,600 time steps. Evaluate the terminal gas composition from the last loading and flow, with mobile gas volume proportional to active mass. Assume the stable gas holdup at the end of the cold step is at 34 °C and 1 bar. Give no credit for removing nitrogen or oxygen before sale.

The calculated cold void averages 24.83% CO₂, 0.97% water and 74.20% inerts. Ideal gas at that state contains 0.03916 mol/L. The nine-bed case sells about 2.29331/1.003123 mol of dry CO₂ per kg per cycle. With a 99.95% CO₂ floor, allocate 300 ppmv to inerts. Thus the maximum moles of inerts per kg are 0.000686, or **0.02362 L/kg** at that composition. At four and eight cells per layer the thresholds differ by less than 0.0001 L/kg.

| Gas space, L/kg | Inerts, ppmv | Cycle-average CO₂ with 200 ppmv water |
|---:|---:|---:|
| 0.0200 | 254 | 99.9546% |
| 0.0225 | 286 | 99.9514% |
| 0.0250 | 318 | 99.9482% |
| 0.0300 | 381 | 99.9419% |

The 0.025 L/kg [full-life cost case](results/calendar.csv) is under the price limit yet misses this unpurged purity test. The margin at 0.020 L/kg is only 0.000105 mol of additional inerts per kg. The 0.25 m equivalent port length sensitivity takes the volume to about 0.02245 L/kg. Port contents could be richer in inerts than the average layer.

The lower CO₂ content in the original 0.020 L/kg heel removes 0.000562 mol/kg of favorable initial CO₂ credit. If that amount alone were lost from delivery without retuning or any compensating effect, the modeled net capture would drop from 95.00004% to about **94.977%**. In reality the inerts also displace some hot free CO₂ and change partial pressures. A mixed-gas cyclic balance is needed to determine the net effect. The nominal result has essentially no recovery margin. Sampling just the middle of a release would miss the contamination spike.

A decisive test needs time-resolved CO₂, O₂, N₂, H₂O and trace impurity flow through every outlet, the residual bed inventory and a metered purge or recycle. Holding pressure or meeting average purity alone is insufficient.
