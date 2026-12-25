# Zero-TES-CAPEX industrial batch load shifting vs `8 MWh_th` TES vs `3.2 MWh_e` Li-ion (2025)

**P5 · Testing the first question every plant manager asks before buying a tank: *"How much bill and CO₂ benefit can we get simply by rescheduling batch heat loads (`±2–12 h`, `25%–100%` shiftable share, `0%` vs `5%` energy penalty) — and when is an `8 MWh_th` TES tank or a `3.2 MWh_e` Li-ion battery actually worth buying?"* Across 8 diverse 2025 grids in 4 strictly native currencies (`EUR`, `AUD` ex-GST, `USD`, `JPY` ex-10% tax; zero FX pooling, zero PJM data, 100% read-only local caches), plus real metered `VEA_62` (1-shift) & `VEA_33` (2-shift) profiles.**

Five decisive findings emerge:

1. **Zero-CAPEX `±4 h` batch shifting (`100%` RTE) *strictly dominates* an `8 MWh_th` TES tank (`95%` RTE, `0.1%/h` loss) on *bill savings AND CO₂* in `64/64` flat/sizing/`ERA5`/`VEA` runs (`BE_TES < 0` in every single cell!).** Because a symmetric `±4 h` transport window on a flat `1.0 MW_th` load shifts up to `8 h` of heat without `5%` round-trip or `0.1%/h` standing loss, `BE_TES` vs `±4 h` free shifting is negative across all 8 grids (`FR −€7.2 to −€8.2/kWh_th`, `DE-LU −€11.6 to −€12.2`, `ES −€7.4 to −€8.6`, `NL −€10.6 to −€13.0`, `AU SA1 −AUD 10.0 to −18.3`, `AU VIC1 −AUD 9.3 to −9.8`, `ERCOT HB_WEST −$3.4 to −$3.7`, `JP Kyushu −¥1,535 to −¥1,788/kWh_th`). Even *adding* a `5%` energy penalty per shifted MWh (`sh4_f1_5%`, `95.24%` RTE) on **`Flat Const 2.5`** essentially ties `TES_8MWh` (`95%` RTE) within **`−0.54%` to `+0.67%`** across all `24` grid-tariff cells (under `ERA5 90 °C`, `TES_8MWh` beats `sh4_f1_5%` by up to **`3.56%`** — e.g., `FR Fix50` `€70,553` vs `€73,156`, `DE-LU` `−3.36%/−3.08%`, `NL Fix50` `−2.68%` — because `sh4_f1_5%` pays `5%` on all shifted MWh, including COP-boost shifts). **Even partial shifting captures the bulk of `TES_8MWh` savings at `0` CAPEX:** `±2 h` (`sh2_f1_0%`) captures **`68.5%–81.6%`** (`Fix50+t200`), and `50%`-shiftable `±4 h` (`sh4_f50_0%`) captures **`54.2%–63.8%`**.
2. **Skipping `TES`'s `5%` round-trip loss flips fossil/coal grids negative on CO₂ — and cuts total electricity use under `ERA5 90 °C` (`sh4_f1_0%` `ΔElec = −0.34% to −0.81%`; `sh8` to `−0.91%`).**
   - **`DE-LU` (`CurtPB`, `0.8/8 Const 2.5`):** `TES_8MWh` *raises* CO₂ (`+0.33%` `Fix50`, `+1.22%` `legacy`), and `Li-ion 3.2 MWh_e` raises it further (`+2.27%` / `+3.02%`), whereas **`sh4_f1_0%` cuts `−2.25%` (`Fix50`) / `−1.59%` (`legacy`)** (`sh4_f25_0%`: `−1.45%`, `sh4_f50_0%`: `−2.41%`).
   - **`ERCOT HB_WEST` (`Curt1k`):** `Li-ion` flips *positive* (**`+0.42%`**), `TES_8MWh` cuts `−1.93%`, whereas **`sh4_f1_0%` cuts `−4.46%` (`2.3×` deeper)**.
   - **`AU VIC1` (`Curt1000`):** `legacy` `Li-ion` flips *positive* (`+1.86%`), `TES_8MWh` barely clears `−0.52%`, whereas **`sh4_f1_0%` cuts `−3.08%` (`5.9×` deeper)** (`Fix50`: `−9.04%` vs `−6.36%` vs `−3.77%`).
   - **`JP Kyushu` (`Curt1000`):** `sh4_f1_0%` cuts `TES`'s penalty nearly in half (`+2.84%` vs `+5.37%`; `Li-ion +7.13%`), and **`sh4_f25_0%` flips slightly negative (`−0.19%`)**.
   - **Daytime-COP bonus (`ERA5 90 °C`, `η_L = 0.42`, `0.8 MW_e`):** shifting heat from cold nights into warmer afternoons cuts annual electricity demand by **`−0.34% to −0.81%`** for `sh4_f1_0%` (`ES −0.80%`, `AU SA1 −0.78%`, `FR −0.50%`, `JP Kyushu −0.46%`, `ERCOT −0.43%`; `sh8` reaches `−0.91%` on `ES spot`), vs **`+0.99% to +1.49%`** for `TES_8MWh` (**`1.62–1.93 pp`** `TES − sh4` gap; `1.72–2.24 pp` `TES − sh8`).
