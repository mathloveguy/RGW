# Global Dilute-Methane Concentration Ladder & Climate Impact (`2 ppm → 10,000 ppm`)

> **Epistemic label:** Unified synthesis (`global_ch4_ladder.py`) across `rco_sweep.csv`, `bio_sweep.csv`, and `photonic_cl_bounds.csv`. **The photon-only `Cl•` LED lower bound is strictly excluded from real-technology winner selection and MACC totals** (shown only as a separate reference column). Global source bins are modeled estimates anchored to public literature (incl. Gong et al. 2026 cited in [`../global-methane/CHINA.md`](../global-methane/CHINA.md)), NOT measured shaft-by-shaft national audits. Climate trajectories use an idealized 2-box impulse-response ODE (`τ_p = 11.8 yr`, `τ_fast = 4 yr`) — NOT deployment forecasts.

## 1. Engineered Technology Winner Across 4 Orders of Magnitude (`$0 EF` Power, `2025 USD`)

From [`results/concentration_ladder.csv`](results/concentration_ladder.csv):

| CH₄ conc. | Winner (full TEA) | Best $/tCO₂e₁₀₀ ($0 EF) | $/tCO₂e₁₀₀ (200 g/kWh) | $/tCO₂e₂₀ ($0 EF) | Best RCO/RTO ($/t) | Best Bio/TPPB ($/t) | Photon-only `Cl•` bound* |
|---:|---|---:|---:|---:|---:|---:|---:|
| **2 ppm** | `TPPB_PDMS_5GB1C` | $69,509.80 | inf | $23,547.86 | inf | $69,509.80 | *$117.02* |
| **50 ppm** | `TPPB_PDMS_5GB1C` | $2,783.99 | $16,067.78 | $943.13 | inf | $2,783.99 | *$31.80* |
| **200 ppm** | `RCO_100CPSI_PD` | $166.90 | $208.86 | $56.62 | $166.90 | $698.80 | *$29.50* |
| **500 ppm** | `RCO_100CPSI_PD` | $48.96 | $50.22 | $16.61 | $48.96 | $281.76 | *$28.70* |
| **800 ppm** | `RCO_100CPSI_PD` | **$28.82** | $29.11 | $9.78 | $28.82 | $187.50 | — |
| **1,000 ppm** | `RCO_100CPSI_PD` | **$23.60** | $23.83 | $8.01 | $23.60 | $142.75 | — |
| **1,500 ppm** | `RCO_100CPSI_PD` | **$15.76** | $15.86 | $5.35 | $15.76 | $96.41 | — |
| **2,000 ppm** | `RTO_3BED_MONO` | **$8.88** | $8.91 | $3.01 | $8.88 | $73.24 | — |
| **2,500 ppm** | `RTO_3BED_MONO` | **$7.24** | $7.26 | $2.46 | $7.24 | $60.49 | — |
| **3,000 ppm** | `RTO_3BED_MONO` | **$6.09** | $6.11 | $2.07 | $6.09 | $50.07 | — |
| **5,000 ppm** | `RTO_3BED_MONO` | **$3.71** | $3.72 | $1.26 | $3.71 | $31.52 | — |
| **10,000 ppm** | `RTO_3BED_MONO` | **$1.87** | $1.88 | $0.64 | $1.87 | $17.58 | — |

*\*Photon-only `Cl•` bound counts ONLY 365 nm UV LED electricity (excluding vessel CAPEX, Cl₂ reagents, HCl scrubbing, and chlorinated byproduct controls). Never compare directly to full-TEA engineered costs.*

**Crossover rule:** On steady, ducted industrial streams, **regenerative catalytic/thermal oxidation beats forced-flow bioreactors across the entire `200–10,000 ppm` band** (`3.4–13.7×` cheaper!). Forced-flow bioreactors beat RCO only below `~100 ppm` (where both exceed `$1,000/tCO₂e₁₀₀`), confirming that **biological methane removal belongs in zero-CAPEX passive soil/compost covers**, not steel/FRP towers.

## 2. Modeled Global Source-Concentration Bins (China VAM Context)

From [`results/global_source_bins.csv`](results/global_source_bins.csv) (net abatable = `em × capturable_frac × actual winner_eff`):

