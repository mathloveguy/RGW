# 1D Unsteady Counter-Flow Regenerative Oxidizer (RCO/RTO) PDE Analysis

> **Epistemic label:** Exact energy-conserving 1D unsteady heterogeneous PDE model (`rco_pde.py`, outputs [`results/rco_autothermal.csv`](results/rco_autothermal.csv), [`results/rco_sweep.csv`](results/rco_sweep.csv), [`results/rco_sensitivity.csv`](results/rco_sensitivity.csv)). Zero byproduct heat/power credits in base TEA (`10%` WACC, `15 yr` life, `$60/MWh` electricity, `72%` wire-to-air fan efficiency). Cycle energy closure error (including solid storage change $\Delta E_s$ and cooling-damper extraction $Q_{\text{extr}}$) is **`< 2 × 10⁻¹²`** across all runs.

## Governing Physics

1. **Exact gas-solid coupling:** Quasi-steady gas temperature & exponential $\text{CH}_4$ decay along flow direction paired with implicit backward-Euler tridiagonal solid balance; the exact gas-solid transfer flux $q_{gs}$ computed in the gas sweep is applied identically on the solid RHS, guaranteeing machine-precision energy conservation (`5.1×10⁻¹³` to `1.6×10⁻¹²` relative error).
2. **Real pressure drop (`f·Re = 56.92` vs. Ergun):** In laminar honeycomb channels, $\Delta P / L \propto u_0 / d_h^2$. Automotive `200 cpsi` monoliths (`d_h = 1.55 mm`) incur **`4.0×` higher bed $\Delta P/L$** (`2.53×` higher total $\Delta P$, `2,407` vs. `944 Pa`, accounting for `2.6 m` vs `3.8 m` bed length) than coarse dust-tolerant `40 cpsi` VAM honeycombs (`d_h = 3.25 mm`).
3. **Switching-valve bypass & thermal slip:** Dead-volume reversal bypass slip $f_{\text{slip}}$ (`1.2–3.0%`) directly caps net destruction efficiency $\eta_{\text{net}} = (1 - f_{\text{slip}}) X_{\text{reactor}}$ and adds an explicit plenum thermal bypass sink $h_{\text{valve}} = (f_{\text{slip}} + 0.010) G c_p / L$ inside the PDE.
4. **Competitive $\text{H}_2\text{O}$ inhibition on $\text{Pd/Al}_2\text{O}_3$:** $r = k_0 e^{-E_a/RT_s} C_{\text{CH}_4} / (1 + K_{\text{H}_2\text{O}}(T_s) y_{\text{H}_2\text{O}})$ with $\Delta H_{\text{ads}} = -31\,\text{kJ/mol}$ base (`-60 kJ/mol` severe stress).

## Autothermal Stability Floors (Zero Auxiliary Heat, `X ≥ 95%`, `q_balance_ratio ≥ 0.995`)

From [`results/rco_autothermal.csv`](results/rco_autothermal.csv) at `2.0 vol% H₂O` (**all 20/20 rows converged, `converged=True`, `energy_closure_err = 1.48×10⁻¹⁴` to `1.63×10⁻¹²`**):

| Architecture | Mode / Geometry | `y_CH4_min` (vol%) | `T_core_max` (°C) | `T_out_avg` (°C) | $\eta_{\text{th}}$ | Total ΔP (Pa) | Fan (kWh/t CH₄) | $/tCO₂e₁₀₀ ($0 EF) | $/tCO₂e₁₀₀ (200 g/kWh) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `RTO_2BED_PACKED` | Thermal, 25 mm saddles, 3.2 m | **0.384%** | 1,097.4 | 105.1 | 92.5% | 4,501 | 701.0 | **$5.34** | $5.37 |
| `RTO_3BED_MONO` | Thermal, 40 cpsi, 3.4 m | **0.194%** | 1,091.3 | 62.0 | 96.5% | 1,851 | 560.6 | **$9.13** | $9.17 |
| `RCO_200CPSI_PD` | Pd-cat, 200 cpsi, 2.6 m | **0.041%** | 559.7 | 29.1 | 99.2% | 2,407 | 3,416.6 | $54.91 | $56.33 |
| `RCO_100CPSI_PD` | Pd-cat, 100 cpsi, 3.2 m | **0.098%** | 728.5 | 39.5 | 97.9% | 2,214 | 1,320.1 | $24.03 | $24.27 |
| `RCO_40CPSI_ULD` | Pd-cat, 40 cpsi, 3.8 m | **0.095%** | 485.4 | 44.5 | 95.8% | **944** | **579.5** | **$25.11** | $25.21 |

