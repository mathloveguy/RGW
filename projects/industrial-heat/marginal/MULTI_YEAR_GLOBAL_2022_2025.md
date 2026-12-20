# Multi-Year Global (`2022–2025`) Stress Test: `Basis A Fix50 + pwl_90_tu + r365` Outside Europe

> **Epistemic status:** AI-check modeled HiGHS LP/MILP simulations on public historical `2022–2025` open datasets and published/indicative tariff schedules only — **not** metered site bills, vendor quotes, utility rate-case filings, independent human expert review, adoption forecasts, or realized emissions reductions. All monetary values stay in **strictly native currencies ex-tax/ex-GST/ex-HST/ex-10% consumption tax (`AUD`, `JPY`, `USD`, `CAD`) — zero FX pooling**. **Zero PJM Data Miner data.**

## Executive Summary

Extending [SMOOTH_SCARCITY_2022_2025.md](SMOOTH_SCARCITY_2022_2025.md) and [SMOOTH_SCARCITY_GLOBAL.md](SMOOTH_SCARCITY_GLOBAL.md) outside Europe across **`15` non-European grids** (`35` rolling `t−1 → t` transitions across Australia NEM, Japan JEPX, `NYISO`, `ERCOT`, `ISO-NE`, `CAISO`, and `Ontario IESO`) proves that **`Basis A Fix50 + pwl_90_tu + r365`** (`α = 0.50 × R_ref` fixed reservation + daily-updated rolling 365-day `q_90` ramp + bounded `[0.7, 1.4]` annual true-up) generalizes globally — outperforming fixed-MW cliffs, `NCP_mo`, `1CP`/`4CP`/`5CP`, and `naive_top200 (α = 0)` on **every** structural risk metric:

1. **Zero collapses across `35/35` non-EU rolling transitions (vs `10/35` below `50%` `SavRet` on `top200_cliff_c`):**
   - **`pwl_90_tu+r365`:** `Stat%R` **`77.9% / 100.2% med / 138.7%`** (vs `pwl_90_fixed`: `56.5% / 95.4% / 142.4%`); `SavRet%` **`81.2% / 104.7% med / 184.4%`** (minimum `81.2%` on `CAISO SP15 24→25`; zero collapses!).
   - **`top200_cliff_c` (fixed `t−1` MW threshold):** `SavRet%` plunges to **`−114.2%`** (`ON IESO 22→23`), **`−60.2%`** (`NYISO NORTH 22→23`), **`+16.9%`** (`JP Hokkaido 22→23`), **`+18.0%`** (`AU SA1 22→23`), **`+19.0%`** (`JP Hokkaido 23→24`), **`+19.5%`** (`NYISO NYC 22→23`), **`+26.0%`** (`AU NSW1 22→23`), **`+35.1%`** (`CAISO SP15 24→25`), **`+37.4%`** (`AU QLD1 24→25`), and **`+49.1%`** (`ERCOT HB_HOU 23→24`) — median `92.6%`, `13/35` below `75%`.
   - **`NCP_mo`:** `SavRet%` collapses to **`0.7%–71.8%` (median `28.8%`)**, worst in `CAISO SP15` (`0.7%`), `NYISO NYC` (`1.1%–5.2%`), and `ON IESO` (`2.3%–5.2%`).
   - **Curtailment-signal retention (`CNL_ret%`):** `pwl_90_tu+r365` retains **`99.8%–101.9%`** on `17/18` transitions with negative oracle `CNL` (`91.9%` on near-zero `JP Hokkaido 22→23`: `−0.80%` vs `−0.89%`).
