# Global & Real-Load Stress Test of `Basis A Fix50 + pwl_90`

> **Epistemic status:** AI-check modeled LP/MILP simulation only, reusing previously cached public datasets read-only (`0` new network fetches, `0` PJM data). This is **not** metered site billing, a filed utility tariff, a vendor quote, independent human expert review, adoption, or realized emissions abatement. All financial values stay in strictly native currencies ex-tax/ex-VAT (`JPY`, `USD`, `AUD`, `CAD`, `EUR`) with **zero FX conversion or cross-currency pooling**.

## Executive Summary

Does our winning European smooth scarcity tariff — **`Basis A Fix50 + pwl_90`** (`α = 0.50 × R_ref` fixed reservation + `s_t = k × max(0, NL_t − q_90(t−1))` per `MWh`, calibrated strictly causally from year `t−1` VRE residual load) from `SMOOTH_SCARCITY_2022_2025.md` — generalize outside flat European loads?

**Yes on 4 of 4 structural stress tests, with one honest single-year revenue drift exception (`JP Kyushu FY24→25`) that confirms why annual true-up matters:**

1. **Non-EU causal `t−1 → t` & `5CP/1CP/12CP` diagnostics (`JPY`, `USD`, `AUD`, `CAD`):** Across all 7 non-EU grids, `pwl_90` cuts single-hour missed-peak spike exposure by **`172×–351×`** vs `top200_cliff`, **`14×–29×`** vs monthly `NCP_mo`, and **`21×–243×`** vs coincident-peak (`4CP`/`5CP`/`1CP`/`12CP`) charges, while delivering **`0.00%`** revenue leakage into `≤floor` hours (whereas `MISO_12CP_cal` leaks **`8.33%`** — 1 of 12 monthly system peaks falls in a `≤$0` nodal hour at `MEC.ALTW`). In the 4 causal transitions, `SavRet%` is **`100.0%–111.4%`** on `ERCOT HB_WEST`, `AU SA1`, and `AU VIC1`, and **`84.9%`** on `JP Kyushu` (where FY25 peak residual load softened `15,198 → 14,201 MW`, pushing static `pwl_90` revenue to **`82.0%`** of `R_ref`, just outside `85–115%`).
2. **Real metered industrial loads (`VEA_33` 2-shift `LF = 0.410`, `VEA_62` 1-shift `LF = 0.233` vs `Flat LF = 1.000`, `EUR`):** Holding annual demand constant (`8,760 MWh_th/yr = 3,504 MWh_e/yr`), `NCP_mo` and `top200_cliff` punish a 1-shift daytime factory (`VEA_62`) to **`255.0%`** and **`255.3%–262.2%`** of flat baseline `R_ref` (`206.1%–225.1%` and `171.4%–192.6%` post-TES; **`€11.54–€26.35/MWh_th`** and **`€8.79–€23.95/MWh_th`**). **`pwl_90` slashes the passive 1-shift penalty to `106.7%–142.8%` baseline (`60.4%–106.4%` post-TES; `€3.10–€12.52/MWh_th`)** — near parity with flat loads — while matching `top200_cliff` emissions (`−0.07` to `+0.20 pp` on `VEA_62`, i.e., within `0.20 pp`) and delivering **`1.42–8.40 pp` more `CNL%` abatement** than `NCP_mo` (`0.40–10.22 pp` across all 12 `(Grid × Shape)` cases).
3. **Closed-loop bounded annual true-up + rolling `q_90` (`EU 2022→2025`, `±10%` net-load drift):** A static `pwl_90_fixed` calibrated once on 2022 drifts to **`53.7%/78.4%`** under `−10%` cumulative drift and explodes to **`77.3%/198.8%`** under `+10%` cumulative drift. Combining daily trailing-365d `q_90` with an annual bounded slope true-up `k_t = k_{t−1} × clamp(R_var / rev_{t−1}, 0.7, 1.4)` (**`pwl_90_tu+r365`**) converges **all 12** `(drift × grid)` static flat-load revenues to **`94%–113%`** by year 3 (`2024→25`). Neither mechanism alone suffices.
4. **Methodological discovery — dissipative TES cycling on low-LF factories:** All **`24/24`** non-flat `VEA` cases triggered **dissipative simultaneous charge/discharge (`c_t > 0, d_t > 0, e_t = 0`) during positive-price hours** between negative-price troughs (e.g., `FR VEA_33`, `t=2275`, `lp = €96.11/MWh`, `c = 2.3387, d = 2.4408 MW_th`) to dump `5%/cycle` of free heat and empty the `8 MWh_th` tank before the next `−€115/MWh` trough. Replacing the simple negative-price guard with an **exact lazy-cut HiGHS MILP (`c_t · d_t = 0` iteratively)** eliminated all cycling across all 36 cases (`77–421` binary cuts, `max_sim = 0.00e+00`, `max|rebill−opt| = EUR 0.0000`).

