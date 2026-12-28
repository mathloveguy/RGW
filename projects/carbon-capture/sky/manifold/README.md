# Can one vacuum skid serve many cartridges?

[Coupon predictions](../choice/prediction.csv) · [Suction duties](line.csv) · [Thermal peaks](schedule.csv) · [Dollar allowance](value.csv) · [Intercooled train](INTERCOOL.md)

**At 1 kg total resin, the estimated incremental saving is only $0.27–0.41 per year.** Do not procure a dedicated extra pump on the strength of a 10 g trace. The sensible first test is a timed comparison using shared research equipment. Require a bid on a bank of cartridges that can actually pay for the pressure change.

## What staggering changes

Replicate 100 equal 10 g coupons at the center condition. On H use 12 kPa during heating and 2 kPa on the following 900 s interval. O uses 4.5 kPa throughout. Both permit collection throughout heating with the same expanded-gas cap. Use the faster 0.010/s release on A here. Each time slot is 0.5 s. Round the full cycle to the next slot and space equal groups uniformly, rounding each offset to the nearest slot. The remaining part of a cycle is air contact, with zero hot withdrawal. Size cold purge independently. Ignore manifold pressure loss and drift in cycle length.

| H arrangement | Heating peak | Cooling peak | 12 kPa peak, actual L/min | 2 kPa peak, actual L/min |
|---|---:|---:|---:|---:|
| Simultaneous | 1,000 W | 2,532 W | 49.4 | 237.4 |
| 20 groups of 5 | 74.5 W | 126.8 W | 2.68 | 12.04 |
| 100 groups of 1 | 52.2 W | 32.0 W | 1.95 | 5.28 |

Mean suction at the two respective H inlets is 1.91 and 4.16 L/min, both at 30 °C. O in 100 groups needs 17.16 mean and 17.50 peak at 4.5 kPa. H requires 6,266 and 13,649 m³/t **at different pressures** before considering an optional common second compressor. O requires 56,949 m³/t. Pressure levels cannot be combined to quote a single rating. Get wet performance curves at each port. All stated peaks are model samples, with no allowance for transients or failure.

There is an important incompatibility. With 20 or 100 evenly staggered H groups, both branches have positive flow in **every slot** at this rate. One pump switching suction pressure without storage cannot supply them simultaneously. Options are an independently metered low-pressure booster before a common stage, two concurrent suction paths, or an explicit buffer and service schedule. Compare with the [larger constant-pressure control](../choice/README.md) before choosing.

## What a buffer would have to do

For each line, size the maximum rate at 110% or 150% of its mean. Let qₜ be the arriving cooled vapor in L/min at line pressure, S the maximum serviced flow and Δt the slot width in minutes. A repeating ideal buffer requires S ≥ average q and usable volume equal to the greatest nonnegative sum of (qₜ−S)Δt over a cyclic interval. Necessity follows by summing the conservation law over any interval. Serving up to S whenever gas is present gives a running surplus above the lowest cumulative sum and attains that bound. Two periods suffice since each complete period adds a nonpositive surplus.

The low H line with 20 groups needs **14.12 L** of equivalent gas storage at 110% mean service, versus 0.196 L with 100 groups. A rigid receiver permitting a pressure span equal to only 2% of nominal would need at least about 706 L and 9.8 L respectively for the same ideal isothermal change in gas inventory. Recheck pressure losses, vapor equilibrium, composition and contamination. A rigid receiver changes inlet pressure. The calculation assumes separate constant-pressure inventories and gives no vessel specification.

## Price the hardware that would really be added

The H case at the faster rate gives 144.25 kg CO₂ per kg per year at fixed weather. Its $2.826/t opportunity against O yields $0.408/y at 1 kg, enough for **$5.44 total incremental installation** at 7.5% if nothing else changes. Alternatively extra standby of 1.55 W year-round at $30/MWh consumes the whole benefit. At 0.003/s that limit falls to 1.03 W. These represent **differences** between the complete systems, not their total load. Additional losses or a shorter service life reduce the room further. Annual weather changes both pressure margin and productivity.

A [KNF N 840 G data sheet, pp. 1–2](https://knf.com/fileadmin/Global_files/Downloads/Product_Lab/Datasheets/KNF_Datasheet_Laboport_N840-G_08-2023_RZ_Web.pdf) lists 34 L/min at atmospheric pressure, 6 mbar ultimate pressure and 100 W electrical P₁. The speed varies with suction pressure. Neither the free-air rating nor the ultimate pressure verifies a duty at 20, 45 or 120 mbar, and P₁ does not measure the added standby. Request simultaneous gas composition, load and power maps, manufacturer-approved condensate management and a dry assay after any ballast. A [separate example](../compression/README.md) shows how ballast can consume the entire impurity budget.

Run `python3 -B phase.py` with NumPy here. The [source](phase.py) sums circular translations of the six **simulated** coupon trajectories. No credit for heat exchange between groups, no shared leakage model, no sizing for thermal controls or standby recovery. Repeat with observed pressure, flow, power and cycle-time distributions before sizing a bank.
