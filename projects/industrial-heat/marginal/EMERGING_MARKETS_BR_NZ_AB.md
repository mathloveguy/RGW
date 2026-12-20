# Emerging & Non-European Industrial Heat Flexibility Audit: Alberta (`AB`, `CAD`) and Brazil (`BR-SE` / `BR-NE`, `BRL`), 2024–2025

> **Epistemic status:** **AI-check modeled LP/MILP simulation only**, built from free, zero-auth public historical data (2024–2025), published statutory tariffs, and DEA Technology Data Catalogue cost tiers. No site bills, vendor quotes, utility filings, adoption forecasts, human expert review, or realized emissions reductions are claimed.

## 1. Executive Summary

Extending P5 outside Europe/AU/JP/US (`CAD` and `BRL` strictly separate, zero cross-currency pooling across cost curves, zero PJM Data Miner data) produces three decisive findings:

1. **Brazil (`BR-NE` & `BR-SE`, `BRL`) is the largest verified curtailed-renewable industrial heat market in P5:** Official ONS AWS Open Data `RESTRICAO_COFF` records **`34.519 TWh`** (`ref_final − lim`, **`19.5%`** of `177.32 TWh` utility-scale wind+PV potential) and **`37.216 TWh`** (`apur`, **`20.7%`** of `180.01 TWh`) of constrained-off wind+PV curtailment in 2025 — **`2.82×`** wind YoY (`8.593 → 24.216 TWh`; `NE:ENE` wind energy-surplus curtailment **`4.92×`**, `2.445 → 12.041 TWh`, out of `12.491 TWh` SIN-wide wind `ENE`). In `BR-NE` (`29.008 TWh` curtailed, `17.6%` rate, Fortaleza `26.99 °C`, `COP90 = 2.52`), reform tariff `Fix50+pwl_90_NE` delivers **`Hyb_EB20/8` at `R$ 186.42/MWh_th` (`3.3 yr` payback vs `USD 11.32/MMBtu` gas, `−62.0% MCTI46` / `−64.5% WV400`)** and **`Hyb_WH40` at `R$ 185.96/MWh_th` (`5.6 yr`, `−93.5% WV400`)**. Crucially, ignoring real `ONS` `COFF` curtailment flips `BR-NE` `Hyb_EB20/8` from **`−64.5%` to `+18.4%` (`WV400_noCF`)** — an **`82.9 pp` accounting swing**.
2. **Alberta (`AB`, `CAD`) proves the `e-boiler` emissions trap persists even at `0%` coal, while electrification economics depend entirely on `TIER` (`CAD 95/tCO₂e`):** In AB's first full coal-free year (2025: `76.8%` gas, `21.0%` renewables, `0%` coal, `AvgCI = 390 kg CO₂/MWh`, `713` zero-dollar hours — up from `376` in 2024), **`TIER CAD 95/t` gas (`CAD 29.93/MWh_th`)** yields `Hyb_EB20/8` payback of **`12.3 yr` (`Fix50+pwl_90`) / `7.8 yr` (`Spot+OR`)**, yet **increases CO₂ by `+59.5% to +78.7%` (`Fix50+pwl_90`) / `+63.7% to +85.0%` (`Spot+OR`)**. Under post-April-2025 **`NonTIER` gas (`CAD 8.65/MWh_th`, federal fuel charge repealed)**, **every** electric heat pump and e-boiler has **negative payback** under `Fix50+pwl_90` (`OpSav < 0`).
3. **Two real-world `Basis A Fix50 + pwl_90` stress tests validate `r365` and system-level (`SIN`) indexing:**
   - In **`AB`**, `+1.7%` AIL load growth (`88.827 → 90.371 TWh`, peak `12,384 → 12,785 MW`) shifted `q_90` up `+296 MW` (`11,181 → 11,477 MW`), inflating the static 2024-threshold `exc_sum` **`2.18×`** (`292,121 → 638,214 MW-h`) and pushing causal `Fix50+pwl_90_causal` to **`159.5% R_ref`** (`top200_cliff` jumped to `519` hits). Updating the threshold alone (`q90_25 + k_24`, the `r365` mechanism) restores **`CAD 77,289` (`102.7% R_ref`)**, while cutting `1hSpk` **`27.2×` vs `Rate_DTS_12CP`** (`CAD 5,644.5 → 207.3`) and **`326.7×` vs `top200_cliff`** (`CAD 67,724.1 → 207.3`).
   - In **`BR`**, **`Fix50+pwl_90_SIN`** (national net-load index) achieves **`100.9% R_ref`** in **both** `BR-SE` and `BR-NE` (vs `113.4%` / `69.5%` under local subsystem `NL`), while slashing `1hSpk` at the true `SIN` peak (`92,483 MW`, `t=477`) to **`R$ 1,413.8` (`SE`) / `R$ 1,706.8` (`NE`)** vs **`R$ 670,621` / `R$ 809,562`** under `top200_cliff`.

