# Ammonia Synthesis Thermochemistry & Electrochemical Limits (`NH₃` / `Li-NRR` / Plasma)

> **Epistemic label:** Exact CODATA/NIST 298.15 K formation properties, Kirchhoff–Gillespie–Beattie high-pressure equilibrium (`nh3_synthesis.py`, Smith–Van Ness `T⁻²` ideal-gas `Cp` corrected; outputs [`results/nh3_thermo.csv`](results/nh3_thermo.csv), [`results/nh3_pathways.csv`](results/nh3_pathways.csv), [`results/linrr_frontier.csv`](results/linrr_frontier.csv)), and modeled greenfield TEA (`9%` WACC, `25 yr`, `$50/MWh` zero-EF power, `$5/GJ` gas, `$3.5/GJ` coal, zero byproduct credits).

## 1. Fundamental Constants & Exact Faraday Floors (`1.000 t NH₃ = 0.82245 t N`)

- **Synthesis reaction:** $\tfrac{1}{2}\text{N}_2 + \tfrac{3}{2}\text{H}_2 \rightleftharpoons \text{NH}_3\,(g)$ — $\Delta H^\circ_{298} = -45.94\,\text{kJ/mol}$, $\Delta G^\circ_{298} = -16.45\,\text{kJ/mol}$.
- **Lower heating value:** $\text{LHV}(\text{NH}_3) = 18.602\,\text{MJ/kg} = \mathbf{5.167\,\text{MWh/t NH}_3}$.
- **Stoichiometric $\text{H}_2$:** `177.55 kg H₂/t NH₃` (`180.22 kg/t` with `1.5%` industrial purge/makeup).
- **Direct electrochemical NRR** ($\text{N}_2 + 1.5\,\text{H}_2\text{O}_{(l)} \to \text{NH}_3 + 0.75\,\text{O}_2$, $3e^-$):
  - Faraday charge: **`4,721.20 kAh/t NH₃`**.
  - Reversible potential $E_{\text{rev}} = \mathbf{1.1720\,\text{V}}$; thermoneutral $E_{\text{tn}} = \mathbf{1.3225\,\text{V}}$.
- **Li-mediated NRR (`Li-NRR`) thermodynamic floor** ($\text{Li}^+/\text{Li} = -3.05\,\text{V}$ vs. SHE + OER $+1.2288\,\text{V}$):
  - Minimum full-cell voltage: $E_{\min} = \mathbf{4.2788\,\text{V}}$ → **`20.20 MWh/t NH₃`** (**maximum LHV efficiency `25.6%`** even at `FE = 100%` and zero overpotential!). *(IUPAC `-3.040 V` shifts floor trivially to `20.15 MWh/t`.)*

## 2. Gillespie–Beattie High-Pressure Haber–Bosch Equilibrium ([`results/nh3_thermo.csv`](results/nh3_thermo.csv))

| $T$ (°C) | 100 bar ($K_\phi$ / $X_{\text{eq}}$ / $y_{\text{NH}_3}$) | 200 bar ($K_\phi$ / $X_{\text{eq}}$ / $y_{\text{NH}_3}$) | 300 bar ($K_\phi$ / $X_{\text{eq}}$ / $y_{\text{NH}_3}$) |
|---:|---:|---:|---:|
| **400 °C** | 0.919 / 41.7% / 26.3% | 0.845 / 56.2% / 39.1% | 0.777 / 64.4% / 47.5% |
| **450 °C** | 0.925 / 29.3% / 17.2% | 0.856 / 43.8% / 28.1% | 0.792 / 52.9% / 36.0% |
| **500 °C** | 0.930 / 20.0% / 11.1% | 0.865 / 32.7% / 19.5% | 0.805 / 41.7% / 26.4% |

*(Uses exact Smith, Van Ness & Abbott `Cp(NH₃) = 29.75 + 25.11×10⁻³ T − 1.55×10⁵ T⁻² J/(mol·K)` and 2-parameter `K_φ` fit; within ~`0.5–1.0 pp` of Larson & Dodge 1923 measurements across `400–500 °C, 100–300 atm`.)*

## 3. Pathway Comparison (`$50/MWh` Firm Zero-EF Power, `9%` WACC, `25 yr`)

From [`results/nh3_pathways.csv`](results/nh3_pathways.csv):

| Pathway | Elec (MWh/t) | Fuel (GJ/t) | LHV eff. | Direct CO₂ (t/t) | Cost ($/t NH₃) | Cost ($/t N) |
|---|---:|---:|---:|---:|---:|---:|
| `SMR_HB` *(gas $5/GJ)* | 0.15 | 28.5 | 64.1% | 1.90 | **$294.0** | $357.5 |
| `COAL_HB` *(coal $3.5/GJ)* | 0.25 | 38.0 | 47.8% | 4.00 | **$361.5** | $439.5 |
| `GREEN_HB_2026` *(51.5 kWh/kg)* | 10.07 | 0.0 | 51.3% | 0.00 | $752.2 | $914.6 |
| `GREEN_HB_2035` *(47.5 kWh/kg)* | **9.35** | 0.0 | **55.3%** | 0.00 | **$631.8** | **$768.2** |
| `LI_NRR_THERMO_FLOOR` *(4.28 V, 100%)* | 20.20 | 0.0 | **25.6%** | 0.00 | $1,289.0 | $1,567.3 |
| `LI_NRR_OPERATING` *(4.80 V, 85%)* | 26.66 | 0.0 | 19.4% | 0.00 | $1,672.7 | $2,033.9 |
| `PLASMA_NOX_OPT_1P5` *(1.5 MJ/mol N)* | 24.47 | 0.0 | 21.1% | 0.00 | $1,456.5 | $1,771.0 |
| `PLASMA_NOX_2P5` *(2.5 MJ/mol N)* | 40.78 | 0.0 | 12.7% | 0.00 | $2,272.1 | $2,762.6 |

## 4. Inverse-Design Direct-NRR Frontier ([`results/linrr_frontier.csv`](results/linrr_frontier.csv))

Sweeping `V_cell ∈ [1.40, 4.80] V` × `FE ∈ [50%, 95%]` against **`GREEN_HB_2035` (`9.35 MWh/t NH₃`)**:
- **Only `3 / 28` combinations beat `GREEN_HB_2035` on energy**, requiring **non-Li aqueous/solid-state direct NRR operating at `V_cell ≤ 1.80 V` and `FE ≥ 95%`** (`8.95 MWh/t`; exact minimum FE at `1.80 V` to tie `9.35 MWh/t` is `90.9%`).
- **Li-NRR paired with water oxidation is thermodynamically locked out of bulk fertilizer competition** (`20.20 MWh/t` minimum vs. `9.35 MWh/t` Green HB) unless paired with an alternate low-potential anode reaction.
- **Non-thermal plasma $\text{NO}_x$** remains `2.6–4.4×` more energy-intensive than `GREEN_HB_2035` (`24.5–40.8 MWh/t`).
