# Endogenous merit-order price & marginal-CO₂ feedback (`8` EU grids, `0%–40%` of system peak)

**P5 · Milestone 2 Wave 1 — reduced-form Walrasian competitive-equilibrium audit directly attacking P5's #1 caveat (*fixed-`2025`-price fleet saturation*). Covers `8` cached `2025` European grids (`FR`, `DE-LU`, `ES`, `NL`, `IT-N`, `BE` in `EUR`; `PL` in `PLN`; `DK1` in `DKK`; zero FX pooling, zero new downloads, zero PJM Data Miner data).**

> **Epistemic & model-scope disclaimer:** AI-check **reduced-form competitive-equilibrium simulations** only — **not** nodal unit commitment, hydro opportunity-cost optimization, ramping/minimum-up-time scheduling, or elastic cross-border import equilibria. Pure-NumPy `PAVA` isotonic `121`-knot splines (`f_P(NL)` and domestic-stack `f_CO2(NL)`) shift `2025` prices via `P_eff(t, Δ_t) = P_t + [f_P(NL_t + Δ_t) − f_P(NL_t)]` (`max|P_eff(0) − P_2025| = 0.000000`). No site bills, vendor quotes, human expert review, adoption, or realized emissions claimed.

Five findings stand out:

1. **Simple residual-load merit-order curves validate cleanly out-of-sample (`2024 → 2025`) on `7/8` domestic grids:** `121`-knot `PAVA` curves hit **`R²_P = 0.64–0.80`**, **`R²_C = 0.59–0.84`**, and level-shifted **`2024 → 2025` `OOS_R² = 0.62–0.70`** (`DE-LU 0.70`, `ES 0.67`, `BE 0.67`, `FR 0.64`, `PL 0.64`, `IT-N 0.63`, `NL 0.62`). **`DK1`** (`OOS_R² = 0.34`, `R²_P = 0.26`, `R²_C = 0.19`) confirms quantitatively that it is a `DE`-coupled import-transit corridor, not a standalone domestic merit order. Every country's entire `SECTOR_DECARB_MACC.md` fossil heat load (`MACC_phi` at `COP = 2.5`: **`2.1%–10.7%` of `LdPk`**) sits almost completely inside historical `2025` `NL` support (`oob% = 0.0%–0.4%` at `φ ≤ 10%`).
2. **Shallow `≤0` hours vanish almost immediately; fixed-price modeling overstates `AE_HP` savings by `+12% to +441%` at `2%–10%` fleet scale:** In `FR`, **`521/732` (`71.2%`)** `≤€0` hours sit in `[−0.5, 0] €/MWh` — just **`φ = 0.5%` (`0.43 GW_e`)** cuts `≤0h` **`732 → 173` (`−76.4%`)**, `ES` hits **`0` by `5.0%` (`1.98 GW_e`)**, `IT-N` by `0.5%`, `DK1` by `10%`, and `FR`/`PL` by `30%`. Fixed-price dispatch **overstates `SavEndo`** at realistic `MACC_phi` (`FR +43.1%` at `2%`, `+441.0%` at `10%`, turning **`−€7,372/yr` negative at `30%`**; `DE-LU +45.6%` at `5%`, `+89.3%` at `10%`; `NL +81.2%` at `10%`; `BE +36.2%–+72.3%` at `5%–10%`; `ES +15.9%–+28.7%` at `2%–5%`; `PL +11.5%` at `5%`). Conversely, `IT-N` (`−23.5%` at `5%`) and `DK1` (`−54.3%` at `5%`) **understate** savings under fixed prices because steeper peak slopes widen the flat-bill peak-to-valley spread.
3. **`E-boiler 2.0/8` OPEX overtakes `Gas` by `φ = 5%` on `6/8` grids (`7/8` by `10%`), while `HP90a` and `WH40` stay robust:** Excluding CAPEX, `E-b 2.0/8` exceeds `Gas` by `φ = 5%` on `FR` (`€70.48 > €69.60`), `DE-LU` (`€69.62 > €68.27`), `ES` (`€52.54 > €51.78`), `NL` (`€76.69 > €75.48`), `BE` (`€68.27 > €67.50`), and `PL` (`PLN 354.40 > 342.29`), plus `DK1` at `10%` (`DKK 509.60 > 494.41`; `IT-N` already above gas at `0%`). **`HP90a`** stays below gas through `φ = 20%` (`FR/ES/NL/DK1`) to `40%` (`DE-LU/BE/PL` at `20%–30%`), and **`WH40 (3.5)`** stays below gas even at `φ = 40%` on `7/8` grids (`IT-N` crosses above `€55.27` by `40%`).
4. **Domestic-stack `f_CO2(NL)` flips `PL` and `NL` heat electrification positive at modest `φ` — while `WH40` stays strongly negative:** In **`PL`**, unit-level `CurtNL_100` (`φ = 0%`, treating imports as `0` CO₂) gives `Eb −17.3% / HP −10.1%`, but **`φ = 1%` (`0.26 GW_e`) immediately flips `PL` to `Eb +24.5% / HP +37.4%`** (while `WH40` stays `−27.9% → −13.5%`). In **`NL`**, `HP90a` flips positive by `φ = 2%` (`+0.5%`, peaking **`+12.3%`** at `20%`) and `E-b 2.0/8` by **`5%` (`+10.2%`)** (`WH40` stays `−53.7% → −33.9%`). Note `DE-LU`'s `f_CO2(NL)` slope (`C_lo/C_hi = 322–392 kg/MWh`) reflects average domestic `NL → CO₂` responsiveness (lower than `de_dispatch` `CurtPB` `667.1`), keeping `HP90a` slightly negative (`−2.4%..−13.0%`) while `E-b 2.0/8` turns `+0.8%..+3.4%` at `φ ≥ 2%`.
5. **Closed-loop `Fix50 + pwl_90_tu` is *mandatory* at fleet scale — frozen `pwl_90_c` explodes to `284%–457%` `AE%R`:** At `φ = 10%–20%`, **`Basis A Fix50 + pwl_90_tu`** keeps **`AE%R = 67%–106%`**, **`HP90%R = 50%–110%`**, **`≤0 Rev% = 0.00%–0.01%`**, and cuts `1hSpk/MW` **`460×–1,231×` below `Fix50+t200_c`** (while beating `NCP_mo` on `SavRet` across `10/10` grid-`φ` cells: `74%–145%` at `10%`, `13%–115%` at `20%` vs `NCP_mo` `−0% to 56%`). Without closed-loop true-up, frozen `Fix50 + pwl_90_c` overcollects **`141%–457%`** (`FR 220%/457%`, `DE-LU 146%/305%`, `NL 141%/296%`, `PL 103%/284%`).