3. **Storage triad ranking holds in all `24/24` grid-tariff cells, largely by construction (on a flat load, free `±4 h` shifting equals a lossless, zero-cost `8 MWh_th` tank; [`CLAIMS_CHECK.md`](CLAIMS_CHECK.md)): `±4 h` process shift (`100%` RTE, `0` CAPEX) > `8 MWh_th` TES (`95%` RTE) > `3.2 MWh_e` Li-ion (`88%` RTE).** Feeding the exact same `COP = 2.5` heat pump, `3.2 MWh_e` `Li-ion` (`0.40 MW_e`, `ΔElec = +3.94% to +4.96%`) gives up **`1.1–2.6 pp`** of bill savings and **`1.47–3.10 pp`** of CO₂ cut vs `TES_8MWh` (`min`: `JP Kyushu legacy` `6.76 − 5.29 = 1.47 pp`; `Fix50` `min 1.76 pp`; `3.9–6.0 pp` CO₂ loss vs `sh4_f1_0%`), despite costing **`1.8×–3.0×` more CAPEX than `TES`** (`~€230–€370/kWh_e × 3,200 = €736k–€1.18M` vs `€400k` TES, i.e., `4.6×–7.4×` per kWh nominal before `COP = 2.5`).
4. **Synergy check — adding a *smaller* `4 MWh_th` tank atop `±4 h` shift (`comb4_vs_sh4`) clears only low-cost unpressurized water-tank tiers (`<100 °C`), *rarely* `P5` pressurized steam tanks.** Under `Fix50+t200`, `BE_comb4` over free `±4 h` shift is `FR €17.3`, `DE-LU €28.5`, `ES €35.6`, **`NL €52.5/kWh_th`** (only `NL` clears `€50/kWh_th`), `AU SA1 AUD 53.4` (`< AUD 75`), `AU VIC1 AUD 40.6`, `ERCOT $23.3` (`< $50`), and `JP Kyushu ¥908` (`< ¥7,500`) — whereas comparing `TES_8MWh` against a **rigid** (`0`-shift) plant dramatically overstates tank value (`FR €94.1`, `DE-LU €122.2`, `ES €116.2`, `NL €147.3`, `AU SA1 AUD 488.7`, `ERCOT $72.8`, `JP Kyushu ¥16,788/kWh_th`).
5. **Real metered factory loads (`VEA_62` 1-shift, `VEA_33` 2-shift) widen the shift victory dramatically (`16/16` cells negative `BE4` / `BE8`).** Because `VEA_62` spikes at `4.30×` mean load during day shifts, `±4 h` shifting *simultaneously* shaves factory peaks and tracks renewables: `FR VEA_62 Fix50` **`€167,293` (`−39.2%` `CurtNL`) vs `TES_8MWh €100,226` (`−24.9%`, `BE4 = −€87.5/kWh_th`)**; `AU SA1 VEA_62 Fix50` **`AUD 783,958` (`−19.3%`) vs `636,947` (`−14.6%`, `BE4 = −AUD 191.8/kWh_th`)**.