2. **Eliminates catastrophic 1-hour missed-peak spikes and floor leakage (`32/35` at `0.00%`):**
   - `pwl_90_tu+r365` slashes single-hour `0.80 MW_e` spike exposure **`157.0×–397.1×`** vs `top200_cliff_c` (`n = 35`), **`13.1×–33.1×`** vs `NCP_mo`, and **`33.3×–233.9×`** vs `1CP`/`4CP`/`5CP` (`ON 5CP` `33.3×`, `ERCOT 4CP` `48.6×–68.8×`, `NYISO 1CP` `206.2×–233.9×`!).
   - Floor leakage (`≤flr%`) is **`0.00%` on `32/35` transitions** (sole 3 nonzero: `AU NSW1 22→23` `0.21%`, `AU NSW1 23→24` `0.05%`, `ERCOT HB_WEST 23→24` `0.04%`). By contrast, **`ERCOT HB_WEST 23→24` `4CP` hits `25.00%` leakage** (`1` of `4` summer `ERCO` peaks cleared `≤ $0`!).
3. **Cures universal dual-fuel free-riding (`30/30` runs) and bounds `±10%` net-load drift (`24` cells):**
   - Across `15` grids × `2` hybrids (`HP90a` `Const 2.25` proxy & `E-b 2.0/8`), **`naive_t200 (α = 0)`** collects **`0.0%` `R_ref` on `30/30` runs**, while **`Fix50 + pwl_90_tu+r365`** restores **`50.0%–52.8%` `R_ref` on `30/30`**!
   - Under synthetic **`±10%` cumulative net-load drift** across all `8` full 4-year grids (`24` grid-year cells), `pwl_90_fixed` drifts to **`50.2% / 73.6% med / 89.3%`** (`−10%`) and **`75.0% / 133.7% med / 237.5%`** (`+10%`), whereas **`pwl_90_tu+r365` holds `74.4% / 99.3% / 139.8%` (`−10%`) and `80.4% / 106.5% / 138.8%` (`+10%`)**!
4. **Key structural multi-year divergence — `AU NEM` surplus surged `4.5×–4.7×` while `JP Kyushu` *shrank* nearly in half:**
   - Hourly `≤ $0` share across `2022 → 2025` surged in **`AU NSW1` (`2.6% → 12.3%`, `4.7×`)**, **`QLD1` (`4.1% → 18.6%`, `4.5×`)**, `SA1` (`18.6% → 29.9%`), and `VIC1` (`14.4% → 23.7%`).
   - Conversely, **`JP Kyushu` `≤ ¥0.01/kWh` hourly share fell `9.6% → 11.3% → 6.0% → 5.0%`** (`FY22 → FY25`), flipping `Kyushu` `CNL%` monotonically from **`−9.25%` (`FY22→23`) → `−1.40%` (`FY23→24`) → `+5.12%` (`FY24→25`)**! And `Kyushu FY24→25` illustrates an honest **1-year true-up overshoot** (`Stat%R = 77.9%` after `FY23→24` hit `134.5%` and pulled `k_tu` down right before `q_90` fell `11,454 → 11,107 MW`).

---

## 1. Data Provenance, Coverage & SHA-256 Hashes

```bash
python3 -u projects/industrial-heat/marginal/multi_year_global.py > /tmp/rgw_heat/my_global/run_out.txt 2>&1
```

