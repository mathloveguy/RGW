# Does a slower fan rescue the wet cases?

[Paired results](control.csv) · [Solver](feedback.cpp) · [1-minute law](../amine/timeline.hpp) · [No-foresight follow-up](../dispatch/README.md)

**No portable rescue emerged.** In the Daejeon station sequence, at the same 75% charging target, running the slower fan frequently loses more in productivity than it saves in pressure drop. Model A, using the reference resin, goes from 105.25 to 61.40 kg/kg·y. The fixed fan costs less on that design in all five weather histories.

| Hypothetical medium 7258, Daejeon station | Annual product, kg/kg·y | Booked recovery | Partial $/t at the low utility prices |
|---|---:|---:|---:|
| Half the nominal uptake coefficient, fixed fan | 117.74 | 75.12% | 4.45 |
| Same, half fan speed | 62.01 | 75.30% | 5.46 |
| Same, feedback | 77.65 | 75.19% | 5.01 |
| Four times its water uptake, fixed fan | 80.15 | 75.24% | 5.30 |
| Four times its water uptake, feedback | 50.26 | 75.41% | 6.37 |

In the wetter sensitivity in Singapore the fixed fan yields one completed cycle and misses the recovery test. The half-speed policy yields none. Feedback produces ten and reaches 75.00%, but the 0.52 kg/kg·y output costs over $300/t even at the low prices. A 65% charging target restores $4.62/t with 152.18 kg/kg·y, at only 65.15% booked recovery. **That result changes the service.**

## Rules

The original [forecast convention](CALENDAR.md) applies. The feedback arm starts at 65% of rated speed. For the following minute multiply the speed fraction by exp[0.5 × (current minute recovery − target − 0.05)]. Clip that multiplier to [0.8, 1.15] and the resulting speed fraction to [0.30, 1]. Compare fixed full speed, half speed and that policy. The 50% and 65% sensitivity rows use fixed full speed only.

For this specific comparison charge the reference sorbent all modeled heat with **no recovery**, since reference and variable-speed runs share that observable. Apply the original 80% dry sensible credit to all hypothetical runs. Compare policies within a material. The contrast between materials also changes prices and turnaround. The three-pressure setups stay fixed within a case. Keep the distinction between air-side removal and product after purge and lean-inventory drawdown.

With the calendar files prepared, use

```sh
c++ -O3 -std=c++17 feedback.cpp -o "$R/feedback"
"$R/feedback" "$R/seasons" < "$R/card" > laws.csv
python3 -B control.py
```

[One hundred new histories](laws.csv) join 25 fixed-speed histories from the two earlier calculations.
