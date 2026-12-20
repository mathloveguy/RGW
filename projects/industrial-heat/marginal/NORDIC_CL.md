# Nordics (`SE3`, `NO2`) & Belgium (`BE`) 2024–2025 industrial heat-pump, thermal-storage & tariff audit

**P5 · Hydro-reservoir Nordic carbon-tax vs nuclear-plus-gas continental contrast trio (strictly native currencies, ex-VAT — zero cross-currency pooling) — Sweden `SE3` (`SEK`, `365` hrs `≤ €0`, `4.17%`), Norway `NO2` (`NOK`, `37` hrs `≤ €0`, `0.42%`), and Belgium `BE` (`EUR`, `CC BY 4.0`, `575` hrs `≤ €0`, `6.56%`) — every figure produced by [`nordic_cl_dispatch.py`](nordic_cl_dispatch.py).**

*(Scope & license note: Chile `SEN` was probed first per the Wave 3 plan; `sipub.api.coordinador.cl` returned `HTTP 403 Authentication parameters missing` requiring a registered `user_key`, and `energiaabierta.cl` timed out (`HTTP 000`). Per P5 zero-auth/no-bypass rules, `BE` [`CC BY 4.0`] was selected as the third market. **Zero PJM data**.)*

Four headline findings emerge from full-year 2025 (plus 2024 replication & Q4 `15-min` MTU check) certified HiGHS LP/MILP dispatches on a synthetic flat `1.0 MW_th` process load (`0.8 MW_e / 8–12 MWh_th`, `95%` RTE, `0.1%/h` standing loss):

1. **Nordic carbon taxes + low industrial electricity taxes deliver the fastest hybrid paybacks in P5 (`1.0–3.4 yr` `SE3`, `1.6–4.7 yr` `NO2`) — *even without* tariff reform and under `EU ETS`.** `Skatteverket` 2025 gas taxes (`4,492 SEK/1,000 m³` = `SEK 453.7/MWh_th`) push Non-ETS gas boilers to **`SEK 1,023.99/MWh_th`** vs `6 SEK/MWh` (`0.6 öre/kWh`) manufacturing `energiskatt`, so Stockholm `90 °C` (`COP = 2.023`) under *actual* winter-peak `Ellevio L10L` saves **`SEK 6,524,915/yr` (`0.4%` gas, `1.2–2.2 yr`)** — and **`SEK 5,268,799/yr` (`1.4–2.7 yr`)** under `EU ETS + energiskatt`. In `NO2`, `2025 CO₂-avgift` (`2.80 NOK/Sm³`) drives Non-ETS boilers to **`NOK 910.55/MWh_th`** vs `6.00 NOK/MWh` (`0.60 øre/kWh`) industrial `elavgift`: Kristiansand `90 °C` (`COP = 2.041`) under actual `Glitre Nett` saves **`NOK 4,268,541/yr` (`1.1%` gas, `1.9–3.6 yr`)** — and **`NOK 3,249,816/yr` (`2.5–4.7 yr`)** under `EU ETS`.
2. **Hydro-dominated `SE`/`NO` expose a severe domestic `dCO₂/dFoss` OLS artifact — requiring `CurtNL` and continental-export (`XB400`) checks.** In `SE` (`Fossil gas = 15.7 GWh`, `0.01%` of `159.85 TWh`; `Others = 5,760.7 GWh`), `var(ΔFgas) = 9.37 MW²` vs `var(ΔOthers) = 2,212.7 MW²` (`cov/var = 0.998`), inflating naive `dCO₂/dFoss` to **`635–807 kg/MWh`** (`SE3` all-electric `Foss +201%..+310%`, `±1 h` `CurtP0` swinging **`−113.32% / +38.16% / +304.19%`**!). `NO` (`0.68%` gas, `AvgCI = 3.1`) suffers the same near-zero denominator (`+84%..+300%`). By contrast, `CurtNL` is rock-solid (`SE3 −6.96%..−8.37%`, `NO2 −7.32%..−7.49%` all-electric; `−95%..−99%` hybrid), and even under a harsh illustrative **`400 kg/MWh` continental export-displacement margin (`XB400`)**, `SE3 90 °C` still cuts **`−15.5%`** (`60 °C: −38.5%`) and `NO2 90 °C` cuts **`−11.6%..−11.9%`**.
3. **Belgium (`BE`, `AvgCI = 110.5 kg/MWh`: `32.9%` nuclear, `23.3%` gas, `32.5%` VRE) cuts *every* CO₂ metric simultaneously on `90 °C` hybrids (`COP_be`: `AvgCI 0.49`, `Foss 1.73–1.79`) — making it Europe's clean middle ground between `FR` and `NL`.** Because Belgian gas excise is tiny (`€1.20/MWh_Hs` non-EBO → **`€51.87/MWh_th`** Non-ETS), actual `Fluvius Antwerpen MS` pays back slowly (`€78,349/yr`, `8.7–16.5 yr`, `28.0%` gas). Moving to host-tier `25–100 GWh` + revenue-neutral **`top200_nl`** cuts payback to **`3.6–6.8 yr` Non-ETS (`€189,489/yr`, `AvgCI −64.6%, Foss −13.8%, CurtP0 −23.4%, CurtNL −71.2%`)** and **`2.2–4.2 yr` EU ETS (`€312,004/yr`, `6.2%` gas, `−71.6% / −14.6% / −24.1% / −77.7%`)**.
4. **Hydro reservoirs damp intra-hour Q4 `15-min` MTU arbitrage by `~3×` vs thermal/VRE `BE`.** Q4 2025 `15-min` vs hourly lifts wholesale arbitrage only **`+4.40%` (`SE3`)** and **`+3.76%` (`NO2`)** — versus **`+12.51%` (`BE`)**, mirroring `NL` (`+11.42%`). All-electric `BE` (`0.8/8–12`) delivers zero-reversal cuts (`CurtP0 −10.8%..−14.8%`, `CurtNL −11.3%..−14.4%` [`0.8/8`: `−11.3%..−13.6%`]; `±1 h` `−12.66%..−13.13%`), with `top200_nl_host` cutting Antwerp `90 °C` payback `8.7–12.0 → 4.6–6.3 yr`.

