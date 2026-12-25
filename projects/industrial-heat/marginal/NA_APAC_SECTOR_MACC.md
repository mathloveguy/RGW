# North America (`USD`) & Pacific (`AUD`, `JPY`) `<200 °C` Industrial-Heat Sector MACC & Curtailment-Saturation Audit (2025)

> **Epistemic status:** AI-check modeled HiGHS LP/lazy-cut MILP simulation of **linearized, unit-marginal *technical* addressable potential** only — **not** adoption forecasts, metered site bills, utility filings, vendor quotes, independent human expert review, or realized emissions reductions. All cost curves stay in **strictly native currencies ex-tax/ex-GST/ex-10% consumption tax** (`USD`, `AUD`, `JPY` — **zero FX conversion or cross-currency pooling**). **Zero PJM data.**

## Executive Summary

Extending [SECTOR_DECARB_MACC.md](SECTOR_DECARB_MACC.md) beyond Europe to **12 verified 2025 grids** across three currency blocks (`408.06 TWh_th/yr` modeled `<200 °C` fossil/process heat: `171.63` `USD`, `30.25` `AUD`, `206.18` `JPY`) using published open-access demand anchors (`EIA MECS 2022`, `DCCEEW 2024–25`, `IEA HPT Annex 58 Task 1`), realistic shift profiles (`VEA_33`, `Flat`, `VEA_62`), `<100 °C` air-source `HTHP` (`90 °C`, `0.8 MW_e / 8 MWh_th`, `η_L = 0.42`) vs `100–200 °C` `e-boiler` (`2.0 MW_e / 8 MWh_th`, `η = 0.99`), and causal within-year **`Fix50 + pwl_90`** tariff reform yields four headline findings:

1. **Across `USD` and `AUD`, tariff reform amplifies short-run fossil `TRAP` far more than net-negative decarbonization — while `JPY` is net-positive *yet* severely curtailment-saturated:**
   - **`USD` (`4` grids, `171.63 TWh_th/yr`, `Fix50 + pwl_90`):** **`−0.34 MtCO₂/yr`** net-negative (`−0.20` `Legacy`) vs **`+16.58 MtCO₂/yr` `TRAP`** (`+2.78` `Legacy`) — **`48.8×` more trap than abatement** (`16.58 / 0.34`). Only `ISO-NE BOS` `<100 °C` `Paper` and `Chem<200C` achieve negative abatement cost (`−$13/t`, `−0.08 Mt` combined; `dLCOH = −$0.7/MWh_th`). `MISO MEC.ALTW` alone contributes **`+13.81 Mt` (`83.3%`)** of the `USD` trap (`Chem/Paper/Food` `E-b` at `dLCOH = −$0.7` to `+$0.8/MWh_th`, `+96.0%` to `+112.9%` vs gas).
   - **`AUD` (`4` NEM grids, `30.25 TWh_th/yr`, `Fix50 + pwl_90`):** **`−0.02 MtCO₂/yr`** net-negative (exclusively `AU SA1` `<100 °C`, `+AUD 281–789/t`) vs **`+4.58 MtCO₂/yr` `TRAP`** (`+3.06` `Legacy`) — **`229.0×` trap-to-net ratio** (`4.58 / 0.02`), led by `VIC1` (`+1.98 Mt`, brown-coal `Curt1000 = 843.7 kg/MWh`), `NSW1` (`+1.42 Mt`), and `QLD1` (`+1.13 Mt`).
   - **`JPY` (`4` FY2025 areas, `206.18 TWh_th/yr`, `Fix50 + pwl_90`):** **`−3.86 MtCO₂/yr`** net-negative (`−3.80` `Legacy`) vs **`+1.20 MtCO₂/yr` `TRAP`** (`+0.19` `Legacy`) — **`3.2×` larger net abatement than trap** (`Trap/Net = 0.31×`), driven by `<100 °C` `HP90a` in `Kansai` (`−1.76 Mt` incl. `−0.03 Mt` from `EB`), `Tokyo` (`−1.63 Mt`), and `Kyushu` (`−0.47 Mt`). Negative-cost abatement reaches `0.32 Mt` in `Kyushu` (`−¥8,190` to `−¥18,648/t`) and `0.59 Mt` (`0.18 + 0.41`) in `Kansai` (`−¥1,636/t`). **`Shikoku`** is Japan's sole all-band trap (`+1.02 Mt`, `19.4%–63.8%` `dPhy` across all 8 sector-band rows).
