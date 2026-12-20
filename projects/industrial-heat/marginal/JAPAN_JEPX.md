# Japan (`JEPX`) industrial heat-pump, thermal-storage & contract-demand ratchet audit

**P5 · Real FY2024–FY2025 (plus CY2025) `JEPX` 30-minute spot prices, official TSO generation & solar/wind curtailment records, ERA5 temperatures, and FY2025 Japanese HV/EHV industrial tariffs (`実量制` 12-month ratchet, `再エネ賦課金`, `top200_nl`, city-gas boiler baseline) across `Kyushu`, `Shikoku`, `Tohoku`, `Hokkaido`, `Kansai`, and `Tokyo`.** All monetary figures are in **native `JPY` (ex-10% consumption tax)** — no cross-currency pooling.

Extending P5 to Japan reveals **four decisive results — including a major surprise compared to `ERCOT HB_WEST` and Australia's `SA1`:**

1. **Unlike `ERCOT HB_WEST` (`−4.50%`) and `SA1` (`−13.67%`), Japan's solar-curtailment capital (`Kyushu`, `0.979 TWh` curtailed, `5.61%` of FY2025 at the `0.01 JPY/kWh` floor) turns *marginally CO₂-positive* at `0.8 MW / 8 MWh` in FY2025 under unadjusted `dCO₂/dNL` (`+2.20% / +3.35% / +5.49%` at `10 / 100 / 1,000 MW`) — even though `AvgCI` drops `−11.15%`.** Decomposing `ΔE × MEF` by price bin explains why: Kyushu saves **`−60.6 t/yr`** across `157` curtailment days, but loses **`+84.0 t/yr`** across `208` non-curtailment days because **`72.6%` of net added electricity (`+767.6 MWh`) charges in `5–10 JPY/kWh` coal-heavy shoulder hours (`dCoal/dNL = +0.39`, `dNL = 392.6 kg/MWh`) to discharge in `15–25 JPY/kWh` pumped-hydro/LNG peak hours (`dPSH/dNL = +0.40`, `dLNG/dNL = +0.26`, `dCoal/dNL = +0.12`, `dNL = 207.9 kg/MWh`)**. Every one of Japan's 6 areas exhibits that same `5–10 > 15–25 JPY/kWh` `dNL` inversion. **Pumped-hydro (`PSH`) recharge sensitivity (`η_psh = 0.70`, `392.6 ÷ 0.70 = 560.8 kg/MWh`):** applying coal-recharge symmetrically to *all* hours stays **positive (`+3.71%`)** (and **`+0.50%`** when excluding `≤ ¥0.01` solar-floor hours); only an **asymmetric peak-only bound** (crediting `> ¥10` avoided `dPSH` at `560.8` while leaving `+403.8 MWh` of charging-bin `dPSH` at `0`) flips Kyushu negative (`−12.04%`). In **FY2024** (`6.66% ≤ ¥0.01`), Kyushu *was* negative (`−3.73% / −3.05% / −1.41%`), and oversizing to **`1.6 MW / 12 MWh` (`96%` RTE)** restores negative FY2025 cuts (`−5.11% / −4.01% / −0.82%`).
2. **Japan's `100%` 12-month contract-demand ratchet (`実量制` / annual-peak `協議制`) crushes industrial flexibility savings — `top200_nl` multiplies savings `4.8×–9.2×` (Kyushu) and `6.1×–37.6×` (Tokyo).** Under published FY2025 **Kyushu Electric HV Industrial A** (`¥1,655.78/kW-mo` ex-tax at `PF = 100%`, `r = 1.00`), flat intraday pricing saves **`¥0/yr`** (`Const 2.5`) and `static_tou_r100` (classic nighttime-discount `季時別`) saves only **`¥380k/yr` (`0.5%`, `296–600 yr` PB)** while driving Kyushu **`AvgCI +19.24%` / `Curt10 +12.75%`**. Even **market-linked `jepx_ret_r100`** caps peak import at `0.54 MW`, yielding only **`¥1.70M/yr` (`3.1%`, `66.2–134.2 yr` PB)** const / **`¥3.88M/yr` (`6.1%`, `24.0–42.8 yr`)** Fukuoka `90 °C` ERA5. Dropping the ratchet to monthly NCP (`r = 0%`) unlocks `0.73–0.80 MW` charging headroom and cuts Kyushu `Curt10` from **`+4.64% → +2.83%`** const (**`+4.02% → +1.80%`** ERA5 `90 °C`). Replacing the retail `基本料金` revenue-neutrally with **`top200_nl`** jumps savings to **`¥15.63M/yr` (`28.4%`, `7.2–14.6 yr`)** const / **`¥18.74M/yr` (`29.6%`, `5.0–8.9 yr`)** ERA5 (`¥21.11M/yr`, `4.3–7.6 yr` in Tokyo!). On wholesale+TSO wheeling, waiving FY2025 **`再エネ賦課金` (`¥3.618/kWh` ex-tax)** and volumetric wheeling on `JEPX ≤ ¥0.01` (`curt_aligned_200`) adds another **`+¥2.09M/yr`** in Kyushu (`¥9.54M → ¥11.64M/yr` const; `¥10.54M → ¥12.63M/yr` ERA5).
3. **Hybrid city-gas boiler displacement (`90 °C`, `115 JPY/m³` ex-tax = `¥11,221/MWh_th`, `¥98.29M/yr`, MOEJ `218.56 kg-CO₂/MWh_th`, `1,914.6 t/yr`) splits cleanly into three regimes by `COP_be = MEF / 218.56` — mirroring Europe and Australia (`jepx_ret_top200` quoted below; `jepx_whl_top200` PBs noted):**
   - **All-metric cuts (incl. uncurtailed `Foss`):** **`Kansai`** (`AvgCI −50.3%`, `Foss −8.6%`, `Curt10/1000 −58.1% / −55.0%`; `Foss COP_be = 1.98 < 2.257`; `ret 3.1–7.4 yr`, `whl 3.9–9.1 yr`) and **`Tokyo`** (`AvgCI −15.5%`, `Foss −9.8%`, `Curt10/1000 −34.9%`; `Foss COP_be = 1.92 < 2.245`; `ret 3.8–8.9 yr`, `whl 4.6–10.7 yr`).
   - **Cut `AvgCI` & `Curt10/1000` but raise uncurtailed `Foss` (`DE-LU` analog):** **`Kyushu`** (`AvgCI −44.6%`, `Curt10/1000 −37.0% / −32.3%`, `Foss +47.4%`; `Foss COP_be = 3.11`; `ret 2.9–6.8 yr`, `whl 3.5–8.2 yr`), **`Tohoku`** (`−17.8%`, `−7.7% / −4.3%`, `Foss +19.7%`; `ret 3.4–7.9 yr`, `whl 4.4–10.2 yr`), and **`Hokkaido`** (`−10.5%`, `−15.6% / −13.9%`, `Foss +57.0%`; `ret 3.6–8.3 yr`, `whl 4.7–10.9 yr`).
   - **Raise *every* marginal metric despite fast payback (`VIC1` analog!):** **`Shikoku`** (`84.5%` coal share of total thermal; `16.92 TWh` coal vs `2.01 TWh` LNG) saves **`¥56.48M/yr` (`2.8–6.5 yr` `ret`; `¥47.10M/yr`, `3.3–7.8 yr` `whl`)** and cuts `AvgCI −13.3%`, yet **raises `Foss +61.9%`, `NL +12.0%`, `Curt10 +2.6%`, and `Curt1000 +9.0%`** (`dNL COP_be = 2.32 > COP90 = 2.272`).