---

## Reproduction & Verification

```bash
python3 -u projects/industrial-heat/marginal/smooth_scarcity_global.py > /tmp/rgw_heat/smooth_global/run_output.txt 2>&1
```

- **Script:** `projects/industrial-heat/marginal/smooth_scarcity_global.py`
- **Output log:** `/tmp/rgw_heat/smooth_global/run_output.txt` (`EXIT=0`, `289` raw lines / `143` non-warning lines, `5m39s` wall time; remaining lines are harmless SciPy wrapper `RuntimeWarning`s passing `mip_feasibility_tolerance` verbatim to HiGHS).
- **Plant baseline:** `1.0 MW_th` mean (`8,760 MWh_th/yr`), constant `COP = 2.5` (`3,504 MWh_e/yr`), `95%` TES RTE (`eta_c = eta_d = sqrt(0.95)`), `8.0 MWh_th` TES, `0.80 MW_e` cap for flat loads (`max(0.8, 1.25 × max(demand / 2.5))` for `VEA` shapes). `NL_t = demand − wind − solar` uniformly across all grids.
- **Re-bill & non-cycling checks:** Every `[1a]`/`[1b]` LP achieved `max|rebill−LP| = 0.0000` in native currency and `max_sim = 0.00e+00`. All 36 `[2]` `VEA` cases achieved `max|rebill−opt| = EUR 0.0000` and `max_sim = 0.00e+00`.

---

## 1a. Non-EU Causal `t−1 → t` Transitions (`α = 0.50`)

All adders/thresholds are calibrated strictly on year `t−1` (`FY24` or `CY2024`) and evaluated on year `t` (`FY25` or `CY2025`). `SavRet%` and `CNL%` benchmark against the oracle `top200` peak-hour reference in year `t`. In `[1a]`/`[1b]`, `CNL%` divides `Δe · mef` by `sum(base_e) × mean(mef[p > floor])`.