2. **`AvgCI` dramatically hides marginal traps in `USD` and understates them in `AUD`:** On `Fix50 + pwl_90`, `USD` `AvgCI` reports **`−2.59 Mt` net / `+6.61 Mt` trap** (masking `ERCOT HB_WEST` `+1.74 Mt` and `NYISO NYC` `+0.69 Mt` as `0.00 Mt` `AvgCI` traps while overstating `HB_WEST` cuts by `50×`: `−2.01` vs `−0.04 Mt`). In `JPY`, `AvgCI` reports `−3.26 Mt` net / `+0.55 Mt` trap (vs `−3.86 / +1.20` physical).
3. **Curtailment-saturation check (`El / Curt`) proves unit-marginal `PhysM` cannot scale linearly to full-sector loads:** Implied `Fix50 + pwl_90` electricity demand exceeds observed annual wind+solar curtailment in **8 of 9 grids with curtailment records** — `AU SA1` is the **sole unsaturated grid (`0.6×`, `1.07 / 1.67 TWh`)**. Ratios hit **`1.8×–3.4×`** in `VIC1/NSW1/QLD1` and `ERCOT HB_WEST` (`23.93 / 6.96 TWh`), **`12.4×`** in `JP Kyushu` (`12.10 / 0.98 TWh`), **`30.2×`** in `JP Shikoku` (`4.51 / 0.15 TWh`), and **`137.1×`** in `JP Kansai` (`16.55 / 0.12 TWh`). `JP Tokyo` draws `22.17 TWh` against **`0.00 TWh`** curtailment.
4. **Waste heat (`40 °C`, `WH40`) leaves no `<100 °C` trap in the `Food/Bev` and `Paper` runs (`12/12` grids net-negative; `5` had an air-source trap), leaving only coal-heavy `AU` east-coast `100–200 °C` trapped:** Evaluated on `Food/Bev` and `Paper` under `Fix50 + pwl_90` (`0.8 MW_e / 8 MWh_th`), **`WH40 <100 °C` (`COP = 3.50`)** flips **every** grid net-negative (`MISO −28.9%` to `−29.0%`, `Shikoku −29.7%` to `−30.6%`, `VIC1 −4.0%`, `NSW1 −12.6%` to `−14.1%`, `QLD1 −24.9%` to `−26.0%`). **`WH40 100–200 °C` (`COP = 2.55`)** flips **all 4 `JPY` areas negative-cost** (`−¥2,764` to `−¥280,794/t`) plus all 4 `USD` grids and `AU SA1` (`−32.8%` to `−36.4%`) — **only `AU VIC1` (`+33.6%` to `+35.0%`), `AU NSW1` (`+21.0%` to `+22.5%`), and `AU QLD1` (`+5.3%` to `+7.7%`) remain trapped even with free `40 °C` waste heat.**

---

## 1. Data Sources, SHA-256 Provenance & `<200 °C` Demand Anchors

### Reproduction & Source Files

```bash
python3 -u projects/industrial-heat/marginal/na_apac_sector_macc.py
```

- **Script / captured log:** [na_apac_sector_macc.py](na_apac_sector_macc.py) (`639` lines), `/tmp/rgw_heat/na_apac_macc/run_out.txt` (`177` lines, `EXIT=0`).
- **New zero-auth open files downloaded to `/tmp/rgw_heat/na_apac_macc/`:**
  - `mecs2022_table5_2.xlsx` (`237,815 B`, SHA-12 **`c274dcb23e80`**) — EIA MECS 2022 Table 5.2 (Released Aug 2025, `TBtu_HHV` end-use fuel: Residual, Distillate, Natural Gas, HGL, Coal; black liquor/`Other` excluded) for `Conventional Boiler Use`, `CHP and/or Cogeneration Process`, and `Process Heating`.
  - `mecs2022_table3_2.xlsx` (`126,641 B`, SHA-12 **`bf0682d6ffb8`**) — EIA MECS 2022 Table 3.2 Census-region manufacturing total fuel shares (`Northeast 0.08093`, `Midwest 0.26763`, `South 0.52763`, `West 0.12375`; sum `0.99994`).
  - *(Note: `mecs2022_table5_1.xlsx`, `241,650 B`, SHA-12 `821e54bea803`, was fetched alongside Table 5.2 and is unused by `na_apac_sector_macc.py`.)*
- **Reused read-only verified caches:**
  - `IEA HPT Annex 58 Task 1` (`/tmp/rgw_heat/real_load/annex58_task1.pdf`, SHA-12 `f1bf99eb2d77`, §4.9.2, p. 110): Japan `<200 °C` industrial heat = `1,250 PJ/yr = 347.22 TWh_th/yr` (`28%` of total).
  - `VEA 2016` load profiles (`tsv` SHA-12 **`0e4a6f0394eb`**, `master` SHA-12 **`72dd993fc428`**): `Food/Bev` = `VEA_33 2-shift wd`, `Paper` & `Chem<200C` = `Flat (baseline)`, `Light/Text` = `VEA_62 1-shift day`.
  - Grid caches from [us_spp_nyiso.py](us_spp_nyiso.py), [ca_isone_dispatch.py](ca_isone_dispatch.py), [au_dispatch.py](au_dispatch.py) (`workspace/agy/industrial-heat/au/nem_cache.npz`), [jp_dispatch.py](jp_dispatch.py) (`/tmp/rgw_heat/jp/`), [global_eboiler_revneut.py](global_eboiler_revneut.py) (native-currency `DEA` cost scaling with zero FX pooling), and [ercot_dispatch.py](ercot_dispatch.py) (`2023 SCED` plant-level wind+solar curtailment `6.956 TWh`).
  - **Australia `DCCEEW` anchor:** `Australian Energy Flows 2024–25` (`403 PJ` manufacturing fossil fuel = `258 PJ` gas + `79 PJ` coal + `66 PJ` oil; `109 PJ` bio/bagasse excluded), `× 0.45` top-down `<200 °C` share (`ARENA/ITP Thermal 2019` band structure) `× 0.81` (`η_HHV`, `= 0.90 LHV`) = `40.80 TWh_th/yr` national. State shares of `5,871.7 PJ` primary energy (`NSW 1,441.2`, `QLD 1,438.8`, `VIC 1,183.7`, `SA 287.3` → `4,351.0 PJ = 74.1%` NEM-4; `WA/TAS/NT` excluded). *(Note: `energy.gov.au` `Table F` XLSX timed out over HTTP/2 and `--http1.1`; no scraping or bypass attempted.)*

### EIA MECS 2022 Table 5.2 U.S. Anchor (`TBtu_HHV` → `TWh_th` at `η_HHV = 0.81`)

