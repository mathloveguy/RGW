# 4-year (`2022–2025`) multi-regime robustness audit: `FR`, `DE-LU`, `ES` & `NL`

**P5 · *"Was 2025 a fluke?"* — 16 grid-years spanning Europe's 2022 gas/nuclear crisis, 2023 price correction, and 2024–2025 solar/negative-price surge (strictly `EUR`, ex-VAT; constant 2025 tariff & tax policy held fixed to isolate market, generation-mix & weather shifts) — every figure produced by [`multi_year_2022_2025.py`](multi_year_2022_2025.py).**

Four headline findings emerge across `96` certified HiGHS LP solves (`32` all-electric + `64` hybrid), `12` rolling `t−1 → t` ex-ante transitions, and `4` exact HiGHS MILPs (`1.0 MW_th` flat load, `95%` RTE, `0.1%/h` standing loss; **zero FX pooling, zero PJM data**):

1. **CRITICAL CORRECTION to single-year `2024→2025` causal optimism: a fixed `t−1` `top200_nl` MW threshold *fails* when net load drops year-over-year!** Confirming `CAUSAL_DISPATCH.md`, `2024→2025` hits **`100.0%` recall and `97.4%–98.1%` savings retention** on `4/4` grids. Across the prior *falling-load* transitions, however, **`0/4` grids hit `100%` recall in `2022→2023`**, collapsing savings retention to **`9.6%` (`DE-LU`, `€91,761 → €8,843`)**, **`18.2%` (`NL`, `€99,318 → €18,045`)**, **`42.8%` (`FR`)**, and **`70.8%` (`ES`)** — and in `2023→2024` to **`15.9%` (`DE-LU`)** and **`42.0%` (`FR`)**! *Why:* a `max()` cliff charge misses the year's peak whenever net load shifts downward. **Yet `CurtNL` CO₂ cuts stayed `99.7%–100.3%` of oracle (`≤ 0.02 pp` diff) across *all `12/12`* transitions** (spot arbitrage drives shifting). *Design implication:* replace a fixed `t−1` MW cliff with a **safety-margined quantile threshold (e.g. `−5%` to `−10%` MW / top-`300`) or a smooth volumetric scarcity adder (`€/MWh`)**.
2. **`2025`'s negative-price wave is a 4-year secular surge, not a fluke — flipping all-electric `CurtNL` cleanly negative from `2023` onward.** Hours `≤ €0/MWh` exploded across every grid (`2022 → 2025`): **`FR` `8 → 184 → 549 → 732` (`0.1% → 8.4%`)**, **`DE-LU` `75 → 325 → 519 → 654` (`0.9% → 7.5%`)**, **`ES` `3 → 109 → 784 → 797` (`0.0% → 9.1%`)**, **`NL` `110 → 373 → 542 → 650` (`1.3% → 7.4%`)**. In crisis-year `2022`, all-electric `0.8/8` (`Const 2.5`, `Basis A Fix50+t200`) barely moved `CurtNL` (`ES +1.97%`, `FR −0.26%`, `DE-LU −0.93%`, `NL −3.37%`); across **`2023–2025`, all `12/12` grid-years are `CurtNL`-negative** (`FR −11.9% → −30.1% → −48.1%`, `ES −2.8% → −8.8% → −13.0%`).
3. **Hybrid `HTHP 90 °C (0.8/8)` beats `100%` gas in *all `32/32`* grid-year-regime cases (`0.9–6.8 yr` payback) — and structural `COP_be` splits are rock-solid across all 4 years.** Under `Basis A Fix50+t200`, `HP90_0.8` cuts `AvgCI`, `Foss`, and `CurtNL` **simultaneously in every year `2022–2025`** in **`FR`** (`Foss −1.0%..−16.9%`, `CurtNL −81.0%..−94.1%`, `1.1–4.4 yr`) and **`ES`** (`Foss −22.1%..−23.9%`, `CurtNL −74.3%..−82.8%`, `1.0–6.2 yr`). Conversely, **`DE-LU`** (`Foss COP_be = 2.20–3.10`) and **`NL`** (`1.92–2.62`) keep uncurtailed `Foss` **positive in every year** (`DE-LU +18.3%..+30.0%`, `NL +4.8%..+19.1%`) even while cutting `AvgCI` and `CurtNL` deeply.
4. **E-boiler `2.0/8` economics swing far harder than `HTHP` across market regimes — stalling in post-crisis `DE-LU` and raising `NL` `AvgCI` in all 4 years.** With `DEA 310.1` (`€94,960/MW_th` + `P5 TES €50/kWh_th`, `25 yr`), Non-ETS `EB_2.0/8` thrived in `2024–2025` `FR` (`2.1–2.4 yr`, `−66%..−68%` `AvgCI`) and `ES` (`3.1–3.7 yr`, `−36%..−37%` `AvgCI`), but stalled in `2023–2025` **`DE-LU`** (`8.5–12.8 yr`; **`2023` `LCOH €73.9 > gas €73.4`**) and **raised `NL` `AvgCI` in all 4 years** (`+25.5% → +7.7% → +4.4% → +5.9%`; `2022 CurtNL +22.8%`).

