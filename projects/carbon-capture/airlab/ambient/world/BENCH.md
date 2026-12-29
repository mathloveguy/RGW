# The smallest useful physical test

[Decisions](README.md) · [Equilibrium reconstruction](METHOD.md) · [Economic threshold](CUTS.md) · [Gas transfer](PLEAT.md)

No coupon was prepared or tested. Start with one commercial carbonate-form Fiban A1 coupon on a measured dry basis. The first question costs only a fixed-temperature composition change. Proceed to the nine-point or flow test only if its answer would change the decision.

## 1. Does humidity actually couple strongly enough?

Use the [reference pretreatment and mass definition](METHOD.md). A 10 g example makes the predicted signal easy to interpret. At 45 °C and 15% RH, equilibrate with CO₂-free reference gas and then 42 Pa CO₂ at the same humidity and total pressure, about 420 ppm at 100 kPa. Record the reverse change and an empty-holder blank. Integrate gas-phase CO₂ and water independently with temperature, pressure, dew point and flow. Correct every change for communicating gas inventory. For a gravimetric measurement subtract CO₂ uptake from total mass change, including buoyancy and any leachate correction. Carrier identity and preconditioning should match between branches. Repeat in air if initial replication used nitrogen. A persistently drifting or hysteretic endpoint is unresolved.

* The rounded fits plus stable equilibrium require dry loading of at most 1.0648 mol water/kg at 42 Pa. Under the zero-CO₂ GAB fit, at least **117.5 mg water per 10 g** must be displaced. A smaller shift outside uncertainty rejects that combination of fits. A different measured zero-CO₂ loading calls for a direct integral check.
* The proposed response gives about **139 mg** displacement. Under the same carbon and GAB fits, even the favourable $5 pressure-cut screen needs at least **180 mg**. In the example the CO₂ mass gain itself is about 280 mg. Total mass alone has the wrong interpretation.
* Only to test the proposed sharp transition, take a second pair of readings at 53% and 60% RH while maintaining 42 Pa. The [primary completion](METHOD.md) moves from 0.6364 to 0.1707 mol CO₂/kg between them. A missing step rejects this particular completion. A different smooth joint response may still satisfy the integral criterion. In particular the [alternative coupling](WETPATH.md) changes the humidity path. At 80% RH and 5 kPa CO₂, a water loading near 3.79 rather than 7.05 mol/kg at 45 °C would favour that alternative. Check both orders of addition.

## 2. Can any number of pressure cuts pay for the fibre?

Use this option to avoid dependence on extrapolated equilibrium below 42 Pa and above 5 kPa. At 45 °C, log equilibrated inventories on both paths, using the same reference and carrier. Raised CO₂ is a diagnostic backpressure only. It never counts as captured product.

| Constant variable | Sweep | Required loading |
|---|---|---|
| 42 Pa CO₂ | 15, 53, 60, 66, 73, 80% RH | Water, with CO₂ at the first point |
| 80% RH | 42, 140, 460, 1,500, 5,000 Pa CO₂ | CO₂ |

There are nine distinct points. Check reproducibility on reversal before adopting a common equilibrium. Supply simultaneous uncertainty bands in mol/kg that cover the **specified setpoints**, including drift, blank subtraction, calibration, setpoint interpolation and gas inventory. The [synthetic CSV](synthetic.csv) shows the schema. If an unused loading is unavailable, enter a broad physically valid bound on that quantity. Run

    python3 -B certificate.py path/to/your_bands.csv

[The calculator](certificate.py) integrates monotone interval envelopes. It uses right endpoints for upper sums, left endpoints for lower sums, then subtracts the appropriate dry reference rectangle. A negative upper A is inconsistent with the common equilibrium assumptions. An upper A below **0.581678 mol/kg** excludes $5/t for [the stated 45 °C pressure-cut class](CUTS.md). A larger value leaves the question open. This threshold calculation uses no Toth or GAB parameters. Require adequate error bands for the whole grid and a positive margin before acting on the comparison.

[The synthetic demonstration](demo.csv) assumes ±0.010 mol/kg water and ±0.005 mol/kg CO₂ enclosing the reconstructed values. It gives A ≤ 0.55145, only 0.03023 below the threshold. The modelling example therefore does not promise that a real experiment can resolve the issue at nine points. If the bound straddles the cutoff, first refine the interval with the largest product of log width and possible loading rise. A jump close to 53% RH makes that particular reading important.

## 3. Optional test of the cheaper structure

Only if a lower component cost remains useful independently of the $5 target, form 10 g into 1 mm sheets at 0.372 kg/m². Total sheet area is 268.66 cm², for example 20 active sheets 9.5 mm deep and about 141.4 mm wide. Use symmetric outer half channels or account for edge area and add all lines to the measured communicating volume. The model allows **46.1 mL total**, including 3.5 mL of header. Use a rated test fixture and calibrated apparatus. Quantify leakage and blank water holdup before measuring the active coupon.

Compare two open wet ends with one blocked end in the same fixture. At 25 °C, model a periodic 60-minute dry step in 420 ppm dry CO₂ at 13% inlet RH and 100 kPa, followed by 60 minutes of wet withdrawal. Measure purge losses through pumpdown, residual air, peak water and CO₂ fluxes, and the coldest internal temperature. Track the full product fraction separately from any backpressure gas used for calibration. The release experiment must not rely on an external CO₂ feed.

| [Calculated reference](test.csv) | Two wet ends | One wet end |
|---|---:|---:|
| Dry flow and drop | 4.33 L/min, 2.76 Pa | same |
| Wet mouth | 4.70 kPa CO₂, 89.46% RH | same |
| Deepest CO₂ at twice mean flux | 4.980 kPa | 5.820 kPa |
| Deepest RH at twice mean flux | 80.63% | 54.14% |
| Peak/mean flux at 5 kPa limit | 2.14 | 0.58 |

The two-ended calculation leaves just **20 Pa** to the pressure limit. Measure near the deepest point without adding uncounted void volume. A larger pressure drop, liquid blockage, insufficient local RH, excessive peak flux or residual air can invalidate it. The one-ended prediction exceeds the operating limit and is a failure indicator, not an equilibrium forecast. The model's target for the two-ended periodic stroke is **3.403 mmol or 0.150 g of net CO₂**, after 0.093 mmol of gas-space loss, with 2.675 g of net wet water charge. The idealized 80% heat match needs 0.775 W/K per 10 g at a nominal 1.85 K driving temperature. Require simultaneous mass closure, flow, purity, heat, pressure and cycle time. [Bench code](bench.py) independently integrates the transport equation to within 0.02 Pa of its analytic answer. That agreement checks only the calculation.