| Sector | NAICS | Fuel (`TBtu_HHV`) | `f_<100°C / f_100–200°C` | `<100 °C` (`TWh_th`) | `100–200 °C` (`TWh_th`) | Total `<200 °C` (`TWh_th`) |
|---|---|---:|---:|---:|---:|---:|
| `Food/Bev` | `311, 312` | `686.0` | `0.45 / 0.40` | `73.3` | `65.1` | `138.4` |
| `Paper` | `322` | `597.0` | `0.15 / 0.65` | `21.3` | `92.1` | `113.4` |
| `Chem<200C` | `325` | `2,243.0` | `0.10 / 0.35` | `53.2` | `186.4` | `239.6` |
| `Light/Text` | `313–316, 321, 323, 326, 333–339` | `322.0` | `0.40 / 0.35` | `30.6` | `26.8` | `57.3` |
| **Sum (rounded)** | — | **`3,848.0`** | — | **`178.4`** | **`370.4`** | **`548.7`** |

*(Exact unrounded sector sum = `548.73 TWh_th`. Temperature-band shares follow literature NREL McMillan & Ruth 2019 / Annex 58 splits; Australia and Japan use indicative sector weights — AU: Food `45%`, Paper `15%`, Chem `25%`, Light/Text `15%`; JP: `22% / 18% / 35% / 25%` — with within-sector `<100 / 100–200 °C` ratios `53/47`, `19/81`, `22/78`, `53/47`.)*

### Modeled 12-Grid Addressable Heat, Emission Factors & Tariff Inputs

| Grid (`Cur`) | Heat (`TWh_th`) | Scaling Basis (`w`) | `AvgCI` / `PhysCI` (`kg/MWh`, label) | Gas (`native/MWh_th`, `kg/MWh_th`) | Tax (`native/MWh`) | `Legacy` (`R_ref/yr`) | Curt (`TWh`) |
|---|---:|---|---|---|---:|---|---:|
| `ERCOT HB_WEST` (`USD`) | `74.18` | `MECS22 So(0.528)×0.256 = 0.1352` (`486.8/~1,900 TWh`) | `286.7 / 462.8` (`Curt1k(f=0.993)`) | `13.87`, `223.5` | `0.00` | `Oncor4CP+80r` (`32,483`) | `6.96`* |
| `MISO MEC.ALTW` (`USD`) | `73.43` | `MECS22 Mi(0.268)×0.500 = 0.1338` (`50%` MW proxy) | `417.5 / 518.5` (`CurtNL(MN+IA)`) | `26.93`, `223.5` | `0.00` | `XcelA14_50r` (`64,464`) | `n/a` |
| `ISO-NE BOS` (`USD`) | `10.24` | `MECS22 No(0.081)×0.231 = 0.0187` (`115.3/~500 TWh`) | `245.2 / 258.0` (`dNL`) | `60.45`, `223.5` | `0.00` | `EvG3+FCA16` (`144,715`) | `n/a` |
| `NYISO NYC` (`USD`) | `13.78` | `MECS22 No(0.081)×0.310 = 0.0251` (`155.1/~500 TWh`) | `229.9 / 305.9` (`CurtNL(NY)`) | `48.60`, `223.5` | `0.00` | `ConEd_SC9_LT` (`234,842`) | `n/a` |
| `AU SA1` (`AUD`) | `2.00` | `DCCEEW 403×0.45×0.81×0.0489` | `135.2 / 433.7` (`Curt1000`) | `66.67`, `229.0` | `14.50` | `SAPN_LBAD` (`316,074`) | `1.67` |
| `AU VIC1` (`AUD`) | `8.23` | `DCCEEW 403×0.45×0.81×0.2016` | `716.1 / 843.7` (`Curt1000`) | `66.67`, `229.0` | `14.50` | `Citi_CLLV1` (`71,280`) | `2.50` |
| `AU NSW1` (`AUD`) | `10.02` | `DCCEEW 403×0.45×0.81×0.2454` | `596.8 / 743.9` (`Curt1000`) | `66.67`, `229.0` | `14.50` | `Ausg_EA305` (`157,462`) | `1.84` |
| `AU QLD1` (`AUD`) | `10.00` | `DCCEEW 403×0.45×0.81×0.2450` | `658.3 / 666.4` (`Curt1000`) | `66.67`, `229.0` | `14.50` | `EA305_proxy` (`157,462`) | `1.41` |
| `JP Kyushu` (`JPY`) | `33.53` | `Annex58 1,250 PJ × 86.9/900 = 0.0966` | `301.2 / 316.4` (`Curt1000`) | `11,220.88`, `218.6` | `3,618.18` | `Kyuden_TD_HV` (`10,366,202`) | `0.98` |
| `JP Tokyo` (`JPY`) | `108.57` | `Annex58 1,250 PJ × 281.4/900 = 0.3127` | `416.5 / 305.1` (`Curt1000`) | `11,220.88`, `218.6` | `3,618.18` | `TEPCO_PG_HV` (`8,286,500`) | `0.00` |
| `JP Kansai` (`JPY`) | `54.25` | `Annex58 1,250 PJ × 140.6/900 = 0.1562` | `246.9 / 198.1` (`Curt1000`) | `11,220.88`, `218.6` | `3,618.18` | `HV_TD_proxy` (`10,366,202`) | `0.12` |
| `JP Shikoku` (`JPY`) | `9.83` | `Annex58 1,250 PJ × 25.5/900 = 0.0283` | `449.9 / 499.3` (`Curt1000`) | `11,220.88`, `218.6` | `3,618.18` | `HV_TD_proxy` (`10,366,202`) | `0.15` |

*\*`ERCOT HB_WEST` curtailment uses `2023 SCED` plant-level wind+solar (`6.956 TWh`, [ERCOT.md](ERCOT.md) §1). **Excluded regions:** U.S. `West` (`0.12375`) and **all `PJM`**; AU `WA/TAS/NT` (`25.9%` of primary energy; `NEM-4` sum = `7.42 TWh` curt); JP `Tohoku` (`79.69 TWh` dem, `0.536 TWh` curt), `Hokkaido` (`30.10 TWh`, `0.016 TWh`), plus `Chubu/Chugoku/Hokuriku/Okinawa` (`4` covered JP areas = `534.41 / 900 TWh = 59.4%`, `1.25 TWh` curt). `JPY` floor exemption applies at `≤ 10.01 JPY/MWh` (`0.01 JPY/kWh`); `USD`/`AUD` at `≤ 0.0`.*