All figures are AI-checked modeled HiGHS LP/MILP dispatches on public 2025 caches and `VEA 2016` profiles (`tsv=0e4a6f0394eb`); they are not metered site bills, vendor quotes, production-scheduling feasibility trials, human expert review, or realized emissions reductions (**zero PJM data, zero FX pooling**).

---

## 1. Flat `1.0 MW_th` core matrix (`Const COP = 2.5`, `0.8 MW_e`, `Fix50+t200` primary)

*Full `spot`, `legacy`, `sh4_f25_0%`, `sh4_f1_5%`, `sh8_f1_5%`, and `sh12_f1_0%` tables are in `/tmp/rgw_heat/shift_vs_tes/run_out.txt`. `TES_ANN_FACTOR = CRF(7%, 25 yr) + 1.0% FOM = 0.095811` (`CRF = 0.085811`).*

| Grid (`Cur`, `Phys`, `r0`) | `sh2_f1_0%` | `sh4_f50_0%` | **`sh4_f1_0%`** | `sh8_f1_0%` | `TES_8MWh` (`95%`) | `sh4+TES4` | `Li_3.2MWh` (`88%`) | `BE_TES` vs `rig / sh4 / comb4` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`FR`** (`EUR`, `CurtNL`, `273.9k`) | `58.9k / −24.6%` | `46.0k / −18.8%` | **`78.1k / −33.2%`** | `91.1k / −37.9%` | `72.1k / −30.5%` | `84.7k / −35.5%` | `66.3k / −27.8%` | `+94.1 / −7.7 / +17.3` |
| **`DE-LU`** (`EUR`, `CurtPB`, `398.6k`) | `73.8k / −1.0%` | `58.4k / −2.4%` | **`103.1k / −2.3%`** | `121.6k / −2.0%` | `93.7k / +0.3%` | `114.0k / −1.8%` | `84.5k / +2.3%` | `+122.2 / −12.2 / +28.5` |
| **`ES`** (`EUR`, `CurtF`, `273.7k`) | `64.2k / −5.8%` | `52.4k / −5.7%` | **`95.3k / −9.5%`** | `115.5k / −10.3%` | `89.1k / −6.9%` | `108.9k / −9.8%` | `82.9k / −4.5%` | `+116.2 / −8.1 / +35.6` |
| **`NL`** (`EUR`, `CurtNL`, `422.8k`) | `83.5k / −3.1%` | `68.4k / −5.4%` | **`122.1k / −6.7%`** | `154.5k / −7.8%` | `112.9k / −4.0%` | `142.2k / −7.2%` | `103.9k / −1.7%` | `+147.3 / −11.9 / +52.5` |
| **`AU SA1`** (`AUD`, `C1000`, `670.8k`) | `256.4k / −10.6%` | `203.1k / −10.0%` | **`382.3k / −17.1%`** | `415.5k / −20.2%` | `374.6k / −14.5%` | `402.7k / −18.9%` | `366.9k / −12.0%` | `+488.7 / −10.0 / +53.4` |
| **`AU VIC1`** (`AUD`, `C1000`, `395.0k`) | `150.7k / −5.1%` | `116.2k / −6.0%` | **`215.0k / −9.0%`** | `241.0k / −10.7%` | `207.8k / −6.4%` | `230.6k / −9.8%` | `200.4k / −3.8%` | `+271.1 / −9.4 / +40.6` |
| **`ERCOT W`** (`USD`, `Curt1k`, `147.7k`) | `42.9k / −3.2%` | `31.6k / −3.3%` | **`58.7k / −4.5%`** | `74.4k / −5.2%` | `55.8k / −1.9%` | `67.6k / −4.5%` | `53.0k / +0.4%` | `+72.8 / −3.7 / +23.3` |
| **`JP Kyushu`** (`JPY`, `C1000`, `57.4M`) | `10.44M / +2.0%` | `7.70M / +0.2%` | **`14.04M / +2.8%`** | `14.78M / +3.9%` | `12.87M / +5.4%` | `14.39M / +3.9%` | `11.73M / +7.1%` | `+16,788 / −1,535 / +908` |

