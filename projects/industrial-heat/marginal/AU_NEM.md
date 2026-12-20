# Australia NEM (`SA1`, `VIC1`, `NSW1`, `QLD1`, `TAS1`) industrial heat-pump, thermal-storage & DNSP tariff audit

**P5 · Real 2024–2025 AEMO Nemweb 5-minute dispatch prices, semi-scheduled curtailment, SCADA unit-level generation mix, Australian ERA5 COP, and 2025–26 DNSP tariffs (`SA Power Networks LBAD`, `CitiPower CLLV1`, `Ausgrid EA305`).** Extending P5 to a sixth contrasting grid family — Australia's National Electricity Market, spanning **ultra-high solar/wind with gas (`SA1`: `29.9%` of hours `≤ AUD 0/MWh`, `AvgCI_SCADA = 135.2 kg/MWh`)**, **brown coal + wind/solar (`VIC1`: `23.7% ≤ $0`, `716.1 kg/MWh`)**, **black coal + solar (`NSW1`: `12.3% ≤ $0`, `596.8 kg/MWh`; `QLD1`: `18.6% ≤ $0`, `658.3 kg/MWh`)**, and **hydro-dominated `TAS1` (`3.7% ≤ $0`, `8.9 kg/MWh`)** — reveals four decisive results (all costs in **AUD, ex-GST** unless noted):

1. **Wholesale-exposed `0.8 MW_e / 8 MWh_th` (`95%` RTE, `0.1%/h` standing loss) thermal storage cuts curtailment-aware marginal CO₂ across *all four* mainland NEM regions in both 2025 and 2024 — and retains substantial cuts even at 1,000 MW fleet scale.** Using actual 2025 AEMO semi-scheduled curtailment (`SS_SOLAR_UIGF − CLEAREDMW` + `SS_WIND_UIGF − CLEAREDMW`: `1.68 TWh` in `SA1`, `2.50 TWh` in `VIC1`, `1.84 TWh` in `NSW1`, `1.40 TWh` in `QLD1`), `Curt10 / Curt100 / Curt1000` moves by **`−27.05% / −25.03% / −13.67%`** in `SA1`, **`−15.02% / −14.19% / −5.80%`** in `VIC1`, **`−8.04% / −7.90% / −4.33%`** in `NSW1`, and **`−16.48% / −15.66% / −7.19%`** in `QLD1` (`TAS1`: `+0.27% / +1.63% / +1.85%` due to tiny `0.01 TWh` semi-scheduled curtailment, though `CurtNL = −28.37%`). Replicating in 2024 (`8,784` hrs, 2025 MEF proxy) preserves every mainland sign (`Curt10 / Curt1000`: `SA1 −21.60% / −6.13%`, `VIC1 −19.86% / −8.37%`, `NSW1 −4.19% / −1.77%`, `QLD1 −12.08% / −5.21%`). On **uncurtailed `AvgCI`** (`+2.33%` to `+2.47%`) and **uncurtailed fossil (`Foss`)** (`+0.41%` to `+8.95%`), constant-COP storage raises emissions due to round-trip losses and coal-vs-gas timing (`VIC1` brown coal runs heavily during `≤ $0` hours: `dCoal/dNL = 0.42–0.52`).
2. **DNSP demand-charge design decides both bill savings and whether coal-heavy grids flip CO₂-positive.**
   - In **`SA1`**, the AER-approved **SA Power Networks `LBAD` (2025–26, ex-GST)** preserves negative curtailment-aware CO₂ (`Curt10 / Curt1000`: **`−23.95% / −11.71%`** const, `−22.19% / −11.24%` Adelaide ERA5 `90 °C`, saving **`AUD 239,892/yr`** const / `AUD 270,054/yr` ERA5, `4.8–9.6 yr` / `3.5–6.1 yr` payback). A revenue-neutral **Solar Sponge** (`10:00–15:00` volumetric `$0`, Anytime demand dropped, `1.293×` const / `1.284×` ERA5 scale) jumps savings to **`AUD 335,572/yr`** (`3.4–6.9 yr`) / **`AUD 359,712/yr`** (`2.6–4.6 yr`), while revenue-neutral **`top200_nl`** (replacing all `LBAD` network fees with a top-200 residual-load scarcity adder of `AUD 790,186/MW-yr` const / `693,140` ERA5) saves **`AUD 532,632/yr` (`79.4%`, `2.2–4.3 yr`)** / **`AUD 594,711/yr` (`77.3%`, `1.6–2.8 yr`)** and keeps full `Curt10 / Curt1000 = −27.20% / −14.45%`. Only a **static TOU tariff** (`AUD 100 / 220/MWh`, blind to negative RRP) flips `SA1` sharply CO₂-positive (**`+15.25% / +9.89%`** const; `+4.40% / +2.79%` ERA5).
   - In **`VIC1`**, the indicative **CitiPower `CLLV1` structure** (with its Dec–Mar `13:00–16:00` summer-afternoon demand charge colliding with midday solar surplus) **flips `CurtNL` from `−4.26%` (`rrp+env`) to `+3.13%`**, shrinks `Curt10` from `−15.05%` to `−5.69%`, cuts `Curt1000` from `−6.36%` to **`−0.52%`**, and lowers bill savings from `AUD 172,284` to `AUD 136,819/yr` (vs **`AUD 243,440/yr`** and full `−15.05% / −6.36%` under `top200_nl`).
   - In **`NSW1`**, the indicative **Ausgrid `EA305` structure** (`15:00–21:00` weekday capacity charge) preserves negative CO₂ (`Curt10 / Curt1000 = −6.61% / −3.22%`, `AUD 287,011/yr`; shoulder-month-excluded sensitivity `Nov–Mar & Jun–Aug` gives `−7.09% / −3.55%`, `AUD 281,318/yr`), while `top200_nl` saves `AUD 358,815/yr` (`−8.08% / −4.37%`).