---

## 2. Grid-Level `Legacy` vs `Fix50 + pwl_90` Summary & Curtailment Saturation

| Grid (`Cur`) | Regime | `NetPhy` (`Mt`) | `TrapPhy` (`Mt`) | `NetAvg` (`Mt`) | `TrapAvg` (`Mt`) | `El` (`TWh`) | `El / Curt` |
|---|---|---:|---:|---:|---:|---:|---:|
| `ERCOT HB_WEST` (`USD`) | `legacy` | `−0.04` | `+1.70` | `−2.02` | `+0.00` | `23.78` | `3.4×` |
| `ERCOT HB_WEST` (`USD`) | `Fix50+pwl90` | `−0.04` | `+1.74` | `−2.01` | `+0.00` | `23.93` | **`3.4×`** |
| `MISO MEC.ALTW` (`USD`) | `legacy` | `−0.00` | `+1.08` | `−0.00` | `+0.17` | `6.86` | `n/a` |
| `MISO MEC.ALTW` (`USD`) | `Fix50+pwl90` | `−0.00` | **`+13.81`** | `−0.00` | `+6.55` | `47.78` | `n/a` |
| `ISO-NE BOS` (`USD`) | `legacy` | `−0.16` | `+0.00` | `−0.19` | `+0.00` | `1.14` | `n/a` |
| `ISO-NE BOS` (`USD`) | `Fix50+pwl90` | `−0.17` | `+0.34` | `−0.22` | `+0.06` | `6.55` | `n/a` |
| `NYISO NYC` (`USD`) | `legacy` | `−0.00` | `+0.00` | `−0.00` | `+0.00` | `0.00` | `n/a` |
| `NYISO NYC` (`USD`) | `Fix50+pwl90` | `−0.13` | `+0.69` | `−0.36` | `+0.00` | `7.84` | `n/a` |
| **`USD` 4-grid sum** | `legacy` / **`Fix50`** | `−0.20` / **`−0.34`** | `+2.78` / **`+16.58`** | `−2.21` / `−2.59` | `+0.17` / `+6.61` | `31.78` / `86.10` | — |
| `AU SA1` (`AUD`) | `legacy` | `−0.05` | `+0.00` | `−0.08` | `+0.00` | `0.43` | `0.3×` |
| `AU SA1` (`AUD`) | `Fix50+pwl90` | `−0.02` | `+0.05` | `−0.15` | `+0.00` | `1.07` | **`0.6×`** |
| `AU VIC1` (`AUD`) | `legacy` | `−0.00` | `+1.46` | `−0.00` | `+1.21` | `2.93` | `1.2×` |
| `AU VIC1` (`AUD`) | `Fix50+pwl90` | `−0.00` | **`+1.98`** | `−0.00` | `+2.00` | `4.55` | **`1.8×`** |
| `AU NSW1` (`AUD`) | `legacy` | `−0.00` | `+0.88` | `−0.00` | `+1.00` | `3.36` | `1.8×` |
| `AU NSW1` (`AUD`) | `Fix50+pwl90` | `−0.00` | `+1.42` | `−0.00` | `+1.35` | `4.47` | **`2.4×`** |
| `AU QLD1` (`AUD`) | `legacy` | `−0.00` | `+0.72` | `−0.00` | `+1.42` | `3.96` | `2.8×` |
| `AU QLD1` (`AUD`) | `Fix50+pwl90` | `−0.00` | `+1.13` | `−0.00` | `+1.74` | `4.84` | **`3.4×`** |
| **`AUD` 4-grid sum** | `legacy` / **`Fix50`** | `−0.05` / **`−0.02`** | `+3.06` / **`+4.58`** | `−0.08` / `−0.15` | `+3.63` / `+5.09` | `10.68` / `14.93` | — |
| `JP Kyushu` (`JPY`) | `legacy` | `−0.47` | `+0.00` | `−0.77` | `+0.00` | `5.50` | `5.6×` |
| `JP Kyushu` (`JPY`) | `Fix50+pwl90` | `−0.47` | `+0.08` | `−1.25` | `+0.00` | `12.10` | **`12.4×`** |
| `JP Tokyo` (`JPY`) | `legacy` | `−1.64` | `+0.00` | `−0.11` | `+0.00` | `16.96` | `n/a` |
| `JP Tokyo` (`JPY`) | `Fix50+pwl90` | **`−1.63`** | `+0.10` | `−0.05` | `+0.21` | `22.17` | `n/a` |
| `JP Kansai` (`JPY`) | `legacy` | `−1.69` | `+0.00` | `−1.50` | `+0.00` | `8.73` | `72.3×` |
| `JP Kansai` (`JPY`) | `Fix50+pwl90` | **`−1.76`** | `+0.00` | `−1.96` | `+0.00` | `16.55` | **`137.1×`** |
| `JP Shikoku` (`JPY`) | `legacy` | `−0.00` | `+0.19` | `−0.00` | `+0.02` | `1.67` | `11.2×` |
| `JP Shikoku` (`JPY`) | `Fix50+pwl90` | `−0.00` | **`+1.02`** | `−0.00` | `+0.34` | `4.51` | **`30.2×`** |
| **`JPY` 4-grid sum** | `legacy` / **`Fix50`** | `−3.80` / **`−3.86`** | `+0.19` / **`+1.20`** | `−2.38` / `−3.26` | `+0.02` / `+0.55` | `32.86` / `55.33` | — |

