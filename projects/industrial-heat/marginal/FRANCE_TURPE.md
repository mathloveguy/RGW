# France (`FR`) industrial heat-pump, thermal-storage & `TURPE 6/7` tariff audit

**P5 · Real 2024–2025 France Day-Ahead prices (`CC BY 4.0`, exact match to RTE negative-price counts), Energy-Charts generation and border-by-border cross-border flows, French ERA5 COP, published CRE `TURPE 6` / `TURPE 7` HTA 5-class schedules (including the Aug 2025 transition), and French gas-boiler displacement audit.** Extending P5 to a seventh contrasting grid archetype — **nuclear + hydro + growing solar/wind export superpower (`92.5 TWh` net exports in 2025; `AvgCI_dom = 15.49 kg CO₂/MWh`, `5.5×` below Spain and `19×` below Germany)** — using exact 2024–2025 hourly `Europe/Paris` Day-Ahead prices (`732` hrs `≤ €0/MWh` and `513` `< €0` in 2025; `549` `≤ €0` and `352` `< €0` in 2024), verbatim CRE `TURPE 6` (`2025-08`) and `TURPE 7` (`2025-78`) HTA `CU`/`LU` tariffs, Open-Meteo ERA5 temperatures (`Lyon`, `Dunkirk`, `Fos-sur-Mer`), and 2025 `PEG` natural gas (`+ ex-TICGN`) yields four decisive results:

1. **Unlike Spain `6.1TD` or Germany `§19 StromNEV`, France's `TURPE 7 HTA` *barely* collides with solar surpluses financially — even though `67.2%` of `≤ €0` hours land in summer `HPB` — so shifting 3 h of summer off-peak (`13:00–16:00`) adds only `+€933/yr`, whereas replacing `TURPE 7` with `top200_nl` adds `+€25,021/yr` (`+47.3%`).** Under traditional night-only `HC` (`22:00–06:00` + Sun), `492/732` (`67.2%`) of `≤ €0` hours sit in summer peak `HPB` (mean `€44.4/MWh` vs `HCB` `€43.3/MWh`), and `Apr–Oct 13:00–16:00` clears at `€8.51/MWh` (`6×` cheaper than night `22:00–06:00` at `€50.79/MWh`). Yet because `TURPE 7 LU` concentrates its price signals in winter `Pointe/HPH` (`b = €35.33/€32.30/kW-yr`, `c = €26.5/€21.0/MWh`, holding only `6/732 = 0.82%` of `≤ €0` hours — `14/732 = 1.9%` across all three winter *Saison Haute* classes `Pointe+HPH+HCH`) and leaves a tiny summer `HPB − HCB` spread (**`€2.40/MWh` volumetric and `€2.77/kW-yr` power** — `18×` and `10×` smaller than Spain `6.1TD P1 − P6`: `€43.83/MWh`, `€27.88/kW-yr`; note Spain `P3 − P6` is `€10.50/MWh`, `€5.64/kW-yr`), CRE's actual 3 h solar `HC` shift (`t7_lu_solar3h`) lifts `0.8 MW` savings by only **`+€933/yr`** (`€52,943 → €53,876/yr`, `CurtNL −28.63% → −28.62%`), and full `10:00–17:00` solar `HC` (`t7_lu_solar_all`) lifts them by `+€934/yr` (`€53,877/yr`). By contrast, replacing all `TURPE 7 LU` charges with a revenue-neutral **Top-200 residual-load scarcity tariff (`top200_nl`, `€145,305/MW-yr`)** jumps savings to **`€77,964/yr` const (`€82,534/yr` Lyon `90 °C`, `6.9–11.5 yr` payback)** and deepens `CurtNL` to **`−30.43%` (`−32.50%` `CurtGV`)**. `TURPE 7 CU` delivers higher flex savings (`€63,660/yr`) than `LU` (`€52,943/yr`), though `LU` keeps the lower total bill (`€302,259` vs `€306,348/yr` const; `€368,215` vs `€377,331/yr` Lyon `90 °C`). Flat unoptimized `P_1 = … = P_5` contracting (`turpe7_lu_flat`) loses `€3,198/yr` vs optimal `LU`.
2. **All-electric TES achieves the deepest empirical domestic marginal CO₂ cuts observed in P5 (`CurtNL −28.6% to −30.5%`, `CurtGV −30.5% to −32.7%` in 2025; `−24.3% to −25.7%` in 2024) because France's domestic margin shifts cleanly from nuclear+hydro (`€0–€50/MWh`) to CCGT (`> €80/MWh`).** Hourly OLS-with-intercept regressions expose active **nuclear modulation** (`dNuc/dNL = 0.494` at `€0–€20/MWh`, `0.407` at `€20–€50`) paired with hydro (`0.318–0.488`), while gas enters strongly only above `€80/MWh` (`dGas/dNL = 0.138–0.139` vs `0.008–0.021` at `≤ €50`). Consequently, even **without zeroing `P ≤ €0` (`NL_raw`)**, `0.8 MW / 8 MWh` cuts emissions by **`−27.5% to −29.5%`**; even attributing `200 kg/MWh` to every reduced export MWh on `P_FR > €0` (`XB200`) keeps cuts at **`−27.0% to −28.8%`**; and even ignoring nuclear completely (`CCGT_flat`, `370 kg/MWh`) gives **`−5.9% to −6.0%`** in 2025 (`−3.2% to −3.4%` in 2024 across all six tested tariffs). Only an extreme upper bound imposing `400 kg/MWh` on *all* reduced exports including `P_FR ≤ €0` (`XB400_all`) flips all-electric positive (`+3.5% to +4.6%`). Because `1,000 MW_e` (`1,250` units) draws only **`0.346 TWh/yr`** incrementally during `P ≤ €0` vs **`3.0 TWh`** official RTE 2025 renewable curtailment, fleet cuts remain **`−30.42%`** (`f_1000 = 0.994`, `price*VRE-wt`) to **`−30.43%`** (`f_1000 = 1.000`, uniform `4.1 GW`).
3. **France's `accise` (`ex-TICFE`, day-weighted mean `€23.71/MWh` in 2025; `€25.79` from Aug 2025) wipes out `92%` of negative-price visibility (`513 → 39` retail hrs `< €0`) — modest on all-electric flex, *decisive* on hybrid gas-boiler electrification.** Lowering `accise` from standard industrial (`€23.71/MWh`) to electro-intensive (`€0.50/MWh`) cuts all-electric bills by `€83,254/yr` (`−27.5%`) while barely shifting arbitrage (`+€1,928/yr` savings, `CurtNL −28.63% → −28.79%`). On a **`Lyon 90 °C` hybrid HP+TES (`0.8/8`, `COP = 2.149`)**, however, cutting `accise` to `€0.50/MWh` nearly **halves remaining gas firing** (`13.9% → 7.5%` under `turpe7_lu`, `8.3% → 3.4%` under `top200_nl`), **boosts bill savings by `+€86.6k–€91.0k/yr`**, and cuts full-retrofit payback from **`3.9–9.0 yr` to `2.4–5.6 yr` (`top200_nl_ei`)**.
4. **Hybrid gas-boiler electrification in France beats *every* CO₂ metric simultaneously — including 100% uncurtailed fossil and the extreme `XB400_all` neighbor-export bound — with net-negative abatement costs across all three CAPEX tiers.** Against a `100%` natural-gas boiler (`€609,722/yr` at `€69.60/MWh_th`, `1,962.2 tCO₂/yr`), `Lyon 90 °C 0.8/8` cuts CO₂ by **`−83.4%` (`AvgCI`), `−83.3%` (`CurtNL`), `−10.0%` (`Foss`, 0% curt), and `−70.4%` (`XB400_all`)** under `turpe7_lu` (**`€257,863/yr` saved, `3.9–9.0 yr` payback, `−€90 / −€67 / −€2 / tCO₂`** low/mid/high CAPEX), improving to **`€326,468/yr` (`3.1–7.1 yr`, `−€124 / −€103 / −€41 / t`)** under `top200_nl` and **`€417,476/yr` (`2.4–5.6 yr`, `−€168 / −€147 / −€88 / t`, `−93.4%` `AvgCI`)** under `top200_nl_ei`. At `75 °C` (`COP = 2.506`) and `60 °C` (`3.067`), `top200_nl` saves `€364,777`–`€405,838/yr` (`−93.3%` to `−96.8%` `AvgCI`, `−22.5%` to `−36.4%` `Foss`).

All figures below are AI-checked modeled HiGHS LP/MILP dispatches on a synthetic flat `1.0 MW_th` process load using public historical 2024–2025 market/weather series and published CRE/government 2025 tariff schedules. They do not represent metered site bills, vendor quotes, independent human expert review, or realized emissions reductions; **zero PJM restricted data are used**.

---

## 1. Data sources, clock alignment, cross-border decomposition & empirical MEFs

All cached raw files live in `/tmp/rgw_heat/fr/` (re-fetchable with `--fetch`; zero-auth public APIs, `CC BY 4.0` / open reuse).