*Legacy tariff highlights (`BE_TES` vs `sh4` / `comb4`): `FR TURPE7` `−8.2 / +10.9`; `DE std100` `−11.6 / +13.8` (`TES +1.22%` vs `sh4 −1.59%`); `ES 6.1TD` `−8.6 / +19.0`; `NL Liander` `−13.0 / +12.4`; `AU SA1 SAPN` `−18.3 / +43.5`; `AU VIC1 Citi` `−9.8 / +31.8` (`Li-ion +1.86%` vs `sh4 −3.08%`); `ERCOT 4CP+80r` `−3.4 / +11.9`; `JP Kyuden HV` `−1,788 / +839` (`sh4_f25_0%` cuts `Curt1000` `+0.55%` vs `Fix50 −0.19%`).*

---

## 2. `1.6 MW_e` oversizing & `ERA5 90 °C` (`η_L = 0.42`, `0.8 MW_e`, `Fix50+t200`)

| Grid (`Cur`) | Case | `sh4_f1_0%` (`ΔElec / ΔPhys`) | `sh4_f1_5%` | `sh8_f1_0%` | `TES_8MWh` (`ΔElec / ΔPhys`) | `BE4 / BE8` |
|---|---|---:|---:|---:|---:|---:|
| `FR` (`EUR`) | `1.6 MW` `Const 2.5` | `96.1k (+0.00% / −38.9%)` | `90.4k` | `126.9k (−48.5%)` | `90.2k (+3.05% / −36.2%)` | `−7.7 / −47.9` |
| `FR` (`EUR`) | `0.8 MW` `ERA5 90 °C` | `79.7k (−0.50% / −23.0%)` | `70.6k` | `90.4k (−26.3%)` | `73.2k (+1.23% / −21.1%)` | `−8.6 / −22.5` |
| `DE-LU` (`EUR`) | `0.8 MW` `ERA5 90 °C` | `104.0k (−0.40% / −0.3%)` | `90.5k` | `118.0k (−0.0%)` | `93.3k (+1.22% / +1.4%)` | `−13.9 / −32.2` |
| `ES` (`EUR`) | `0.8 MW` `ERA5 90 °C` | `106.6k (−0.80% / −6.3%)` | `98.0k` | `129.0k (−6.5%)` | `99.0k (+1.01% / −4.4%)` | `−9.9 / −39.2` |
| `NL` (`EUR`) | `0.8 MW` `ERA5 90 °C` | `123.9k (−0.34% / −1.5%)` | `110.0k` | `138.4k (−1.2%)` | `113.0k (+1.28% / +0.3%)` | `−14.3 / −33.1` |
| `AU SA1` (`AUD`) | `0.8 MW` `ERA5 90 °C` | `467.9k (−0.78% / −11.9%)` | `450.0k` | `526.7k (−12.6%)` | `447.8k (+1.11% / −9.7%)` | `−26.2 / −102.9` |
| `AU VIC1` (`AUD`) | `0.8 MW` `ERA5 90 °C` | `240.4k (−0.47% / −4.5%)` | `225.6k` | `277.6k (−3.8%)` | `228.0k (+1.36% / −2.4%)` | `−16.1 / −64.6` |
| `ERCOT W` (`USD`) | `0.8 MW` `ERA5 90 °C` | `68.6k (−0.43% / −3.0%)` | `63.9k` | `85.0k (−3.2%)` | `65.0k (+1.49% / −1.0%)` | `−4.7 / −26.1` |
| `JP Kyushu` (`JPY`) | `0.8 MW` `ERA5 90 °C` | `17.05M (−0.46% / +3.7%)` | `15.51M` | `17.64M (+4.4%)` | `15.75M (+1.32% / +5.4%)` | `−1,697 / −2,464` |