3. **Hybrid gas-boiler electrification produces an extreme regional CO₂ split — deeply negative in `SA1`, steeply positive in brown-coal `VIC1` despite fast paybacks in both.** Against a `100%` gas boiler (`AUD 584,000/yr` at `AUD 15.00/GJ` HHV → `AUD 66.67/MWh_th` at `η_HHV = 0.81 [= 0.90 LHV]`; `2,006.2 t CO₂-e/yr` at DCCEEW NGA Scope 1 `51.53 kg/GJ` → `229.0 kg/MWh_th`), a `90 °C 0.8 MW / 8 MWh` hybrid HP+TES in **`SA1` (Adelaide, mean `COP = 2.230`)** cuts emissions **`−49.2%` to `−65.5%` (`AvgCI`)**, **`−45.1%` to `−46.8%` (`Curt10`)**, and **`−1.1%` to `−1.8%` even on 100% uncurtailed fossil (`Foss`)**, saving `AUD 169k–433k/yr` (`3.7–8.4 yr` payback on `top200_nl`, `5.9–13.6 yr` `sapn_sponge`, `9.3–21.5 yr` `sapn_lbad`). By contrast, the *same* unit in **`VIC1` (Melbourne, mean `COP = 2.187`)** saves **`AUD 407,426/yr` (`3.8–8.8 yr` payback, `7.9%` gas share)** yet **raises CO₂ by `+41.6%` (`AvgCI`), `+115.8%` (`Foss`), and `+27.6%` (`Curt10`)** because brown coal dominates the 2025 Victorian mix (`29.66 TWh` of `48.59 TWh`).
4. **Negative-price MILP discrepancy disclosed transparently (unlike Spain/DE-LU):** On `SA1` wholesale RRP (`2,619` hours `≤ $0`, min `−AUD 332.88/MWh` hourly), the **no-discharge guard LP** (`d_t = 0` on `RRP ≤ 0`) gives `AUD 87,091.49` (`max_sim = 0.0`), while the **exact HiGHS MILP** (`2,619` binaries allowing strictly-discharging `c_t = 0, d_t > 0` during *less-negative* hours to free tank capacity for *more-negative* hours) achieves **`AUD 85,795.59`** (`max_sim = 0.0`, `neg_dis = 248.3 MWh_th`) — **`AUD 1,295.91` (`1.5%`) lower** than the guard LP. Both eliminate the unguarded LP's artificial simultaneous radiator-dumping (`max_sim = 1.00 MW_th`, `AUD 85,699.45`).

