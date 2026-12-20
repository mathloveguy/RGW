# Global (`USD`, `AUD`, `JPY`, `CAD`) steam e-boiler vs HTHP, dual-fuel revenue-neutral tariff & grid-connection CAPEX audit

**P5 · Testing whether [`EBOILER_STEAM.md`](EBOILER_STEAM.md) (`100–180 °C` steam) and [`TARIFF_REVENUE_NEUTRAL.md`](TARIFF_REVENUE_NEUTRAL.md) (`Basis A Fix50+t200` dual-fuel free-riding fix + substation reinforcement break-even) hold outside Europe across 10 Pacific & North American grids (`11` rows incl. Ontario pre/post Apr 1, 2025 carbon-charge repeal) in 4 strictly native currencies (`USD`, `AUD` ex-GST, `JPY` ex-10% tax, `CAD` ex-HST — zero FX pooling, zero PJM data, zero CAPTCHAs/network calls).**

Five decisive findings emerge across the four currency blocks:

1. **Dual-fuel `top200_nl (α = 0)` free-riding is 100% universal outside Europe too — collapsing to `0.0%` of `R_ref` on `22/22` non-EU hybrid runs (`HP90a` and `E-b 2.0/8`), and `Basis A Fix50+t200` fixes it with *zero* dispatch distortion everywhere.** Because the backup gas boiler covers all `200` net-load scarcity hours at `0.00 MW_e`, every single hybrid across `USD`, `AUD`, `JPY`, and `CAD` pays **`0.0%` of `R_ref`** under naive `top200_nl` (and even all-electric `HP 0.8/8` collapses to **`0.0%` in `AU SA1`, `AU VIC1`, and `JP Kyushu`**, `22.5%` in `JP Tokyo`, `29.5%` in `MISO`, `35.4%` in `ON`, `44.7%` in `NYISO`, `48.4%` in `ERCOT`, and `51.7%` in `ISO-NE`). **`Basis A Fix50+t200` (`Fix75+t200`)** restores exact **`50.0%` (`75.0%`)** on every hybrid with identical `Gas%`, `scPk = 0.00 MW`, and `ΔPhys%` (`assert |ΔGas%| < 1e-3`, `|ΔPhys%| < 1e-2`). By contrast, **`NCP_mo`** kills `E-b 2.0/8` (`0.0%` revenue, `100%` gas) on **`10/11` rows** (sole exception: coal-heavy `AU VIC1`, over-collecting **`198.5%`** while spiking `Curt1000 +73.6%`), and **`Basis B (per-kW_e, α = 0.50)`** charges `E-b 2.0/8` **`250.0%` of `R_ref`**, pushing it *above* `HP90a` on `7/11` rows. Pure coincident-peak (`FCA16 40h`, `1CP`, `12CP`, `5CP_only`) tariffs preserve full spot-like flexibility (matching `spot` `LCOH` within `0.00–0.01` native units; `ERCOT 4CP_80h` + `Dist 80%r` adds `$0.56–$1.38/MWh_th` above `spot` on `HP90a`/`E-b 2.0/8`), whereas `vol_floor_ex` (`≤0` / `≤0.01`) and `vol_nl20_ex` collapse to **`0.0%–22.8%`** / **`0.0%–16.1%`** on `E-b 2.0/8` in every row except `AU VIC1` (`62.4% / 86.5%`).
2. **Resistance `E-b 2.0/8` beats air-source `HP120a 0.8/8` (`η_L = 0.42`) on `LCOH` in `10/10` grids at `1×` CAPEX (and `9/10` at `1.5×`) — but unlike France (`FR`), it is *not* a climate win outside `ON PreApr`!** Because `E-b` uses `η = 0.99` rather than `COP 1.4–2.0`, its break-even grid intensity sits near `CI_be = 216–227 kg CO₂/MWh_el`. Only `ON IESO 2024` (`AvgCI = 63.0`, `dNL = 191.9`) beats `CI_be`:
   - **Catastrophic coal backfires (cheaper than gas *and* `HP120a`, yet `1.6×–3.9×` gas-boiler CO₂):** In **`AU VIC1`** (`Gas AUD 68.29`), `E-b 2.0/8` (`Fix50+t200`: **`AUD 42.24`**, `BE2 = AUD +2,274/kW`) **raises `AvgCI +154.0%`, `Foss +286.4%`, and `Curt1000 +141.5%`** (vs `HP120a +77.1% / +95.7%`). In **`MISO MEC.ALTW`** (`Gas $28.00`), `E-b 2.0/8` (`Fix50+t200`: **`$27.25`**, `BE2 = +$1,020/kW`) **raises `AvgCI +59.3%`, `CEMS +155.8%`, and `CurtNL +113.5%`** (vs `HP120a +25.5% / +62.1%`).
   - **Gas-marginal backfires where `HP90a`/`HP120a` cut CO₂ while `E-b 2.0/8` raises it:** In **`ISO-NE BOS`** (`Gas $61.52`), `E-b 2.0/8` (`$55.25`, `BE2 = +$626/kW`) cuts `LCOH` below gas yet **raises `AvgCI +4.3%`, `Foss +64.4%`, `dNL +22.6%`** — whereas **`HP90a` (`$60.25`, `−$23/t`)** and **`HP120a` (`$62.61`, `+$41/t`)** cut `AvgCI −33.1%/−19.9%` and `dNL −25.0%/−11.9%`. Same split in **`NYISO NYC`** (`E-b 2.0/8` `CurtNL +34.3%` vs `HP90a −15.7%`) and **`AU SA1`** (`E-b 2.0/8` **`AUD 48.22`**, **`BE2 = AUD +2,656/kW`**, `AvgCI −26.1%` yet **`Curt1000 +19.4%`** on `Fix50+t200` vs `HP90a −13.8%`!).
