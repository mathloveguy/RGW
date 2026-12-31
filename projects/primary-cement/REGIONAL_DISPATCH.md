# Regional Renewable-Coupled Dispatch LP for Electrochemical Cement

> **Epistemic label:** 43 exact HiGHS capacity-expansion LP solves (`cement_dispatch_lp.py`, output [`results/cement_dispatch_lp.csv`](results/cement_dispatch_lp.csv)) driven by real **2023 and 5-year 2021–2025 Open-Meteo ERA5 hourly solar and 100 m wind profiles** (reusing the persistent SHA-256 cached JSONs at `workspace/agy/nitrogen_cycle/weather_cache/`, `9/9` verified, converted uniformly with zero per-site fudge factors: PV `GHI/1000 × 0.88`, IEC Class III `135 m` hub wind curve with 10% wake/availability loss). Zero byproduct credits; max itemized cost identity error **`$0.0000/t`** across all 43 solves.

## Why Dry `Ca(OH)₂` / `Mg(OH)₂` Silo Buffering Matters

Unlike rotary kilns that must run hot continuously (`P_min ≈ 0.70–0.80`), ambient electrochemical pH-swing cement produces dry `Ca(OH)₂` or `Mg(OH)₂` powder that can be buffered in standard concrete silos (`$120/t_cap` overnight, `$0.0844/kWh_eq` on `1,422 kWh/t` `WOLL`; annualized `$13.18/(t_cap·yr)` = `$0.00927/kWh_eq·yr` — costing **`$0.38–$1.51/t cement`**, or **`~1,400–2,500×` cheaper overnight / `~1,900–3,200×` cheaper annualized** than Li-ion batteries!).

## 2026 & 2035 Islanded Solar + Wind + BESS + Silo Optimization (`SILO_FLEX`, `dt_h = 6`)

All figures are **zero-credit, zero-CO₂-price, 2025 USD/t cement** (`9%` plant WACC, `8%` RE/BESS WACC):

