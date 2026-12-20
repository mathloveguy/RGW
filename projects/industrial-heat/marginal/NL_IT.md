# Netherlands (`NL`) & Italy (`IT-North`) 2024–2025 industrial heat-pump, thermal-storage & congestion-tariff audit

**P5 · European congestion & gas-dominated contrast pair (strictly in `EUR`, ex-VAT) — Netherlands (`NL`: `584` hrs `< €0/MWh`, `650 ≤ €0`, acute `netcongestie` & `ATR85` non-firm transport reform, `AvgCI = 245.7 kg/MWh`) vs Italy (`IT-North`: CCGT-dominated `45.9%` gas / `1.4%` coal, `0` hrs `< €0`, `10 == €0.00`, `AvgCI = 227.3 kg/MWh`, `ARERA MTA3` spark-spread deadlock) — every figure produced by [`nl_it_dispatch.py`](nl_it_dispatch.py).**

Four headline findings emerge from full-year 2025 (plus 2024 replication & Q4 `15-min` MTU check) certified HiGHS LP/MILP dispatches on a synthetic flat `1.0 MW_th` process load (`0.8 MW_e / 8–12 MWh_th`, `95%` RTE, `0.1%/h` standing loss):

1. **Dutch `ATR85` (`−65%` transport-capacity discount for `15%` non-firm congestion curtailment) is *infeasible* all-electric (`91-hr` max block) — but unlocks fast paybacks as a gas-backed hybrid.** Curtailing the top-`15%` (`1,314 hrs/yr`) Dutch residual-load hours produces `218` blocks up to **`91` consecutive hours**, making an all-electric `0.8/8–12` (or `1.6/8`) heat pump infeasible. Backing it with a gas boiler (`Rotterdam 90 °C`, mean `COP = 2.098`) sails through `ATR85`: under standalone `Energiebelasting Schijf 4` (`€38.68/MWh`), `atr85_s4` raises annual savings **`+37.5%`** vs firm `liander_ms_s4` (`€92,896 → €127,720/yr`, `10.6–24.5 → 7.7–17.9 yr`). Behind a `>10 GWh/yr` industrial host meter (`Schijf 5 zakelijk`, `€3.21/MWh`), **`atr85_s5` reaches `€253,070/yr` (`3.9–9.0 yr`, `9.5%` gas)** — and revenue-neutral **`top200_s5`** reaches **`€365,956/yr` (`2.7–6.2 yr`, `2.3%` gas)**.
2. **Italy's `ARERA/IRETI MTA3` volumetric burden (`€41.49` `ASOS` + `€5.02` `ARIM` + `TRAS` + `accisa`) creates a total spark-spread deadlock — saving `€0/yr` (`100%` gas) until reformed.** Against 2025 `ARERA PSV` gas (`€38.60/MWh_Hs` → `€55.27/MWh_th` Non-ETS, `€71.71/MWh_th` EU ETS), a Milan `90 °C` hybrid (`COP = 2.174`) under actual `mta3_std` saves **`€0/yr`** under *both* Non-ETS and EU ETS (`100%` stays on gas!). Moving to revenue-neutral **`top200_nl`** unlocks **`€54,516/yr` (`18.5–43.1 yr`)** Non-ETS (`top200_std` with exact monthly tiered `accisa`), **`€82,329/yr`** host `accisa` Non-ETS, and **`€201,877/yr` (`5.0–11.6 yr`, `8.3%` gas)** under EU ETS (`top200_hst`) — cutting **every CO₂ metric simultaneously** (`AvgCI −48.3%`, `Foss −16.1%`, `CurtP0 −16.2%`, `CurtNL −51.8%`).
3. **Hybrid `COP_be` separates cleanly: `IT` cuts *every* metric (`COP_be = 1.77`), while `NL` sits on a coal+gas knife-edge (`2.08–2.28` vs Rotterdam `90 °C` `2.098`).** In `NL`, `90 °C` air-source cuts `AvgCI` (`−34.5% to −45.7%`), `CurtP0` (`−6.9% to −10.3%`), and `CurtNL` (`−35.3% to −42.0%`), yet nudges *uncurtailed* `Foss` slightly positive (`+2.0% to +5.4%`). Dropping supply temperature to **`60 °C` (`COP = 2.942`)** or upgrading **waste heat (`3.50`)** under `atr85_s5` cuts every metric (`Foss −23.4% / −34.6%`, `CurtP0 −32.7% / −43.2%`, `3.4–8.6 yr`). *(EU ETS cap caveat: power generation sits under the capped ETS/MSR.)*
4. **All-electric arbitrage splits on negative prices (`NL` `7.42% ≤ €0` vs `IT-North` `0.11% == €0`), while Q4 `15-min` MTU lifts arbitrage `~10%` in both.** In `NL` (`dXB/dNL = +0.94` at `≤ €0`: `DE +0.35`, `BE +0.34`, `DK +0.12`, `GB +0.09`, `NO +0.05`), all-electric `0.8/8` cuts `CurtP0` (`−3.67% to −4.13%` const; `2024 −3.62%`) and `CurtNL` (`−3.06% to −4.06%`), with `top200_nl_s5` slashing Rotterdam `90 °C` payback `8.9–14.7 → 3.7–6.1 yr`. In `IT-North` (zero negative hours), all-electric raises `AvgCI/Foss/CurtP0` (`+1.2% to +2.7%`, RTE losses) with only small `CurtNL` cuts (`−0.4% to −1.4%`, flipping `+2.45%` at `−1 h` shift). Q4 2025 `15-min` vs hourly lifts savings **`+11.42%` (`NL`)** and **`+9.39%` (`IT-North`)**.