| Grid (Currency, `R_ref/yr`, tax) | Tariff | Stat% | AllEl% | SavRet% | Saved (native) | CNL% | `≤flr%` | 1hSpk (native) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **JP Kyushu `FY24→25`** (`JPY 10,728,349`, `tax 3,618.18`) | `top200_cliff` | 100.0% | 50.0% | 100.0% | 13,048,678 | +3.07% | 0.00% | 10,728,349 |
| | `roll365_q200` | 100.0% | 50.0% | 100.0% | 13,048,678 | +3.07% | 0.00% | 10,728,349 |
| | **`pwl_90`** | **82.0%** | **50.1%** | **84.9%** | **11,080,427** | **+3.06%** | **0.00%** | **30,580** |
| | `pwl_80` | 87.3% | 52.4% | 86.9% | 11,335,915 | +3.01% | 0.00% | 16,956 |
| | `NCP_mo` | 100.0% | 129.2% | 24.3% | 3,176,011 | +3.00% | 0.00% | 894,029 |
| **ERCOT `HB_WEST 24→25`** (`USD 32,483`, `tax 0.00`) | `top200_cliff` | 100.0% | 74.2% | 100.0% | 55,804 | −3.47% | 0.00% | 32,483 |
| | `roll365_q200` | 100.0% | 74.2% | 100.0% | 55,804 | −3.47% | 0.00% | 32,483 |
| | **`pwl_90`** | **100.4%** | **55.4%** | **111.4%** | **62,160** | **−3.47%** | **0.00%** | **137** |
| | `pwl_80` | 102.0% | 61.9% | 108.3% | 60,455 | −3.46% | 0.00% | 70 |
| | `NCP_mo` | 100.0% | 134.2% | 59.1% | 32,972 | −2.56% | 0.00% | 2,707 |
| | `ERCOT_4CP_cal` | 100.0% | 50.0% | 114.6% | 63,953 | −3.47% | 0.00% | 8,121 |
| **AU `SA1 24→25`** (`AUD 316,074`, `tax 0.00`) | `top200_cliff` | 100.0% | 51.5% | 98.7% | 369,677 | −19.16% | 0.00% | 316,074 |
| | `roll365_q200` | 100.0% | 51.5% | 98.7% | 369,666 | −19.16% | 0.00% | 316,074 |
| | **`pwl_90`** | **105.6%** | **54.8%** | **100.2%** | **375,314** | **−19.14%** | **0.00%** | **1,838** |
| | `pwl_80` | 105.0% | 60.6% | 94.3% | 353,166 | −19.12% | 0.00% | 922 |
| | `NCP_mo` | 100.0% | 117.2% | 27.5% | 103,123 | −9.33% | 0.00% | 26,340 |
| **AU `VIC1 24→25`** (`AUD 71,280`, `tax 0.00`) | `top200_cliff` | 100.0% | 50.0% | 100.0% | 208,406 | −11.42% | 0.00% | 71,280 |
| | `roll365_q200` | 100.0% | 50.0% | 100.0% | 208,406 | −11.42% | 0.00% | 71,280 |
| | **`pwl_90`** | **102.6%** | **51.9%** | **100.0%** | **208,401** | **−11.42%** | **0.00%** | **309** |
| | `pwl_80` | 100.5% | 57.2% | 97.4% | 202,953 | −11.43% | 0.00% | 166 |
| | `NCP_mo` | 100.0% | 147.8% | 66.0% | 137,567 | −11.00% | 0.00% | 5,940 |

**Net-load regime diagnostics (`cal → eval`, MW):**
- `JP Kyushu`: `q90 11,454 → 11,107`, `mean 8,336 → 8,096`, `max 15,198 → 14,201` (explaining the `82.0%` static under-recovery). `FY25` `CNL%` stays `+3.00%..+3.07%` across all tariffs because `RE_LEVY_FY25 = JPY 3,618.18/MWh` keeps `lin_p` above the `0.01 JPY/kWh` (`10.01 JPY/MWh`) floor and `5%` TES losses draw thermal margin (`curt100`).
- `ERCOT`: `q90 49,948 → 49,959`, `mean 34,747 → 34,857`, `max 70,007 → 69,167` (`aedessler_ercot_2024.csv` vs `EIA-930` 2025 closely aligned).
- `AU SA1`: `q90 1,218 → 1,251`, `mean 328 → 226`, `max 2,608 → 2,672`. `AU VIC1`: `q90 5,267 → 5,268`, `mean 3,305 → 2,970`, `max 8,041 → 8,320`.
- **1-hour spike ratios (`pwl_90`):** `JP` `350.83×` vs `cliff` (`29.24×` vs `NCP`); `ERCOT` `237.10×` vs `cliff` (`59.28×` vs `4CP`, `19.76×` vs `NCP`); `SA1` `171.97×` vs `cliff` (`14.33×` vs `NCP`); `VIC1` `230.68×` vs `cliff` (`19.22×` vs `NCP`).
- On a 1-year transition with `200`-hour cliff, `roll365_q200` behaves nearly identically to `top200_cliff` because the single annual peak still triggers the full demand charge.