- **Script / log / cache:** [multi_year_global.py](multi_year_global.py), `/tmp/rgw_heat/my_global/run_out.txt` (`237` lines, `EXIT=0`, `1m19s`), compact cache dir `/tmp/rgw_heat/my_global/` (`67 MB` total — raw AEMO zips and EIA-930 CSVs deleted immediately after extraction).
- **Compact archive SHA-12 prefixes (`run_out.txt:4-9`):** `au_2022_2023.npz` **`3a8cb8f378bb`** (`2.6M`), `nyiso_da_2022_2023.npz` **`a891f292f941`** (`140K`), `eia930_2022_2025.npz` **`7f97dcdcd6f6`** (`3.0M`), `caiso_sp15_da_2024_2025.npz` **`e8fa6af9ac66`** (`92K`), `spot_summary_2022.csv` **`2727b29b4815`** (`2.2M`), `spot_summary_2023.csv` **`443b7126f4fb`** (`2.2M`).
- **Source & retention disclosures (zero 403/CAPTCHA bypasses, zero PJM Data Miner):**
  - **`AUD` (`4` grids, `2022–2025`):** AEMO Nemweb MMSDM 5-min→hourly (`au_2022_2023.npz` + `workspace/agy/industrial-heat/au/nem_cache.npz`). Exact `min_p = max_p = 12`, `0` NaNs across all `2022–2023` hours. Consistent `NL = TOTALDEMAND − SS_WIND_UIGF − SS_SOLAR_UIGF` across all `4` years.
  - **`JPY` (`4` areas, `FY2022–FY2025`):** JEPX `spot_summary_{2022..2025}.csv` (`POST _download.php`, floor `10.01 JPY/MWh`); **Kyushu** direct `kyuden.co.jp` (`area_jyukyu_jisseki` FY22–23 interval-start hourly — solar centroid `12.359 / 12.344 JST` verified — + `eria_jukyu` FY24–25); **Hokkaido** direct `hepco.co.jp` `jisseki` zips (`FY22–23`, `17,520 / 17,568` half-hours) + `japanesepower.org` (`FY24–25`); **Kansai** (`kansai-td.co.jp` FY24–25; FY22–23 `403`/unavailable); **Tokyo** (`japanesepower.org` FY24–25; `tepco.co.jp` `403`, not bypassed).
  - **`USD` (`6` grids):** **NYISO** `N.Y.C.` & `NORTH` (`2022–2025`, `mis.nyiso.com` DAM LBMP with exact DST `fold` handling + `EIA-930 NYIS`); **ERCOT** `HB_WEST` & `HB_HOU` (`2023–2025`, `RTMLZHBSPP` 15m→1h + `EIA-930 ERCO`; `2022` absent on public mirror, `ercot.com` `403` not bypassed); **ISO-NE `NEMA`** (`2023–2025`, `iso-ne.com` SMD hourly `xlsx` `RT_LMP` + `EIA-930 ISNE`; `8,760/8,784/8,760` exact rows); **CAISO `SP15`** (`2024–2025`, `oasis.caiso.com` DAM `T = 17,544, nan = 0`, rolling ~39-mo retention starts Oct 2023 + `EIA-930 CISO`). `EIA-930` raw `dem_nan` (`0.01%–0.31%` over `35,064 h`: `ERCO 54`, `NYIS 5`, `ISNE 7`, `CISO 109`) linearly interpolated.
  - **`CAD` (`1` grid, `2022–2024`):** **Ontario `IESO`** `HOEP` + `PUB_Demand` + `PUB_GenOutputbyFuelHourly` XML (`reports-public.ieso.ca`; May–Dec `2025` post-MRP `OZP` not archived >90 d, not fabricated).

### Panel Price, Floor-Share & `q_90` Summary (Native Currencies; Static `2025` `R_ref` Held Fixed)