3. **Cheap industrial gas (`ERCOT` `$3.42/Mcf = $13.87/MWh_th`, `ON PostApr` `CAD 13.54/MWh_th`) defeats *every* electric steam technology on `LCOH`.** On **`ERCOT HB_WEST`** (`Gas LCOH $14.94`), `E-b 2.0/8` (`$17.40` `spot` / `$19.25` `Fix50+t200`) still beats `HP120a` (`$31.10 / $32.95`, `BE2 = +$1,165/kW`), but loses to gas and raises `Curt1k +16.5%` (only `HP90a` barely clears zero at `−0.4%`, `+$20k–$33k/t`). After Canada's Apr 1, 2025 carbon-charge repeal (`CAD 31.00 → 13.54`), **`ON IESO`** `E-b 2.0/8` freezes at `89.2%` gas (`CAD 23.27 / 37.61`, `+$3,336–$9,128/t`); **with `Pre-Apr-1 / EPS CAD 80/t`**, `ON` `E-b 2.0/8` cuts `AvgCI −59.3%` and `dNL −4.0%` (`+CAD 110/t` `spot`, `+CAD 1,740/t` `Fix50+t200`, `BE2 = CAD +1,148/kW`).
4. **Japan's flat FY2025 renewable levy (`¥3,618.18/MWh` ex-tax) uniquely flips `JP Kyushu E-b 2.0/8` at `1.5×` CAPEX and acts as a crude carbon brake.** Including `RE_LEVY_FY25` cuts Kyushu's `≤ thr%` hours from `68.1%` (spot-only) to **`19.6%`**, pushing `E-b 2.0/8` to `69.5%` gas (`¥11,816` `Fix50+t200`, `BE2 = +¥11,744/kW` at `1×` → **`−¥1,456/kW` at `1.5×`**, the **sole grid where `HP120a` beats `E-b 2.0/8` at `1.5×`**!). Waiving `RE_LEVY` (`no-levy` side-check) drops Kyushu `E-b 2.0/8` to **`¥8,600/MWh_th` (`8.6%` gas)** — yet spikes **`AvgCI +17.1%` and `Curt1000 +50.9%`**. Under actual levies, **`HP90a` (`¥10,613`, `Curt1k −18.5%`, `−¥18,980/t`)** is Kyushu's lone win-win.
5. **Grid-connection CAPEX rarely flips `E-b 2.0/8` vs `HP120a`, but easily flips `E-b 4.0/24` (`+3.2 MW_e`).** `E-b 4.0/24` loses outright (`BE4 < 0`) in **`ISO-NE` (`−$12/−$7/kW`), `NYISO` (`−$75/−$72`), `JP Kyushu` (`−¥19,091/−¥19,089`), and `JP Tokyo` (`−¥18,000`)**, and holds tight margins (`+$48–$190/kW` / `+CAD 48–59/kW`) in `ERCOT`, `MISO`, and `ON` — surviving heavy upgrades only in `AU SA1` (`AUD +1,185/kW`) and coal-heavy `AU VIC1` (`AUD +877/kW`).

All figures are AI-checked modeled HiGHS LP/MILP simulations on public read-only 2024–2025 caches (no metered site bills, vendor quotes, utility filings, human expert review, or realized emissions reductions; **zero PJM data, zero FX pooling**).