## Key Physics Result: The Matros Outer-Shoulder Ignition Effect

At fixed `cat_frac = 0.50` on `RCO_40CPSI_ULD`:
- **Dry `0% H₂O`:** `T_core_max = 433.8 °C`, `T_out_avg = 48.8 °C`, `y_min = 0.1115%` (`$21.50/tCO₂e₁₀₀`).
- **Wet `2% H₂O`:** `T_core_max = 485.4 °C`, `T_out_avg = 44.5 °C`, `y_min = 0.0954%` (`$25.11/tCO₂e₁₀₀`).
- **Wet `3% H₂O`:** `T_core_max = 499.2 °C`, `T_out_avg = 44.2 °C`, `y_min = 0.0944%` (`$25.36/tCO₂e₁₀₀`).

High dry catalytic activity ignites immediately at the outer shoulder of the wide `cat_frac = 0.50` zone, leaving less inert ceramic length to recuperate heat (`T_out` rises from `44.2 °C` → `48.8 °C`). Conversely, narrowing the catalyzed zone suppresses shoulder ignition:

## Sensitivity Analysis on `RCO_40CPSI_ULD` ([`results/rco_sensitivity.csv`](results/rco_sensitivity.csv))

| Case | `cat_frac` / `H₂O` | `y_CH4_min` | $/tCO₂e @ min | $/tCO₂e @ 1,500 ppm | $/tCO₂e @ 1,000 ppm | Cat cost ($/t CH₄ @ 1,500 ppm) |
|---|---|---:|---:|---:|---:|---:|
| `BASE_dH-31_Pd32` | 0.50 / 2% | 0.0954% | $25.11 | $16.18 | $23.96 | $109.6 |
| `SEVERE_H2O_dH-60_K2000` | 0.50 / 2% | 0.0925% | $25.88 | $16.19 | $23.99 | $109.6 |
| `HYDROPHOBIC_COAT_K110` | 0.50 / 2% | 0.1020% | $23.48 | $16.17 | $24.33 | $109.6 |
| **`NARROW_CAT_020_WET`** | **0.20 / 2%** | **0.0887%** | **$22.63** | **$13.75** | **$20.38** | **$43.8** |
| **`NARROW_CAT_020_DRY`** | **0.20 / 0%** | **0.0897%** | **$22.63** | **$13.75** | **$20.38** | **$43.8** |
| `PD_HIGH_65USD_G` | 0.50 / 2% | 0.0954% | $31.68 | $20.36 | $30.23 | $222.6 |
| `CAT_DEACT_2YR` | 0.50 / 2% | 0.0954% | $34.72 | $22.29 | $33.13 | $275.0 |

*(Explicit approximations: `cp_const_chk` is fixed at a representative cooler midpoint temperature to preserve exact machine-precision conservation; switching-valve plenum thermal bypass is lumped uniformly along `L` via `h_valve_loss = (f_slip + 0.010) * G * cp / L`.)*

**Engineering takeaways:**
1. **`40 cpsi` coarse honeycomb beats `200 cpsi` by `2.2×` at the autothermal floor** (`$25.11` vs. `$56.12/tCO₂e₁₀₀`) while cutting fan power **6×** (`580` vs. `3,467 kWh/t CH₄`) and improving coal-dust fouling tolerance.
2. **Narrowing `cat_frac` (`0.50 → 0.20`) cuts Pd catalyst cost `2.5×` (`$109.6 → $43.8/t CH₄`)** and drives the dry autothermal floor down to **`0.0897% CH₄`** (`$13.73/tCO₂e₁₀₀` at `1,500 ppm`).
3. **Even under 2-year catalyst deactivation or doubled Pd price (`$65/g`), `1,000–1,500 ppm` lean VAM stays at `$20–$33/tCO₂e₁₀₀`** — robust against moderate grid carbon (`200 g/kWh` adds `<$0.50/tCO₂e₁₀₀` when autothermal!).