| Grid (`Cur`) | `R_ref/yr` | Tax | Annual Mean Price (`≤flr%`, `q_90 MW`) |
|---|---:|---:|---|
| `AU SA1` (`AUD`) | `316,074` | `14.5` | `22: 155.9 (18.6%, 1,239)` · `23: 80.1 (26.0%, 1,194)` · `24: 100.1 (25.9%, 1,218)` · `25: 86.7 (29.9%, 1,251)` |
| `AU VIC1` (`AUD`) | `71,280` | `14.5` | `22: 134.1 (14.4%, 5,227)` · `23: 54.8 (23.4%, 4,927)` · `24: 82.1 (22.7%, 5,267)` · `25: 77.9 (23.7%, 5,268)` |
| `AU NSW1` (`AUD`) | `157,462` | `14.5` | `22: 182.7 (2.6%, 8,475)` · `23: 95.9 (5.7%, 8,438)` · `24: 131.0 (6.7%, 8,453)` · `25: 103.3 (12.3%, 8,410)` |
| `AU QLD1` (`AUD`) | `157,462` | `14.5` | `22: 205.1 (4.1%, 6,960)` · `23: 90.7 (12.9%, 7,013)` · `24: 111.5 (13.5%, 7,212)` · `25: 84.9 (18.6%, 7,063)` |
| `JP Kyushu` (`JPY`) | `10,366,202` | `3,618.2` | `FY22: 14,421.2 (9.6%, 10,934)` · `23: 9,138.2 (11.3%, 10,841)` · `24: 10,860.8 (6.0%, 11,454)` · `25: 9,813.9 (5.0%, 11,107)` |
| `JP Hokkaido` (`JPY`) | `10,366,202` | `3,618.2` | `FY22: 21,659.2 (4.0%, 4,044)` · `23: 11,444.9 (3.0%, 3,784)` · `24: 12,642.1 (1.6%, 3,687)` · `25: 11,703.3 (2.3%, 3,688)` |
| `JP Kansai` (`JPY`) | `10,366,202` | `3,618.2` | `FY24: 11,700.1 (3.3%, 19,813)` · `25: 10,649.0 (1.3%, 19,754)` |
| `JP Tokyo` (`JPY`) | `8,286,500` | `3,618.2` | `FY24: 13,657.9 (0.9%, 38,966)` · `25: 12,454.1 (0.5%, 38,957)` |
| `NYISO NYC` (`USD`) | `234,842` | `0.0` | `22: 84.4 (0.0%, 21,150)` · `23: 33.9 (0.0%, 20,138)` · `24: 39.4 (0.0%, 20,635)` · `25: 65.4 (0.0%, 20,597)` |
| `NYISO NORTH` (`USD`) | `67,200` | `0.0` | `22: 47.3 (0.1%, 21,150)` · `23: 24.2 (0.0%, 20,138)` · `24: 32.7 (0.0%, 20,635)` · `25: 56.8 (0.0%, 20,597)` |
| `ERCOT HB_WEST` (`USD`) | `32,483` | `0.0` | `23: 49.4 (8.5%, 53,736)` · `24: 27.4 (10.0%, 49,907)` · `25: 32.9 (7.4%, 49,959)` |
| `ERCOT HB_HOU` (`USD`) | `32,483` | `0.0` | `23: 49.6 (1.5%, 53,736)` · `24: 26.9 (1.8%, 49,907)` · `25: 33.1 (1.7%, 49,959)` |
| `ISO-NE NEMA` (`USD`) | `144,715` | `0.0` | `23: 36.0 (0.4%, 15,462)` · `24: 39.9 (0.3%, 15,910)` · `25: 66.7 (0.8%, 16,013)` |
| `CAISO SP15` (`USD`) | `148,544` | `0.0` | `24: 32.7 (13.4%, 25,835)` · `25: 32.2 (11.2%, 25,316)` |
| `ON IESO` (`CAD`) | `252,034` | `0.0` | `22: 45.0 (4.8%, 17,594)` · `23: 28.6 (2.2%, 17,343)` · `24: 32.2 (0.9%, 17,998)` |

---

## 2. Aggregate Summary Across All `n = 35` Rolling Transitions (`Basis A α = 0.50`, `0.8/8`, `Const COP = 2.5`)

| Tariff Variant | `Stat%R` (`min / med / max`) | `SavRet%` (`min / med / max`) | `1hSpk/MW` Reduction by `pwl_90_tu+r365` |
|---|---:|---:|---|
| **`top200_cliff_c`** (`t−1` MW cliff) | `100.0 / 100.0 / 100.0%` | **`−114.2` / `92.6` / `100.0%`** | **`157.0×–397.1×`** (`n = 35`) |
| **`pwl_90_fixed`** (year-0 frozen) | `56.5 / 95.4 / 142.4%` | `73.1 / 101.0 / 198.7%` | ~same order (static `k`) |
| **`pwl_90_tu+r365`** (rolling + true-up) | **`77.9 / 100.2 / 138.7%`** | **`81.2 / 104.7 / 184.4%`** | **Reference (`1.0×`)** |
| **`NCP_mo`** (monthly peak) | `100.0 / 100.0 / 100.0%` | **`0.7` / `28.8` / `71.8%`** | **`13.1×–33.1×`** |
| **`1CP` / `4CP` / `5CP`** (subset) | `100.0%` | `108.7–162.2%` | **`33.3×–233.9×`** (`ON 5CP 33.3×`, `ERCOT 4CP 48.6×–68.8×`, `NYISO 1CP 206.2×–233.9×`) |