---

## 1. Native-currency cost basis, break-even economics & static `R_ref`

*Non-pooled DEA equipment basis (`DEA 310.1 / 302.a / 311.1c` FOM/VOM ratios scaled via `k_cur = hp_inv / €1,044,562.2` strictly within each currency; `E-b 1× ≈ 9.4–9.5%` of `HP_high`, matching existing P5 native `HP_high`/`TES_mid` constants and published local boiler ranges; `1.5×` sensitivity included). `CRF(7%, 25 yr) = 0.085811`.*

- **`USD`** (`HP $1,120/kW_th`, `E-b $105` [`1.5× $157.5`], `TES $50/kWh_th`, conn tiers `$0/100/200/400/kW_e`)
- **`AUD`** ex-GST (`HP 1,700`, `E-b 160` [`1.5× 240`], `TES 75`, conn tiers `AUD 0/150/300/600/kW_e`)
- **`JPY`** ex-10% tax (`HP 168,000`, `E-b 16,000` [`1.5× 24,000`], `TES 7,500`, conn tiers `JPY 0/15k/30k/60k/kW_e`)
- **`CAD`** ex-HST (`HP 1,535`, `E-b 145` [`1.5× 217.5`], `TES 68.5`, conn tiers `CAD 0/140/280/560/kW_e`)

| Grid | Cur | Hrs | `P_g_th` | `P_e_thr` (`0.99×`) | `P_e` mean | `≤flr` h | `≤thr%` (incl. tax) | `CI_be` | `AvgCI` | `PhysCI` | Legacy (`R_ref` at `0.40 MW_e`) | Tax/MWh |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| `ERCOT HB_WEST` | `USD` | `8,760` | `13.87` | `13.73` | `32.88` | `644` | `21.1%` | `221.3` | `286.7` | `462.8` | `Oncor4CP+80r` (`$32,483`) | `0.00` |
| `ERCOT HB_HOU` | `USD` | `8,760` | `13.87` | `13.73` | `33.05` | `148` | `7.0%` | `221.3` | `286.7` | `491.5` | `Oncor4CP+80r` (`$32,483`) | `0.00` |
| `ISO-NE BOS` | `USD` | `8,760` | `60.45` | `59.84` | `66.66` | `74` | `64.1%` | `221.3` | `245.2` | `258.0` | `EvG3+FCA16` (`$144,715`) | `0.00` |
| `NYISO NYC` | `USD` | `8,760` | `48.60` | `48.12` | `67.03` | `1` | `50.5%` | `221.3` | `229.9` | `305.9` | `ConEd_SC9_LT` (`$234,842`) | `0.00` |
| `MISO MEC.ALTW` | `USD` | `8,760` | `26.93` | `26.66` | `31.82` | `601` | `55.2%` | `221.3` | `417.5` | `518.5` | `XcelA14_50r` (`$64,464`) | `0.00` |
| `AU SA1` | `AUD` | `8,760` | `66.67` | `66.00` | `86.73` | `2,619` | `46.1%` | `226.7` | `135.2` | `433.7` | `SAPN_LBAD` (`AUD 316,074`) | `14.50` |
| `AU VIC1` | `AUD` | `8,760` | `66.67` | `66.00` | `77.89` | `2,077` | `47.3%` | `226.7` | `716.1` | `843.7` | `Citi_CLLV1` (`AUD 71,280`) | `14.50` |
| `JP Kyushu` | `JPY` | `8,760` | `11,221` | `11,109` | `9,814` | `437` | `19.6%`\* | `216.4` | `301.2` | `316.4` | `Kyuden_TD_HV` (`¥10,366,202`) | `3,618.18` |
| `JP Tokyo` | `JPY` | `8,760` | `11,221` | `11,109` | `12,454` | `45` | `3.9%`\* | `216.4` | `416.5` | `305.1` | `TEPCO_PG_HV` (`¥8,286,500`) | `3,618.18` |
| `ON IESO PreApr` | `CAD` | `8,784` | `31.00` | `30.69` | `32.19` | `78` | `58.2%` | `216.2` | `63.0` | `191.9` | `5CP+TH_GS` (`CAD 252,034`) | `0.00` |
| `ON IESO PostApr` | `CAD` | `8,784` | `13.54` | `13.40` | `32.19` | `78` | `6.0%` | `216.2` | `63.0` | `191.9` | `5CP+TH_GS` (`CAD 252,034`) | `0.00` |