All figures are **AI-checked modeled LP/MILP dispatches** on public historical 2024–2025 data and published/indicative 2025 tariffs (no metered site bills, vendor quotes, human expert review, or realized emissions; **zero PJM data**).

---

## 1. Data sources, license discipline & empirical MEFs

**Strict Energy-Charts license guard:** Only `CC BY 4.0` `/price` bidding zones (`NL` and `IT-North`) are fetched and asserted in code (`"CC BY 4.0" in license_info`). Non-`CC-BY-4.0` Italian `/price` endpoints (`IT-South`, `IT-Sicily`, `IT-Calabria`, `IT-Sardinia`, `IT-Centre-North`, marked private/internal-use only) are **NOT** used. For context only, published 2025 **GME** summaries report the national `PUN Index GME` averaging `~€115.94/MWh` (vs our `IT-North` `€115.86/MWh`), with southern/island zones historically dipping more often to `€0` midday (no synthetic hourly profiles created).

| Dataset (`/tmp/rgw_heat/nl_it/`) | Coverage & source | SHA-256 (12) | Verification |
|---|---|---|---|
| `NL` prices & generation (`ec_nl_price_2025/2024`, `ec_nl_power_2025`, `ec_nl_cbpf_2025`) | Energy-Charts (`CC BY 4.0`), `Europe/Amsterdam` | `7a344f48a7ef`, `4e2189e7919f`, `f7ffae864857`, `75d9a3eaed9c` | `8,760/8,760` hrs (`8,836` Q4 `15-min`), `8,784` (2024); `0` NaNs; mean `€86.81` (`−350..523.47`), `<0`: `584` (`6.67%`), `≤0`: `650` (`7.42%`; 2024: `458 / 542`); `119.33 TWh` gen (`Gas 35.74`, `HC 12.36`, `Wind 32.32`, `PV 19.31`, `Others 11.99`, `Nuc 3.80`), `XB = −13.46 TWh` net export; `CBPF r = 0.99298` (`sign = +1`) |
| `IT-North` price & national `IT` gen (`ec_itn_price_2025/2024`, `ec_it_power_2025`, `ec_it_cbpf_2025`) | Energy-Charts (`CC BY 4.0`), `Europe/Rome` | `511a11a1b6a6`, `da7ad93f81e9`, `b49fd0e07414`, `0352d97dec0c` | `8,760/8,760` hrs (`8,836` Q4 `15-min`), `8,784` (2024); mean `€115.86` (`0.00..289.00`), `<0`: `0`, `≤0`: `10` (`0.11%`; 2024: `0`); `221.72 TWh` national gen (`Gas 101.77`, `PV 33.95`, `Hydro 32.52`, `Wind 21.19`, `HC 3.18`, `Others 15.07`), `XB = +48.96 TWh` net import; `CBPF r = 0.98190` |
| 2025 ERA5 2 m air temps (UTC) | Open-Meteo Archive (`Rotterdam`, `Eindhoven`; `Milan`, `Bari`, `Palermo`) | `997ea8a9148d`, `ff58fe563bdc`, `415265f600f1`, `6a6627b7bbea`, `5aa3155c0e9c` | Lorenz-Carnot (`η_L = 0.50`, `5 K` pinches): Rotterdam `11.8 °C` (`90 °C 2.098`, `75 °C 2.431`, `60 °C 2.942`), Eindhoven `11.9 °C` (`2.106`); Milan `14.5 °C` (`2.174`, `75 °C 2.541`, `60 °C 3.121`), Bari `18.2 °C` (`2.270`), Palermo `19.4 °C` (`2.299`) |