---

## 1b. Non-EU Within-Year Diagnostics (`5CP` / `1CP` / `12CP`)

No prior-year load cache exists in local scratch for these three grids, so `q_90` and `k` are calibrated within-year (`Stat% = 100.0%` by construction). `CNL%` reflects flat `191.9 kg/MWh` (`ON`) or hourly `CEMS` gas-on-margin (`NYISO`, `MISO`) with zero at `p ≤ 0`, so `5%` TES losses turn `ON` (`+1.43%`) and `NYISO` (`+0.82%`) slightly positive.

| Grid (Currency, `R_ref/yr`) | Tariff | AllEl% | SavRet% | Saved (native) | CNL% | `≤flr%` | 1hSpk (native) |
|---|---|---:|---:|---:|---:|---:|---:|
| **ON IESO 2024** (`CAD 252,034`, `5CP`) | `top200_cliff` | 70.2% | 100.0% | 101,088 | +1.42% | 0.00% | 252,034 |
| | **`pwl_90`** | **60.6%** | **123.5%** | **124,795** | **+1.43%** | **0.00%** | **1,074** |
| | `pwl_80` | 63.5% | 115.9% | 117,124 | +1.44% | 0.00% | 551 |
| | `NCP_mo` | 101.6% | 5.2% | 5,254 | +0.37% | 0.00% | 21,003 |
| | `IESO_5CP_cal` (oracle 5h) | 50.0% | 151.0% | 152,622 | +1.43% | 0.00% | 50,407 |
| **NYISO NYC 2025** (`USD 234,842`, `1CP`) | `top200_cliff` | 72.4% | 100.0% | 117,406 | +0.81% | 0.00% | 234,842 |
| | **`pwl_90`** | **64.9%** | **116.4%** | **136,702** | **+0.82%** | **0.00%** | **965** |
| | `pwl_80` | 68.5% | 108.5% | 127,371 | +0.79% | 0.00% | 605 |
| | `NCP_mo` | 103.8% | 16.1% | 18,948 | +0.40% | 0.00% | 19,570 |
| | `NYISO_1CP_cal` (oracle 1h) | 50.0% | 147.0% | 172,619 | +0.83% | 0.00% | 234,842 |
| **MISO `MEC.ALTW` 2025** (`USD 64,464`, `12CP`) | `top200_cliff` | 64.8% | 100.0% | 69,014 | −2.23% | 0.00% | 64,464 |
| | **`pwl_90`** | **58.6%** | **105.0%** | **72,450** | **−2.08%** | **0.00%** | **252** |
| | `pwl_80` | 66.0% | 97.9% | 67,535 | −1.98% | 0.15% | 131 |
| | `NCP_mo` | 115.3% | 37.9% | 26,158 | −0.15% | 0.00% | 5,372 |
| | `MISO_12CP_cal` (oracle 12h) | 54.2% | 110.8% | 76,490 | −2.24% | **8.33%** | 5,372 |

- **1-hour spike ratios (`pwl_90`):** `ON` `234.67×` vs `cliff` (`46.93×` vs `5CP`, `19.56×` vs `NCP`); `NYISO` `243.36×` vs `cliff`/`1CP` (`20.28×` vs `NCP`); `MISO` `255.81×` vs `cliff` (`21.32×` vs `12CP`/`NCP`).
- Note `IESO_5CP_cal`, `NYISO_1CP_cal`, and `MISO_12CP_cal` assume perfect oracle foresight of exact peak hours; real operators miss peaks and face the `1hSpk` cliff.

---

## 2. Real Metered Industrial Loads (`VEA 2016`, `FR`/`DE-LU`/`ES`/`NL`, `2024→2025`, `EUR`)