All figures are **AI-checked modeled LP/MILP dispatches** on public historical 2024–2025 data and published/indicative 2025 tariffs (no metered site bills, vendor quotes, human expert review, or realized emissions; **zero PJM data**).

---

## 1. Data sources, license discipline, EDS cross-check & empirical MEFs

**Strict license & open-data guard:** `SE3` and `NO2` spot prices come from **Energinet `Energi Data Service`** (zero-auth official open data: `Elspotprices` 2024 + Q1–Q3 2025, `DayAheadPrices` Q4 2025 `15-min` MTU). `BE` (`/price` 2024–2025) and cross-check files (`SE4`, `NO2` 2025; `NO2` 2024) assert `"CC BY 4.0" in license_info` in code (restricted Energy-Charts `/price` zones such as `SE3` are **not** used). **Independent parser validation:** `EDS` vs `EC CC BY 4.0` hourly `2025` agrees to **`max = 0.000015 EUR/MWh` (`SE4`, `mean = 0.000001`, SHA `09c31aa4b136`)** and **`max = 0.000013 EUR/MWh` (`NO2`, `mean = 0.000001`, SHA `fcb381147065`)**.

| Dataset (`/tmp/rgw_heat/nordic_cl/`) | Coverage & source | SHA-256 (12) | Verification |
|---|---|---|---|
| `SE3` (`eds_se3_elspot_2024`, `eds_nordic_elspot_2025_q1q3`, `eds_nordic_da_2025_q4`, `ec_se_power_2025`, `ec_se_cbpf_2025`) | EDS open data + EC `se`, `Europe/Stockholm` | `7768c8093ec0`, `383ca26bdb8b`, `f7b551c76c09`, `ea4b74dc6dd5`, `849d99abf567` | `8,760/8,760` hrs (`8,836` Q4 `15-min`), `8,784` (2024); mean `SEK 511.69` (`€46.23`, `−25.05..413.16 EUR`), `<0`: `345` (`3.94%`), `≤0`: `365` (`4.17%`); `159.85 TWh` (`Hydro 42.8%`, `Nuc 27.9%`, `Wind 24.3%`, `Others 3.6%`, `Solar 1.4%`, `Fgas 0.01%`), `XB = −35.04 TWh`; `CBPF r = 0.97258` |
| `NO2` (`ec_no2_price_2024`, combined EDS 2025, `ec_no_power_2025`, `ec_no_cbpf_2025`) | EDS open data + EC `CC BY 4.0` + `no`, `Europe/Oslo` | `1d044c050d64`, `383ca26bdb8b`, `f7b551c76c09`, `bd0018fcddaf`, `63e964cc0feb` | `8,760/8,760` hrs (`8,836` Q4 `15-min`), `8,784` (2024); mean `NOK 766.38` (`€65.40`, `−10.60..493.32 EUR`), `<0`: `36` (`0.41%`), `≤0`: `37` (`0.42%`); `159.46 TWh` (`Res. Hydro 71.2%`, `RoR 17.6%`, `Wind 8.5%`, `PS 1.6%`, `Fgas 0.7%`), `XB = −23.74 TWh`; `CBPF r = 0.98875` (`1` missing hr; `Wind offshore 5,687` NaNs zeroed, `7.8 GWh`) |
| `BE` (`ec_be_price_2025/2024`, `ec_be_power_2025`, `ec_be_cbpf_2025`) | Energy-Charts (`CC BY 4.0`), `Europe/Brussels` | `66c92478f614`, `50a8424268f4`, `b875a1d74811`, `1a98146f7704` | `8,760/8,760` hrs (`8,836` Q4 `15-min`), `8,784` (2024), `0` NaNs; mean `€82.57` (`−462.33..517.57`), `<0`: `519` (`5.92%`), `≤0`: `575` (`6.56%`); `68.82 TWh` (`Nuc 32.9%`, `Gas 23.3%`, `Solar 14.8%`, `WindOff 9.9%`, `WindOn 7.8%`), `XB = +14.25 TWh`; `CBPF r = 0.99217` |
| 2025 ERA5 2 m air temps (UTC) | Open-Meteo Archive (`6` cities) | `269fa164543c`, `cbf30d4b8a82`, `e5d12e1b6db7`, `da58994e1cc2`, `3590b67ee6a2`, `3e2c77e7e77c` | Lorenz-Carnot (`η_L = 0.50`, `5 K` pinches): Stockholm `8.4 °C` (`90 °C 2.023`, `75 °C 2.327`, `60 °C 2.786`), Gothenburg `9.3 °C` (`2.040`); Kristiansand `9.3 °C` (`2.041`, `75 °C 2.352`), Stavanger `9.2 °C` (`2.036`); Antwerp `12.1 °C` (`2.109`, `75 °C 2.448`, `60 °C 2.970`), Liège `12.1 °C` (`2.109`) |