---

## 3. Real metered `VEA 2016` loads (`VEA_62`: `2.0 MW_e`, `VEA_33`: `1.6 MW_e`, `Const 2.5`)

| Grid / Profile (`Cur`) | Tariff | `r0` | **`sh4_f1_0%`** (`ΔPhys`) | `sh8_f1_0%` (`ΔPhys`) | `TES_8MWh` (`ΔPhys`) | `sh4+TES4` | **`BE4 / BE8`** |
|---|---|---:|---:|---:|---:|---:|---:|
| `FR VEA_62` (`EUR`) | `TURPE7 / Fix50` | `335k / 378k` | `97.8k (−34.2%) / 167.3k (−39.2%)` | `114.1k / 193.0k` | `68.7k (−22.9%) / 100.2k (−24.9%)` | `107.4k / 183.3k` | `−38.1 / −87.5` (`BE8 −59/−121`) |
| `FR VEA_33` (`EUR`) | `TURPE7 / Fix50` | `312k / 325k` | `79.4k (−34.0%) / 122.9k (−38.4%)` | `97.1k / 149.0k` | `71.1k (−29.0%) / 108.8k (−32.8%)` | `88.8k / 135.5k` | `−10.8 / −18.4` (`BE8 −34/−53`) |
| `DE-LU VEA_62` (`EUR`) | `std100 / Fix50` | `540k / 473k` | `129.8k (+2.0%)\* / 171.4k (−2.1%)` | `149.3k / 216.1k` | `92.9k (−1.0%) / 107.3k (−1.6%)` | `144.9k / 192.4k` | `−48.1 / −83.6` (`BE8 −74/−142`) |
| `DE-LU VEA_33` (`EUR`) | `std100 / Fix50` | `479k / 450k` | `89.0k (+3.0%) / 146.6k (−1.1%)` | `104.8k / 188.6k` | `83.7k (+1.7%) / 122.5k (−0.3%)` | `99.8k / 168.1k` | `−6.9 / −31.4` (`BE8 −28/−86`) |
| `ES VEA_62` (`EUR`) | `6.1TD / Fix50` | `350k / 340k` | `139.9k (−10.1%) / 172.1k (−11.6%)` | `162.7k / 195.9k` | `84.5k (−6.7%) / 110.4k (−7.2%)` | `154.2k / 191.7k` | `−72.3 / −80.6` (`BE8 −102/−112`) |
| `ES VEA_33` (`EUR`) | `6.1TD / Fix50` | `320k / 308k` | `107.2k (−9.3%) / 132.2k (−10.3%)` | `134.4k / 163.1k` | `90.8k (−6.9%) / 111.9k (−7.6%)` | `123.2k / 153.2k` | `−21.4 / −26.5` (`BE8 −57/−67`) |
| `AU SA1 VEA_62` (`AUD`) | `SAPN / Fix50` | `590k / 1,012k` | `169.6k (−13.6%) / 784.0k (−19.3%)` | `191.7k / 803.3k` | `141.7k (−11.3%) / 636.9k (−14.6%)` | `191.4k / 807.1k` | `−36.5 / −191.8` (`BE8 −65/−217`) |
| `AU SA1 VEA_33` (`AUD`) | `SAPN / Fix50` | `773k / 869k` | `338.9k (−14.6%) / 608.9k (−18.9%)` | `379.8k / 649.2k` | `317.4k (−12.7%) / 529.6k (−15.4%)` | `366.2k / 640.3k` | `−28.0 / −103.5` (`BE8 −81/−156`) |