*\*`JP Kyushu` `≤ thr%` is `68.1%` on spot alone before `RE_LEVY_FY25 = ¥3,618.18/MWh`. Zero overlap (`fl∩sc = 0`) between floor/negative prices and `top200_nl` on all 11 rows. `Static R_ref calibration max|legacy − R_ref| = 0.000000` native units.*

---

## 2. Steam competition (`1.0 MW_th` flat, `95%` RTE, `η_L = 0.42`, native `LCOH / Gas% / ΔAvg / ΔPhys`)

Full `E-b 1.5/8`, `Foss/CEMS`, `AbPhys/t`, and `spot` rows are in `/tmp/rgw_heat/global_eb/run_out.txt`. `Phys` = `Curt1000` (`AU`, `JP`), `Curt1k` (`ERCOT`), `CurtNL` (`NYISO`, `MISO`), `dNL` (`ISO-NE`, `ON`).

| Grid (`Gas LCOH`, `Cur`) | Regime | `HP90a 0.8/8` | `HP120a 0.8/8` | **`E-b 2.0/8`** (`1.5× EB`) | `E-b 4.0/24` |
|---|---|---|---|---|---|
| `ERCOT HB_WEST` (`$14.94`) | `Oncor4CP+80r` | `34.44 / 32.9% / −31.9 / −0.4%` | `31.65 / 58.6% / −16.1 / +8.3%` | **`18.75`** (`19.76`) `/ 66.9% / −4.5 / +16.0%` | `28.50 / 51.3% / −6.1 / +19.8%` |
| `ERCOT HB_WEST` (`4CP 80h`) | `Fix50+t200` | `35.73 / 32.9% / −31.9 / −0.4%` | `32.95 / 58.6% / −16.1 / +8.3%` | **`19.25`** (`20.27`) `/ 66.6% / −4.5 / +16.5%` | `27.69 / 49.7% / −6.3 / +19.2%` |
| `ERCOT HB_HOU` (`$14.94`) | `Oncor4CP+80r` | `36.92 / 25.7% / −32.5 / +10.6%` | `33.92 / 69.4% / −11.5 / +13.5%` | `21.55` (`22.57`) `/ 93.4% / −1.9 / +6.1%` | `32.60 / 93.4% / −1.9 / +6.1%` |
| `ERCOT HB_HOU` | `Fix50+t200` | `38.22 / 25.7% / −32.5 / +10.6%` | `35.23 / 68.5% / −11.8 / +13.9%` | `22.19` (`23.21`) `/ 87.7% / −3.3 / +11.9%` | `32.18 / 78.4% / −5.8 / +20.9%` |
| `ISO-NE BOS` (`$61.52`) | `EvG3+FCA16` | `71.70 / 26.3% / −29.8 / −25.2%` | `75.45 / 43.2% / −14.6 / −10.0%` | `68.19` (`69.20`) `/ 100% / 0.0 / 0.0%` | `79.23 / 100% / 0.0 / 0.0%` |
| `ISO-NE BOS` (`FCA16 40h`: `51.85/46.95`) | `Fix50+t200` | `60.25 / 18.4% / −33.1 / −25.0%` | `62.61 / 22.9% / −19.9 / −11.9%` | **`55.25`** (`56.26`) `/ 25.3% / +4.3 / +22.6%` | `62.83 / 21.4% / +2.9 / +27.9%` |
| `NYISO NYC` (`$49.67`) | `ConEd_SC9_LT` | `71.52 / 100% / 0.0 / 0.0%` | `68.03 / 100% / 0.0 / 0.0%` | `56.34` (`57.36`) `/ 100% / 0.0 / 0.0%` | `67.39 / 100% / 0.0 / 0.0%` |
| `NYISO NYC` (`1CP`: `50.46/46.32`) | `Fix50+t200` | `63.94 / 16.9% / −37.3 / −15.7%` | `65.98 / 23.7% / −24.2 / +0.1%` | **`59.73`** (`60.74`) `/ 35.1% / −1.3 / +34.3%` | `68.24 / 25.7% / −0.9 / +42.1%` |
| `MISO MEC.ALTW` (`$28.00`) | `XcelA14_50r` | `47.59 / 29.1% / +4.4 / +29.5%` | `45.93 / 100% / 0.0 / 0.0%` | `34.67` (`35.69`) `/ 100% / 0.0 / 0.0%` | `45.72 / 100% / 0.0 / 0.0%` |
| `MISO MEC.ALTW` (`12CP`: `35.09/23.57`) | `Fix50+t200` | `38.79 / 5.8% / +7.9 / +41.4%` | `39.24 / 17.6% / +25.5 / +62.1%` | **`27.25`** (`28.27`) `/ 25.4% / +59.3 / +113.5%` | `33.28 / 11.0% / +73.1 / +140.8%` |
| `AU SA1` (`AUD 68.29`) | `SAPN_LBAD` | `89.67 / 44.5% / −38.0 / −17.7%` | `90.39 / 64.3% / −21.6 / −8.7%` | `75.94` (`77.50`) `/ 76.5% / −9.1 / −7.1%` | `91.35 / 62.8% / −14.1 / −13.3%` |
| `AU SA1` (`spot`: `59.13/30.18/24.24`) | `Fix50+t200` | `77.17 / 18.9% / −55.4 / −13.8%` | `79.44 / 34.2% / −39.6 / +2.8%` | **`48.22`** (`49.77`) `/ 32.8% / −26.1 / +19.4%` | **`42.28`** `/ 13.9% / −32.4 / +7.7%` |
| `AU VIC1` (`AUD 68.29`) | `Citi_CLLV1` | `75.79 / 18.5% / +59.1 / +81.7%` | `78.62 / 35.3% / +74.4 / +94.6%` | `56.99` (`58.55`) `/ 59.0% / +91.9 / +106.5%` | `60.76 / 39.1% / +140.4 / +147.8%` |
| `AU VIC1` (`spot`: `62.18/38.18/37.43`) | `Fix50+t200` | `66.25 / 16.0% / +60.4 / +78.1%` | `68.97 / 32.6% / +77.1 / +95.7%` | **`42.24`** (`43.80`) `/ 31.2% / +154.0 / +141.5%` | **`41.49`** `/ 12.6% / +201.9 / +144.5%` |
| `JP Kyushu` (`¥11,381`) | `Kyuden_TD_HV` | `11,725 / 3.9% / −31.8 / −18.2%` | `13,082 / 29.1% / −15.0 / +1.5%` | `12,387` (`12,542`) `/ 100% / 0.0 / 0.0%` | `14,049 / 100% / 0.0 / 0.0%` |
| `JP Kyushu` (`spot`: `10,021/11,225`) | `Fix50+t200` | **`10,613`** `/ 1.5% / −31.4 / −18.5%` | `11,954 / 10.9% / −12.1 / +2.2%` | `11,816` (`11,971`) `/ 69.5% / −10.6 / +1.8%` | `12,553 / 53.3% / −18.7 / −4.7%` |
| `JP Tokyo` (`¥11,381`) | `TEPCO_PG_HV` | `13,026 / 8.5% / +0.1 / −21.0%` | `14,171 / 59.3% / +6.8 / −3.2%` | `12,387` (`12,542`) `/ 100% / 0.0 / 0.0%` | `14,049 / 100% / 0.0 / 0.0%` |
| `JP Tokyo` | `Fix50+t200` | `12,107 / 5.2% / +1.0 / −21.4%` | `13,473 / 25.5% / +19.0 / −2.8%` | `12,599` (`12,754`) `/ 93.3% / +1.2 / +0.6%` | `14,037 / 88.1% / +2.1 / +0.9%` |
| `ON PreApr` (`CAD 32.47`) | `5CP+TH_GS` | `61.77 / 92.9% / −6.3 / −3.8%` | `57.19 / 100% / 0.0 / 0.0%` | `41.61` (`43.01`) `/ 100% / 0.0 / 0.0%` | `56.72 / 100% / 0.0 / 0.0%` |
| `ON PreApr` (`5CP`: `47.21/33.45`) | `Fix50+t200` | `61.63 / 2.3% / −82.8 / −46.3%` | `61.26 / 9.6% / −73.3 / −32.5%` | **`47.80`** (`49.20`) `/ 24.1% / −59.2 / −4.0%` | `59.41 / 11.7% / −71.5 / −3.4%` |
| `ON PostApr` (`CAD 15.00`) | `Fix50+t200` | `57.52 / 62.9% / −33.6 / −17.8%` | `53.46 / 83.4% / −15.3 / −5.9%` | `37.61` (`39.01`) `/ 89.2% / −10.0 / −1.1%` | `51.96 / 80.4% / −18.2 / −1.8%` |