**Published 2025 tariff & gas schedules (ex-VAT; `η_HHV = 0.81 [= 0.90 LHV]`, `224.0 kg CO₂/MWh_th`; ECB 2025 annual avg FX `EUR/SEK = 11.0671`, `EUR/NOK = 11.7182` used *only* to translate EU-wide `TTF`/`EU ETS`/CAPEX into native units):**
- **`SE3` (`SEK`; `Ellevio L10L` `6–24 kV` + `Skatteverket` `SFS 1994:1776`):** `Ellevio L10L` (published sheet; `2025/2026` vintage note in Limits): `årseffektavgift 370 SEK/kW-yr` + `höglasteffektavgift 101 SEK/kW-mo` (weekdays `06–22`, Nov–Mar, excl. 6 weekday SE holidays) + `50 SEK/MWh` (`4,600 SEK/mo` fixed cancels). `Energiskatt`: **`6 SEK/MWh`** (`0.6 öre/kWh`, `tillverkningsindustri`) vs **`439 SEK/MWh`** (`43.9 öre/kWh`, standard). Gas (`11.0 MWh_LHV/1,000 m³`; `TTF` + indicative `60 SEK/MWh_Hs` toll): Non-ETS adds `1,259 + 3,233 = 4,492 SEK/1,000 m³` (`453.7 SEK/MWh_th`) = **`SEK 1,023.99/MWh_th` (`SEK 8,970,121/yr`)**; `EU ETS + energiskatt` = `SEK 879.46/MWh_th`; `EU ETS` excl. `energiskatt` = `SEK 752.28/MWh_th`.
- **`NO2` (`NOK`; `Glitre Nett` `høyspent >100 MWh/yr` + `Skatteetaten` 2025):** `energiledd 66 NOK/MWh`, `effektledd` monthly max: `96/32 NOK/kW-mo` winter/summer (Jan–Aug) and `88/29.50` (Sep–Dec; `1,000 NOK/mo` fixed cancels). `Elavgift` 2025: **`6.00 NOK/MWh`** (`0.60 øre/kWh` industri, 2025/2026; `2024 = 0.58`) vs stepped standard (`97.90` Jan–Mar, `169.30` Apr–Sep, `125.30` Oct–Dec). Gas (`10.0 kWh_LHV/Sm³`; `TTF` + indicative `60 NOK/MWh_Hs` toll): 2025 `CO₂-avgift` **`2.80 NOK/Sm³`** (`2026 = 3.26`) = **`NOK 910.55/MWh_th` (`NOK 7,976,428/yr`)** Non-ETS; **`NOK 792.18/MWh_th`** EU ETS.
- **`BE` (`EUR`; `VREG / Fluvius Antwerpen` 2025 `MS 1–26 kV` incl. Elia + `FOD Financiën` `Programmawet Art. 419`):** `toegangsvermogen €33.6583/kVA-yr`, `maandpiek €4.5253/kW-mo` (`12 mo = €54.3036/kW-yr`), indicative `ODV+toeslagen €5.00/MWh` (`databeheer €57.65/yr` cancels). `Bijzondere accijns` (`zakelijk`): `14.21/12.09/11.39/10.69 €/MWh` (`0–20/20–50/50–1k/1k–25k MWh/yr`; fixed tier 1–3 surcharge `€777.40/yr`), host `25–100 GWh/yr` = **`€2.73/MWh`**. Gas (`TTF €36.315` + indicative `€4.50` toll + `€1.20` non-EBO / `€0.54` EBO): **`€51.87/MWh_th` (`€454,384/yr`)** Non-ETS; **`€67.50/MWh_th` (`€591,334/yr`)** EU ETS (EBO).

