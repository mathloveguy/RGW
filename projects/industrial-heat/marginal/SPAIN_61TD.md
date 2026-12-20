# Spain (`ES`) industrial heat-pump, thermal-storage & `6.1TD` tariff audit

**P5 · Real 2024–2025 Red Eléctrica / OMIE spot prices, Fraunhofer ISE Energy-Charts generation (`CC BY 4.0`), Spanish ERA5 COP, BOE-published `6.1TD`/`6.2TD` tariffs, and Iberian gas-boiler displacement audit.** Extending P5 to a fifth contrasting grid archetype — **low-carbon solar + wind + hydro + nuclear + CCGT (virtually coal-free: `0.5%` in 2025, `AvgCI_dom = 84.8 kg CO₂/MWh`)** — using exact 2024–2025 hourly `Europe/Madrid` spot prices (`797` hrs `≤ €0/MWh` in 2025, `556` `< €0`; `784` `≤ €0` in 2024), verbatim BOE `6.1TD` 2025 *peajes* and *cargos*, Open-Meteo ERA5 temperatures (`Madrid`, `Seville`, `Zaragoza`), and MIBGAS 2025 natural gas reveals three decisive results:

1. **Spain's regulated `6.1TD` 6-period tariff clock (`Circular 3/2020`) puts peak/midday tiers directly over `48.2%` of all zero/negative-price hours — leaving `€45k–€53k/yr` and `1.5–2.4 pp` of `CurtNL` abatement on the table, though independent `P1 ≤ … ≤ P6` contracting avoids the US ratcheted-NCP failure.** Across 2025, weekday `09:00–14:00` (`P1–P4`) clears at mean `€48.32/MWh` (`165` hrs `≤ €0`, `12.9%`) and weekday `14:00–18:00` (`P2–P5`) at `€42.46/MWh` (`219` hrs `≤ €0`, `21.5%`), whereas weekday overnight `00:00–08:00` (`P6`, `€0.92/kW-yr` power, `€1.44/MWh` volumetric) averages **`€75.97/MWh`** with only **`2` hrs `≤ €0` (`0.1%`)**. Because `6.1TD` allows contracting `P1 ≤ P2 ≤ … ≤ P6` independently, a flexible `0.8 MW_e / 8 MWh_th` (`95%` RTE, `0.1%/h` standing loss) heat pump drops `P1` to `0.00 MW` (`0.01–0.07 MW` ERA5) and still cuts marginal CO₂ (`CurtFoss −6.56%`, `CurtNL −14.75%`, saving `€81,474/yr`, `9.2–18.7 yr` const / `6.5–11.1 yr` Madrid ERA5 payback). However, shifting weekday `09:00–18:00` into `P6` (revenue-neutral `61td_solar_all`, `1.389×` scale on `P1–P4`) **jumps bill savings by +€45,482/yr (+55.8%, to `€126,956/yr` const; `+€52,608/yr` to `€141,637/yr` Madrid ERA5)**, slashes payback to **`5.9–12.0 yr` const (`4.1–7.0 yr` Madrid ERA5)**, turns low/mid-CAPEX abatement strongly net-negative (`−€916 / −€465/tCO₂` on `CurtNL`), and deepens `CurtNL` to **`−16.29%`**, while a revenue-neutral **Top-200 residual-load scarcity tariff (`top200_nl`)** achieves **`−6.93%` `CurtFoss` / `−17.15%` `CurtNL`** (`€116,059/yr` const; `€128,845/yr` Madrid ERA5, `4.5–7.6 yr` payback). Sites failing to differentiate `P1..P6` (`61td_flat`) lose **`€21.5k/yr`** vs optimal `6.1TD` (`€59,928/yr`).
2. **All-electric thermal storage is deeply CO₂-negative across every dynamic, curtailment-aware, and unzeroed net-load metric in both 2024 and 2025 — driven by Spain's solar + hydro + wind flexibility.** Because Spain is virtually coal-free (`dCoal/dNL ≈ 0.000`) with a flat CCGT fossil stack (`368–379 kg/MWh`) and flexible hydro + cross-border flows absorbing `70–84%` of hourly residual-load swings, shifting demand from evening peaks (`€100–€150`: `dCO₂/dNL = 123.0 kg/MWh`) to `≤ €0` solar afternoons (`29.8 kg/MWh`) cuts CO₂ by **`−6.56% to −6.93%` (`CurtFoss`)**, **`−14.75% to −17.16%` (`CurtNL`)**, and **`−11.52% to −13.75%` (`NL_raw`, *without* even zeroing `P ≤ €0`!)**. Even counting *only* strictly negative hours (`P < €0`), `0.8 MW` cuts `CurtFoss` by `−3.91% to −4.15%`. Pure uncurtailed `AvgCI` (`+2.42%` const) and `Foss` (`+2.15%`) reflect only `95%` TES + `0.1%/h` standing losses on a flat average/CCGT factor. Oversizing to `1.6 MW` yields **zero** incremental dispatch or savings over `0.8 MW` (`0.80 MW` peak suffices for `8 MWh` TES at `1.0 MW_th`).
3. **Hybrid gas-boiler displacement in Spain cuts CO₂ across *every* metric — including 100% uncurtailed CCGT — with `3.8–11.2 yr` full-retrofit paybacks.** Against a `100%` natural-gas boiler (`€453,573/yr` at MIBGAS 2025 PVB `€38.26` + tax `€2.34` + indicative `€6.00` toll = `€46.60/MWh_Hi` / `€51.78/MWh_th`; `1,962.2 tCO₂/yr`), a `Madrid 90 °C 0.8 MW / 8 MWh` hybrid HP+TES (`mean COP = 2.222`) cuts emissions by **`−67.8%` (`AvgCI`), `−71.2%` (`CurtNL`), and `−20.5%` even on 100% uncurtailed CCGT (`Foss`)** under current `6.1TD` (`€214,313/yr` saved, `4.8–11.2 yr` payback, mid-CAPEX abatement `−€47/tCO₂`), improving to **`€253,338/yr` (`4.0–9.4 yr`)** under `61td_solar_all` and **`€266,771/yr` (`3.8–9.0 yr`, `−74.3%` `AvgCI`, `−77.9%` `CurtNL`, `−€79/tCO₂`)** under `top200_nl`. At `75 °C` (`COP = 2.613`), `top200_nl` saves **`€293,909/yr` (`64.8%`, `3.9–9.3 yr`)** and cuts `Foss` by `−33.7%` (`−80.9%` `AvgCI`, `−83.8%` `CurtNL`).

