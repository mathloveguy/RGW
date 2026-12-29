# Can gas transport alone spoil the ten-minute decision?

For a 50 mg sheet with the exact 218 chemistry, the conditional CO₂ shortfall at 567.18 s is **0.60–3.50 µmol** for a 200 µm wall in the design case below. A slower wall therefore needs a transport allowance even if inlet supply looks sufficient. At 100 µm the upper bound falls to 2.01 µmol. [Calculation](virtual.py) · [Cases](synthetic/transfer.csv) · [Decision](README.md)

## Bound at a fixed time

Use the [isothermal slab equations](../compact/TRANSPORT.md) for each face. L is half-thickness in m, h external transfer coefficient in m/s, D effective pore diffusivity in m²/s, ρ dry kg/m³ and ε gas fraction. Take inlet CO₂ b = 0.016513 mol/m³. Allow bulk depletion d₀ between 0 and δ after a synchronized step. Assume empty initial CO₂ inventory, constant properties, monotone local filling of gas and solid, no lateral transfer or temperature gradients, and c ≤ b everywhere.

Write Q for equilibrium uptake at b, y for mean uptake divided by Q and d = 1 − c/b. The Langmuir equilibrium deficit is f(d) = αd/[1 − (1 − α)d], where α = 9.707865665/(9.707865665 + 40.935) at 218. The kinetic model gives y′ = k[1 − y − mean(f)] with k = ln(2)/567.18 per second. Report the fraction lost relative to the ideal point response at T = ln(2)/k as Δ = ½ − y(T).

For a source s, integrating the slab equation twice gives the positive operator

    Gs(x) = ∫₀ᴸ [1/h + min(x,u)/D] s(u) du
    d = d₀ + G(ρ q̇ / b) + G(ε ċ / b).

Let R = ρQ/b. Since mean(d) ≥ R (L/h) y′ and f ≥ αd, we have (1 + kαRL/h)y′ ≤ k(1 − y). Integrating gives

    Δ ≥ 2^[−1/(1 + kαRL/h)] − ½.

The mean and maximum of G1 are S = L/h + L²/(3D) and P = L/h + L²/(2D). Since q̇ ≤ kQ, the first two terms in d have mean ≤ δ + kRS and maximum ≤ Z = min(1, δ + kRP). On that range f(d) ≤ αd/[1 − (1 − α)Z]. The gas storage term contributes at most its size divided by α to f since f′ ≤ 1/α. Its mean integrates to at most εS as gas fills from 0 to at most b. Integrating mean(f) against k exp[−k(T−t)] and using ε ≤ 1 gives

    Δ ≤ ½ α(δ + kRS)/[1 − (1 − α)Z] + kS/α.

Multiply by 118.067 µmol for this specimen. The [table](synthetic/transfer.csv) uses unrounded inputs. At ρ = 220, h = 0.05, D = 2 × 10⁻⁶ and δ = 0.10, the 200 µm upper bound motivates a 3.60 µmol trial budget. Halving D raises the bound to 4.92 µmol. An outlet reading alone cannot bound depletion in every channel.

One independent check uses the [32-cell calculation](../compact/resolution.csv), first row. Take δ = 0, ρ = 550, h = 0.05, 2L = 200 µm and D = 1.549 × 10⁻⁶. Write the upper bound as ½B + H. At any time t the same derivation replaces ½ by 1 − exp(−kt). Thus y(t) ≥ (1−B)[1−exp(−kt)] − H. This and the film bound bracket the half-time at 588.1–698.2 s. The existing finite-volume result is 623.9 s.

**Use the table to design calibration.** The geometry, diffusivity and film values are assumptions. An actual graft may have different kinetics, equilibrium or wet heat release. Rebound the discrepancy over measured parameters, including the alternative responses that could pass, and check it against thickness, flow and wall temperature data. If that cannot be done, withhold the timing decision. A larger upper bound alone cannot establish slow uptake.