**Published 2025 tariff & gas schedules (EUR, ex-VAT; `η_HHV = 0.81 [= 0.90 LHV]`, `224.0 kg CO₂/MWh_th`):**
- **`NL` (`Liander MS >136–2,000 kW` + `Belastingdienst`):** `kW_contract €2.2900/kW-mo` (`€27,480/MW-yr`), `kW_max, maand €3.5700/kW-mo` (`€3,570/MW-mo`, 12 monthly peaks), variable `€22.60/MWh` (`vastrecht €36.75/mo` cancels); `Energiebelasting` `Schijf 4` (`50k–10M kWh/yr`) **`€38.68/MWh`** vs `Schijf 5 zakelijk` (`>10 GWh/yr` business industrial host) **`€3.21/MWh`** (`niet-zakelijk = €3.88/MWh`; `ODE` merged into `EB` since 2023). `ATR85`/`TDTR` (ACM's **TenneT HS `≥110 kV`** contract applied analogously onto DSO `Liander MS`): `0.35×` transport capacity (`−65%`) with top-`15%` (`1,314 hrs/yr`) zero-import curtailment. Gas (`35.17 MJ/m³`): `TTF` 2025 monthly avg `€36.315/MWh_Hs` + indicative `€4.00` grid/supply + `EB Schijf 4` `€20.83` (`€0.20347/m³`, `1M–10M m³/yr` marginal bracket; standalone `1 MW_th` boiler uses `~1.11M m³/yr`) = **`€75.48/MWh_th` (`€661,241/yr`)**; `Schijf 3` (`€0.31573/m³`, `170k–1M m³/yr` sensitivity) = `€89.67/MWh_th`; `EU ETS €73.43/t` + NEa `CO2-heffing` net `€21.14/t` (`87.90 − 66.76`) = **`€70.96/MWh_th` (`€621,568/yr`)**.
- **`IT` (`ARERA/IRETI MTA3 >500 kW`, non-energivori + `ADM accise`):** `quota potenza` **`€44,507.90/MW-yr`** (`TRAS 30.4655 + ASOS 12.4824 + ARIM 1.5600 €/kW-yr`); `quota energia`: `ASOS €41.494` + `ARIM €5.020` + indicative `TRAS+DIS+UC3/UC6 €10.00` + `accisa` (`€12.50/MWh ≤200 MWh/mo`, `€7.50` `200–1,200 MWh/mo`, **`€0.00/MWh`** marginal host `>1.2 GWh/mo` under ADM TUA flat `€4,820/mo` cap) = **`€64.014/MWh`** marginal std (`€56.514` host). Gas (`38.52 MJ/Smc`): `ARERA PSV` 2025 12-mo avg `€38.5975/MWh_Hs` + indicative `€5.00` + `accisa €1.17` (`€0.012498/Smc`) = **`€55.27/MWh_th` (`€484,131/yr`)** Non-ETS; **`€71.71/MWh_th` (`€628,218/yr`)** EU ETS.

**2025 empirical OLS-with-intercept MEFs (`kg CO₂/MWh_el`, `8,760/8,760` valid hrs; `EF`: HC `900`, Gas `385`, CDG `800`, Oil `700`, Waste/Others `300`):**
- **`NL` (`AvgCI = 245.7`, `215.5` excl. Others):** `≤ €0` (`n=650`): `dCO₂/dF 469.6`, `dCO₂/dNL 23.8`, `dXB +0.94` (`BE +0.34, DE +0.35, DK +0.12, GB +0.09, NO +0.05`); `(0,50]` (`865`): `510.9 / 114.9 / +0.76`; `(50,100]` (`4,067`): `489.0 / 352.4 / +0.23` (`dGas 0.56, dHC 0.13`); `(100,150]` (`2,646`): `465.9 / 284.5 / +0.31`; `>150` (`531`): `481.3 / 155.6 / +0.61`.
- **`IT` national PP (`AvgCI = 227.3`, `206.9` excl. Others):** `≤ €0` (`10`): `227.3` fallback; `(0,60]` (`341`): `390.2 / 65.3` (`dGas 0.16, dXB +0.19`); `(60,120]` (`4,866`): `396.9 / 220.5` (`dGas 0.55, dHC 0.00`); `(120,180]` (`3,409`): `393.6 / 220.3` (`dGas 0.55`); `>180` (`133`): `384.5 / 224.8` (`dGas 0.59, dXB −0.15`).

---

## 2. All-electric tariff audit (`1.0 MW_th`, `0.8 MW_e / 8 MWh_th`, `95%` RTE, `0.1%/h` loss)

*Note: `1.6 MW_e / 8 MWh_th` (`Const 2.5`) yields identical dispatch (`pk = 0.80 MW_e`, capped by `charge = 1.0 MW_th`) at `~2×` payback (`NL top200_nl_s5 10.2–26.4 yr`, `IT top200_nl_host 6.8–17.6 yr`).*

| Market & Block / Tariff | Bill (`€`) | Saved (`€ / %`) | `Pk` | `AvgCI` | `Foss` | `CurtP0` | `CurtNL` | Payback (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`NL`** `Const 2.5` `spot_only` | `220,164` | `84,024` (`27.6%`) | `0.80` | `+2.44%` | `+3.47%` | `−3.67%` | `−3.87%` | `8.9–18.1` |
| **`NL`** `Const 2.5` `liander_ms_s4` (actual) | `496,087` | `50,954` (`9.3%`) | `0.80` | `+2.25%` | `+3.26%` | `−3.82%` | `−4.04%` | `14.7–29.8` |
| **`NL`** `Const 2.5` `liander_ms_s5` (host) | `368,942` | `53,812` (`12.7%`) | `0.80` | `+2.35%` | `+3.36%` | `−3.74%` | `−3.91%` | `13.9–28.2` |
| **`NL`** `Const 2.5` `ms_s5_neg_exempt` | `356,415` | `60,463` (`14.5%`) | `0.80` | `+2.15%` | `+3.04%` | **`−4.13%`** | `−3.06%` | `12.4–25.1` |
| **`NL`** `Const 2.5` **`top200_nl_s5`** (rn) | **`280,152`** | **`142,602` (`33.7%`)** | `0.80` | `+2.43%` | `+3.46%` | `−3.67%` | `−3.95%` | **`5.3–10.7`** |
| **`NL`** `Const 2.5` `static_spot+ms_s4` | `547,041` | `0` (`0.0%`) | `0.40` | `0.00%` | `0.00%` | `0.00%` | `0.00%` | `n/a` |
| **`NL`** `Rotterdam 90 °C` `liander_ms_s4` | `600,608` | `64,651` (`9.7%`) | `0.80` | `+1.42%` | `+2.32%` | `−3.05%` | `−2.42%` | `8.9–14.7` |
| **`NL`** `Rotterdam 90 °C` **`top200_nl_s5`** | **`360,198`** | **`156,114` (`30.2%`)** | `0.80` | `+1.58%` | `+2.50%` | `−2.87%` | `−2.21%` | **`3.7–6.1`** |
| **`NL`** `Rotterdam 75 °C` `top200_nl_s5` | `298,990` | `149,470` (`33.3%`) | `0.80` | `+1.62%` | `+2.58%` | `−3.85%` | `−3.79%` | `4.4–8.1` |
| **`IT-N`** `Const 2.5` `mgp_only` | `362,494` | `43,491` (`10.7%`) | `0.80` | `+2.36%` | `+2.48%` | `+2.42%` | `−0.41%` | `17.2–34.9` |
| **`IT-N`** `Const 2.5` `mta3_std` (actual) | `639,425` | `20,669` (`3.1%`) | `0.77` | `+2.09%` | `+2.21%` | `+2.15%` | `−0.51%` | `36.3–73.5` |
| **`IT-N`** `Const 2.5` **`top200_nl_host`** | **`407,743`** | **`214,071` (`34.4%`)** | `0.80` | `+2.36%` | `+2.48%` | `+2.42%` | `−0.41%` | **`3.5–7.1`** |
| **`IT-N`** `Milan 90 °C` `mta3_std` | `742,532` | `30,635` (`4.0%`) | `0.80` | `+1.20%` | `+1.30%` | `+1.25%` | `−1.06%` | `19.0–32.0` |
| **`IT-N`** `Milan 90 °C` **`top200_nl_std`** | **`531,370`** | **`241,797` (`31.3%`)** | `0.80` | `+1.50%` | `+1.62%` | `+1.57%` | `−0.74%` | **`2.4–4.1`** |
| **`IT-N`** `Milan 90 °C` `static_pun+mta3` | `766,320` | `2,926` (`0.4%`) | `0.53` | `−0.19%` | `−0.21%` | `−0.22%` | `−0.59%` | `198.6–334.9` |
| **`IT-N`** `Bari / Palermo 90 °C` `top200_host` | `459k / 453k` | `238k / 233k` | `0.80` | `+1.3/+1.6%` | `+1.4/+1.7%` | `+1.4/+1.7%` | `−1.1/−0.8%` | `2.6–5.0` |

*All-electric `ATR85` (`1,314 hrs`, `218` blocks, max `91` consecutive hrs) is **infeasible** across every `NL` block (`0.8/8`, `0.8/12`, `1.6/8`, Rotterdam, Eindhoven). `NL` `12 MWh` raises `top200_nl_s5` saving to `€177,460` (`5.4–9.7 yr`); `IT-N` `12 MWh` raises `top200_nl_host` to `€260,614` (`3.6–6.6 yr`). Eindhoven `90 °C` matches Rotterdam within `±0.44 pp` on CO₂ metrics (`liander_ms_s4` `CurtNL`: `−2.42%` vs `−2.86%`) and `±0.50 pp` on savings `%` (`top200_nl_s5`: `30.2%` vs `29.7%`).*

---

## 3. Hybrid gas-boiler displacement & `COP_be` (`0.8 MW / 8 MWh`, `1,962.2 t CO₂/yr` baseline)

*`NL` `COP_be`: `AvgCI = 1.10`, `Foss = 2.08–2.28`, `NL = 0.11–1.57`. `IT` `COP_be`: `AvgCI = 1.01`, `Foss = 1.01–1.77`, `NL = 0.00–1.00`.*

| Market & Case (`COP`, Tariff) | Saved (`€/yr`) | Gas % | `AvgCI` | `Foss` | `CurtP0` | `CurtNL` | Payback (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`NL`** Rotterdam `90 °C` (`2.098`), `ms_s4` (Non-ETS `S4`) | `€92,896` | `28.8%` | `−34.5%` | `+2.0%` | `−10.3%` | `−35.3%` | `10.6–24.5` |
| **`NL`** Rotterdam `90 °C`, **`atr85_s4`** (Non-ETS `S4`) | `€127,720` | `26.8%` | `−35.3%` | `+2.4%` | `−9.9%` | `−36.0%` | `7.7–17.9` |
| **`NL`** Rotterdam `90 °C`, **`atr85_s5`** (Non-ETS `S4`) | **`€253,070`** | `9.5%` | **`−42.7%`** | `+4.5%` | `−7.8%` | **`−39.9%`** | **`3.9–9.0`** |
| **`NL`** Rotterdam `90 °C`, **`top200_s5`** (Non-ETS `S4`) | **`€365,956`** | `2.3%` | **`−45.7%`** | `+5.4%` | `−6.9%` | **`−42.0%`** | **`2.7–6.2`** |
| **`NL`** Rotterdam `90 °C`, `atr85_s4` (Non-ETS `S3`) | `€230,645` | `11.6%` | `−41.9%` | `+4.2%` | `−8.1%` | `−39.4%` | `4.3–9.9` |
| **`NL`** Rotterdam `90 °C`, `atr85_s5` (ETS+CO₂-hef) | `€217,556` | `11.4%` | `−41.9%` | `+4.3%` | `−8.0%` | `−39.3%` | `4.5–10.5` |
| **`NL`** Rotterdam `90 °C`, `top200_s5` (ETS+CO₂-hef) | `€327,437` | `3.7%` | `−45.1%` | `+5.2%` | `−7.1%` | `−41.6%` | `3.0–7.0` |
| **`NL`** Rotterdam `60 °C` (`2.942`), `atr85_s5` | `€361,228` | `4.9%` | **`−59.0%`** | **`−23.4%`** | **`−32.7%`** | **`−57.2%`** | `3.4–8.4` |
| **`NL`** Waste-Heat `3.50`, `atr85_s5` | **`€410,611`** | `4.6%` | **`−64.8%`** | **`−34.6%`** | **`−43.2%`** | **`−63.9%`** | `3.4–8.6` |
| **`IT-N`** Milan `90 °C` (`2.174`), `mta3_std` (Non-ETS & ETS) | **`€0`** | **`100.0%`** | `0.0%` | `0.0%` | `0.0%` | `0.0%` | `n/a` |
| **`IT-N`** Milan `90 °C`, `top200_std` (Non-ETS, exact `accisa`) | `€54,516` | `39.0%` | `−33.5%` | `−13.2%` | `−13.3%` | `−36.6%` | `18.5–43.1` |
| **`IT-N`** Milan `90 °C`, `top200_hst` (Non-ETS) | `€82,329` | `29.3%` | `−38.3%` | `−14.3%` | `−14.3%` | `−41.5%` | `12.3–28.5` |
| **`IT-N`** Milan `90 °C`, **`top200_hst`** (EU ETS) | **`€201,877`** | **`8.3%`** | **`−48.3%`** | **`−16.1%`** | **`−16.2%`** | **`−51.8%`** | **`5.0–11.6`** |
| **`IT-N`** Milan `75 °C` (`2.541`), `top200_hst` (Non-ETS) | `€128,727` | `15.4%` | `−50.7%` | `−25.5%` | `−25.6%` | `−53.6%` | `8.6–20.8` |
| **`IT-N`** Bari / Palermo `90 °C` ETS, `top200_hst`\*\* | `€222k / €228k` | `4.1% / 2.9%` | `−52.3/−53.4%` | `−20.1/−21.1%` | `−20.2/−21.2%` | `−55.8/−56.9%` | `4.6–11.0` |

*\*\*Bari/Palermo use `IT-North` `CC BY 4.0` prices as a weather-sensitivity check (no restricted southern `/price` data used).*

---

## 4. Verification, Q4 15-min MTU, 2024 check & limits

- **Self-checks (all asserted in code):** Exact heat/storage balance (`< 1e-6`), weak-duality gap (`< 1e-5`), zero simultaneous cycling (`max(min(c, d)) = 0.0e+00`), **`max |re-bill − LP| = €0.0000/yr`** across every block (fixed `€12k/yr` `accisa` tier-1 cancels in savings; exact monthly tiered `accisa` evaluated on `IT` hybrid `mta3_std`/`top200_std`).
- **Exact HiGHS MILP cross-check (wholesale `0.8/8`):**
  - `NL`: unguarded LP `€220,156.94` (`sim = 0.95`) → guard LP `€220,163.94` (`0.0e+00`) → MILP (`650` bin) **`€220,157.04`** (`0.0e+00`, `neg_dis = 8.7 MWh_th`, diff `+€6.90/yr`).
  - `IT-North`: unguarded LP `€362,494.44` (`sim = 0.00`) = guard LP = MILP (`10` bin, `neg_dis = 0.0`, diff **`€0.00/yr`**).
- **Q4 2025 `15-min` vs hourly (`8,836` slots):** `NL` `€14,681` vs `€13,176` (**`+11.42%`**); `IT-North` `€10,366` vs `€9,477` (**`+9.39%`**).
- **2024 replication (`8,784` hrs):** `NL` (`< €0: 458`, `≤ €0: 542`, mean `€77.29`): `€75,464` (`CurtP0_proxy −3.62%`); `IT-North` (`0`, mean `€107.41`): `€40,446` (`+2.31%`).
- **`±1 h` MEF robustness (wholesale `0.8/8`, Const `2.5`):** `NL` `CurtP0 −3.76% / −3.67% / −4.14%`, `CurtNL −0.89% / −3.87% / −6.30%` (zero reversals); `IT-North` `CurtP0 +2.55% / +2.42% / +2.40%`, `CurtNL +2.45% / −0.41% / −3.00%`.

```bash
python3 projects/industrial-heat/marginal/nl_it_dispatch.py --data /tmp/rgw_heat/nl_it
```

**Limits:** (1) Synthetic flat `1.0 MW_th` load, `charge = discharge = 1.0 MW_th` (caps `1.6 MW_e` Const-`2.5` draw at `0.80 MW_e`), unity PF, parametric Lorenz-Carnot COP (no VFD part-load). (2) `IT` `public_power` is *national* (`+48.96 TWh` net import; `Geothermal`/`PS`/`Battery` carry reporting NaNs zeroed in `tot_gen`) paired with `CC BY 4.0` `IT-North` prices (restricted `IT-South`/`IT-Sicily` `/price` endpoints excluded). (3) `NL` has no metered curtailment series here (`CurtP0` uses `≤ €0` gate; `CBPF` shows `94%` cross-border export response at `≤ €0`); `IT` `TRAS+DIS` energy fee (`€10/MWh`) and gas tolls (`€4` `NL`, `€5` `IT /MWh_Hs`) are indicative. (4) ACM's `ATR85` (`−65%`, `15%` non-firm) is a **TenneT HS (`≥110 kV`)** contract applied analogously onto DSO `Liander MS` (regional DSO `blokstroom`/time-block contracts differ), and its top-`15%` residual-load window approximates day-ahead congestion notices. (5) EU ETS cap vs non-ETS boiler & Scope 3 exclusions apply; AI-check simulation only (no site bills/vendor quotes/human review/realized emissions).

[Back to synthesis](SYNTHESIS.md) · [Industrial heat](../README.md)