*(Sums reflect printed 2-decimal rounded grid rows from `/tmp/rgw_heat/na_apac_macc/run_out.txt`; `NYISO NYC` stays `0.00 TWh` electrified under `ConEd_SC9_LT` because demand charges block hybrid switching completely, then shifts `7.84 TWh` under `Fix50 + pwl_90`.)*

---

## 3. Native-Currency `<200 °C` MACC Tables (`Fix50 + pwl_90`, Zero FX Pooling)

### 3A. `USD` Block (`4` U.S. Grids — Net-Negative `0.34 Mt/yr` vs `TRAP +16.58 Mt/yr`)

**All 12 net-negative (`Phys`) rows (`cum = 0.34 MtCO₂/yr`):**

| Grid | Sector | Band (`Tech`) | `TWh_th` | `ΔLCOH` (`$/MWh_th`) | Gas% | `ΔPhy` (`%`, `Mt`) | Abate (`$/tCO₂`) | Cum `Mt` |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `ISO-NE BOS` | `Paper` | `<100C` (`hp90a`) | `0.40` | **`−0.7`** | `20.1%` | `−24.2%` (`−0.02`) | **`−13`** | `0.02` |
| `ISO-NE BOS` | `Chem<200C` | `<100C` (`hp90a`) | `0.99` | **`−0.7`** | `20.1%` | `−24.2%` (`−0.05`) | **`−13`** | `0.08` |
| `ISO-NE BOS` | `Food/Bev` | `<100C` (`hp90a`) | `1.37` | `+2.2` | `24.9%` | `−23.9%` (`−0.07`) | `+42` | `0.15` |
| `ISO-NE BOS` | `Light/Text` | `<100C` (`hp90a`) | `0.57` | `+8.5` | `43.4%` | `−17.2%` (`−0.02`) | `+221` | `0.17` |
| `NYISO NYC` | `Paper` | `<100C` (`hp90a`) | `0.53` | `+15.0` | `20.3%` | `−14.5%` (`−0.02`) | `+463` | `0.19` |
| `NYISO NYC` | `Chem<200C` | `<100C` (`hp90a`) | `1.34` | `+15.0` | `20.3%` | `−14.5%` (`−0.04`) | `+463` | `0.23` |
| `NYISO NYC` | `Food/Bev` | `<100C` (`hp90a`) | `1.84` | `+17.3` | `26.9%` | `−13.8%` (`−0.06`) | `+561` | `0.29` |
| `NYISO NYC` | `Light/Text` | `<100C` (`hp90a`) | `0.77` | `+21.3` | `44.2%` | `−9.8%` (`−0.02`) | `+970` | `0.30` |
| `ERCOT HB_WEST` | `Light/Text` | `<100C` (`hp90a`) | `4.13` | `+22.1` | `53.4%` | `−1.3%` (`−0.01`) | `+7,768` | `0.32` |
| `ERCOT HB_WEST` | `Food/Bev` | `<100C` (`hp90a`) | `9.91` | `+21.5` | `42.9%` | `−0.9%` (`−0.02`) | `+10,662` | `0.34` |
| `ERCOT HB_WEST` | `Paper` | `<100C` (`hp90a`) | `2.87` | `+20.8` | `33.1%` | `−0.4%` (`−0.00`) | `+22,082` | `0.34` |
| `ERCOT HB_WEST` | `Chem<200C` | `<100C` (`hp90a`) | `7.20` | `+20.8` | `33.1%` | `−0.4%` (`−0.01`) | `+22,082` | `0.34` |

**Top 10 `USD` `TRAP` rows (`Phys` increase vs gas; total `+16.58 MtCO₂/yr`):**

| Grid | Sector | Band (`Tech`) | `TWh_th` | `ΔLCOH` (`$/MWh_th`) | Gas% | `ΔPhy` (`%`, `Mt`) |
|---|---|---|---:|---:|---:|---:|
| `MISO MEC.ALTW` | `Chem<200C` | `100-200C` (`eb`) | `24.94` | **`−0.7`** | `25.8%` | **`+112.9%` (`+6.29`)** |
| `MISO MEC.ALTW` | `Paper` | `100-200C` (`eb`) | `12.33` | **`−0.7`** | `25.8%` | **`+112.9%` (`+3.11`)** |
| `MISO MEC.ALTW` | `Food/Bev` | `100-200C` (`eb`) | `8.72` | `+0.8` | `36.7%` | `+96.0%` (`+1.87`) |
| `ERCOT HB_WEST` | `Chem<200C` | `100-200C` (`eb`) | `25.19` | `+4.3` | `66.6%` | `+16.5%` (`+0.93`) |
| `MISO MEC.ALTW` | `Food/Bev` | `<100C` (`hp90a`) | `9.81` | `+13.3` | `21.6%` | `+33.9%` (`+0.74`) |
| `MISO MEC.ALTW` | `Chem<200C` | `<100C` (`hp90a`) | `7.13` | `+11.0` | `8.4%` | `+41.2%` (`+0.66`) |
| `MISO MEC.ALTW` | `Light/Text` | `100-200C` (`eb`) | `3.58` | `+2.5` | `48.6%` | `+78.6%` (`+0.63`) |
| `ERCOT HB_WEST` | `Paper` | `100-200C` (`eb`) | `12.45` | `+4.3` | `66.6%` | `+16.5%` (`+0.46`) |
| `NYISO NYC` | `Chem<200C` | `100-200C` (`eb`) | `4.68` | `+10.1` | `35.3%` | `+34.2%` (`+0.36`) |
| `ERCOT HB_WEST` | `Food/Bev` | `100-200C` (`eb`) | `8.81` | `+4.9` | `70.9%` | `+14.0%` (`+0.28`) |

