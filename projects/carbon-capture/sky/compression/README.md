# Does a wet vacuum pump preserve the pressure saving?

**A pump adding ordinary gas ballast to its collected exhaust fails the dry purity test in this example.** Screen the exhaust path before funding a second pump. Even if the two pressure lines preserve every modeled joule, they have little allowance for additional idle power at coupon scale.

## Same gas, two suction arrangements

Use a 10 g dry Lewatit coupon, [design A](../amine/TRIAL.md), model 1, 25 °C, 50% RH, 420 ppm dry air, 100 kPa ambient. The [nominal assay](../amine/assay.csv) and [release slices](../amine/slices.csv) are simulations. The high line collects slices whose minimum absolute pressure is at least 18 kPa. Each group cools separately to 30 °C at constant pressure. Both designs credit 0.50544 g CO₂. Only the hot discharge to 101.325 kPa is compared. The cold purge and further compression are common.

| Line, kPa absolute | CO₂, mmol | Water arriving / remaining vapor, mg | Pump inlet L | Reversible J | Seconds at 6.2 m³/h |
|---|---:|---:|---:|---:|---:|
| Single 3 | 11.485 | 711 / 711 | 42.81 | 203.90 | 24.86 |
| Split 18 | 9.185 | 603 / 51 | 1.69 | 45.30 | 0.98 |
| Split 3 | 2.300 | 108 / 108 | 6.96 | 37.72 | 4.04 |

With G moles of CO₂ plus inerts, water ratio r per G, and pressure p, take vapor pressure v = min[saturation pressure, p r/(1+r)]. Suction volume is GRT/(p−v). Integrate volume over pressure with immediate condensate removal as in [the process model, §5](../amine/MODEL.md). The difference of **120.87 J** agrees with 112.81 minus 46.38 kWh/t in the assay. The suction duty falls from **84,705 to 17,100 actual m³ per tonne**, equivalent to those flows in m³/h for a staggered bank producing 1 t/h. These are inlet volumes at different pressures. Actual peaks depend on collection timing and buffer volume.

## One hardware counterexample

The [Edwards nXDS6i manual, Tables 4–5 and §§5.6.1, 5.9](https://fr.my.edwardsvacuum.com/medias/A73501880-Instructions.pdf?attachment=true&context=bWFzdGVyfHJvb3R8MTgzOTk1OHxhcHBsaWNhdGlvbi9wZGZ8YUdRNEwyZzVaUzh4TURNek56QTNNamszTVRjM09UQXZRVGN6TlRBeE9EZ3dJQzBnU1c1emRISjFZM1JwYjI1ekxuQmtaZ3w3ZjllOWYxMzYxNzM5ZmQ2ZjAwYzdkNGY1ZTM0MjE3MDA3OTZhYWZkNDY5YThjMWEyYTRmNzdkZmQ2YWI2NWQ2#page=19) gives 6.2 m³/h peak speed, 20 kPa continuous total inlet limit and 12 L/min nominal ballast in position 1. It identifies ballast as air entering the last stage and calls for it with high vapor fractions. The [manufacturer's data sheet, p. 8](https://dach.my.edwardsvacuum.com/medias/3601-0088-01-nXDS-brochure.pdf?attachment=true&context=bWFzdGVyfHJvb3R8MTgyNTIyMHxhcHBsaWNhdGlvbi9wZGZ8YUdRekwyaGlaaTh4TURNM05qZzJNVGd3TnpReE5ESXZNell3TVMwd01EZzRMVEF4TFc1WVJGTXRZbkp2WTJoMWNtVXVjR1JtfGYyYmMzZTMxZmE5MGEyZTVkMjMwNTJmZThhMmYzMjBmZWUzMGMwZTFhZTM2YmVlZTI0YTk1NWZiZjkyY2ZkOTM#page=8) also lists 35 mbar maximum water vapor pressure, 110 g/h vapor capacity and typical 260 W motor power. Use the peak speed for an optimistic residence-time calculation only. Wet speed, simultaneous capacity and line pressure loss require measurement.

* **Water.** The 18 kPa line has 42.47 mbar vapor and would supply 188 g/h of water at peak speed. Even cooling to 25 °C gives 31.70 mbar and 143 g/h. At 20 °C these drop to 23.39 mbar and 107 g/h. Both 3 kPa streams stay below the two tabulated values here. Use these as screening flags. The [manufacturer's ballast analysis, pp. 2–3](https://www.edwardsvacuum.com/content/dam/brands/edwards-vacuum/general-vacuum/gated-downloads/application-notes/3601-2094-01_The-Principles-and-Application-of-Gas-ballast.pdf#page=3) distinguishes vapor-only ratings from mixtures containing permanent gas. No hardware compatibility follows from passing these checks. Cooling both options to 20 °C also reduces the ideal split advantage to **39.09 kWh/t** before charging for refrigeration.
* **Purity.** Treat admitted air as inert at 25 °C and 100 kPa. At 99.5% blended dry CO₂, the entire allowance for added air is **1.144 mL** per coupon. Nominal ballast consumes this in **5.72 ms**. If both exhausts carry that ballast throughout even the 5.02 s peak-speed scenario, they add **1,004 mL** and leave about **22% dry CO₂**. The single line would take in still more air. Even the late line alone would add 808 mL. A condenser cannot remove that air. A suitably rated separate gas path, further separation or a validated closed product recycle needs its own mass and energy balance. Bypassing moisture protection is outside this analysis.

## Falsifier

At the [60% efficiency assumption](../amine/ACCOUNTING.md), the split saves **201.46 J per coupon**, or **110.7 kWh/t** and **$3.32/t** at $30/MWh. That saving covers only **0.775 seconds at 260 W** or an average extra **0.0746 W over 45 minutes** per coupon. The motor rating is a scale comparison. It supplies no measured idle or wet compression power.

Compare whole-cycle grid joules per accepted dry gram at equal final inventories and recovery, including standby, refrigeration, liquid handling, gas cleanup, ballast and switching. Log pressure, temperature, vapor and dry gas on both sides of the pump. If dry purity falls below 99.5%, recovery below 74.5%, or net purchased energy per accepted gram fails to decrease, reject the claimed gain for that assembly. At plant scale, additional annual ownership and operation must also cost less than the measured saving. Neither the ideal work gap nor the coupon time extrapolates to a procurement decision.

Run `python3 -B pump.py` to regenerate [pump.csv](pump.csv) from the project slices and saturation function. No manufacturer curves are redistributed.