All shapes share the exact same annual heat (`8,760 MWh_th`) and electricity (`3,504 MWh_e`, `COP = 2.5`) and fixed reservation (`0.50 × R_ref`). Adders/thresholds are calibrated strictly on 2024 system `NL` for a flat `0.40 MW_e` reference customer. `CNL%` uses `avg_ci` (matching `MULTI_YEAR_ROBUSTNESS.md`). VEA cache SHA-12: `tsv=0e4a6f0394eb`, `master=72dd993fc428`.

| Grid | Shape (`LF`) | Tariff | Base%R | Rev%R | `€/MWh_th` | `Sav€` | PkMW | CNL% | MILP cuts |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `FR` | `Flat` (1.000) | `top200_cliff` | 100.0% | 89.1% | 5.91 | 70,533 | 0.80 | −48.06% | 0 |
| `FR` | `Flat` (1.000) | **`pwl_90`** | **114.7%** | **82.6%** | **5.48** | **82,823** | **0.80** | **−47.86%** | 0 |
| `FR` | `Flat` (1.000) | `NCP_mo` | 100.0% | 139.2% | 9.24 | 37,279 | 0.80 | −45.23% | 0 |
| `FR` | `VEA_33_2sh` (0.410) | `top200_cliff` | 161.2% | 114.5% | 7.60 | 99,038 | 1.22 | −51.02% | 190 |
| `FR` | `VEA_33_2sh` (0.410) | **`pwl_90`** | **128.0%** | **88.4%** | **5.86** | **94,940** | **1.22** | **−50.85%** | 190 |
| `FR` | `VEA_33_2sh` (0.410) | `NCP_mo` | 164.9% | 156.8% | 10.40 | 62,548 | 1.02 | −40.63% | 190 |
| `FR` | `VEA_62_1sh` (0.233) | `top200_cliff` | 262.2% | 192.6% | 12.78 | 100,437 | 2.15 | −42.68% | 377 |
| `FR` | `VEA_62_1sh` (0.233) | **`pwl_90`** | **141.1%** | **106.4%** | **7.06** | **80,483** | **2.15** | **−42.48%** | 377 |
| `FR` | `VEA_62_1sh` (0.233) | `NCP_mo` | 255.0% | 209.8% | 13.92 | 75,450 | 1.54 | −34.08% | 335 |
| `DE-LU` | `Flat` (1.000) | `top200_cliff` | 100.0% | 74.2% | 9.49 | 111,361 | 0.80 | −5.28% | 0 |
| `DE-LU` | `Flat` (1.000) | **`pwl_90`** | **113.0%** | **64.2%** | **8.21** | **137,408** | **0.80** | **−5.27%** | 0 |
| `DE-LU` | `Flat` (1.000) | `NCP_mo` | 100.0% | 129.2% | 16.52 | 36,583 | 0.80 | −4.52% | 0 |
| `DE-LU` | `VEA_33_2sh` (0.410) | `top200_cliff` | 172.0% | 116.6% | 14.90 | 154,572 | 1.22 | −5.24% | 118 |
| `DE-LU` | `VEA_33_2sh` (0.410) | **`pwl_90`** | **145.3%** | **84.1%** | **10.75** | **161,379** | **1.22** | **−5.23%** | 118 |
| `DE-LU` | `VEA_33_2sh` (0.410) | `NCP_mo` | 164.9% | 142.2% | 18.18 | 87,640 | 0.96 | −2.42% | 77 |
| `DE-LU` | `VEA_62_1sh` (0.233) | `top200_cliff` | 262.2% | 187.4% | 23.95 | 161,762 | 2.15 | −5.96% | 139 |
| `DE-LU` | `VEA_62_1sh` (0.233) | **`pwl_90`** | **142.8%** | **97.9%** | **12.52** | **128,513** | **2.15** | **−5.95%** | 139 |
| `DE-LU` | `VEA_62_1sh` (0.233) | `NCP_mo` | 255.0% | 206.1% | 26.35 | 112,688 | 1.50 | −3.69% | 139 |
| `ES` | `Flat` (1.000) | `top200_cliff` | 100.0% | 74.2% | 3.81 | 86,753 | 0.80 | −12.99% | 0 |
| `ES` | `Flat` (1.000) | **`pwl_90`** | **118.0%** | **52.4%** | **2.69** | **104,520** | **0.80** | **−12.96%** | 0 |
| `ES` | `Flat` (1.000) | `NCP_mo` | 100.0% | 145.9% | 7.48 | 53,256 | 0.80 | −12.56% | 0 |
| `ES` | `VEA_33_2sh` (0.410) | `top200_cliff` | 162.3% | 103.7% | 5.32 | 103,452 | 1.22 | −12.90% | 219 |
| `ES` | `VEA_33_2sh` (0.410) | **`pwl_90`** | **133.0%** | **55.4%** | **2.84** | **111,842** | **1.22** | **−12.85%** | 219 |
| `ES` | `VEA_33_2sh` (0.410) | `NCP_mo` | 164.9% | 175.2% | 8.99 | 65,534 | 1.14 | −11.22% | 219 |
| `ES` | `VEA_62_1sh` (0.233) | `top200_cliff` | 255.3% | 171.4% | 8.79 | 101,273 | 2.15 | −11.81% | 421 |
| `ES` | `VEA_62_1sh` (0.233) | **`pwl_90`** | **106.7%** | **60.4%** | **3.10** | **84,343** | **2.15** | **−11.80%** | 421 |
| `ES` | `VEA_62_1sh` (0.233) | `NCP_mo` | 255.0% | 225.1% | 11.54 | 70,084 | 1.60 | −10.38% | 421 |
| `NL` | `Flat` (1.000) | `top200_cliff` | 100.0% | 74.2% | 9.09 | 110,722 | 0.80 | −5.86% | 0 |
| `NL` | `Flat` (1.000) | **`pwl_90`** | **116.2%** | **63.2%** | **7.74** | **140,028** | **0.80** | **−5.95%** | 0 |
| `NL` | `Flat` (1.000) | `NCP_mo` | 100.0% | 131.3% | 16.08 | 37,712 | 0.80 | −5.10% | 0 |
| `NL` | `VEA_33_2sh` (0.410) | `top200_cliff` | 160.9% | 113.6% | 13.92 | 144,046 | 1.22 | −5.02% | 236 |
| `NL` | `VEA_33_2sh` (0.410) | **`pwl_90`** | **135.1%** | **78.0%** | **9.56** | **154,817** | **1.22** | **−5.14%** | 236 |
| `NL` | `VEA_33_2sh` (0.410) | `NCP_mo` | 164.9% | 147.9% | 18.11 | 85,969 | 1.01 | −1.46% | 236 |
| `NL` | `VEA_62_1sh` (0.233) | `top200_cliff` | 262.2% | 179.6% | 22.00 | 167,851 | 2.15 | −8.07% | 361 |
| `NL` | `VEA_62_1sh` (0.233) | **`pwl_90`** | **119.7%** | **85.5%** | **10.47** | **116,416** | **2.15** | **−8.14%** | 361 |
| `NL` | `VEA_62_1sh` (0.233) | `NCP_mo` | 255.0% | 213.8% | 26.19 | 109,100 | 1.54 | −5.42% | 339 |

