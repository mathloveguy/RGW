# U.S. non-PJM industrial heat-pump & thermal-storage audit: `NYISO` & `MISO` (+ `SWPP` `EIA-930` context)

**P5 · Real 2025 `NYISO` (`mis.nyiso.com`) & `MISO` (`docs.misoenergy.org`) wholesale LBMP/LMPs, `EPA CAMPD` 2025 hourly CEMS (`NY`, `MN+IA`, `IN`), `EIA-930 2025` (`NYIS`, `MISO`, `SWPP`), `Open-Meteo ERA5` temperatures, and published 2025 U.S. utility tariffs (`ConEd SC-9`, `National Grid SC-3A` indicative, `Xcel Energy MN A14`, `Ameren Illinois Rider TS DS-3/DS-6` + `DS-1` counterfactual, `NYISO ICAP`, `MISO PRA`).** All monetary figures are **USD**; **zero PJM data used**.

> **SPP (`portal.spp.org`) access note:** Automated fetches to `portal.spp.org` (HTML portal and `file-browser-api`, IPv4 and default) timed out `3/3` with zero bypass attempted. Per scope instructions, primary wind-belt LMP auditing shifted to **`MISO`** (`docs.misoenergy.org/marketreports/`, zero-auth HTTP 200, matching [`miso_prices.py`](miso_prices.py)), supplemented by public-domain **`EIA-930 2025` `SWPP`** generation context (**`110.45 / 299.48 TWh = 36.9%` wind** — highest wind share among major U.S. BAs; OK `$3.89/Mcf`, KS `$6.78/Mcf` industrial gas; no fabricated hourly LMPs).

Four decisive empirical findings emerge:

1. **Node-vs-hub siting splits `MISO` like `ERCOT HB_WEST` vs `HB_HOUSTON` — while `NYISO` stays CO₂-positive on all-electric `0.8/8` even upstate.**
   - In **`MISO` 2025 RT final LMPs**, wind-belt pockets **`MDU.BEPC` (ND, `894 hrs ≤ $0` = `10.21%`, min `−$168.46`)**, **`MEC.ALTW` (IA, `601 hrs` = `6.86%`)**, and **`OTP.BEPC1` (`530 hrs` = `6.05%`)** cut price-gated `CP0_chg` by **`−4.73%`**, **`−2.41%`**, and **`−1.62%`** on `rt_only` (`0.8/8`, `Const 2.5`; **`−9.36%` / `−5.25%`** at `1.6/8`, **`−11.70%` / `−6.60%`** at `1.6/12/96%`), while pure uncurtailed CEMS stays positive everywhere (`+2.06%` to `+3.68%`). On the same grid, hub averaging hides the wind pocket: **`MINN.HUB` (`1.20% ≤ $0`, `CP0_chg +2.22%`)**, **`ILLINOIS.HUB` (`1.27%`, `+0.91%`)**, **`ARKANSAS.HUB` (`0.54%`, `+3.08%`)**, **`LOUISIANA.HUB` (`0.05%`, `+3.63%`)**, and **`INDIANA.HUB` (`0.00%`, `+2.06%`)** stay strictly positive.
   - Because neither `MISO` nor `NYISO` publishes an open 2025 unit-level curtailment CSV, **explicit parametric fleet-scaling bounds** replace unverified telemetry: if median curtailment during `≤ $0` is `≥ 1,000 MW`, `MDU.BEPC` (`−4.73%`) and `MEC.ALTW` (`−2.41%`) hold through `1,000 MW`; if only `250 MW`, both flip positive at `1,000 MW` (`+1.42%` / `+1.83%`).
   - In **`NYISO` 2025 RT** (`AvgCI_dom = 234.8 kg/MWh`, `0%` coal), negative prices are far rarer (`NORTH`: `75` hrs / `1,073` 5-min ticks = `1.00%`; `CENTRL`: `27` hrs; `GENESE`: `14`; `WEST`: `9`; `N.Y.C.`: `1` hr / `44` ticks), keeping `0.8/8` `rt_only` positive across every zone (`CEMS +0.84% to +1.20%`, `CP0_chg +0.42% to +1.10%`); only `1.6/12/96%` in `NORTH` edges negative (`−0.50%`).