| Site | 2026 `WOLL` ($/t) | 2035 `WOLL` ($/t) | 2035 `BASALT_SLAG` ($/t) | 2035 `MG_CARB` ($/t) | 2035 `WOLL` CF | Silo (d) | Eff. LCOE ($/MWh) | Curt. (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **West Texas** | **$245.66** | **$200.15** | **$210.23** | **$206.75** | 0.773 | 16.7 | **$43.98** | 11.4% |
| **Bahia** | $285.01 | $215.89 | $229.68 | $229.32 | **0.909** | 11.2 | $61.00 | 9.3% |
| **Pilbara** | $271.38 | $216.67 | $230.30 | $227.75 | 0.734 | 11.9 | $53.69 | 9.4% |
| **Gujarat** | $270.96 | $219.04 | $232.84 | $229.31 | 0.685 | **36.9** | $51.79 | 12.6% |
| **Odisha** | $303.04 | $231.19 | $247.94 | $245.83 | 0.713 | 12.2 | $62.66 | 8.0% |
| **Pohang** | $303.33 | $240.44 | $259.07 | $257.44 | 0.653 | 10.5 | $65.36 | 10.5% |
| **Sweden SE1** | $333.00 | $261.26 | $284.47 | $286.17 | 0.706 | 24.0 | $83.14 | 15.2% |

*(Note: Odisha and Bahia built `0 MW` wind under the uniform 2023 ERA5 `135 m` curve because standalone wind CF was `0.066–0.077` [`$198–$231/MWh` vs PV `$30–$36/MWh`]; Gujarat used `36.9–41.7 d` silo storage across 2026–2035 to bridge the monsoon solar-wind trough!)*

## Silo Storage Ablation & Temporal Resolution Check (`2035 E_SILICATE_WOLL`)

| Site | `NO_SILO_FLEX` ($/t) | `SILO_FLEX` `dt_h=6` ($/t) | **Silo savings ($/t)** | `NO_SILO` BESS (MWh/Mtpy) | `SILO` BESS (MWh/Mtpy) | `SILO_FLEX_2H` `dt_h=2` ($/t) | `6h→2h` Δ |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Pilbara** | $361.99 | $216.67 | **−$145.32** | 4,426 | 825 | $223.20 | +$6.53 (+3.0%) |
| **West Texas** | $350.37 | $200.15 | **−$150.22** | 4,313 | 307 | $202.33 | +$2.18 (+1.1%) |
| **Sweden SE1** | $651.07 | $261.26 | **−$389.81** | 15,638 | 1,485 | $263.31 | +$2.05 (+0.8%) |

## Wave 2 Stress Tests: Matched 5-Year Droughts (`2021–2025`) & Realistic `FE_Ca = 0.75`

| Test | Site | Pathway | `dt_h` | Ref (`$/t`, silo d) | Stress (`$/t`, silo d) | Δ (`$/t`, LCOE `$/MWh`) |
|---|---|---|---:|---:|---:|---:|
| **5-yr drought (`dt_h=12`)** | Pilbara | `E_SILICATE_WOLL` | 12 | `$214.47` (`13.0 d`) | **`$213.17` (`25.1 d`)** | `−$1.30/t` (`$48.72 → $48.23`) |
| **5-yr drought (`dt_h=12`)** | Sweden SE1 | `E_SILICATE_WOLL` | 12 | `$255.79` (`26.3 d`) | **`$256.94` (`52.6 d`)** | `+$1.15/t` (`$80.99 → $82.22`) |
| **5-yr drought (`dt_h=12`)** | Pilbara | `MG_SILICATE_CARBONATE` | 12 | — | **`$222.34` (`26.0 d`)** | LCOE `$47.56/MWh` |
| **5-yr drought (`dt_h=12`)** | Sweden SE1 | `MG_SILICATE_CARBONATE` | 12 | — | **`$281.04` (`52.0 d`)** | LCOE `$81.77/MWh` |
| **`FE_Ca = 0.75` (`1,842.2 kWh/t`)** | Pilbara | `E_SILICATE_WOLL` | 6 | `$216.67` (`11.9 d`) | **`$238.70` (`11.6 d`)** | **`+$22.03/t`** (`+10.2%`) |
| **`FE_Ca = 0.75` (`1,842.2 kWh/t`)** | West Texas | `E_SILICATE_WOLL` | 6 | `$200.15` (`16.7 d`) | **`$218.56` (`17.2 d`)** | **`+$18.41/t`** (`+9.2%`) |
| **`FE_Ca = 0.75` (`1,842.2 kWh/t`)** | Sweden SE1 | `E_SILICATE_WOLL` | 6 | `$261.26` (`24.0 d`) | **`$296.12` (`23.3 d`)** | **`+$34.86/t`** (`+13.3%`) |

Multi-year weather variability **doubles required dry silo storage** (`13.0 → 25.1 d` Pilbara; `26.3 → 52.6 d` Sweden SE1) yet changes total cement cost by **`≤$1.30/t`** (`±0.6%`) when matched at `dt_h = 12` — proving inter-seasonal smoothing costs virtually nothing in concrete silos. Realistic `FE_Ca = 0.75` (parasitic proton crossover / buffering) adds **`+$18.41–$34.86/t`** (`+9.2–13.3%`).

## Key Insights & Limitations
1. **Concrete silos eliminate 81–93% of battery capacity** (`15,638 → 1,485 MWh/Mtpy` in Sweden SE1; `4,313 → 307 MWh/Mtpy` in West Texas) and slash curtailment from `66.8–72.3%` down to `9.4–15.2%`.
2. **Site selection moves 2035 zero-carbon cement cost by `$61–$79/t`** (`WOLL`: `$61.11/t`, `BASALT_SLAG`: `$74.24/t`, `MG_CARB`: `$79.42/t`; 2026 `WOLL` spread was `$87.34/t`), underscoring the value of shipping clinker-free dry precursor powder or siting near low-cost solar+wind + mafic rock deposits.
3. **2035 islanded dispatch vs. `$71.2/t` OPC:** Even with optimal silo buffering and cheap 2035 renewables (`$43.71–$83.14/MWh` effective LCOE across all 7 sites & pathways), **zero-credit electrochemical cement remains `$200.15–$286.17/t`** (`~2.8–4.0×` OPC), driven by `$46.75–$77.72/t` cell CAPEX, `$63–$82/t` rock/consumables/O&M, and `$62.54–$155.52/t` electricity (`pv+wd+bess`). Reducing stack CAPEX (`$690→$250/(t/yr)`), cutting `V_cell` (`2.8→1.9 V`), and proving low-cost impure mafic rock leaching are essential — **storage alone cannot close the gap to OPC.**
4. **Limitations:** 5 of 7 sites use single-year `2023` (persistent cache at `workspace/agy/nitrogen_cycle/weather_cache/`, `2` sites validated on `2021–2025`), `~30 km` ERA5 spatial smoothing, `NO_SILO_FLEX` forces rigid baseload (`CF=1.0`), double-sided battery wear (`~1.86×` single-side), curtailment counts BESS losses as used, and `dt_h=6` understates BESS sizing by `~30%` vs `dt_h=2` (`825→1,081 MWh/Mtpy` Pilbara, `307→398 MWh/Mtpy` West Texas) while changing total cement cost by only `+0.8%–+3.0%`.