### 3B. `AUD` Block (`4` NEM Grids — Net-Negative `0.02 Mt/yr` vs `TRAP +4.58 Mt/yr`)

**All 4 net-negative (`Phys`) rows (`cum = 0.02 MtCO₂/yr`, exclusively `AU SA1`):**

| Grid | Sector | Band (`Tech`) | `TWh_th` | `ΔLCOH` (`AUD/MWh_th`) | Gas% | `ΔPhy` (`%`, `Mt`) | Abate (`AUD/tCO₂`) | Cum `Mt` |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `AU SA1` | `Paper` | `<100C` (`hp90a`) | `0.06` | `+8.9` | `19.1%` | `−13.8%` (`−0.00`) | `+281` | `0.00` |
| `AU SA1` | `Chem<200C` | `<100C` (`hp90a`) | `0.11` | `+8.9` | `19.1%` | `−13.8%` (`−0.00`) | `+281` | `0.01` |
| `AU SA1` | `Food/Bev` | `<100C` (`hp90a`) | `0.48` | `+15.5` | `30.6%` | `−11.6%` (`−0.01`) | `+583` | `0.02` |
| `AU SA1` | `Light/Text` | `<100C` (`hp90a`) | `0.16` | `+21.5` | `46.1%` | `−11.9%` (`−0.00`) | `+789` | `0.02` |

**Top 10 `AUD` `TRAP` rows (`Phys` increase vs gas; total `+4.58 MtCO₂/yr`):**

| Grid | Sector | Band (`Tech`) | `TWh_th` | `ΔLCOH` (`AUD/MWh_th`) | Gas% | `ΔPhy` (`%`, `Mt`) |
|---|---|---|---:|---:|---:|---:|
| `AU VIC1` | `Chem<200C` | `100-200C` (`eb`) | `1.60` | **`−26.0`** | `31.2%` | **`+141.5%` (`+0.52`)** |
| `AU VIC1` | `Food/Bev` | `100-200C` (`eb`) | `1.74` | **`−21.1`** | `39.1%` | **`+126.9%` (`+0.51`)** |
| `AU NSW1` | `Chem<200C` | `100-200C` (`eb`) | `1.95` | `−4.1` | `49.3%` | `+78.7%` (`+0.35`) |
| `AU VIC1` | `Paper` | `100-200C` (`eb`) | `1.00` | **`−26.0`** | `31.2%` | **`+141.5%` (`+0.32`)** |
| `AU NSW1` | `Food/Bev` | `100-200C` (`eb`) | `2.12` | `−0.4` | `57.3%` | `+65.1%` (`+0.32`) |
| `AU QLD1` | `Chem<200C` | `100-200C` (`eb`) | `1.95` | `−11.2` | `44.1%` | `+67.3%` (`+0.30`) |
| `AU VIC1` | `Food/Bev` | `<100C` (`hp90a`) | `1.96` | `+4.5` | `28.2%` | `+66.2%` (`+0.30`) |
| `AU QLD1` | `Food/Bev` | `100-200C` (`eb`) | `2.11` | `−6.7` | `52.3%` | `+55.8%` (`+0.27`) |
| `AU NSW1` | `Food/Bev` | `<100C` (`hp90a`) | `2.39` | `+18.3` | `25.6%` | `+48.1%` (`+0.26`) |
| `AU NSW1` | `Paper` | `100-200C` (`eb`) | `1.22` | `−4.1` | `49.3%` | `+78.7%` (`+0.22`) |

### 3C. `JPY` Block (`4` FY2025 Areas — Net-Negative `3.86 Mt/yr` vs `TRAP +1.20 Mt/yr`)

**Top 14 net-negative (`Phys`) rows (`cum = 3.84` of `3.86 MtCO₂/yr` total; `0.02 Mt` omitted beyond rank 14):**

| Grid | Sector | Band (`Tech`) | `TWh_th` | `ΔLCOH` (`JPY/MWh_th`) | Gas% | `ΔPhy` (`%`, `Mt`) | Abate (`JPY/tCO₂`) | Cum `Mt` |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `JP Kyushu` | `Paper` | `<100C` (`hp90a`) | `1.15` | **`−751.2`** | `2.3%` | `−18.4%` (`−0.05`) | **`−18,648`** | `0.05` |
| `JP Kyushu` | `Chem<200C` | `<100C` (`hp90a`) | `2.58` | **`−751.2`** | `2.3%` | `−18.4%` (`−0.10`) | **`−18,648`** | `0.15` |
| `JP Kyushu` | `Food/Bev` | `<100C` (`hp90a`) | `3.91` | **`−354.8`** | `6.8%` | `−19.8%` (`−0.17`) | **`−8,190`** | `0.32` |
| `JP Kansai` | `Paper` | `<100C` (`hp90a`) | `1.86` | **`−160.7`** | `3.8%` | `−44.9%` (`−0.18`) | **`−1,636`** | `0.50` |
| `JP Kansai` | `Chem<200C` | `<100C` (`hp90a`) | `4.18` | **`−160.7`** | `3.8%` | `−44.9%` (`−0.41`) | **`−1,636`** | `0.91` |
| `JP Kansai` | `Food/Bev` | `<100C` (`hp90a`) | `6.33` | `+241.2` | `9.7%` | `−43.3%` (`−0.60`) | `+2,549` | `1.51` |
| `JP Kyushu` | `Light/Text` | `<100C` (`hp90a`) | `4.44` | `+401.7` | `27.7%` | `−15.5%` (`−0.15`) | `+11,876` | `1.66` |
| `JP Kansai` | `Light/Text` | `<100C` (`hp90a`) | `7.19` | `+941.9` | `30.8%` | `−32.4%` (`−0.51`) | `+13,307` | `2.17` |
| `JP Tokyo` | `Paper` | `<100C` (`hp90a`) | `3.71` | `+749.0` | `6.0%` | `−21.2%` (`−0.17`) | `+16,167` | `2.34` |
| `JP Tokyo` | `Chem<200C` | `<100C` (`hp90a`) | `8.36` | `+749.0` | `6.0%` | `−21.2%` (`−0.39`) | `+16,167` | `2.73` |
| `JP Tokyo` | `Food/Bev` | `<100C` (`hp90a`) | `12.66` | `+1,066.0` | `12.2%` | `−20.7%` (`−0.57`) | `+23,559` | `3.30` |
| `JP Tokyo` | `Light/Text` | `<100C` (`hp90a`) | `14.39` | `+1,556.9` | `31.4%` | `−15.9%` (`−0.50`) | `+44,856` | `3.80` |
| `JP Kansai` | `Paper` | `100-200C` (`eb`) | `7.91` | `+914.4` | `77.8%` | `−0.7%` (`−0.01`) | `+559,287` | `3.81` |
| `JP Kansai` | `Chem<200C` | `100-200C` (`eb`) | `14.81` | `+914.4` | `77.8%` | `−0.7%` (`−0.02`) | `+559,287` | `3.84` |