*(Note: `SavRet% > 100%` on `1CP`/`5CP` reflects that dodging `1` or `5` peaks under perfect foresight is easier than dodging `200` hours; on `pwl_90_tu+r365` `ON IESO 23→24`, `Stat%R = 132.7%` elevates baseline flat bill `b0`, pushing `SavRet%` to `184.4%`. `top200_cliff_c` is billed ex-post against actual oracle `top200`.)*

### Representative Transition-Level Comparison (Worst Cliffs, Key Regions & `CP` Checks)

| Grid (`Cur`) | Trans | `cliff` `SavRet%` | `pwl_fixed` `Stat% / SavRet%` | **`pwl_tu+r365` `Stat% / SavRet% / CNL% / <=flr%`** | `NCP_mo` `SavRet%` | `1hSpk/MW` (`cliff` / `tu+r365` / `CP`) |
|---|---|---:|---:|---:|---:|---|
| `AU SA1` (`AUD`) | `22→23` | **`18.0%`** | `94.6% / 102.0%` | **`98.1% / 104.7% / −18.06% / 0.00%`** | `28.8%` | `316,074` / **`1,997`** / — |
| `AU SA1` (`AUD`) | `24→25` | `98.7%` | `106.9% / 101.6%` | `100.1% / 96.4% / −18.66% / 0.00%` | `27.3%` | `316,074` / `1,783` / — |
| `AU VIC1` (`AUD`) | `23→24` | `98.1%` | `115.7% / 109.6%` | **`138.7%`** `/ 116.5% / −18.06% / 0.00%` | `71.8%` | `71,280` / `425` / — |
| `AU NSW1` (`AUD`) | `22→23` | **`26.0%`** | `92.9% / 93.7%` | `91.7% / 92.9% / −14.50% /` **`0.21%`** | `31.8%` | `157,462` / `701` / — |
| `AU QLD1` (`AUD`) | `24→25` | **`37.4%`** | `119.0% / 111.8%` | `86.4% / 91.4% / −17.38% / 0.00%` | `39.1%` | `157,462` / `836` / — |
| `JP Kyushu` (`JPY`) | `22→23` | `64.5%` | `92.9% / 94.3%` | `96.0% / 96.4% / −9.23% / 0.00%` | `30.6%` | `10,366,202` / `46,338` / — |
| `JP Kyushu` (`JPY`) | `23→24` | `98.9%` | `136.0% / 123.1%` | `134.5% / 123.2% / −1.43% / 0.00%` | `29.7%` | `10,366,202` / `51,329` / — |
| `JP Kyushu` (`JPY`) | `24→25` | `100.0%` | `109.3% / 106.1%` | **`77.9%`** `/ 81.8% / +5.10% / 0.00%` | `25.5%` | `10,366,202` / `26,106` / — |
| `JP Hokkaido` (`JPY`) | `22→23` | **`16.9%`** | `62.6% / 73.1%` | `82.1% / 86.5% / −0.80% / 0.00%` | `24.3%` | `10,366,202` / `31,783` / — |
| `JP Hokkaido` (`JPY`) | `23→24` | **`19.0%`** | `56.5% / 77.1%` | `95.1% / 109.3% / +12.68% / 0.00%` | `26.9%` | `10,366,202` / `47,027` / — |
| `JP Kansai` (`JPY`) | `24→25` | `100.0%` | `99.9% / 97.1%` | `96.2% / 94.6% / +11.53% / 0.00%` | `22.4%` | `10,366,202` / `38,691` / — |
| `JP Tokyo` (`JPY`) | `24→25` | `100.0%` | `102.3% / 110.5%` | `101.0% / 109.4% / +3.66% / 0.00%` | `26.3%` | `8,286,500` / `39,774` / — |
| `NYISO NYC` (`USD`) | `22→23` | **`19.5%`** | `80.5% / 84.2%` | `88.4% / 98.9% / +2.32% / 0.00%` | `1.1%` | `234,842` / `1,049` / `234,842` (`1CP`) |
| `NYISO NORTH` (`USD`) | `22→23` | **`−60.2%`** | `80.5% / 87.9%` | `88.4% / 98.9% / +2.20% / 0.00%` | `5.7%` | `67,200` / `300` / `67,200` (`1CP`) |
| `ERCOT HB_WEST` (`USD`) | `23→24` | `59.1%` | `69.6% / 97.4%` | `81.6% / 103.4% / −4.92% /` **`0.04%`** | `63.6%` | `32,483` / **`118`** / `8,121` (`4CP`, **`25.00%`** `≤$0`!) |
| `ERCOT HB_HOU` (`USD`) | `23→24` | **`49.1%`** | `69.6% / 96.6%` | `81.6% / 104.2% / +0.66% / 0.00%` | `58.4%` | `32,483` / `118` / `8,121` (`4CP`) |
| `ISO-NE NEMA` (`USD`) | `24→25` | `99.9%` | `126.0% / 157.0%` | `99.2% / 125.1% / +1.60% / 0.00%` | `18.2%` | `144,715` / `786` / — |
| `CAISO SP15` (`USD`) | `24→25` | **`35.1%`** | `82.1% / 76.0%` | `86.5% /` **`81.2%`** `/ −7.97% / 0.00%` | **`0.7%`** | `148,544` / `610` / — |
| `ON IESO` (`CAD`) | `22→23` | **`−114.2%`** | `95.5% / 127.7%` | `103.0% / 144.2% / +0.09% / 0.00%` | `2.3%` | `252,034` / `1,514` / `50,407` (`5CP`) |
| `ON IESO` (`CAD`) | `23→24` | `88.8%` | `139.8% / 198.7%` | `132.7% /` **`184.4%`** `/ +1.43% / 0.00%` | `5.2%` | `252,034` / `1,512` / `50,407` (`5CP`) |