- **Equity takeaway:** On `VEA_62` (`1-shift`), `top200_cliff` shows higher absolute `Sav€` only because it inflates the baseline bill `2.55×–2.62×`; `pwl_90` delivers `€80,483–€128,513/yr` in savings while charging **`~½`** as much per `MWh_th` (`€3.10–€12.52` vs `€8.79–€23.95` `cliff` and `€11.54–€26.35` `NCP_mo`).
- **Peak import caveat:** Because `pwl_90` is volumetric during `NL > q_90` hours, `PkMW` hits `2.15 MW_e` (`1.25×` unflexible peak) on `VEA_62` during low-`NL` hours vs `1.50–1.60 MW_e` under `NCP_mo`. Local feeder hosting capacity must therefore still be sized for non-scarcity import peaks (or backed by a separate local-feeder reservation fee).
- **Dissipative-cycling fix:** All `24/24` non-flat cases triggered lazy-cut MILP (`77–421` binaries); all `12/12` flat cases needed `0` cuts. Because adding `c_t · d_t = 0` lazily relaxes the full 8,760-binary MILP, achieving `max_sim = 0.00e+00` across all 8,760 hours proves global optimality. (Unchecked positive-price LP scripts on low-LF `VEA` profiles may permit artificial dissipative cycling unless `c_t · d_t = 0` is enforced.)