All figures are **AI-checked modeled LP/MILP dispatches** on public historical 2022–2025 data and constant 2025 statutory tariffs (no metered site bills, vendor quotes, human expert review, or realized emissions; **zero PJM data**).

---

## 1. Data sources, commodity series & 4-year grid evolution (`16` grid-years)

**License & completeness guard:** `FR`, `DE-LU`, and `NL` `2022–2025` `/price` files all assert `"CC BY 4.0" in license_info` (Energy-Charts). Non-`CC-BY-4.0` `ES` Energy-Charts `/price` (`2022–2023`) was **rejected and deleted automatically**, using official zero-auth **`REE` `apidatos.ree.es`** instead (`2022–2025`). Every year asserts exact `8,760` hrs (`8,784` in leap-year `2024`), uniform `3,600 s` Open-Meteo ERA5 spacing (with `utc_offset_seconds` verified against July solar peak: Lyon `14:00Z`, Madrid `15:00Z`), and SHA-256 prefixes logged verbatim in `run_output.txt:13-28`.

- **Published 2022–2025 commodity series (zero FX pooling across grids; `ECB` `EUR/USD` converts `World Bank Pink Sheet` `TTF` only):**
  - `WB TTF Europe` (`USD/MMBtu ÷ ECB EUR/USD × 3.412142`): **`2022` `$40.34 / 1.0530 = €130.72`**, **`2023` `$13.11 / 1.0813 = €41.37`**, **`2024` `$10.96 / 1.0824 = €34.55`**, **`2025` `$11.96 / 1.1300 = €36.11/MWh_Hs`** (`0.56%` from `nl_it_dispatch.py` `€36.315`).
  - `MIBGAS PVB D+1` (`ES` official annual reports; Iberian LNG discount in `2022`): **`€98.10 / €39.12 / €34.61 / €36.00/MWh_Hs`** (`es_dispatch.py` uses `€38.26` for 2025).
  - `EU ETS` (`EUA` primary auction avg, `europa.eu`/`instrat.pl`): **`€80.18 / €83.60 / €64.76 / €73.43/tCO₂`**.
- **Constant 2025 statutory tariff & tax policy (`R_ref` on flat `0.40 MW_e / 3,504 MWh_e`, `EUR` ex-VAT):** `FR` `TURPE 7 LU` (`€58,121.80`, `ACCISE_EI €0.50`, `TICGN €16.43`, toll `€4.50`); `DE-LU` `Westnetz MS ≥2,500 h` (`€111,964.00`, `IND_LEVIES €13.03`, `EnergieStG €4.12`, `BEHG €9.98`, toll `€4.00`); `ES` `6.1TD` ex-`IEE` (`€44,916.03`, `€2.34` gas tax, toll `€6.00`); `NL` `Liander MS` (`€107,318.40`, `EB Schijf 5 zakelijk €3.21`, gas `EB S4 €20.83`, `NEa CO₂-heffing €21.14/t`, toll `€4.00`).