2. **Real U.S. utility demand charges devastate savings — and `Ameren Illinois DS-3 Rider TS` proves interval `12CP` coincident-peak transmission billing works in practice.**
   - **Con Edison `SC-9 Rate I` Low Tension (`$44.05/$34.50/kW-mo`)** cuts NYC all-electric savings **`92.4%`** (`$199,592 → $15,244/yr` const, `49.2–99.7 yr` PB; `$42,489` vs **`$249,124/yr`, `2.2–3.5 yr` PB** NYC `90 °C` ERA5). Switching to **`nyc_icap_1cp_40h`** (`$8.12/kW-mo` **Q1 2025** spot avg — conservative lower bound vs `~$132/kW-yr ≈ $11/kW-mo` 2025/26 Capability Year Zone J avg) delivers `$91.9k–$92.8k/yr` (`5.9–9.4 yr` ERA5).
   - **Xcel Energy MN `Rate A14` (`$16.49/$11.90/kW-mo`, `50%` 11-mo ratchet)** slashes `MEC.ALTW` savings **`82.1%`** (`$108,180 → $19,335/yr` const) and wipes out **`98.8%`** of its wind-belt CO₂ cut (`CP0_chg −2.41% → −0.03%`). Note `r = 50%` matches `r = 0%` identically on this flat `1.0 MW_th` load because monthly peaks stay above `50%` of the annual max.
   - **Real-world reform — `Ameren Illinois Rider TS` (`DS-3/DS-6`, `150–1,000 kW`):** Per the 23rd (Jan 2025) & 24th (Jun 2025) Informational Sheets (`$0.30452/$0.30070/kW-day`, `$110.33/kW-yr`), moving from non-coincident monthly peak `ameren_ds3_ncp` to actual interval-metered `ameren_ds3_12cp4h` (`TSCi = TSDi × Days_mo` on each month's top-4 system-peak hours = `48 h/yr` alert window) **nearly quadruples** `MEC.ALTW` savings (`$23,076 → $90,922/yr`, **`3.94×`**; `ILLINOIS.HUB` `$21,247 → $86,482/yr`, **`4.07×`**; `MEC.ALTW` `MSP 90 °C` `$35,226 → $103,985/yr`, **`2.95×`**, `4.6–6.4 yr`) and preserves **`95.4%`** of `MEC.ALTW`'s negative-price cut (`CP0_chg −0.02% → −2.30%` const; `−0.51% → −0.89%` `MSP 90 °C`). (`ds1_vol_cf*`, `2.272/2.264 ¢/kWh`, is shown strictly as a `DS-1` *Residential* volumetric counterfactual — NOT applicable to `DS-3` accounts.) **`MISO 2025/26 PRA` (`$666.50/MW-day` summer, `60h` alert)** holds `98–99%` of `MDU.BEPC`/`MEC.ALTW` cuts (`−4.65% / −2.38%`, **`$76.5k/yr`, `6.3–8.6 yr` MSP `90 °C`**).
3. **Hybrid gas-boiler electrification (`90 °C` ERA5) produces an extreme intra-U.S. `COP_be` divide: `NYISO` cuts CO₂ across `AvgCI`, `CEMS chg`, `dNL` & `CP0_chg`, while `MISO` replicates `VIC1` / `PL`.**
   - **`NYISO`** (EIA 2025 NY industrial gas **`$11.96/Mcf` = `$48.60/MWh_th`**, `$425,745/yr`; `NY CEMS mean_CI = 443.9`, `chg = 414.2 kg/MWh` → `COP_be = 1.99 / 1.85 < COP90 = 2.025–2.134`): under `top200_nl`, `N.Y.C.`, `NORTH`, and `WEST` save **`$167.4k–$249.2k/yr` (`3.9–13.8 yr` PB)** and cut `AvgCI −44.9% to −47.5%`, `CEMS chg −7.2% to −11.4%`, `dNL −25.4% to −27.9%`, and `CP0_chg −8.3% to −11.4%` — only **`cems_lvl` (`506.6 kg/MWh`, `COP_be = 2.27`) flips `+4.1% to +11.2%`**. `ConEd SC-9 LT` kills NYC hybrid savings (`$4,014/yr`, `83.9%` gas, `249–576 yr` PB).
   - **`MISO`** (cheap gas: `MN $6.63`, `IL $7.00`, `IN $5.66/Mcf` = `$23–$28/MWh_th`; coal+gas CEMS `729.0–770.5 kg/MWh` mean, `663.4–706.9` `chg` → `COP_be = 2.97–3.16 chg / 3.24–3.46 lvl / 3.26–3.45 mean_CI >> COP90 = 2.05–2.14`): under `top200_nl`, all four zones save **`$75.9k–$155.7k/yr` (`6.3–30.5 yr` PB)** yet **raise `CEMS chg` `+47.3% to +54.3%`, `cems_lvl` `+59.5% to +69.4%`, `dNL` `+17.2% to +21.4%`, and `CP0_chg` `+25.0% to +51.2%`**! Under `xcel_r50`, `INDIANA.HUB` stays `100%` gas (`$0` saved).
4. **Negative-price LP vs exact HiGHS MILP disclosure:** On `MDU.BEPC` (`894 ≤ $0` hrs, min `−$168.46`), the no-discharge guard LP (`$60,563.82`) is **`+$232.53` (`0.38%`) conservative** vs exact HiGHS MILP (`$60,331.28`, `83.5 MWh_th` legal non-simultaneous discharge during less-negative hours); `MEC.ALTW` differs by `+$65.30` (`35.9 MWh_th`), `NYISO NORTH` by `+$11.71` (`5.0 MWh_th`).

All figures are AI-checked modeled LP/MILP dispatches on a synthetic flat `1.0 MW_th` process load using public historical 2024–2025 market/CEMS/weather data and published/indicative tariffs (no metered site bills, vendor quotes, human expert review, or realized emissions reductions; **zero PJM data used**).

---

## 1. Data sources, SHA-256 verification, clock alignment & measured CEMS

| Dataset | Source & coverage | Size (bytes) | SHA-256 (prefix) | Verification |
|---|---|---:|---|---|
| `EIA930_BALANCE_2025_{Jan_Jun,Jul_Dec}.csv` | EIA Grid Monitor (`NYIS`, `MISO`, `SWPP`, UTC end−1h → EST) | `47.57M` / `48.26M` | `fac4bb991dfa` / `1146158b9724` | **Exact match** to [`observed_inputs.csv`](observed_inputs.csv); `MISO` `0` missing (excl. blank `oil`), `SWPP` `1` hr, `NYIS` `6` hrs |
| `emissions-hourly-2025-{ny,mn,ia,in}.csv` | EPA CAMPD bulk hourly CEMS (`LST`; **`MN+IA` shifted `+1 h` CST→EST**) | `442.2M / 100.4M / 90.4M / 277.8M` | `a2d0cfba9466 / 07bd02ed5883 / 7f66df5cd4eb / 5e2ef0e1dc28` | **Exact match** to [`observed_inputs.csv`](observed_inputs.csv); `8,760` hrs each |
| `NYISO` 2025 & 2024 zips | `mis.nyiso.com/public/csv/` (`damlbmp` 25/24, `realtime` 5-min time-weighted, `rtfuelmix`, `pal`) | 60 monthly zips | `ee55a5be`, `a9dad65e`, `14f1989c`, `9168659a`, `340bc74d` | Explicit EST/EDT + `2025-11-02` fold; `8,760/8,760` hrs (`2` missing RT hrs `2025-05-27 21–22 EST` → DA fallback) |
| `MISO` `miso_hubs_2025.csv` / `miso_rt_hubs_2025.csv` | `docs.misoenergy.org/marketreports/` (`da_expost_lmp` & `rt_lmp_final`, 366 days EST) | `420,561` / `818,664` | `dd2a1e039820` / `a669d17a2aea` | Exact `8,760` EST hrs × `7` hubs (`DA`) and `13` hubs/loadzones (`RT`); `0` NaNs |
| Open-Meteo ERA5 (7 cities) | NYC, Buffalo, Massena, Minneapolis, Chicago, Indianapolis, New Orleans (`UTC → EST`) | `211–212 kB` ea. | `ccd8d908`, `4c7c1083`, `d5e1acb0`, `cbbfa0fe`, `9a722dc7`, `d479e564`, `55c21c58` | `8,760` hrs each; `0` NaNs |

**Measured 2025 EPA CAMPD CEMS & `EIA-930` / `NYISO` mix:**
- **CEMS (`kg-CO₂/MWh` gross):** `NY` (`211` units, `67.37 TWh`): `mean_CI = 443.9`, `chg = 414.2`, `lvl = 506.6`. `MN+IA` (`97` units, `52.98 TWh`, CST→EST): `mean_CI = 770.5`, `chg = 663.4`, `lvl = 723.9`. `IN` (`106` units, `89.52 TWh`): `mean_CI = 729.0`, `chg = 706.9`, `lvl = 773.2`.
- **`EIA-930` 2025 (`TWh`):** `NYIS` `dem 151.55` (`wind 7.05 [4.7%], gas 70.25, nuc 27.93, hyd 24.09, coal 0.00`); `MISO` `dem 663.83` (`wind 98.95 [14.9%], sol 29.75, coal 192.10, gas 233.22, nuc 91.68, hyd 9.88`; `AvgCI = 420.7 kg/MWh` using `950/400/750` net EFs); **`SWPP` context `dem 299.48` (`wind 110.45 [36.9%], sol 2.35, coal 87.70, gas 75.95, nuc 16.24, hyd 8.83`)**.
- **`NYISO` `rtfuelmix` (`133.16 TWh`, `AvgCI_dom = 234.8 kg/MWh`) & `pal` (`151.59 TWh`):** `Dual Fuel 36.67 + NatGas 33.41 = 70.08 TWh`, `Nuclear 28.49`, `Hydro 24.25`, `Wind 7.12`, `Other Ren 3.02`, `Other Fossil 0.20`.
- **Gas boiler baseline (EPA `53.06 kg CO₂/MMBtu_HHV`, `1.037 MMBtu/Mcf`, `η_HHV = 0.81 = 0.90 LHV` → `223.52 kg-CO₂/MWh_th`, `1,958.0 t/yr`):** EIA 2025 industrial gas: `NY $11.96/Mcf` (`$48.60/MWh_th`, `$425,745/yr`), `IL $7.00` (`$28.44`), `KS $6.78` (`$27.54`), `MN $6.63` (`$26.93`), `IN $5.66` (`$22.99`), `OK $3.89` (`$15.79`).

---

## 2. Wholesale 2025 RT energy-only dispatch & parametric scaling (`0.8 MW / 8 MWh`, `95%` RTE, `Const 2.5`)

| RTO / Zone or Node | Mean RT (`$/MWh`) | `≤ $0` hrs (`%`, min `$`) | `DA` mean (`≤ $0`) | Saved (`$ / %`) | `AvgCI` | `CEMS chg / lvl` | `dNL` | `CP0_chg` | `CP0_nl` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `NYISO` **`NORTH`** | `$56.51` | `75` (`0.86%`; 5m `1.00%`) | `$56.82` (`0`) | `$47,090` (`23.8%`) | `−0.41%` | `+1.12% / +1.15%` | `+5.33%` | `+0.42%` | `+4.57%` |
| `NYISO` `CENTRL` | `$56.23` | `27` (`0.31%`; 5m `0.37%`) | `$56.27` (`7`) | `$44,354` (`22.5%`) | `−0.41%` | `+1.06% / +1.09%` | `+5.42%` | `+0.75%` | `+5.28%` |
| `NYISO` `GENESE` | `$54.04` | `14` (`0.16%`; 5m `0.28%`) | `$54.34` (`0`) | `$42,614` (`22.5%`) | `−0.42%` | `+1.11% / +1.12%` | `+5.45%` | `+0.96%` | `+5.30%` |
| `NYISO` `WEST` | `$51.72` | `9` (`0.10%`; 5m `0.22%`) | `$52.88` (`0`) | `$41,648` (`23.0%`) | `−0.33%` | `+1.20% / +1.21%` | `+5.21%` | `+1.10%` | `+5.12%` |
| `NYISO` **`N.Y.C.`** | `$67.03` | `1` (`0.01%`; 5m `0.04%`) | `$65.41` (`0`) | `$55,198` (`23.5%`) | `−0.34%` | `+0.84% / +1.07%` | `+5.42%` | `+0.83%` | `+5.41%` |
| `MISO` **`MDU.BEPC`** | `$35.45` | **`894` (`10.21%`, `−$168.46`)** | node-only | **`$63,657` (`51.2%`)** | `+0.47%` | `+3.26% / +2.62%` | `+5.34%` | **`−4.73%`** | **`−2.60%`** |
| `MISO` **`MEC.ALTW`** | `$31.82` | **`601` (`6.86%`, `−$31.82`)** | node-only | **`$46,963` (`42.1%`)** | `−0.21%` | `+3.15% / +2.63%` | `+5.96%` | **`−2.41%`** | `+0.15%` |
| `MISO` `OTP.BEPC1` | `$42.79` | `530` (`6.05%`, `−$144.38`) | node-only | `$66,196` (`44.2%`) | `+0.82%` | `+3.40% / +2.68%` | `+6.10%` | `−1.62%` | `+0.93%` |
| `MISO` `ALTW.ALTW` | `$33.48` | `272` (`3.11%`, `−$24.24`) | node-only | `$43,245` (`36.9%`) | `−0.51%` | `+3.05% / +2.69%` | `+6.58%` | `+0.55%` | `+3.87%` |
| `MISO` `MINN.HUB` | `$40.19` | `105` (`1.20%`, `−$23.34`) | `$41.16` (`14`) | `$48,919` (`34.7%`) | `+0.32%` | `+3.33% / +2.76%` | `+6.85%` | `+2.22%` | `+5.59%` |
| `MISO` `ILLINOIS.HUB`† | `$37.35` | `111` (`1.27%`, `−$23.74`) | `$38.71` (`7`) | `$42,490` (`32.5%`) | `−0.40%` | `+2.07% / +2.69%` | `+7.25%` | `+0.91%` | `+6.02%` |
| `MISO` `ARKANSAS.HUB`‡ | `$32.47` | `47` (`0.54%`, `−$210.13`) | `$33.44` (`0`) | `$28,558` (`25.1%`) | `+0.08%` | `+3.60% / +2.67%` | `+6.06%` | `+3.08%` | `+5.59%` |
| `MISO` `LOUISIANA.HUB`‡ | `$40.07` | `4` (`0.05%`, `−$29.20`) | `$38.56` (`0`) | `$43,340` (`30.9%`) | `+0.63%` | `+3.68% / +2.66%` | `+6.63%` | `+3.63%` | `+6.58%` |
| `MISO` **`INDIANA.HUB`** | `$42.85` | **`0` (`0.00%`, `+$4.11`)** | `$43.73` (`0`) | `$43,496` (`29.0%`) | `+0.07%` | `+2.06% / +2.72%` | `+7.59%` | `+2.06%` | `+7.59%` |

*CEMS proxy footprint note: †`ILLINOIS.HUB` uses `IN` CEMS (`729.0 kg/MWh` mean) as proxy; ‡MISO South `ARKANSAS.HUB` and `LOUISIANA.HUB` use `MN+IA` coal-heavy CEMS (`770.5 kg/MWh` mean) as proxy — NOT MISO South gas-fleet measurements (shown for negative-price hub comparison only).*

- **Parametric fleet-scaling bounds (`10 / 100 / 1,000 MW`, NO open curtailment CSV):** `MDU.BEPC` `med=250 MW`: `−4.73% / −4.73% / +1.42%` (`1,000–2,000 MW`: `−4.73%`); `MEC.ALTW` `med=250 MW`: `−2.41% / −2.41% / +1.83%` (`1,000–2,000 MW`: `−2.41%`); `NYISO NORTH` `med=100/500 MW`: `+0.42% / +0.42% / +1.05%` (`+0.77%`).
- **Oversizing (`1.6/8`, `0.8/12/96%`, `1.6/12/96%`):** `MDU.BEPC` `CP0_chg −9.36% / −5.56% / −11.70%` (`$73.6k / $69.0k / $82.4k`); `MEC.ALTW` `−5.25% / −2.79% / −6.60%`; `NYISO NORTH` `+0.10% / +0.21% / −0.50%`.
- **`NYISO` `2024 → 2025` DA check (`0.8/8`):** `NORTH` mean `$32.73 → $56.82` (`+73.6%`), saved `$16,301 → $29,288` (`+79.7%`); `WEST` `$32.65 → $52.88` (`+62.0%`), saved `$15,454 → $26,641` (`+72.4%`); `N.Y.C.` `$39.44 → $65.41` (`+65.8%`), saved `$20,786 → $35,807` (`+72.3%`).
- **Self-checks:** `gap ≤ 5.8e-11`, `max_sim = 0.0e+00`, direct re-billing `err = $0.000` on every tariff.

---

## 3. Published 2025 U.S. utility tariffs vs `top200_nl` / `1CP` / `Ameren DS-3 12CP` (`USD`)

P5 CAPEX: incremental HP `$350 / $550 / $1,120 / kW_th` + `8 MWh` TES at `$50/kWh_th` (`$400k`), `7% / 15 yr`. (`*` = indicative `SC-3A` midpoint or `DS-1` Residential volumetric counterfactual `ds1_vol_cf*`, NOT applicable to `DS-3` `150–1,000 kW` accounts.)

| Zone / COP / Tariff (`0.8 MW / 8 MWh`) | `Bill0` (`$`) | `Bill1` (`$`) | Saved (`$ / %`) | Peak (`MW`) | `CEMS chg` | `dNL` | `CP0_chg` | Payback (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `N.Y.C.` `Const 2.5` `coned_sc9_lt` | `469,728` | `454,484` | `15,244` (`3.2%`) | `0.45` | `+0.34%` | `+0.91%` | `+0.33%` | `49.2–99.7` |
| `N.Y.C.` `Const 2.5` `coned_sc9_ht` | `405,248` | `386,311` | `18,937` (`4.7%`) | `0.50` | `+0.40%` | `+1.34%` | `+0.40%` | `39.6–80.3` |
| `N.Y.C.` `Const 2.5` `nyc_icap_1cp_40h` | `327,824` | `234,982` | `92,842` (`28.3%`) | `0.80` | `+0.77%` | `+5.32%` | `+0.76%` | `8.1–16.4` |
| **`N.Y.C.` `Const 2.5` `coned_lt_top200`** | `469,728` | `270,136` | **`199,592` (`42.5%`)** | `0.80` | `+0.76%` | `+5.29%` | `+0.75%` | **`3.8–7.6`** |
| `N.Y.C.` `NYC 90 °C` (`COP 2.134`) `coned_sc9_lt` | `591,126` | `548,636` | `42,489` (`7.2%`) | `0.62` | `+0.28%` | `+0.87%` | `+0.28%` | `12.8–20.3` |
| **`N.Y.C.` `NYC 90 °C` `coned_lt_top200`** | `591,126` | `342,002` | **`249,124` (`42.1%`)** | `0.80` | `+0.88%` | `+4.57%` | `+0.87%` | **`2.2–3.5`** |
| `NORTH` `Massena 90 °C` (`COP 2.025`) `ngrid_sc3a_prim*` | `352,489` | `319,819` | `32,670` (`9.3%`) | `0.78` | `+0.41%` | `+2.08%` | `+0.24%` | `15.6–22.9` |
| `NORTH` `Massena 90 °C` `ngrid_top200` | `352,489` | `227,004` | `125,486` (`35.6%`) | `0.80` | `+0.89%` | `+4.16%` | `+0.49%` | `4.1–6.0` |
| `WEST` `Buffalo 90 °C` (`COP 2.066`) `ngrid_top200` | `319,179` | `202,478` | `116,701` (`36.6%`) | `0.80` | `+1.00%` | `+4.25%` | `+0.93%` | `4.6–7.3` |
| `MDU.BEPC` `Const 2.5` `xcel_a14_r50` / `r0` | `188,685` | `157,707` | `30,979` (`16.4%`) | `0.52` | `+1.26%` | `+2.99%` | `−0.95%` | `24.2–49.1` |
| **`MDU.BEPC` `Const 2.5` `xcel_top200`** | `188,685` | `63,939` | **`124,746` (`66.1%`)** | `0.80` | `+3.29%` | `+5.32%` | **`−4.66%`** | **`6.0–12.2`** |
| `MDU.BEPC` `Const 2.5` `miso_pra_cp_60h` | `148,748` | `60,869` | `87,880` (`59.1%`) | `0.80` | `+3.30%` | `+5.33%` | `−4.65%` | `8.5–17.3` |
| `MEC.ALTW` `Const 2.5` `xcel_a14_r50` / `r0` | `175,969` | `156,634` | `19,335` (`11.0%`) | `0.47` | `+0.96%` | `+2.82%` | `−0.03%` | `38.8–78.6` |
| `MEC.ALTW` `Const 2.5` `xcel_static_r50` | `231,430` | `231,430` | `0` (`0.0%`) | `0.40` | `0.00%` | `0.00%` | `0.00%` | `∞` |
| `MEC.ALTW` `Const 2.5` `ameren_ds3_ncp` | `155,637` | `132,561` | `23,076` (`14.8%`) | `0.54` | `+1.39%` | `+3.58%` | `−0.02%` | `32.5–65.9` |
| **`MEC.ALTW` `Const 2.5` `ameren_ds3_12cp4h`** | `155,637` | `64,715` | **`90,922` (`58.4%`)** | `0.80` | `+3.18%` | `+5.94%` | **`−2.30%`** | **`8.2–16.7`** |
| `MEC.ALTW` `Const 2.5` `ds1_vol_cf*` | `190,951` | `145,806` | `45,145` (`23.6%`) | `0.80` | `+3.05%` | `+5.82%` | `−2.54%` | `16.6–33.7` |
| **`MEC.ALTW` `MSP 90 °C` (`COP 2.050`) `xcel_top200`** | `227,158` | `90,497` | **`136,660` (`60.2%`)** | `0.80` | `+2.63%` | `+5.28%` | `−0.97%` | **`3.5–4.8`** |
| `MEC.ALTW` `MSP 90 °C` `ameren_ds3_ncp` / `12cp4h` | `199.4k` / `190.3k` | `164.1k` / `86.4k` | `35,226` / **`103,985`** | `0.73` / `0.80` | `+1.05%` / `+2.63%` | `+3.27%` / `+5.30%` | `−0.51%` / **`−0.89%`** | `13.7–18.8` / **`4.6–6.4`** |
| `MEC.ALTW` `MSP 90 °C` `miso_pra_cp_60h` | `162,868` | `86,393` | `76,475` (`47.0%`) | `0.80` | `+2.64%` | `+5.30%` | `−0.96%` | `6.3–8.6` |
| `ILLINOIS.HUB` `Const 2.5` `ds3_ncp` / `12cp4h` / `ds1*` | `175.0k / 175.0k / 210.3k` | `153.8k / 88.5k / 169.7k` | `21,247` / **`86,482`** / `40,610` | `0.52 / 0.80 / 0.80` | `+0.99% / +2.09% / +1.91%` | `+3.47% / +7.24% / +7.03%` | `+0.77% / +0.93% / +0.75%` | `35.3–71.5` / **`8.7–17.6`** / `18.5–37.4` |
| `INDIANA.HUB` `Indy 90 °C` (`COP 2.136`) `xcel_top200` | `266,179` | `136,504` | `129,675` (`48.7%`) | `0.80` | `+1.95%` | `+6.76%` | `+1.95%` | `4.1–6.2` |

---

## 4. Hybrid gas-boiler displacement (`90 °C` ERA5, `0.8 MW / 8 MWh`, `95%` RTE, EPA `223.52 kg/MWh_th`)

| Zone / Tariff (`EIA 2025 $/Mcf`) | Saved (`$ / %`) | Gas share | `AvgCI` | `CEMS chg` | `CEMS lvl` | `dNL` | `CP0_chg` | Full-retrofit PB (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `NYISO N.Y.C.` `coned_lt` (`$11.96`) | `4,014` (`+0.9%`) | `83.9%` | `−9.1%` | `−2.7%` | `−1.0%` | `−5.8%` | `−2.7%` | `248.5–575.9` |
| **`NYISO N.Y.C.` `top200_nl` (`$11.96`)** | **`167,447` (`+39.3%`)** | `16.6%` | **`−44.9%`** | **`−11.4%`** | `+4.1%` | **`−26.2%`** | **`−11.4%`** | **`6.0–13.8`** |
| `NYISO NORTH` `ngrid_prim*` (`$11.96`) | `133,678` (`+31.4%`) | `24.9%` | `−39.2%` | `−8.4%` | `+5.3%` | `−23.9%` | `−9.0%` | `7.2–16.6` |
| **`NYISO NORTH` `top200_nl` (`$11.96`)** | **`234,127` (`+55.0%`)** | `10.4%` | **`−45.3%`** | **`−7.2%`** | `+11.2%` | **`−25.4%`** | **`−8.3%`** | **`4.1–9.5`** |
| **`NYISO WEST` `top200_nl` (`$11.96`)** | **`249,173` (`+58.5%`)** | `6.7%` | **`−47.5%`** | **`−8.6%`** | `+10.5%` | **`−27.9%`** | **`−8.7%`** | **`3.9–9.0`** |
| **`MISO MEC.ALTW` `top200_nl` (`$6.63`)** | **`151,917` (`+64.4%`)** | `2.7%` | `−7.9%` | **`+49.2%`** | **`+62.1%`** | **`+21.4%`** | **`+33.9%`** | **`6.4–14.7`** |
| `MISO MDU.BEPC` `top200_nl` (`$6.63`) | `155,663` (`+66.0%`) | `5.4%` | `−7.8%` | **`+47.3%`** | **`+59.5%`** | **`+19.2%`** | **`+25.0%`** | `6.3–14.4` |
| `MISO ILLINOIS` `ds3_ncp` (`$7.00`) | `66,266` (`+26.6%`) | `4.7%` | `−10.1%` | `+51.1%` | `+65.1%` | `+16.6%` | `+48.8%` | `14.8–34.2` |
| `MISO ILLINOIS` `top200_nl` (`$7.00`) | `139,091` (`+55.8%`) | `2.9%` | `−9.9%` | **`+54.3%`** | **`+69.4%`** | **`+20.9%`** | **`+51.2%`** | `7.1–16.3` |
| `MISO INDIANA` `xcel_r50` (`$5.66`) | `0` (`0.0%`) | `100.0%` | `0.0%` | `0.0%` | `0.0%` | `0.0%` | `0.0%` | `∞` |
| `MISO INDIANA` `top200_nl` (`$5.66`) | `75,877` (`+37.7%`) | `7.2%` | `−12.0%` | **`+47.7%`** | **`+61.8%`** | **`+17.2%`** | **`+47.7%`** | `13.2–30.5` |

*Break-even `COP_be` vs `223.52 kg/MWh_th`: `NYISO` `AvgCI 1.05`, `CEMS chg 1.85`, `mean_CI 1.99`, `lvl 2.27` (`COP90 = 2.025–2.134`). `MISO` `AvgCI 1.88`, `MN+IA chg 2.97 / lvl 3.24 / mean_CI 3.45`, `IN chg 3.16 / lvl 3.46 / mean_CI 3.26` (`COP90 = 2.050–2.136`).*

---

## 5. Reproduce & limits

```bash
python3 projects/industrial-heat/marginal/us_spp_nyiso.py --data /tmp/rgw_heat/us_spp_nyiso
```

**Limits and remaining uncertainties:**
- **Epistemic status:** AI-checked modeled LP/MILP dispatches on public 2024–2025 historical data and published/indicative tariffs; no metered site bills, vendor quotes, human expert review, or realized emissions reductions; **zero PJM data used**.
- **Access & curtailment gaps:** `SPP` (`portal.spp.org`) timed out `3/3` (only `EIA-930` `SWPP` context included). Neither `NYISO` nor `MISO` publishes open 2025 unit-level curtailment CSVs, so fleet scaling uses explicitly parametric median bounds (`100–2,000 MW`) and `CP0_chg` is a price-gated upper bound.
- **Data/tariff simplifications:** `NYISO` `realtime` lacks 2 hours (`2025-05-27 21–22 EST`, DA fallback); `MISO` `EIA-930` leaves `oil` blank (`8,760` hrs, small share); **`Hydro` is excluded from `ny_nl`/`mi_nl` net-load subtraction** (`us_spp_nyiso.py:729,749`); `ConEd SC-9` Low Tension (`$44.05/$34.50/kW-mo`) is confirmed on ConEd `PSC No. 10`, whereas High Tension (`$30.41/$21.17`) and `$0.0154/kWh` delivery energy were cross-checked via secondary tariff summaries (`vatios.co`, `meltek.com`) pending leaf-level `PSC No. 10` confirmation; `NYISO_ICAP_NYC_1CP` (`$8.12/kW-mo`) is the Q1 2025 Potomac Economics spot average (lower bound vs `~$132/kW-yr` 2025/26 Capability Year Zone J avg); `National Grid SC-3A` uses indicative range midpoints pending monthly TRAS/ODS statements; **`EPA CAMPD` is gross-MW statewide (`NY`, `MN+IA`, `IN`, not exact ISO footprints — `us_spp_nyiso.py:754` assigns `IN` CEMS as proxy for `ILLINOIS.HUB` and coal-heavy `MN+IA` CEMS as proxy for MISO South `ARKANSAS.HUB` / `LOUISIANA.HUB`, not South gas-fleet measurements)**; `NYISO rtfuelmix` CO₂ uses `NY CEMS mean_CI` (`443.9`); `MISO` `dNL` uses representative net factors (`950/400/750 kg/MWh`). `ConEd`/`Xcel`/`Ameren` omit fixed monthly customer fees (cancel in savings) and power-factor penalties (`PF = 1.0`). Fixed 2025 LMPs ignore endogenous load-addition feedback.

[Back to marginal-rate test](README.md) · [Industrial heat](../README.md)