**Top 10 `JPY` `TRAP` rows (`Phys` increase vs gas; total `+1.20 MtCO₂/yr`):**

| Grid | Sector | Band (`Tech`) | `TWh_th` | `ΔLCOH` (`JPY/MWh_th`) | Gas% | `ΔPhy` (`%`, `Mt`) |
|---|---|---|---:|---:|---:|---:|
| `JP Shikoku` | `Chem<200C` | `100-200C` (`eb`) | `2.68` | `+214.4` | `54.0%` | **`+63.8%` (`+0.37`)** |
| `JP Shikoku` | `Paper` | `100-200C` (`eb`) | `1.43` | `+214.4` | `54.0%` | **`+63.8%` (`+0.20`)** |
| `JP Shikoku` | `Food/Bev` | `100-200C` (`eb`) | `1.02` | `+307.0` | `56.8%` | `+59.6%` (`+0.13`) |
| `JP Shikoku` | `Light/Text` | `100-200C` (`eb`) | `1.15` | `+377.7` | `62.1%` | `+51.4%` (`+0.13`) |
| `JP Shikoku` | `Food/Bev` | `<100C` (`hp90a`) | `1.15` | `−746.6` | `5.3%` | `+24.0%` (`+0.06`) |
| `JP Shikoku` | `Light/Text` | `<100C` (`hp90a`) | `1.30` | `+164.0` | `27.6%` | `+19.4%` (`+0.06`) |
| `JP Shikoku` | `Chem<200C` | `<100C` (`hp90a`) | `0.76` | `−1,078.9` | `2.5%` | `+28.5%` (`+0.05`) |
| `JP Tokyo` | `Chem<200C` | `100-200C` (`eb`) | `29.64` | `+1,217.2` | `93.3%` | `+0.6%` (`+0.04`) |
| `JP Kyushu` | `Chem<200C` | `100-200C` (`eb`) | `9.15` | `+434.8` | `69.5%` | `+1.8%` (`+0.04`) |
| `JP Tokyo` | `Paper` | `100-200C` (`eb`) | `15.83` | `+1,217.2` | `93.3%` | `+0.6%` (`+0.02`) |

---

## 4. `WH40` Waste-Heat Sensitivity (`Food/Bev` & `Paper`, `Fix50 + pwl_90`)

Modeled at fixed `0.8 MW_e / 8 MWh_th` using `hp120a` equipment CAPEX/FOM/VOM proxy (`COP = 3.50` `<100 °C`, `COP = 2.55` `100–200 °C`). **`0/24` `<100 °C` rows trap (`12/12` grids net-negative); `6/24` `100–200 °C` rows remain trapped (`AU VIC1`, `NSW1`, `QLD1` only):**

