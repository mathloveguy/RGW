# Does a finite compressor train erase the comparison?

[Pressure selection](../choice/README.md) · [Wet stage model](stages.hpp) · [Annual replacement costs](offers.csv) · [Paired differences](effects.csv) · [Summary](summary.csv)

**Keep the pressure experiment, but require wet compression maps.** In all sixteen matched A comparisons with the larger-flow single line, adding discrete stages preserves an advantage for H under the chosen efficiencies. It can be as small as $0.60/t. The assumed 72% isentropic efficiency is unverified at these flows. The temperature and suction sensitivities make the idealized year an inadequate pump specification.

## Calculation

Keep each of the [96 annual histories](../choice/qualified.csv) fixed including gas delivery, heat, purge, final compression and rejected attempts. Replace only the regeneration vacuum work from the hot gas cuts up to atmospheric pressure. Model each gas cut and each line separately, avoiding any assumption that the water in one cut can disappear after mixing with a drier stream. A split uses two booster stages from 2 to 12 kPa and two from 12 kPa to 1 atm on A. Gas arriving at 12 kPa uses only the latter pair. Apply the analogous 1.5 and 6 kPa pressures to 7269. A single line uses all four stages. In the six-stage case use groups of three or all six. Stage pressure ratios are equal within a leg.

At each inlet reset temperature to the condenser set point, max(25 °C, ambient + 5 K). Remove excess water above saturation at that pressure, accounting for all retained vapor and assuming zero carbon loss. With dry moles d and saturation pressure pₛ < P, vapor moles cannot exceed d pₛ/(P−pₛ). Apply the [ideal gas compressor relation](https://www.grc.nasa.gov/WWW/k-12/VirtualAero/BottleRocket/airplane/compth508.html) to each stage with inlet kelvin T, total remaining moles n, ratio r and total heat capacity C. Take constant molar heat capacities 40, 34 and 29 J/(mol K) for CO₂, vapor and inert gas. Stage temperature rise and electric work are

    ΔT = T [r^(nR/C) − 1] / 0.72
    E  = C ΔT / 0.92.

The motor efficiency is 92%. Take no energy credit for cooling or compression heat. In the loss case subtract 0.20 kPa at each nominal suction header in a four-stage design. The warm case adds 5 K to those inlet temperatures as well. These sensitivities hold the bed and upstream control fixed, so excursions in actual line flow, cooler duty or pressure drop would require revisiting the upstream design. Real mixing, leakage, drainage, liquid carryover, water activity, suction conductance, startup and stage maps are left for measurement.

## Results

The following are split savings against L, the large single-pressure rival. Each row spans both rates and all eight records. Prices on A are $30/MWh plus $3.50/GJ, those on 7269 are $12/MWh with the original constant temperature lift and low ownership charges. Do not combine the gains with the separate tracked-temperature estimates without rerunning the joint case.

| Bed | Stages and perturbation | Minimum / median USD/t saved | Least added capital covered, $/m² | H peak discharge, °C | Required split isentropic efficiency |
|---|---|---:|---:|---:|---:|
| A | Four | 0.93 / 3.17 | 6.65 | 185 | 57.3% |
| A | Six | 0.60 / 2.52 | 4.31 | 136 | 61.3% |
| A | Four, loss | 1.08 / 3.18 | 7.77 | 186 | 56.0% |
| A | Four, loss and warm | 2.29 / 3.88 | 16.45 | 193 | 47.5% |
| 7269 | Four | 0.15 / 0.26 | 1.17 | 240 | 64.0% |
| 7269 | Six | 0.16 / 0.27 | 1.27 | 169 | 63.2% |

A difference can improve even when both absolute bills get worse. The last column holds the rival at 72% and asks how far H may fall before any pair loses its advantage. If H spends S dollars on these stages at efficiency 0.72 and the current saving is D, the crossover is 0.72 S/(S + D). Work scales inversely with efficiency at fixed inlet states. Excess temperature could invalidate that interpretation well before a cost crossing. Use the temperature as a reason for vendor review, never as an equipment rating or permission to operate.

## Reproduce

Generate the absolute scratch file `$R/chosen` with the [selection commands](../choice/README.md). Run in this folder. The last command alone rescores the archived raw history.

```sh
c++ -O3 -std=c++17 -DINTERCOOL ../thermal/years.cpp -o "$R/intercool"
"$R/intercool" ../relay/validation.csv early choose < "$R/chosen" > intercool.csv
python3 -B intercool.py
```