---

## 3. Closed-Loop Bounded True-Up & Rolling `q_90` (`EU 2022→2025`, `±10%` Drift)

Static flat-load reference-meter revenue (`Stat%` of `R_ref`, `0.40 MW_e`, `α = 0.50`, `min/med/max` across `FR`, `DE-LU`, `ES`, `NL`). `pwl_90_trueup` updates `k_t = k_{t−1} × clamp(R_var / rev_{t−1}, 0.7, 1.4)` annually using only prior-year revenue; `pwl_90_roll365` updates `q_90` daily over trailing `8,760` hours; `pwl_90_tu+r365` combines both. Drift is compounded annually (`−3.45%/yr` or `+3.23%/yr`, reaching `−10%` or `+10%` cumulative by 2025).

| Drift | Mode | `22→23 Stat%` | `23→24 Stat%` | `24→25 Stat%` | All-12 `min/max` |
|---|---|---:|---:|---:|---:|
| `0% (act)` | `pwl_90_fixed` | 68 / 86 / 90 | 68 / 90 / 102 | 70 / 103 / 122 | 67.6 / 121.6% |
| `0% (act)` | `pwl_90_trueup` | 68 / 86 / 90 | 75 / 102 / 116 | 89 / 116 / 118 | 67.8 / 118.3% |
| `0% (act)` | `pwl_90_roll365` | 82 / 95 / 101 | 100 / 107 / 121 | 106 / 108 / 124 | 81.8 / 124.3% |
| `0% (act)` | **`pwl_90_tu+r365`** | **82 / 95 / 101** | **111 / 118 / 120** | **97 / 104 / 106** | **81.8 / 119.8%** |
| `−10% cum` | `pwl_90_fixed` | 61 / 75 / 78 | 57 / 70 / 77 | 54 / 68 / 75 | 53.7 / 78.4% |
| `−10% cum` | `pwl_90_trueup` | 61 / 75 / 78 | 59 / 78 / 88 | 57 / 85 / 99 | 57.3 / 99.2% |
| `−10% cum` | `pwl_90_roll365` | 74 / 87 / 92 | 90 / 97 / 108 | 91 / 95 / 108 | 73.9 / 108.2% |
| `−10% cum` | **`pwl_90_tu+r365`** | **74 / 87 / 92** | **106 / 113 / 119** | **94 / 101 / 102** | **73.9 / 119.4%** |
| `+10% cum` | `pwl_90_fixed` | 77 / 99 / 104 | 85 / 119 / 138 | 110 / 162 / 199 | 77.3 / 198.8% |
| `+10% cum` | `pwl_90_trueup` | 77 / 99 / 104 | 99 / 119 / 131 | 131 / 136 / 146 | 77.3 / 146.0% |
| `+10% cum` | `pwl_90_roll365` | 91 / 102 / 111 | 111 / 118 / 133 | 120 / 123 / 142 | 90.6 / 142.0% |
| `+10% cum` | **`pwl_90_tu+r365`** | **91 / 102 / 111** | **112 / 118 / 125** | **99 / 106 / 113** | **90.6 / 124.6%** |