*(All `35` transitions — incl. `AU` `23→24`/`24→25`, `NYISO` `23→24`/`24→25`, `ERCOT` `24→25`, `ISO-NE` `23→24` — are recorded verbatim in `/tmp/rgw_heat/my_global/run_out.txt`, lines 29–181.)*

---

## 3. Dual-Fuel Free-Riding (`30/30` Runs) & Synthetic `±10%` Net-Load Drift (`24` Cells)

- **Dual-fuel free-riding (latest year per grid, `HP90a` `Const 2.25` proxy & `E-b 2.0/8` `η = 0.99`, `run_out.txt:190-220`):**
  - **`naive_t200 (α = 0)`** collects **`0.0%` `R_ref` on `30/30` runs (`100%`!)** across all `4` currencies (`AUD`, `JPY`, `USD`, `CAD`), even when gas share is as low as **`0.0%`** (`JP Kyushu/Kansai/Tokyo HP90a`, where the `8 MWh_th` tank dodges all `200` peak hours).
  - **`Fix50 + pwl_90_tu+r365 (α = 0.50)`** restores **`50.0%–52.8%` `R_ref` on `30/30` runs** (highest: `JP Hokkaido HP90a` `52.8%`, `NYISO NORTH HP90a` `52.4%`, `JP Kansai HP90a` `51.9%`), shifting gas shares by only **`0.0–2.9 pp`** (largest: `JP Hokkaido HP90a` `0.4% → 3.3%`, `NYISO NYC HP90a` `9.6% → 12.4%`).

| Synthetic Drift (`8` full 4-yr grids = `24` cells) | `pwl_90_fixed` `Stat%R` (`min / med / max`) | **`pwl_90_tu+r365` `Stat%R` (`min / med / max`)** |
|---|---:|---:|
| **`0%` (actual)** | `56.5 / 95.4 / 142.4%` | **`77.9 / 100.2 / 138.7%`** |
| **`−10%` cum** (`−3.45%/yr`) | `50.2 / 73.6 / 89.3%` | **`74.4 / 99.3 / 139.8%`** |
| **`+10%` cum** (`+3.23%/yr`) | `75.0 / 133.7 / 237.5%` | **`80.4 / 106.5 / 138.8%`** |

*(The `8` full 4-year grids are `AU SA1/VIC1/NSW1/QLD1`, `JP Kyushu/Hokkaido`, `NYISO NYC/NORTH`.)*

