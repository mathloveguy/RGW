# Great Britain (`GB`, `GBP`), Austria (`AT`, `EUR`) & Switzerland (`CH`, `CHF`): industrial heat audit (2024–2025)

**P5 · Completing Europe's missing major industrial-heat archetypes across three distinct regulatory and grid-physics regimes — strictly in native ex-VAT currencies (`GBP` for `GB`, `EUR` for `AT`, `CHF` for `CH`; zero cross-grid FX pooling, zero PJM data). `IE(SEM)` on `energy-charts.info` returned a non-`CC BY 4.0` license (`"The data provided herein is for private and internal use only..."`) and is explicitly excluded from automated modeling.**

Every grid is brought up to Wave 3–6 parity (`E-boiler 1.5/8, 2.0/8, 4.0/24` vs `HTHP 90/120 °C` vs `Gas`, `Basis A Fix50 + pwl_90` vs legacy host tariffs, dual-fuel free-riding, strictly causal `2024 → 2025` transition, grid-connection CAPEX break-even, `AT` `Q4 2025` `15-min` vs `1 h`, `GB` `50/50` split-`T` cascade, and exact HiGHS MILP exclusivity checks). Five findings stand out:

1. **`GB` (`GBP` ex-VAT): high levies (`£40–£55/MWh`) and a CCGT-heavy margin (`326.2 kg/MWh` `EmpMEF` at `£40–£100/MWh`, `68%` of half-hours) block air-source electrification — and `CCL £7.75` alone makes `E-boiler 2.0/8` beat gas *while raising physical CO₂*!** At `£45/MWh_Hi` gas (`£50.00/MWh_th`, matching `uk_dispatch.py`), `spot_lev40` leaves *all* air-source options above gas (`E-b 1.5/8 £54.16`, `E-b 2.0/8 £54.36`, `HP90a £60.36`, `HP120a £63.68`); under `CCL £7.75` (`EII`-relief floor), **`E-b 2.0/8` beats gas (`£49.70` vs `£50.00`) yet raises physical CO₂ by `+5.4%`** (and `+7.8%` / `+8.4%` at `DESNZ £53` / `UK ETS £54.69` gas!). Only **`HP120w` (`COP = 3.0` waste heat)** delivers deep low-cost abatement (`£41.36`, `−43.4% Phys`, `−£89/t` at `CCL £7.75`; `£55.40`, `−40.7%`, `+£59/t` at `Fix50+pwl90+40`). On a `50/50` split-`T` cascade (`Fix50+pwl90+40`), `E-b 2.0/8` (`£57.44, −2.7%`) still beats `Stack .5+1.5/4+4` (`£60.70, −5.1%`) and `HP 0.5/8` (`£60.18, −2.8%`).
2. **`AT` (`EUR` ex-VAT): a `NE5` (`MV`) vs `NE3` (`110 kV` HV) voltage-level chasm — *both* `Wiener Netze NE5` and `Netz OÖ NE5` keep `E-boilers` at `100.0%` gas, while `NE3` (`110 kV`) unlocks `77.7%` gas (`€72.88`) — and `Fix50 + pwl_90` lets `E-b 2.0/8` *beat* gas (`€70.23` vs `€70.58`)!** `Wiener Netze NE5` (`€55,320/MW-yr + €14.85/MWh`) and `Netz OÖ NE5` (`€54,240/MW-yr + €14.20/MWh`) impose nearly identical `MV` barriers (`100.0%` gas on all e-boilers; `HP90a` `52.4%–53.2%` gas). Moving up to `Netz OÖ NE3` (`110 kV`, `€24,120/MW-yr + €4.80/MWh`) lowers `E-b 2.0/8` to `77.7%` gas (`€72.88, −5.6% Phys, 78% R_ref`), though `NE1–NE3` carries a **`€60,524.03/yr`** fixed `EAG-Förderpauschale` (`BGBl. II Nr. 416/2024`, `+€6.91/MWh_th` standalone vs `€8,992.14/yr` / `+€1.03/MWh_th` at `NE5`), so `NE3` only pays off behind a shared large-plant HV meter. Moving to `Fix50 + pwl_90` (`R_ref = €81,816/yr`) cuts `E-b 2.0/8` to **`€70.23` (`−22.0% AvgCI, −5.2% Phys, −€30/t`)**, beating `HP90a` (`€74.05, −21.7% Phys, +€71/t`) with a **`+€1,124/kW_e`** grid-connection break-even vs `HP120a`.
3. **`CH` (`CHF` ex-VAT): `CHF 120/t` CO₂ levy drives electrification — yet `EmpMEF = 0.0` domestically masks European cross-border balancing!** Domestic `AvgCI = 23.0 kg/MWh` vs **`impCI = 63.4 kg/MWh`** (net power swings `−7,495` to `+5,511 MW`, mean `−28.0 MW`). At `Gas = CHF 81.04/MWh_th` (`CHF 120/t` levy), `spot_fed32.4` puts both `E-b 2.0/8` (`CHF 80.01, −4.5% Phys`) and `HP90a` (`CHF 80.51, −28.4% Phys, −CHF 8/t`) below gas; under `Fix50+pwl90`, `HP90a` (`CHF 85.46`) cuts **`6.3×` more import-adjusted CO₂** than `E-b 2.0/8` (`CHF 84.96`, `−28.4%` vs `−4.5%`). Granting `EnAW/ETS` CO₂-levy exemption (`CHF 54.16/MWh_th`) raises `HP90a` gas share from `37.5%` to **`80.8%`**.
4. **Universal dual-fuel free-riding & strictly causal `2024 → 2025` `pwl_90` behavior:** Across *all three grids* (`GB`, `AT`, `CH`), **`naive_top200` (`α = 0`) collects `0%` `R_ref` from every dual-fuel hybrid (`18/18` rows)**, whereas `Fix50` restores `50%` with near-identical dispatch. Causal `2024 → 2025` `pwl_90` slashes 1-full-hour sustained `1hSpk` by **`227×–345×`** vs `top200_cliff` (`GB £134,970 → £595/MW`, `AT €204,540 → €874/MW`, `CH CHF 216,900 → CHF 628/MW` at `α=0`), while exposing real inter-annual `NL` drift under `Fix50`: **`GB 109.6%`, `AT 131.3%` (tight 2025 hydro/winter `NL`), and `CH 77.4%`** (reinforcing Wave 6's `tu+r365` closed-loop true-up).
5. **`AT` `Q4 2025` `15-min` SDAC check (exact DST `2,209 h` = `8,836 × 15-min`):** Quarter-hourly dispatch reduces Q4 operating cost by only **`−€484` (`−0.31%`)** on `E-b 2.0/8` and **`−€1,225` (`−0.83%`)** on `HP90a 0.8/8` — confirming hourly aggregation is tight for Austrian thermal storage.

All figures are AI-checked modeled LP/MILP simulations on public `2024–2025` datasets; they do not represent site bills, vendor quotes, human expert review, or realized emissions (**zero PJM data**).

---

## 1. Provenance, licensing, FX & grid-physics diagnostics

- **`IE(SEM)` excluded:** `energy-charts.info` `bzn=IE(SEM)` returned `"The data provided herein is for private and internal use only"` (not `CC BY 4.0`).
- **FX policy (zero cross-grid pooling):** `AT` uses native `EUR`. Single disclosed ECB `2025` annual averages convert *only* `DEA` equipment CAPEX for `GB` (`EUR/GBP = 0.8568`) and `SMARD` wholesale + `DEA` CAPEX for `CH` (`EUR/CHF = 0.9370`).
- **Data completeness & SHA-256 (`18` JSONs in `/tmp/rgw_heat/gb_ie_at/`):**
  - `GB`: `NESO` + `Elexon APXMIDP` (`neso_mix_2024=e6183a67fcbc`, `2025=11149686c925`; `elexon_mid_2024=6078adf459e6`, `2025=506630161513`; `era5_gb_birmingham=44a0344c82fa`). `2025` matches `projects/industrial-heat/gb2025.csv` bit-for-bit (`17,520` HH, `0` missing). Upstream Elexon `2024` omits `1/17,568` HH slot (`2024-04-13T07:00:00Z`), linearly interpolated.
  - `AT`: `energy-charts.info` `CC BY 4.0` SMARD.de (`ec_price_at_2024=96a4c5978176`, `2025=70f59a432bb7` `15,387` raw pts incl. Q4 `15-min`; `ec_pp_at_2024=4d0ab76888e4`, `2025=411b28f7a5bd`, `nl_NaN=0`; `era5_vienna=7ca63b6ea982`, `era5_linz=0d1447fd2dd3`).
  - `CH`: `energy-charts.info` `CC BY 4.0` SMARD.de (`ec_price_ch_2024=c8c9a150d638`, `2025=bcca228f89b6` `8,760` h; `ec_pp_ch_2024=e381a03242fc`, `2025=293089e32434`, `nl_NaN=0`; `era5_zurich=a12a037538b7`).

| Grid (`Cur`, `T × dt`) | Mean spot | `≤ 0` hrs | `T_air` (`°C`) | `AvgCI` (`impCI`) | `EmpMEF` bins (`kg/MWh`, `r_gas`) |
|---|---:|---:|---:|---:|---|
| **`GB`** (`GBP`, `17,520 × 0.5 h`) | `£79.81` | `250.0 h` | `11.26` | `126.8` | `≤0`: `105.5` (`0.38`) · `0–40`: `154.4` (`0.49`) · `40–100`: `326.2` (`0.85`, `n=11,911`) · `>100`: `292.1` (`0.80`) |
| **`AT`** (`EUR`, `8,760 × 1.0 h`) | `€98.94` | `448.0 h` | `11.63` | `61.3` (`102.7`) | `≤0`: `5.8` (`0.20`) · `0–60`: `12.8` (`0.30`) · `60–120`: `43.6` (`0.44`) · `>120`: `46.6` (`0.47`) |
| **`CH`** (`CHF`, `8,760 × 1.0 h`) | `CHF 95.28` | `309.0 h` | `10.75` | `23.0` (`63.4`) | `0.0` (`0.00`) across all 4 bins (negligible domestic fossil; cross-border balancing) |

*(Gas EF = `224.0 kg CO₂/MWh_th` on EU P5 LHV basis; UK GCV basis in `uk_dispatch.py` is `200.0 kg/MWh_th`. `PhysMEF`: `GB` = `0` at `≤£0`, `394` CCGT, `550` at `≥£150`; `AT` = `0` at `≤€0` or net-export & gas `<150 MW`, else `400`; `CH` = `0` at `≤CHF 0` or net-export, else `400` European import proxy. `ec_cbpf_{at,ch}_2025.json` (`0bd341e62cdf`, `d12416329525`) are raw GW backup checks unused by the solver.)*

---

## 2. Native-currency `1.0 MW_th` parity (`LCOH` / `Gas%` / `ΔPhys%` / `Ab_Phy`)

*(Full `7 × tariff` tables in `/tmp/rgw_heat/gb_ie_at/run_out.txt`; `max|rebill−LP| = 0.000` across every row.)*

### 2A. Great Britain (`GB`, `GBP` ex-VAT · Gas `£50.00/MWh_th` · `R_ref = £53,988/yr` · `COP_90=1.75`, `COP_120=1.41`)

| Tariff | `HP90a 0.8/8` | `HP120a 0.8/8` | `HP120w 0.8/8` | `E-b 1.5/8` | `E-b 2.0/8` | `E-b 4.0/24` |
|---|---|---|---|---|---|---|
| `spot_ccl7.75` | `55.18 / 48.1% / −4.7%` | `60.37 / 79.5% / +0.6%` | **`41.36 / 0.3% / −43.4%`** | `50.16 / 83.7% / +5.6%` | `49.70 / 81.4% / +5.4%` | `55.28 / 71.8% / +5.5%` |
| `spot_lev40` | `60.36 / 82.6% / −4.2%` | `63.68 / 89.2% / −1.6%` | `52.22 / 5.3% / −41.5%` | `54.16 / 92.8% / −1.8%` | `54.36 / 91.3% / −2.7%` | `62.73 / 85.4% / −6.2%` |
| `spot_lev55` | `61.65 / 86.6% / −4.2%` | `64.63 / 92.7% / −2.4%` | `56.81 / 16.9% / −36.9%` | `54.84 / 98.0% / −2.0%` | `55.22 / 97.5% / −2.5%` | `64.22 / 95.7% / −4.3%` |
| `duos_rag+40` (`%R_ref`) | `60.83 / 84.5% / −4.1%` (`7%`) | `64.01 / 90.3% / −1.8%` (`5%`) | `54.09 / 8.9% / −40.0%` (`26%`) | `54.42 / 94.5% / −2.3%` (`3%`) | `54.69 / 93.1% / −3.2%` (`4%`) | `63.29 / 88.2% / −6.7%` (`6%`) |
| `e7_static` (`£60/140`) | `58.51 / 60.8% / +0.9%` | `63.85 / 68.0% / +7.9%` | `47.64 / 0.0% / −41.1%` | `55.09 / 100.0% / 0.0%` | `55.53 / 100.0% / 0.0%` | `64.82 / 100.0% / 0.0%` |
| `naive_top200+40` | `60.36 / 82.6% / −4.2%` (**`0%`**) | `63.68 / 89.2% / −1.6%` (**`0%`**) | `52.22 / 5.4% / −41.5%` (**`0%`**) | `54.16 / 92.8% / −1.8%` (**`0%`**) | `54.36 / 91.3% / −2.7%` (**`0%`**) | `62.73 / 85.4% / −6.2%` (**`0%`**) |
| **`fix50_pwl90+40`** | `63.44 / 82.6% / −4.2%` (`50%`) | `66.76 / 89.2% / −1.6%` (`50%`) | `55.40 / 7.3% / −40.7%` (`50%`) | `57.24 / 92.8% / −1.8%` (`50%`) | `57.44 / 91.3% / −2.7%` (`50%`) | `65.81 / 85.4% / −6.2%` (`50%`) |

- **Gas sensitivities (`E-b 2.0/8` | `HP90a`):** `DESNZ £53` (`£58.89/MWh_th`): `spot_ccl7.75 £56.81 (+7.8%) | £58.09 (−3.9%)`; `fix50_pwl90+40 £65.42 (−0.3%) | £70.48 (−4.5%)`. `£45 + UK ETS £48.05/t` (`£60.76/MWh_th`): `spot_ccl7.75 £58.28 (+8.4%) | £58.47 (−3.7%)`; `fix50_pwl90+40 £67.07 (+0.2%) | £71.84 (−4.7%)`.
- **Grid-connection BE (`25 yr`, `7%` WACC, `£/kW_e` above `0.80 MW_e`):** `fix50_pwl90+40` / `spot_lev40` `E-b 2.0/8`: **`+£792/kW_e`** vs `HP120a` (`−£174` / `−£182` vs `HP120w`); `spot_ccl7.75`: **`+£907/kW_e`** vs `HP120a` (`−£710` vs `HP120w`); `E-b 4.0/24`: `+£30` to `+£162/kW_e` vs `HP120a`.
- **`50/50` split-`T` cascade (`75/130 °C`, `fix50_pwl90+40`):** `E-b 2.0/8 £57.44 (−2.7%)` beats `HP 0.5/8 £60.18 (−2.8%)` and `Stack .5+1.5/4+4 £60.70 (−5.1%)`.

### 2B. Austria (`AT`, `EUR` ex-VAT · Gas `NEHG €55/t = €70.58/MWh_th` · `R_ref = €81,816/yr` · `COP_90=1.77`, `Linz 1.75`)

| Tariff | `HP90a 0.8/8` | `HP120a 0.8/8` | `HP120w 0.8/8` | `E-b 1.5/8` | `E-b 2.0/8` | `E-b 4.0/24` |
|---|---|---|---|---|---|---|
| `ne5_wien` (`%R_ref`) | `79.82 / 53.2% / −20.5%` (`103%`) | `87.12 / 79.6% / −8.4%` (`83%`) | `60.44 / 0.3% / −52.8%` (`114%`) | `76.51 / 100.0% / 0.0%` (`0%`) | `77.04 / 100.0% / 0.0%` (`0%`) | `87.87 / 100.0% / 0.0%` (`0%`) |
| `ne5_ooe` (`MV`, `%R_ref`) | `79.53 / 52.4% / −20.6%` (`101%`) | `86.92 / 79.3% / −8.6%` (`81%`) | `60.09 / 0.3% / −52.8%` (`110%`) | `76.51 / 100.0% / 0.0%` (`0%`) | `77.04 / 100.0% / 0.0%` (`0%`) | `87.87 / 100.0% / 0.0%` (`0%`) |
| `ne3_ooe_110kV` (`%R_ref`) | `73.55 / 41.9% / −21.8%` (`44%`) | `82.25 / 72.7% / −9.9%` (`36%`) | `53.66 / 0.2% / −53.1%` (`45%`) | `73.09 / 82.4% / −4.2%` (`59%`) | `72.88 / 77.7% / −5.6%` (`78%`) | `81.48 / 63.7% / −9.9%` (`138%`) |
| `spot_eabg15` | `69.37 / 36.3% / −21.6%` | `78.77 / 68.0% / −10.7%` | **`49.42 / 0.1% / −53.1%`** | `67.55 / 81.5% / −3.8%` | **`65.56 / 76.7% / −5.2%`** | `67.35 / 60.5% / −10.7%` |
| `naive_top200` | `69.37 / 36.3% / −21.6%` (**`0%`**) | `78.77 / 68.0% / −10.7%` (**`0%`**) | `49.43 / 0.2% / −53.1%` (**`0%`**) | `67.55 / 81.5% / −3.8%` (**`0%`**) | `65.56 / 76.7% / −5.2%` (**`0%`**) | `67.35 / 60.5% / −10.7%` (**`0%`**) |
| **`fix50_pwl90`** | `74.05 / 36.4% / −21.7%` (`50%`) | `83.44 / 68.1% / −10.7%` (`50%`) | `54.58 / 2.2% / −52.2%` (`51%`) | `72.22 / 81.5% / −3.8%` (`50%`) | **`70.23 / 76.7% / −5.2%`** (`50%`) | `72.02 / 60.5% / −10.7%` (`50%`) |

- **Fixed `EAG-Förderpauschale` (`BGBl. II Nr. 416/2024`):** `€8,992.14/yr` (`+€1.03/MWh_th`) per `NE5` meter vs **`€60,524.03/yr`** (`+€6.91/MWh_th` standalone) for `NE1–NE3` (omitted from marginal dispatch; `10.32%` `EAG-Förderbeitrag` is `BGBl. II Nr. 419/2024`).
- **Gas band (`fix50_pwl90`, `E-b 2.0/8`):** `€55/MWh_th` → `€58.07` (`79.4%` gas); `EU ETS €73.43/t` (`€74.71/MWh_th`): `€73.38` (`75.9%` gas); `€85/MWh_th` → `€81.02` (`72.1%` gas).
- **Grid-connection BE (`€/kW_e` above `0.80 MW_e`):** `E-b 2.0/8`: **`+€1,124/kW_e`** vs `HP120a` (`−€1,331` to `−€1,373` vs `HP120w`); `E-b 4.0/24`: **`+€364/kW_e`** vs `HP120a`.
- **`Q4 2025` `15-min` vs `1 h` (`8,836 × 15m` vs `2,209 × 1h` incl. Oct 26 DST):** `E-b 2.0/8` `−€484` (`−0.31%`, `€153,975 → €153,491`); `HP90a 0.8/8` `−€1,225` (`−0.83%`, `€147,628 → €146,404`).

### 2C. Switzerland (`CH`, `CHF` ex-VAT · Gas `CHF 120/t` = `CHF 81.04/MWh_th` · `R_ref = CHF 86,760/yr` · `COP_90=1.75`)

| Tariff | `HP90a 0.8/8` | `HP120a 0.8/8` | `HP120w 0.8/8` | `E-b 1.5/8` | `E-b 2.0/8` | `E-b 4.0/24` |
|---|---|---|---|---|---|---|
| `ekz_16l` (`%R_ref`) | `88.37 / 59.5% / −23.6%` (`49%`) | `94.61 / 88.1% / −6.3%` (`17%`) | `64.87 / 0.2% / −61.6%` (`68%`) | `83.99 / 93.2% / −2.7%` (`9%`) | `83.74 / 91.4% / −3.6%` (`11%`) | `91.10 / 84.9% / −6.7%` (`20%`) |
| `ekz_16ls` (`%R_ref`) | `90.79 / 75.5% / −14.0%` (`59%`) | `95.61 / 90.7% / −5.2%` (`28%`) | `70.50 / 0.5% / −58.6%` (`139%`) | `85.43 / 94.6% / −3.0%` (`20%`) | `85.59 / 93.1% / −3.9%` (`25%`) | `94.47 / 87.4% / −7.9%` (`47%`) |
| `spot_fed32.4` | `80.51 / 37.5% / −28.4%` | `90.38 / 70.9% / −12.4%` | **`55.90 / 0.0% / −56.0%`** | `81.08 / 87.1% / −3.5%` | **`80.01 / 83.6% / −4.5%`** | `84.46 / 71.9% / −8.3%` |
| `naive_top200` | `80.51 / 37.5% / −28.4%` (**`0%`**) | `90.38 / 70.9% / −12.4%` (**`0%`**) | `55.91 / 0.0% / −56.0%` (**`0%`**) | `81.08 / 87.1% / −3.5%` (**`0%`**) | `80.01 / 83.6% / −4.5%` (**`0%`**) | `84.46 / 71.9% / −8.3%` (**`0%`**) |
| **`fix50_pwl90`** | `85.46 / 37.5% / −28.4%` (`50%`) | `95.34 / 70.9% / −12.4%` (`50%`) | `61.01 / 0.2% / −56.0%` (`51%`) | `86.03 / 87.1% / −3.5%` (`50%`) | `84.96 / 83.6% / −4.5%` (`50%`) | `89.41 / 71.9% / −8.3%` (`50%`) |

- **CO₂-levy-exempt (`EnAW/ETS`, `Gas = CHF 54.16/MWh_th`, `fix50_pwl90`):** `E-b 2.0/8 CHF 61.99` (`87.1%` gas) | `HP90a CHF 69.14` (`80.8%` gas).
- **Grid-connection BE (`CHF/kW_e` above `0.80 MW_e`):** `E-b 2.0/8`: **`+CHF 883/kW_e`** vs `HP120a` (`−CHF 2,038` to `−CHF 2,051` vs `HP120w`); `E-b 4.0/24`: **`+CHF 189/kW_e`** vs `HP120a`.

---

## 3. Strictly causal `2024 → 2025` transition & exact HiGHS MILP checks

| Grid (`Cur`) | `α` | `top200_cliff` (`Stat` / `AE_HP` / `Eb2/8` / `1hSpk`) | **`pwl_90`** (`Stat` / `AE_HP` / `Eb2/8` / `1hSpk`) |
|---|---|---|---|
| `GB` (`GBP`) | `0.00` | `100.0% / 48.4% / 0.0% / £134,970` | `119.3% / 30.9% / 0.0% /` **`£595`** (`227×` lower) |
| `GB` (`GBP`) | `0.50` | `100.0% / 74.2% / 50.0% / £67,485` | **`109.6%`** `/ 65.7% / 50.0% /` **`£297`** (`227×` lower) |
| `AT` (`EUR`) | `0.00` | `100.0% / 48.4% / 0.0% / €204,540` | `162.7% / 33.1% / 0.0% /` **`€874`** (`234×` lower) |
| `AT` (`EUR`) | `0.50` | `100.0% / 74.2% / 50.0% / €102,270` | **`131.3%`** `/ 66.7% / 50.0% /` **`€437`** (`234×` lower) |
| `CH` (`CHF`) | `0.00` | `100.0% / 0.0% / 0.0% / CHF 216,900` | `54.9% / 3.1% / 0.0% /` **`CHF 628`** (`345×` lower) |
| `CH` (`CHF`) | `0.50` | `100.0% / 50.0% / 50.0% / CHF 108,450` | **`77.4%`** `/ 51.8% / 50.0% /` **`CHF 314`** (`345×` lower) |

*(Note: `GB` `1hSpk` reports a full sustained 1-hour spike `2 × 0.5 h = £595 / £297` per `MW_e`; the single `0.5 h` HH charge under `pwl_90` is half that, `~£297 / £149`.)*

- **Exact HiGHS MILP exclusivity checks (`E-b 2.0/8`, pure wholesale spot, all `net_mc ≤ 0` slots binary):**
  - `GB`: `472` bins · `guardLP = £372,947.73` (`sim 0.0e+00`, `err 0.0000`) · `MILP = £372,943.19` (`sim 0.0e+00`, `neg_dis 1.5 MWh_th`, `gap 0.0e+00`) · `diff = +£4.54`.
  - `AT`: `309` bins · `guardLP = €483,092.94` · `MILP = €483,092.94` (`sim 0.0e+00`, `neg_dis 0.0`, `gap 0.0e+00`) · **`diff = +€0.00`**.
  - `CH`: `280` bins · `guardLP = CHF 582,701.44` · `MILP = CHF 582,701.44` (`sim 0.0e+00`, `neg_dis 0.0`, `gap 0.0e+00`) · **`diff = −CHF 0.00`**.

```bash
python3 -u projects/industrial-heat/marginal/gb_ie_at_dispatch.py
```

**Limits and remaining uncertainties:**
- **Benchmarks & regional proxies:** `GB` `DUoS RAG` (`£100/£15/£2`), `lev40/55`, and `£45/MWh_Hi` gas inherit `uk_dispatch.py` / policy-proxy values rather than a specific DNO MPAN statement; `AT` `EAG-Förderbeitrag` (`BGBl. II Nr. 419/2024`) applies `10.32%` to each regional `NE5`/`NE3` tariff (official basis uses Austrian-average per voltage level); `AT` gas proxies `CEGH` via `THE_2025_MONTHLY_HS`; `CH` applies `ECB 2025 EUR/CHF = 0.9370` to both `2024` and `2025` SMARD prices and uses `EKZ 16L/16LS` (one DSO).
- **Exclusions & modeling assumptions:** `IE(SEM)` is excluded due to non-`CC BY 4.0` license. Synthetic flat `1.0 MW_th` load, oracle foresight, `DEA 302.a/b` direct nominal (ex-`+20%` indirect, `2019 EUR` FOM/VOM), and `AT`/`CH` `400 kg/MWh` marginal-import/fossil proxies simplify real multi-area European dispatch and Alpine reservoir opportunity cost. Epistemic status: **AI-check modeled simulation only** (no site bills, equipment quotes, human expert review, or realized emissions).

[Back to marginal-rate test](README.md) · [Cascade HP + E-boiler](CASCADE_HP_EB.md) · [Industrial heat](../README.md)