*Key CP/abatement notes: `ISO-NE HP90a` `Fix50+t200 = −$23/t`, `spot = −$171/t`; `AU SA1 HP90a` `spot = −AUD 290/t`, `Fix50+t200 = +AUD 281/t` (whereas `SAPN_LBAD` keeps `E-b 2.0/8` at `−7.1%` `Curt1000`, `+AUD 472/t`); `JP Kyushu HP90a` `spot = −¥33,586/t`, `Fix50+t200 = −¥18,980/t` (`no-levy` side-check on `JP Kyushu E-b 2.0/8`: `LCOH ¥8,600/MWh_th`, `8.6%` gas, `AvgCI +17.1%`, `Curt1000 +50.9%`); `ERCOT HB_WEST 4CP 80h` alert keeps `HP90a` `−0.3%` (`+$33,479/t`).*

---

## 3. Exact dual-fuel revenue-shortfall audit (`% of R_ref / ΔPhys%`) & `Basis B`

*Under `top200_nl (α = 0)`, **every single dual-fuel hybrid (`22/22` runs)** pays **`0.0%` (`scPk = 0.00 MW`)**; **`Fix50+t200` / `Fix75+t200`** restores exact `50.0%` / `75.0%` with zero dispatch distortion. Showing `All-el HP 0.8/8` and **`Hyb E-b 2.0/8`** below (`Hyb HP90a 0.8/8` is in `run_out.txt:314..374` and matches `0.0% → 50.0% / 75.0%` identically).*