*\*On `DE-LU std100`, static annual peak pricing pushes daytime `VEA_62` shifts into fossil night hours (`CurtPB +2.0%`), whereas `Fix50+t200` flips it strictly negative (`−2.1%`).*

---

## 4. Verification, bug caught during build, reproduce & limits

- **Cross-asset self-dumping loophole caught & fixed:** In `sh4+TES4` on `AU SA1 [spot]`, allowing `shift` to zero out `q_t` on a *positive-price* hour (`t=19`, `lp = +AUD 25`) let the unguarded LP run `c_19 = d_19 = 1.0, e_19 = 0.0` solely to destroy excess negative-priced heat inside `TES` (`max_sim = 1.0`!). Adding the exact physical causality constraints **`c_t ≤ cop_t × e_t`** (TES charges only from HP) and **`d_t ≤ q_t`** (TES discharges only to serve actual demand) in **both** LP and MILP drove `max_sim` from `1.0 → 0.0e+00` across all `18/18` pre-flight cases and the entire full run.
- **Global LP checks:** `max|rebill − LP| = 0.000001` native units, `max_sim = 0.00e+00`, heat/shift conservation `< 1e-5`, cyclic TES closure `< 1e-5`.
- **Exact HiGHS MILP exclusivity checks (`Comb sh4+TES4`, `spot`, `≤ floor_val` bins, `gap ≤ 8.8e-6`):**
  - `FR` (`211` bins): `guardLP €141,040.64` vs `MILP €141,041.33` (`diff −€0.69`, `neg_dis 0.0`, `sim 0.0e+00`).
  - `DE-LU` (`115` bins): `diff −€1.23` (`neg_dis 0.0`, `sim 0.0e+00`).
  - `AU SA1` (`1,593` bins): `diff +AUD 9.17` (`neg_dis 132.5`, `sim 9.3e-12`, `gap 1.6e-6`).
  - `ERCOT HB_WEST` (`644` bins): `diff +$8.96` (`neg_dis 93.4`, `sim 3.7e-13`, `gap 8.8e-6`).
  - `JP Kyushu no-levy` (`437` bins `≤ ¥10.01`): `diff −¥27.07` (`neg_dis 0.0`, `sim 0.0e+00`, `gap 1.1e-6`).

```bash
python3 -u projects/industrial-heat/marginal/process_shift_vs_tes.py
```

**Limits and remaining uncertainties:**
- **Epistemic status:** AI-check modeled LP/MILP simulations only; no metered site bills, vendor quotes, production-scheduling feasibility trials, human expert review, or realized emissions reductions (**zero PJM data, zero FX pooling**).
- **Real-world scheduling friction:** Batch shifting treats `f ∈ {25%, 50%, 100%}` as continuously divisible with `0%` or `5%` energy penalty and **zero** labor-overtime, product-spoiling, shelf-life, CIP sanitation, or upstream/downstream bottleneck cost — in continuous chemical/food lines, `f = 100%` is unattainable, whereas `sh4_f25_0%`–`sh4_f50_0%` represent realistic partial-batch ceilings.
- **Equal `cap_e` & foresight:** `VEA_62`/`VEA_33` hold `cap_e` equal (`2.0 / 1.6 MW_e`) across rigid, shifted, and TES; real greenfield sites could downsize the heat pump slightly with `TES` or shifting (see [`REAL_LOAD_VFD.md`](REAL_LOAD_VFD.md)). Annual LPs assume oracle price/scarcity foresight; `comb4` ignores pipework/HX fixed skid premiums at `4 MWh_th`; `Li-ion` omits degradation/replacement CAPEX beyond 25 yr (further favoring shift and TES).

[Back to marginal-rate test](README.md) · [Real load & VFD](REAL_LOAD_VFD.md) · [Global e-boiler & rev-neut](GLOBAL_EBOILER_REVNEUT.md) · [Industrial heat](../README.md)