| Grid | Year | Hrs | Mean (`€`) | `≤ €0` (`%`) | `AvgCI` (`exOth`) | `dNL ≤0` | `dNL >120` | `T_m` (`°C`) | `COP_90` | `BE_Av` | `BE_Fo` | `BE_NL` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`FR`** | 2022\* | 8,760 | `275.9` | `8` (`0.1%`) | `46.7` (`46.7`) | `0.0` | `44.6` | `14.0` | `2.164` | `0.21` | `1.69–1.96` | `0.00–0.20` |
| **`FR`** | 2023 | 8,760 | `96.9` | `184` (`2.1%`) | `26.4` (`26.4`) | `−0.3` | `40.8` | `13.8` | `2.157` | `0.12` | `1.71–1.87` | `0.00–0.18` |
| **`FR`** | 2024 | 8,784 | `58.0` | `549` (`6.2%`) | `16.2` (`16.2`) | `0.4` | `42.0` | `13.0` | `2.132` | `0.07` | `1.80–2.16` | `0.00–0.19` |
| **`FR`** | 2025 | 8,760 | `61.1` | **`732` (`8.4%`)** | **`15.3`** (`15.3`) | `3.1` | `60.2` | `13.5` | `2.149` | `0.07` | `1.79–2.00` | `0.01–0.27` |
| **`DE-LU`** | 2022 | 8,760 | `235.4` | `75` (`0.9%`) | `144.6` (`141.9`) | `44.5` | `104.4` | `11.6` | `2.096` | `0.65` | `2.57–3.10` | `0.18–0.47` |
| **`DE-LU`** | 2023 | 8,760 | `95.2` | `325` (`3.7%`) | `124.6` (`122.1`) | `27.2` | `132.9` | `11.5` | `2.093` | `0.56` | `2.66–2.74` | `0.12–0.59` |
| **`DE-LU`** | 2024 | 8,784 | `78.5` | `519` (`5.9%`) | `111.1` (`109.0`) | `10.7` | `95.2` | `11.7` | `2.098` | `0.50` | `2.21–2.45` | `0.05–0.44` |
| **`DE-LU`** | 2025 | 8,760 | `89.3` | **`654` (`7.5%`)** | `120.3` (`117.8`) | `19.8` | `97.7` | `11.7` | `2.100` | `0.54` | `2.20–2.51` | `0.09–0.46` |
| **`ES`** | 2022† | 8,760 | `167.5` | `3` (`0.0%`) | `143.6` (`143.3`) | `0.0` | `112.3` | `16.7` | `2.239` | `0.64` | `1.69–1.73` | `0.30–0.56` |
| **`ES`** | 2023† | 8,760 | `87.1` | `109` (`1.2%`) | `98.7` (`98.6`) | `56.5` | `107.5` | `16.2` | `2.225` | `0.44` | `1.65–1.69` | `0.25–0.48` |
| **`ES`** | 2024 | 8,784 | `63.0` | `784` (`8.9%`) | `77.3` (`77.1`) | `50.0` | `136.9` | `15.6` | `2.208` | `0.35` | `1.64–1.69` | `0.22–0.61` |
| **`ES`** | 2025 | 8,760 | `65.3` | **`797` (`9.1%`)** | `81.9` (`81.8`) | `29.7` | `120.1` | `16.0` | `2.222` | `0.37` | `1.65–1.69` | `0.13–0.54` |
| **`NL`** | 2022 | 8,760 | `241.9` | `110` (`1.3%`) | `329.2` (`287.3`) | `144.6` | `418.5` | `11.6` | `2.094` | `1.47` | `2.42–2.62` | `0.37–1.87` |
| **`NL`** | 2023 | 8,760 | `95.8` | `373` (`4.3%`) | `259.1` (`216.1`) | `83.3` | `247.9` | `11.8` | `2.097` | `1.16` | `1.92–2.48` | `0.31–1.30` |
| **`NL`** | 2024 | 8,784 | `77.3` | `542` (`6.2%`) | `233.4` (`199.4`) | `20.5` | `198.4` | `11.8` | `2.096` | `1.04` | `2.01–2.33` | `0.09–1.37` |
| **`NL`** | 2025 | 8,760 | `86.8` | **`650` (`7.4%`)** | `245.7` (`215.5`) | `23.8` | `222.7` | `11.8` | `2.098` | `1.10` | `2.08–2.28` | `0.11–1.53` |

*\*`FR` 2022 reflects historic nuclear corrosion outages. †`ES` 2022–2023 `REE` pool prices reflect the **Iberian gas cap (`Mecanismo Ibérico`, `€40–65/MWh` CCGT cap, expired 31 Dec 2023)**; consumer `ajuste` surcharges are excluded from raw pool prices.*

---

## 2. All-electric `HTHP 0.8/8` (`Basis A Fix50+t200`, `ERA5 90 °C` & `Const 2.5`)

*(`FR` `2024–2025` `Foss` / `CurtP0` percentages are small-denominator artifacts on `AvgCI = 15.3–16.2 kg/MWh` [`+83.7%..+193.3%` / `−23.7%..−111.4%`]; interpret **`CurtNL`** and `AvgCI`.)*

