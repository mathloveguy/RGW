# Coupled Flexible Green Haber–Bosch Dispatch LP (2026 & 2035)

> **Epistemic label:** Deterministic linear-programming capacity expansion (`nh3_dispatch_lp.py`, **34 HiGHS LPs**, all `optimal`, `identity_err = 0.0`) on real hourly Open-Meteo ERA5 solar and 135 m wind capacity factors ([`data/weather_manifest.csv`](data/weather_manifest.csv), `9/9` SHA-256 verified). Modeled greenfield economics (`2025 USD`, `8%` RE WACC, `9%` plant WACC, `20 yr` electrolyzer life vs. `25 yr` in static `nh3_synthesis.py`, zero byproduct credits).

## 1. Model Formulation & Storage Cost Hierarchy

Normalized to **`1.000 t/h` average `NH₃` output** (`8,760 t NH₃/yr` = `7,204.6 t N/yr`):

- **Stage 1 — Electrolyzer + `H₂` buffer:** `180.22 kg H₂/t NH₃` (`1.5%` purge/makeup). Electrolyzer ramps `0–100%` (`$950/kW`, `51.5 kWh/kg` in 2026; `$400/kW`, `47.5 kWh/kg` in 2035). `H₂` buffer compares **steel pressure tanks (`$600/kg H₂`)** vs. **salt caverns (`$35/kg H₂`)**.
- **Stage 2 — Haber–Bosch + ASU + liquid `NH₃` tank:** `0.79 MWh/t NH₃` (`0.14` ASU + `0.65` compression/loop), CAPEX `$900/(t/yr)` (2026) / `$780/(t/yr)` (2035), FOM `$22/t` / `$20/t`. Compares **flexible loop (`P_min = 0.20`)** vs. **rigid loop (`P_min = 0.85`)**. Refrigerated liquid `NH₃` tank costs **`$800/t_cap`** (**`$0.155/kWh_LHV_eq`**, annualized **`$85.9/(t_cap·yr)`** incl. `$8/t_cap·yr` fixed boil-off/maintenance).
- **Power supply:** Dedicated PV (`$780/$520/kW`), 135 m wind (`$1,450/$1,150/kW`), 4-h Li-ion BESS (`$210/$120/kWh`, `RTE = 86%`, single-side discharge wear `$0.008/$0.004/kWh`).
- **Fossil reference benchmarks (`$0/t CO₂`):** Identical across both scripts: `SMR_HB` = **`$293.99/t NH₃`** (`1.90 t CO₂/t`); `COAL_HB` = **`$361.48/t NH₃`** (`4.00 t CO₂/t`).

## 2. Regional `FLEX_HB_TANK` Results (2023 ERA5, `dt_h = 6`)

From [`results/nh3_dispatch_lp.csv`](results/nh3_dispatch_lp.csv):