---

## 4. Solver Verification, Exact MILP Spot-Checks & Honest Caveats

- **Main-panel LP + causality checks (`run_out.txt:236-237`):** Valid hardware causality inequality `c_t ≤ cop · e_t` (with lazy-cut HiGHS MILP armed on all hours) eliminated 100% of dissipative positive-price cycling inside the continuous LP: **`transitions = 35`**, **`lazy_milp_cuts = 0`**, **`max|rebill−opt| = 0.000009`** (`< 1.0` native unit across `AUD/JPY/USD/CAD`), **`max_sim = 0.00e+00`** (`hb/sb < 1e-5`).
- **Standalone exact HiGHS MILP floor-bin spot-checks (`Fix50 + pwl_90_tu+r365`, `run_out.txt:230-234`):**

| Grid (`Cur`, Year) | `≤flr` bins | `guardLP` | Exact `MILP` | Diff (`%`) | `max_sim` |
|---|---:|---:|---:|---:|---:|
| `AU SA1` (`AUD`, `2025`) | `1,593` | `152,510.00` | `152,426.17` | `+83.83 (+0.055%)` | `0.0e+00` |
| `JP Kyushu` (`JPY`, `2025`) | `0`* | `39,434,916.00` | `39,434,916.00` | `+0.00 (+0.000%)` | `0.0e+00` |
| `ERCOT HB_WEST` (`USD`, `2025`) | `644` | `69,492.54` | `69,445.00` | `+47.54 (+0.068%)` | `0.0e+00` |
| `ON IESO` (`CAD`, `2024`) | `78` | `132,260.69` | `132,260.69` | `+0.00 (+0.000%)` | `0.0e+00` |

*\*`0` delivered `≤10.01 JPY/MWh` bins because `FY2025 RE_LEVY_FY25 = ¥3,618.18/MWh` lifts every delivered price positive. The tiny `0.055%–0.068%` conservative `guardLP − MILP` gap in `AU SA1` / `ERCOT HB_WEST` reproduces [AU_NEM.md](AU_NEM.md)'s known distinction: discharging a tank during mild negative prices clears room for deeper negative prices later.*

- **Honest limitations:**
  1. **True-up overshoot:** Undamped `clamp(R_var / rev_{t−1}, 0.7, 1.4)` can overshoot on volatile 1-year swings (e.g., `JP Kyushu FY23→24 134.5% → FY24→25 77.9%`); a tighter band (`[0.85, 1.15]`) or multi-year moving average would reduce variance without removing drift protection.
  2. **Static `2025` `R_ref`, levies, gas & `Const COP`:** Holding `2025` tariffs/taxes fixed isolates *load/price-regime drift* cleanly (not historical bills); dual-fuel `HP90a` uses constant `COP = 2.25` proxy (`CAISO` gas = `$5/MMBtu` = `$21.06/MWh_th` matching [caiso_economics.py](caiso_economics.py); `JP` `Kansai/Hokkaido` use `Kyuden HV` proxy).
  3. **Reduced-form `2022–2023` `mef` proxies:** `AU` uses exact `UIGF − CLEARED` curtailment (`≥ 100 MW` → `0`, else regional `Foss` constant) and `JP Kyushu` uses exact `sol_curt + wnd_curt` (`≥ 100 MW` → `0`); `NYISO`/`ERCOT`/`ISO-NE`/`CAISO`/`IESO`/`Hokkaido` (`FY22–23`) use `p ≤ flr → 0` else constant `2025` `mef` proxy.
  4. **Data gaps respected without bypasses:** `CAISO` OASIS retention begins Oct 2023 (`2024–2025` only); `ERCOT` `2022` absent on public mirror (`ercot.com` `403`); `Kansai`/`Tokyo` `FY22–23` unavailable/`403`; `IESO` May–Dec 2025 post-MRP `OZP` unarchived >90 d.
  5. **Epistemic boundary:** AI-check modeled dispatches on synthetic flat `1.0 MW_th` loads only — no metered customer bills, vendor quotes, human expert review, adoption forecast, or realized emissions reductions.