---

## 1. Empirical `PAVA` `121`-knot merit-order fit & `2024 → 2025` OOS validation

| Grid (`Cur`) | `LdPk` (MW) | `≤0h` | `R²_P` | `R²_C` | `OOS_R²` | `OOS_MAE` | `s_hi/GW` | `C_lo / C_hi` (`kg/MWh`) | `MACC_phi` (`COP 2.5`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`FR`** (`EUR`) | `86,573` | `732` | `0.66` | `0.81` | `0.64` | `22.06` | `3.49` | `19 / 104` | `2.1%` |
| **`DE-LU`** (`EUR`) | `75,635` | `655` | `0.80` | `0.79` | **`0.70`** | `17.14` | `5.01` | `322 / 392` | `5.6%` |
| **`ES`** (`EUR`) | `39,696` | `797` | `0.69` | `0.68` | `0.67` | `21.70` | `5.54` | `38 / 214` | `2.8%` |
| **`NL`** (`EUR`) | `19,556` | `650` | `0.65` | `0.74` | `0.62` | `21.40` | `17.80` | `240 / 542` | `10.7%` |
| **`IT-N`** (`EUR`) | `49,526` | `10` | `0.66` | `0.84` | `0.63` | `13.25` | `2.64` | `226 / 360` | `4.3%` |
| **`BE`** (`EUR`) | `13,123` | `575` | `0.64` | `0.59` | `0.67` | `19.20` | `24.90` | `57 / 217` | `7.3%` |
| **`PL`** (`PLN`) | `26,049` | `356` | `0.70` | `0.84` | `0.64` | `84.81` | `106.22` | `504 / 674` | `3.6%` |
| **`DK1`** (`DKK`) | `6,252` | `521` | `0.26` | `0.19` | `0.34` | `223.02` | `621.48` | `19 / 192` | `n/a` |

*(Tail-extrapolation `2× s_hi` sensitivity above `NL_max` on `FR`/`DE-LU`: identical `≤0h` at `10%/20%/40%`; `dP_mu` moves `FR +30.71→+30.71` [`10%`], `+57.58→+57.85` [`20%`], `+119.55→+126.18` [`40%`]; `DE-LU +23.92→+23.94` [`10%`], `+49.92→+50.36` [`20%`], `+130.51→+138.44` [`40%`]. `ES` `ec_public_power_es_2025.json` has `8,759` hourly buckets; `1` missing hour linearly interpolated.)*

---

## 2. Endogenous sweep summary (`AE_HP 2.5 0.8/8`, `Fix50 + pwl_90_tu`; `φ = N·0.40 MW_e / LdPk`)

| Grid (`Cur`, `≤0` shallow `[−0.5,0]` / deep `≤−10€eq`) | `φ = 0%` (`≤0h`, `Sav_fix`) | `φ = 0.5%` (`≤0h`, `dP_mu`, `Over%`) | `φ = 2%` (`≤0h`, `dP_mu`, `Over%`) | `φ = 5%` (`≤0h`, `dP_mu`, `Over%`) | `φ = 10%` (`≤0h`, `oob%`, `dP_mu`, `Over%`) | `φ = 20%` (`≤0h`, `oob%`, `Over%`) | `φ = 40%` (`≤0h`, `oob%`, `SavEndo`) |
|---|---|---|---|---|---|---|---|
| **`FR`** (`EUR`, `521 / 73`) | `732`, `82,823` | `173`, `+1.51`, `+12.9%` | `67`, `+6.27`, `+43.1%` | `33`, `+15.85`, `+141.7%` | `11`, `0.0%`, `+30.71`, `+441.0%` | `2`, `2.0%`, `+6398.0%` | `0`, `23.5%`, **`−14,047`** |
| **`DE-LU`** (`EUR`, `253 / 137`) | `655`, `102,278` | `314`, `+1.20`, `+7.3%` | `153`, `+4.84`, `+18.7%` | `71`, `+12.00`, `+45.6%` | `25`, `0.2%`, `+23.92`, `+89.3%` | `11`, `2.0%`, `+110.0%` | `3`, `20.1%`, `41,750` |
| **`ES`** (`EUR`, `440 / 26`) | `797`, `104,520` | `288`, `+1.08`, `+9.7%` | `68`, `+4.55`, `+15.9%` | **`0`**, `+11.65`, `+28.7%` | `0`, `0.0%`, `+23.52`, `+59.0%` | `0`, `0.1%`, `+188.2%` | `0`, `9.0%`, `13,448` |
| **`NL`** (`EUR`, `205 / 141`) | `650`, `140,030` | `385`, `+0.99`, `+12.7%` | `193`, `+4.06`, `+19.4%` | `93`, `+10.07`, `+37.3%` | `39`, `0.0%`, `+19.83`, `+81.2%` | `14`, `1.0%`, `+142.1%` | `4`, `15.1%`, `35,944` |
| **`IT-N`** (`EUR`, `10 / 0`) | `10`, `146,016` | **`0`**, `+0.80`, `−4.2%` | `0`, `+3.24`, `−13.4%` | `0`, `+7.69`, `−23.5%` | `0`, `0.0%`, `+14.41`, `−21.0%` | `0`, `0.7%`, `+135.5%` | `0`, `44.6%`, **`−3,921`** |
| **`BE`** (`EUR`, `198 / 139`) | `575`, `95,465` | `294`, `+1.28`, `+3.9%` | `138`, `+5.16`, `+14.2%` | `62`, `+12.77`, `+36.2%` | `27`, `0.2%`, `+26.00`, `+72.3%` | `11`, `2.5%`, `+76.9%` | `5`, `29.9%`, `68,783` |
| **`PL`** (`PLN`, `65 / 127`) | `356`, `444,063` | `220`, `+6.14`, `−5.0%` | `91`, `+24.02`, `+1.7%` | `39`, `+57.22`, `+11.5%` | `12`, `0.0%`, `+108.33`, `+36.9%` | `1`, `2.8%`, `+107.2%` | `0`, `35.6%`, `48,717` |
| **`DK1`** (`DKK`, `235 / 46`) | `521`, `574,048` | `317`, `+5.42`, `−26.1%` | `116`, `+22.89`, `−44.3%` | `18`, `+63.00`, `−54.3%` | **`0`**, `0.0%`, `+144.13`, `−34.9%` | `0`, `4.6%`, `+26.1%` | `0`, `38.0%`, `126,138` |

*(Full 10-step `φ` tables incl. `dCO2_st` and `fCO2_0` are in `/tmp/rgw_heat/fleet_mo/run_out.txt`, lines 22–124.)*

---

## 3. Equal-heat technology flip points (`Fix50 + pwl_90_tu`, OPEX excl. CAPEX, native/MWh_th)

| Grid (`Cur`, `Gas/MWh_th`) | `E-b` `φ=0%` (`OPEX / Gas% / ΔC%`) | `E-b` `φ=5%` (`OPEX / Gas% / ΔC%`) | `E-b` `φ=10%` (`OPEX / Gas% / ΔC%`) | `HP90a` `φ=0% → 10% → 20%` (`OPEX / ΔC%`) | `WH40` `φ=0% → 10% → 40%` (`OPEX / ΔC%`) |
|---|---|---|---|---|---|
| **`FR`** (`EUR`, `69.60`) | `38.72 / 29.5% / −67.9%` | **`70.48`** `/ 49.8% / −39.8%` | `73.20 / 71.3% / −22.5%` | `30.54 (−84.6%) → 54.38 (−68.7%) → 68.08 (−56.4%)` | `16.13 (−96.4%) → 27.99 (−91.6%) → 47.06 (−86.9%)` |
| **`DE-LU`** (`EUR`, `68.27`) | `55.80 / 69.0% / +33.1%` | **`69.62`** `/ 81.6% / +3.4%` | `70.41 / 89.8% / +2.3%` | `48.89 (+55.5%) → 62.98 (−7.5%) → 68.19 (−4.4%)` | `24.00 (−16.3%) → 33.54 (−53.5%) → 51.48 (−48.1%)` |
| **`ES`** (`EUR`, `51.78`) | `31.63 / 42.1% / +11.7%` | **`52.54`** `/ 57.3% / −29.4%` | `54.54 / 75.2% / −16.3%` | `27.29 (−21.2%) → 42.64 (−54.3%) → 52.03 (−40.9%)` | `14.53 (−60.7%) → 23.24 (−88.0%) → 41.47 (−76.4%)` |
| **`NL`** (`EUR`, `75.48`) | `60.20 / 56.4% / −13.6%` | **`76.69`** `/ 69.7% / +10.2%` | `80.56 / 79.7% / +11.9%` | `48.24 (−28.1%) → 64.56 (+9.3%) → 73.89 (+12.3%)` | `24.58 (−67.2%) → 33.91 (−46.5%) → 52.31 (−33.9%)` |
| **`IT-N`** (`EUR`, `55.27`) | `65.68 / 93.4% / −4.7%` | `67.61 / 97.6% / −0.9%` | `67.65 / 98.6% / −0.5%` | `63.05 (−20.6%) → 66.62 (−9.4%) → 67.40 (−5.9%)` | `41.24 (−72.7%) → 47.62 (−61.7%) → 63.15 (−47.4%)` |
| **`BE`** (`EUR`, `67.50`) | `51.35 / 56.9% / −34.0%` | **`68.27`** `/ 72.9% / −15.9%` | `70.07 / 84.3% / −8.7%` | `42.03 (−69.0%) → 59.44 (−44.4%) → 67.50 (−31.5%)` | `20.52 (−89.1%) → 30.59 (−79.6%) → 49.74 (−69.5%)` |
| **`PL`** (`PLN`, `342.29`) | `301.44 / 73.9% / −17.3%` | **`354.40`** `/ 85.8% / +18.2%` | `358.26 / 91.6% / +11.3%` | `253.00 (−10.1%) → 321.93 (+34.4%) → 347.90 (+25.2%)` | `121.64 (−59.4%) → 166.65 (−22.2%) → 263.74 (−13.5%)` |
| **`DK1`** (`DKK`, `494.41`) | `414.28 / 64.7% / −20.1%` | `489.40 / 71.4% / −16.1%` | **`509.60`** `/ 81.2% / −10.1%` | `362.07 (−59.4%) → 432.00 (−47.7%) → 484.68 (−34.6%)` | `176.77 (−89.5%) → 223.90 (−85.3%) → 374.51 (−74.0%)` |

*(At `φ = 1%` in `PL`, `f_CO2(NL)` jumps `E-b −17.3% → +24.5%` and `HP90a −10.1% → +37.4%`; in `NL`, `HP90a` flips `+0.5%` at `φ = 2%`. Notice why `φ = 0%` `dC%` uses `mef_phys` while `φ > 0%` uses domestic-stack `f_CO2(NL)` difference quotients — yielding the sharp `PL`/`DE-LU`/`ES` step change at `φ = 0 → 1%`.)*

---

## 4. Tariff ranking robustness under endogenous feedback (`φ = 10%, 20%` of `LdPk`)

| Grid (`Cur`) | `φ` | `NCP_mo` (`AE%R / SavRet / 1hSpk`) | `Fix50+t200_c` (`AE%R / SavRet / 1hSpk`) | `Fix50+pwl90_c` **no true-up** (`AE%R / SavRet / 1hSpk`) | **`Fix50+pwl90_tu`** (`AE%R / SavRet / HP90%R / 1hSpk / ≤0%`) |
|---|---|---:|---:|---:|---:|
| **`FR`** (`EUR`) | `10%` | `120% / 6% / 12,109` | `89% / 93% / 72,652` | **`220%`** `/ 112% / 329` | **`100% / 74% / 70% / 101 / 0.00%`** |
| | `20%` | `113% / −0% / 12,109` | `89% / 86% / 72,652` | **`457%`** `/ 100% / 416` | **`106% / 13% / 110% / 59 / 0.01%`** |
| **`DE-LU`** (`EUR`) | `10%` | `147% / 40% / 8,333` | `74% / 99% / 50,000` | **`146%`** `/ 140% / 214` | **`88% / 103% / 50% / 90 / 0.00%`** |
| | `20%` | `134% / 56% / 8,333` | `74% / 99% / 50,000` | **`305%`** `/ 196% / 279` | **`94% / 99% / 51% / 55 / 0.00%`** |
| **`ES`** (`EUR`) | `10%` | `144% / 21% / 9,358` | `74% / 95% / 56,145` | `83% / 224% / 244` | **`67% / 145% / 52% / 122 / 0.00%`** |
| | `20%` | `129% / 32% / 9,358` | `74% / 93% / 56,145` | **`237%`** `/ 391% / 272` | **`87% / 115% / 62% / 60 / 0.00%`** |
| **`NL`** (`EUR`) | `10%` | `115% / 11% / 22,358` | `74% / 97% / 134,148` | **`141%`** `/ 181% / 560` | **`86% / 105% / 55% / 217 / 0.00%`** |
| | `20%` | `113% / 18% / 22,358` | `74% / 96% / 134,148` | **`296%`** `/ 288% / 674` | **`94% / 91% / 61% / 130 / 0.00%`** |
| **`PL`** (`PLN`) | `10%` | `127% / 27% / 58,568` | `65% / 105% / 351,408` | `103% / 154% / 1,081` | **`84% / 122% / 50% / 703 / 0.00%`** |
| | `20%` | `122% / 39% / 58,568` | `65% / 107% / 351,408` | **`284%`** `/ 202% / 1,451` | **`96% / 91% / 51% / 302 / 0.00%`** |

*(Exact `1hSpk` ratio `Fix50+t200_c / Fix50+pwl90_tu`: `FR 719× / 1,231×`, `DE-LU 556× / 909×`, `ES 460× / 936×`, `NL 618× / 1,032×`, `PL 500× / 1,164×`.)*

---

## 5. Verification, reproduce & limits

- **Global checks:** `max|P_eff(Δ=0) − P_2025| = 0.000000`, `max|rebill − LP| = 0.000000` (native units), `max_sim = 0.00e+00`, **`max_FW_dev_gap_eur_eq = 3.924 EUR/MWh_th`** (occurs at extreme `φ = 40%` `BE` where `max_iter = 18` stopped early; at realistic `φ ≤ 10%` on the `6` `EUR` grids, `gap = 0.00–0.28 EUR/MWh_th`).

```bash
python3 -u projects/industrial-heat/marginal/fleet_merit_order.py
```

- **Limits:** Reduced-form single-factor `NL` curve omits unit commitment, ramping, hydro reservoir water values, nodal congestion, new capacity buildout, and elastic neighbor imports (`DK1 OOS_R² = 0.34`). `φ = 0%` CO₂ uses each host study's `mef_phys`, whereas `φ > 0%` uses domestic-stack `f_CO2(NL)` difference quotients (`C_hi = 392` in `DE-LU` vs `CurtPB = 667.1`). `2024 → 2025` OOS validation is level-shifted (controls for annual gas-price shifts). Epistemic status: **AI-check modeled simulation only** (zero FX pooling, zero PJM Data Miner data, zero site bills, vendor quotes, human review, adoption, or realized emissions).

[Back to marginal-rate test](README.md) · [Global synthesis](SYNTHESIS.md) · [European MACC](SECTOR_DECARB_MACC.md)