| Site | 2026 `$/t NH₃` | 2035 `$/t NH₃` | 2035 `LCOE_eff` (`$/MWh`) | 2035 `EL / HB` CF | `H₂` buf (h) | `NH₃` tank (d) | Curt+loss (%) | `BE_SMR` (`$/t CO₂`) | `BE_COAL` (`$/t CO₂`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **West Texas** | **$883.4** | **$580.9** | $38.56 | 0.635 / 0.791 | 9.4 | 17.8 | 7.9 | **$151.0** | **$54.9** |
| **Pilbara** | $1,002.5 | **$590.6** | $34.11 | 0.388 / 0.858 | 13.6 | 20.1 | 9.5 | **$156.1** | **$57.3** |
| **Bahia** | $1,048.4 | **$596.7** | $32.68 | 0.324 / 0.892 | 12.1 | 13.7 | 6.1 | **$159.3** | **$58.8** |
| **Gujarat** | $1,036.4 | **$634.6** | $36.52 | 0.331 / 0.832 | 10.9 | 15.7 | 5.5 | $179.3 | $68.3 |
| **Odisha** | $1,123.7 | **$657.4** | $40.15 | 0.363 / 0.840 | 13.8 | 15.1 | 5.7 | $191.3 | $74.0 |
| **Pohang** | $1,221.5 | **$768.7** | $51.18 | 0.377 / 0.719 | 11.9 | 16.3 | 6.4 | $249.8 | $101.8 |
| **Sweden SE1** | $1,249.1 | **$827.3** | $54.86 | 0.435 / 0.648 | 33.0 | 21.2 | 4.4 | $280.7 | $116.5 |

In 2035, **West Texas (`$580.9/t`), Pilbara (`$590.6/t`), and Bahia (`$596.7/t`)** all beat the `$631.8/t` firm `$50/MWh` `GREEN_HB_2035` benchmark on standalone off-grid renewables, reaching coal-ammonia parity at **`$54.9–$58.8/t CO₂`** and SMR-ammonia parity at **`$151.0–$159.3/t CO₂`**.

## 3. Structural Ablation: Flexible HB + Liquid `NH₃` Tank vs. Salt Caverns (`2035`)

| Site | `NO_NH3_TANK` (`$/t`) | `RIGID_HB_TANK` (`$/t`) | `FLEX_HB_TANK` (`$/t`) | `RIGID_HB_CAVERN` (`$/t`) | `FLEX_HB_CAVERN` (`$/t`) | Share of total savings captured w/o cavern | Gap vs. `RIGID_CAVERN` |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Pilbara** | $776.6 | $699.0 (`70.7 h H₂`) | **$590.6** (`13.6 h H₂`) | $580.4 | $569.8 | **89.9%** (`$186.0 / $206.8`) | +$10.2/t |
| **West Texas** | $847.8 | $745.9 (`89.7 h H₂`) | **$580.9** (`9.4 h H₂`) | $570.7 | $556.8 | **91.7%** (`$266.9 / $291.0`) | +$10.2/t |
| **Sweden SE1** | $1,214.1 | $1,101.6 (`206.7 h H₂`) | **$827.3** (`33.0 h H₂`) | $792.0 | $755.5 | **84.4%** (`$386.8 / $458.6`) | +$35.3/t |
| **Gujarat** | $744.4 | $678.7 (`30.6 h H₂`) | **$634.6** (`10.9 h H₂`) | $624.6 | $618.8 | **87.4%** (`$109.8 / $125.6`) | +$10.0/t |

**Key design finding (audit-hardened):** Head-to-head, `RIGID_HB_CAVERN` remains `$10.0–$35.3/t` cheaper than `FLEX_HB_TANK` where salt caverns exist. **Where salt caverns are unavailable**, flexible Haber–Bosch (`P_min = 0.20`) paired with cheap refrigerated liquid `NH₃` tanks **captures `84.4–91.7%` of the total `NO_NH3_TANK → FLEX_HB_CAVERN` savings**, collapsing compressed-`H₂` steel tank sizing by `64–90%` (`89.7 → 9.4 h` in West Texas, `70.7 → 13.6 h` in Pilbara, `206.7 → 33.0 h` in Sweden SE1). *(Note: `NO_NH3_TANK` forces `p_hb = 1.0` continuously at constant demand, so `NO_NH3_TANK − FLEX_HB_TANK` measures the **combined** benefit of loop flexibility plus `NH₃` tank storage.)*

## 4. Matched `dt_h = 12` Five-Year Drought Validation (`2021–2025`, `43,824 h` vs. `2023`)

| Site | 1-yr 2023 `dt_h=6` (`$/t`, `NH₃ d`) | 1-yr 2023 `dt_h=12` (`$/t`, `NH₃ d`) | 5-yr `2021–2025` `dt_h=12` (`$/t`, `NH₃ d`) | Apples-to-apples `5yr − 1yr` (`dt_h=12`) | `H₂` buf (`1yr → 5yr`, `12h`) |
|---|---:|---:|---:|---:|---:|
| **Pilbara** | $590.6 (`20.1 d`) | **$563.5** (`24.4 d`) | **$570.8** (`30.7 d`) | **+$7.3/t** (`+6.3 d`) | `13.6 → 13.3 h` |
| **Sweden SE1** | $827.3 (`21.2 d`) | **$819.1** (`21.4 d`) | **$795.9** (`47.5 d`) | **−$23.2/t** (`+26.1 d`) | `33.0 → 36.8 h` |

Matching `dt_h = 12` eliminates the temporal-smoothing confounder identified in audit (`H3`):
- On **Pilbara**, 5-year weather is actually **`+$7.3/t` more expensive** than 2023 (the apparent drop vs. `dt_h = 6` was a `−$27.1/t` block-averaging artifact). Liquid `NH₃` storage expands `+26%` (`24.4 → 30.7 d`).
- On **Sweden SE1**, **higher** 5-year mean wind CF than 2023 (`0.3320 → 0.3617`, `+8.9%`) cuts LCOA by **`−$23.2/t`** even while inter-seasonal wind droughts more than double liquid `NH₃` storage (`21.4 → 47.5 d`). Across both sites, `H₂` steel buffering stays essentially flat — confirming inter-seasonal smoothing lives cheaply in liquid `NH₃` tanks.

## 5. Limitations & Uncertainties

- **Omitted BOP & dynamic physics:** Omits `H₂` compression power (30 bar → 150–350 bar), hourly `NH₃` refrigeration electricity (beyond `$8/t_cap·yr` fixed), electrolyzer minimum load / stack replacement, ramp-rate limits, and catalyst thermal-fatigue cost (deferred to **Gate 2**).
- **Aggregation & single-year coverage:** 5 of 7 sites use single-year `2023` (`dt_h = 6`); `dt_h = 12` slightly smooths intra-day solar peaks (quantified above).
- **No land, water/desalination, grid export, or `NH₃` shipping** costs included.
