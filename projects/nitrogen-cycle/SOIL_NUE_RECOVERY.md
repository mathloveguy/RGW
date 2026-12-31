# Soil Nitrogen-Use Efficiency (NUE), Pollution Swapping & Planetary Recovery Ledger

> **Epistemic label:** Exact mass-balance cropland biogeochemical model (`soil_nue_model.py`, audit-hardened to IPCC 2019 Vol. 4 Ch. 11 Eq. 11.1, `0.00e+00 Tg N` closure across all 9 scenarios, `n2_and_soil_pool_tg ≥ 33.23 Tg`). Anchored to FAOSTAT / Zhang et al. (2015), Richardson et al. (2023) planetary boundary (`62 Tg N/yr` industrial + intentional BNF), IPCC 2019 Tier 1 (`EF4 = 0.010`, `EF5 = 0.011`), and AR6 WGI Table 7.15 (`GWP₁₀₀(N₂O) = 273`). **Base green-HB premium is linked dynamically to `nh3_dispatch_lp.csv` (`2035 West Texas FLEX_HB_TANK − SMR_HB = +$286.92/t NH₃ = +$348.86/t N`).** **Scope boundary:** Covers global synthetic + cropland soil N (`1.288 Gt CO₂e₁₀₀/yr` baseline); excludes grazed pasture urine/dung, municipal sewage, and nitric/adipic industrial `N₂O`.

## 1. Baseline Cropland Nitrogen Budget (`220.0 Tg N/yr` Input, Fixed `103.0 Tg N/yr` Harvest)

From [`results/soil_crops.csv`](results/soil_crops.csv):

| Crop group | Synth N (Tg) | Manure N (Tg) | BNF N (Tg) | Dep N (Tg) | Total input (Tg) | Harvest N (Tg) | NUE (%) | Surplus (Tg) | `Frac_GASF` | `Frac_LEACH` | `EF1_dir` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Rice** | 18.0 | 5.0 | 2.0 | 3.0 | 28.0 | 10.5 | 37.5 | 17.5 | 0.16 | 0.14 | 0.004 |
| **Wheat** | 22.0 | 5.0 | 1.0 | 3.5 | 31.5 | 13.5 | 42.9 | 18.0 | 0.11 | 0.26 | 0.011 |
| **Maize** | 24.0 | 7.0 | 1.0 | 3.5 | 35.5 | 16.5 | 46.5 | 19.0 | 0.12 | 0.28 | 0.014 |
| **Other crops** *(incl. legumes)* | 46.0 | 13.0 | 56.0 | 10.0 | 125.0 | 62.5 | 50.0 | 62.5 | 0.09 | 0.24 | 0.012 |
| **Global cropland** | **110.0** | **30.0** | **60.0** | **20.0** | **220.0** | **103.0** | **46.82** | **117.0** | — | — | — |

Audit-hardened IPCC 2019 modeling rules:
- **No direct-`N₂O` double counting:** Atmospheric deposition (`dep_n_tg`) is **excluded** from `EF1` direct `N₂O` (already counted via `EF4` indirect `N₂O`), reducing BAU direct `N₂O` to `1.5310 Tg N₂O-N/yr` (`0.657 Gt CO₂e/yr`).
- **Dynamic agricultural redeposition:** `50%` of baseline `20.0 Tg N` deposition scales proportionally with cropland `NH₃` volatilization; `50%` non-agricultural background stays fixed.
- **Matched synthetic-N treatment scope:** Inhibitor and 4R multipliers apply strictly to synthetic N (matching synthetic-N-only additive costs), leaving untreated manure N unchanged.
- **Upstream carbon intensity:** Direct HB (`2.940 t CO₂/t N`) + decarbonizable urea finishing/grid power (`0.30 t CO₂/t N`) + residual logistics/packaging (`0.15 t CO₂/t N`) = `3.39 t CO₂/t N` BAU (`0.15 t CO₂/t N` residual under green HB).

## 2. Intervention Portfolios at Strictly Constant `103.0 Tg N/yr` Harvest

From [`results/soil_interventions.csv`](results/soil_interventions.csv):

| Portfolio | Synth N (Tg) | Dep N (Tg) | NUE (%) | `NH₃` vol (Tg) | `NO₃⁻` leach (Tg) | Total GHG (`Gt CO₂e/yr`) | Avoided (`%`) | PB ratio (vs 62 Tg) | Cost (`$B/yr`) | `$/t CO₂e` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `BAU_BASELINE` | 110.0 | 20.00 | 46.82 | 18.62 | 37.79 | **1.288** | 0.0% | **2.74×** | $0.00 | — |
| `GREEN_HB_ONLY` *(WT `+$286.9/t`)* | 110.0 | 20.00 | 46.82 | **18.62** | **37.79** | 0.932 | 27.6% | **2.74×** | +$38.37 | **+$107.8** |
| `NI_ONLY_SWAP_TRAP` | 110.0 | 21.65 | 46.47 | **21.70 (+16.5%)** | 29.08 | 1.043 | 19.0% | 2.74× | +$5.50 | +$22.4 |
| `DUAL_INHIBITOR` | 110.0 | 16.56 | 47.56 | **12.21 (−34.4%)** | 27.88 (−26.2%) | 0.982 | 23.8% | 2.74× | +$8.80 | +$28.8 |
| `PRECISION_4R_NUE58` | **67.98** | 16.98 | **58.87** | 13.00 | 24.74 | 0.831 | 35.5% | **2.06×** | **−$18.49** | **−$40.5** |
| `FULL_COUPLED_STACK` *(WT `+$286.9/t`)* | **61.50** | 15.16 | **58.30** | **9.61 (−48.4%)** | **20.10 (−46.8%)** | **0.445** | **65.5%** | **2.12×** | **+$5.03** | **+$6.0** |
| `FULL_COUPLED_OPT_200` *(sens `+$200/t`)* | 61.50 | 15.16 | 58.30 | 9.61 | 20.10 | 0.445 | 65.5% | 2.12× | **−$1.46** | **−$1.7** |
| `FULL_COUPLED_FIRM_338` *(sens `+$337.8/t`)* | 61.50 | 15.16 | 58.30 | 9.61 | 20.10 | 0.445 | 65.5% | 2.12× | **+$8.84** | **+$10.5** |
| `FULL_COUPLED_NL_SENS` *(Shcherbak dir.)* | 61.50 | 15.16 | 58.30 | 9.61 | 20.10 | **0.317** | **75.4%** | 2.12× | +$5.03 | **+$5.2** |

