# Real metered industrial loads, measured VFD HTHP curves & TES vs Li-ion audit (2025)

**P5 · Closing the open realism check in `GLOBAL.md` by testing [`PROCESS_REALISM.md`](PROCESS_REALISM.md) and tariff reforms against 6 real accounting-grade metered German factories (`VEA 2016`, `CC BY 4.0`, `Zenodo 13734730`), 2 real laboratory/field measured VFD heat-pump datasets (`R290`, `Zenodo 24335805`; industrial `R717` dairy HTHP, `Zenodo 14802917`), and Danish Energy Agency (DEA) / IEA HPT Annex 58 `2025` cost and efficiency catalogues across `FR`, `DE-LU`, `ES`, and `AU SA1`.**

All core P5 tariff rankings and sign splits survive real metered industrial loads — **yet real measured VFD compressor maps expose a lift-dependent reversal in [`PROCESS_REALISM.md`](PROCESS_REALISM.md)'s flat-load part-load finding, and DEA 2025 capital costs reveal why `HP + TES` vs `HP + Li-ion NMC` nearly tie on pure flat-load NPV while `TES` dominates on CO₂ (`2.5–4.0 pp` for `DEA 141`, `0.9–2.0 pp` for `P5 TES`) and variable-load sizing:**

1. **Real metered factories (`VEA 2016`, `LF = 0.233–0.654`) preserve *every* core P5 sign and amplify `FR top200_nl` gains — while showing synthetic rectangular shift controls over-penalize daytime loads.** Across all 6 real manufacturing sites (zero NaNs, 15-min → hourly, weekday-aligned to 2025), wholesale `8 MWh_th` TES remains deeply CO₂-negative in **`FR` (`−22.6%` to `−29.2%` `CurtNL`)**, **`ES` (`−5.3%` to `−7.2%` `CurtF`)**, and **`AU SA1` (`−18.6%` to `−23.9%` `C100`)**. In France, replacing `TURPE 7 LU` with revenue-neutral `top200_nl` adds **`+€21k to +€33k/yr` (`+37.7%` to `+49.7%`)** across *every* real metered site (`VEA_33 2-shift`: `€68k → €101k/yr`; `VEA_62 1-shift`: `€67k → €93k/yr`). Critically, real 1-shift `VEA_62` (`LF = 0.233`, nonzero `1 kW` baseload) keeps **far deeper cuts** than `PROCESS_REALISM.md`'s synthetic zero-off `Laundry` (`LF = 0.238`): `ES −7.2%` vs `−4.6%` (deeper than `Flat −6.9%`!) and `SA1 −23.9%` vs `−12.3%` (nearly `2×` deeper).
2. **Real measured `R290` and industrial `R717` VFD curves *reverse* `PROCESS_REALISM.md`'s flat-load bias at high lift (`63 K`), while keeping knife-edge `DE-LU` sign-sensitive (`60` exact HiGHS `672 h` MILPs).** Measured moderate-lift `R290_B7W50` (`43 K` lift, hump `0.58 → 1.072`) mirrors `PROCESS_REALISM.md`'s `opt_std` (`0.55 → 1.07`), confirming that constant-COP LP **overstates** flat-load cuts by `2.4–3.0 pp` (`FR −23.4% → −20.4%`, `ES −8.0% → −5.5%`, `SA1 −21.0% → −18.6%`). By contrast, measured **high-lift `R290_B2W65` (`63 K`, NO mid-load hump: `0.50 → 0.957`, `0.86 → 1.005`) *reverses* that bias**: constant-COP LP **understates** flat-load cuts by **`2.6–3.5 pp`** in `FR`/`ES`/`SA1` and **`4.3 pp`** in `DE-LU` (`FR −23.4% → −26.4%`, `ES −8.0% → −11.5%`, `SA1 −21.0% → −23.6%`, `DE-LU +5.3% → +1.0%`). Real **industrial `R717_dairy` (`196–568 kW_th`, flat `0.984–1.018` across `PLR 0.36–1.00`)** tracks `Naive LP` within `≤ 0.7 pp` on flat load while still deepening `2-shift VEA_33` cuts by **`2.1–3.8 pp`**. On `DE-LU`, `VEA_33 2-shift` flips negative under `opt_std`/`opt_harsh`/`R290_B2W65` (`−0.2%` to `−3.2%`), **yet stays positive under `R290_B7W50` (`+4.1%`) and `R717_dairy` (`+1.1%`)**.
3. **Real measured high-lift Lorenz efficiency (`η_L = 0.367–0.424` on `R290 W65`) materially compresses `90 °C` air-source performance vs `PROCESS_REALISM.md`'s `η_L = 0.50`.** On `FR Lyon 90 °C`, lowering `η_L` from `0.50` to `0.42` cuts mean `COP` from `2.149 → 1.805`, raises `min_cap` from `0.573 → 0.682 MW_e`, lifts annual bills **`+€81.3k/yr` (`+22.1%`, `€368,215 → €449,552`)**, and trims `CurtNL` cuts by **`5.0 pp`** (`−25.56% → −20.57%` `turpe7_lu`; `−25.77% → −21.11%` `top200_nl`).
4. **Equal-heat-service `HP + TES` vs `HP + Li-ion NMC` (`DEA 2025 EUR`, `7%` WACC, flat `1.0 MW_th`, `Const COP = 2.5`) nearly tie on pure annualized cost — because `DEA 302.a`'s `€1,045/kW_th` HP oversizing dominates — yet `TES` wins on *both* bill savings (`+€9.2k to +€12.9k/yr` for `DEA 141`; `+€5.6k to +€7.2k/yr` for `P5 TES`) and CO₂ (`2.5–4.0 pp` for `DEA 141`; `0.9–2.0 pp` for `P5 TES`, flipping `DE-LU` negative!).** Avoiding HP oversizing (`0.40 MW_e` flat HP + `3.2 MWh_e / 0.40 MW_e` Li-ion) yields `€915,077` incremental CAPEX (`€88,239/yr` annualized incl. 10-yr inverter replacement & FOM) vs `€1,075,101` (`€100,960/yr`) for `DEA 302.a + 141` `HP + TES` (`€950,000` / `€104,305/yr` for `P5 mid`). Yet `DEA 141` steel tank's **`98%` RTE** (`vs 91%` AC Li-ion + `€2.13/MWh` VOM) beats Li-ion by **`+€9.2k to +€12.9k/yr` in bill savings** and **`2.5–4.0 pp` in CO₂** (flipping `DE-LU` from **`+1.2%` Li-ion** / `+0.3%` P5-TES to **`−1.3%` DEA-TES!**), cycling Li-ion `354–403` cycles/yr (`7,080–8,060` over `20 yr`, within DEA's `14,000`-cycle limit). Where HP capacity is *already* sized for variable loads (tank-only `€30.5k` DEA / `€400k` P5), `TES` turns strongly NPV-positive (`+€34k to +€81k/yr` on `FR top200_nl`).

All figures are AI-checked modeled LP/MILP dispatches using public `CC BY 4.0` historical measurements and published DEA/IEA catalogues; they do not represent metered boiler steam bills, vendor performance warranties, human expert review, or realized emissions reductions (**zero PJM data used**).

---

## 1. Open datasets, SHA-256 verification & extracted curves

All raw files are cached under `/tmp/rgw_heat/real_load/` (`CC BY 4.0` / open public reuse; zero auth).

| Dataset | Source & license | Size (bytes) | SHA-256 (12-char) | Key audit notes |
|---|---|---:|---|---|
| Real metered industrial loads (sample of 66/5,359 sites) | [VEA Germany 2016, `doi:10.5281/zenodo.13734730`](https://doi.org/10.5281/zenodo.13734730) (`CC BY 4.0`, HTTP 206 `0–25 MB` slice) | `12,092,280` / `437,761` | `0e4a6f0394eb` / `72dd993fc428` | Official accounting **electricity** meters (not boiler steam), `35,136` 15-min pts/site (`0` NaNs, raw kW conservation exact `< 1e-6`), rolled `−120 h` (`2016-01-06 Wed → 2025-01-01 Wed`), trimmed to `8,760 h`, normalized to `8,760 MWh_th/yr` |
| Measured `R290` inverter HP (`20–100 Hz`) | [Zenodo `24335805` v2](https://zenodo.org/records/24335805) (`CC BY 4.0`, GUM `k=2` uncertainties) | `44,453` | `21fbb4255525` | `76` steady-state pts (`5.8–10.4 kW_th` lab twin rolling-piston, `−3..12 °C` brine, `35/50/65 °C` water). Used dimensionless `PLF(PLR)` curves for **`B2W65` (`63 K`, `n=6`, `η_L=0.367..0.424`)** and **`B7W50` (`43 K`, `n=7`, `η_L=0.411..0.467`)**; `pwl_err = 0.0`, quadratic RMSE `0.0086 / 0.0134` |
| Measured industrial `R717` dairy HTHP | [TU Graz, Wernhart et al. 2024, `doi:10.5281/zenodo.14802917`](https://doi.org/10.5281/zenodo.14802917) (`CC BY 4.0`) | `717,125` | `9219283880fe` | `30` measured pts (`196–568 kW_th`, `904–1,800 rpm`, `t_si_in = 58–72 °C`, `COP = 3.453–5.159`); constant-flow subset `V_si ≥ 22 m³/h` (`n = 21`) isolates VFD speed from sink glide (`rmse = 0.0315`, `max_res = 0.0651`, `ref_ratio = 1.016`) |
| DEA Technology Catalogues (`2025 EUR`) | [PyPSA/technology-data](https://github.com/PyPSA/technology-data) mirror of DEA `industrial_process_heat.xlsx` & `energy_storage.xlsx` | `286,909` / `307,918` / `294,350` | `f6130519da17` / `5eaff3f3f242` / `081ce61a92e2` | `302.a` HTHP `≤125 °C` (`25%` min load, direct nominal `€1,044.56/kW_th` = `0.8712 × 1.199`, excl. `20%` indirect share in `pypsa`'s `€1,253.47/kW_th` & omitting incremental `FOM` `€970/MW/yr` 2020 EUR `≈ €1.16k/yr` on `+1 MW_th`, `20 yr`), `141` large steel tank (`98%` RTE, `0.186%/d`, `€3.82/kWh_th`, `40 yr`, `FOM €8.81/MWh/yr` 2020 EUR), `180` Li-ion NMC (`91%` AC RTE, `0.1%/d`, `€250.03/kWh_e + €287.47/kW_e`, `22.5/10 yr`, `14,000` cycles, `FOM €574.24/MW/yr` & `VOM €2.13/MWh` 2020 EUR, `~€0.4–0.5k/yr` VOM); `O&M` fields are 2020 EUR direct from `dea_storage.xlsx` vs 2025 EUR CAPEX |
| IEA HPT Annex 58 Task 1 | [`HPT-AN58-2` (Aug 2023)](https://heatpumpingtechnologies.org/content/uploads/sites/70/2023/09/annex-58-task-1-technologies-task-report.pdf) (`Table 2-2`, pp. 44–45) | `9,964,640` | `f1bf99eb2d77` | Commercial HTHP installed cost without integration: `€200–€1,000/kW_th` (validates P5 `€350/€550/€1,120` tiers; `COMBITHERM` R-1233zd(E) screw cites `17–100%` stepless control) |

**Selected 6 real metered German manufacturing sites (`Sector C`, `VEA 2016`) & measured `PLF(PLR)` knots:**

| Real site | Grid | Raw kW (`min..mean..max`) | `LF` | `Day/Night` | `Wd/We` | Norm max (`MW_th`) | Role |
|---|---|---:|---:|---:|---:|---:|---|
| **`VEA_62 1-shift day`** | `MS/NS` | `1..15..64` | `0.233` | `3.99` | `10.24` | `4.30` | Real analog of synthetic `Laundry` (`0.238`) |
| `VEA_52 1-2 shift` | `MS` | `0..177..453` | `0.389` | `3.44` | `4.20` | `2.57` | Daytime 1–2 shift plant |
| **`VEA_33 2-shift wd`** | `MS` | `35..431..1,052` | `0.410` | `2.06` | `5.36` | `2.44` | Real analog of `Beverage 3121` (`0.435`) |
| `VEA_12 night-heavy` | `MS` | `0..356..681` | `0.522` | `0.78` | `1.95` | `1.92` | Night-biased real load |
| `VEA_38 24/7 cont` | `MS` | `192..1,242..2,335` | `0.532` | `0.95` | `1.11` | `1.88` | Continuous 7-day plant |
| `VEA_6 24/5 baseload` | `MS` | `147..1,419..2,170` | `0.654` | `1.04` | `2.50` | `1.53` | High-baseload 5-day plant |

- **`R290_B2W65` (`63 K`, `PLR_min = 0.272`, `COP_max = 2.250`):** `0.27→0.871, 0.39→0.931, 0.50→0.957, 0.61→0.961, 0.86→1.005, 1.00→1.000`.
- **`R290_B7W50` (`43 K`, `PLR_min = 0.172`, `COP_max = 3.247`):** `0.17→0.942, 0.27→1.021, 0.37→1.057, 0.47→1.063, 0.58→1.072, 0.79→1.042, 1.00→1.000`.
- **`R717_dairy` (`568 kW_th`, `PLR_min = 0.359`, `n=21`):** `0.36→0.984, 0.41→0.984, 0.52→1.018, 1.00→1.000`.

---

## 2. Exp 1: Real metered loads (`8,760 h` LP, `8 MWh_th` TES, `95%` RTE, `0.1%/h` loss, `Const COP = 2.5`)

Read-only local 2025 grids: `FR` (`/tmp/rgw_heat/fr/`), `DE-LU` (`/tmp/rgw_de_heat/`, incl. `€13.03/MWh` levies), `ES` (`workspace/agy/industrial-heat/es/`), `AU SA1` (`workspace/agy/industrial-heat/au/`). Savings in `k` native currency (`EUR` for `FR`/`DE-LU`/`ES`; `AUD` for `SA1`).

| Profile | `Cap (MW_e)` | `FR (CurtNL)` | `DE-LU (CPB)` | `ES (CurtF)` | `SA1 (C100)` | `FR T7_LU` | `FR top200` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Flat (baseline)` | `0.80` | `−30.5% / 65k` | `+0.3% / 83k` | `−6.9% / 75k` | `−25.0% / 217k` | `−28.6% / 53k` | `−30.4% / 78k` |
| **`VEA_62 1-shift day`** | `1.80` | `−24.6% / 60k` | `−1.5% / 76k` | **`−7.2% / 63k`** | **`−23.9% / 143k`** | `−22.9% / 67k` | **`−24.6% / 93k`** |
| `VEA_52 1-2 shift` | `1.08` | `−27.2% / 66k` | `+1.0% / 85k` | `−5.5% / 67k` | `−22.7% / 213k` | `−26.5% / 67k` | `−27.1% / 97k` |
| **`VEA_33 2-shift wd`** | `1.03` | `−27.6% / 66k` | `+1.5% / 84k` | `−5.6% / 70k` | `−21.4% / 220k` | `−26.8% / 68k` | **`−27.6% / 101k`** |
| `VEA_12 night-heavy` | `0.81` | `−22.6% / 53k` | `−0.3% / 69k` | `−5.3% / 62k` | `−18.6% / 205k` | `−22.3% / 53k` | `−22.6% / 74k` |
| `VEA_38 24/7 cont` | `0.80` | `−29.2% / 64k` | `+0.2% / 82k` | `−6.5% / 73k` | `−23.2% / 214k` | `−28.3% / 64k` | `−29.2% / 95k` |
| `VEA_6 24/5 baseload` | `0.80` | `−25.5% / 59k` | `+0.3% / 77k` | `−5.5% / 66k` | `−20.4% / 209k` | `−24.8% / 54k` | `−25.5% / 75k` |

- **`FR Lyon 90 °C` `η_L` sensitivity (`0.8 MW / 8 MWh`, flat):** at `η_L = 0.50` (`mean COP = 2.149`, `min_cap = 0.573 MW_e`), `turpe7_lu` bill `€368,215` (sav `€61,622`, `CurtNL −25.56%`) and `top200_nl` `€347,303` (sav `€82,534`, `−25.77%`). At measured `R290 W65` **`η_L = 0.42`** (`COP = 1.805`, `min_cap = 0.682 MW_e`), `turpe7_lu` jumps to **`€449,552`** (sav `€62,159`, **`−20.57%`**) and `top200_nl` to **`€432,750`** (sav `€78,960`, **`−21.11%`**).

---

## 3. Exp 2: Exact HiGHS MILP (`672 h` = 4 seasonal weeks) — real loads × measured VFD curves

`ΔCO₂% (effective PLF)` on `Jan/Apr/Jul/Oct` days 14–20 (`q_max = max(2.0, 1.25·max(D_s))`, `95%` RTE, `0.1%/h` loss). Verification across all `60` MILPs: **`max_mip_gap = 6.98e-03`** (`SA1` 12 s cap), **`max_sim = 5.71e-11`**, **`max_jensen = 1.98e-03`** (piecewise-linear `e(q)` vs `q/PLF(q)`), **`SOS2 recalc rel_err < 1e-4`**, `dump = 0`.

| Grid | Load | `Naive LP` | `opt_std` | `opt_harsh` | **`R290_B2W65`** (`63 K`) | **`R290_B7W50`** (`43 K`) | **`R717_dairy`** (`568 kW`) |
|---|---|---:|---:|---:|---:|---:|---:|
| `FR` | `Flat` | `−23.40%` | `−22.2 (1.02)` | `−22.2 (0.95)` | **`−26.4 (1.00)`** | `−20.4 (1.03)` | `−22.9 (1.00)` |
| `FR` | `VEA_33 2-shift` | `−24.86%` | `−27.1 (1.03)` | `−28.0 (0.96)` | **`−30.0 (0.99)`** | `−24.1 (1.03)` | `−27.0 (1.00)` |
| `FR` | `VEA_62 1-shift` | `−19.75%` | `−22.5 (1.04)` | `−23.1 (0.97)` | `−22.8 (0.98)` | `−21.8 (1.04)` | `−20.9 (1.00)` |
| `DE-LU` | `Flat` | `+5.34%` | `+4.7 (1.03)` | `+4.1 (0.96)` | **`+1.0 (1.00)`** | `+6.7 (1.04)` | `+6.0 (1.00)` |
| `DE-LU` | `VEA_33 2-shift` | `+4.92%` | `−0.2 (1.04)` | `−1.9 (0.97)` | **`−3.2 (1.00)`** | **`+4.1 (1.04)`** | **`+1.1 (1.00)`** |
| `DE-LU` | `VEA_62 1-shift` | `+2.70%` | `−1.6 (1.04)` | `−2.7 (0.97)` | `−2.4 (0.99)` | `−0.1 (1.05)` | **`+0.6 (1.01)`** |
| `ES` | `Flat` | `−7.97%` | `−7.1 (1.02)` | `−7.5 (0.95)` | **`−11.5 (1.00)`** | `−5.5 (1.03)` | `−7.3 (1.00)` |
| `ES` | `VEA_33 2-shift` | `−8.21%` | `−12.1 (1.02)` | `−13.2 (0.95)` | **`−15.1 (0.99)`** | `−8.3 (1.03)` | `−11.5 (1.00)` |
| `ES` | `VEA_62 1-shift` | `−8.20%` | `−11.6 (1.04)` | `−12.6 (0.97)` | `−12.0 (0.98)` | `−10.7 (1.05)` | `−9.8 (1.00)` |
| `SA1` | `Flat` | `−21.02%` | `−20.1 (1.02)` | `−20.1 (0.94)` | **`−23.6 (0.99)`** | `−18.6 (1.02)` | `−20.5 (1.00)` |
| `SA1` | `VEA_33 2-shift` | `−18.39%` | `−21.4 (1.01)` | `−22.3 (0.93)` | **`−24.5 (0.98)`** | `−17.7 (1.02)` | `−21.2 (1.00)` |
| `SA1` | `VEA_62 1-shift` | `−14.32%` | `−16.2 (1.01)` | `−16.4 (0.94)` | `−18.2 (0.97)` | `−14.9 (1.02)` | `−15.5 (1.00)` |

---

## 4. Exp 3: Equal-heat-service `HP + TES` vs `HP + Li-ion NMC` (`DEA 2025 EUR`, `7%` WACC)

Flat `1.0 MW_th`, `Const COP = 2.5`; equal buffer `8.0 MWh_th TES ≡ 3.2 MWh_e Li-ion` (`0.40 MW_e` flat HP + `3.2 MWh_e / 0.40 MW_e` behind-the-meter battery vs `0.80 MW_e` HP + `8.0 MWh_th` TES). Strictly `EUR` (zero FX pooling):
- **`TES (P5 mid HP + €50/kWh tank)`:** `€950,000` CAPEX (`€104,305/yr` at `15 yr`).
- **`TES (DEA 302.a + 141 steel tank)`:** `€1,075,101` CAPEX (`€100,960/yr` incl. `FOM`; `98%` RTE, `0.186%/d` loss).
- **`Li-ion (DEA 180 NMC)`:** `€915,077` CAPEX (`€88,239/yr` incl. `10 yr` inverter replacement & `FOM`; `91%` AC RTE, `0.1%/d` loss, `€2.13/MWh` VOM).

| Case (`EUR`) | `TES (P5)` sav / `ΔCO₂` / net | `TES (DEA 141)` sav / `ΔCO₂` / net | `Li-ion (DEA 180)` sav / `ΔCO₂` / net (`cyc/yr`) |
|---|---:|---:|---:|
| `FR spot` | `64.9k / −30.5% / −39.4k` | **`68.5k / −32.2% / −32.5k`** | `59.2k / −29.0% / −29.0k` (`403`) |
| `FR turpe7_lu` | `52.9k / −28.6% / −51.4k` | **`58.2k / −30.6% / −42.7k`** | `46.4k / −26.6% / −41.8k` (`354`) |
| `FR top200_nl` | `78.0k / −30.4% / −26.3k` | **`83.4k / −32.2% / −17.6k`** | `71.2k / −28.7% / −17.0k` (`382`) |
| `DE-LU E+Lev` | `83.2k / +0.3% / −21.1k` | **`88.9k / −1.3% / −12.0k`** | `76.0k / +1.2% / −12.3k` (`366`) |
| `ES spot` | `75.2k / −6.9% / −29.1k` | **`78.8k / −8.6% / −22.2k`** | `69.6k / −5.8% / −18.7k` (`385`) |

---

## 5. Reproduce & limits

```bash
python3 projects/industrial-heat/marginal/real_load_vfd.py
```

**Limits and remaining uncertainties:**
- **Electricity vs steam telemetry:** `VEA 2016` meters real accounting-grade factory *electricity* consumption (`2016` rolled to `2025` weekday alignment), not boiler steam flow; real thermal networks add pipe inertia, batch steam headers, and condensate return transients.
- **Scale mismatch of lab `R290` vs MW-scale HTHPs:** `R290` (`Zenodo 24335805`) is a `5.8–10.4 kW_th` twin rolling-piston test bench (`35–65 °C`), used strictly for dimensionless `PLF(PLR)` shape and `η_L` calibration alongside field-measured `196–568 kW_th` `R717_dairy` (`Zenodo 14802917`, constant `V_si ≥ 22 m³/h`, `60–72 °C`). MW-scale screw/centrifugal `R1233zd(E)`/`R744` `120–150 °C` part-load maps remain proprietary to vendor selection software (Annex 58 `Table 2-2` cites `17–100%` control ranges).
- **DEA `141` tank scale & `Exp 3` flat load:** `DEA 141` (`€3.82/kWh_th`, `175 MWh_th` district tank) understates small `8 MWh_th` industrial tank cost (hence `P5 €50/kWh_th` shown side by side). `Exp 3` excludes battery calendar degradation beyond `22.5 yr` and demand-side participation revenues (`FCR/aFRR`). `Exp 2` uses a `672 h` slice (no demand charges) and `SA1` MILPs stopped at `mip_gap ≤ 6.98e-03`. Epistemic status: **AI-check modeled simulation only** (no site bills, vendor quotes, human expert review, or realized emissions).

[Back to marginal-rate test](README.md) · [Process realism](PROCESS_REALISM.md) · [Industrial heat](../README.md)