| Input dataset | Coverage & source | Size (bytes) | SHA-256 (12-char) | Verification |
|---|---|---:|---|---|
| FR Day-Ahead spot prices (`2024`, `2025`) | [Energy-Charts `/price?bzn=FR`](https://api.energy-charts.info) (`CC BY 4.0` from Bundesnetzagentur \| SMARD.de) | 148,427 / 259,958 | `e5d53b10157a` / `87c17cfbee5f` | `8,784` (2024) & `8,760` (2025) exact `Europe/Paris` hrs, `0` NaNs; DST `2025-03-30` (`23h`), `2025-10-26` (`25h`); `15-min` SDAC starts `2025-10-01 00:00 CEST`; **exact match to RTE Bilan Électrique 2025**: `352` `< €0` (2024), **`513` `< €0` (2025)** (`549` & `732` `≤ €0`) |
| FR generation mix & Load (`2024`, `2025`) | [Energy-Charts `/public_power?country=fr`](https://api.energy-charts.info) (`CC BY 4.0`) | 1,105,983 / 1,201,297 | `ab00167ec9ce` / `602b69cdeb8a` | `8,784/8,784` valid (2024); **`8,755/8,760`** valid (2025 — 5 missing hrs: `2025-10-25 14:00+02` & `2025-12-10 16:00–19:00+01`, masked from regressions); 2025 Nuclear `371.60 TWh` (vs RTE `373.0 TWh`), XB `−92.51 TWh` (`−92.58` raw PP) vs RTE `−92.3 TWh` |
| FR border-by-border flows (`2025`) | [Energy-Charts `/cbpf?country=fr`](https://api.energy-charts.info) (`CC BY 4.0`) | 2,065,134 | `3a7cc2eab5a9` | Reported in GW (converted `×1,000` to MW); total **`−92.88 TWh`** (`r = 0.98656` vs PP XB): IT `−24.64`, UK `−22.41`, DE `−20.03`, CH `−15.35`, BE `−10.07`, ES `−0.39 TWh` |
| 2025 ERA5 French 2 m air temp | [Open-Meteo ERA5 archive](https://open-meteo.com/en/docs/historical-weather-api) (`Lyon`, `Dunkirk`, `Fos-sur-Mer`) | 415,626 / 415,226 / 417,936 | `c043e9aeca72` / `3ee48168a024` / `1e72a12e550e` | Fixed `utc_offset_seconds = +3600` (no DST jump; parsed with fixed `GMT+1`); Lyon `−5.4..39.7 °C` (mean `13.5 °C`, `60/75/90 °C COP = 3.067 / 2.506 / 2.149`), Dunkirk `2.935 / 2.427 / 2.096`, Fos `3.213 / 2.602 / 2.217` |
| Published 2025 CRE `TURPE 6`/`7` HTA | `CRE 2024-122` (Aug 2024–Jan 2025), `CRE 2025-08` (Feb–Jul 2025, `+7.7%` CRCP), `CRE 2025-78` (eff. 1 Aug 2025); verbatim via [SRD Energies](https://www.srd-energies.fr), cross-checked CRE/RTE snippets | — | published schedules | Nationally uniform HTA 5-class *pointe fixe* (`CU`, `LU`; *péréquation tarifaire*). `0.8–1.6 MW_e` connects in HTA (`>250 kVA` up to `~10–12 MW`), not HTB. Note: `TURPE 6` Jan 2025 `LU c_i` scaled `÷1.077` from Feb 2025 in the 1-month blend check only (`CU` verbatim; `b_i` cross-checked against `32.0/28.9/17.2/14.10/13.17`) |
| 2025 French taxes & gas baseline | `impots.gouv.fr` (`Accise` elec `>250 kVA`: `€20.50` Jan, `€22.50` Feb–Jul, `€25.79` Aug–Dec, day-wt **`€23.71/MWh`**; `Accise` gaz `ex-TICGN`: `€17.16` Jan–Jul, `€15.43` Aug–Dec, day-wt **`€16.43/MWh PCS`**); SDES/MTES `PEG 2025` spot mean **`€35.50/MWh PCS`**; indicative `ATRD T4` toll **`€4.50/MWh PCS`** | — | published schedules | `PCS → PCI (LHV): ×1.11` ⇒ `€56.43/MWh PCS` = `€62.64/MWh PCI` ⇒ **`€69.60/MWh_th`** at `η_LHV = 0.90` (`224.0 kg CO₂/MWh_th`, `1,962.2 tCO₂/yr`); sensitivity band `€55–€85/MWh_th` |

**2025 French physical mix (`8,755` valid hrs) & empirical OLS-with-intercept MEFs (direct net factors: Gas `370`, Hard coal `950`, Oil `700`, Waste `300 kg CO₂/MWh_el`):**
Nuclear `371.60 TWh`, Hydro RoR `37.78` + reservoir `13.91 TWh`, Wind onshore `42.87` + offshore `5.65 TWh`, Solar `30.20 TWh`, Fossil gas `16.37 TWh`, Oil `0.98 TWh`, Hard coal `0.51 TWh`, Waste `3.08 TWh`, Biomass `2.67 TWh`, Load `435.33 TWh`, net export `−92.51 TWh` (**`AvgCI_dom = 15.49 kg/MWh`** net of `−7.79 TWh` pumped-storage consumption, or `15.26 kg/MWh` gross excluding pumped-storage consumption; vs `16.38 kg/MWh` in 2024; `dGV = Δ(Gen − VRE)`):

| 2025 `FR` DA price bin | `n` (valid diffs) | `dCO₂/dFos` | `dCO₂/dNL` | `dCO₂/dGV` | `dNuc/dNL` | `dHyd/dNL` | `dGas/dNL` | `dCoal` | `dOil` | `dXB/dNL` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`P ≤ €0/MWh`** *(curt → `0`)* | `732` | `421.8` | **`3.1`** | `5.1` | `0.095` | `0.164` | `0.008` | `0.000` | `0.000` | **`0.730`** |
| **`€0 < P ≤ €20/MWh`** | `1,393` | `414.5` | **`4.2`** | `4.2` | **`0.494`** | `0.318` | `0.011` | `0.000` | `0.001` | `0.044` |
| **`€20 < P ≤ €50/MWh`** | `1,775` | `454.2` | `10.0` | `10.2` | **`0.407`** | `0.447` | `0.021` | `0.000` | `0.003` | `0.027` |
| **`€50 < P ≤ €80/MWh`** | `1,702` | `413.4` | `27.8` | `30.0` | `0.257` | `0.488` | `0.064` | `0.000` | `0.005` | `0.116` |
| **`€80 < P ≤ €120/MWh`** | `2,219` | `398.3` | **`58.7`** | `73.0` | `0.102` | `0.482` | `0.139` | `0.002` | `0.008` | `0.168` |
| **`P > €120/MWh`** | `931` | `404.0` | **`60.2`** | **`80.8`** | `0.038` | `0.480` | `0.138` | `0.002` | `0.010` | `0.256` |

- **Cross-border border-by-border decomposition (`d(flow)/d(NL)`, `+` = less French export / more import):**
  - At **`P ≤ €0`** (`sum = +0.703`, vs PP `0.730`): **`DE +0.185`, `BE +0.168`, `CH +0.135`, `ES +0.105`, `IT +0.064`, `UK +0.046`**.
  - At **`€0 < P ≤ €50`**: `sum = +0.045 to +0.067` (domestic nuclear + hydro absorb `~85–90%`).
  - At **`P > €120`**: `sum = +0.302` (**`CH +0.166`** Alpine hydro, `UK +0.061`, `DE +0.035`, `IT +0.035`, `BE +0.020`, `ES −0.016`).
- **Break-even `COP_be = MEF / 224.0 kg/MWh_th`:** `AvgCI = 0.07`, `NL (> €120) = 0.27`, `GV (> €120) = 0.36`, `NL + XB400 = 1.32`, pure `CCGT (370) = 1.65`, peak `Foss (454) = 2.03` — beaten by Lyon/Fos `90 °C` air-source (`2.15–2.22`) across every metric, and Dunkirk `90 °C` (`2.10`) on every metric including peak `Foss` (`2.03`).
- **TURPE HTA 5-class rates (`CS = b₁P₁ + Σ bᵢ(Pᵢ − Pᵢ₋₁) + Σ cᵢEᵢ`, `0 ≤ P₁ ≤ … ≤ P₅`; 8-class refers to BT `> 36 kVA` / `CU4`/`MU4`, not HTA):**
  - `TURPE 6 Feb 2025 CU`: `b = [14.13, 14.13, 14.13, 14.13, 14.13] €/kW-yr` (pure annual NCP), `c = [67.6, 48.4, 28.3, 8.2, 5.4] €/MWh`.
  - `TURPE 6 Feb 2025 LU`: `b = [34.48, 31.12, 18.61, 15.18, 14.19]`, `c = [31.6, 24.1, 18.3, 7.0, 5.3]`.
  - `TURPE 7 Aug 2025 CU`: `b = [14.41, 14.41, 14.41, 12.55, 11.22]`, `c = [57.4, 42.3, 19.9, 10.1, 6.9]`.
  - `TURPE 7 Aug 2025 LU`: `b = [35.33, 32.30, 20.39, 14.33, 11.56]`, `c = [26.5, 21.0, 14.7, 9.2, 6.8]`.
- **`≤ €0` collision (`732` hrs in 2025: `718` Apr–Oct, `14` Nov–Mar, `1` Dec–Feb; `617` in `10:00–17:00`, `498` in `11:00–16:00`):**
  - Traditional `22–06 HC`: `HPB 492/2,944` (`€44.4`), `HCB 226/2,193` (`€43.3`), `HCH 8/1,559`, `HPH 6/1,752`, `Pointe 0/312`.
  - CRE `TURPE 7` 3 h solar `HC` (`01–06 + 13–16` Apr–Oct): `HPB 241/2,944` (`€55.3`), **`HCB 477/2,193` (`€28.7`)**.
  - Broad `SolarAll` (`10–17` Apr–Oct → `HCB`): `HPB 35/1,656` (`€64.3`), **`HCB 683/3,481` (`€34.3`)**.
- **`Accise` masking:** `P_DA` in `≤ €0` hrs spans `−€118.01..€0.00` (mean `−€4.54`). Standard 2025 monthly `accise` leaves only **`39` hrs** with retail `< €0` (`209` hrs at electro-intensive `€0.50/MWh`).

---

## 2. Solver verification, MILP check, robustness & 2024 / 15-min checks

- **All-electric solver audit (`solve_french_lp`):** across every run, **`max |rebill − LP| = €0.0000`** (independent re-billing via original CRE incremental formula), **`max_sim = 0.00e+00`**, and **`max_gap = 1.46e-10`** (`< 1e-5`). Hybrid Lyon `90 °C` checks likewise give `abs_err = €0.0000`, `sim = 0.0e+00`, `gap ≤ 1.2e-10`.
- **HiGHS MILP cross-check:** on `spot 0.8` & `1.6 MW`, an unguarded LP cycles simultaneously (`max_sim = 1.00 MW_th`, `€149,078.22`). The no-discharge-guard LP gives `€149,078.28` (`sim = 0.0e+00`), within **`+€0.04/yr`** of the exact lazy MILP (`732` binaries, `€149,078.23`, `sim = 0.0e+00`, `neg_dis = 8.83 MWh_th` pure discharging on near-zero hours to make headroom for deeper negative hours). On `turpe7_lu_ei 0.8`, guard LP matches MILP (`84` binaries, `€219,005.26`, `neg_dis = 0.00`) to **`€0.00`**.
- **MEF, threshold, monthly-bin (`Mo12`), clock (`±1 h`) & cross-border robustness (`Const COP = 2.5, 0.8/8`):**
  - `turpe7_lu`: `CurtNL −28.63%`, `< €0 −28.32%`, `≤ €10 −29.67%`, `Mo12 −2.31%`, `−1h −28.27%`, `+1h −24.78%`, **`XB200 −27.11%`**, `XB400_all +4.49%`, `CCGT −6.03%`.
  - `top200_nl`: `CurtNL −30.43%`, `< €0 −30.10%`, `≤ €10 −31.54%`, `Mo12 −2.18%`, `−1h −30.01%`, `+1h −26.16%`, **`XB200 −28.67%`**, `XB400_all +3.55%`, `CCGT −5.94%`.
  - *Why `Mo12` is only `−2.3%`:* France's gas-vs-nuclear margin differs `17×` by *price within the same month* (`0.008–0.011` at `≤ €20` vs `0.138–0.139` at `> €80`), so monthly averaging washes out within-day peak-gas displacement.
- **2024 leap-year check (`8,784` hrs, constant 2025 tariffs, `Const COP = 2.5, 0.8/8`):** `spot` saves `€55,285` (`CurtNL −25.65%`, `CurtGV −28.59%`, `CCGT −3.39%`), `turpe7_lu` saves `€45,727` (`−24.25%`, `−27.00%`, `−3.37%`), `top200_nl` saves `€66,453` (`−25.58%`, `−28.52%`, `−3.34%`); across all six tested 2024 tariffs, `CCGT_flat` spans `−3.21%` (`turpe6_cu`) to `−3.44%` (`t7_lu_solar_all`). (2024 `CurtFoss` sits near `0%`: `−0.20%` to `+0.14%` because 2024 `dCO₂/dF` was noisily higher in low-fossil `(0, 50]` hrs, `472–532`, vs `400.5` in `(80, 120]`.)
- **Q4 2025 15-min SDAC vs hourly check (`2025-10-01` to `12-31 CET/CEST`, `8,836` quarters = `2,209` hrs):** `15-min` wholesale savings are **`€13,933.33` vs hourly `€12,570.18` (`+10.84%`)**, `max_sim = 0.0e+00` — over `3×` Spain's `+3.24%` uplift.

---

## 3. Question (A): All-electric `TURPE 6`/`7` HTA vs reforms (`95%` RTE, `0.1%/h` loss)

CAPEX matches P5 (`€350 / €550 / €1,120 / kW_th` incremental HP + `€50/kWh_th` TES, `7%` WACC / `15 yr`, `CRF = 0.109795`). Revenue-neutral reform parameters (`Const COP = 2.5`, ref flat `T7 LU` net fee `€58,122/yr` ex-accise): `t7_lu_solar3h` `1.000×`, `t7_lu_solar_all` `1.022×`, `top200_nl` `€145,305/MW-yr`.

| Tariff & Design (`2025`, `0.8 MW / 8 MWh` unless noted) | COP | Bill (`€`) | Saved (`€ / %`) | `Pk / P1` | `AvgCI` | `CurtNL` | `CurtGV` | `CurtF` | `XB200` | Payback (yr) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `spot` (no TURPE, no accise) | Const `2.5` | `149,078` | `64,924` (`30.3%`) | `0.80/0.00` | `+2.55%` | `−30.52%` | `−32.65%` | `−5.13%` | `−28.80%` | `11.6–23.4` |
| `spot_accise` (std `€23.71`) | Const `2.5` | `234,242` | `62,839` (`21.2%`) | `0.80/0.00` | `+2.48%` | `−30.41%` | `−32.52%` | `−5.18%` | `−28.72%` | `11.9–24.2` |
| `turpe6_cu` (`CRE 2025-08`) | Const `2.5` | `313,770` | `63,359` (`16.8%`) | `0.80/0.80` | `+2.48%` | `−29.66%` | `−31.65%` | `−5.18%` | `−28.06%` | `11.8–24.0` |
| `turpe6_lu` (`CRE 2025-08`) | Const `2.5` | `302,212` | `53,798` (`15.1%`) | `0.80/0.00` | `+2.32%` | `−28.53%` | `−30.40%` | `−5.31%` | `−27.02%` | `13.9–28.3` |
| `turpe7_cu` (`CRE 2025-78`) | Const `2.5` | `306,348` | `63,660` (`17.2%`) | `0.80/0.80` | `+2.49%` | `−29.60%` | `−31.58%` | `−5.14%` | `−28.00%` | `11.8–23.9` |
| `turpe7_lu` (`CRE 2025-78`) | Const `2.5` | `302,259` | `52,943` (`14.9%`) | `0.80/0.00` | `+2.34%` | `−28.63%` | `−30.52%` | `−5.30%` | `−27.11%` | `14.2–28.7` |
| `turpe7_lu_flat` (`P1=…=P5`) | Const `2.5` | `305,457` | `49,745` (`14.0%`) | `0.80/0.80` | `+2.47%` | `−30.27%` | `−32.36%` | `−5.19%` | `−28.59%` | `15.1–30.6` |
| `turpe25_blend_lu` (1/6/5 mo) | Const `2.5` | `301,765` | `53,470` (`15.1%`) | `0.80/0.00` | `+2.33%` | `−28.63%` | `−30.52%` | `−5.31%` | `−27.11%` | `14.0–28.4` |
| `turpe7_lu_ei` (`€0.50` accise) | Const `2.5` | `219,005` | `54,871` (`20.0%`) | `0.80/0.00` | `+2.41%` | `−28.79%` | `−30.71%` | `−5.26%` | `−27.25%` | `13.7–27.7` |
| `t7_lu_neg_exempt` (`P ≤ 0` ex.) | Const `2.5` | `297,231` | `55,449` (`15.7%`) | `0.80/0.00` | `+2.33%` | `−28.59%` | `−30.46%` | `−5.39%` | `−27.08%` | `13.5–27.4` |
| `t7_lu_solar3h` (3 h solar HC) | Const `2.5` | `301,327` | `53,876` (`15.2%`) | `0.80/0.00` | `+2.34%` | `−28.62%` | `−30.51%` | `−5.29%` | `−27.10%` | `13.9–28.2` |
| `t7_lu_solar_all` (10–17→HCB) | Const `2.5` | `301,325` | `53,877` (`15.2%`) | `0.80/0.00` | `+2.34%` | `−28.61%` | `−30.49%` | `−5.31%` | `−27.09%` | `13.9–28.2` |
| **`top200_nl`** (rev-neut RL) | Const `2.5` | **`277,239`** | **`77,964` (`21.9%`)** | `0.80/0.00` | `+2.47%` | **`−30.43%`** | **`−32.50%`** | `−5.19%` | **`−28.67%`** | **`9.6–19.5`** |
| **`top200_nl_ei`** (`€0.50` acc.) | Const `2.5` | **`193,881`** | **`79,995` (`29.2%`)** | `0.80/0.00` | `+2.54%` | **`−30.53%`** | **`−32.63%`** | `−5.14%` | **`−28.75%`** | **`9.4–19.0`** |
| `top200_nl` (`12 MWh` TES) | Const `2.5` | `268,508` | `86,694` (`24.4%`) | `0.80/0.00` | `+2.74%` | `−32.94%` | `−35.09%` | `−5.14%` | `−30.93%` | `11.0–19.8` |
| `turpe7_lu` | **Lyon `90 °C`** | `368,215` | `61,622` (`14.3%`) | `0.80/0.00` | `+1.42%` | `−25.56%` | `−27.24%` | `−4.50%` | `−24.24%` | `9.3–15.4` |
| `turpe7_cu` | **Lyon `90 °C`** | `377,331` | `69,618` (`15.6%`) | `0.80/0.80` | `+1.46%` | `−25.30%` | `−26.95%` | `−4.45%` | `−24.00%` | `8.2–13.6` |
| **`top200_nl`** | **Lyon `90 °C`** | **`347,303`** | **`82,534` (`19.2%`)** | `0.80/0.00` | `+1.38%` | **`−25.77%`** | **`−27.46%`** | `−4.52%` | **`−24.42%`** | **`6.9–11.5`** |
| **`top200_nl_ei`** | **Lyon `90 °C`** | **`250,456`** | **`83,899` (`25.1%`)** | `0.80/0.00` | `+1.48%` | **`−25.81%`** | **`−27.51%`** | `−4.46%` | **`−24.45%`** | **`6.8–11.3`** |
| `turpe7_lu` / `top200_nl` | **Dunkirk `90 °C`** | `374k / 350k` | `61.9k / 85.6k` | `0.80/0.00` | `+1.51–1.55%` | `−25.6–−25.9%` | `−27.4–−27.6%` | `−4.0–−4.1%` | `−24.3–−24.5%` | `6.7–15.5` |
| `turpe7_lu` / `top200_nl` | **Fos `90 °C`** | `354k / 332k` | `61.5k / 83.0k` | `0.80/0.00` | `+1.38–1.43%` | `−26.7–−26.9%` | `−28.4–−28.6%` | `−4.9%` | `−25.3–−25.5%` | `7.1–16.3` |
| `turpe7_lu` / `top200_nl` | **Lyon `75 °C`** | `317k / 294k` | `55.8k / 78.3k` | `0.80/0.00` | `+1.34–1.39%` | `−27.4–−28.0%` | `−29.1–−29.8%` | `−5.3–−5.4%` | `−26.0–−26.5%` | `8.3–21.6` |

- **Notes:** `1.6 MW / 8 MWh` yields **identical dispatch, savings, and CO₂** to `0.8 MW` (at ~2× payback). Adding a flat `€10/MWh` retailer/capacity margin on `turpe7_lu` trims savings from `€52,943` to `€52,128/yr` (`CurtNL −28.61%`). Optimal `P_1..P_5` (`Const COP = 2.5`): `turpe7_lu` `[0.0, 0.522, 0.8, 0.8, 0.8]`; `t7_lu_solar_all` `[0.0, 0.518, 0.8, 0.8, 0.8]`; `turpe7_cu` `[0.8]*5`. All-electric incremental abatement (`Const COP = 2.5, CurtNL`): `turpe7_lu` `−29.5 t/yr` (`+€997 / +€1,741 / +€3,863 / tCO₂`), `top200_nl` `−31.3 t/yr` (`+€140 / +€840 / +€2,837 / t`); `top200_nl_ei` `−31.5 t/yr` (`+€75 / +€773 / +€2,762 / t`).
- **Fleet scaling (`10 / 100 / 1,000 MW_e`, `0.8 MW / 8 MWh` units vs RTE `3.0 TWh` 2025 curtailment):** `1,000 MW_e` (`1,250` units) adds only `0.346 TWh/yr` of `P ≤ €0` charging (`8.7×` below `3.0 TWh`), so `top200_nl` keeps `f_1000 = 0.994` (`CurtNL −30.42%`, `XB −30.18%`) under `price*VRE-wt` and `f_1000 = 1.000` (`−30.43%`) under uniform `4.1 GW`.

---

## 4. Question (B): French gas-boiler hybrid displacement (`€69.60/MWh_th` base; `1,962.2 tCO₂/yr`)

| Hybrid Design & Tariff (`0.8 MW`) | Saved (`€ / %`) | Gas share | `AvgCI` | `CurtNL` | `Foss` (0% curt) | `XB400_all` | Full-retrofit payback (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Lyon `90 °C`, `0 MWh`, `turpe7_lu` / `top200_nl` | `211,807` / `268,668` (`35–44%`) | `20.3%` / `12.4%` | `−77.1%` / `−84.8%` | `−76.0%` / `−83.0%` | `−11.0%` / `−11.7%` | `−66.2%` / `−72.0%` | `2.8–9.1` / `2.2–7.2` |
| **Lyon `90 °C`, `8 MWh`, `turpe7_lu`** | **`257,863` (`42.3%`)** | `13.9%` | **`−83.4%`** | **`−83.3%`** | **`−10.0%`** | **`−70.4%`** | **`3.9–9.0`** |
| Lyon `90 °C`, `8 MWh`, `turpe7_lu_ei` | `344,424` (`56.5%`) | `7.5%` | `−89.5%` | `−88.9%` | `−10.3%` | `−74.9%` | `2.9–6.8` |
| **Lyon `90 °C`, `8 MWh`, `top200_nl`** | **`326,468` (`53.5%`)** | `8.3%` | **`−88.7%`** | **`−88.2%`** | **`−10.3%`** | **`−74.4%`** | **`3.1–7.1`** |
| **Lyon `90 °C`, `8 MWh`, `top200_nl_ei`** | **`417,476` (`68.5%`)** | **`3.4%`** | **`−93.4%`** | **`−92.4%`** | **`−10.4%`** | **`−77.6%`** | **`2.4–5.6`** |
| Lyon `75 °C`, `8 MWh`, `turpe7_lu` / `top200_nl` | `299,039` / `364,777` (`49–60%`) | `8.1%` / `4.0%` | `−89.3%` / `−93.3%` | `−88.9%` / `−92.5%` | `−21.8%` / `−22.5%` | `−76.7%` / `−79.7%` | `3.7–8.8` / `3.0–7.3` |
| Lyon `60 °C`, `8 MWh`, `turpe7_lu` / `top200_nl` | `346,875` / `405,838` (`57–67%`) | `2.2%` / `0.9%` | `−95.6%` / `−96.8%` | `−94.7%` / `−95.9%` | `−36.2%` / `−36.4%` | `−84.0%` / `−85.0%` | `3.6–9.1` / `3.1–7.8` |
| Dunkirk `90 °C`, `8 MWh`, `turpe7_lu` / `top200_nl` | `252,436` / `321,398` (`41–53%`) | `14.0%` / `8.6%` | `−83.2%` / `−88.4%` | `−83.2%` / `−87.9%` | `−8.1%` / `−8.4%` | `−70.0%` / `−73.9%` | `3.9–9.0` / `3.1–7.1` |
| Fos `90 °C`, `8 MWh`, `turpe7_lu` / `top200_nl` | `267,794` / `336,347` (`44–55%`) | `11.7%` / `6.7%` | `−85.5%` / `−90.3%` | `−85.3%` / `−89.7%` | `−12.5%` / `−13.0%` | `−72.3%` / `−76.0%` | `3.8–8.9` / `3.0–7.1` |
| **Waste-Heat `3.5`, `8 MWh`, `top200_nl_ei`** | **`499,639` (`81.9%`)** | **`0.8%`** | **`−97.2%`** | **`−96.6%`** | **`−44.6%`** | **`−86.7%`** | **`2.8–7.1`** |

- **Hybrid abatement (`Lyon 90 °C, 0.8/8, AvgCI`):** net-negative across **all three** CAPEX tiers (`low / mid / high`): `turpe7_lu` **`−€90 / −€67 / −€2 / t`**, `turpe7_lu_ei` **`−€133 / −€112 / −€51 / t`**, `top200_nl` **`−€124 / −€103 / −€41 / t`**, `top200_nl_ei` **`−€168 / −€147 / −€88 / t`**.
- **Gas-price band (`Lyon 90 °C, 0.8/8`, spanning `>20 MW_th` EU ETS / `TICGN` / `T3` tolls):** at `€55/MWh_th`, `turpe7_lu` saves `€156,249` (`27.2%` gas, `−70.5%` `AvgCI`, `6.4–14.9 yr`) and `top200_nl` saves `€214,464` (`4.7–10.8 yr`); at `€85/MWh_th`, `turpe7_lu` saves `€380,115` (`2.6–6.1 yr`) and `top200_nl` saves `€454,513` (`2.2–5.1 yr`, `−94.5%` `AvgCI`).

---

## 5. Reproduce & limits

```bash
python3 projects/industrial-heat/marginal/fr_dispatch.py --fr /tmp/rgw_heat/fr --fetch
```

**Limits and remaining uncertainties:**
- **Cross-border exports & EU ETS cap:** France exported `92.5 TWh` net in 2025, and `dXB/dNL` reaches `0.70–0.73` during `P ≤ €0` (`0.05–0.30` during `P > €0`). `CurtNL` treats marginal cross-border flows as zero-carbon (lower bound), while `XB200` / `XB400_all` test neighbor-fossil attribution directly without modeling simultaneous neighbor spot prices. Under EU law, power-sector emissions sit under the EU ETS cap (with MSR cancellation), while `<20 MW_th` boilers pay `ex-TICGN`; short-run regressions measure physical dispatch shifts, not cap-adjusted net EU ETS reductions.
- **No plant-level curtailment telemetry & uniform `FR` zone:** `P_DA ≤ €0` proxies system-wide oversupply; RTE's `3.0 TWh` figure is allocated across the `732` `≤ €0` hours using two illustrative hourly budgets (`price*VRE-wt` and uniform `4.1 GW`).
- **Tariff/tax omissions & approximations:** Fixed metering/management fees (`CG/CC`, ~€400–600/yr, cancelling in `Δ`), reactive-power fees, excess-power penalties (`CMDPS`, avoided by optimal `P₁..P₅`), capacity mechanism charges (tested via `+€10/MWh` margin sensitivity), and `VAT` are excluded; `Jan 1` and `Dec 25` public holidays (`8` hrs in 2025) are not excluded from `Pointe fixe`; `CRE 2024-122` `LU c_i` (1 month, Jan 2025 blend only) is scaled `÷1.077` from verbatim Feb 2025 `CRE 2025-08`. `2024` replication applies constant 2025 tariff schedules. Hourly averages smooth Q4 2025 15-min peaks (`+10.84%` wholesale arbitrage uplift). Epistemic status: **AI-checked modeled simulation only** (no metered site bills, vendor quotes, human expert review, or realized emissions).

[Back to marginal-rate test](README.md) · [Industrial heat](../README.md)