### Three Core Physical & Policy Findings

1. **Green Haber–Bosch alone misses 72% of cropland GHG and 100% of soil/ocean N pollution:** Decarbonizing all `110 Tg N/yr` at the modeled 2035 West Texas LP gap (`+$286.92/t NH₃`) costs **`$38.37B/yr` (`$107.8/t CO₂e`)**, cuts only **`27.6%`** (`0.356 Gt/yr`), and leaves `NH₃` (`18.62 Tg`), `NO₃⁻` (`37.79 Tg`), and the `2.74×` planetary boundary untouched.
2. **Single-inhibitor pollution swapping (`NI_ONLY_SWAP_TRAP`):** Even restricted strictly to synthetic N, nitrification inhibitors alone drive **`NH₃` up `+16.5%` (`18.62 → 21.70 Tg N/yr`)**, pushing atmospheric redeposition up to `21.65 Tg` and lowering `NUE` slightly (`46.82 → 46.47%`). Dual inhibitors (`DMPP/DCD + NBPT`) cure the swap (`NH₃ −34.4%`, `NO₃⁻ −26.2%`, `$28.8/t CO₂e`).
3. **4R precision + BNF + dual inhibitors make deep green-N decarbonization nearly free (`−$1.7` to `+$10.5/t CO₂e`):** Cutting synthetic N from `110.0 → 61.5 Tg N/yr` offsets most of the green-`NH₃` premium: **`+$6.0/t CO₂e` (`+$5.03B/yr`)** at the modeled West Texas 2035 gap (`+$286.9/t`), swinging from **`−$1.7/t`** (optimistic `+$200/t`) to **`+$10.5/t`** (firm `$50/MWh` `+$337.8/t`). Total cropland GHG drops **`65.5%` (`75.4%` under Shcherbak-style direct-`N₂O` nonlinearity)**, `NH₃` falls `48.4%`, and `NO₃⁻` leaching falls `46.8%` — while the Richardson et al. (2023) boundary still sits at **`2.12×` (`131.5 / 62 Tg N/yr`)**, requiring deeper BNF/waste-N/dietary shifts to reach `1.0×`.

## 3. Cumulative 2030–2060 Cropland Ledger (31 Years Inclusive, Linear 2030→2050 Ramp)

From [`results/nitrogen_global_ledger.csv`](results/nitrogen_global_ledger.csv) (AR6 `TCRE = 0.00045 °C/Gt CO₂`):

| Scenario | 2030 (`Gt/yr`) | 2050–2060 (`Gt/yr`) | Cumulative 2030–2060 (`Gt CO₂e`) | Avoided vs BAU (`Gt CO₂e`) | Avoided (%) | AR6 TCRE cooling (`°C`) |
|---|---:|---:|---:|---:|---:|---:|
| `BAU_BASELINE` | 1.288 | 1.288 | 39.93 | 0.00 | 0.0% | 0.0000 |
| `GREEN_HB_ONLY` | 1.288 | 0.932 | 32.63 | 7.30 | 18.3% | 0.0033 |
| `DUAL_INHIBITOR` | 1.288 | 0.982 | 33.65 | 6.27 | 15.7% | 0.0028 |
| `PRECISION_4R_NUE58` | 1.288 | 0.831 | 30.56 | 9.37 | 23.5% | 0.0042 |
| `FULL_COUPLED_STACK` | 1.288 | **0.445** | **22.65** | **17.28** | **43.3%** | **0.0078** |

## 4. Limitations & Modeling Caveats

- **Residual pool interpretation:** `n2_and_soil_pool_tg` (`33.23–72.48 Tg N/yr`) aggregates benign `N₂` denitrification plus temporary soil organic N retention/immobilization; under `DUAL_INHIBITOR` it rises `+13.4 Tg` (`59.06 → 72.48 Tg`), implying partial soil-N buildup unless fertilizer rates are adjusted downward (tested in `FULL_COUPLED_STACK`).
- **No adoption friction / regional pH heterogeneity:** Private cost savings from 4R (`−$440/t N` net) do not guarantee spontaneous adoption without extension services, soil labs, and credit access.
- **Scope exclusions:** Excludes grazed pasture `N₂O`, sewage/manure lagoons, nitric/adipic plants, and monetized `PM₂.₅`/`O₃`/eutrophication health damages (omission makes `+$6.0/t CO₂e` conservative relative to full social benefit).
