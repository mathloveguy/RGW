# The controller helps at an intermediate rate

[Internal plan](HOLDOUT.md) · [All 168 trajectories](travel.csv) · [Annual ledger](annual.csv) · [Paired differences](changes.csv) · [Summary](transfer.csv)

The decision rule uses the CO₂ released during the first fifth of the hot withdrawal. For A that is 180 s. Stay on the 18 kPa line to 540 s only if that early gas contains at least half of the measured uptake. Otherwise change to 3 kPa immediately. There is one final transition to the low line. In the model the ratio is observed exactly. Test the rule with calibrated gas integration and lag compensation before using it to control anything.

## Eight weather records at each rate

The following table compares each policy against 3 kPa throughout, after loss of productivity, using [engineering prices](../amine/ACCOUNTING.md) on the reference resin. Two policies per row use the same weather and rate. Each number is a change in USD per tonne on the eligible matched subset. Positive values favor switching.

| Hot coefficient | Pairs eligible | Fixed 540 s, wins | Fixed median | Adaptive, wins | Adaptive median | Worst adaptive |
|---|---:|---:|---:|---:|---:|---:|
| 0.010 s⁻¹ | 8 / 8 | 8 | 3.43 | 8 | 3.44 | 2.19 |
| 0.003 s⁻¹ | 8 / 8 | 6 | 2.13 | 8 | 1.50 | 0.57 |
| 0.001 s⁻¹ | 6 / 8 | 2 | −0.98 | 4 | 0.09 | −0.58 |

At 0.003 s⁻¹, switching by observation sacrifices some median gain and rescues both Phoenix years. A fixed timer costs an additional $1.62/t and $1.58/t there. For a crossover required to improve all eight at both faster rates, the minimum allowable net addition for the adaptive configuration is just **$5.38/m² of face area** at a 7.5% carrying rate, assuming no additional operating cost. This covers every added valve, line, heat exchanger, buffer and compressor. At the slowest rate both Phoenix years miss recovery even on the single line. A low power draw cannot qualify these runs.

The candidate with low modeled water uptake has less to gain from an extra condenser. At 0.010 s⁻¹ in the half-rate synthetic 7258 case, adaptive switching has a median value of $0.25/t. At 0.003 s⁻¹ it wins in four of eight and the median is just below zero. A fixed 60% interval loses three of eight eligible baselines and is more expensive in the remaining five. **Do not transfer the resin's saving to the inverse-designed material.**

## Interpretation

The eight 8,760-hour records cover Daejeon, Phoenix and Singapore in 2023 and 2025 and London and Delhi in 2023. These are [NASA POWER hourly grid records](https://power.larc.nasa.gov/docs/services/api/temporal/hourly/), not gas measurements. The [input manifest](sources.csv) records the queries and raw digests. Changes in [validation.csv](validation.csv) comprise selection, labeling by zero-based UTC hour and conversion of RH from percent to fraction. Correlated observations and two years at the same city do not constitute independent field tests.

The [solver](travel.cpp) tracks actual attempts. A pause holds inventory. Positive bed conditioning on restart is billed. Every completed off-spec cycle pays for its discharge and loses the product. Accepted gas is charged through 15 MPa and initial inventory drawdown is removed. No partial result is priced after a numerical fault. The short-high counter includes early runs with no positive high flow lasting more than 20% of withdrawal. It cannot alone identify why the valve closed. Peak duties refer to the integration intervals and require the [edge-demand correction](README.md).

Hot energy and cycle duration here still assume isothermal desorption. The [heat-transfer study](../thermal/README.md) tests that assumption separately. The 50% dry sensible recovery and the synthetic assumptions do not follow from the annual control logic. All comparisons exclude the unpriced equipment and losses.

## Rebuild

From this directory with the [material parameter card](../target/CALENDAR.md) in an absolute scratch directory R, run

```sh
c++ -O3 -std=c++17 travel.cpp -o "$R/travel"
python3 -B panel.py "$R/card" > "$R/tasks"
"$R/travel" validation.csv < "$R/tasks" > travel.csv
python3 -B verify.py
```

For an optional refresh, run `python3 -B weather.py "$R/holdout"` using an empty data directory. The supplied series preserve the numerical inputs for reproducibility.
