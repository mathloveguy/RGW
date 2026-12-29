# More mass in less void space

**The 550 kg/m³ sheet is the better of the two wall designs to test. Keep the compact bed as a control.** At 98 °C, the 220 kg/m³ wall rejected product in two of ten climates. A denser wall cuts the estimated wet void from 9.98 to 3.85 L per dry kilogram before evacuation. In the annual simulation both formerly failing sites now satisfy the release constraint even after allowing a 15% slower adsorption rate. This comparison assumes response 218, including its small water inventory. There is no evidence yet that the proposed resin attains that response at either density.

[Design choice](PLAN.md) · [Transport model](TRANSPORT.md) · [24 trajectories](annual.csv) · [Receiver results](tests.csv) · [Exposure](damage.csv) · [Plant with seal cooling](../service/prices.csv)

## Hold opening and chemical inventory fixed

Keep 3.093 kg of medium per original square metre and the same flow. Use a 200 µm wall, 250 µm slit and six pitches between exchange planes. With 550 kg/m³ material the ideal flow path falls from 31.63 to 12.65 mm, the slit loss from 19.0 to 7.60 Pa and the heat transfer plate requirement from 3.79 to 1.52 m²/kg. The parallel-channel estimate in [geometry.csv](geometry.csv) omits fouling and manifolds. A denser wall raises the peak internal temperature gradient estimate from 2.45 to 6.13 K. Verify pore access, pressure drop and high-temperature response on the same finished sheet.

The [isothermal step](transient.csv) at 25 °C, 80% RH, 100 kPa and 75 nm connected pore radius returns effective factors 0.908 and 0.917 from the 50% and 90% times. Use 0.85 as a sensitivity and 1.00 as a reference. Only the air-side carbon rate is scaled. The pressure schedule remains 24 → 6 kPa, with cold inert endpoint 0.35 kPa. A material whose intrinsic response is too slow for the original 218 target still fails that target even if the process output is usable.

| Annual rate relative to 218 | 2025 locations | Any off-spec release | Worst dry purity | Lowest receiver recovery | Passing both |
|---|---:|---:|---:|---:|---:|
| 1.00 | 10 | 0 | 99.732% | 75.344% | 10 |
| 0.85 | 10 | 0 | 99.720% | 75.208% | 10 |
| 0.50 | 4 | 0 | 99.664% | 74.454% | 3 |

The four last sites are Cairo, Phoenix, Jakarta and Mexico City. Phoenix misses 74.5% before final product conditioning. A follow-up specimen should prioritize a humid, temperature-controlled through-wall transient. A 50% loss in effective rate is capable of reversing the decision.

## Pay for the geometry

Compute within-site cost ratios on jointly passing 2025 heat-pump cases in [service](../service/README.md), with design-loop refrigeration, cold condenser, nominal life and no aging stress.

| 0.85 wall relative to | Sites | Plant case | Gate change, median | Installed capital | Grid consumption |
|---|---:|---|---:|---:|---:|
| 220 kg/m³ wall | 8 | Engineering | −22.64% | −28.57% | −7.49% |
| 220 kg/m³ wall | 8 | Cost-down | −20.62% | −28.92% | −7.54% |
| Compact packing | 10 | Engineering | −2.39% | −3.90% | +1.36% |
| Compact packing | 10 | Cost-down | +6.88% | +11.44% | +1.26% |

The wall advantage depends on the price assigned to compact pressure housings. In the cost-down case the compact bed uses the higher tray filling fraction, negating the wall's advantage. A supplier must price the housing, plates and seals per installed kilogram and provide the actual cyclic leak budget. The earlier [equipment prices](prices.csv) and [paired comparison](comparison.csv) omit seal service. They preserve the change in estimates.

Run `python3 film.py` for geometry and step results and `python3 annual_test.py annual.csv` for postprocessing. To run the annual model again, pass a fresh CSV path instead of the checkpoint. Compare against [lift](../lift/README.md) and regenerate [service](../service/README.md) after replacing an input.