4. **Two critical data-integrity catches validated against primary Japanese disclosures:** (i) Direct **`kyuden.co.jp` (`09`)** `eria_jukyu` CSVs use **interval-end timestamps (`0:30..24:00`)** AND the **opposite interconnector sign (`+` = export)** relative to `Kansai` (`06`) and `Shikoku` (`08`) (`0.0 MW` mass-balance error across all `35,040` half-hours once corrected!); (ii) Secondary mirror `japanesepower.org` matches `kyuden.co.jp` demand exactly (`0.0 MW` max diff), and diverges on `192` solar-curtailment half-hours (`> 1 MW`) in **both** directions — `raw > mirror` on **`185` slots** (max `1,988 MW`, e.g. `2024-12-31 13:00`: `1,989` vs `1 MW`) and `mirror > raw` on **`7` slots** (max `2,981 MW`, e.g. `2026-03-29 14:00`: current `kyuden.co.jp` CSV drops abruptly to `4 MW` from `3,122 MW` at `13:30` vs mirror `2,985 MW`). Total FY25 solar curtailment agrees closely (`0.947` raw vs `0.951 TWh` mirror).

All figures below are AI-checked modeled HiGHS LP/MILP dispatches on a synthetic flat `1.0 MW_th` process load using public historical FY2024–FY2025 market/weather data and published/indicative FY2025 tariff schedules (no metered site bills, vendor quotes, human expert review, or realized emissions reductions; **zero PJM data used**).

---

## 1. Data sources, JST alignment, SHA-256 & empirical FY2025 grid profile

Japan uses fixed **JST (`UTC+9`, zero DST)** year-round. `FY2025` spans `2025-04-01 00:00` to `2026-03-31 23:30 JST` (`17,520` half-hours / `8,760` hours), aligning cleanly with `再エネ賦課金` (`3.98 JPY/kWh` incl. tax, May 2025–Apr 2026), April 2025 utility tariff revisions, and METI/OCCTO annual curtailment reporting. `CY2025` and `FY2024` (`17,520` half-hours each) are checked alongside.

