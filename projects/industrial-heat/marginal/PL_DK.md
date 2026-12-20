# Denmark (`DK1`) & Poland (`PL`) 2024–2025 industrial heat-pump, thermal-storage & tariff audit

**P5 · European contrast pair extending the six-grid synthesis — `DK1` (extreme wind/solar + Nordic/German interconnector corridor, `441` hrs `< €0/MWh`, `521 ≤ €0`) vs `PL` (lignite/hard-coal grid, `52.1%` coal, `1.38 TWh` official PSE non-market curtailment `poze-redoze`, `AvgCI = 581.9 kg CO₂/MWh`) — every figure produced by [`pl_dk_dispatch.py`](pl_dk_dispatch.py) in native currency (`DKK` ex-VAT for `DK1`, `PLN` net/ex-VAT for `PL`; zero cross-currency pooling).**

Four headline findings emerge from full-year 2025 (plus 2024 replication) certified HiGHS LP/MILP dispatches on a synthetic flat `1.0 MW_th` process load (`0.8 MW_e / 8–12 MWh_th`, `95%` RTE, `0.1%/h` standing loss):

1. **Poland (`PL`) directly replicates Australia `VIC1`'s hybrid heat-pump CO₂ trap — saving money fast while *raising* emissions across four of five metrics.** Under `EU ETS` (`€73.43/t` primary auction average; gas boiler `PLN 342.29/MWh_th`, `1,962.2 t CO₂/yr` at `η_HHV = 0.81 [= 0.90 LHV]`, `224.0 kg/MWh_th`), a Katowice `90 °C` air-source hybrid HP+TES (`mean COP = 2.067`) on revenue-neutral `top200_nl` saves **`PLN 1,293,328/yr` (`3.2–7.4 yr` payback, `3.2%` gas share)** yet **raises CO₂ by `+27.3%` (`AvgCI`), `+84.6%` (`Foss`), `+73.1%` (`Curt10`, `RCE ≤ 0`-gated PSE curtailment), and `+22.4%` (`CurtAll10`, even *ungated* across all `1.38 TWh` of `poze-redoze`)**! Only cross-border-adjusted `CurtNL` (`−7.1%`) turns negative because `29–45%` of hourly Polish residual-load swings are absorbed by imports (implicitly treated as zero-carbon). Under non-ETS industrial gas (`PLN 272.56/MWh_th`), **only upgrading industrial waste heat to `COP = 4.00` (above PL's flat `3.66–3.84` coal-margin `COP_be`) cuts every metric simultaneously (`AvgCI −33.4%`, `Foss −2.8%`, `Curt10 −10.0%`, `CurtAll10 −38.6%`, `CurtNL −52.8%`, `4.2–10.9 yr`).** *(EU ETS cap caveat: EU power-sector emissions sit under the capped ETS/MSR, unlike non-ETS `<20 MW_th` boilers.)*
2. **Denmark (`DK1`) is *not* a simple islanded analog of `SA1` — it is a continental transit corridor where `94.4%` of `≤ €0` hours import `+1,588 MW` from Germany.** During `DK1`'s `521` `≤ €0` hours in 2025, `DK1` imports from Germany (`492/521` hours, mean `+1,588 MW`, median `+1,878 MW`) while passing power north to Norway (`−556 MW`) and GB (`−431 MW`); only `78/521` (`15.0%`) show net overall export (`TotEx < 0`). Consequently, Energinet's consumption-based `CO2Emis` averages **`129.0 g/kWh` during `≤ €0` hours** (above the `84.6 g/kWh` annual mean!), flipping `ConsHr` slightly positive (`+3.14%` const / `+0.79%` Aarhus `90 °C` `n1_b_hoj`) and breaking any naïve `max(0, −TotEx)` export-headroom proxy (`Curt1000 = +2.64%`). Using territorial `DeclarationProduction` instead, `DK1` wholesale-exposed storage cuts `CurtP0` (`−2.66%` const / `−1.79%` Aarhus `90 °C`) and `CurtNL` (`−34.57%` / `−29.35%`).
3. **Spot-price pass-through matters far more than static peak surcharges — and `DK1`'s `17–21` winter peak (`780.06 DKK/MWh`) amplifies savings when paired with spot prices.** Under official 2025 `N1 A/S DatahubPricelist` schedules, Aarhus `90 °C` (`0.8/8`) saves `DKK 642,275/yr` (`6.4–10.4 yr`) on `n1_b_hoj`, `DKK 869,787/yr` (`4.8–7.7 yr`) on `n1_c` (higher total bill `DKK 3.32M` vs `2.95M`), and `DKK 758,924/yr` (`5.5–8.8 yr`) on revenue-neutral `top200_nl` while preserving `CurtNL = −28.3% to −29.4%`. By contrast, blinding the plant to spot prices (`static_spot+n1_c`) destroys `69%` of Aarhus savings (`DKK 270k`, `15.3–24.7 yr`) and flips Const-`2.5` `CurtP0` from `−2.66%` to **`+2.11%`**. Likewise in Poland, `static_rce+b23_k4` destroys `85%` of Const-`2.5` savings (`PLN 53k`, `59.5–120.5 yr`) and flips `Curt10` (`−0.86% → +2.46%`), `CurtAll10` (`−14.64% → +5.74%`), and `CurtNL` (`−2.61% → +3.99%`).
4. **Poland's official `poze-redoze` curtailment shows a major market-price disconnect — and flexible TES automatically earns the `K1` capacity-fee band (`−83%`).** Of `1,377.5 GWh` curtailed in 2025 (`982.4 GWh` PV + `395.1 GWh` wind; max `4,159.5 MW`), **`62.8%` occurred at `RCE > 0 PLN/MWh` and `36.8%` at `RCE > 100 PLN/MWh`**. That explains why `RCE ≤ 0`-gated `Curt10 / Curt1000` shows tiny cuts (`−0.86% / −0.42%` const), whereas ungated `CurtAll10 / CurtAll100 / CurtAll1000` reaches **`−14.64% / −13.07% / −7.96%`**. Meanwhile, every flexible `PL` dispatch lowers workday `07:00–21:59` load relative to night (`art. 70a Δ = −27.8%` to `−67.4%`), self-consistently earning **`K1` (`24.00 PLN/MWh`, `−83%` off the `141.20 PLN/MWh` `K4` base)**.