## 2. Provenance, SHA-256, Currency Policy & Clean Exclusions

- **Reproduction command (from repository root):**
  ```bash
  python3 projects/industrial-heat/marginal/br_nz_ab_dispatch.py \
      --data /tmp/rgw_heat/br_nz_ab --real-load /tmp/rgw_heat/real_load
  ```
- **Cache footprint:** `/tmp/rgw_heat/br_nz_ab/` (`28M`; raw 195 MB `ENERGIA_VERTIDA_TURBINAVEL_2024.csv` removed after header inspection; monthly `ONS` `COFF` CSVs streamed in memory via `curl`).
- **ECB 2025 FX** (used **only** to scale identical EUR-denominated DEA `p5_25` CAPEX/FOM/VOM tiers into native currencies; zero cross-currency pooling): `EUR/CAD = 1.5788`, `EUR/BRL = 6.3072`. `Banco Central do Brasil` 2025 avg PTAX sell: `USD/BRL = 5.5855` (used solely to convert Brazil's `USD 11.32/MMBtu` industrial gas benchmark into `BRL`).
- **Shared P5 read-only caches:** `VEA 2016` industrial load shapes (`sha12=0e4a6f0394eb`); `DEA p5_25` (`EUR`, `WACC = 7%`): `HP = 1,044,562/MW_th (99,569/yr)`, `EB = 94,011/MW_e (9,126/yr)`, `TES_LT = 50,000/MWh`, `TES_HT = 50,000/MWh`.

| Source / Dataset | Coverage & Verification | SHA-256 (12) |
|---|---|---|
| `AB` AESO `HistoricalPoolPriceReportServlet` (HTTP) | `2024`: `8,784` h (exact DST checked), `mean CAD 62.78` (`==0`: `376`), `AIL 88.827 TWh` | `7934b20d131c` |
| `AB` AESO `HistoricalPoolPriceReportServlet` (HTTP) | `2025`: `8,760` h (exact DST checked), `mean CAD 43.68` (`==0`: `713`), `AIL 90.371 TWh` | `e26052b2263d` |
| `BR` ONS S3 `BALANCO_ENERGIA_SUBSISTEMA` | `2024`: `8,784×5` (`0` NaN); `2025`: `8,760×5` (`0` NaN, PV peak `11:00 BRT`) | `cb63c58aa9b0` / `69c163bca9c0` |
| `BR` ONS S3 `CMO_SEMIHORARIO` (hourly mean) | `2024`: `96` h miss (`2024-02-08`, `02-17`, `07-13`, `12-29`); `2025`: `24` h miss (`2025-05-16`, `t−24` ffill) | `73a6e3a792e1` / `82262cb89a96` |
| `BR` ONS S3 `RESTRICAO_COFF_EOLICA` (streamed) | `2024` (`12m`) / `2025` (`12m`) hourly subsystem + `REL/ENE/CNF` | `3645b4222acd` / `16ca6ac3a599` |
| `BR` ONS S3 `RESTRICAO_COFF_FOTOVOLTAICA` (streamed) | `2024` (`9m`, Apr–Dec) / `2025` (`12m`) hourly subsystem + `REL/ENE/CNF` | `379b0dcedbbb` / `5797e140c670` |
| Open-Meteo `ERA5` 2m air temp (`UTC` through `2026-01-02`) | Edmonton (`4.15 °C`), Calgary (`5.20 °C`), São Paulo (`20.25 °C`), Fortaleza (`26.99 °C`) | `95ada01e76b2`, `013b793fad6a`, `fcc5565875dc`, `76f5d8427d6f` |

**Clean exclusions (zero bypass attempts, zero fabricated data):**
- **New Zealand (`NZ`, `NZD`):** `www.emi.ea.govt.nz` (`CC BY 4.0`) completed TLS handshake (`13.75.147.201:443`) but timed out with `0` HTTP bytes across both HTTP/2 (`30 s`) and HTTP/1.1 (`15 s`). Excluded cleanly. Public policy context only (not simulated): `Transpower TPM 2025/26` residual rate `NZD 302.34/kW` (`AMDR`), `MBIE` 2025 industrial gas `+14.9%` real YoY, `NZ ETS` secondary `NZU ~NZD 55/t`.
- **Brazil `CCEE` CKAN (`dadosabertos.ccee.org.br`):** returned `Acesso bloqueado` HTML block; replaced cleanly with official zero-auth `ONS` S3 `CMO_SEMIHORARIO` plus `PLD_proxy = clip(CMO, R$ 58.60, R$ 1,542.23)` (`ANEEL Despacho 3.625/2024`).
- **Alberta `open.alberta.ca`:** returned Cloudflare challenge; `AESO` 2025 fuel mix (`76.8%` gas, `21.0%` renewables, `0%` coal, `AvgCI = 390 kg/MWh`) taken from published `AESO/MSA 2025` Annual Market Statistics, with transparent marginal-gas sensitivity bands (`Avg390`, `CC400_z0`, `CC400_all`, `SC550_z0`) rather than fabricated hourly fuel shares.
- **`dadosabertos.aneel.gov.br`:** connection timed out (`15 s`); 2025 `TUSD` rates taken directly from published utility tariff tables (`CPFL Piratininga REH 3.543/2025`, `Neoenergia Coelba REH 3.443/2025`).

## 3. Market Profiles, Hydro Water Value & Official `ONS` Curtailment (2024–2025)

| Market (Cur) | Year | Mean | Median | p90 | p99 | Floor hrs | Load / Gen Context | `ERA5` `T_mean` (`min..max`) | `COP75` / `COP90` |
|---|---:|---:|---:|---:|---:|---:|---|---|---|
| `AB` (`CAD`) | 2024 | 62.78 | 30.55 | 112.22 | 771.93 | `376` (`==0`) | `AIL 88.827 TWh`, pk `12,384 MW` | — | — |
| `AB` (`CAD`) | 2025 | 43.68 | 22.91 | 63.95 | 705.87 | `713` (`==0`) | `AIL 90.371 TWh`, pk `12,785 MW` | `4.15 °C` (`-34.9..31.4`, Edm) | `1.89` / `1.96` (min `1.24`/`1.36`) |
| `BR-SE` CMO (`BRL`) | 2024 | 106.63 | 14.76 | 358.31 | — | `1,340` (`≤0.01`), `5,232` (`≤PLDmin`) | Hydro `241.4`, Therm `54.7`, PV `35.4 TWh` | — | — |
| `BR-SE` CMO (`BRL`) | 2025 | 215.88 | 262.80 | 348.48 | — | `816` (`≤0.01`), `1,976` (`≤PLDmin`) | Hydro `236.5`, Therm `54.8`, PV `46.1 TWh`; `PLDpx mean 225.82` | `20.25 °C` (`5.6..35.2`, SP) | `2.30` / `2.32` (min `1.87`/`1.95`) |
| `BR-NE` CMO (`BRL`) | 2024 | 88.87 | 5.99 | 340.07 | — | `1,503` (`≤0.01`), `5,853` (`≤PLDmin`) | Hydro `31.8`, Therm `5.5`, Wind `99.3`, PV `24.8 TWh` | — | — |
| `BR-NE` CMO (`BRL`) | 2025 | 150.54 | 131.03 | 332.50 | — | `1,312` (`≤0.01`), `4,011` (`≤PLDmin`) | Hydro `28.3`, Therm `6.8`, Wind `106.8`, PV `29.3 TWh`; `PLDpx mean 173.29` | `26.99 °C` (`21.7..32.8`, Fort) | `2.56` / `2.52` (min `2.34`/`2.35`) |

- **Calgary sensitivity (`AB`):** `5.20 °C` (`-29.0..32.1`), `COP75 = 1.90` (min `1.30`), `COP90 = 1.97` (min `1.43`).
- **`BR` 2025 `BALANCO` (`SIN` total):** `Hydro = 403.84`, `Therm = 89.38`, `Wind = 115.36`, `PV = 91.83`, `Load = 697.37 TWh` (`87.6%` of load, `87.2%` of `700.41 TWh` generation; `2024→2025` PV `+25.2%` from `73.3` to `91.8 TWh`).
- **Hydro short-run slope vs water value (`BR` 2025):** Hourly first-differences show `SR dTh/dNL = 0.017` (`6.7 kg/MWh`) and `dHy/dNL = 0.984` in `SIN` (`SE`: `0.014` / `5.5 kg/MWh`; `NE`: `0.005` / `1.9 kg/MWh`) because reservoirs absorb intra-day ramps. Because reservoirs are energy-constrained over months, permanent added load at `CMO > R$ 58.60` draws down water value (deferred thermal dispatch), so we report **four** emission lenses (`MCTI46 = 46.1 kg/MWh` official 2025 SIN average, `SR_dTh`, `WV400` crediting `0 kg/MWh` during `CMO ≤ 0.01` or `COFF > 0`, and `WV400_noCF` without `COFF` credit).
- **`BR ONS` 2025 Constrained-Off Curtailment (`TWh`):**
  - **Wind:** `24.216 TWh` `ref−lim` (`apur = 26.217 TWh`, metered `gen = 111.075 TWh`) — by subsystem: `NE 23.742`, `S 0.281`, `N 0.173`, `SE 0.02`; by reason: `ENE 12.491`, `CNF 9.074`, `REL 2.651` (`2024` `12m`: `8.593 TWh` `ref−lim`, `9.548` `apur`).
  - **Solar:** `10.303 TWh` `ref−lim` (`apur = 10.999 TWh`, metered `gen = 31.722 TWh`) — by subsystem: `NE 5.266`, `SE 5.037`; by reason: `ENE 6.373`, `CNF 2.709`, `REL 1.221` (`2024` `9m` Apr–Dec: `3.058 TWh` `ref−lim`, `3.253` `apur`).
  - **Total utility-scale `COFF`:** **`34.519 TWh`** (`19.5%` of `177.32 TWh`) `ref−lim` | **`37.216 TWh`** (`20.7%` of `180.01 TWh`) `apur`.
  - **Subsystem totals (`ref−lim`):** `SIN 34.519 TWh` (`7,049` h `> 0`, `5,024` h `≥ 1,000 MW`, `14.3%` incl. DG PV); `NE 29.008 TWh` (`6,976` h `> 0`, `4,820` h `≥ 1,000 MW`, `17.6%`); `SE 5.057 TWh` (`3,021` h `> 0`, `1,814` h `≥ 1,000 MW`, `9.8%`). On `NE` `COFF > 0` hours (`6,976` h), `CMO ≤ 0.01` holds on `1,262` h, `CMO ≤ PLDmin` on `3,338` h, and `CMO > PLDmin` on `3,638` h (grid/reliability bottlenecks occurring during positive system water value).

## 4. Statutory 2025 Tariffs & Causal `2024→2025` Tariff Stress Test (`0.40 MW_e` Base)

**Enacted rates (ex-tax / ex-VAT):**
- **`AB` (`AESO Rate DTS`, eff. Jan 1, 2025):** Bulk `12CP` `CAD 11,164.00/MW-mo` (hourly `AIL` proxy for 15-min interval) + `CAD 1.23/MWh`; Regional `CAD 2,945.00/MW-mo` + `CAD 0.93/MWh`; `POD` variable Tier 1 `CAD 5,037.00/MW-mo` (substation fraction `CAD 15,304/mo` fixed, excluded from marginal delta); Operating Reserve `7.6345% × pool` (matching AESO 2025 `$218M / 65.372 TWh = CAD 3.33/MWh` at `CAD 43.68` avg). `FortisAlberta Rate 63` local distribution facilities (`CAD 455.01/MW-mo`) noted separately to avoid double-counting AESO transmission. `R_ref = CAD 75,292/yr` (`+POD1 = CAD 99,469/yr`).
- **`BR-SE` (`CPFL Piratininga REH 3.543/2025`, `A4`, eff. Oct 23, 2025, `ponta` = `762` wd non-holiday h `18:00–20:59 BRT`):** `Azul`: `R$ 33,540/MW-mo` P, `R$ 12,010/MW-mo` FP, `R$ 128.99/MWh` flat; `Verde`: `R$ 12,010/MW-mo` single, `R$ 943.90/MWh` P, `R$ 128.99/MWh` FP. `R_ref = BRL 670,621/yr`.
- **`BR-NE` (`Neoenergia Coelba REH 3.443/2025`, `A4`, eff. Apr 2025, `ponta` = `762` h):** `Azul`: `R$ 73,090/MW-mo` P, `R$ 28,730/MW-mo` FP, `R$ 91.56/MWh` flat. `R_ref = BRL 809,562/yr`.

| Grid (Cur) | Tariff Design | Flat (`% R_ref`) | `VEA_62` (`% base`, `%/MWh`) | `1hSpk` (local pk) |
|---|---|---:|---:|---:|
| `AB` (`CAD`) | `Rate_DTS_12CP` | `75,292` (`100.0%`) | `104,744` (`139.1%`, `597.1%`) | `5,644.5` |
| `AB` (`CAD`) | `Rate_DTS_12CP+POD1` | `99,469` (`132.1%`) | `203,867` (`205.0%`, `1,162.1%`) | `7,659.3` |
| `AB` (`CAD`) | `NCP_BulkReg` | `75,292` (`100.0%`) | `285,218` (`378.8%`, `1,625.8%`) | `5,644.5` |
| `AB` (`CAD`) | `top200_cliff_causal` (`519` h) | `75,292` (`100.0%`) | `295,295` (`392.2%`, `1,683.3%`) | `67,724.1` |
| `AB` (`CAD`) | `Fix50+pwl_90_causal` | `120,119` (`159.5%`) | `136,393` (`113.5%`, `777.5%`) | **`207.3`** |
| `BR-SE` (`BRL`) | `CPFL_Azul_A4` | `670,621` (`100.0%`) | `722,181` (`107.7%`, `462.2%`) | `4,855.6` |
| `BR-SE` (`BRL`) | `CPFL_Verde_A4` | `758,014` (`113.0%`) | `721,363` (`95.2%`, `461.7%`) | `4,855.6` |
| `BR-SE` (`BRL`) | `CPFL_Azul_ACL50` | `335,310` (`50.0%`) | `361,091` (`107.7%`, `231.1%`) | `2,427.8` |
| `BR-SE` (`BRL`) | `top200_cliff_SE` | `670,621` (`100.0%`) | `171,379` (`25.6%`, `109.7%`) | `670,621.0` |
| `BR-SE` (`BRL`) | `Fix50+pwl_90_SE` | `760,768` (`113.4%`) | `396,870` (`52.2%`, `254.0%`) | `1,859.9` |
| `BR-SE` (`BRL`) | `Fix50+pwl_90_SIN` | **`676,501` (`100.9%`)** | `387,535` (`57.3%`, `248.0%`) | `787.4` (`1,413.8` at SIN pk) |
| `BR-NE` (`BRL`) | `Coelba_Azul_A4` | `809,562` (`100.0%`) | `959,981` (`118.6%`, `508.9%`) | `11,528.6` |
| `BR-NE` (`BRL`) | `Coelba_Azul_ACL50` | `404,781` (`50.0%`) | `479,990` (`118.6%`, `254.5%`) | `5,764.3` |
| `BR-NE` (`BRL`) | `top200_cliff_NE` | `809,562` (`100.0%`) | `1,661,893` (`205.3%`, `881.0%`) | `809,562.2` |
| `BR-NE` (`BRL`) | `Fix50+pwl_90_NE` | `562,453` (`69.5%`) | `455,868` (`81.0%`, `241.7%`) | `1,079.5` |
| `BR-NE` (`BRL`) | `Fix50+pwl_90_SIN` | **`816,661` (`100.9%`)** | `467,826` (`57.3%`, `248.0%`) | `0.0` (`1,706.8` at SIN pk) |

- **Notes:** `BR-NE`'s local peak (`t=7753`) sits at `SIN = 72,566 MW < q90_24_SIN = 75,058 MW` (hence `0.0 BRL` local `1hSpk`; `1,706.8 BRL` at true `SIN` peak `92,483 MW, t=477`). `AB` `r365` diagnostic: updating `q_90` alone (`11,181 → 11,477 MW`, `exc_sum 292,121 → 306,777 MW-h` = `1.05×` vs `2.18×` static) restores flat revenue to `CAD 77,289` (`102.7% R_ref`). In `BR-SE`, `8 MWh_th` TES shifts `100%` of electric load off all `762` `ponta` hours under both `CPFL Azul` and `Verde`, yielding identical dispatch.

## 5. `1.0 MW_th` Flat Dispatch Results (2025, Native Currencies)

### 5.1 Alberta (`AB_Edmonton`, `CAD`, `4.15 °C`)

`TIER_CAD95` gas = **`CAD 29.93/MWh_th`** (`incl GB VOM = 31.51`; `AECO 1.74/GJ + ATCO 0.207/GJ + CAD 95/t`). `NonTIER` = **`CAD 8.65/MWh_th`** (`+0.80/GJ` transport sensitivity = `12.21`).

| Gas Case | Tariff | Tech | LCOH (`CAD/MWh_th`) | OpSav (`CAD/yr`) | PB | Gas% | `e_MWh` | `Avg390` | `CC400_z0` | `CC400_all` | `SC550_z0` |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `TIER_CAD95` | `Rate_DTS_12CP` | `AE_C25_0.8/8` | 39.60 | 146,823 | `15.5y` | 0.0% | 3,575 | −29.0% | −36.5% | −27.1% | −12.6% |
| `TIER_CAD95` | `Rate_DTS_12CP` | `Hyb_90C` | 42.96 | 117,383 | `19.4y` | 8.9% | 4,136 | −8.9% | −18.0% | −6.8% | +9.5% |
| `TIER_CAD95` | `Rate_DTS_12CP` | `Hyb_WH40` | 35.50 | 182,751 | `12.5y` | 0.0% | 2,350 | −53.2% | −58.2% | −52.0% | −42.5% |
| `TIER_CAD95` | `Rate_DTS_12CP` | `Hyb_EB20/8` | 36.92 | 41,961 | `22.1y` | 30.0% | 6,288 | **+55.0%** | +37.8% | +58.2% | +78.2% |
| `TIER_CAD95` | `Fix50+pwl_90` | `Hyb_90C` | 44.07 | 107,645 | `21.2y` | 15.5% | 3,782 | −9.4% | −18.5% | −7.4% | +6.3% |
| `TIER_CAD95` | `Fix50+pwl_90` | `Hyb_WH40` | 38.68 | 154,907 | `14.7y` | 5.1% | 2,241 | −50.4% | −56.1% | −49.2% | −41.5% |
| `TIER_CAD95` | `Fix50+pwl_90` | `Hyb_EB20/8` | 33.08 | 75,596 | `12.3y` | 25.8% | 6,731 | **+59.5%** | +37.0% | +63.0% | **+78.7%** |
| `TIER_CAD95` | `Spot+OR` | `Hyb_WH40` | 32.91 | 205,465 | `11.1y` | 0.0% | 2,358 | −53.1% | −59.0% | −51.9% | −43.6% |
| `TIER_CAD95` | `Spot+OR` | `Hyb_EB20/8` | 28.11 | 119,123 | **`7.8y`** | 20.6% | 7,199 | **+63.7%** | +40.2% | +67.3% | **+85.0%** |
| `NonTIER` | `Fix50+pwl_90` | `Hyb_90C` | 37.70 | −22,902 | `neg` | 63.6% | 1,582 | −5.0% | −15.1% | −4.2% | −7.1% |
| `NonTIER` | `Fix50+pwl_90` | `Hyb_WH40` | 36.50 | −12,397 | `neg` | 29.3% | 1,668 | −37.5% | −43.4% | −36.7% | −33.2% |
| `NonTIER` | `Fix50+pwl_90` | `Hyb_EB20/8` | 22.80 | −20,763 | `neg` | 72.5% | 2,495 | +22.1% | −2.4% | +23.4% | +7.0% |
| `NonTIER` | `Spot+OR` | `Hyb_WH40` | 32.06 | 26,495 | `86.1y` | 24.8% | 1,775 | −39.9% | −46.1% | −39.0% | −35.2% |
| `NonTIER_+0.80GJ` | `Spot+OR` | `Hyb_WH40` | 32.63 | 52,616 | `43.3y` | 9.6% | 2,134 | −48.0% | −54.0% | −46.9% | −40.4% |

- **Calgary `TIER_CAD95` `Fix50+pwl_90`:** `Hyb_90C` `LCOH 43.98` (`Gas 14.8%`, `Avg390 −9.7%` vs Edmonton `44.07`, `−9.4%`); `Hyb_75C` `44.44` (`16.4%`, `−7.1%`). Full `AE_90C_1.6/12` `LCOH` stays `CAD 41.19–51.21` (`15.9–34.5y`, `−7.0% to −6.7% Avg390`, `+11.4% to +12.8% SC550_z0`).

### 5.2 Brazil `BR-SE` (`BRL`, São Paulo `20.25 °C`) & `BR-NE` (`BRL`, Fortaleza `26.99 °C`)

Primary gas: `USD 11.32/MMBtu` = **`R$ 266.35/MWh_th`** (`incl GB VOM = 272.64`). Policy target sensitivity: `USD 7.00/MMBtu` = **`R$ 164.70/MWh_th`** (`incl VOM = 171.00`).

| Grid | Gas Case | Tariff | Tech | LCOH (`BRL/MWh_th`) | OpSav (`BRL/yr`) | PB | Gas% | `e_MWh` | `MCTI46` | `SR_dTh` | `WV400` | `WV400_noCF` |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `BR-SE` | `USD11.32` | `CPFL_Azul/Verde` | `Hyb_90C` | 255.13 | 1,023,167 | `8.9y` | 0.0% | 3,811 | −91.0% | −98.9% | −65.5% | −34.9% |
| `BR-SE` | `USD11.32` | `CPFL_Azul/Verde` | `Hyb_WH40` | 198.74 | 1,517,127 | `6.0y` | 0.0% | 2,341 | −94.5% | −99.3% | −78.7% | −60.4% |
| `BR-SE` | `USD11.32` | `CPFL_Azul/Verde` | `Hyb_EB20/8` | 295.50 | 156,599 | `23.7y` | 64.6% | 3,181 | −27.9% | −34.5% | −9.3% | +9.0% |
| `BR-SE` | `USD11.32` | `CPFL_Azul_ACL50` | `Hyb_EB20/8` | 251.88 | 538,759 | `6.9y` | 50.7% | 4,452 | −38.8% | −48.0% | −19.9% | +10.0% |
| `BR-SE` | `USD11.32` | `Fix50+pwl_90_SE` | `Hyb_90C` | 225.03 | 1,286,808 | `7.1y` | 0.1% | 3,814 | −91.0% | −98.9% | −67.1% | −35.2% |
| `BR-SE` | `USD11.32` | `Fix50+pwl_90_SE` | `Hyb_WH40` | 194.55 | 1,553,851 | `5.9y` | 0.0% | 2,347 | −94.5% | −99.3% | −79.9% | −60.6% |
| `BR-SE` | `USD11.32` | `Fix50+pwl_90_SE` | `Hyb_EB20/8` | 238.05 | 659,862 | **`5.6y`** | 37.6% | 5,639 | −49.1% | −60.8% | −22.8% | **+20.3%** |
| `BR-SE` | `USD11.32` | `PLDpx+pwl_90_SE` | `Hyb_EB20/8` | 255.26 | 509,080 | `7.3y` | 37.6% | 5,631 | −49.2% | −60.8% | −21.4% | +21.2% |
| `BR-SE` | `USD7.00` | `Fix50+pwl_90_SE` | `Hyb_EB20/8` | 189.27 | 196,740 | `18.9y` | 54.3% | 4,138 | −36.0% | −44.5% | −21.5% | +6.4% |
| `BR-NE` | `USD11.32` | `Coelba_Azul_A4` | `Hyb_90C` | 214.68 | 1,377,477 | `6.6y` | 0.0% | 3,505 | −91.8% | −99.7% | −88.8% | −43.7% |
| `BR-NE` | `USD11.32` | `Coelba_Azul_A4` | `Hyb_WH40` | 180.13 | 1,680,139 | `5.4y` | 0.0% | 2,339 | −94.5% | −99.8% | −92.3% | −62.5% |
| `BR-NE` | `USD11.32` | `Coelba_Azul_A4` | `Hyb_EB20/8` | 269.28 | 386,329 | `9.6y` | 44.4% | 4,989 | −43.9% | −55.1% | −39.7% | +17.9% |
| `BR-NE` | `USD11.32` | `Coelba_Azul_ACL50` | `Hyb_EB20/8` | 210.09 | 904,813 | `4.1y` | 28.2% | 6,470 | −56.6% | −71.2% | −54.6% | +18.8% |
| `BR-NE` | `USD11.32` | `Fix50+pwl_90_NE` | `Hyb_90C` | 199.54 | 1,510,133 | `6.0y` | 0.9% | 3,485 | −90.9% | −98.8% | −90.7% | −45.9% |
| `BR-NE` | `USD11.32` | `Fix50+pwl_90_NE` | `Hyb_WH40` | 185.96 | 1,629,046 | `5.6y` | 0.5% | 2,336 | −94.0% | −99.2% | −93.5% | −63.7% |
| `BR-NE` | `USD11.32` | `Fix50+pwl_90_NE` | `Hyb_EB20/8` | 186.42 | 1,112,140 | **`3.3y`** | 21.2% | 7,133 | −62.0% | −78.1% | **−64.5%** | **+18.4%** |
| `BR-NE` | `USD11.32` | `PLDpx+pwl_90_NE` | `Hyb_EB20/8` | 218.68 | 829,575 | `4.5y` | 21.2% | 7,087 | −62.1% | −78.1% | −62.5% | +24.8% |
| `BR-NE` | `USD11.32` | `CMO_raw_spot` | `Hyb_EB20/8` | 138.39 | 1,532,885 | **`2.4y`** | 20.3% | 7,216 | −62.8% | −79.1% | −63.4% | +19.0% |
| `BR-NE` | `USD7.00` | `Fix50+pwl_90_NE` | `Hyb_EB20/8` | 157.60 | 474,206 | **`7.8y`** | 33.3% | 6,046 | −52.5% | −66.1% | −55.3% | +8.3% |

*(Full `AE_C25_0.8/8`, `AE_90C_1.6/12`, `Hyb_75C`, and `PLDpx+pwl_90` rows are printed in `/tmp/rgw_heat/br_nz_ab/run_output.txt`; `BR` `COFF` credit reflects curtailment coincidence, not guaranteed project-level additionality or PPA settlement.)*

## 6. `COP_be`, E-Boiler Price Thresholds, Scaling & Solver Audit

- **`COP_be = CI_el / 224`:**
  - `AB`: `AvgCI=390 → 1.74` | `CCGT_400 → 1.79` | `SCGT_550 → 2.46` (`Edmonton COP90 = 1.96`, `COP75 = 1.89`).
  - `BR`: `MCTI=46.1 → 0.21` | `SR_SIN=6.7 → 0.03` | `WV400 → 1.79` (`São Paulo COP90 = 2.32`, `Fortaleza COP90 = 2.52` — both clear `1.79` even on 100% gas-thermal water value!).
- **E-boiler `P_e ≤ 0.99 × P_g_th` hours (`2025`, energy-only ex-network):**
  - `AB (TIER 95)`: `P_e_thr = CAD 29.63` vs mean `47.01` → **`5,292` h (`60.4%`)**.
  - `AB (NonTIER)`: `P_e_thr = CAD 8.57` vs mean `47.01` → **`1,440` h (`16.4%`)**.
  - `BR-SE (CMO / PLDpx)`: `P_e_thr = R$ 263.69` vs mean `215.88 / 225.82` → **`4,408` h (`50.3%`)**.
  - `BR-NE (CMO / PLDpx)`: `P_e_thr = R$ 263.69` vs mean `150.54 / 173.29` → **`5,856` h (`66.8%`)**.
- **Scaling & curtailment headroom (`10 / 100 / 1,000 MW_e`):**
  - `AB` (`713` `$0/MWh` h, `8.1%`): `0.007 / 0.071 / 0.713 TWh/yr` ceiling (note `AB` `$0` hours may include must-run oil-sands gas cogeneration, not exclusively curtailed VRE).
  - `BR-NE` (`29.008 TWh/yr` `COFF`): `0.069 TWh (sat 97%)` / `0.650 TWh (89%)` / **`5.526 TWh (69%)`** (`0.24% / 2.24% / 19.05%` of `NE` curtailment).
  - `BR-SE` (`5.057 TWh/yr` `COFF`): `0.030 TWh (96%)` / `0.278 TWh (88%)` / **`2.236 TWh (60%)`** (`0.58% / 5.50% / 44.22%` of `SE` curtailment).
  - `BR-SIN` (`34.519 TWh/yr` `COFF`): `0.069 TWh (97%)` / `0.662 TWh (90%)` / **`5.707 TWh (71%)`** (`0.20% / 1.92% / 16.53%` of `SIN` curtailment).
- **Solver & anti-cycling verification (`HiGHS`, valid causality bounds `c_t ≤ η_t e_t`, `d_t ≤ D_t`):**
  - `AB Spot+OR` (`713` floor bins): `LP = 69,128.95`, `MILP = 69,128.95`, `diff = +0.00`, `max_sim = 0.0e+00`, `d_at_fl = 0.0e+00`.
  - `BR-SE CMO_raw` (`816` floor bins `≤ 0.01`): `LP = 660,987.16`, `MILP = 660,987.15`, `diff = −0.00`, `max_sim = 0.0e+00`, `d_at_fl = 7.1e-01`.
  - `BR-NE CMO_raw` (`1,312` floor bins `≤ 0.01`): `LP = 352,178.33`, `MILP = 352,178.26`, `diff = −0.08`, `max_sim = 0.0e+00`, `d_at_fl = 2.7e+01` (MILP allows discharging on tiny `0 < CMO ≤ 0.01` hours blocked by LP `floor_mask`, saving `BRL 0.08`).
  - **Global audit:** `max_rebill_err = {'CAD': 0.0, 'BRL': 0.0}`, `max_sim = 0.0e+00`, `max_hb = 9.9e-15`, `max_sb = 1.9e-13`, `total_lazy_MILP_cuts = 0`.

## 7. Key Caveats & Limitations

- `BR` uses `ONS` `CMO` (unclamped marginal operating cost) rather than `CCEE` settled `PLD`, mitigated by the `PLD_proxy` floor/cap sensitivity; `2025-05-16` (`24 h`) and four `2024` days (`96 h`) were forward-filled (`t−24`).
- `BR` `ONS` `COFF` counts constrained-off generation across `ENE` (energy surplus), `CNF` (external/reliability), and `REL` (local transmission constraints); an industrial load located in one node cannot absorb all `REL`/`CNF` curtailment without local grid headroom.
- `BR` `MME`/`MBC` `USD 11.32/MMBtu` is a national average industrial gas price; state-level `Comgás`/`Naturgy`/`Bahiagás` tariffs vary by volume tier and load factor. Brazil's enacted `SBCE` carbon market did not yet impose a 2025 compliance price on industrial gas boilers.
- `AB` `Rate DTS 12CP` uses hourly `AIL` as a proxy for AESO's 15-minute coincident peak interval; `TIER` assumes marginal `CAD 95/t` compliance exposure (facilities below benchmarks or opting out after April 1, 2025 face lower or zero marginal carbon cost). `AB` lacks zero-auth 2025 hourly fuel-mix data (`open.alberta.ca` Cloudflare-gated), so marginal emissions are bracketed parametrically rather than estimated hourly.