All figures below are AI-checked modeled LP/MILP dispatches on a synthetic flat `1.0 MW_th` process load using public historical market/weather series and published BOE 2025 schedules; they do not represent metered site bills, vendor quotes, human expert review, or realized emissions reductions.

---

## 1. Data sources, clock alignment, April 28 blackout & empirical MEFs

All datasets carry clean public/open reuse permissions. Energy-Charts `/price` (non-commercial restriction) is **excluded**; spot prices come strictly from Red Eléctrica (`apidatos.ree.es`) under Law 37/2007 public-sector reuse with attribution, cross-checked against 6 official OMIE `marginalpdbc` sample days.

| Input dataset | Coverage & source | Size (bytes) | SHA-256 (prefix) | Verification |
|---|---|---:|---|---|
| Day-Ahead spot prices (`id=600`) | [Red Eléctrica `apidatos.ree.es`](https://apidatos.ree.es) (`2024` hourly, `2025` hourly → 15-min SDAC on `1 Oct 2025 00:00 CEST`) | 842,140 / 2,933,957 | `01a50ee3` / `b5cb28fd` | `8,784` (2024) & `8,760` (2025) exact `Europe/Madrid` hrs (`35,040` quarters in 2025); `2024` mean `€63.04`, `784` `≤ €0` (`247 < €0`); `2025` mean `€65.29`, **`797` `≤ €0` (`556 < €0`, min `−€15.00`)** |
| OMIE `marginalpdbc` cross-check | [OMIE](https://www.omie.es) `2025-04-29`, `07-15` (hourly), `10-01`, `10-15`, `11-15`, `12-15` (96 quarter-hours) | 6 sample files | — | Column 6 (1-indexed, `ES`) matches REE `id=600` with **`max_abs_diff = €0.0000/MWh`** on all 6 dates (incl. market-split days `10-01` max `PT − ES = +€0.93`, 2 quarters; `10-15` max `PT − ES = +€19.38`, 27 quarters!) |
| Hourly generation mix, Load & cross-border | [Fraunhofer ISE Energy-Charts `public_power?country=es`](https://api.energy-charts.info) (`CC BY 4.0`) | 4,580,637 / 4,704,723 | `1982a22a` / `8be7f72b` | `35,136` (2024) & `35,040` (2025) 15-min pts; `8,783/8,784` valid hrs (2024), **`8,724/8,760`** (2025, masking `April 28, 2025` Iberian blackout starting `10:30Z` where `Load` is `NaN` for 142 quarters and `Nuclear` dropped `3,384 → 0 MW`!) |
| 2025 ERA5 Spanish 2 m air temperatures | [Open-Meteo ERA5 archive](https://open-meteo.com/en/docs/historical-weather-api) (`Madrid`, `Seville`, `Zaragoza`) | 415,865 / 419,610 / 417,388 | `08c4d0aa` / `dbef2ecd` / `d3ae71ce` | Fixed `utc_offset_seconds = +3600` (`GMT+1`, no DST jump — verified diurnal peak `15:00Z` in both winter & summer!); Madrid `−4.0..40.5 °C` (`90 °C COP` mean `2.222`), Seville `2.331`, Zaragoza `2.244` |
| 2025 Spain `6.1TD`/`6.2TD` tariffs & calendar | Official BOE docs: `BOE-A-2024-26218` (*peajes* PDF), `BOE-A-2024-27289` (*cargos* Seg. 3/4 + capacity payments PDF), `BOE-A-2025-5341` (Annex II modification; cached as `BOE-A-2025-5341_corr.pdf`, HTML content), `BOE-A-2020-1066` (`boe_circ3_2020.html`, `Circular 3/2020` calendar & `P1 ≤ … ≤ P6`) | 425,238 / 334,052 / 38,888 / 218,604 | `d5df03c6` / `8e5b57d4` / `4642c7ca` / `92574389` | Verbatim 6-decimal extraction; `IEE = 5.11269632%` (`Ley 38/1992 art. 99`); `Tipo D` 2025 weekdays: `Jan 1, Jan 6, May 1, Aug 15, Dec 8, Dec 25` (`Oct 12`, `Nov 1`, `Dec 6` fall on weekends) |
| 2025 natural gas baseline | [MIBGAS 2025 Annual Report](https://www.mibgas.es) PVB mean `€38.26/MWh` + `Impuesto sobre Hidrocarburos` `€2.34/MWh` (`0.65 €/GJ`) + indicative `€6.00/MWh` industrial toll | — | published | `€46.60/MWh_Hi` → **`€51.78/MWh_th`** at `η_LHV = 0.90` (`224.0 kg CO₂/MWh_th`); sensitivity band `€40–€65/MWh_th` tested |

**2025 Spanish physical mix & empirical OLS-with-intercept MEF (direct factors: Gas `370`, Hard coal `950`, Oil `700`, Waste `300 kg CO₂/MWh_el` net):**
In 2025, Energy-Charts `ES` records `237.67 TWh` load (`237.65 TWh` across the `8,724` valid aligned hours), `−9.31 TWh` net cross-border export balance, `55.57 TWh` wind + `52.52 TWh` solar, `51.91 TWh` nuclear, `52.13 TWh` fossil gas, `30.24 TWh` hydro (RoR + reservoir, plus `9.10 / −9.37 TWh` pumped storage), and only `1.31 TWh` coal (`AvgCI_dom = 84.78 kg/MWh`; 2024 `79.90 kg/MWh`):

| 2025 `ES` Day-Ahead price bin | `n` (valid hour-diffs) | `dCO₂/dFos` (`kg/MWh`) | `dCO₂/dNL` (`kg/MWh`) | `dGas/dNL` | `dCoal/dNL` | `dHydro/dNL` | `dXB/dNL` |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`P ≤ €0/MWh`** *(curtailed → `0` under Curt)* | `783` | `368.4` | **`29.8`** | `0.085` | `−0.002` | `0.446` | `0.398` |
| **`€0 < P ≤ €30/MWh`** | `1,825` | `368.1` | `54.9` | `0.150` | `−0.001` | `0.492` | `0.336` |
| **`€30 < P ≤ €60/MWh`** | `1,283` | `369.9` | `69.4` | `0.187` | `0.000` | `0.470` | `0.319` |
| **`€60 < P ≤ €100/MWh`** | `2,336` | `370.6` | `107.9` | `0.290` | `0.000` | `0.433` | `0.283` |
| **`€100 < P ≤ €150/MWh`** | `2,215` | `373.0` | **`123.0`** | `0.328` | `0.001` | `0.384` | `0.316` |
| **`P > €150/MWh`** | `280` | `378.7` | `114.3` | `0.299` | `0.004` | `0.365` | `0.345` |

- **2025 `6.1TD` period collision with negative/zero spot prices (`797` hrs `≤ €0` total):**

| Period | Power (`peaje+cargo`, `€/kW-yr`) | Energy (`peaje+cargo+cap`, `€/MWh`) | Total hrs | Mean spot (`€/MWh`) | Hrs `≤ €0` (`%` of period) | Share of all `≤ €0` |
|---|---:|---:|---:|---:|---:|---:|
| **`P1`** *(Jan/Feb/Jul/Dec wd 09–14, 18–22)* | `28.791866` | `45.268` | `765` | `98.61` | `0` (`0.0%`) | `0.0%` |
| **`P2`** | `15.077643` | `25.211` | `964` | `82.78` | `20` (`2.1%`) | `2.5%` |
| **`P3`** | `6.559170` | `11.945` | `854` | `64.17` | `45` (`5.3%`) | `5.6%` |
| **`P4`** | `5.172085` | `6.387` | `1,035` | `51.33` | `179` (`17.3%`) | `22.5%` |
| **`P5`** | `1.932805` | `2.501` | `462` | `39.88` | `157` (`34.0%`) | `19.7%` |
| **`P6`** *(wd 00–08, wknd, Tipo D)* | `0.916088` | `1.443` | `4,680` | `62.04` | `396` (`8.5%`) | `49.7%` |

  Under `61td_solar_all` (weekday `09:00–18:00` moved to `P6`), `780/797` (`97.9%`) of `≤ €0` hours fall in `P6` (only `17` evening `18:00–22:00` hours remain in `P4`).

---

## 2. Solver verification, negative-price guard & 15-min / 2024 checks

- **Negative-price simultaneous cycling eliminated & MILP-verified:** On `spot 0.8 MW` and `1.6 MW`, an unguarded LP cycles simultaneously (`max_sim = 0.95 MW_th`, `€153,583.77`). Adding `d_t = 0` on `lin_price <= 0` gives `max_sim = 0.0e+00`, **`€153,584.32`**, matching exact lazy **HiGHS MILP (`797` binaries, `neg_dis = 0.00`) to `€0.00`**. On `61td 0.8 MW`, weak-duality `gap = 2.9e-11`, independent direct re-billing `rel_err = 0.0e+00`, and `max_sim = 0.0e+00`.
- **Q4 2025 15-minute SDAC vs hourly check (`2025-10-01` to `2025-12-31 CEST`, `8,836` quarters = `2,209` hrs incl. fallback DST):** `15-min` wholesale savings are `€17,351.53` vs hourly `€16,806.99` (`+3.24%`).
- **MEF, threshold (`< €0`, `≤ €10`), monthly-bin (`Mo12`) & clock (`±1 h`) robustness (`Const COP = 2.5, 0.8 MW / 8 MWh`):**
  - `61td`: `CurtF = −6.56%`, `< €0 = −3.91%`, `≤ €10 = −14.82%`, `Mo12 = −6.31%`, `−1h = −6.58%`, `+1h = −6.47%`, `CCGT = −6.37%`.
  - `top200_nl`: `CurtF = −6.93%`, `< €0 = −4.15%`, `≤ €10 = −16.61%`, `Mo12 = −6.64%`, `−1h = −6.96%`, `+1h = −6.83%`, `CCGT = −6.69%`.
- **2024 leap-year replication (`8,784` hrs, constant 2025 `6.1TD` schedule):** `spot` saves `€53,625` (`CurtF −5.89%`, `CurtNL −13.77%`), `61td` saves `€64,918` (`−3.82%`, `−10.14%`), `61td_solar_all` saves **`€104,859`** (`−5.40%`, `−12.90%`), `top200_nl` saves **`€88,823`** (`−5.89%`, `−13.77%`).

---

## 3. Question (A): All-electric `6.1TD` tariff collision vs reforms (`8 MWh` TES, `95%` RTE)

CAPEX matches `ercot_dispatch.py` / `de_dispatch.py` (`€350 / €550 / €1,120 / kW_th` incremental HP + `€50/kWh_th` TES, `7%` WACC / `15 yr`, `CRF = 0.109795`). Revenue-neutral reform scale factors on `Const COP = 2.5` (holding flat no-storage network fee fixed at `€56,841/yr` ex-IEE; `€71,644/yr` Madrid ERA5): `61td_solar_season` `1.104×`, `61td_solar_all` `1.389×`, `top200_nl` `€149,369/MW-yr`.

| Tariff & Design (`2025`, `0.8 MW / 8 MWh` unless noted) | COP | Bill (`€`) | Saved (`€ / %`) | `Pk / P1` (MW) | `AvgCI` | `Foss` | `CurtF` | `CurtNL` | `NL_raw` | Payback (low–high yr) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `spot` (no network, no IEE) | Const `2.5` | `153,584` | `75,184` (`32.9%`) | `0.80 / 0.00` | `+2.42%` | `+2.15%` | **−6.93%** | **−17.16%** | `−13.75%` | `10.0–20.2` |
| `61td` Actual (opt `P1≤…≤P6`) | Const `2.5` | `218,738` | `81,474` (`27.1%`) | `0.80 / 0.00` | `+2.42%` | `+2.19%` | **−6.56%** | **−14.75%** | `−11.52%` | `9.2–18.7` |
| `61td_flat` (`P1=…=P6`) | Const `2.5` | `240,284` | `59,928` (`20.0%`) | `0.80 / 0.80` | `+2.45%` | `+2.19%` | `−6.62%` | `−16.50%` | `−13.19%` | `12.5–25.4` |
| `61td_neg_exempt` (`P≤0` exempt) | Const `2.5` | `216,176` | `82,712` (`27.7%`) | `0.80 / 0.00` | `+2.42%` | `+2.19%` | `−6.88%` | `−14.92%` | `−11.58%` | `9.1–18.4` |
| `61td_solar_season` (Mar–Oct 10–17→P6) | Const `2.5` | `206,459` | `93,753` (`31.2%`) | `0.80 / 0.00` | `+2.37%` | `+2.13%` | `−6.46%` | `−15.20%` | `−12.00%` | `8.0–16.2` |
| **`61td_solar_all` (09–18→P6, rev-neut)**\* | Const `2.5` | **`173,256`** | **`126,956` (`42.3%`)** | `0.80 / 0.00` | `+2.47%` | `+2.21%` | **−6.56%** | **−16.29%** | `−13.01%` | **`5.9–12.0`** |
| **`top200_nl` (rev-neut RL scarcity)** | Const `2.5` | **`184,153`** | **`116,059` (`38.7%`)** | `0.80 / 0.00` | `+2.42%` | `+2.15%` | **−6.93%** | **−17.15%** | `−13.74%` | **`6.5–13.1`** |
| `62td` (`30–72.5 kV` actual) | Const `2.5` | `198,722` | `75,786` (`27.6%`) | `0.80 / 0.00` | `+2.47%` | `+2.22%` | `−6.75%` | `−15.33%` | `−12.01%` | `9.9–20.1` |
| `61td` Actual | **Madrid `90 °C`** | `263,509` | `89,029` (`25.3%`) | `0.80 / 0.07` | `+1.51%` | `+1.30%` | **−6.05%** | **−13.48%** | `−10.77%` | `6.5–11.1` |
| **`61td_solar_all`** | **Madrid `90 °C`** | **`210,901`** | **`141,637` (`40.2%`)** | `0.80 / 0.00` | `+1.74%` | `+1.51%` | `−5.58%` | `−13.98%` | `−11.34%` | **`4.1–7.0`** |
| **`top200_nl`** | **Madrid `90 °C`** | **`223,692`** | **`128,845` (`36.5%`)** | `0.80 / 0.00` | `+1.18%` | `+0.93%` | **−6.57%** | **−15.50%** | `−12.70%` | **`4.5–7.6`** |
| `61td` / `61td_solar_all` / `top200_nl` | **Seville `90 °C`** | `248k / 198k / 210k` | `88.4k / 138.4k / 126.8k` | `0.80 / 0.00–0.01` | `+1.0–1.6%` | `+0.8–1.4%` | `−6.2–−7.2%` | `−14.1–−16.4%` | `−11.2–−13.4%` | `4.4–12.2` |
| `61td` / `61td_solar_all` / `top200_nl` | **Zaragoza `90 °C`** | `260k / 207k / 220k` | `89.1k / 141.4k / 128.3k` | `0.80 / 0.00–0.06` | `+0.9–1.5%` | `+0.6–1.3%` | `−6.1–−7.1%` | `−13.9–−16.1%` | `−11.2–−13.2%` | `4.2–11.5` |

\*Unscaled `61td_solar_all` (without the `1.389×` revenue-neutral uplift) saves `€112,652/yr` (`€170,841` bill) with identical `CurtF −6.56%` and `CurtNL −16.29%`. Adding a flat `€10/MWh` retailer/adjustment margin on `61td` changes savings from `€81,474` to `€80,589/yr` and `CurtNL` from `−14.75%` to `−14.73%`. Exact `Pc` contracted-power vectors (`Const COP = 2.5`): `61td` shifts `[0.4, 0.4, 0.4, 0.4, 0.4, 0.4] → [0.0, 0.649, 0.8, 0.8, 0.8, 0.8]`; `61td_solar_all` shifts `→ [0.0, 0.0, 0.0, 0.0, 0.0, 0.8]`. Low/mid/high abatement cost (`Const COP = 2.5, CurtNL`): `61td` `+€20 / +€518 / +€1,936 /tCO₂` (`−44.1 t/yr`), `61td_solar_all` **`−€916 / −€465 / +€820 /tCO₂`** (`−48.7 t/yr`), `top200_nl` **`−€657 / −€229 / +€991 /tCO₂`** (`−51.3 t/yr`). `1.6 MW / 8 MWh` yields **identical dispatch, savings, and CO₂** to `0.8 MW` at ~2× payback (`11.4–50.0 yr`).

---

## 4. Question (B): Iberian gas-boiler hybrid displacement (`€51.78/MWh_th` base; `1,962.2 tCO₂/yr`)

| Hybrid Design & Tariff (`0.8 MW`) | Saved (`€ / %`) | Gas share | `AvgCI` | `Foss` (0% curt) | `CurtNL` | Full-retrofit payback (low–high yr) |
|---|---:|---:|---:|---:|---:|---:|
| Madrid `90 °C`, `0 MWh`, `61td` / `top200_nl` | `160,082` / `199,428` (`35–44%`) | `29.6%` / `19.9%` | `−58.5%` / `−66.5%` | `−18.4%` / `−20.8%` | `−60.1%` / `−67.8%` | `3.9–12.4` / `3.1–10.0` |
| **Madrid `90 °C`, `8 MWh`, `61td`** | **`214,313` (`47.2%`)** | `18.2%` | **`−67.8%`** | **`−20.5%`** | **`−71.2%`** | **`4.8–11.2`** |
| **Madrid `90 °C`, `8 MWh`, `61td_solar_all`** | **`253,338` (`55.9%`)** | `11.8%` | **`−72.9%`** | **`−21.6%`** | **`−76.4%`** | **`4.0–9.4`** |
| **Madrid `90 °C`, `8 MWh`, `top200_nl`** | **`266,771` (`58.8%`)** | `10.2%` | **`−74.3%`** | **`−22.4%`** | **`−77.9%`** | **`3.8–9.0`** |
| Madrid `75 °C`, `8 MWh`, `61td` / `top200_nl` | `243,790` / `293,909` (`54–65%`) | `10.1%` / `5.1%` | `−76.6%` / **`−80.9%`** | `−32.1%` / **`−33.7%`** | `−79.3%` / **`−83.8%`** | `4.6–11.2` / `3.9–9.3` |
| Seville `90 °C`, `8 MWh`, `61td` / `top200_nl` | `223,594` / `275,868` (`49–61%`) | `15.0%` / `7.8%` | `−71.1%` / `−77.1%` | `−24.3%` / `−26.2%` | `−74.3%` / `−80.4%` | `4.7–11.1` / `3.8–9.0` |

**Gas-price & EU-ETS band (`Madrid 90 °C 0.8/8`):** at `€40/MWh_th`, `61td` saves `€139,373/yr` (`35.2%` gas, `−53.7%` `AvgCI`, `7.3–17.2 yr`, mid-CAPEX `+€11/t`) and `top200_nl` saves `€180,990/yr` (`−62.5%`, `5.6–13.2 yr`, `−€24/t`); at `€65/MWh_th` (e.g., incl. EU ETS for `>20 MW_th` sites), `61td` saves `€316,246/yr` (`3.2–7.6 yr`, `−€110/t`) and `top200_nl` saves `€375,566/yr` (`2.7–6.4 yr`, `−€143/t`).

---

## 5. Reproduce & limits

```bash
python3 projects/industrial-heat/marginal/es_dispatch.py --es workspace/agy/industrial-heat/es
```

**Limits and remaining uncertainties:**
- **Cross-border & hydro coupling:** Hourly Spanish residual-load changes induce `36–49%` hydro reservoir/pumped-storage adjustments and `28–40%` cross-border exchanges (`France`, `Portugal`, `Morocco`). `CurtNL` implicitly treats marginal hydro/cross-border imports as zero-carbon (lower bound of thermal emissions), whereas `CurtFoss` attributes 100% of positive-price marginal changes to domestic Spanish fossil units (upper bound).
- **No plant-level Spanish curtailment telemetry:** Zero/negative Day-Ahead prices (`P_DA ≤ €0`) proxy system-wide oversupply; local transmission/distribution renewable curtailment (`restricciones técnicas`) is not captured in uniform Iberian `ES` pricing.
- **Indicative gas toll, retailer margin & non-energy terms:** The `€6.00/MWh` industrial gas grid toll, excluded commercial electricity margin (checked via `+€10/MWh` flat adder), reactive-power penalties, excess-power penalties (`excesos de potencia`, avoided here via optimal contracted `P1..P6`), and `1 Oct 2025` Q4 15-min settlement (checked `+3.24%` savings vs hourly) are sensitivities. `2024` replication applies constant 2025 `6.1TD` rates.

[Back to marginal-rate test](README.md) · [Industrial heat](../README.md)