**2025 empirical OLS-with-intercept MEFs (`kg CO₂/MWh_el`; `EF`: HC `900`, Gas `385`, CDG `800`, Oil `700`, Waste/Others `300`):**
- **`SE` (`AvgCI = 10.8`, pure-fossil `0.0`):** `≤ €0` (`365`): `dCO₂/dNL 8.1`, `dXB +0.56` (`NO +0.36, DK +0.23, DE +0.14, PL +0.11, LT +0.03`); `(0,30]` (`3,170`): `4.8 / +0.18`; `(30,60]` (`2,901`): `8.7 / +0.31`; `(60,120]` (`1,760`): `12.0 / +0.41`; `>120` (`564`): `13.4 / +0.56`. *(Naive `dCO₂/dFoss = 138.8–806.6` is degenerate — see Finding #2.)*
- **`NO` (`AvgCI = 3.1`):** `≤ €0` (`37`): `dCO₂/dNL −1.2`, `dXB +0.18` (`DE +0.26, NL +0.12, DK −0.11, UK −0.13, SE −0.21`); `(0,30]` (`760`): `−4.0 / +0.07`; `(30,60]` (`2,843`): `0.0 / −0.59`; `(60,120]` (`4,697`): `−0.2 / −0.39`; `>120` (`423`): `−0.4 / +0.47`. *(Naive `dCO₂/dFoss = 293.5–404.4` on `0.68%` gas.)*
- **`BE` (`AvgCI = 110.5`, `104.3` excl. Others):** `≤ €0` (`575`): `dCO₂/dF 408.3`, `dCO₂/dNL 20.2`, `dXB +0.73` (`FR +0.86, NL −0.30, DE +0.12, GB +0.11`); `(0,50]` (`1,142`): `401.0 / 38.0 / +0.63`; `(50,100]` (`4,138`): `388.8 / 97.9 / +0.50` (`dGas +0.25`); `(100,150]` (`2,457`): `387.6 / 134.8 / +0.35` (`dGas +0.34`); `>150` (`448`): `388.5 / 127.4 / +0.33`.

---

## 2. All-electric tariff audit (`1.0 MW_th`, `0.8 MW_e / 8 MWh_th`, `95%` RTE, `0.1%/h` loss)

*Note: `SE3`/`NO2` `Foss` and `CurtP0` columns reflect tiny-denominator domestic OLS artifacts (shown verbatim from `run_output.txt` for auditability; interpret **`CurtNL`** and §3 `XB400`). `1.6/8` (`Const 2.5`) matches `0.8/8` dispatch (`pk = 0.80`) at higher payback (`SE3 top200_nl_ind 11.3–23.9 yr`, `NO2 14.3–30.4 yr`, `BE top200_nl_host 7.9–16.9 yr`).*

| Market (`Cur`) & Block / Tariff | Bill | Saved (`%`) | `Pk` | `AvgCI` | `Foss`* | `CurtP0`* | `CurtNL` | Payback (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`SE3`** (`SEK`) `Const 2.5` `spot_only` | `1,172,536` | `620,416` (`34.6%`) | `0.80` | `+2.41%` | `+285.27%` | `+38.16%` | `−8.26%` | `9.6–15.1` |
| **`SE3`** `Const 2.5` `ellevio_l10l_ind` (act) | `1,850,932` | `488,244` (`20.9%`) | `0.80` | `+2.30%` | `+239.70%` | `+2.08%` | `−7.62%` | `12.2–19.2` |
| **`SE3`** `Const 2.5` `l10l_ind_neg_exempt` | `1,848,583` | `490,593` (`21.0%`) | `0.80` | `+2.30%` | `+238.00%` | `−7.83%` | `−7.58%` | `12.2–19.1` |
| **`SE3`** `Const 2.5` **`top200_nl_ind`** (rn) | **`1,533,171`** | **`806,005` (`34.5%`)** | `0.80` | `+2.40%` | `+269.25%` | `+22.63%` | `−8.23%` | **`7.4–11.6`** |
| **`SE3`** `Stockholm 90 °C` `ellevio_l10l_ind` | `2,451,662` | `603,959` (`19.8%`) | `0.80` | `+1.56%` | `+210.25%` | `+47.58%` | `−6.77%` | `8.5–11.0` |
| **`SE3`** `Stockholm 90 °C` **`top200_nl_ind`** | **`2,134,904`** | **`920,717` (`30.1%`)** | `0.80` | `+1.68%` | `+238.75%` | `+72.26%` | `−7.25%` | **`5.6–7.2`** |
| **`NO2`** (`NOK`) `Const 2.5` `spot_only` | `2,247,590` | `437,813` (`16.3%`) | `0.80` | `+2.03%` | `+260.57%` | `+221.08%` | `−7.36%` | `14.5–22.7` |
| **`NO2`** `Const 2.5` `glitre_hs_ind` (act) | `3,000,809` | `233,482` (`7.2%`) | `0.80` | `+1.52%` | `+195.54%` | `+162.96%` | `−5.81%` | `27.1–42.6` |
| **`NO2`** `Const 2.5` **`top200_nl_ind`** (rn) | **`2,562,684`** | **`671,607` (`20.8%`)** | `0.80` | `+2.03%` | `+260.32%` | `+220.83%` | `−7.39%` | **`9.4–14.8`** |
| **`NO2`** `Kristiansand 90 °C` `glitre_hs_ind` | `3,721,738` | `336,235` (`8.3%`) | `0.80` | `+0.84%` | `+108.29%` | `+84.38%` | `−4.53%` | `16.2–21.2` |
| **`NO2`** `Kristiansand 90 °C` **`top200_nl_ind`** | **`3,299,297`** | **`758,675` (`18.7%`)** | `0.80` | `+1.09%` | `+141.08%` | `+113.59%` | `−5.38%` | **`7.2–9.4`** |
| **`BE`** (`EUR`) `Const 2.5` `spot_only` | `212,339` | `76,992` (`26.6%`) | `0.80` | `+2.47%` | `+10.99%` | `−12.57%` | `−13.55%` | `7.0–11.0` |
| **`BE`** `Const 2.5` `fluvius_ms_std` (act) | `339,238` | `41,033` (`10.8%`) | `0.77` | `+2.27%` | `+10.14%` | `−11.80%` | `−12.91%` | `13.2–20.7` |
| **`BE`** `Const 2.5` `fluvius_host_neg_exempt` | `306,705` | `44,896` (`12.8%`) | `0.80` | `+1.96%` | `+8.77%` | **`−14.71%`** | `−11.34%` | `12.0–18.9` |
| **`BE`** `Const 2.5` **`top200_nl_host`** (rn) | **`248,342`** | **`103,259` (`29.4%`)** | `0.80` | `+2.45%` | `+10.94%` | `−12.60%` | `−13.57%` | **`5.2–8.2`** |
| **`BE`** `Antwerp 90 °C` `fluvius_ms_std` | `409,691` | `55,578` (`11.9%`) | `0.80` | `+1.52%` | `+7.18%` | `−10.93%` | `−11.78%` | `8.7–12.0` |
| **`BE`** `Antwerp 90 °C` **`top200_nl_host`** | **`325,604`** | **`105,603` (`24.5%`)** | `0.80` | `+1.56%` | `+7.33%` | `−10.82%` | `−11.80%` | **`4.6–6.3`** |
| **`BE`** `Antwerp 75 °C` `top200_nl_host` | `271,426` | `103,426` (`27.6%`) | `0.80` | `+1.59%` | `+7.69%` | `−13.28%` | `−13.11%` | `4.9–7.1` |

*Static baseline (`static_spot+...`) saves `0` (`0.0%`, `0.00%` ΔCO₂) in every block. `12 MWh_th` (`Const 2.5`) lifts `top200` savings to `SEK 940,097` (`8.7–12.3 yr`), `NOK 836,346` (`10.4–14.7 yr`), and `€114,431` (`6.5–9.2 yr`). Alternate cities (`Gothenburg`, `Stavanger`, `Liège` `90 °C`) match primary cities within `≤ 0.14 pp` on `CurtNL` and `≤ 0.50 pp` on savings `%`.*

---

## 3. Hybrid gas-boiler displacement, `COP_be` & continental `XB400` check (`0.8/8`, `1,962.2 t CO₂/yr`)

*`COP_be` (`NL`/domestic `AvgCI`): `SE3 AvgCI = 0.05`, `NL = 0.02–0.06` (`Foss 0.62–3.60` artifact); `NO2 AvgCI = 0.01`, `NL = 0.00` (`Foss 1.70–1.81`); **`BE AvgCI = 0.49`, `Foss = 1.73–1.79`, `NL = 0.09–0.60`**. Illustrative continental `400 kg/MWh` export margin (`XB400`) → `COP_be = 1.79`.*

| Market (`Cur`) & Case (`COP`, Tariff) | Saved (`/yr`) | Gas % | `AvgCI` | `Foss`* | `CurtP0`* | `CurtNL` | `XB400` | Payback (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`SE3`** Stockholm `90 °C` (`2.023`), `l10l_ind` Non-ETS | **`SEK 6,524,915`** | `0.4%` | `−97.2%` | `+56.0%` | `+46.0%` | `−97.9%` | **`−15.5%`** | **`1.2–2.2`** |
| **`SE3`** Stockholm `90 °C`, `l10l_std` (`439 SEK`) Non-ETS | `SEK 4,634,566` | `2.5%` | `−95.1%` | `+56.4%` | `+46.7%` | `−95.9%` | `−15.6%` | `1.6–3.1` |
| **`SE3`** Stockholm `90 °C`, **`top200_ind`** Non-ETS | **`SEK 7,298,523`** | `1.1%` | `−96.5%` | `+56.6%` | `+46.6%` | `−97.3%` | `−15.5%` | **`1.0–2.0`** |
| **`SE3`** Stockholm `90 °C`, `l10l_ind` EU ETS + `etax` | `SEK 5,268,799` | `1.3%` | `−96.3%` | `+56.4%` | `+46.5%` | `−97.0%` | `−15.5%` | `1.4–2.7` |
| **`SE3`** Stockholm `90 °C`, `l10l_ind` EU ETS (`0 etax`) | `SEK 4,177,733` | `3.0%` | `−94.7%` | `+56.5%` | `+46.6%` | `−95.4%` | `−15.5%` | `1.8–3.4` |
| **`SE3`** Gothenburg `90 °C` (`2.040`), `l10l_ind` Non-ETS | `SEK 6,566,411` | `0.4%` | `−97.2%` | `+54.5%` | `+44.5%` | `−97.9%` | `−16.4%` | `1.1–2.2` |
| **`SE3`** Stockholm `60 °C` (`2.786`), `l10l_ind` Non-ETS | `SEK 7,182,123` | `0.1%` | `−98.1%` | `+14.3%` | `+6.1%` | `−98.7%` | **`−38.5%`** | `1.0–2.0` |
| **`NO2`** Kristiansand `90 °C` (`2.041`), `glitre_ind` Non-ETS | **`NOK 4,268,541`** | `1.1%` | `−98.3%` | `−14.8%` | `−15.2%` | `−99.1%` | **`−11.9%`** | **`1.9–3.6`** |
| **`NO2`** Kristiansand `90 °C`, `glitre_std` Non-ETS | `NOK 3,696,845` | `1.6%` | `−97.7%` | `−14.8%` | `−15.2%` | `−98.5%` | `−11.9%` | `2.2–4.1` |
| **`NO2`** Kristiansand `90 °C`, **`top200_ind`** Non-ETS | **`NOK 5,079,995`** | `1.5%` | `−97.8%` | `−14.5%` | `−14.9%` | `−98.7%` | `−11.7%` | **`1.6–3.0`** |
| **`NO2`** Kristiansand `90 °C`, `glitre_ind` EU ETS | `NOK 3,249,816` | `2.7%` | `−96.7%` | `−14.7%` | `−15.2%` | `−97.5%` | `−11.9%` | `2.5–4.7` |
| **`NO2`** Stavanger `90 °C` (`2.036`), `glitre_ind` Non-ETS | `NOK 4,258,952` | `0.9%` | `−98.4%` | `−14.5%` | `−14.9%` | `−99.2%` | `−11.6%` | `1.9–3.6` |
| **`BE`** Antwerp `90 °C` (`2.109`), `fluv_std` Non-ETS | `€78,349` | `28.0%` | `−55.4%` | `−12.6%` | `−22.1%` | `−61.5%` | `—` | `8.7–16.5` |
| **`BE`** Antwerp `90 °C`, `fluv_hst` Non-ETS | `€104,149` | `20.3%` | `−61.1%` | `−13.4%` | `−22.9%` | `−67.5%` | `—` | `6.5–12.4` |
| **`BE`** Antwerp `90 °C`, `top200_std` Non-ETS | `€161,591` | `20.6%` | `−60.9%` | `−13.3%` | `−22.9%` | `−67.4%` | `—` | `4.2–8.0` |
| **`BE`** Antwerp `90 °C`, **`top200_hst`** Non-ETS | **`€189,489`** | `15.6%` | `−64.6%` | `−13.8%` | `−23.4%` | `−71.2%` | `—` | **`3.6–6.8`** |
| **`BE`** Antwerp `90 °C`, `fluv_hst` EU ETS (EBO) | `€222,527` | `8.1%` | `−70.1%` | `−14.5%` | `−24.0%` | `−76.4%` | `—` | `3.1–5.8` |
| **`BE`** Antwerp `90 °C`, **`top200_hst`** EU ETS (EBO) | **`€312,004`** | **`6.2%`** | **`−71.6%`** | **`−14.6%`** | **`−24.1%`** | **`−77.7%`** | `—` | **`2.2–4.2`** |
| **`BE`** Antwerp `60 °C` (`2.970`), `fluv_hst` Non-ETS | `€187,870` | `7.4%` | `−77.0%` | `−37.2%` | `−43.8%` | `−81.3%` | `—` | `3.6–6.9` |
| **`BE`** Waste-Heat `3.50`, `fluv_hst` Non-ETS | `€233,063` | `0.1%` | `−85.5%` | `−48.6%` | `−55.1%` | `−89.4%` | `—` | `2.9–5.6` |

*Liège `90 °C` ETS `top200_hst` matches Antwerp (`€312,012`, `6.3%` gas, `2.2–4.2 yr`).*

---

## 4. Verification, Q4 15-min MTU, 2024 check & limits

- **Self-checks (all asserted in code):** Exact heat/storage balance (`< 1e-6`), weak-duality gap (`< 1e-5`), zero simultaneous cycling (`max_sim = 0.0e+00`), **`max |re-bill − LP| = 0.0000/yr`** across every block in `SEK`, `NOK`, and `EUR`.
- **Exact HiGHS MILP cross-check (wholesale `0.8/8`):**
  - `SE3`: unguarded `SEK 1,172,527.31` (`sim = 1.00`) → guard `1,172,535.93` (`0.0e+00`) → MILP (`365` bin) **`1,172,528.05`** (`0.0e+00`, `neg_dis = 4.5`, diff `+SEK 7.88`).
  - `NO2`: unguarded = guard = MILP (`37` bin, **`NOK 2,247,589.88`**, `neg_dis = 0.0`, diff **`NOK 0.00`**).
  - `BE`: unguarded `€212,338.00` (`sim = 0.95`) → guard `€212,339.22` (`0.0e+00`) → MILP (`575` bin) **`€212,338.05`** (`0.0e+00`, `neg_dis = 3.3`, diff `+€1.17`).
- **Q4 2025 `15-min` vs hourly (`8,836` slots):** `SE3` `SEK 157,281` vs `150,660` (**`+4.40%`**); `NO2` `NOK 78,056` vs `75,230` (**`+3.76%`**); `BE` `€12,780` vs `€11,359` (**`+12.51%`**).
- **2024 replication (`8,784` hrs):** `SE3` (`<0: 652`, `≤0: 753`, `SEK 395.88 / €35.77`): `SEK 388,041` (`CurtP0_proxy −4.05%`); `NO2` (`206 / 235`, `NOK 587.41 / €50.13`): `NOK 342,890` (`−0.43%`); `BE` (`404 / 457`, `€70.32`): `€64,041` (`−2.49%`).
- **`±1 h` MEF robustness (wholesale `0.8/8`, Const `2.5`):** `SE3` `CurtNL −6.96% / −8.26% / −8.37%` (`CurtP0` degenerate: `−113.32% / +38.16% / +304.19%`); `NO2` `CurtNL −7.49% / −7.36% / −7.32%` (`CurtP0 +258.10% / +221.08% / +210.04%`); `BE` `CurtP0 −12.66% / −12.57% / −13.13%`, `CurtNL −12.66% / −13.55% / −11.09%`.

```bash
python3 projects/industrial-heat/marginal/nordic_cl_dispatch.py --data /tmp/rgw_heat/nordic_cl
```

**Limits:** (1) Synthetic flat `1.0 MW_th` load, `charge = discharge = 1.0 MW_th`, unity PF, parametric Lorenz-Carnot COP (no VFD part-load). (2) `SE3`/`NO2` use *national* `public_power` (`SE`: `Others 5.76 TWh` drives naive `dCO₂/dFoss` distortion; `NO`: `1` missing hr & `Wind offshore` `5,687` NaNs zeroed). (3) `Ellevio L10L` rates (`4,600 / 370 / 101 / 5`) match Ellevio's published sheet effective Jan 2026 (`2025` leaf PDF vintage not separately archived); `Glitre Nett` `32/96 → 29.50/88` split reflects `1 Sep 2025` log; `BE` `ODV+toeslagen €5/MWh` and gas grid tolls (`60 SEK`, `60 NOK`, `€4.50/MWh_Hs`) are indicative. (4) Sweden's gas grid covers mainly SW Sweden (Gothenburg, not Stockholm — district heating/biomass dominate Swedish process heat, so the gas counterfactual tests *remaining* fossil-gas sites). (5) `NO2` mainland industrial gas use is small; `XB400` is an illustrative continental thermal-displacement sensitivity, not a multi-zone dispatch model. (6) EU ETS cap vs non-ETS boiler & Scope 3 exclusions apply; AI-check simulation only (no site bills/vendor quotes/human review/realized emissions).

[Back to synthesis](SYNTHESIS.md) · [Industrial heat](../README.md)