| Grid | Year | `Const 2.5` Saved (`%`) | `Const 2.5` `CurtNL` | `Const 2.5` Paybk (yr) | `ERA5 90 °C` Saved (`%`) | `ERA5 90 °C` `CurtNL` | `ERA5 90 °C` Paybk (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`FR`** | 2022 | `€121,526` (`11.8%`) | `−0.26%` | `4.4–7.0` | `€125,627` (`10.6%`) | `−0.51%` | `3.8–5.2` |
| **`FR`** | 2023 | `€68,260` (`17.1%`) | `−11.88%` | `7.9–12.4` | `€72,204` (`15.2%`) | `−10.75%` | `6.7–9.1` |
| **`FR`** | 2024 | `€61,656` (`23.4%`) | `−30.09%` | `8.8–13.8` | `€67,187` (`21.1%`) | `−26.37%` | `7.2–9.8` |
| **`FR`** | 2025 | `€72,131` (`26.3%`) | **`−48.06%`** | `7.5–11.8` | `€76,380` (`23.0%`) | **`−42.87%`** | `6.3–8.6` |
| **`DE-LU`** | 2022 | `€162,778` (`16.6%`) | `−0.93%` | `3.3–5.2` | `€184,845` (`15.8%`) | `−0.95%` | `2.6–3.5` |
| **`DE-LU`** | 2023 | `€91,761` (`18.7%`) | `−8.79%` | `5.9–9.2` | `€97,895` (`16.5%`) | `−7.87%` | `4.9–6.7` |
| **`DE-LU`** | 2024 | `€98,441` (`22.7%`) | `−7.88%` | `5.5–8.6` | `€110,044` (`20.9%`) | `−6.55%` | `4.3–5.9` |
| **`DE-LU`** | 2025 | `€113,572` (`24.1%`) | `−5.28%` | `4.8–7.5` | `€125,172` (`21.9%`) | `−4.38%` | `3.8–5.2` |
| **`ES`** | 2022 | `€85,776` (`13.6%`) | `+1.97%` | `6.3–9.9` | `€99,967` (`13.8%`) | `+0.80%` | `4.8–6.7` |
| **`ES`** | 2023 | `€76,908` (`22.0%`) | `−2.80%` | `7.0–11.0` | `€91,307` (`22.8%`) | `−3.89%` | `5.3–7.3` |
| **`ES`** | 2024 | `€65,753` (`24.7%`) | `−8.84%` | `8.2–12.9` | `€74,471` (`24.2%`) | `−9.09%` | `6.5–9.0` |
| **`ES`** | 2025 | `€89,095` (`32.6%`) | **`−12.98%`** | `6.1–9.5` | `€97,468` (`30.7%`) | **`−12.19%`** | `4.9–6.8` |
| **`NL`** | 2022 | `€170,458` (`17.6%`) | `−3.37%` | `3.2–5.0` | `€183,594` (`15.9%`) | `−2.85%` | `2.6–3.6` |
| **`NL`** | 2023 | `€99,318` (`21.9%`) | `−3.25%` | `5.4–8.5` | `€107,319` (`19.5%`) | `−2.58%` | `4.5–6.1` |
| **`NL`** | 2024 | `€104,175` (`26.7%`) | `−10.09%` | `5.2–8.1` | `€113,730` (`24.1%`) | `−7.73%` | `4.2–5.8` |
| **`NL`** | 2025 | `€112,940` (`26.7%`) | `−5.84%` | `4.8–7.5` | `€125,234` (`24.5%`) | `−4.09%` | `3.9–5.3` |

---

## 3. Hybrids: `HP90_0.8` vs `E-boiler 2.0/8` (`Basis A Fix50+t200`, Non-ETS shown; EU ETS in `run_output.txt`)

| Grid | Yr | Gas (`€`) | `HP90` `LCOH` | `HP90` Saved | `HP90` `AvgCI / Foss / CurtNL` | `HP90` Paybk | `EB 2/8` `LCOH` | `EB 2/8` Saved | `EB 2/8` `AvgCI / CurtNL` | `EB` Paybk |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`FR`** | 2022 | `187.2` | `124.5` | `€641,351` | `−80.5 / −12.2 / −81.5%` | `1.1–2.0` | `177.3` | `€137,454` | `−26.1 / −27.9%` | `4.3 yr` |
| **`FR`** | 2023 | `76.9` | `52.5` | `€306,526` | `−87.9 / −16.9 / −88.0%` | `2.2–4.2` | `71.1` | `€101,296` | `−32.9 / −35.0%` | `5.8 yr` |
| **`FR`** | 2024 | `68.5` | `35.6` | `€381,281` | `−94.4 / −1.0 / −94.1%` | `1.8–3.4` | `46.3` | `€245,491` | `−68.4 / −70.2%` | `2.4 yr` |
| **`FR`** | 2025 | `70.4` | **`35.8`** | **`€395,433`** | **`−93.8 / −8.9 / −92.2%`** | **`1.7–3.3`** | **`44.7`** | **`€275,673`** | **`−66.1 / −67.4%`** | **`2.1 yr`** |
| **`DE-LU`** | 2022 | `183.7` | `115.0` | `€694,032` | `−61.9 / +29.7 / −72.0%` | `1.0–1.9` | `161.7` | `€243,168` | `−14.8 / −27.7%` | `2.4 yr` |
| **`DE-LU`** | 2023 | `73.4` | `60.5` | `€205,389` | `−66.6 / +26.7 / −75.8%` | `3.3–6.3` | **`73.9`** | `€45,988` | `−11.2 / −22.4%` | `12.8 yr` |
| **`DE-LU`** | 2024 | `65.0` | `51.7` | `€209,353` | `−72.2 / +18.3 / −80.0%` | `3.2–6.2` | `64.1` | `€58,420` | `−17.0 / −31.2%` | `10.1 yr` |
| **`DE-LU`** | 2025 | `66.9` | `55.6` | `€191,445` | `−67.0 / +19.8 / −74.3%` | `3.6–6.8` | `64.8` | `€69,696` | `−13.5 / −25.6%` | `8.5 yr` |
| **`ES`** | 2022 | `131.4` | `80.2` | `€540,508` | `−68.5 / −22.1 / −74.5%` | `1.3–2.4` | `124.1` | `€114,788` | `−13.1 / −18.2%` | `5.1 yr` |
| **`ES`** | 2023 | `58.6` | `45.1` | `€210,665` | `−72.9 / −22.9 / −74.3%` | `3.2–6.2` | `55.6` | `€77,227` | `−18.0 / −23.4%` | `7.6 yr` |
| **`ES`** | 2024 | `53.0` | `34.6` | `€253,762` | `−77.0 / −23.0 / −77.1%` | `2.7–5.1` | `40.4` | `€161,496` | `−35.6 / −40.1%` | `3.7 yr` |
| **`ES`** | 2025 | `54.7` | **`33.8`** | **`€275,584`** | **`−78.2 / −23.0 / −79.5%`** | **`2.5–4.7`** | **`38.6`** | **`€191,690`** | **`−36.8 / −45.2%`** | **`3.1 yr`** |
| **`NL`** | 2022 | `192.0` | `114.8` | `€769,053` | `−26.5 / +19.1 / −18.0%` | `0.9–1.7` | `168.3` | `€258,489` | **`+25.5 / +22.8%`** | `2.3 yr` |
| **`NL`** | 2023 | `81.7` | `56.0` | `€317,643` | `−42.9 / +9.1 / −47.0%` | `2.1–4.1` | `75.2` | `€107,360` | `+7.7 / −10.2%` | `5.5 yr` |
| **`NL`** | 2024 | `73.3` | `46.4` | `€328,779` | `−48.8 / +9.5 / −51.8%` | `2.1–3.9` | `62.7` | `€143,408` | `+4.4 / −19.6%` | `4.1 yr` |
| **`NL`** | 2025 | `75.2` | `50.4` | `€310,175` | `−45.7 / +5.0 / −42.0%` | `2.2–4.2` | `65.8` | `€132,964` | `+5.9 / −12.8%` | `4.4 yr` |

*(EU ETS `HP90` paybacks stay `0.9–5.8 yr` across all `16/16` grid-years; `EB 2/8` ETS ranges `2.2–9.6 yr`, peaking `2023 DE-LU`.)*

---

## 4. Rolling ex-ante `top200_nl` (`t−1 → t`, zero peeking; `0.8/8 Const 2.5`, `Basis A Fix50+t200`)

| Grid | Transition | `Thr_{t−1}` (MW) | Alerts | Prec | Recall | **Savings Ret.** | Oracle (`€`) | Causal (`€`) | `CNL_Orc` vs `CNL_Cau` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`FR`** | `2022→23` | `72,298` | `47` | `100.0%` | **`23.5%`** | **`42.8%`** | `68,260` | `29,203` | `−11.88% / −11.87%` |
| **`FR`** | `2023→24` | `66,474` | `181` | `100.0%` | `90.5%` | **`42.0%`** | `61,656` | `25,899` | `−30.09% / −30.09%` |
| **`FR`** | `2024→25` | `66,087` | `221` | `90.5%` | `100.0%` | `97.8%` | `72,131` | `70,533` | `−48.06% / −48.06%` |
| **`DE-LU`** | `2022→23` | `60,076` | `137` | `100.0%` | **`68.5%`** | **`9.6%`** | `91,761` | `8,843` | `−8.79% / −8.79%` |
| **`DE-LU`** | `2023→24` | `57,613` | `183` | `100.0%` | `91.5%` | **`15.9%`** | `98,441` | `15,646` | `−7.88% / −7.88%` |
| **`DE-LU`** | `2024→25` | `57,172` | `262` | `76.3%` | `100.0%` | `98.1%` | `113,572` | `111,361` | `−5.28% / −5.28%` |
| **`ES`** | `2022→23` | `27,360` | `163` | `100.0%` | `81.5%` | `70.8%` | `76,908` | `54,452` | `−2.80% / −2.80%` |
| **`ES`** | `2023→24` | `26,918` | `283` | `70.7%` | `100.0%` | `97.0%` | `65,753` | `63,773` | `−8.84% / −8.84%` |
| **`ES`** | `2024→25` | `27,914` | `273` | `73.3%` | `100.0%` | `97.4%` | `89,095` | `86,753` | `−12.98% / −12.99%` |
| **`NL`** | `2022→23` | `14,852` | `158` | `100.0%` | **`79.0%`** | **`18.2%`** | `99,318` | `18,045` | `−3.25% / −3.24%` |
| **`NL`** | `2023→24` | `14,524` | `253` | `79.1%` | `100.0%` | `99.7%` | `104,175` | `103,822` | `−10.09% / −10.10%` |
| **`NL`** | `2024→25` | `14,865` | `284` | `70.4%` | `100.0%` | `98.0%` | `112,940` | `110,722` | `−5.84% / −5.86%` |

---

## 5. Verification & limits

- **Self-checks (all asserted in code):** Exact `8,760`/`8,784` hourly completeness, `CC BY 4.0` assertion on all `EC` `/price` files, uniform `3,600 s` ERA5 step, weak-duality gap `< 1e-5`, zero simultaneous cycling (`max_sim = 0.0e+00`), heat/TES balance `< 1e-6`, **`max |re-bill − LP| = €0.000000/yr`** across all `32` all-electric + `64` hybrid = **`96` solves**.
- **Exact HiGHS MILP spot-checks (highest-`≤0` year per grid, wholesale `0.8/8`, `Const 2.5`):** `FR 2025` (`732` bin): `€149,078.28` vs `€149,078.23` (`+€0.04`); `DE-LU 2025` (`654` bin): `€228,729.56` vs `€228,726.17` (`+€3.39`); `ES 2025` (`797` bin): **`€0.00`**; `NL 2025` (`650` bin): `€220,163.94` vs `€220,157.04` (`+€6.90`), all `sim = 0.0e+00`.

```bash
python3 projects/industrial-heat/marginal/multi_year_2022_2025.py
```

**Limits:** (1) Constant `2025` statutory tariffs & excise taxes held fixed across `2022–2025` (historical `2022–2023` energy-crisis tax cuts, `BEHG` step-ups `€30→€55/t`, and `DE-LU` `R_ref €111,964` vs `TARIFF_REVENUE_NEUTRAL.md` `€40,000` differ). (2) `ES` `2022–2023` `REE` pool prices reflect the Iberian gas cap excluding `ajuste` surcharges. (3) Annual average `WB TTF` / `MIBGAS` / `EU ETS` (no monthly intra-year gas curve); `HP90` uses `η_L = 0.50` (not `0.42` high-lift derate in `EBOILER_STEAM.md`); `E-boiler` excludes substation reinforcement CAPEX above `0.8 MW_e` and uses `DEA 310.1` `2025 EUR`. (4) `ERA5` clamps 1 boundary NYE hour (`2021-12-31T23:00Z`) via `np.interp`. (5) `FR 2024–2025` `Foss`/`CurtP0` `%` reflect small-denominator `AvgCI 15–16 kg/MWh`; EU ETS cap vs non-ETS boiler & Scope 3 exclusions apply. (6) AI-check simulation only (no site bills, vendor quotes, human expert review, or realized emissions).

[Back to synthesis](SYNTHESIS.md) · [Industrial heat](../README.md)
