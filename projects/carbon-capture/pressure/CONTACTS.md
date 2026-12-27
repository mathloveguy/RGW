# What do the adaptive pressure contacts require of the valves?

[Gas pricing assumptions](SWITCHING.md) · [Header timing](HEADERS.md) · [Calculation](model/pressure_path.py) · [Transfer integrals](results/contact_times.csv) · [Prices](results/contact_costs.csv)

**Hundreds of pressure contacts require a different switching system.** At the reference annual throughput, two common headers would demand 5.51 million full open-close cycles per year from each transfer valve in the zero-return calculation. Four headers would still need 2.75 million. A one-million-cycle qualification test for another duty cannot establish this service life.

This is an interface check on the separate adiabatic transfer model. Hold 24 beds, each with 50.41 m³ active volume, a 1,155.84 s cycle and the same contact fractions. Take the paths from `steps.run` with 0.001 bar terminal head and 0.5 K margin. Treat the twelve material schedules as perfectly pooled with their cut weights and no extra inter-section isolation. This relaxation allows the pressure transfers to coincide with all sensible heat recovery. It cannot establish a joint schedule.

| Hot gas fraction reloaded | Mean contacts | Unavailable per pair | Best header count from 1–8 | Gas switching with no replacements | Renew assemblies at one million cycles |
|---|---:|---:|---:|---:|---:|
| 0 | 237.55 | 0 | 4 | $1.074/t | $4.079/t |
| 0 | 237.55 | 0.5 s | 4 | $1.617/t | $6.359/t |
| 0.23% | 123.38 | 0 | 4 | $0.966/t | $2.503/t |
| 0.23% | 123.38 | 0.5 s | 4 | $1.120/t | $3.035/t |

The prices include the three main gas connections. **Replace** the simpler [switching estimate](SWITCHING.md) with one row. Retain separate charges for shells, utilities, controls beyond local allowances, pressure equipment and any added inventory. Routine maintenance and actuator energy follow the earlier assumptions. Whole-assembly renewal is a stress case. No matched count of leak-free valve cycles was found.

## Hydraulic check

For a receiver charging from L = 0.08359 to H−d mol/kg of gas at fixed free volume, integrated entering volume at the bed face is exactly V ln[(H−d)/L], where V is 68% of packed volume, H = 4.48168 mol/kg and d is the reloaded amount. This gives about **136.5 m³** per bed cycle. For each pair integrate the slower of two nominal limits over positive transferred mass dm.

    dt = max{ R √[(1/ρ_d + 1/ρ_r)/Δp], 1/(30 A ρ_r) } dm

R = 1/B from the [valve flow equation](FLOW.md#remove-the-velocity-limit) with K = 0.5 on each side. Use equal bores on donor and receiver, with zero pressure loss in beds and connecting pipes. At each amount, solve the donor energy equation and recover receiver temperature by conserving their combined gas and solid energy. The residual pressure drives the flow. The highest initial Δp divided by upstream pressure is 3.41% for zero return and 21.84% at 0.23% return. At the latter, low-drop flow is a rough sensitivity. Dropping the pressure term entirely, allowing zero lost time and charging no replacements gives $1.012 and $0.905/t respectively from the velocity constraint alone.

With h shared headers, N modules and period T, allocate hT/N header-seconds per module. Cap this at half the non-sorption interval since each transfer occupies two beds. Deduct unavailable seconds times mean contacts. Minimum parallel branches of each size equal the required transfer integral divided by remaining seconds, rounded up. Two headers with zero return allow **0.405 s per transfer** even before flowing any gas. Half a second of unavailability fails on time alone. There is no working demonstration of synchronized opening, flow and resealing under these conditions.

Run `python3 -B model/pressure_path.py` to price the supplied integrals. To regenerate them with CoolProp 7.2.0, pass the directory containing the adiabatic model's `pair.py`, `steps.py` and `equalize.py` as the first argument and the midpoint count per contact as the second. The supplied count is 32 with quadratic spacing near the terminal gap. Increasing the count to 128 changed the mass-weighted 8, 10 and 12 inch transfer times by under 0.07% at both return fractions in the table.