| Grid (`Cur`) | `Food/Bev <100C` (`wh3.50`): `ΔLCOH`, `ΔPhy`, `Ab/t` | `Paper <100C` (`wh3.50`): `ΔLCOH`, `ΔPhy`, `Ab/t` | `Food/Bev 100–200C` (`wh2.55`): `ΔLCOH`, `ΔPhy`, `Ab/t` | `Paper 100–200C` (`wh2.55`): `ΔLCOH`, `ΔPhy`, `Ab/t` |
|---|---|---|---|---|
| `ERCOT HB_WEST` (`USD`) | `+32.8`, `−40.5%` (`−0.90`), `+362/t` | `+32.4`, `−41.6%` (`−0.27`), `+349/t` | `+25.6`, `−17.5%` (`−0.34`), `+655/t` | `+25.0`, `−18.9%` (`−0.52`), `+594/t` |
| `MISO MEC.ALTW` (`USD`) | `+22.6`, `−29.0%` (`−0.64`), `+347/t` | `+21.4`, `−28.9%` (`−0.18`), `+331/t` | `+15.8`, `−4.2%` (`−0.08`), `+1,697/t` | `+14.3`, `−3.2%` (`−0.09`), `+1,977/t` |
| `ISO-NE BOS` (`USD`) | `+4.0`, `−62.7%` (`−0.19`), `+28/t` | `+2.5`, `−63.5%` (`−0.06`), `+17/t` | `+0.7`, `−47.4%` (`−0.13`), `+7/t` | **`−1.1`**, `−48.6%` (`−0.19`), **`−10/t`** |
| `NYISO NYC` (`USD`) | `+20.9`, `−54.4%` (`−0.22`), `+172/t` | `+19.2`, `−56.2%` (`−0.07`), `+153/t` | `+16.7`, `−37.3%` (`−0.14`), `+200/t` | `+15.0`, `−39.1%` (`−0.20`), `+172/t` |
| `AU SA1` (`AUD`) | `+22.1`, `−53.3%` (`−0.06`), `+181/t` | `+20.7`, `−54.4%` (`−0.01`), `+166/t` | `+15.5`, `−32.8%` (`−0.03`), `+207/t` | `+11.3`, `−36.4%` (`−0.02`), `+136/t` |
| `AU VIC1` (`AUD`) | `+10.2`, `−4.0%` (`−0.02`), `+1,111/t` | `+8.2`, `−4.0%` (`−0.00`), `+905/t` | `+3.7`, **`+35.0%` (`+0.14`)**, `n/a` | `−0.6`, **`+33.6%` (`+0.08`)**, `n/a` |
| `AU NSW1` (`AUD`) | `+19.4`, `−12.6%` (`−0.07`), `+672/t` | `+18.0`, `−14.1%` (`−0.01`), `+556/t` | `+15.5`, **`+22.5%` (`+0.11`)**, `n/a` | `+11.4`, **`+21.0%` (`+0.06`)**, `n/a` |
| `AU QLD1` (`AUD`) | `+16.0`, `−24.9%` (`−0.14`), `+281/t` | `+15.1`, `−26.0%` (`−0.02`), `+253/t` | `+11.7`, **`+7.7%` (`+0.04`)**, `n/a` | `+7.4`, **`+5.3%` (`+0.01`)**, `n/a` |
| `JP Kyushu` (`JPY`) | `−1,494.4`, `−57.9%` (`−0.49`), `−11,808/t` | `−1,592.6`, `−57.3%` (`−0.14`), `−12,715/t` | `−1,446.1`, `−40.7%` (`−0.31`), `−16,273/t` | `−1,696.9`, `−40.3%` (`−0.43`), `−19,274/t` |
| `JP Tokyo` (`JPY`) | `−548.6`, `−58.7%` (`−1.62`), `−4,277/t` | `−723.5`, `−58.7%` (`−0.48`), `−5,638/t` | `−257.8`, `−42.7%` (`−1.05`), `−2,764/t` | `−517.4`, `−43.2%` (`−1.49`), `−5,481/t` |
| `JP Kansai` (`JPY`) | `−1,009.5`, `−70.9%` (`−0.98`), `−6,518/t` | `−1,226.6`, `−70.8%` (`−0.29`), `−7,929/t` | `−916.7`, `−59.6%` (`−0.73`), `−7,040/t` | `−1,227.1`, `−59.9%` (`−1.04`), `−9,376/t` |
| `JP Shikoku` (`JPY`) | `−1,713.3`, `−30.6%` (`−0.08`), `−25,639/t` | `−1,769.2`, `−29.7%` (`−0.02`), `−27,274/t` | `−1,733.2`, `−4.7%` (`−0.01`), `−168,730/t` | `−1,919.9`, `−3.1%` (`−0.01`), `−280,794/t` |

*(Absolute `LCOH` levels and gas shares are recorded verbatim in `/tmp/rgw_heat/na_apac_macc/run_out.txt`, lines 119–167; `JP` gas shares drop to `0.0%–2.6%` across all 16 `WH40` rows.)*

---

## 5. Solver Verification & Honest Limitations

- **Self-checks (`run_out.txt:176-177`):** Every solve (including all `48` `WH40` runs) asserts direct tariff re-billing `|rebill − opt| < 1.0` native unit, `max_sim < 1e-5`, `hb < 1e-5`, and `sb < 1e-5` inside `solve_hybrid_lazy_milp`. Reported aggregate trackers: **`lazy_milp_cases = 2` (`total_bins = 45`, counted across all solves incl. `WH40`)**, **`max|rebill−opt| = 0.000010`**, **`max_sim = 0.00e+00`** (max trackers accumulated over the `192` main `(grid × regime × sector × band)` solves). `ALL NA_APAC_SECTOR_MACC SELF-CHECKS PASSED.`
- **Methodological & data limits (must not be overclaimed):**
  1. **Unit-marginal prices & MEFs:** Fixed `2025` spot prices and static `MEF`s cannot capture equilibrium price feedback or curtailment exhaustion; `El/Curt = 1.8×–137.1×` invalidates linear scaling beyond `~1×` curtailment without new clean buildout.
  2. **Within-year `pwl_90`:** Calibrated on static `2025` `nl` (same year as dispatch), unlike EU `2024→2025` out-of-sample tests in [SECTOR_DECARB_MACC.md](SECTOR_DECARB_MACC.md).
  3. **Demand-anchor simplifications:** `EIA MECS 2022` suppressed cells (`Q`, `*`, `D`, `W`, `NA`) are mapped to `0.0`; U.S. BA shares use approximate Census regional electricity totals (`~500 / ~1,900 TWh`, `MISO = 50%` Midwest proxy); `AU` uses top-down `45%` (`Table F` XLSX timed out) and state primary-energy shares; `JP` uses a `~900 TWh` national electricity proxy and indicative sector shares.
  4. **Tariff & gas proxies:** `AU QLD1` applies `Ausgrid EA305` (`NSW1`) proxy; `JP Kansai` and `Shikoku` apply `Kyuden HV` (`Kyushu`) proxy; `MISO MEC.ALTW` uses `MN $6.63/Mcf` industrial gas; `ERCOT HB_WEST` uses `EIA-930` emission factors plus `2023 SCED` curtailment; `WH40` uses `hp120a` CAPEX proxy and fixed `COP = 3.50 / 2.55` (no free-waste-heat availability cap or piping CAPEX).
  5. **Epistemic boundary:** Technical addressable potential only — no adoption forecast, grid-connection CAPEX/upgrade queuing, brownfield retrofit cost, metered customer bill, human expert review, or realized emissions reduction.