| Grid | Tech | `Legacy` | `top200 (α=0)` | **`Fix50+t200`** | `Fix75` | `Vflr` (`≤flr` ex.) | `Vnl20` | `NCP_mo` | `Basis B` `E-b 2.0` (`250%`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `ERCOT HB_WEST` | `All-el` | `15.0% / −1.9%` | `48.4% / −1.9%` | `74.2%` | `87.1%` | `96.2%` | `88.4%` | `136.0% / −0.1%` | — |
| `ERCOT HB_WEST` | `E-b 2.0` | `35.8% / +16.0%` | **`0.0% / +16.5%`** | **`50.0% / +16.5%`** | `75.0%` | `18.5% / −3.3%` | `9.6% / +5.9%` | `0.0% / 0.0%` | `$19.25 → $26.67` |
| `ERCOT HB_HOU` | `E-b 2.0` | `16.7% / +6.1%` | **`0.0% / +11.9%`** | **`50.0% / +11.9%`** | `75.0%` | `7.0% / +2.5%` | `0.8% / +10.6%` | `0.0% / 0.0%` | `$22.19 → $29.60` |
| `ISO-NE BOS` | `All-el` | `100.7% / +1.1%` | `51.7% / +6.9%` | `75.8%` | `87.9%` | `101.4%` | `83.6%` | `105.9% / +0.6%` | — |
| `ISO-NE BOS` | `E-b 2.0` | `0.0% / 0.0%` | **`0.0% / +22.6%`** | **`50.0% / +22.6%`** | `75.0%` | `5.1% / +1.0%` | `1.4% / +13.0%` | `0.0% / 0.0%` | `$55.25 → $88.29` (>HP90) |
| `NYISO NYC` | `E-b 2.0` | `0.0% / 0.0%` | **`0.0% / +34.3%`** | **`50.0% / +34.3%`** | `75.0%` | `0.0% / 0.0%` | `0.0% / +17.1%` | `0.0% / 0.0%` | `$59.73 → $113.34` (>HP90) |
| `MISO MEC.ALTW` | `E-b 2.0` | `0.0% / 0.0%` | **`0.0% / +113.5%`** | **`50.0% / +113.5%`** | `75.0%` | `22.8% / +31.0%` | `15.6% / +53.0%` | `0.0% / 0.0%` | `$27.25 → $41.97` |
| `AU SA1` | `All-el` | `90.0% / −11.7%` | **`0.0% / −14.5%`** | `50.0%` | `75.0%` | `73.4%` | `83.4%` | `110.1% / −1.6%` | — |
| `AU SA1` | `E-b 2.0` | `61.8% / −7.1%` | **`0.0% / +19.4%`** | **`50.0% / +19.4%`** | `75.0%` | `0.0% / −2.3%` | `16.1% / +7.4%` | `0.0% / 0.0%` | `48.22 → 120.38` (>HP90) |
| `AU VIC1` | `All-el` | `93.7% / −0.5%` | **`0.0% / −6.4%`** | `50.0%` | `75.0%` | `79.6%` | `85.1%` | `169.4% / −3.7%` | — |
| `AU VIC1` | `E-b 2.0` | `0.0% / +106.5%`\* | **`0.0% / +141.5%`** | **`50.0% / +141.5%`** | `75.0%` | `62.4% / +100.6%` | `86.5% / +108.4%` | `198.5% / +73.6%` | `42.24 → 58.52` |
| `JP Kyushu` | `All-el` | `121.7% / +5.3%` | **`0.0% / +5.4%`** | `50.0%` | `75.0%` | `97.2%` | `79.0%` | `123.8% / +4.1%` | — |
| `JP Kyushu` | `E-b 2.0` | `0.0% / 0.0%` | **`0.0% / +1.8%`** | **`50.0% / +1.8%`** | `75.0%` | `14.1% / −9.6%` | `0.5% / −3.0%` | `0.0% / 0.0%` | `11,816 → 14,183` (>HP90) |
| `JP Tokyo` | `E-b 2.0` | `0.0% / 0.0%` | **`0.0% / +0.6%`** | **`50.0% / +0.6%`** | `75.0%` | `7.4% / −0.7%` | `0.2% / +0.5%` | `0.0% / 0.0%` | `12,599 → 14,490` (>HP90) |
| `ON PreApr` | `E-b 2.0` | `0.0% / 0.0%` | **`0.0% / −4.0%`** | **`50.0% / −4.0%`** | `75.0%` | `0.0% / −0.8%` | `0.0% / −2.0%` | `0.0% / 0.0%` | `47.80 → 105.18` (>HP90) |
| `ON PostApr` | `E-b 2.0` | `0.0% / 0.0%` | **`0.0% / −1.1%`** | **`50.0% / −1.1%`** | `75.0%` | `0.0% / −0.8%` | `0.0% / −1.1%` | `0.0% / 0.0%` | `37.61 → 95.00` (>HP90) |

*\*In `AU VIC1`, `E-b 2.0/8` under `CitiPower CLLV1` pays **`AUD 0.00` (`0.0%` of `R_ref`)** because it runs `41.0%` on nights & weekends outside `7am–7pm` workday demand windows — spiking brown-coal `Curt1000 +106.5%` with zero network contribution.*

---

## 4. Grid-connection CAPEX break-even vs `HP120a 0.8/8` (`25 yr`, `7%` WACC, native unit/`kW_e` above `0.8 MW_e`)

| Grid | Cur | `HP120a` (`Fix50`) | `E-b 2.0/8` (`Fix50`) | **`BE2` (`spot / Fix50`)** | **`BE2` at `1.5×` EB (`Fix50`)** | `E-b 4.0/24` (`Fix50`) | **`BE4` (`spot / Fix50`)** | Heavy tier ref |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `ERCOT HB_WEST` | `USD` | `32.95` | `19.25` | `+$1,165 / +$1,165` | `+$1,079` | `27.69` | `+$168 / +$168` | `$400/kW` |
| `ERCOT HB_HOU` | `USD` | `35.23` | `22.19` | `+$1,110 / +$1,110` | `+$1,023` | `32.18` | `+$97 / +$97` | `$400/kW` |
| `ISO-NE BOS` | `USD` | `62.61` | `55.25` | `+$616 / +$626` | `+$540` | `62.83` | `−$12 / −$7` | `$400/kW` |
| `NYISO NYC` | `USD` | `65.98` | `59.73` | `+$526 / +$532` | `+$445` | `68.24` | `−$75 / −$72` | `$400/kW` |
| `MISO MEC.ALTW` | `USD` | `39.24` | `27.25` | `+$1,020 / +$1,020` | `+$934` | `33.28` | `+$190 / +$190` | `$400/kW` |
| `AU SA1` | `AUD` | `79.44` | `48.22` | `+2,656 / +2,656` | `+2,524` | `42.28` | `+1,185 / +1,185` | `AUD 600/kW` |
| `AU VIC1` | `AUD` | `68.97` | `42.24` | `+2,274 / +2,274` | `+2,142` | `41.49` | `+877 / +877` | `AUD 600/kW` |
| `JP Kyushu` | `JPY` | `11,954` | `11,816` | `+11,739 / +11,744` | **`−1,456`** | `12,553` | `−19,091 / −19,089` | `JPY 60k/kW` |
| `JP Tokyo` | `JPY` | `13,473` | `12,599` | `+74,359 / +74,359` | `+61,159` | `14,037` | `−18,000 / −18,000` | `JPY 60k/kW` |
| `ON PreApr` | `CAD` | `61.26` | `47.80` | `+1,144 / +1,148` | `+1,029` | `59.41` | `+57 / +59` | `CAD 560/kW` |
| `ON PostApr` | `CAD` | `53.46` | `37.61` | `+1,352 / +1,352` | `+1,232` | `51.96` | `+48 / +48` | `CAD 560/kW` |

---

## 5. Verification, reproduce & limits

- **Global LP checks (100% read-only local caches, SHA-256 prefixes logged in `run_out.txt:6..29`):** `max|legacy − R_ref| = 0.000000`, `max|rebill − LP| = 0.000010` native units, `max_sim = 0.00e+00`, heat & cyclic TES balance `< 1e-5`, exact bill decomposition `spot + tax + net_fee + gas == tot_bill`, and exact `Basis A` non-distortion across `22/22` hybrid rows.
- **Exact HiGHS MILP exclusivity checks (`E-b 2.0/8`, `spot`, `≤ floor_val` binaries, `gap ≤ 1.7e-7`):**
  - `ERCOT HB_WEST` (`644` bins `≤ $0`): `guardLP $86,109.73` vs `MILP $85,993.24` (`diff +$116.49`, `neg_dis = 29.6`, `sim = 0.0e+00`).
  - `ISO-NE BOS` (`74` bins `≤ $0`): `diff +$0.00` (`neg_dis = 0.0`).
  - `AU SA1` (`1,593` bins `≤ AUD 0`): `guardLP 166,637.39` vs `MILP 166,458.30` (`+AUD 179.09`, `neg_dis = 39.6`, `gap 1.7e-7`).
  - `AU VIC1` (`1,068` bins `≤ AUD 0`): `guardLP 236,833.14` vs `MILP 236,797.15` (`+AUD 36.00`, `neg_dis = 9.1`).
  - `ON IESO PreApr` (`78` bins `≤ CAD 0`): `diff +CAD 0.00` (`neg_dis = 0.0`).
  - `JP Kyushu`: `0` bins with `RE_LEVY_FY25` (`¥3,618.18 > ¥10.01`, `diff +¥0.00`); `no-levy` side-check (`437` bins `≤ ¥10.01/MWh`): `guardLP ¥65,750,228.56` vs `MILP ¥65,750,228.56` (`diff +¥0.00`, `neg_dis = 0.0`, `sim = 0.0e+00`, `gap = 0.0e+00`).

```bash
python3 projects/industrial-heat/marginal/global_eboiler_revneut.py
```

**Limits and remaining uncertainties:**
- **Epistemic status:** AI-check modeled LP/MILP simulations on public historical data and indicative/published tariffs; no metered site bills, vendor quotes, utility filings, human expert review, or realized emissions reductions (**zero PJM data, zero FX pooling**).
- **Proxy & data simplifications:** `ERCOT` uses `EIA-930 2025 ERCO` net-gen combustion EFs (`950/400/750 kg/MWh`) + `2023 SCED` hub curtailment (`f_1000 = 0.993` West, `0.766` Hou) because `emissions-hourly-2025-tx.csv` is not currently cached in `/tmp/obs/`; `ERCOT` TX gas uses the simple 2025 monthly mean from official EIA `n3035tx3m.htm` (`$3.415/Mcf`, vs volume-weighted annual reports slightly higher); `MISO MEC.ALTW` uses `MN $6.63/Mcf` (`IA $6.47/Mcf` is within `2.4%`); `JP` uses `T&D HV` wheeling (energy/retail excluded) + `RE_LEVY_FY25` so wholesale `JEPX` remains cleanly exposed; `ON IESO 2024` uses `CY2024` `HOEP` (`8,784` h) and indicative Q4 `Enbridge Rate 110` *Dawn-direct* (see [`CA_ISONE.md`](CA_ISONE.md) for the `MRP` retention gap and Q4 rider).
- **Equipment & foresight caveats:** `HP90a` here uses `R290`-calibrated `η_L = 0.42` (lower than `0.50` used in earlier `ERCOT`/`JP`/`AU` reports) to match [`EBOILER_STEAM.md`](EBOILER_STEAM.md) apples-to-apples; `DEA` `FOM`/`VOM` ratios are scaled indicatively to native currencies (no cross-currency pooling); annual LP assumes perfect foresight of `top200_nl` (see [`CAUSAL_DISPATCH.md`](CAUSAL_DISPATCH.md)) and zero feedback on wholesale prices from multi-GW e-boiler fleets.

[Back to marginal-rate test](README.md) · [E-boiler steam](EBOILER_STEAM.md) · [Revenue-neutral tariffs](TARIFF_REVENUE_NEUTRAL.md) · [Industrial heat](../README.md)