By year 3 (`2024→25`), **`pwl_90_tu+r365`** lands inside **`94%–113%`** across all 12 `(drift × grid)` scenarios (eliminating both the `53.7%` floor and `198.8%` blowout of `pwl_90_fixed`). Note that this loop updates `k_t` against the *static* flat-load reference meter; in real deployment with fleet-wide TES elasticity (~`50%–65%` `AllEl%` under `Fix50`), utilities would either size `α ≥ 0.60–0.70` or apply the true-up to realized fleet revenue (`rev_{t−1}`).

---

## 4. Exact HiGHS MILP Spot-Checks (`4` Non-EU Currencies, `pwl_90`, `0.8/8`, `COP = 2.5`)

| Grid | `≤flr` bins | Guarded LP | Full MILP | `sim` | `neg_dis` (`MWh_th`) | `guard − MILP` |
|---|---:|---:|---:|---:|---:|---:|
| `JP Kyushu FY25` | 0 | `JPY 39,417,907.64` | `JPY 39,417,907.64` | `0.0e+00` | 0.0 | `−0.00` |
| `ERCOT HB_WEST 25` | 644 | `USD 69,432.95` | `USD 69,385.41` | `0.0e+00` | 30.6 | `+47.54` (`0.07%`) |
| `AU SA1 25` | 2,619 | `AUD 104,268.48` | `AUD 102,972.58` | `0.0e+00` | 248.3 | `+1,295.91` (`1.24%`) |
| `ON IESO 24` | 78 | `CAD 114,312.20` | `CAD 114,312.20` | `0.0e+00` | 0.0 | `+0.00` |

Both positive differences (`+USD 47.54`, `+AUD 1,295.91`) are genuine, non-simultaneous arbitrage: the MILP discharges `TES` (`c_t = 0, d_t > 0`) during a mild early negative-price hour purely to create headroom for a deeper negative-price hour immediately afterward. The guarded LP is therefore slightly conservative (`≤1.24%`) and never manufactures negative-price windfalls.

---

## Limitations & Caveats

- **Emissions proxies:** `ERCOT` uses a stylized `np.where(p ≤ 0, 0, 450)` kg/MWh proxy; `ON IESO` uses `191.9 kg/MWh` when `p > 0`; `NYISO`/`MISO` use hourly `CAMPD CEMS` fleet change rates; `JP` uses `curt100`; `AU` uses `Curt100`. Because of this, `[1a]`/`[1b]` `CNL%` is directional and not comparable across currencies.
- **Data alignment:** `ERCOT` pairs `aedessler_ercot_2024.csv` with `EIA-930` 2025 (closely matched: `mean 34,747 → 34,857 MW`, `q90 49,948 → 49,959 MW`); `AU SA1` `SAPN` weekday energy hours use `AEST` timestamps from `nem_cache.npz` without the 30-minute `ACST`/DST offset (`<0.5%` effect on `R_ref`); `ON IESO 2024` reflects pre-MRP `HOEP` pricing and uses `demand − wind − solar` (excluding nuclear baseload) for cross-grid `NL` consistency.
- **Load proxy:** `VEA 2016` German electricity meter profiles (`VEA_33`, `VEA_62`) are normalized to `8,760 MWh_th/yr` as proxies for industrial thermal demand shapes; real process heat exhibits batch inertia, turn-down limits, and temperature-dependent `COP`.
- **Single-node / zonal `NL`:** `pwl_90` uses system/zone-wide residual load and does **not** price local distribution-feeder congestion (which can be addressed via a separate feeder reservation fee or nodal adder).
- **No dynamic-elasticity true-up test:** Section 3 validates closed-loop `k_t` + `roll365` convergence on static `0.40 MW_e` meters; testing realized fleet-wide TES elasticity rebound under high adoption remains future work.