All results are AI-checked modeled LP/MILP dispatches on a synthetic flat `1.0 MW_th` process load using public historical AEMO/ERA5 data and published/indicative 2025–26 tariff schedules; they do not represent metered site bills, vendor quotes, human expert review, or realized emissions reductions.

---

## 1. Data sources, clock alignment & empirical MEFs

| Input dataset | Coverage & source | Size / hash | Notes & verification |
|---|---|---|---|
| `nem_cache.npz` (built from 108 AEMO Nemweb MMSDM monthly zips) | [AEMO Nemweb MMSDM](https://nemweb.com.au/) (`2024–2025`, 5-min fixed `AEST UTC+10:00`): `DISPATCHPRICE` (`INTERVENTION == 0`), `DISPATCHREGIONSUM`, `ROOFTOP_PV_ACTUAL`, `DUDETAILSUMMARY`, and 2025 full-year `DISPATCH_UNIT_SCADA` | `21,841,212 B`, sha256 `b92d568c` | `105,408` (2024) & `105,120` (2025) 5-min intervals × 5 regions (`SA1`, `VIC1`, `NSW1`, `QLD1`, `TAS1`). `2025` SCADA generation sum: `SA1 10.91`, `VIC1 48.59`, `NSW1 63.89`, `QLD1 59.08`, `TAS1 8.77 TWh` (`191.24 TWh` total net of battery load). Reproducible from the 108 cached monthly zips (`565.8 MB`) via [`build_au_cache.py`](build_au_cache.py): **18/18 5-min arrays match `b92d568c` bit-for-bit (`max_abs = 0.0000`)** and all 5/5 regional `y25_fuel_h` totals match to `±0.0000 TWh`; minor biomass/dual-fuel classification audit note below. |
| DUID fuel mapping (`duid_data.csv`) | `djouallah/aemo_data` (`Apache-2.0`) + 29 verified active 2025 DUID additions from AEMO `DUDETAILSUMMARY` | `95,954 B`, sha256 `f4f3a1ac` | Scope 1 EFs (`kg CO₂-e/MWh_el`): brown coal `1,150`, black coal `870`, gas CCGT `390`, gas steam `520`, gas OCGT `600`, liquid `750`, wind/solar/hydro/battery/biogenic `0`. |
| 2025 ERA5 2 m air temperatures | [Open-Meteo ERA5 archive](https://open-meteo.com/en/docs/historical-weather-api) (`Adelaide`, `Melbourne`, `Sydney`, `Brisbane`) | `418–421 kB`; sha256 `bbb2386b`, `23229646`, `d280770e`, `eb33434f` | Fixed Jan-1 `utc_offset_seconds` (`+10.5 h` Adelaide, `+11.0 h` Melbourne/Sydney, `+10.0 h` Brisbane — verified via constant Jan/Jul solar-afternoon peak hours). Linear `np.interp` handles Adelaide's half-hour offset and clamps the final `0.5–1.0 h` on `2025-12-31 23:00 AEST` (`≤0.011%` of year) to the last 2025 reading. |
| DNSP 2025–26 tariffs & statutory fees (AUD, ex-GST) | AER-approved **SA Power Networks `LBAD`** (eff. 1 Jul 2025); indicative **CitiPower `CLLV1`** & **Ausgrid `EA305`** (2025–26 list `/ 1.10`); CER 2025 (`RPP = 17.91%`, `STP = 13.89%`) | published schedules | `SAPN LBAD`: `AUD 95.80 / 59.90 /MWh` peak (`07–21` wd) / off-peak; Peak Demand `AUD 0.3049/kVA/day` (`111,288.50/MW-yr`, Nov–Mar `17–21` all days Non-CBD); Anytime Demand `AUD 0.0630/kVA/day` (`22,995/MW-yr`). `CitiPower CLLV1` (excl. vol. DUoS): `~10.61/kVA-mo` rolling `07–19` wd + `~12.72/kVA-mo` Dec–Mar `13–16` wd. `Ausgrid EA305` ex-GST: `AUD 67.02 / 15.27 /MWh`, capacity `178,828/MW-yr` (`15–21` wd; shoulder-excluded sensitivity reported below). Flat env+AEMO fee: indicative `AUD 14.50/MWh`. Unity PF assumed; fixed daily supply charges excluded (cancel in `r0 − r1` AUD savings, slightly raise `Save%`). |
| Gas-boiler baseline | [AEMO `QED` Q4 2025](https://www.aemo.com.au/) (`VIC DWGM`: Q4 2025 `AUD 12.02/GJ`; script uses `12.00/GJ` wholesale + indicative `3.00/GJ` network/retail = `15.00/GJ` HHV); DCCEEW NGA Scope 1 | published | `AUD 54.00/MWh_HHV` → **`AUD 66.67/MWh_th`** at `η_HHV = 0.81 (= 0.90 LHV)`. NGA Scope 1 natural gas `51.53 kg CO₂-e/GJ` (`51.4 CO₂ + 0.1 CH₄ + 0.03 N₂O`, Table 5) = `185.51 kg/MWh_HHV` → **`229.02 kg CO₂-e/MWh_th`**. Scope 3 upstream gas losses excluded. |

**2025 NEM regional prices, semi-scheduled curtailment, SCADA mix & `AvgCI`:**

| Region | 2025 5-min mean RRP (`AUD/MWh`) | `≤ $0` (5-min / hr) | 2024 5-min mean / `≤ $0` | 2025 Solar / Wind curt (`TWh`) | `AvgCI_SCADA` (`kg/MWh`) | `ERA5` mean `T` / `90 °C COP` (min) |
|---|---:|---:|---:|---:|---:|---:|
| **`SA1`** | `$86.73` | `31.45%` / `29.90%` | `$100.11` / `25.58%` | `0.53` / `1.15` | **`135.2`** | `16.9 °C` / `2.230` (`1.913`) |
| **`VIC1`** | `$77.89` | `24.94%` / `23.71%` | `$82.13` / `21.53%` | `0.47` / `2.03` | **`716.1`** | `15.4 °C` / `2.187` (`1.876`) |
| **`NSW1`** | `$103.32` | `15.25%` / `12.34%` | `$131.02` / `8.18%` | `1.62` / `0.22` | **`596.8`** | `17.8 °C` / `2.248` (`1.908`) |
| **`QLD1`** | `$84.89` | `21.45%` / `18.55%` | `$111.48` / `15.30%` | `1.25` / `0.15` | **`658.3`** | `20.4 °C` / `2.324` (`1.973`) |
| **`TAS1`** | `$96.01` | `3.25%` / `3.72%` | `$95.78` / `6.26%` | `0.00` / `0.01` | **`8.9`** | — |

**2025 empirical OLS-with-intercept MEFs (`ΔCO₂` vs `ΔFossil` and `ΔResidualLoad`, `kg CO₂-e/MWh`):**
- **`SA1` (`≤ $0` `n=2,619`, `> $250` `n=281`):** `dCO₂/dF` rises `494.4 → 576.7 kg/MWh` (no coal); `dCO₂/dNL` rises **`23.5 → 437.9 kg/MWh`** (`dGas/dNL 0.04 → 0.59`, `dBat/dNL 0.08 → 0.28`, `dExp/dNL −0.86 → +0.04`).
- **`VIC1` (`≤ $0` `n=2,077`, `(0,60]` `n=2,301`, `> $250` `n=201`):** `dCO₂/dF` *falls* **`1,146.1 → 730.9 kg/MWh`** (brown coal backs down from `dCoal/dNL = 0.42–0.52` to `0.00` at `> $250`, replaced by gas `0.23`, hydro `0.24`, battery `0.25`, imports `-0.27`); `dCO₂/dNL` falls `489.5 (≤ $0) / 614.0 (0–60] → 131.9 (> $250)` — explaining why `VIC1` *uncurtailed* `Foss` is **`+8.95%`**.
- **`NSW1` (`≤ $0` `n=1,081`, `> $250` `n=257`):** `dCO₂/dF` falls `863.5 → 691.8 kg/MWh` (`dCoal/dNL 0.60–0.67 → 0.16`, `dHyd/dNL −0.04 → 0.36`).
- **`QLD1` (`≤ $0` `n=1,625`, `> $250` `n=142`):** `dCO₂/dF` falls `814.6 → 670.8 kg/MWh` (`dCoal/dNL 0.45–0.53 → 0.28`, `dGas/dNL 0.06 → 0.40`).

---

## 2. Question (A): Wholesale RRP energy-only, 5-min vs hourly & 2024 check (`0.8 MW / 8 MWh`, Const `COP = 2.5`)

| Region (2025) | Bill (`AUD`) | Saved (`AUD / %`) | `AvgCI` | `Foss` | `Curt10` | `Curt100` | `Curt1000` | `CurtP0` | `CurtNL` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`SA1`** | `87,091` | `216,816` (`71.3%`) | `+2.35%` | `+0.41%` | **−27.05%** | **−25.03%** | **−13.67%** | `−27.66%` | `−39.07%` |
| **`VIC1`** | `100,017` | `172,895` (`63.4%`) | `+2.43%` | `+8.95%` | **−15.02%** | **−14.19%** | **−5.80%** | `−15.04%` | `−4.22%` |
| **`NSW1`** | `159,396` | `202,640` (`56.0%`) | `+2.47%` | `+5.39%` | **−8.04%** | **−7.90%** | **−4.33%** | `−8.04%` | `−2.21%` |
| **`QLD1`** | `123,303` | `174,149` (`58.5%`) | `+2.46%` | `+5.84%` | **−16.48%** | **−15.66%** | **−7.19%** | `−16.57%` | `−19.29%` |
| **`TAS1`** | `253,032` | `83,377` (`24.8%`) | `+2.33%` | `+1.88%` | `+0.27%` | `+1.63%` | `+1.85%` | `−1.83%` | `−28.37%` |

- **5-minute (`105,120` intervals) vs hourly wholesale RRP:** `SA1` `5-min` saves `AUD 229,976` (`52.1%` of charging at `≤ $0`) vs hourly `AUD 216,816` (`49.6%`, **`+6.1%`**); `VIC1` `5-min` saves `AUD 182,859` (`43.1%`) vs hourly `AUD 172,895` (`40.7%`, **`+5.8%`**).
- **2024 leap-year replication (`8,784` hrs, 2025 MEF proxy):** `SA1` saves `AUD 254,237` (`Curt10 −21.60%`, `Curt1k −6.13%`), `VIC1` `AUD 182,854` (`−19.86% / −8.37%`), `NSW1` `AUD 255,316` (`−4.19% / −1.77%`), `QLD1` `AUD 235,897` (`−12.08% / −5.21%`).
- **MEF `±1 h` clock-shift robustness (`rrp_only`, `Curt10 / Curt1000`):** `SA1` `−27.15/−14.61` (`−1h`) vs `−26.54/−13.27` (`+1h`); `VIC1` `−12.32/−2.74` vs `−17.52/−8.42`; `NSW1` `−7.08/−3.35` vs `−8.93/−5.23`; `QLD1` `−16.16/−7.39` vs `−16.77/−7.24`. Every mainland sign holds.
- **Exact HiGHS MILP cross-check (`SA1` `0.8/8` wholesale RRP):** unguarded LP `AUD 85,699.45` (`max_sim = 1.00 MW_th`), no-discharge guard LP `AUD 87,091.49` (`sim = 0.0`), exact MILP (`2,619` binaries) `AUD 85,795.59` (`sim = 0.0`, `neg_dis = 248.3 MWh_th`, diff `+AUD 1,295.91` / `+1.5%`).

---

## 3. Question (B): DNSP 2025–26 tariffs vs Solar Sponge vs `top200_nl` vs static TOU (`AUD`, ex-GST)

CAPEX in **AUD** (`550k / 850k / 1,700k AUD/MW_th` incremental HP — approx. `USD 350 / 550 / 1,120 / kW_th` at `0.65` FX — plus `75k AUD/MWh_th` TES, `7%` WACC / `15 yr`, `CRF = 0.109795`).

| Region & Tariff (`0.8 MW / 8 MWh` unless noted) | COP | Bill (`AUD`) | Saved (`AUD / %`) | `Pk/EPk` (MW) | `Foss` | `Curt10` | `Curt100` | `Curt1000` | `CurtP0` | Payback (yr) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `SA1` `rrp_only` | Const `2.5` | `87,091` | `216,816` (`71.3%`) | `0.80 / 0.00` | `+0.41%` | `−27.05%` | `−25.03%` | `−13.67%` | `−27.66%` | `5.3–10.6` |
| `SA1` `rrp+env` | Const `2.5` | `137,950` | `216,766` (`61.1%`) | `0.80 / 0.00` | `+0.50%` | `−27.20%` | `−25.55%` | `−14.45%` | `−27.68%` | `5.3–10.6` |
| `SA1` `sapn_lbad` (actual) | Const `2.5` | `430,898` | `239,892` (`35.8%`) | `0.80 / 0.00` | `+0.56%` | `−23.95%` | `−21.99%` | `−11.71%` | `−24.60%` | `4.8–9.6` |
| **`SA1` `sapn_sponge` (`1.293×`)** | Const `2.5` | **`335,219`** | **`335,572` (`50.0%`)** | `0.80 / 0.00` | `+0.62%` | `−23.10%` | `−21.34%` | `−11.82%` | `−23.75%` | **`3.4–6.9`** |
| `SA1` `pure_anytime_ncp` | Const `2.5` | `244,981` | `163,449` (`40.0%`) | `0.77 / 0.77` | `+0.49%` | `−26.32%` | `−24.74%` | `−13.85%` | `−26.78%` | `7.0–14.1` |
| **`SA1` `top200_nl` (`$790k/MW`)** | Const `2.5` | **`138,159`** | **`532,632` (`79.4%`)** | `0.80 / 0.00` | `+0.50%` | **−27.20%** | **−25.55%** | **−14.45%** | `−27.68%` | **`2.2–4.3`** |
| `SA1` `static_tou` (`100/220`) | Const `2.5` | `433,488` | `92,304` (`17.6%`) | `0.80 / 0.00` | `+2.09%` | **`+15.25%`** | **`+14.86%`** | **`+9.89%`** | `+15.02%` | `12.5–24.9` |
| `SA1` `sapn_lbad` (actual) | **Adelaide `90 °C`** | `499,793` | `270,054` (`35.1%`) | `0.80 / 0.00` | `−0.21%` | `−22.19%` | `−20.46%` | `−11.24%` | `−22.76%` | `3.5–6.1` |
| `SA1` `sapn_sponge` (`1.284×`) | **Adelaide `90 °C`** | `410,136` | `359,712` (`46.7%`) | `0.80 / 0.00` | `−0.23%` | `−21.47%` | `−19.86%` | `−11.08%` | `−22.03%` | `2.6–4.6` |
| **`SA1` `top200_nl` (`$693k/MW`)** | **Adelaide `90 °C`** | **`175,137`** | **`594,711` (`77.3%`)** | `0.80 / 0.00` | `−0.55%` | **−25.19%** | **−23.69%** | **−13.61%** | `−25.64%` | **`1.6–2.8`** |
| `SA1` `static_tou` (`100/220`) | **Adelaide `90 °C`** | `499,040` | `90,481` (`15.3%`) | `0.80 / 0.00` | `+1.64%` | **`+4.40%`** | **`+4.34%`** | **`+2.79%`** | `+4.31%` | `10.4–18.3` |

*`SA1 1.6 MW / 8 MWh` (Const `2.5`) produces **identical** dispatch, bills, savings, and CO₂ to `0.8 MW` at roughly `2×` payback (`4.2–10.7 yr` `top200_nl`, `9.4–23.8 yr` `sapn_lbad`, `24.4–61.8 yr` `static_tou`).*

| Region & Tariff (`0.8 MW / 8 MWh`, Const `2.5`) | Saved (`AUD`) | `AvgCI` | `Foss` | `Curt10` | `Curt1000` | `CurtNL` |
|---|---:|---:|---:|---:|---:|---:|
| `VIC1` `rrp+env` | `172,284` | `+2.48%` | `+9.01%` | `−15.05%` | `−6.36%` | `−4.26%` |
| **`VIC1` `citipower_cllv1`** | `136,819` | `+2.17%` | `+7.17%` | `−5.69%` | **`−0.52%`** | **`+3.13%`** |
| `VIC1` `top200_nl` (rev-neut) | `243,440` | `+2.48%` | `+9.00%` | `−15.05%` | `−6.36%` | `−4.27%` |
| `VIC1` `static_tou` (`100/220`) | `92,304` | `+1.41%` | `+0.10%` | `+9.72%` | `+6.86%` | `+7.54%` |
| `NSW1` `rrp+env` | `201,395` | `+2.45%` | `+5.37%` | `−8.08%` | `−4.36%` | `−2.24%` |
| `NSW1` `ausgrid_ea305` (all-yr `wd 15–21`)\* | `287,011` | `+2.43%` | `+5.04%` | `−6.61%` | `−3.22%` | `−1.44%` |
| `NSW1` `top200_nl` (rev-neut) | `358,815` | `+2.45%` | `+5.37%` | `−8.08%` | `−4.37%` | `−2.25%` |

\*Sensitivity restricting `Ausgrid EA305` weekday `15:00–21:00` peak/capacity window to `Nov–Mar` and `Jun–Aug` (excluding shoulder months `Apr, May, Sep, Oct`) yields `AUD 281,318/yr` saved, `Foss +5.14%`, `Curt10 −7.09%`, `Curt1000 −3.55%`, `CurtNL −1.70%`.

---

## 4. Question (C): Hybrid HP+TES vs `100%` gas boiler (`AUD 584,000/yr`, `2,006.2 t CO₂-e/yr`)

| Region & Tariff (`90 °C`, `0.8 MW / 8 MWh`) | Saved (`AUD`) | Gas share | `AvgCI` | `Foss` (`0%` curt) | `Curt10` | Full-retrofit payback (low–high yr) |
|---|---:|---:|---:|---:|---:|---:|
| `SA1` Adelaide `sapn_lbad` | `169,285` | `33.0%` | **`−49.2%`** | `−1.8%` | **`−45.7%`** | `9.3–21.5` |
| `SA1` Adelaide `sapn_sponge` | `266,535` | `32.5%` | **`−49.6%`** | `−1.8%` | **`−45.1%`** | `5.9–13.6` |
| **`SA1` Adelaide `top200_nl`** | **`432,523`** | `10.6%` | **`−65.5%`** | `−1.1%` | **`−46.8%`** | **`3.7–8.4`** |
| **`VIC1` Melbourne `rrp+env`** | `407,426` | `7.9%` | **`+41.6%`** | **`+115.8%`** | **`+27.6%`** | `3.8–8.8` |
| **`VIC1` Melbourne `top200_nl`** | `407,425` | `7.9%` | **`+41.6%`** | **`+115.8%`** | **`+27.6%`** | `3.8–8.8` |

---

## 5. Reproduce & limits

```bash
python3 projects/industrial-heat/marginal/au_dispatch.py --au workspace/agy/industrial-heat/au
```

**Limits and remaining uncertainties:**
- **Cache provenance & biomass/dual-fuel tie-breakers:** [`build_au_cache.py`](build_au_cache.py) reproduces `nem_cache.npz` from the 108 official AEMO Nemweb MMSDM monthly zip archives (`565.8 MB` in `workspace/agy/industrial-heat/au/mmsdm/`) + `duid_data.csv` (`Apache-2.0`, sha256 `f4f3a1ac`) + 32 active 2025 DUID additions (29 core + 3 tiny `≤0.05 GWh` late-2025 commissioning units). Rebuilding achieves **`max_abs = 0.0000`** on all 18/18 5-min arrays and `±0.0000 TWh` regional `y25_fuel_h` totals (`VIC1`/`TAS1` exact by category). The `1.34 TWh` (`0.68%`) excluded from `y25_fuel_h` consists solely of pumped-hydro load DUIDs (`PUMP1`, `PUMP2`, `SHPUMP`). Compared with legacy cache `b92d568c`, `build_au_cache.py` classifies `Renewable/ Biomass / Waste` bagasse/landfill units (`0.135 TWh` `NSW1`, `0.074 TWh` `QLD1`) as `bio` rather than `gas_steam`/`gas_ocgt`/`liquid`, and dual-fuel `Natural Gas / Diesel` (`0.060 TWh` `SA1`) as `gas_ocgt` rather than `liquid` (shifting `AvgCI_SCADA` by `SA1 −0.82` [`−0.61%`], `NSW1 −1.10` [`−0.18%`], `QLD1 −0.74` [`−0.11%`], `VIC1/TAS1 0.00 kg/MWh`); `b92d568c` is kept unchanged for exact `au_dispatch.py` reproducibility.
- **Tariff simplifications & unit PF:** `CitiPower CLLV1` (excl. volumetric DUoS) and `Ausgrid EA305` (all-year weekday `15:00–21:00` baseline; seasonal sensitivity noted above) are indicative structures; `SAPN LBAD` omits fixed daily supply charges (canceling in savings) and reactive power / `kVA` penalties (`PF = 1.0`). Demand windows are billed on hourly averages rather than `15`/`30`-minute intervals.
- **No rooftop PV curtailment telemetry & Safeguard Mechanism:** `Curt10/100/1000` weights only *semi-scheduled* utility wind+solar curtailment (`UIGF − CLEAREDMW`); behind-the-meter rooftop PV curtailment is excluded (making `Curt1000` conservative on sunny negative-price hours). Industrial sites exceeding `100 kt CO₂-e/yr` face Australia's Safeguard Mechanism (not modeled); gas Scope 3 fugitive/distribution losses are excluded.
- **Fixed ERA5 endpoint hold & guard LP:** Adelaide/Melbourne/Sydney cached Open-Meteo files end `0.5–1.0 h` before `2025-12-31 23:00 AEST` (`np.interp` endpoint hold, `≤0.011%` of year). On `SA1` wholesale RRP, the no-discharge guard LP is `AUD 1,295.91` (`1.5%`) conservative relative to exact HiGHS MILP (which permits `248.3 MWh_th` of legal non-simultaneous discharge during less-negative hours).

[Back to marginal-rate test](README.md) · [Industrial heat](../README.md)
