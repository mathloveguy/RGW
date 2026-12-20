# EU-wide benchmark: Slovenia's enacted 5-block tariff (`AGEN_5blk`) vs `Fix50 + pwl_90`

**P5 · Zero-forecasting clock-schedule benchmark across `8` European grids (`FR`, `DE-LU`, `ES`, `NL`, `IT-N`, `BE` in `EUR`; `PL` in `PLN`; `DK1` in `DKK`; zero cross-currency FX pooling, zero PJM data). Revenue-neutral scaling of Slovenia's enacted `2025` `Agencija za energijo Skupina 2 SN` block-power weights (`1.87985 : 1.05262 : 0.12837 : 0 : 0` across Blocks `1–5`) onto each grid's static `0.40 MW_e` `R_ref` is benchmarked against `Legacy`, `NCP_mo`, causal `top200_cliff_c` (`t−1 → t`), and `Basis A Fix50 + pwl_90` (`t−1 → t`) across `[1]` `2025` cross-grid performance, `[2]` `2022 → 2025` multi-year stability (`FR`, `DE-LU`, `ES`, `NL`), and `[3]` real metered `VEA 2016` industrial load shapes (`VEA_62` 1-shift `LF = 0.233`, `VEA_33` 2-shift `LF = 0.410`).**

Five findings stand out:

1. **Zero threshold drift (`Stat%R = 100.0%` identically on `8/8` grids and `12/12` grid-years):** Because `AGEN_5blk` prices deterministic `CET/CEST` clock blocks rather than forecasted residual-load quantiles, flat-load revenue hits **`100.0%`** every year without calibration drift — whereas causal `Fix50+pwl90_c` swings **`50.0%` (`DK1`) to `118.0%` (`ES`)** in `2025` and **`67.8%–118.0%`** across `2022–2025` (`top200_cliff_c` collapses to **`0.0%`** in `DK1`).
2. **In `2025`, `AGEN_5blk` cures `top200`'s `0%` dual-fuel free-riding and beats `NCP_mo`, while trailing `Fix50+pwl90_c` on flexibility & spikes:** Under `top200_cliff_c`, dual-fuel hybrids (`HP90a` and `E-b 2.0/8`) pay **`0%` `R_ref` on `8/8` grids (`16/16` cells)**. `AGEN_5blk(a=0)` recovers **`40%–94%` (`HP90a`) / `25%–56%` (`E-b 2.0/8`)** on `7/8` grids (`IT-N`: `4% / 0%`), and `Fix50+AGEN(.5)` recovers **`93%–116%` / `75%–137%`** (`IT-N`: `53% / 51%`). `AGEN_5blk(a=0)` lifts `2025` `SavRet` **`+21 pp` (`ES`) to `+106 pp` (`IT-N`)** above `NCP_mo` (`61%–106%` vs `Fix50+pwl90_c` `92%–124%`), and slashes sustained `1hSpk/MW` **`11.54×`** below `top200_cliff_c` — yet leaves spikes **`38.7×–44.4×`** higher than `Fix50+pwl90_c` on the `6` `EUR` grids (`57.0×` `PL`, `883.6×` `DK1`).
3. **Solar-midday `B2` collision leaks `≤0`-hour exposure — fixed by a 1-line exemption:** `B1` (`Nov–Feb` peak weekdays, `946 h/yr`) overlaps only **`0–8`** `≤0` hrs/yr (`ES/NL/IT-N/BE/DK1 = 0`, `FR = 1`, `PL = 7`, `DE-LU = 8`), but **`B2` (`Mar–Oct` weekdays, `2,729 h/yr`) hits `101–300` solar-midday `≤0` hrs/yr** on `7/8` grids (`ES 300`, `FR 236`, `NL 194`, `DE-LU 185`, `BE 163`, `DK1 143`, `PL 101`; `IT-N 0`). Weighted `≤0`-hour overlap (`wt_<=0`) reaches **`2.90%–7.39%`** (`IT-N 0.02%`) vs **`0.00%`** for `Fix50+pwl90_c`. *Minimal statutory patch:* **exempt/zero `B2` peak metering during `spot ≤ 0` hours**, removing the disincentive to charge `TES` during solar surpluses.
4. **Multi-year `2022 → 2025` stability breaks down in `2023–2024` (a `2025`-only view flatters `AGEN_5blk`):** Across the `3` rolling transitions (`2022→23`, `2023→24`, `2024→25`) on `FR`, `DE-LU`, `ES`, and `NL`, `AGEN_5blk(a=0)` 3-year mean `SavRet` **collapses to `2.9%` (`FR`), `32.1%` (`DE-LU`), `1.3%` (`ES`), and `−24.2%` (`NL`)** (and `Fix50+AGEN(.5)` to `15.5%–55.0%`), compared with **`105.2%–117.7%`** for `Fix50+pwl90_c` and **`61.0%–88.4%`** for `Fix50+top200_c`. Fixed clock-block peaks penalize charging even in low-residual-load hours when `B1`/`B2` overlap tighter `2023–2024` spreads.
5. **Severe passive penalty on real `1`-shift and `2`-shift `VEA 2016` SME loads:** On `VEA_62` (`1`-shift `LF = 0.233`), `AGEN_5blk(a=0)` bills **`401.4%` passive `Base%R`** — virtually identical to `NCP_mo` (`410.0%`) — and **`281.9%–297.9%` post-TES `Post%R`** (`2.65×–4.93×` higher than `Fix50+pwl90_c`'s `60.4%–106.4%`). On `VEA_33` (`2`-shift `LF = 0.410`), `AGEN_5blk(a=0)` hits **`223.1%` `Base%R`** and **`157.1%–181.9%` `Post%R`** (`1.74×–3.24×` `Fix50+pwl90_c`).

All figures are AI-check modeled LP/MILP simulations on public `2022–2025` caches; they do not represent site bills, vendor quotes, human expert review, adoption, or realized emissions (**zero PJM data**).

---

## 1. Clock-schedule geometry & `≤0`-hour overlap (`2025 CET/CEST`, `8,760 h`)

`Hours/yr` (`SI` public holidays omitted; weekdays vs weekends only): **`B1 = 946 h` (`w = 1.87985`), `B2 = 2,729 h` (`w = 1.05262`), `B3 = 2,503 h` (`w = 0.12837`), `B4 = 2,022 h` (`0.0`), `B5 = 560 h` (`0.0`)**.

| Grid (`Cur`) | `≤0 hrs` | `B1` | `B2` | `B3` | `B4/5` | `wt_<=0` (`%`) |
|---|---:|---:|---:|---:|---:|---:|
| **`FR`** (`EUR`) | `732` | `1` | `236` | `350` | `145` | `5.94%` |
| **`DE-LU`** (`EUR`) | `655` | `8` | `185` | `338` | `124` | `5.09%` |
| **`ES`** (`EUR`) | `797` | `0` | `300` | `403` | `94` | **`7.39%`** |
| **`NL`** (`EUR`) | `650` | `0` | `194` | `326` | `130` | `4.95%` |
| **`IT-N`** (`EUR`) | `10` | `0` | `0` | `6` | `4` | `0.02%` |
| **`BE`** (`EUR`) | `575` | `0` | `163` | `295` | `117` | `4.21%` |
| **`PL`** (`PLN`) | `356` | `7` | `101` | `191` | `57` | `2.90%` |
| **`DK1`** (`DKK`) | `521` | `0` | `143` | `267` | `111` | `3.72%` |

*(Metric note: in Section 2, the `≤0` column reports **`wt_<=0 = sum(w_b · 1[p_t ≤ 0]) / sum(w_b)`** for `AGEN_5blk` — weighted `≤0`-hour overlap, NOT monthly block-fee revenue share — versus **`≤0` adder revenue share** for `pwl_90` and **`≤0` event-hour share** for `top200_cliff_c`.)*

---

## 2. `2025` `8`-grid benchmark (native currencies; flat `1.0 MW_th`, `AE_HP 2.5`, `HP90a` `ERA5`, `E-b 2.0/8`)

`SavRet` is measured relative to oracle `Fix50 + top200_nl` savings (`AE_HP 2.5 0.8/8`). `1hSpk/MW` is the sustained 1-hour peak charge per `MW` in native currency (`(host)` = tiered `Legacy` rule omitted).

| Grid (`Cur`, `R_ref/yr`, `Gas/MWh_th`, `Oracle Sav`) | Tariff | `Stat%R` | `AE%R` | `SavRet` | `CNL%` | `HP90%R` | `Eb%R` | `1hSpk/MW` | `≤0%` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`FR`** (`EUR`, `58,122`, `69.60`, `72,131`) | `Legacy` | `100.0%` | `112%` | `76%` | `−26.4%` | `126%` | `156%` | `(host)` | `0.00%` |
| | `NCP_mo` | `100.0%` | `138%` | `29%` | `−18.6%` | `171%` | `220%` | `12,109` | `0.00%` |
| | `top200_cliff_c` | `100.0%` | `78%` | `107%` | `−28.0%` | **`0%`** | **`0%`** | `145,304` | `0.00%` |
| | **`Fix50+pwl90_c`** | `114.7%` | `83%` | **`115%`** | `−27.8%` | `51%` | `50%` | **`325`** | **`0.00%`** |
| | `AGEN_5blk(a=0)` | `100.0%` | `73%` | `83%` | `−18.5%` | `79%` | `49%` | `12,593` | `5.94%` |
| | `Fix50+AGEN(.5)` | `100.0%` | `98%` | `75%` | `−23.0%` | `116%` | `112%` | `6,296` | `5.94%` |
| **`DE-LU`** (`EUR`, `40,000`, `68.27`, `93,686`) | `Legacy` | `100.0%` | `182%` | `47%` | `+1.1%` | `200%` | `0%` | `(host)` | `0.00%` |
| | `NCP_mo` | `100.0%` | `174%` | `50%` | `−0.2%` | `170%` | `103%` | `8,333` | `0.00%` |
| | `top200_cliff_c` | `100.0%` | `48%` | `110%` | `+0.3%` | **`0%`** | **`0%`** | `100,000` | `0.00%` |
| | **`Fix50+pwl90_c`** | `112.5%` | `64%` | **`109%`** | `+0.3%` | `50%` | `50%` | **`195`** | **`0.00%`** |
| | `AGEN_5blk(a=0)` | `100.0%` | `99%` | `77%` | `−0.0%` | `78%` | `41%` | `8,666` | `5.09%` |
| | `Fix50+AGEN(.5)` | `100.0%` | `111%` | `79%` | `−0.1%` | `96%` | `97%` | `4,333` | `5.09%` |
| **`ES`** (`EUR`, `44,916`, `51.78`, `89,095`) | `Legacy` | `100.0%` | `75%` | `85%` | `−6.1%` | `62%` | `75%` | `(host)` | `0.00%` |
| | `NCP_mo` | `100.0%` | `166%` | `40%` | `−3.4%` | `176%` | `138%` | `9,358` | `0.00%` |
| | `top200_cliff_c` | `100.0%` | `48%` | `110%` | `−6.3%` | **`0%`** | **`0%`** | `112,290` | `0.00%` |
| | **`Fix50+pwl90_c`** | `118.0%` | `52%` | **`117%`** | `−6.3%` | `50%` | `50%` | **`244`** | **`0.00%`** |
| | `AGEN_5blk(a=0)` | `100.0%` | `104%` | `61%` | `−3.9%` | `94%` | `56%` | `9,731` | `7.39%` |
| | `Fix50+AGEN(.5)` | `100.0%` | `122%` | `66%` | `−5.5%` | `115%` | `137%` | `4,866` | `7.39%` |
| **`NL`** (`EUR`, `107,318`, `75.48`, `112,940`) | `Legacy` | `100.0%` | `127%` | `48%` | `−3.6%` | `133%` | `85%` | `(host)` | `0.00%` |
| | `NCP_mo` | `100.0%` | `124%` | `14%` | `+0.3%` | `141%` | `0%` | `22,358` | `0.00%` |
| | `top200_cliff_c` | `100.0%` | `48%` | `123%` | `−3.7%` | **`0%`** | **`0%`** | `268,296` | `0.00%` |
| | **`Fix50+pwl90_c`** | `116.2%` | `63%` | **`124%`** | `−3.7%` | `50%` | `50%` | **`560`** | **`0.00%`** |
| | `AGEN_5blk(a=0)` | `100.0%` | `75%` | `74%` | `−0.8%` | `40%` | `25%` | `23,252` | `4.95%` |
| | `Fix50+AGEN(.5)` | `100.0%` | `94%` | `65%` | `−2.5%` | `93%` | `79%` | `11,626` | `4.95%` |
| **`IT-N`** (`EUR`, `215,828`, `55.27`, `128,760`) | `Legacy` | `100.0%` | `110%` | `16%` | `−0.5%` | `0%` | `0%` | `(host)` | `0.00%` |
| | `NCP_mo` | `100.0%` | `100%` | `0%` | `+0.0%` | `0%` | `0%` | `44,964` | `0.00%` |
| | `top200_cliff_c` | `100.0%` | `0%` | `−134%` | `−0.4%` | **`0%`** | **`0%`** | `539,571` | `0.00%` |
| | **`Fix50+pwl90_c`** | `99.4%` | `52%` | **`113%`** | `−0.4%` | `50%` | `50%` | **`1,144`** | **`0.00%`** |
| | `AGEN_5blk(a=0)` | `100.0%` | `46%` | `106%` | `+0.6%` | `4%` | `0%` | `46,761` | `0.02%` |
| | `Fix50+AGEN(.5)` | `100.0%` | `73%` | `61%` | `+0.6%` | `53%` | `51%` | `23,381` | `0.02%` |
| **`BE`** (`EUR`, `52,705`, `67.50`, `89,670`) | `Legacy` | `100.0%` | `160%` | `46%` | `−14.0%` | `166%` | `177%` | `(host)` | `0.00%` |
| | `NCP_mo` | `100.0%` | `158%` | `37%` | `−12.3%` | `172%` | `121%` | `10,980` | `0.00%` |
| | `top200_cliff_c` | `100.0%` | `48%` | `115%` | `−14.7%` | **`0%`** | **`0%`** | `131,762` | `0.00%` |
| | **`Fix50+pwl90_c`** | `101.6%` | `65%` | **`106%`** | `−14.6%` | `50%` | `50%` | **`263`** | **`0.00%`** |
| | `AGEN_5blk(a=0)` | `100.0%` | `88%` | `75%` | `−11.9%` | `68%` | `31%` | `11,419` | `4.21%` |
| | `Fix50+AGEN(.5)` | `100.0%` | `105%` | `75%` | `−13.6%` | `102%` | `103%` | `5,709` | `4.21%` |
| **`PL`** (`PLN`, `281,126`, `342.29`, `446,373`) | `Legacy` | `100.0%` | `117%` | `70%` | `−11.6%` | `120%` | `0%` | `(host)` | `0.00%` |
| | `NCP_mo` | `100.0%` | `148%` | `31%` | `−7.0%` | `129%` | `21%` | `58,568` | `0.00%` |
| | `top200_cliff_c` | `100.0%` | `30%` | `18%` | `−12.2%` | **`0%`** | **`0%`** | `702,815` | `0.00%` |
| | **`Fix50+pwl90_c`** | `84.8%` | `56%` | **`99%`** | `−12.2%` | `50%` | `50%` | **`1,069`** | **`0.00%`** |
| | `AGEN_5blk(a=0)` | `100.0%` | `83%` | `70%` | `−5.1%` | `59%` | `25%` | `60,909` | `2.90%` |
| | `Fix50+AGEN(.5)` | `100.0%` | `107%` | `69%` | `−9.8%` | `94%` | `75%` | `30,454` | `2.90%` |
| **`DK1`** (`DKK`, `293,629`, `494.41`, `623,124`) | `Legacy` | `100.0%` | `90%` | `96%` | `−2.8%` | `80%` | `83%` | `(host)` | `0.00%` |
| | `NCP_mo` | `100.0%` | `168%` | `51%` | `−3.5%` | `173%` | `91%` | `61,173` | `0.00%` |
| | `top200_cliff_c` | `0.0%` | `0%` | `45%` | `−3.1%` | **`0%`** | **`0%`** | `734,072` | `0.00%` |
| | **`Fix50+pwl90_c`** | `50.0%` | `50%` | **`92%`** | `−3.1%` | `50%` | `50%` | **`72`** | **`0.00%`** |
| | `AGEN_5blk(a=0)` | `100.0%` | `92%` | `80%` | `−3.1%` | `76%` | `28%` | `63,617` | `3.72%` |
| | `Fix50+AGEN(.5)` | `100.0%` | `110%` | `82%` | `−3.2%` | `103%` | `90%` | `31,809` | `3.72%` |

*(Oracle `CNL%`: `FR −27.98%`, `DE-LU +0.30%`, `ES −6.30%`, `NL −3.66%`, `IT-N −0.41%`, `BE −14.67%`, `PL −12.22%`, `DK1 −3.02%`. `1hSpk/MW` ratio: `top200_cliff_c / AGEN_5blk(a=0) = 11.54×` identically across all `8/8` grids; `AGEN_5blk(a=0) / Fix50+pwl90_c = 38.7×` `FR`, `44.4×` `DE-LU`, `39.9×` `ES`, `41.5×` `NL`, `40.9×` `IT-N`, `43.4×` `BE`, `57.0×` `PL`, `883.6×` `DK1`. `SavRet` gain `AGEN_5blk(a=0) − NCP_mo`: `FR +54`, `DE-LU +27`, `ES +21`, `NL +60`, `IT-N +106`, `BE +38`, `PL +39`, `DK1 +29 pp`.)*

---

## 3. `2022 → 2025` multi-year stability (`FR`, `DE-LU`, `ES`, `NL`; `3` rolling transitions, `EUR`)

| Grid | Tariff | `Stat min/max` | `AE%R min/max` | `SavRet mean` | `max 1hSpk/MW` |
|---|---|---|---|---:|---:|
| **`FR`** | `Fix50+top200_c` | `100.0 / 100.0%` | `72.4 / 89.1%` | `61.0%` | `€72,652` |
| | **`Fix50+pwl90_c`** | `67.8 / 114.7%` | `54.9 / 82.6%` | **`106.6%`** | **`€325`** |
| | `AGEN_5blk(a=0)` | `100.0 / 100.0%` | `63.2 / 72.8%` | **`2.9%`** | `€12,593` |
| | `Fix50+AGEN(.5)` | `100.0 / 100.0%` | `89.4 / 98.2%` | `35.1%` | `€6,296` |
| **`DE-LU`** | `Fix50+top200_c` | `100.0 / 100.0%` | `72.4 / 75.8%` | `74.3%` | `€50,000` |
| | **`Fix50+pwl90_c`** | `83.0 / 113.0%` | `59.0 / 64.5%` | **`105.2%`** | **`€196`** |
| | `AGEN_5blk(a=0)` | `100.0 / 100.0%` | `72.2 / 99.0%` | **`32.1%`** | `€8,666` |
| | `Fix50+AGEN(.5)` | `100.0 / 100.0%` | `97.5 / 111.0%` | `55.0%` | `€4,333` |
| **`ES`** | `Fix50+top200_c` | `100.0 / 100.0%` | `50.0 / 77.3%` | `88.4%` | `€56,145` |
| | **`Fix50+pwl90_c`** | `89.5 / 118.0%` | `50.3 / 53.6%` | **`110.8%`** | **`€337`** |
| | `AGEN_5blk(a=0)` | `100.0 / 100.0%` | `75.8 / 104.4%` | **`1.3%`** | `€9,731` |
| | `Fix50+AGEN(.5)` | `100.0 / 100.0%` | `103.6 / 121.6%` | `32.0%` | `€4,866` |
| **`NL`** | `Fix50+top200_c` | `100.0 / 100.0%` | `72.4 / 74.2%` | `72.0%` | `€134,148` |
| | **`Fix50+pwl90_c`** | `90.2 / 116.2%` | `55.9 / 63.2%` | **`117.7%`** | **`€639`** |
| | `AGEN_5blk(a=0)` | `100.0 / 100.0%` | `74.8 / 77.7%` | **`−24.2%`** | `€23,252` |
| | `Fix50+AGEN(.5)` | `100.0 / 100.0%` | `88.2 / 94.1%` | `15.5%` | `€11,626` |

---

## 4. Real metered `VEA 2016` loads (`2025 EUR`; `VEA_62` `LF = 0.233`, `VEA_33` `LF = 0.410`)

`VEA` cache `sha12: 0e4a6f0394eb`, scaled to `8,760 MWh_th/yr` (`Const COP = 2.5`, `8 MWh_th TES`, `cap_e = max(0.80, 1.05 × peak/2.5)`). `cuts = 0` on all `40/40` rows (`max_sim = 0.00e+00`).

| Grid | Shape | Tariff | `Base%R` | `Post%R` | `€/MWh_th` | `PkMW` | `CNL%` |
|---|---|---|---:|---:|---:|---:|---:|
| **`FR`** | `VEA_62` | `NCP_mo` | `410.0%` | `316.5%` | `21.00` | `1.54` | `−18.8%` |
| | | `Fix50+top200_c` | `262.2%` | `192.6%` | `12.78` | `1.80` | `−23.3%` |
| | | **`Fix50+pwl90_c`** | `141.1%` | **`106.4%`** | **`7.06`** | `1.80` | `−23.2%` |
| | | `AGEN_5blk(a=0)` | `401.4%` | `281.9%` | `18.70` | `1.80` | `−17.5%` |
| | | `Fix50+AGEN(.5)` | `250.7%` | `196.2%` | `13.02` | `1.80` | `−19.1%` |
| | `VEA_33` | `NCP_mo` | `229.9%` | `178.5%` | `11.84` | `0.90` | `−17.0%` |
| | | `Fix50+top200_c` | `161.2%` | `114.5%` | `7.60` | `1.03` | `−26.8%` |
| | | **`Fix50+pwl90_c`** | `128.0%` | **`90.5%`** | **`6.00`** | `1.03` | `−26.7%` |
| | | `AGEN_5blk(a=0)` | `223.1%` | `157.1%` | `10.42` | `1.03` | `−19.3%` |
| | | `Fix50+AGEN(.5)` | `161.6%` | `139.6%` | `9.26` | `1.03` | `−23.5%` |
| **`DE-LU`** | `VEA_62` | `NCP_mo` | `410.0%` | `315.4%` | `14.40` | `1.50` | `−1.2%` |
| | | `Fix50+top200_c` | `262.2%` | `187.4%` | `8.56` | `1.80` | `−1.4%` |
| | | **`Fix50+pwl90_c`** | `141.1%` | **`97.4%`** | **`4.45`** | `1.80` | `−1.4%` |
| | | `AGEN_5blk(a=0)` | `401.4%` | `290.5%` | `13.26` | `1.80` | `−1.7%` |
| | | `Fix50+AGEN(.5)` | `250.7%` | `203.7%` | `9.30` | `1.80` | `−1.6%` |
| | `VEA_33` | `NCP_mo` | `229.9%` | `208.7%` | `9.53` | `1.03` | `+0.7%` |
| | | `Fix50+top200_c` | `172.0%` | `116.6%` | `5.32` | `1.03` | `+1.3%` |
| | | **`Fix50+pwl90_c`** | `144.2%` | **`85.8%`** | **`3.92`** | `1.03` | `+1.3%` |
| | | `AGEN_5blk(a=0)` | `223.1%` | `178.7%` | `8.16` | `1.03` | `+0.6%` |
| | | `Fix50+AGEN(.5)` | `161.6%` | `149.7%` | `6.83` | `1.03` | `+0.9%` |
| **`ES`** | `VEA_62` | `NCP_mo` | `410.0%` | `329.5%` | `16.89` | `1.60` | `−6.3%` |
| | | `Fix50+top200_c` | `255.3%` | `171.4%` | `8.79` | `1.80` | `−6.6%` |
| | | **`Fix50+pwl90_c`** | `106.7%` | **`60.4%`** | **`3.10`** | `1.80` | `−6.6%` |
| | | `AGEN_5blk(a=0)` | `401.4%` | `297.9%` | `15.28` | `1.80` | `−6.0%` |
| | | `Fix50+AGEN(.5)` | `250.7%` | `206.0%` | `10.56` | `1.80` | `−6.2%` |
| | `VEA_33` | `NCP_mo` | `229.9%` | `209.9%` | `10.76` | `1.03` | `−3.9%` |
| | | `Fix50+top200_c` | `162.3%` | `103.7%` | `5.32` | `1.03` | `−5.1%` |
| | | **`Fix50+pwl90_c`** | `133.0%` | **`56.2%`** | **`2.88`** | `1.03` | `−5.1%` |
| | | `AGEN_5blk(a=0)` | `223.1%` | `181.9%` | `9.32` | `1.03` | `−4.2%` |
| | | `Fix50+AGEN(.5)` | `161.6%` | `153.8%` | `7.88` | `1.03` | `−4.7%` |
| **`NL`** | `VEA_62` | `NCP_mo` | `410.0%` | `327.6%` | `40.13` | `1.54` | `−4.0%` |
| | | `Fix50+top200_c` | `262.2%` | `179.6%` | `22.00` | `1.80` | `−5.4%` |
| | | **`Fix50+pwl90_c`** | `119.7%` | **`85.8%`** | **`10.51`** | `1.80` | `−5.5%` |
| | | `AGEN_5blk(a=0)` | `401.4%` | `287.2%` | `35.18` | `1.80` | `−3.9%` |
| | | `Fix50+AGEN(.5)` | `250.7%` | `196.4%` | `24.06` | `1.80` | `−5.0%` |
| | `VEA_33` | `NCP_mo` | `229.9%` | `179.8%` | `22.02` | `0.90` | `−0.2%` |
| | | `Fix50+top200_c` | `160.9%` | `113.6%` | `13.92` | `1.03` | `−0.8%` |
| | | **`Fix50+pwl90_c`** | `135.1%` | **`79.1%`** | **`9.69`** | `1.03` | `−0.8%` |
| | | `AGEN_5blk(a=0)` | `223.1%` | `160.8%` | `19.70` | `1.03` | `−0.9%` |
| | | `Fix50+AGEN(.5)` | `161.6%` | `134.9%` | `16.52` | `1.03` | `−1.3%` |

*(Post-TES ratios `AGEN_5blk(a=0) / Fix50+pwl90_c`: **`VEA_62`** `FR 2.65×`, `DE-LU 2.98×`, `ES 4.93×`, `NL 3.35×`; **`VEA_33`** `FR 1.74×`, `DE-LU 2.08×`, `ES 3.24×`, `NL 2.03×`.)*

---

## 5. Verification, reproduce & limits

- **Global LP/MILP checks:** `max|rebill − LP| = 0.000000` (native units), `max_sim = 0.00e+00`, heat & cyclic TES closure `< 1e-5`, `lazy_milp_cuts = 0` (exact lazy-cut HiGHS MILP armed across all hours; continuous LP with `dis ≤ D` and `lin_price ≤ 0` discharge guard yielded zero positive-price simultaneous cycling).
- **Cache provenance note:** All existing P5 caches were reused except `/tmp/rgw_de_heat` (`smard_delu_2024_2025.json` + `3` `ERA5` files), which was absent on disk at run time and re-hydrated via `de_dispatch.py`'s existing `fetch_inputs()` (`SMARD.de` + `Open-Meteo` — zero new data sources).

```bash
python3 -u projects/industrial-heat/marginal/agen_5blk_eu_test.py
```

**Limits and remaining uncertainties:**
- **Slovenian tariff simplifications:** Omits Slovenian public holidays (weekdays vs weekends only), omits `dogovorjena moč` excess-power penalties (monthly block maxima billed exactly), and scales `Skupina 2` *power* weights (`1.87985 : 1.05262 : 0.12837 : 0 : 0`) revenue-neutrally without transferring Slovenia's minor volumetric block differentials (`€11.64–€12.82/MWh`).
- **Multi-year & `VEA` scope:** Section 3 reports `3`-year mean `SavRet` across `2023–2025` for `FR/DE-LU/ES/NL` (`BE/PL/DK1/IT-N` omitted due to `2022–2023` cache scope); Section 4 uses `2016` German metered shapes scaled to `8,760 MWh_th/yr` with constant `COP = 2.5`. Zero FX pooling across currencies; zero PJM data.
- **Epistemic status:** **AI-check modeled simulation only** — no site bills, vendor quotes, human expert review, adoption, or realized emissions reductions.

[Back to marginal-rate test](README.md) · [Central & Southern Europe (`SI` source)](MED_CEE.md) · [Industrial heat](../README.md)