All figures are **AI-checked modeled LP/MILP dispatches** on public historical 2024–2025 data and published/indicative 2025 schedules (no metered site bills, vendor quotes, human expert review, or realized emissions reductions; **zero PJM restricted data used**).

---

## 1. Data sources, clock/15-min MTU alignment & empirical MEFs

Native currencies are never summed or pooled. ECB 2025 average FX rates (`EUR/DKK = 7.4634`, `EUR/PLN = 4.2397`) are used solely to express the shared `€350 / €550 / €1,120 / kW_th` HP + `€50/kWh_th` TES CAPEX tiers (`7%` WACC, `15 yr`, `CRF = 0.109795`) and `EU ETS` (`€73.43/t CO₂` primary auction average) in native currencies.

| Dataset (cached in `/tmp/rgw_heat/pl_dk/`) | Source & coverage | SHA-256 (12) | Verification |
|---|---|---|---|
| `DK1` Day-Ahead prices (`dk1_elspot_2024_2025q3.json`, `dk1_dayahead_2025q4.json`) | Energinet Energi Data Service (`Elspotprices` pre-Oct 1; `DayAheadPrices` 15-min post-Oct 1 EU MTU transition) | `70803c86724a`, `39bc792085b2` | `8,760/8,760` CET hrs (`8,836` Q4 15-min slots); `441` hrs `< €0` (`116` in June 2025 — exact KYOS match; `375` in 2024); `521 ≤ €0`. Cross-check vs `ec_dk1_price_2025.json` (`2c720bca3a6d`): **`max_diff = 0.000024 EUR/MWh`** |
| `DK1` `CO2Emis` (`2024–2025`), `Prodex5m` & `DeclarationProduction` (`2025`) | Energinet EDS (5-min `CO2Emis`, 5-min generation+6 interconnectors, hourly `125%`-CHP-allocated `Grid` fuel mix) | `bd9ca45578ae`, `aa7ee398abb9`, `7513e603fea3`, `5baed0a3b681` | `8,714/8,760` valid joined hours (`46` excluded from OLS: `44` `CO2Emis`/`Prodex5m` feed-outage hours linearly interpolated for load/CO₂ scoring + `1` missing `DeclProd` hour `2024-12-31T23:00Z` + `1` `Prodex5m` DST spring-forward glitch hour `2025-03-30T01:00Z` at `−4,166 MW`). `DeclProd` `4.71 TWh` dispatchable (`Wood 2.04`, `Waste 0.70`, `FossilGas 0.69`, `Coal 0.67`, `BioGas 0.37`, `Straw 0.21`, `Oil 0.03 TWh`) vs `Prodex` `4.75 TWh` (`0.8%`) |
| `DK1` `N1 A/S` 2025 `DatahubPricelist` (`D03`) | Energinet EDS (`GLN 5790001089030`, ex-VAT `DKK/kWh` → `DKK/MWh`, incl. Dec 2025 cut & holidays) | `f2beda3f634d` | `725` rows; `B1D` (`22.01–167.39 DKK/MWh`), `B2D` (`44.55–333.68`), `CD` (`68.05–780.06` winter `17–21` peak), `B1 EFF` (`0.112189×334 + 0.09494×31 = 40,414.27 DKK/MW-yr`); Wed Dec 31 cloned from identical Tue Dec 30 |
| `PL` PSE `rce-pln`, `his-wlk-cal`, `poze-redoze` (`2025`) | [PSE Open API](https://api.raporty.pse.pl) (`15-min`, UTC interval-end → start) | `1a172d1c8bc7`, `ff2ed6e6ab8d`, `a813f832904d` | Exact `35,040/35,040` 15-min (`8,760/8,760` CET hrs); `mean = 441.87 PLN/MWh` (`r = 0.98553` vs `EC×4.2397`); `<0`: `352` hrs (`4.02%`), `≤0`: `356` (`4.06%`); `poze-redoze`: **`1,377.5 GWh`** (`982.4` PV + `395.1` wind, `2,535` hrs, max `4,159.5 MW`) |
| `PL` Energy-Charts `public_power` & `price` (`2024–2025`) | Fraunhofer ISE Energy-Charts (`CC BY 4.0`) | `82a6f2e9d637`, `10233ce8192a`, `c15d5aa36fac`, `1b9f17cd0394` | `35,040` 15-min (`0` NaNs) in 2025; `8,784` hrs in 2024. Shares (`159.01 TWh` gen): Lignite `19.3%`, Hard coal `32.8%`, Gas `13.2%`, Wind `13.8%`, Solar `12.1%`. Direct EFs (`kg/MWh_el`): Lig `1,100`, HC `900`, Gas `385`, CDG `800`, Oil `700`, Others `300` → **`AvgCI = 581.9`** (`572.1` excl. Others; cf. KOBiZE 2024 end-user `553`) |
| 2025 ERA5 2 m air temperatures (UTC) | Open-Meteo Archive API (`Aarhus`, `Esbjerg`; `Katowice`, `Łódź`, `Warsaw`) | `53f4497a928f`, `a60ee3c71971`, `ce05a93b5c92`, `30cf7fc16574`, `a349abf174c8` | Lorenz-Carnot (`η_L = 0.50`, `5 K` pinches): Aarhus `9.9 °C` (`−7.6..27.3`, `90 °C COP 2.053`, min `1.711`; `75 °C 2.368`; `60 °C 2.845`), Esbjerg `9.9 °C` (`2.051`); Katowice `10.1 °C` (`−11.6..35.0`, `90 °C 2.067`, min `1.649`; `75 °C 2.390`; `60 °C 2.885`), Łódź `9.6 °C` (`2.053`), Warsaw `10.0 °C` (`2.064`) |

**Statutory 2025 tariff & gas schedules (ex-VAT / netto):**
- **`DK1` (`DKK`):** Energinet TSO `135.00 DKK/MWh` (`7.40` system + `6.10` transmission øre/kWh) + `elafgift` procesvarme `4.00 DKK/MWh` (`+139.00 DKK/MWh`) + `N1` `DatahubPricelist` (`B1D` + `B1 EFF`, `B2D`, or `CD`). Gas boiler (`η_HHV = 0.81`, `224.0 kg/MWh_th`): `TTF` 2025 monthly avg `€36.315/MWh_Hs × 7.4634 = 271.03` + Evida/supply `30.00` (incl. Evida `0.134 DKK/Nm³` vol) + net DK `CO2-afgift` `0.897 DKK/Nm³` (`73.46 DKK/MWh_Hs`, `energiafgift` 100% refunded) = **`DKK 462.34/MWh_th` (`DKK 4,050,124/yr`)**; EU ETS ref `DKK 494.41/MWh_th` (`DKK 4,331,001/yr`).
- **`PL` (`PLN`):** Flat statutory fees `43.62 PLN/MWh` (`32.12` quality + `3.50` OZE + `3.00` CHP + `5.00` excise). **`PGE Dystrybucja 2025 B23`** netto (verified `brutto / 1.23` exact to grosz): `20,390.00 PLN/MW-mo` (`244,680 PLN/MW-yr`) + `66.11` (`07–13` wd) / `124.38` (`16–21` Oct–Mar, `19–22` Apr–Sep wd; alt branch `160.78` sensitivity tested) / `22.98` (off-peak/wknd/2025 holidays incl. Dec 24 Wigilia). **`Opłata mocowa` (URE 2025):** `141.20 PLN/MWh` on workdays `07:00–21:59` (`K1 = 0.17× = 24.00`, `K4 = 1.00× = 141.20`). Gas boiler (`η_HHV = 0.81`, `224.0 kg/MWh_th`): `TGE` 2025 spot `185.77` + indicative PSG Taryfa 13/supply `35.00` = **`PLN 272.56/MWh_th` (`PLN 2,387,587/yr`)**; EU ETS (`€73.43/t × 4.2397`) = **`PLN 342.29/MWh_th` (`PLN 2,998,474/yr`)**.

**2025 empirical OLS-with-intercept MEFs (`kg CO₂/MWh`):**

- **`DK1` (`ConsAvg = 86.0`, `TerrAvg = 41.4 kg/MWh`, `8,714/8,760` valid hrs):**
  | Price bin (`EUR/MWh`) | `n` | `dT/dF` | `dT/dNL` | `dC/dNL` | `dFos` | `dDE` | `dNO` | `dSE` | `dGB` |
  |---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
  | `≤ 0` | `521` | `429.4` | `−3.1` | **`189.7`** | `−0.01` | **`+0.80`** | `−0.10` | `−0.07` | `+0.13` |
  | `(0, 50]` | `1,508` | `430.8` | `−3.1` | `135.8` | `−0.01` | **`+0.80`** | `−0.05` | `−0.03` | `+0.12` |
  | `(50, 100]` | `3,897` | `461.0` | `21.5` | **`66.4`** | `+0.04` | `−0.12` | **`+0.43`** | `+0.05` | **`+0.49`** |
  | `(100, 150]` | `2,295` | `440.9` | `48.0` | `97.7` | `+0.11` | `−0.09` | `+0.26` | `0.00` | **`+0.70`** |
  | `> 150` | `487` | `379.5` | `46.9` | `112.1` | `+0.12` | `+0.20` | `+0.13` | `−0.02` | `+0.46` |

- **`PL` (`AvgCI = 581.9 kg/MWh`, `572.1` excl. Others):**
  | Price bin (`PLN/MWh`) | `n` | `dCO₂/dF` | `dCO₂/dNL` | `dLig` | `dHC` | `dGas` | `dPS` | `dImp` |
  |---|---:|---:|---:|---:|---:|---:|---:|---:|
  | `≤ 0` | `356` | `821.8` | `322.4` | `0.11` | `0.18` | `0.10` | `0.10` | `0.38` |
  | `(0, 200]` | `587` | `857.1` | `298.6` | `0.13` | `0.13` | `0.08` | `0.13` | `0.45` |
  | `(200, 400]` | `1,802` | `859.2` | `458.9` | `0.22` | `0.18` | `0.13` | `0.12` | `0.29` |
  | `(400, 600]` | `4,720` | `847.5` | `479.9` | `0.20` | `0.23` | `0.14` | `0.11` | `0.32` |
  | `(600, 900]` | `1,073` | `825.4` | `396.4` | `0.13` | `0.23` | `0.12` | `0.13` | `0.39` |
  | `> 900` | `221` | `820.7` | `457.1` | `0.13` | `0.30` | `0.13` | `0.14` | `0.34` |

  *Key structural contrast:* Unlike `DE-LU` (where gas lowers peak `dCO₂/dF` from `813 → 551`), Poland's marginal fossil stack stays flat at **`820.7–859.2 kg/MWh` even above `900 PLN/MWh`**, pushing fossil break-even **`COP_be = 3.66–3.84`** (vs `AvgCI COP_be = 2.60`, `NL COP_be = 1.33–2.14`).

---

## 2. All-electric tariff audit (`1.0 MW_th`, `0.8 MW_e / 8 MWh_th`, `95%` RTE, `0.1%/h` loss)

*Note on `1.6 MW_e / 8 MWh_th` (`Const 2.5`):* Because `charge = discharge = 1.0 MW_th` (matching `au_dispatch.py`/`es_dispatch.py`), maximum electric draw is `(1.0 + 1.0)/2.5 = 0.80 MW_e`, giving **identical dispatch, savings, and CO₂ to `0.8 MW_e`** at roughly `2×` payback (`DK1 top200_nl 15.9–41.3 yr`, `PL top200_nl 11.6–30.1 yr`).

### 2a. Denmark `DK1` (`DKK`, ex-VAT)

| Block & Tariff | Bill (`DKK`) | Saved (`DKK / %`) | `ConsHr` | `TerrF` | `CurtP0` | `C1000`\* | `CurtNL` | `ConsNL` | Payback (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Const 2.5` `spot_only` | `1,535,687` | `585,297` (`27.6%`) | `+3.14%` | `+3.03%` | **`−2.66%`** | `+2.64%` | **`−34.57%`** | `+8.24%` | `9.6–19.4` |
| `Const 2.5` `n1_b_hoj` (actual) | `2,302,629` | `599,040` (`20.6%`) | `+3.35%` | `+3.04%` | `−2.43%` | `+2.70%` | `−34.24%` | `+8.17%` | `9.3–18.9` |
| `Const 2.5` `n1_b_lav` (actual) | `2,496,448` | `665,435` (`21.0%`) | `+3.87%` | `+3.03%` | `−2.39%` | `+2.70%` | `−33.48%` | `+8.30%` | `8.4–17.0` |
| `Const 2.5` `n1_c` (`17–21` peak) | `2,575,298` | `813,643` (`24.0%`) | `+3.97%` | `+3.09%` | `−2.27%` | `+2.78%` | `−33.57%` | `+8.24%` | `6.9–13.9` |
| `Const 2.5` `n1_b1_neg_exempt` | `2,280,236` | `609,872` (`21.1%`) | `+3.43%` | `+3.04%` | `−2.65%` | `+2.65%` | `−34.21%` | `+8.28%` | `9.2–18.6` |
| `Const 2.5` **`top200_nl` (rev-neut)** | **`2,221,905`** | **`679,764` (`23.4%`)** | `+3.12%` | `+2.93%` | **`−2.70%`** | `+2.54%` | **`−34.26%`** | `+8.27%` | **`8.2–16.7`** |
| `Const 2.5` `static_spot+n1_c` | `3,139,984` | `248,957` (`7.3%`) | `+0.43%` | `+2.07%` | **`+2.11%`** | `+2.09%` | `−9.03%` | `−0.66%` | `22.5–45.6` |
| `Const 2.5, 12 MWh` `top200_nl` | `2,111,016` | `790,653` (`27.2%`) | `+1.78%` | `+3.23%` | `−2.52%` | `+2.84%` | `−37.55%` | `+9.38%` | `9.0–16.2` |
| `Aarhus 90 °C` `n1_b_hoj` | `2,948,103` | `642,275` (`17.9%`) | `+0.79%` | `+2.30%` | `−1.70%` | `+2.02%` | `−29.35%` | `+5.23%` | `6.4–10.4` |
| `Aarhus 90 °C` `n1_c` (`17–21` peak) | `3,320,431` | `869,787` (`20.8%`) | `+1.56%` | `+2.47%` | `−1.44%` | `+2.22%` | `−28.33%` | `+5.47%` | `4.8–7.7` |
| `Aarhus 90 °C` **`top200_nl`** | **`2,831,454`** | **`758,924` (`21.1%`)** | `+0.42%` | `+2.17%` | **`−1.84%`** | `+1.89%` | **`−29.16%`** | `+5.27%` | **`5.5–8.8`** |
| `Aarhus 90 °C` `static_spot+n1_c` | `3,887,199` | `270,392` (`6.5%`) | `+1.82%` | `+1.48%` | `−1.20%` | `+1.37%` | `−14.11%` | `+3.58%` | `15.3–24.7` |
| `Aarhus 75 °C` `top200_nl` | `2,403,642` | `722,997` (`23.1%`) | `+1.15%` | `+2.06%` | **`−3.03%`** | `+1.72%` | **`−31.83%`** | `+6.82%` | `6.5–11.7` |

*\*`C1000` uses `max(0, −TotEx)` net-export headroom, which is `0 MW` on `85.0%` of `DK1 ≤ €0` hours because `DK1` imports `+1,588 MW` from Germany (`492/521` hours) while exporting to NO/GB; `CurtP0` and `CurtNL` are the valid surplus metrics here (Esbjerg `90 °C` matches Aarhus within `±0.15 pp`).*

### 2b. Poland `PL` (`PLN`, net/ex-VAT)

| Block & Tariff | Bill (`PLN`) | Saved (`PLN / %`) | Ex-post `K` (`Δ%`) | `AvgCI` | `Foss` | `Curt10` | `C1000` | `CAll10` | `CurtNL` | Payback (yr) |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| `Const 2.5` `rce_only` | `1,180,799` | `367,497` (`23.7%`) | `K1 (−34.0%)` | `+2.41%` | `+2.93%` | `−0.86%` | `−0.42%` | **`−14.64%`** | `−2.61%` | `8.7–17.5` |
| `Const 2.5` `pge_b23_k1` (actual) | `1,671,285` | `310,981` (`15.7%`) | `K1 (−47.8%)` | `+2.42%` | `+2.92%` | `−0.86%` | `−0.43%` | `−13.33%` | `−2.56%` | `10.2–20.7` |
| `Const 2.5` `pge_b23_k4` (host stress) | `1,790,633` | `368,131` (`17.1%`) | `K1 (−62.9%)` | `+2.44%` | `+2.88%` | `−0.86%` | `−0.44%` | `−10.61%` | `−2.37%` | `8.6–17.5` |
| `Const 2.5` `pge_b23_k4_sol_ex` | `1,660,182` | `413,523` (`19.9%`) | `K1` | `+2.48%` | `+2.96%` | `−0.79%` | `−0.37%` | `−12.91%` | `−2.41%` | `7.7–15.6` |
| `Const 2.5` `pge_b23_neg_exempt` | `1,660,771` | `316,208` (`16.0%`) | `K1` | `+2.42%` | `+2.92%` | `−0.86%` | `−0.43%` | `−13.33%` | `−2.56%` | `10.1–20.4` |
| `Const 2.5` **`top200_nl` (rev-neut)** | **`1,452,172`** | **`530,094` (`26.7%`)** | `K1 (−33.8%)` | `+2.38%` | `+2.90%` | `−0.89%` | `−0.45%` | **`−14.62%`** | `−2.64%` | **`6.0–12.2`** |
| `Const 2.5` `static_rce+b23_k4` | `2,105,302` | `53,461` (`2.5%`) | `K1` | `+1.71%` | `+1.98%` | **`+2.46%`** | **`+2.44%`** | **`+5.74%`** | **`+3.99%`** | `59.5–120.5` |
| `Const 2.5, 12 MWh` `top200_nl` | `1,351,141` | `631,125` (`31.8%`) | `K1 (−34.3%)` | `+2.63%` | `+3.19%` | `−0.64%` | `−0.20%` | **`−15.52%`** | `−2.65%` | `6.4–11.6` |
| `Katowice 90 °C` `pge_b23_k1` | `2,087,510` | `381,923` (`15.5%`) | `K1 (−39.0%)` | `+1.61%` | `+2.06%` | `−0.69%` | `−0.38%` | `−10.89%` | `−1.68%` | `6.0–9.4` |
| `Katowice 90 °C` **`top200_nl`** | **`1,869,593`** | **`599,840` (`24.3%`)** | `K1 (−27.8%)` | `+1.51%` | `+1.97%` | `−0.79%` | `−0.48%` | **`−11.72%`** | `−1.78%` | **`3.8–6.0`** |
| `Katowice 75 °C` `top200_nl` | `1,584,546` | `568,793` (`26.4%`) | `K1 (−29.1%)` | `+1.48%` | `+1.97%` | `−1.29%` | `−0.92%` | **`−14.03%`** | `−2.60%` | `4.6–8.0` |

*Ungated fleet scaling (`CAll100 / CAll1000`, Const `2.5`): `rce_only −13.07% / −7.96%`, `pge_b23_k1 −12.47% / −7.66%`, `top200_nl −13.07% / −7.98%`. Warsaw `90 °C` matches Katowice within `±0.05 pp`; alternate PGE branch (`160.78 PLN/MWh` afternoon peak) adds only `+PLN 14k` savings (`pge_b23_k1` `325,287`, identical CO₂).*

---

## 3. Hybrid gas-boiler displacement & `COP_be` (`0.8 MW / 8 MWh`, `1,962.2 t CO₂/yr` baseline)

| Market & Case (`COP`, Tariff) | Saved (native/yr) | Gas % | `AvgCI`\* | `Foss` (`TerrF`) | `CurtP0` / `C10` | `CAll10` | `CurtNL` | Payback (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`DK1`** Aarhus `90 °C` (`2.053`), `n1_b_hoj` | `DKK 1,273,982` | `19.3%` | **`−65.6%`** | `−2.0%` | `−11.0%` | — | — | `5.7–13.1` |
| **`DK1`** Aarhus `90 °C` (`2.053`), `top200_nl` | `DKK 1,540,850` | `12.8%` | **`−70.8%`** | `−1.6%` | `−10.7%` | — | — | `4.7–10.8` |
| **`DK1`** Aarhus `90 °C` ETS, `top200_nl` | `DKK 1,790,299` | `9.7%` | **`−73.2%`** | `−1.4%` | `−10.5%` | — | — | `4.1–9.3` |
| **`DK1`** Aarhus `60 °C` (`2.845`), `top200_nl` | `DKK 2,214,732` | `2.3%` | **`−84.3%`** | **`−27.7%`** | **`−34.9%`** | — | — | `4.0–9.9` |
| **`DK1`** Waste-Heat `3.50`, `top200_nl` | `DKK 2,588,385` | `0.7%` | **`−88.2%`** | **`−41.4%`** | **`−47.7%`** | — | — | `4.0–10.2` |
| **`PL`** Katowice `90 °C` (`2.067`), `pge_b23_k1` | `PLN 408,290` | `24.8%` | **`+18.6%`** | **`+62.0%`** | **`+50.5%`** | `+6.5%` | `−10.5%` | `10.2–23.4` |
| **`PL`** Katowice `90 °C` (`2.067`), `top200_nl` | `PLN 731,913` | `16.6%` | **`+21.6%`** | **`+70.1%`** | **`+58.6%`** | `+11.6%` | `−9.5%` | `5.7–13.0` |
| **`PL`** Katowice `90 °C` **ETS**, `top200_nl` | **`PLN 1,293,328`** | **`3.2%`** | **`+27.3%`** | **`+84.6%`** | **`+73.1%`** | **`+22.4%`** | `−7.1%` | **`3.2–7.4`** |
| **`PL`** Katowice `75 °C` (`2.390`), `top200_nl` | `PLN 946,950` | `6.5%` | **`+9.9%`** | **`+57.6%`** | **`+46.9%`** | `+1.9%` | `−19.9%` | `4.8–11.4` |
| **`PL`** Katowice `60 °C` (`2.885`), `top200_nl` | `PLN 1,179,816` | `1.4%` | `−7.0%` | `+35.4%` | `+26.5%` | `−12.8%` | `−32.7%` | `4.3–10.7` |
| **`PL`** Waste-Heat `3.50`, `top200_nl` | `PLN 1,432,171` | `0.3%` | `−23.9%` | `+11.0%` | `+2.9%` | `−29.9%` | `−46.1%` | `4.1–10.5` |
| **`PL`** **Waste-Heat `4.00`**, `top200_nl` | **`PLN 1,550,749`** | `0.3%` | **`−33.4%`** | **`−2.8%`** | **`−10.0%`** | **`−38.6%`** | **`−52.8%`** | **`4.2–10.9`** |

*\*`DK1` `AvgCI` column shows `ConsAvg` (`COP_be = 0.38`; `TerrAvg = 0.19`; `TerrFoss` median `1.97`). `PL` `AvgCI COP_be = 2.60`, `Foss = 3.66–3.84`, `NL = 1.33–2.14`.*

---

## 4. Verification checks, 15-min MTU, 2024 replication & limits

- **Self-checks (all asserted in code):** Exact `8,760/8,760` heat-service delivery, cyclic TES closure, heat/storage balance `< 1e-6` (spot check `hb = 2.22e−16`, `sb = 5.55e−16`), weak-duality gap `< 1e-5` (spot check `2.33e−10`), zero simultaneous cycling (`max(min(c, d)) = 0.0e+00`), and **`max |re-bill − LP| = DKK 0.0000/yr` and `PLN 0.0000/yr`** across every block.
- **Exact HiGHS MILP cross-check (wholesale `0.8/8`):**
  - `DK1`: unguarded LP `DKK 1,535,671.36` (`max_sim = 0.95`) → guard LP `1,535,687.45` (`0.0e+00`) → MILP (`521` binaries) **`1,535,671.90`** (`0.0e+00`, `neg_dis = 3.6 MWh_th`, diff `+DKK 15.55/yr`).
  - `PL`: unguarded LP `PLN 1,180,794.49` (`max_sim = 0.95`) → guard LP `1,180,798.51` (`0.0e+00`) → MILP (`356` binaries) **`1,180,796.30`** (`0.0e+00`, `neg_dis = 0.7 MWh_th`, diff `+PLN 2.21/yr`).
- **15-min vs hourly:** `PL` full-year `15-min` (`35,040` slots) saves `PLN 368,504` vs hourly `367,497` (**`+0.27%`**); **`DK1` Q4 2025 `15-min` (`8,836` slots, post-Oct 1 MTU)** saves `DKK 106,455` vs hourly `98,614` (**`+7.95%`**).
- **2024 replication (`8,784` hrs):** `DK1` (`< €0: 375`, `≤ €0: 424`, mean `€70.64`): saves `DKK 495,374` (`ConsHr +1.00%`); `PL` (`EC EUR × 4.2397` proxy, `< €0: 197`, `≤ €0: 216`, mean `€96.26`): saves `PLN 322,362` (`CurtP0_proxy −0.01%`).
- **`±1 h` MEF shift robustness (wholesale `0.8/8`, Const `2.5`):** `DK1` `CurtP0 −2.13% / −2.66% / −3.12%`, `CurtNL −24.45% / −34.57% / −39.93%`; `PL` `Curt10 −0.58% / −0.86% / −1.46%`, `Curt1000 −0.14% / −0.42% / −1.02%`. Zero sign reversals.

```bash
python3 projects/industrial-heat/marginal/pl_dk_dispatch.py --data /tmp/rgw_heat/pl_dk
```

**Limits:** (1) Synthetic flat `1.0 MW_th` load, constant `charge = discharge = 1.0 MW_th` (caps `1.6 MW_e` Const-`2.5` draw at `0.80 MW_e`), unity PF, and parametric Lorenz-Carnot COP (no VFD part-load or site telemetry). (2) EU power generation is capped under the EU ETS/MSR; short-run stack regressions do not estimate cap-adjusted net EU emissions (gas Scope 3 upstream losses also excluded). (3) `DK1` has no metered EDS curtailment series, `46` hours excluded from OLS (`44` `CO2Emis`/`Prodex5m` outage hours + `1` missing `DeclProd` `2024-12-31T23:00Z` + `1` `Prodex5m` DST glitch `2025-03-30T01:00Z`), and `2025-12-31` N1 row cloned from identical `2025-12-30`. (4) `PL` `2024` price check uses `Energy-Charts` EUR × `4.2397` proxy; `PGE B23` variable rates are netto (`brutto/1.23`); indicative gas network/retail tolls (`30 DKK/MWh_Hs`, `35 PLN/MWh_Hs`) and non-ETS gas Scope 1 assumption noted. (5) AI-check simulation only (no site bills, vendor quotes, human expert review, or realized emissions).

[Back to synthesis](SYNTHESIS.md) · [Industrial heat](../README.md)