| Input dataset | Source & format | Size (bytes) | SHA-256 (prefix) | Verification & alignment |
|---|---|---:|---|---|
| JEPX Spot Summary (`FY2024`, `FY2025`) | [`jepx.jp`](https://www.jepx.jp/electricpower/market-data/spot/) (`_download.php`, `cp932`, 30-min, floor `0.01 JPY/kWh`) | `2,287,176` / `2,265,696` | `b3131192a4de` / `cf95e1aea783` | `17,520` slots each; `0` missing/dupes; `時刻コード 1..48` → `00:00..23:30` start JST |
| **Kyushu (`09`)** TSO 24 monthly CSVs | `kyuden.co.jp/td_area_jukyu/csv/eria_jukyu_YYYYMM_09.csv` (`cp932`, direct official, full-width `ＬＮＧ`) | `3,052,879` | `34e4d163efdd` | **Interval-end (`−30 min`) & `連系線` flipped (`+` = import)**; `bal_err = 0.0 MW`; FY25 curt **`0.979 TWh`** (vs Jan 2025 METI forecast `10.4 億kWh`); `lag=0` max `r = 0.8019` |
| **Shikoku (`08`)** TSO 24 monthly CSVs | `yonden.co.jp/nw/supply_demand/csv/eria_jukyu_YYYYMM_08.csv` (`cp932`, direct official) | `2,627,935` | `d8c6608d4de5` | Interval-start; `bal_err = 0.0 MW`; FY25 curt `0.149 TWh`; `lag=0` max `r = 0.5889` |
| **Kansai (`06`)** TSO 24 monthly CSVs | `kansai-td.co.jp/interchange/denkiyoho/area-performance/` (`cp932`, direct official) | `2,997,155` | `76a6281e4183` | Interval-start; `bal_err = 0.0 MW`; FY25 curt `0.121 TWh`; `lag=0` max `r = 0.6343` |
| **Tohoku (`02`)** mirror | `japanesepower.org/TohokuHalfHourlyData.csv` (UTF-8 mirror; official site timed out to CLI) | `7,004,143` | `683e86ce257d` | FY25 curt **`0.536 TWh`** (vs Jan 2025 METI forecast `3.8–4.3 億kWh`); `lag=0` max `r = 0.7795`; single `172 MW` diff at `2026-03-10 18:00` |
| **Hokkaido (`01`)** mirror + official zips | `japanesepower.org/HokkaidoHalfHourlyData.csv` + 8 `hepco.co.jp` quarterly `jisseki` zips | `6,309,140` / zips | `f7126617fad4` / `b6be5a5fb4ef` | `bal_err = 0.0 MW`; official zip demand cross-check: **`r = 0.999970`**, med abs `6.0 MW`, p95 `12.0 MW` |
| **Tokyo (`03`)** mirror | `japanesepower.org/TokyoHalfHourlyData.csv` (`tepco.co.jp` returned HTTP 403; not bypassed) | `5,024,708` | `18e95fdcd5c3` | `bal_err = 3.0 MW`; FY25 curt `0.000 TWh` |
| Mirror check (`KyushuHalfHourlyData.csv`) | `japanesepower.org` vs direct `kyuden.co.jp` (`35,040` slots) | `5,975,606` | `2f3ff57f6f42` | Demand: **`0.0 MW`** max diff; solar curt `> 1 MW`: `192` slots — `185` `raw>mirror` (max `+1,988 MW`, `2024-12-31 13:00`), `7` `mirror>raw` (max `−2,981 MW`, `2026-03-29 14:00`: raw `4` vs mirror `2,985 MW`) |
| Open-Meteo ERA5 `temperature_2m` (6 cities) | Fukuoka, Takamatsu, Sendai, Sapporo, Osaka, Tokyo (`UTC → JST +9 h`, `2024-03-31..2026-04-02`) | `417–418 kB` ea. | `5fd5b54c`, `b762233d`, `246c0bd6`, `3e0930c6`, `973e7c87`, `a1518e7e` | `8,760` valid JST hours each; `0` NaNs |

**Unit conversions & emission factors (direct combustion / sent-out, CRIEPI Japan fleet; `kg-CO₂/MWh_el`):**
- Power-plant factors: Coal **`864`**, LNG CCGT **`376`** (`420` fleet-mix sensitivity blending conventional LNG steam `476`), Oil **`695`**, Thermal (Other) **`550`** (mixed industrial/waste/BFG proxy), Nuclear/Hydro/Geothermal/Biomass (biogenic)/Solar/Wind/Storage **`0`**.
- City gas 13A (`45.0 MJ/m³` HHV = `12.500 kWh_HHV/m³`), ANRE `LHV/HHV = 0.911`, boiler `η_LHV = 0.90` → **`η_HHV = 0.8199`**. Base large-industrial ex-tax price **`115 JPY/m³`** (2025 raw LNG CIF `~$12.15/MMBtu × 149.65 JPY/USD ≈ ¥77.6/m³` commodity + regas/transport/tax/margin; sensitivities at `100` and `140 JPY/m³`) = **`11,220.9 JPY/MWh_th`** (**`¥98,294,914/yr`** for `8,760 MWh_th`). MOEJ default city-gas EF **`2.23 kg-CO₂/m³` (`44.8 MJ/m³` HHV)** = `49.78 kg/GJ_HHV` = **`218.56 kg-CO₂/MWh_th`** (`1,914.6 t-CO₂/yr`; Tokyo Gas basic EF `2.09 kg/m³` @ `45 MJ/m³` = `203.93 kg/MWh_th` for comparison).

**FY2025 market, curtailment, solar centroid, `AvgCI` & ERA5 `COP` summary (`17,520` 30-min slots):**

| Area | Mean `P` (`JPY/kWh`) | `≤ ¥0.01` (`%`) | Demand (`TWh`) | Nuc / LNG / Coal / Sol / Wind (`TWh`) | Curt (`TWh`: Sol / Wind) | Solar centroid (`JST`) | `AvgCI_gen` / `MOEJ FY24` (`kg/MWh`) | Mean `T` (`°C`) / `COP90` (`min`) / `COP75` |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| **`Kyushu`** | `9.81` | `983` (**`5.61%`**) | `86.91` | `28.7 / 8.8 / 27.7 / 15.0 / 1.0` | **`0.979`** (`0.947 / 0.032`) | `12.11` | `297.8` / `449.0` | `17.9` / `2.269` (`1.826`) / `2.679` |
| **`Shikoku`** | `8.85` | `809` (**`4.62%`**) | `25.47` | `6.0 / 2.0 / 16.9 / 4.2 / 0.6` | `0.149` (`0.144 / 0.005`) | `11.81` | `447.9` / `448.0` | `17.9` / `2.272` (`1.821`) / `2.684` |
| **`Tohoku`** | `11.39` | `501` (`2.86%`) | `79.69` | `5.2 / 31.7 / 38.7 / 11.4 / 5.4` | **`0.536`** (`0.466 / 0.070`) | `11.34` | `406.6` / `400.0` | `13.5` / `2.157` (`1.748`) / `2.520` |
| **`Hokkaido`** | `11.70` | `473` (`2.70%`) | `30.10` | `0.0 / 2.5 / 11.7 / 3.3 / 3.1` | `0.016` (`0.013 / 0.003`) | `11.06` | `416.8` / `518.0` | `9.2` / `2.059` (`1.520`) / `2.382` |
| **`Kansai`** | `10.65` | `281` (`1.60%`) | `140.62` | `46.2 / 34.3 / 20.7 / 9.7 / 0.3` | `0.121` (`0.119 / 0.002`) | `11.73` | `253.6` / `396.0` | `17.3` / `2.257` (`1.787`) / `2.664` |
| **`Tokyo`** | `12.45` | `105` (`0.60%`) | `281.41` | `0.8 / 134.8 / 48.0 / 26.0 / 1.2` | `0.000` (`0.000 / 0.000`) | `11.51` | `411.6` / `421.0` | `16.9` / `2.245` (`1.777`) / `2.645` |

*Solar centroid tracks longitude monotonically west-to-east (`130.4°E` Fukuoka `12.11` → `141.4°E` Sapporo `11.06 JST`). `MOEJ FY24` utility-wide adjusted factors include purchased/interconnector power and non-fossil certificates (`AvgCI_dem` = `CO₂ / dem`: `Kyushu 344.5`, `Shikoku 627.5`, `Tohoku 588.1`, `Hokkaido 437.9`, `Kansai 240.6`, `Tokyo 359.7 kg/MWh`).*

**Empirical OLS-with-intercept MEFs (`dCO₂/dNL_flex`, `kg-CO₂/MWh`, exact identity `NL_flex = fossil + hyd + psh + bat + interc + oth`, `+` = import):**

| Area | `≤ ¥0.01` `dNL` (`coal / lng / psh / int`) | `¥5–10` `dNL` (`coal / lng / psh / int`) | `¥10–15` `dNL` | `¥15–25` `dNL` (`coal / lng / psh / int`) | Mean `AvgCI / Foss / dNL / Curt1000` | `COP_be` (`AvgCI / Foss / dNL / C1000`) |
|---|---|---|---:|---|---|---|
| **`Kyushu`** | `159.9` (`+.12/+.13/+.57/+.16`, `cSh=99%`) | **`392.6`** (`+.39/+.10/+.33/+.11`) | `304.1` | **`207.9`** (`+.12/+.26/+.40/+.07`) | `297.8 / 678.9 / 327.1 / 316.4` | `1.36 /` **`3.11`** `/ 1.50 / 1.45` |
| **`Shikoku`** | `462.6` (`+.52/+.06/+.19/+.21`, `cSh=59%`) | **`575.7`** (`+.61/+.10/+.15/+.07`) | `421.0` | **`241.0`** (`+.17/+.15/+.19/+.26`) | `447.9 / 757.4 / 507.5 / 499.3` | `2.05 /` **`3.47`** `/` **`2.32 / 2.28`** |
| **`Tohoku`** | `431.1` (`+.28/+.50/+.10/+.10`, `cSh=96%`) | **`512.2`** (`+.39/+.43/+.04/+.11`) | `449.2` | **`365.7`** (`+.24/+.37/+.04/+.27`) | `406.6 / 542.2 / 451.6 / 433.3` | `1.86 /` **`2.48`** `/ 2.07 / 1.98` |
| **`Hokkaido`** | `349.6` (`+.28/+.20/+.44/-.01`, `cSh=34%`) | **`455.5`** (`+.40/+.11/+.27/-.01`) | `303.3` | **`293.0`** (`+.15/+.06/+.22/+.11`) | `416.8 / 695.0 / 351.4 / 350.7` | `1.91 /` **`3.18`** `/ 1.61 / 1.60` |
| **`Kansai`** | `169.9` (`+.07/+.28/+1.01/-.45`, `cSh=95%`) | **`239.1`** (`+.05/+.46/+.29/+.04`) | `183.8` | **`115.7`** (`+.00/+.21/+.20/+.39`) | `253.6 / 432.3 / 200.1 / 198.1` | `1.16 / 1.98 / 0.92 / 0.91` |
| **`Tokyo`** | `90.0` (`+.04/+.13/+.88/-.09`, `cSh=0%`) | **`312.9`** (`+.16/+.45/+.36/+.01`) | `319.4` | **`272.9`** (`+.03/+.65/+.30/-.04`) | `411.6 / 420.2 / 305.1 / 305.1` | `1.88 / 1.92 / 1.40 / 1.40` |

*In `Kyushu`, `curt > 0` occurs in `2,136` half-hours (median `308 MW`, mean `917 MW`), and during `≤ ¥0.01` `97.4%` of half-hours curtail (median `1,662 MW`, hourly mean `1,953 MW`).*

---

## 2. Wholesale `JEPX` energy-only dispatch, fleet scaling, `FY2024`/`CY2025`, & Kyushu decomposition

`0.8 MW_e / 8 MWh_th`, `95%` RTE (`η_c = η_d = √0.95`), `0.1%/h` standing loss, flat `1.0 MW_th` load, `Const COP = 2.5` (hourly `8,760` h; `HiGHS` weak-duality gap `≤ 1.5e-8`, `max(min(c, d)) = 0.0e+00`, direct re-billing error `0.000 JPY`).

| Area (`FY2025` `jepx_only`) | Bill (`JPY`) | Saved (`JPY / %`) | `ΔElec` | `AvgCI` | `Foss` | `CurtNL` | `Curt10` | `Curt100` | `Curt1000` | `CurtP0_10` | `Curt0MW` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`Kyushu`** | `26,400,045` | `7,987,931` (`23.2%`) | `+2.43%` | **`−11.15%`** | `+7.95%` | `+8.53%` | **`+2.20%`** | **`+3.35%`** | **`+5.49%`** | `+6.31%` | `−0.37%` |
| **`Shikoku`** | `23,999,490` | `6,996,508` (`22.6%`) | `+2.40%` | `−6.48%` | `+6.25%` | `+9.82%` | **`+5.47%`** | `+5.76%` | **`+8.41%`** | `+7.98%` | `+5.26%` |
| **`Tohoku`** | `32,382,726` | `7,526,924` (`18.9%`) | `+2.26%` | `−6.41%` | `+4.64%` | `+7.43%` | **`+2.00%`** | `+2.07%` | **`+3.77%`** | `+5.27%` | `+2.00%` |
| **`Hokkaido`** | `32,389,920` | `8,618,560` (`21.0%`) | `+2.35%` | `−5.04%` | `+3.40%` | `+11.93%` | `+10.68%` | `+10.91%` | `+11.76%` | `+11.22%` | `+10.68%` |
| **`Kansai`** | `30,118,124` | `7,195,880` (`19.3%`) | `+2.43%` | `−1.58%` | `+3.82%` | `+12.67%` | `+8.28%` | `+10.38%` | `+11.83%` | `+11.79%` | `+7.69%` |
| **`Tokyo`** | `37,939,304` | `5,699,826` (`13.1%`) | `+2.23%` | `−1.23%` | `+5.27%` | `+3.79%` | **`+3.79%`** | `+3.79%` | **`+3.79%`** | `+3.79%` | `+3.79%` |

**Why `Kyushu` FY2025 flips positive (`ΔE × MEF` bin decomposition, `0.8 MW / 8 MWh`, `jepx_only`):**
- `≤ ¥0.01`: `+174.5 MWh` (`c = 436.2 MWh_th`) → `dCO₂_NL = +27.9 t`, **`dCO₂_C10 = +0.8 t`**.
- `¥0.01–5`: `+115.3 MWh` (`c = 288.3`) → `dCO₂_NL = +29.9 t`, `dCO₂_C10 = +10.4 t`.
- **`¥5–10`: `+767.6 MWh` (`c = 2,517.4`, `d = 598.4`) → `dCO₂_NL = +301.3 t`, `dCO₂_C10 = +272.9 t`.**
- `¥10–15`: `−619.0 MWh` (`d = 1,932.6`) → `dCO₂_C10 = −187.6 t`.
- `¥15–25`: `−338.8 MWh` (`d = 857.7`) → `dCO₂_C10 = −70.4 t` (only `207.9 kg/MWh` avoided because `psh = +0.40`!).
- `> ¥25`: `−14.4 MWh` → `dCO₂_C10 = −2.6 t`.
- **Day split:** `157` curtailment days cut **`−60.6 t`**, overwhelmed by `208` non-curtailment days adding **`+84.0 t`** (`net +23.5 t`, `+2.20%`).
- **PSH-recharge bounds (`η_psh = 0.70`, `5–10 JPY/kWh` `392.6 ÷ 0.70 = 560.8 kg/MWh`):**
  - **Symmetric (all hours with `dPSH > 0`):** **`+3.71%`** (`+403.8 MWh` of charging-bin `dPSH × ΔE` offsets `−330.4 MWh` of peak `dPSH × ΔE`).
  - **Symmetric excl. `≤ ¥0.01` solar floor:** **`+0.50%`** (leaves `+100.0 MWh` in `≤ ¥0.01` at `0 kg/MWh`).
  - **Asymmetric peak-only bound (`> ¥10` only):** `−12.04%` (credits `−330.4 MWh` peak `dPSH` at `560.8 kg/MWh` while leaving all `+403.8 MWh` of charging-bin `dPSH` at `0`; lower-bound illustration only, *not* a symmetric accounting).

**Robustness, oversizing, `30-min`, `CY2025`/`FY2024` & HiGHS MILP checks (`jepx_only`, `Const COP = 2.5`):**
- **Oversizing (`Kyushu FY2025`):** `1.6/8/95%` saves `¥9.72M` (`C10 +0.13%`, `C1000 +2.58%`, `C0MW −2.66%`); `0.8/12/96%` saves `¥8.56M` (`C10 +2.48%`, `C1000 +6.13%`); **`1.6/12/96%`** saves `¥11.87M` (**`C10 −5.11%`, `C100 −4.01%`, `C1000 −0.82%`**, `C0MW −9.48%`!). In `Shikoku`/`Tohoku`/`Tokyo`, even `1.6/12/96%` stays `≥ +0.01%` (`+1.88% / +0.01% / +3.23%` at `10 MW`).
- **30-min (`17,520` slots) vs hourly:** `Kyushu` saves `¥8.17M` (`+2.2%` vs `¥7.99M`), `C10 +4.07% / C1000 +6.90%` (`rebill_err = 0.000`); `Tokyo` saves `¥5.80M` (`+1.8%` vs `¥5.70M`), `C10/C1000 +3.99%` (`rebill_err = 0.000`).
- **Year replication:**
  - **`CY2025`:** `Kyushu` (`5.68% ≤ ¥0.01`, `0.958 TWh` curt): `C10 −0.42%`, `C100 +0.29%`, `C1000 +2.09%`; `Shikoku +4.21% / +7.02%`; `Tohoku +3.53% / +4.88%`; `Hokkaido +10.42% / +11.05%`; `Kansai +5.05% / +8.71%`; `Tokyo +3.05%`.
  - **`FY2024`:** **`Kyushu` (`6.66% ≤ ¥0.01`, `0.751 TWh` curt): `C10 −3.73%`, `C100 −3.05%`, `C1000 −1.41%`**; `Shikoku +6.59% / +8.90%`; `Tohoku +7.17% / +8.00%`; `Hokkaido +12.99% / +13.07%`; `Kansai +3.73% / +6.64%`; `Tokyo +2.46%`.
- **MEF `±1 h` clock shift & `LNG = 420`:** `Kyushu` stays `+0.91%..+2.20%` (`C10`) / `+3.71%..+5.49%` (`C1000`); `LNG=420`: `+1.55% / +4.84%`. `Tohoku` `+1.23%..+2.00%` / `+3.01%..+3.77%`; `Tokyo` `+3.31%..+3.79%`. Zero sign reversals.
- **HiGHS MILP exclusivity & `0 JPY` tie test (`Kyushu FY2025`):** Actual `JEPX ≥ ¥0.01`: `LP = MILP = ¥26,400,045.35` (`diff = ¥0.00`, `437` bins, `max_sim = 0.0e+00`). Synthetic `0 JPY/MWh` floor test: `LP = MILP = ¥26,396,552.39` (`diff = ¥0.00`, `max_sim = 0.0e+00`).

---

## 3. FY2025 HV/EHV tariff matrix, 12-month `実量制` ratchet & `top200_nl` reform (native `JPY`, ex-tax)

Published rates converted `/1.10` to ex-10% consumption tax; `PF = 100%` (`× 0.85` discount off 85% baseline):
- **`Kyushu`:** HV Industrial A (`eff. Apr 2025`) basic **`¥1,655.78/kW-mo`** (`1,655.7845` exact), energy `¥15.00 / ¥14.19/kWh` (summer / other) + monthly market adj. (`JEPX_mo − ¥7.47/kWh`); T&D HV wheeling (`eff. Apr 2024`) basic `¥427.53/kW-mo`, vol `¥2.373/kWh`; T&D EHV wheeling basic `¥372.49/kW-mo`, vol `¥1.155/kWh`.
- **`Tokyo`:** TEPCO EP HV Basic Plan (`eff. Apr 2025`) basic **`¥2,341.36/kW-mo`**, energy `¥15.055/kWh`; TEPCO PG HV wheeling (FY2025 pre-Nov 2026) basic `¥505.26/kW-mo`, vol `¥1.673/kWh`.
- **FY2025 `再エネ賦課金`:** `3.98 / 1.10` = **`¥3.618/kWh`** ex-tax. **Japan 12-month ratchet:** `r = 1.00` (100% of annual max kW across all 12 months, matching `実量制` `<500 kW` and annual-peak `協議制` `≥500 kW`!) vs `r = 0.00` monthly NCP.
- **Illustrative Japan CAPEX (ex-tax, no vendor quotes):** incremental HP `¥52.5M / ¥82.5M / ¥168.0M per MW_th` (`low/mid/high`, roughly comparable to P5 `USD 350/550/1,120/kW_th`) + `8 MWh_th` TES at `¥7.5M/MWh_th` (`¥60M`), `CRF = 0.109795` (`7%`, `15 yr`). Every tariff passed independent direct re-billing with **`err = 0.000 JPY`**.

| Area / COP / Tariff (`0.8 MW / 8 MWh`) | `Bill0` (`¥M`) | `Bill1` (`¥M`) | Saved (`¥M / %`) | Peak (`MW`) | `AvgCI` | `Foss` | `C10` | `C1000` | Payback (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`Kyushu` Const 2.5** `std_retail_r100` | `79.27` | `79.27` | `0.00` (`0.0%`) | `0.40` | `0.00%` | `0.00%` | `0.00%` | `0.00%` | `∞` |
| `Kyushu` Const 2.5 `static_tou_r100` | `73.39` | `73.01` | `0.38` (`0.5%`) | `0.73` | **`+19.24%`** | `+2.06%` | **`+12.75%`** | **`+8.54%`** | `296–600` |
| `Kyushu` Const 2.5 `jepx_ret_r100` | `55.01` | `53.31` | `1.70` (`3.1%`) | `0.54` | `−3.71%` | `+5.22%` | `+4.64%` | `+5.86%` | `66.2–134.2` |
| `Kyushu` Const 2.5 `jepx_ret_r0` | `55.01` | `53.06` | `1.95` (`3.5%`) | `0.73` | `−4.75%` | `+5.05%` | `+2.83%` | `+4.55%` | `57.7–117.0` |
| **`Kyushu` Const 2.5 `jepx_ret_top200`** | `55.01` | `39.38` | **`15.63` (`28.4%`)** | `0.80` | `−11.25%` | `+7.85%` | `+2.08%` | `+5.37%` | **`7.2–14.6`** |
| `Kyushu` Const 2.5 `jepx_whl_r100` | `57.43` | `51.99` | `5.44` (`9.5%`) | `0.80` | `−11.28%` | `+7.78%` | `+2.00%` | `+5.29%` | `20.7–41.9` |
| `Kyushu` Const 2.5 `jepx_whl_top200` | `57.43` | `47.89` | `9.54` (`16.6%`) | `0.80` | `−11.28%` | `+7.78%` | `+2.00%` | `+5.29%` | `11.8–23.9` |
| **`Kyushu` Const 2.5 `curt_aligned_200`** | `57.43` | `45.80` | **`11.64` (`20.3%`)** | `0.80` | `−11.28%` | `+7.78%` | `+2.00%` | `+5.29%` | **`9.7–19.6`** |
| `Kyushu` Const 2.5 `ehv_whl_r100` | `52.90` | `47.10` | `5.80` (`11.0%`) | `0.80` | `−11.28%` | `+7.82%` | `+2.06%` | `+5.34%` | `19.4–39.3` |
| **`Kyushu` ERA5 `90 °C`** `std_retail_r100` | `90.17` | `89.30` | `0.87` (`1.0%`) | `0.51` | `−2.13%` | `−0.26%` | `−1.48%` | `−1.12%` | `107–191` |
| `Kyushu` ERA5 `90 °C` `jepx_ret_r100` | `63.35` | `59.47` | `3.88` (`6.1%`) | `0.59` | `−3.99%` | `+4.42%` | `+4.02%` | `+4.97%` | `24.0–42.8` |
| `Kyushu` ERA5 `90 °C` `jepx_ret_r0` | `62.27` | `58.99` | `3.29` (`5.3%`) | `0.80` | `−5.70%` | `+4.54%` | `+1.80%` | `+3.67%` | `28.3–50.5` |
| **`Kyushu` ERA5 `90 °C` `jepx_ret_top200`** | `63.35` | `44.61` | **`18.74` (`29.6%`)** | `0.80` | `−10.41%` | `+6.50%` | `+2.13%` | `+4.95%` | **`5.0–8.9`** |
| `Kyushu` ERA5 `90 °C` `curt_aligned_200` | `64.55` | `51.92` | **`12.63` (`19.6%`)** | `0.80` | `−10.59%` | `+6.37%` | `+1.98%` | `+4.80%` | `7.4–13.1` |
| `Kyushu` ERA5 `75 °C` `jepx_ret_top200` | `54.36` | `36.97` | `17.39` (`32.0%`) | `0.80` | `−13.43%` | `+6.36%` | `−0.18%` | `+3.28%` | `5.8–11.0` |
| **`Tokyo` Const 2.5** `jepx_ret_r100` | `67.56` | `67.12` | `0.44` (`0.7%`) | `0.44` | `+0.59%` | `+1.03%` | `+1.64%` | `+1.64%` | `256–519` |
| `Tokyo` Const 2.5 `jepx_ret_r0` | `67.56` | `67.00` | `0.56` (`0.8%`) | `0.49` | `+0.65%` | `+0.96%` | `+1.68%` | `+1.68%` | `201–408` |
| **`Tokyo` Const 2.5 `jepx_ret_top200`** | `67.56` | `51.03` | **`16.52` (`24.5%`)** | `0.80` | `−1.35%` | `+5.13%` | `+3.68%` | `+3.68%` | **`6.8–13.8`** |
| `Tokyo` Const 2.5 `jepx_whl_r100` | `64.60` | `61.60` | `3.00` (`4.6%`) | `0.70` | `−0.56%` | `+4.46%` | `+3.70%` | `+3.70%` | `37.5–75.9` |
| `Tokyo` Const 2.5 `jepx_whl_top200` | `64.60` | `56.91` | `7.69` (`11.9%`) | `0.80` | `−1.41%` | `+5.07%` | `+3.64%` | `+3.64%` | `14.6–29.6` |
| **`Tokyo` ERA5 `90 °C` `jepx_ret_top200`** | `79.12` | `58.00` | **`21.11` (`26.7%`)** | `0.80` | `−2.18%` | `+3.92%` | `+3.06%` | `+3.06%` | **`4.3–7.6`** |
| `Tohoku` (Kyuden proxy) `jepx_ret_top200` | `60.54` | `45.35` | `15.19` (`25.1%`) | `0.80` | `−6.54%` | `+4.52%` | `+1.85%` | `+3.63%` | `7.4–15.0` |

*Top-200 revenue-neutral scarcity adders (`Const 2.5` / `ERA5 90 °C`): Kyushu `ret` `¥99,347` / `¥125,322/MWh` (`whl` `¥25,652` / `¥32,359`); Tokyo `ret` `¥140,482` / `¥198,128/MWh` (`whl` `¥30,316` / `¥42,756`). `PF = 85%` (no discount) on Kyushu `jepx_ret_r100` further cuts savings to `¥1.25M/yr` (`pk = 0.51 MW`). `1.6 MW` on Kyushu `jepx_ret_r100` is 100% unused (`¥1.70M`, `pk = 0.54 MW`), while `1.6 MW` on `jepx_ret_top200` adds only `+¥1.69M/yr` (`¥15.63M → ¥17.32M`, `C10 −0.10%`, `C1000 +2.44%`).*

---

## 4. Hybrid city-gas boiler displacement (`90 °C` ERA5, `0.8 MW / 8 MWh`, `95%` RTE)

Baseline `100%` gas boiler: **`115 JPY/m³` ex-tax** → **`¥98,294,914/yr`**, **`1,914.6 t-CO₂/yr`** (`218.56 kg-CO₂/MWh_th` MOEJ). Full-retrofit HP CAPEX uses `0.8 MW_e × mean COP` (`~1,647–1,818 kW_th`) + `8 MWh_th` TES.

| Area & Tariff (`90 °C`, `115 JPY/m³`) | Saved (`¥M / %`) | Gas share | `AvgCI` (`t/yr`) | Uncurt `Foss` (`t/yr`) | `CurtNL` | `Curt10` | `Curt1000` | Full-retrofit PB (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`Kyushu`** `jepx_ret_r100` | `38.82` (`+39.5%`) | `0.0%` | `−40.6%` (`−777.4`) | `+44.5%` (`+852.0`) | `−29.4%` | `−35.8%` | `−32.3%` | `4.0–9.4` |
| **`Kyushu`** `jepx_ret_top200` | **`53.68` (`+54.6%`)** | `0.0%` | **`−44.6%`** (`−853.5`) | `+47.4%` (`+907.2`) | `−28.4%` | **`−37.0%`** | **`−32.3%`** | **`2.9–6.8`** |
| `Kyushu` `std_retail_r100` | `9.85` (`+10.0%`) | `5.6%` | `−37.1%` (`−710.9`) | `+35.3%` (`+676.1`) | `−32.0%` | `−36.7%` | `−34.1%` | `15.8–37.0` |
| **`Shikoku`** `jepx_ret_top200` (`VIC1` analog!) | **`56.48` (`+57.5%`)** | `0.0%` | `−13.3%` (`−255.3`) | **`+61.9%`** (`+1,184.2`) | **`+12.0%`** | **`+2.6%`** | **`+9.0%`** | **`2.8–6.5`** |
| **`Tohoku`** `jepx_ret_top200` | `44.04` (`+44.8%`) | `0.5%` | `−17.8%` (`−340.4`) | `+19.7%` (`+377.6`) | `+2.4%` | `−7.7%` | `−4.3%` | `3.4–7.9` |
| **`Hokkaido`** `jepx_ret_top200` | `40.66` (`+41.4%`) | `3.5%` | `−10.5%` (`−201.2`) | `+57.0%` (`+1,091.9`) | `−13.7%` | `−15.6%` | `−13.9%` | `3.6–8.3` |
| **`Kansai`** `jepx_ret_top200` (all-metric cut!) | **`49.18` (`+50.0%`)** | `0.0%` | **`−50.3%`** (`−962.4`) | **`−8.6%`** (`−164.2`) | **`−54.3%`** | **`−58.1%`** | **`−55.0%`** | **`3.1–7.4`** |
| **`Tokyo`** `jepx_ret_top200` (all-metric cut!) | **`40.46` (`+41.2%`)** | `0.3%` | **`−15.5%`** (`−296.4`) | **`−9.8%`** (`−186.7`) | **`−34.9%`** | **`−34.9%`** | **`−34.9%`** | **`3.8–8.9`** |
| `Tokyo` `std_retail_r100` | `11.36` (`+11.6%`) | `7.2%` | `−13.9%` (`−266.4`) | `−13.0%` (`−248.2`) | `−34.9%` | `−34.9%` | `−34.9%` | `13.6–31.8` |

*Sensitivities (`jepx_ret_top200`): at `100 JPY/m³` gas (`¥85.47M/yr`), Kyushu saves `¥40.88M` (`3.8–8.9 yr`), Tokyo `¥27.89M` (`5.5–13.0 yr`); at `140 JPY/m³` (`¥119.66M/yr`), Kyushu saves `¥75.05M` (`2.1–4.9 yr`), Tokyo `¥61.82M` (`2.5–5.9 yr`). At `75 °C` (`jepx_whl_top200`): Kyushu (`COP 2.679`) `AvgCI −54.4%`, `Foss +25.2%`, `C1000 −43.4%` (`3.2–7.9 yr`); Tokyo (`COP 2.645`) `AvgCI −29.1%`, `Foss −22.9%`, `C1000 −44.8%` (`3.9–9.5 yr`); Hokkaido (`COP 2.382`) `AvgCI −22.8%`, `Foss +37.2%`, `C1000 −24.5%` (`4.0–9.5 yr`).*

---

## 5. Asian analog comparison: Japan (`JEPX`) vs `ERCOT` & Australia `NEM`

- **Price-floor vs negative-price mechanism:** JEPX floors at **`0.01 JPY/kWh`** (zero negative prices, zero radiator-dumping risk — `LP = MILP` to `¥0.00`). Floor frequency in Kyushu (`5.61%` FY25 / `6.66%` FY24) resembles `ERCOT HB_WEST` (`7.77%`), far below `AU SA1` (`29.90%`).
- **Curtailment depth & shoulder-coal trap:** Kyushu FY25 (`0.979 TWh`, `median 1,662 MW` during `≤ ¥0.01`) is smaller than `ERCOT` West+Pan (`3,177 MW` median, 2023 SCED-calibrated, [`ERCOT.md`](ERCOT.md)) and `SA1` (`1.68 TWh`). Critically, **coal-on-the-shoulder + pumped-hydro-on-the-peak** turns *all-electric* FY25 Kyushu positive (`+2.20%..+5.49%` unadjusted; `+3.71%` symmetric PSH-coal-recharge; `+0.50%` excl. `≤ ¥0.01`; unlike `HB_WEST −4.50%` and `SA1 −13.67%`) unless floor frequency rises (`FY2024 −1.41%`), hardware doubles (`1.6/12/96% −0.82%`), or only peak `dPSH` (asymmetric bound) avoids coal recharge (`−12.04%`).
- **Tariff rule confirmed across continents:** Japan's `100%` 12-month `実量制` ratchet behaves like an even harsher version of `ERCOT`'s `80%` NCP counterfactual (`SB 6 4CP→NCP`) and `CAISO`'s `PG&E B-20`, cutting Kyushu market-linked bill savings `89%` (`¥15.63M → ¥1.70M/yr` const) — while `top200_nl` restores `5–9 yr` ERA5 paybacks and full charging headroom.
- **Hybrid `COP_be` spectrum:** `Kansai` & `Tokyo` match `ES`/`SA1`/`GB` (all-metric cuts); `Kyushu`/`Tohoku`/`Hokkaido` match `DE-LU` (cut `AvgCI`/`Curt`, raise `Foss`); coal-heavy `Shikoku` (`84.5%` coal share of total thermal) replicates brown-coal `VIC1` (fast `2.8–6.5 yr` payback yet *raises* `Foss`, `NL`, `Curt10`, and `Curt1000`).

---

## 6. Reproduce & limits

```bash
python3 projects/industrial-heat/marginal/jp_dispatch.py --jp /tmp/rgw_heat/jp --fetch
```

**Limits and remaining uncertainties:**
- **Epistemic status:** AI-checked modeled LP/MILP dispatches on public FY2024–FY2025 market/weather data and published/indicative tariffs; no metered site bills, vendor quotes, human expert review, or realized emissions reductions.
- **Secondary mirrors & minor rounding:** `Tokyo` (`tepco.co.jp` HTTP 403), `Tohoku` (CLI timeout), and `Hokkaido` fuel breakdown use `japanesepower.org` UTF-8 mirrors; `Kyushu`/`Kansai`/`Shikoku` use direct official TSO CSVs. `Tohoku` has one `172 MW` balance diff (`2026-03-10 18:00`) and uses Kyuden HV tariff rates as proxy. `CY2025` wholesale runs omit the Jan–Mar FY24 vs Apr–Dec FY25 RE levy split (not billed in `jepx_only`).
- **Tariff & gas simplifications:** Unit `PF = 1.00` (`×0.85` basic discount; `PF = 0.85` shown for Kyushu); fuel-cost adjustments (`燃料費調整額`) and capacity market charges (`容量拠出金`, FY2025 national avg `~¥22/kW` vs higher retail pass-throughs) are omitted or constant within month; industrial city gas (`115 JPY/m³` ex-tax) is a negotiated-contract benchmark bracketed by `100–140 JPY/m³`; Scope 3 upstream LNG emissions are excluded.
- **Pumped hydro, cross-border flows & fixed prices:** Unadjusted `dCO₂/dNL` treats `dPSH/dNL` and `dInterc/dNL` as zero-CO₂ margins (symmetric PSH-coal-recharge gives `+3.71%` all hours / `+0.50%` excl. `≤ ¥0.01`, vs asymmetric peak-only `−12.04%` disclosed above). Fixed `FY2025` JEPX prices ignore endogenous price feedback from multi-GW flexible-load additions.

[Back to marginal-rate test](README.md) · [Industrial heat](../README.md)
