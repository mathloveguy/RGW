# Open the collection path while the bed heats

[Comparison plan](LOCK.md) · [Periodic screen](grid_summary.csv) · [Refined outputs](center.csv) · [Annual results](CALENDAR.md) · [Pressure selection](../choice/README.md) · [Experiment](../proposal/README.md)

**Replace an abrupt blowdown with a pressure-controlled outlet available during heating.** At the same flow constraint the bed can use more of its allotted time to deliver gas. Start the low-pressure tail when the heating window ends. The proposal changes the order of operations. It allows one configurable vacuum system or two distinct lines if gas inventories and pressures can be kept separate. It makes no claim of novelty or demonstrated performance.

## A direct comparison at fixed pump capacity

At 25 °C, 50% RH, 100 kPa and 420 ppm dry, [reference A](../thermal/README.md) uses 10 g dry, 12 mm depth, 0.072 m/s, 75% air endpoint, 1 kPa cold inert partial pressure and a cased bed. Uniform hot release coefficient 0.010/s at 110 °C. Cap thermal supply at 10 W and effective conductance at 0.30 W/K. Allocate 900 s each to heating, tail and cooling. The heater can continue during the tail. Apply a common **3 L/min hot-vapor limit** at header pressure, before condensation, in addition to a 3 L/(kg s) chamber sweep limit. This is a different controller from the earlier [unconstrained downstream case](../thermal/README.md).

| Simulated periodic result, 0.5 s step | [O · single from heating](time2.csv) | [H · split from heating](time3.csv) | [D · split after heating](time1.csv) |
|---|---:|---:|---:|
| Header during heating | 3 kPa | 18 kPa | Closed |
| Following 900 s | 3 kPa | 3 kPa | 18 for 540 s, then 3 |
| First measured outflow in model | 10.0 s | 101.0 s | 900.5 s |
| CO₂ through heating window | 77.1% | 77.3% | 0% |
| Peak chamber pressure in regeneration, absolute | 46.30 kPa | 18.90 kPa | 91.51 kPa |
| Temperature trough after heating | 109.93 °C | 109.94 °C | 95.98 °C |
| CO₂ out | 0.5061 g | 0.5049 g | 0.5005 g |
| Water out | 0.7091 g | 0.7094 g | 0.7044 g |
| Gas volume at cooled pump inlet | 42.74 L | 8.86 L | 9.10 L |
| Electricity including dense work | 326.74 kWh/t | 219.68 kWh/t | 220.18 kWh/t |
| Gross heat supplied | 9.223 GJ/t | 9.233 GJ/t | 9.290 GJ/t |
| Subtotal, purchased heat | $71.41/t | $68.25/t | $68.53/t |
| Subtotal, electric heat pump at $30/MWh | $77.64/t | $74.49/t | $74.81/t |

The **$3.16/t** opportunity H versus O includes modeled media, face, electricity and gross heat at [engineering rates](../amine/ACCOUNTING.md). H's output is 143.61 kg per kg per year if this one condition repeated. At 0.820 t per m² per year, H versus O permits about $34.5/m² added installation before other expenses. H versus D is a smaller price difference of **$0.28/t**, with much lower peak pressure. Changes in capital, pressure loss and lag can reverse either. Do not subtract both savings from the same baseline.

A 3 kPa single line with **sealed** heating produces only 0.396 g/cycle and a $79.10/t subtotal. Its discharge is starved of time at this flow limit. It is too weak a control for an investment case. Use an early-opening single line. Then test a [retuned pressure](../choice/README.md).

## Why the cap has a unique solution

Use the [finite temperature balance](../thermal/plate.hpp). At trial T and fixed integration step, let λ denote hot swept volume divided by RT per dry kg. The first constraint is chamber sweep. The second is the 5% pressure margin over header pressure p. Cap all withdrawn gas as vapor at pressure p and temperature max(T, cooler temperature), before removing any liquid. For header capacity S in m³/(s kg), impose

    λ P(λ) ≤ S Δt p / [R max(T,T_cool)].

Here P is the unthrottled chamber pressure, λP is withdrawn mol/kg, and R uses kPa m³/(mol K). This conservative quantity caps the gas volume actually presented to the cooled pump. It is not a requirement on its nominal nameplate speed. Real conductance, pressure transients, cooler losses, off-design compression and condensate drainage must be checked. The cap concerns hot extraction only. Size and meter the cold purge separately.

For a fixed temperature let q be the positive partial pressure vector and J the derivative of equilibrium sorption with respect to log partial pressure. For the [modeled potential](../amine/MODEL.md) J is positive semidefinite. The backward step gives the log-pressure derivative matrix B = αJ + (g + λ) diag(q), where α is the implicit relaxation fraction and g the gas-space coefficient. Differentiating at constant stored inventory yields P′ = −qᵀB⁻¹q. Instantaneous Henry inert can be added by a separate nonnegative diagonal term. Since B dominates (g + λ) diag(q),

    −P/(g + λ) ≤ P′ ≤ 0,     d(λP)/dλ ≥ gP/(g + λ) > 0.

This proves uniqueness of the capacity cutoff **at a fixed trial temperature**. The [scalar solve](cap.hpp) shortens the stroke only when the proposed pressure-limited withdrawal exceeds the permitted moles. The temperature solve is separate. A sticky valve or a two-phase chamber falls outside this result.

## Design grid and rebuild

The [504 attempted cycles](grid.csv) represent two materials, two hot rates, nine climates, seven schedules and two throughput limits. Each row seeks a periodic state. At 3 L/min and slow 0.003/s the early split beats the delayed split on A in 9/9 climates, median **$5.35/t**, versus $0.38/t at the faster rate. On hypothetical 7269 at 0.003/s, H beats O in only 3/9 under the $12/MWh all-electric primary metric. A strong finding on one material cannot transfer to another. The labels sealed and delayed keep both outlets closed throughout heating. Open and warm correspond to O and H. A short variant halves only the tail. The long variant keeps high pressure for 20% of the tail as well. Only the first six transfer to the annual panel.

From this directory with absolute temporary directory R, run

```sh
c++ -O3 -std=c++17 ../thermal/bedtest.cpp -o "$R/openbed"
python3 -B set.py | "$R/openbed" - early > start.csv
python3 -B set.py fine | "$R/openbed" - early > refined.csv
python3 -B set.py fine | awk 'NR==1||$1==1||$1==2||$1==3' | "$R/openbed" . early > "$R/arm_check.csv"
python3 -B summary_early.py grid
```

Run the last command only to reprice the supplied data. In the trace, times are seconds after cold purge. Positive W heats the bed. L/min is the cooled inlet, not the upstream volume. In center.csv, hold_min includes the entire thermal turnover.
