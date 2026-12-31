# Cross-Sector Industrial Flexibility & Seven-Pillar Non-CCS Synthesis (`industrial-flex-synthesis`)

> **Status:** Complete synthesis pillar (`154 / 154` checks passed, `0` failures in [`verify_all.py`](verify_all.py)). Reads verified CSVs directly from ALL 7 audited non-CCS RGW pillars (zero hardcoded duplicates, **zero overlap with `projects/carbon-capture/`**). **All numbers represent modeled technical potential, NOT commercial adoption or realized emissions cuts.**

## 1. Unified 400 MW_avg Multi-Industry Co-Location Hub (`co_location_lp.csv`)

Solves `48` HiGHS LPs (`8` site/window/resolution configs × `6` rows) co-locating **`100 MW_avg` Aluminum (`INERT_TIB2`, rigid `P_min/P_max = 0.75/1.15`) + `100 MW_avg` Ammonia (`P_min = 0.20`, `$800/t` tank) + `100 MW_avg` Cement (`P_min = 0.10`, `$120/t` silo) + `100 MW_avg` Iron (`P_min = 0.10`, `$10/t` plate yard)** on identical 2035 ERA5 solar+wind cost assumptions:

| Site | Window (`dt_h`) | `STANDALONE_SUM` (`$M/yr`, `LCOE`, `curt+loss`) | `COLOCATED_HUB` (`$M/yr`, `LCOE`, `curt+loss`) | **Savings (`$M/yr`, `%`)** | **Curtailment drop** |
|---|---|---|---|---:|---:|
| **Pilbara** | `2023` (`6h`) | $343.76M (`$65.67/MWh`, `26.94%`) | **$300.31M** (`$55.76/MWh`, `11.04%`) | **−$43.45M/yr (−12.6%)** | **−15.9 pp** |
| **West Texas** | `2023` (`6h`) | $317.69M (`$60.49/MWh`, `26.58%`) | **$289.56M** (`$54.01/MWh`, `12.88%`) | **−$28.13M/yr (−8.9%)** | **−13.7 pp** |
| **Gujarat** | `2023` (`6h`) | $314.35M (`$56.50/MWh`, `15.75%`) | **$299.47M** (`$50.80/MWh`, `10.98%`) | **−$14.88M/yr (−4.7%)** | **−4.8 pp** (BESS −34.4%) |
| **Sweden SE1** | `2023` (`6h`) | $574.68M (`$131.85/MWh`, `35.33%`) | **$535.61M** (`$120.89/MWh`, `21.63%`) | **−$39.07M/yr (−6.8%)** | **−13.7 pp** |
| **Pilbara** | `2023` (`12h`) | $340.64M (`$63.54/MWh`, `25.79%`) | **$299.96M** (`$55.64/MWh`, `10.90%`) | **−$40.68M/yr (−11.9%)** | **−14.9 pp** |
| **Sweden SE1** | `2023` (`12h`) | $561.68M (`$128.86/MWh`, `35.55%`) | **$524.14M** (`$117.53/MWh`, `20.78%`) | **−$37.54M/yr (−6.7%)** | **−14.8 pp** |
| **Pilbara** | `2021–2025` (`12h`) | $339.24M (`$63.62/MWh`, `26.16%`) | **$299.93M** (`$55.56/MWh`, `10.47%`) | **−$39.31M/yr (−11.6%)** | **−15.7 pp** |
| **Sweden SE1** | `2021–2025` (`12h`) | $581.38M (`$134.89/MWh`, `40.78%`) | **$535.63M** (`$121.40/MWh`, `31.95%`) | **−$45.75M/yr (−7.9%)** | **−8.8 pp** |

*(Note: Flexible ammonia is modeled conservatively as a single `P_min = 0.20` stage here rather than the 2-stage `0–100%` electrolyzer + `20–100%` HB loop in `nitrogen-cycle/nh3_dispatch_lp.py`.)*

## 2. Seven-Pillar Non-CCS Planetary Recovery Ledger (`2030–2060`, [`results/seven_pillar_ledger.csv`](results/seven_pillar_ledger.csv))

| Pillar | Central Case | Annual SS (`Gt/yr`) | Cum `2030–2060` (`Gt CO₂e`) | Range (low – high) | Climate Metric |
|---|---|---:|---:|---:|---|
| [`primary-iron`](../primary-iron/) | `Moderate_BF_Unlock (65%)` | 1.59 | **37.22** | 10.40 – 51.10 | `0.0167 °C` (`CO₂ TCRE`) |
| [`primary-cement`](../primary-cement/) | `FULL_NON_CCS_STACK` | 1.88 | **42.21** | 21.94 – 42.21 | `0.0190 °C` (`CO₂ TCRE`) |
| [`aviation-saf`](../aviation-saf/) | `FULL_ESAF_DAC` *(CO₂-only)* | 1.16 | **23.75** | 2.41 – 23.75 | `0.0107 °C` (`CO₂ TCRE`) |
| [`maritime-fuels`](../maritime-fuels/) | `E_NH3_0P02_ULTRA_SCR` | 0.95 | **19.50** | 15.88 – 20.40 | `0.0088 °C` (`CO₂e₁₀₀ approx`) |
| [`primary-aluminum`](../primary-aluminum/) | `INERT_TIB2 + e-Bayer` | 0.90 | **18.37** | 12.85 – 18.37 | `0.0083 °C` (`CO₂e₁₀₀ approx`) |
| [`nitrogen-cycle`](../nitrogen-cycle/) | `FULL_COUPLED_STACK` | 0.84 | **17.28** | 9.37 – 17.28 | `0.0078 °C` (`CO₂e₁₀₀ approx`) |
| [`dilute-methane`](../dilute-methane/) | `≤$35/tCO₂e₁₀₀` (`21-yr ramp`) | 0.67 | **13.74** | 13.74 – 15.40 | **`0.0354 °C` 2060** (`CH₄ SLCP`, *excl. from TCRE sum*) |
| **TOTAL (7 non-CCS pillars)** | **Zero CCS/DAC overlap** | **7.98** | **172.07** | **86.59 – 188.51** | **`0.0713 °C` long-lived `TCRE`** *(+`CH₄` SLCP & contrails sep.)* |

## Directory & Reproduction

| File | Role |
|---|---|
| [`co_location_lp.py`](co_location_lp.py) | `48`-row HiGHS LP comparing standalone vs co-located `400 MW_avg` hub on persistent ERA5 weather |
| [`planetary_macc_synthesis.py`](planetary_macc_synthesis.py) | Reads all 7 pillars' verified CSVs into `seven_pillar_ledger.csv` and `seven_pillar_macc.csv` |
| [`verify_all.py`](verify_all.py) | Automated verification suite (**`154 / 154` passed, `0` failures**) |

```bash
python3 projects/industrial-flex-synthesis/planetary_macc_synthesis.py && python3 projects/industrial-flex-synthesis/verify_all.py
```
