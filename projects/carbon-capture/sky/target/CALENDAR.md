# What the low-price case requires outdoors

[Inverse design](README.md) · [Calendar data](field_target.csv) · [Controller without foresight](../dispatch/README.md) · [Power supply](SUPPLY.md)

The nine-condition price used an artificial calendar. Here the **same** hypothetical medium 7258 sees [outdoor weather in chronological order](../climate/README.md) with dry CO₂ fixed at 420 ppm. The calendar is real, the medium is theoretical and the power contract is hypothetical.

## Fixed settings and carbon accounting

Keep an 8 mm bed at 0.05699 m/s. Change the hot setpoint and terminal pressure with the last air temperature using the [reciprocal-temperature law](README.md). Three total pressure levels follow a geometric progression to 101.325 kPa. The thermal turnaround takes 30 min, including cooling. Use the stretch account in [ACCOUNTING](../amine/ACCOUNTING.md), including a credit for 80% of dry sensible heat. There is no claim this recovery is available in 30 min. During adsorption the 28 axial cells see updated feed each hour at a 10 s integration step. The inlet changes with water content and pressure.

The initial lean carbon is 0.75715 mol/kg. Each cycle carries its terminal inventory forward. With P product, F feed, A gas taken up, V purge loss and ΔS the change in stored carbon over the calendar, check A = P + V + ΔS. Credit P + min(0, ΔS) only, in mol/kg. Keep missing and excluded hours in the denominator. Multiply 2024 product by (8760/8784) × 0.90 for annual kg/kg. Gas quality is based on **the complete combined dry discharge** of each accepted cycle. Water conditioning and contaminants are outside that check.

**The scheduling assumption matters.** [pilot.cpp](pilot.cpp) can inspect the next six hours and prospective desorption before committing. At a downward crossing it keeps the last valid contact point, subject to the stopping rules in [traverse](../amine/timeline.hpp). Require at least 15 min exposure. On a predicted failure it skips the rest of the start hour without consuming air, work or inventory. Its recovery applies only to accepted air. The cross-check in [dispatch](../dispatch/LOCK.md) charges physical attempts and discards off-spec output.

## Half-rate calendar

Each entry applies the nominal capacity and the slower of the two kinetic scenarios. The broad window includes 5–45 °C and 5–95% RH. The narrow window includes 15–35 °C and 20–80% RH. Both involve extrapolation. The target is 75% on charging. The screening floor for booked product divided by exposed CO₂ is 74.5%.

| Weather, broad window | Cycles | CO₂ kg/kg·y | Recovery | $30/MWh, $1/GJ | $12/MWh, $0.40/GJ |
|---|---:|---:|---:|---:|---:|
| Daejeon, grid | 2,581 | 89.76 | 75.21% | $9.63 | $4.91 |
| Daejeon, station | 3,366 | 117.74 | 75.12% | $9.11 | $4.45 |
| Phoenix, grid | 4,604 | 143.10 | 75.01% | $8.92 | $4.23 |
| Phoenix, station | 4,802 | 153.78 | 75.05% | $8.83 | $4.15 |
| Singapore, grid | 3,758 | 167.01 | 75.07% | $8.66 | $4.03 |

All dollar entries are **partial USD per tonne captured**. They include an allowance for the work to reach 15 MPa, dry medium and face area. At the Daejeon station the arithmetic is

    154.459 kWh/t × $0.012 + 3.133 GJ/t × $0.40
      + $0.510/t medium + $0.836/t face = $4.453/t

The unpriced balance would have just $0.547/t, or $7.30 per actual t/y at a 7.5% carrying rate if every unpriced operating cost were zero. The components include a 5-year $0.30/kg charge of active medium and a $5/m² face. Neither has a vendor quote. Price pressure equipment, recovery exchangers, dryers, standby, instrumentation, replacement, financing and all other missing services. This does not establish a full $5 capture cost or $5 permanent removal.

## Falsification by perturbation

* Limit operation to the narrower window in Daejeon station weather and the low-utility subtotal becomes **$5.59**. Ask for an 80% target in the broad window and it becomes **$7.31**, with 4,029 declined starts.
* The [yearly totals](card_year.csv) use stress 0 for nominal, 1 for half rate, 2 for half rate with four times as much water capacity, 3 for the benchmark water capacity and benchmark uptake speed, and 4 for half rate and a 25% carbon capacity loss. All retain the synthetic CO₂ isotherm shape. These are distinct perturbations, without statistical weights.
* Daejeon station low-utility subtotals under stresses 0 through 4 are $4.35, $4.45, $5.30, $5.30 and $4.83. In Singapore stress 2 admits **one** cycle with 73.30% calendar recovery after inventory correction. This fails the gas screen. Stress 3 admits zero. Treat neither as a usable price.
* For a given calendar, the largest additional feed fraction that can yield no output while preserving service is booked recovery/0.745 − 1. At Phoenix station stress 1 that is only **0.733%**. The few minutes that distinguish a precluded start from an abort can change the decision.

## Reproduction

From this directory with [calendar inputs](../amine/README.md) in a temporary directory R, run

```sh
python3 -B sample_target.py > "$R/card"
c++ -O3 -std=c++17 pilot.cpp -o "$R/pilot"
"$R/pilot" "$R/seasons" "$R/pulses.csv" < "$R/card" > "$R/card_year.csv"
python3 -B supply.py "$R/card_year.csv" "$R/pulses.csv"
```

[35 schedules](card_year.csv) produce 98,497 timed discharges, some in schedules that failed the annual test. Keep this large intermediate locally. Compare the small tables with [field_target.csv](field_target.csv) and [PV.csv](PV.csv).