| Bin ID | Sector / Region | Rep. ppm | Em. (Mt/yr) | Net abatable (Mt/yr) | Best real tech | Best ($/tCO₂e₁₀₀) | Conv. 2-bed RTO ($/t) |
|---|---|---:|---:|---:|---|---:|---:|
| `VAM_CN_RICH` | Coal VAM, China | 5,000 | 0.59 | 0.523 | `RTO_3BED_MONO` | **$3.71** | $4.16 |
| `VAM_CN_MID` | Coal VAM, China | 2,500 | 1.80 | 1.507 | `RTO_3BED_MONO` | **$7.24** | $27.57 |
| `VAM_CN_LEAN` | Coal VAM, China | 1,500 | 3.60 | 3.023 | `RCO_100CPSI_PD` | **$15.76** | $69.48 |
| `VAM_CN_ULEAN` | Coal VAM, China | 800 | 3.99 | 3.154 | `RCO_100CPSI_PD` | **$28.82** | $160.67 |
| `VAM_ROW_RICH` | Coal VAM, RoW | 5,000 | 1.20 | 1.040 | `RTO_3BED_MONO` | **$3.71** | $4.16 |
| `VAM_ROW_MID` | Coal VAM, RoW | 2,500 | 2.00 | 1.674 | `RTO_3BED_MONO` | **$7.24** | $27.57 |
| `VAM_ROW_LEAN` | Coal VAM, RoW | 1,500 | 2.80 | 2.213 | `RCO_100CPSI_PD` | **$15.76** | $69.48 |
| `VAM_ROW_ULEAN` | Coal VAM, RoW | 800 | 2.00 | 1.482 | `RCO_100CPSI_PD` | **$28.82** | $160.67 |
| `LF_HOTSPOT` | Landfill, Global | 5,000 | 5.50 | 3.521 | `RTO_3BED_MONO` | **$3.71** | $4.16 |
| `LF_DIFFUSE_MID` | Landfill, Global | 1,500 | 8.00 | 3.952 | `RCO_100CPSI_PD` | **$15.76** | $69.48 |
| `WW_MANURE_MID` | WW & Manure | 1,500 | 4.50 | 2.668 | `RCO_100CPSI_PD` | **$15.76** | $69.48 |
| `WW_MANURE_LEAN` | WW & Manure | 500 | 5.50 | 2.989 | `RCO_100CPSI_PD` | **$48.96** | $278.09 |
| `BARN_WINTER` | Livestock barns | 200 | 3.50 | 2.594 | `RCO_100CPSI_PD` | $166.90 | $747.02 |
| `BARN_ANNUAL` | Livestock barns | 50 | 11.50 | 5.947 | `TPPB_PDMS_5GB1C` | $2,783.99 | inf |
| `ATMOS_BG` *(ref)* | Atmosphere (AMR) | 2 | 50.00 | 36.965 | `TPPB_PDMS_5GB1C` | $69,509.80 | inf |

**Directly illuminating [`../global-methane/CHINA.md`](../global-methane/CHINA.md):** China's estimated `9.98 Mt/yr` VAM (`Gong et al. 2026`: `14.9 Gm³`) contains only **`0.59 Mt/yr` (`5.9%`)** readily treatable at `$3.71–$4.16/t` by conventional RTOs. Pushing down to `800–1,500 ppm` via monolithic `RCO_100CPSI_PD` unlocks **`8.21 Mt/yr` net (`~82%` of China VAM) at `≤$28.82/tCO₂e₁₀₀`** — cutting cost **`5.6×`** vs. conventional 2-bed packed RTOs (`$160.67/t` at `800 ppm`)! Note that actual Chinese shaft-level concentrations and dust/SO₂ poisoning remain unmeasured — see [Gate 1](LAB_ROADMAP.md).

## 3. Cumulative Marginal Abatement Cost Curve & Idealized Climate / Ozone Co-Benefits

Excluding the hypothetical 50 Mt/yr atmospheric bin ([`results/global_macc_climate.csv`](results/global_macc_climate.csv)):

| Price cap ($/tCO₂e₁₀₀) | Total Mt CH₄/yr | China VAM Mt/yr | Gt CO₂e₁₀₀/yr | Gt CO₂e₂₀/yr | $\Delta T_{2045}$ (°C) | $\Delta T_{2060}$ (°C) | Avoided O₃ deaths/yr* | Avoided crop loss (kt/yr)* |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **≤$10/t** | 8.27 | 2.03 | 0.224 | 0.659 | 0.0071 | 0.0118 | 11,819 | 1,198 |
| **≤$20/t** | 20.12 | 5.05 | 0.544 | 1.605 | 0.0173 | 0.0288 | 28,773 | 2,918 |
| **≤$35/t** | **24.76** | **8.21** | **0.670** | **1.975** | **0.0213** | **0.0354** | **35,403** | **3,590** |
| **≤$50/t** | **27.75** | 8.21 | 0.751 | 2.213 | 0.0239 | 0.0397 | 39,677 | 4,023 |
| **≤$200/t** | **30.34** | 8.21 | 0.821 | 2.420 | 0.0261 | 0.0434 | 43,386 | 4,399 |

*\*UNEP & CCAC Global Methane Assessment (2021) linear factors: `1,430` premature ozone deaths and `145,000 t` staple crops per `1 Mt CH₄/yr` reduced. Idealized physical sensitivities only — not realized reductions.*
