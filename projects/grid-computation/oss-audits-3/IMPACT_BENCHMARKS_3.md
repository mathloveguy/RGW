# Realistic End-to-End Impact Benchmarks — Part 3 (`IMPACT_BENCHMARKS_3.md`)

> **Epistemic Status**: AI-authored local benchmark suite executed sequentially on `2026-12-21` (one lean Python 3.12 virtualenv and `--depth 1` clone at a time; every clone and venv deleted immediately after saving compact raw JSONs under `/tmp/rgw_oss_3/impact_bench_3/results/`, `68K` total). Deterministic synthetic/parameterized inputs (`seed=42`) are explicitly labeled below; **no real JRC-IDEES Excel workbooks, ERA5 cutouts, utility SCADA traces, or empirical field measurements are bundled**. None of these numbers represent maintainer reproductions, independent expert review, upstream adoption, or realized emissions reductions. Zero external GitHub mutations and zero git commits/pushes were performed.

## Purpose

Parts 1–2 ([`IMPACT_BENCHMARKS.md`](IMPACT_BENCHMARKS.md), [`IMPACT_BENCHMARKS_2.md`](IMPACT_BENCHMARKS_2.md)) benchmarked 21 verified Batch 3 bugs. Part 3 closes the remaining **11 high-leverage Wave 6–7 flagship bugs** across **7 repositories**, separating **systemic annual/multi-period distortions** from **threshold-gated, reporting-only, and wind/cloud-compressed effects**.

## Summary Matrix (Unpatched vs Patched)

| Bug ID | Repo @ Tested SHA | Realistic Benchmark | Realistic-Scale Distortion (Unpatched vs Patched) | Verdict |
| --- | --- | --- | --- | --- |
| **`ATLITE-03`** | `PyPSA/atlite` `f9b9e181` | Full-year `8,760 h` EU `400 kV` line (`52°N`, synthetic wind/clouds + astronomical solar geometry) | `EW_80C`: summer midday `+7.60 A` (`+5.3 MVA`), worst hour **`+39.99 A` (`+27.7 MVA`, `+4.35%`)**, `101 h/yr` (`1.2%` yr / `2.4%` day) `>2%`, `0 h` `>5%`. `NS_80C`: worst **`+42.70 A` (`+29.6 MVA`, `+5.11%`)**, `201 h/yr` (`2.3%` yr / `4.7%` day) `>2%`, `3 h` `>5%`. `EW_100C`: max `+34.00 A` (`+3.13%`), `18 h` `>2%`. | **Moderate** *(compressed vs calm-wind IEEE toy `+8.40%`)* |
| **`PYPSAEUR-05`** | `PyPSA/pypsa-eur` `60e4bbcb` | Full-year `8,760 h` default-config `2023 -> 2050` (`27 yr`, `1%/yr`) PTES + 4G low-temp DH (`80/35 °C`, `T_ret=25 °C`) | **DK (`T_ret=30.42 °C < 35 °C`)**: mean `e_max_pu` **`0.32046` vs `0.23725` (`+35.07%`, `+0.832 GWh_th` on `10 GWh_th` pit store; `+8.32 MWh_th` on `100 MWh_th`)**. IT/SE/DE/FR (`T_ret=36.51–44.62 °C`): **`+0.00%`**. 4G DH: mean **`1.01131` vs `0.78908` (`+28.16%`)**, max **`1.22222`**, **`4,670 h/yr` (`53.3%`) `>1.0`**, `+2.222 GWh_th` on `10 GWh_th`. | **Systemic when `T_ret < 35 °C`**, `0%` otherwise |
| **`PYPSAEUR-03`** | `PyPSA/pypsa-eur` `60e4bbcb` | `40×40` (`1,600`-cell) 4-region synthetic cutout w/ urban-vs-rural skew & latitudinal yield (`420–780 kWh/m²/yr`) | `R0_south_metro`: `599.07` vs `698.44 kWh/m²/yr` (**`-14.23%`**, **`-9.94 GWh/yr`** per `100k m²`). `R1_north_metro`: `597.37` vs `453.27` (**`+31.79%`**, **`+14.41 GWh/yr`**). `R2_polycentric`: `600.73` vs `672.30` (**`-10.65%`**, **`-7.16 GWh/yr`**). `R3_uniform_ctrl`: **`+0.00%`**. | **Systemic — high** *(tracks intra-region skew)* |
| **`PYPSAEUR-04`** | `PyPSA/pypsa-eur` `60e4bbcb` | Parametric EU27 alumina calcination (`1.20 MWh_final/t`, `0.202 tCO₂/MWh`, `2.0` & `5.0 Mt/yr` brackets) | `eff_met=0.70`: `1.714` vs `1.200 MWh/t` (**`+42.86%`**); `2 Mt/yr`: **`+1.029 TWh/yr` / `+0.208 MtCO₂/yr`**; `5 Mt/yr`: **`+2.571 TWh/yr` / `+0.519 MtCO₂/yr`**. Across `eff=0.65..0.85`: **`+53.85%` to `+17.65%`** (`+0.086` to `+0.653 MtCO₂/yr`). | **Systemic — high** *(exact `1/eff_met` factor)* |
| **`OCHRE-09`** | `NatLabRockies/OCHRE` `dev @ 92a78e41` *(note `main` is `0bf05035`, 115 commits behind `dev`)* | Full-year `8,760 h` cold-climate HRV home (`6,705` heating h, `SRE=0.80`, `120 cfm`, `ACH=0.35`) | Reported `inf+nat+forced`: **`16,730.96` vs `10,137.51 kWh/yr` (`+65.04%`, `+6,593.45 kWh/yr`)**; `forced_vent` alone: **`8,241.81` vs `1,648.36 kWh/yr` (`5.00×`)**; design peak: **`5,572.0` vs `3,376.2 W` (`+65.04%`)** -> patched err `+0.000000`. | **Reporting-only — severe** *(does not alter zone ODE `sensible_gain`)* |
| **`OCHRE-03`** | `NatLabRockies/OCHRE` `dev @ 92a78e41` | `10 kW` cold-climate ASHP (`EIR=0.30–0.48`), `2–8 kW_th` loads | `EBM Baseline Power (kW)`: **`2,000–8,000 kW` vs `0.60–3.84 kW` (`2,083.3×–3,333.3×`)** next to `EBM Max Power = 3.00–4.80 kW`. | **Severe** *(corrupts exported EBM baseline kW)* |
| **`RDTOOLS-04`** | `NatLabRockies/rdtools` `b5eb6e2d` | `8,760 h` PV dropouts (`5%–30%`) + `5-yr` aging telemetry (`2% -> 14%` dropout, true `-0.500%/yr`) | `5%`: `-5.17%` daily (`+0.02%` patched); `10%`: `-9.88%`; `20%`: `-19.27%`; `30%`: **`-30.29%`**. **5-yr trend**: **`-3.417%/yr`** (**`-2.917%/yr` spurious bias**, `6.8×` too steep) vs patched **`-0.502%/yr`**. | **Systemic — critical** *(under NaN telemetry dropouts)* |
| **`RDTOOLS-05`** | `NatLabRockies/rdtools` `b5eb6e2d` | `3-yr` daily low-soiling PV (`100 MW` / `190 GWh/yr` scaling) | `small_soiling_signal=True`: `soiling_loss[2]` = **`0.006987` vs `0.698715%` (`100.0×` understated)** -> `0.013` vs `1.328 GWh/yr` upper bound. | **Severe unit error** *(experimental module)* |
| **`TESPY-03`** | `oemof/tespy` `3583c054` | `10 MW_fuel` industrial CHP (`P_e=3.95 MW`, `Q=3.45 MW`, `ratio='%'` & `'-'`) | `P_irr_i`: **`-697.51` vs `+697.51 kW`**; `balance_err`: **`+13,078.04 W/K` -> `-1.82e-12 W/K`**; `E_D`: **`8,688.2` vs `4,789.0 kW` (`+3,899.2 kW`, `+81.4%`)**; implied `η_ex`: **`16.46%` vs `53.95%` (`-37.49 pp`)**; `ratio='%'` `S_irr1`: `9.22` vs `18.26 W/K` (`-49.5%`). | **Severe** *(breaks Second-Law / exergy analysis)* |
| **`CALLIOPE-05`** | `calliope-project/calliope` **`79d9578b`** *(moved from `d871ceee`)* | `12` typical days summing to `8,760 h` (`12 GW` PV + CCGT, `19,255.2 GWh/yr` avail.) | `total_curtailment`: **`14.47%` (`2,786.1 GWh/yr`) vs `19.07%` (`3,672.2 GWh/yr`)** -> **`-4.60 pp` (`-886.2 GWh/yr` hidden curtailment)** -> patched `+0.000000 pp`. | **Systemic — high** *(representative-period models)* |
| **`FINE-09`** | `FZJ-IEK3-VSA/FINE` `a383de9c` | `5`-period `2020–2060` electrolyzer ETL (`1.37 -> 18.26 MW` active / `28.77 MW` cum., Segment-1 linear, `r=5%`, `n=20 yr`, `CRF=0.080243`, `12%` LR) | **`total_invest_ETL`**: **`45.70` vs `25.04 MEUR` (`+82.54%`)** (`2020`: `+666.67%`, `2030`: `+228.57%`, `2040`: `+76.92%`, `2050`: `+35.29%`, `2060`: `+0.00%`). **`objective` (`42.28`), `TAC_ETL` (`3.28`), `NPV_ETL` (`7.58`)**: **`+0.00%`**. | **Reporting-only — severe** *(pure `invest_ETL` column)* |

*(Note: `calliope-project/calliope` default branch `main` moved from Wave 6 pin `d871ceee` to live `79d9578b5e7029944be61ef2c8f7d89836714d21` between sessions; `CALLIOPE-05.patch` still applied cleanly with `--whitespace=error` and reproduced the bug identically.)*

## Detailed Notes & Explicit Caveats Per Benchmark

### 1. `ATLITE-03` (`bench_atlite_03.py` -> `ATLITE-03_summary.json`)
- Deterministic `52°N` Central-Europe hourly weather (`seed=42`, Kasten/Meinel clear-sky DNI modulated by daily AR(1) cloudiness `kt ∈ [0.15, 1.0]`, seasonal+diurnal temperature around `10.5 °C`, Weibull wind `5.2 m/s` calmer in summer), `D = 0.02814 m`, `R = 9.39e-5 Ω/m`, `ε = α = 0.8`, `400 kV` 3-phase `MVA = √3 · 0.4 · I`.
- Optional dataset-downloader modules (`cdsapi`, `obstore`, `zarr`, `netCDF4`, `rioxarray`, etc.) were stubbed in-process because `atlite`'s package `__init__` imports them eagerly; `atlite.convert.convert_line_rating` executed verbatim.
- Realistic wind cooling and cloud cover compress the worst-case calm-wind IEEE toy (`+8.40%` at `15°`) down to `+4.4–5.3 MVA` summer midday mean and `+23.6–29.6 MVA` peak-hour overstatement (`4.7%` of daytime hours `>2%` on `NS_80C`).

### 2. `PYPSAEUR-05` (`bench_pypsaeur_05.py` -> `PYPSAEUR-05_{unpatched,patched}.json`)
- Runs `PyPSA/pypsa-eur`'s actual `scale_temperature_to_investment_year`, `extrapolate_missing_supply_temperatures_by_country`, `CentralHeatingTemperatureApproximator`, and `PtesTemperatureApproximator` with default `config.default.yaml:726-749` values (`energy_totals_year: 2023`, `horizon: 2050`, `1%/yr`, `max_top=90 °C`, `min_bot=35 °C`).
- `DK` scales to `T_ret = 30.42 °C < 35 °C` (`+35.07%` full-year mean `e_max_pu`), while `IT`/`SE`/`DE`/`FR` stay above `35 °C` (`+0.00%`). Note `config.default.yaml:745` ships `dynamic_capacity: false`, so activation requires opting into dynamic PTES capacity.

### 3. `PYPSAEUR-03` (`bench_pypsaeur_03.py` -> `PYPSAEUR-03_{unpatched,patched}.json`)
- Executes `scripts/build_solar_thermal_profiles.py` via `runpy` on a 40×40 (`1,600`-cell) 4-region synthetic cutout (`seed=42`; stubs `scripts._helpers`, `geopandas`, and cutout/NetCDF I/O). Direction and magnitude depend entirely on whether population clusters in the sunnier (`R0`: `-14.23%`, `R2`: `-10.65%`) or cloudier (`R1`: `+31.79%`) portion of each modeled region; uniform `R3` serves as an exact `0.00%` negative control.

### 4. `PYPSAEUR-04` (`bench_pypsaeur_04.py` -> `PYPSAEUR-04_{unpatched,patched}.json`)
- Executes `scripts/build_industry_sector_ratios.py::non_ferrous_metals()` directly (mocking `load_idees_data` because JRC-IDEES Excel workbooks are external; stubs `country_converter` and `scripts._helpers`).
- Scales parametric `1.20 MWh_final/t` alumina calcination intensity using `0.202 tCO₂/MWh_LHV` natural gas EF to two EU27 output brackets: `2.0 Mt/yr` (recent curtailed EU27 smelter-grade alumina range `~1.5–2.5 Mt/yr` per European Aluminium / SCRREEN public summaries) and `5.0 Mt/yr` (historical European capacity benchmark). Actual JRC-IDEES `eff_met` and country output determine real-model distortion (`+1/eff_met - 1`).

### 5. `OCHRE-03` & `OCHRE-09` (`bench_ochre_03_09.py` -> `OCHRE-03-09_{unpatched,patched}.json`)
- Runs `Envelope.indoor_zone.update_infiltration()` across `8,760 h` (`seed=42`, cold-climate mean `7.5 °C`, `[-26, 35] °C`, `SRE=0.80`, `120 cfm`) and `HeatPumpHeater.make_equivalent_battery_model()` across 4 winter load levels (stubbing optional `PySAM`, `boto3`, `click`, `ochre.gui`, `ochre.cli` on eager package import).
- **`OCHRE-09` is reporting-only**: `sensible_gain` returned to the zone ODE already includes `(1 - SRE)`, while `forced_vent_heat` omits it — breaking reported load partitions by `+65.04%` (`+6,593.45 kWh/yr` on this home). **`OCHRE-03`** passes thermal Watts as electric kW into `EBM Baseline Power (kW)` (`2,083×–3,333×`).

### 6. `RDTOOLS-04` & `RDTOOLS-05` (`bench_rdtools_04_05.py` -> `RDTOOLS-04-05_{unpatched,patched}.json`)
- Runs `rdtools.aggregation.aggregation_insol` and `rdtools.soiling.CODSAnalysis` (stubs `plotly`/`rdtools.plotting` on eager import; uses `sklearn/.dylibs` `DYLD_FALLBACK_LIBRARY_PATH` for `xgboost`).
- Notice `RDTOOLS-04`'s monthly/daily bias tracks the NaN dropout fraction ~1:1 (`5% -> -5.17%`, `30% -> -30.29%`); when telemetry availability degrades over a 5-year plant record (`2% -> 14%` dropout), a true `-0.500%/yr` PV degradation trend appears as **`-3.417%/yr`** (`-2.917%/yr` spurious error). `RDTOOLS-05` (`soiling` module explicitly marked experimental by upstream) understates `soiling_loss[2]` by exactly `100.0×`.

### 7. `TESPY-03` (`bench_tespy_03.py` -> `TESPY-03_{unpatched,patched}.json`)
- Full converged `CoolProp` `10 MW_fuel` industrial CHP (`P_e = 3.95 MW`, `Q = 3.45 MW`, `pr1 = pr2 = 90%`, `λ = 2.0`, `m = 200 kg/s` water loops, `T_0 = 298.15 K`, fuel chemical exergy proxy `1.04 × LHV`). Second-Law balance error reaches **`+13,078.04 W/K`**, inflating `E_D` by `+3,899.2 kW` (`+81.4%`) and depressing implied `η_ex` from `53.95%` to `16.46%` (`-37.49 pp`). Patched closes to `-1.82e-12 W/K` and is unit-invariant between `ratio='-'` and `ratio='%'`.

### 8. `CALLIOPE-05` (`bench_calliope_05.py` -> `CALLIOPE-05_{unpatched,patched}.json`)
- Full HiGHS-solved 12-typical-day (`288` timesteps, day weights `[55,55,40,40,40,40,18,18,18,18,18,5]` summing to `365 d = 8,760 h`) power model with `12 GW` PV + residual CCGT. Because heavily curtailed sunny summer days carry larger weights (`55 d`) than winter/dunkelflaute days (`5–18 d`), unweighted `total_curtailment` understates curtailment by **`-4.60 pp` (`-886.2 GWh/yr`)**.

### 9. `FINE-09` (`bench_fine_09.py` -> `FINE-09_{unpatched,patched}.json`)
- Full HiGHS-solved 5-period (`2020–2060`, `10 yr` step, `r=5%`, `n=20 yr`, `CRF = 0.080243`, `12%` LR, `4` segments) 3-region electrolyzer model (stubs `gurobi_logtools`, `pwlf`, `rasterio`, etc.).
- **Scale caveat (Segment-1 linear)**: In `FINE`, `Sink(operationRateFix=dem)` is energy per `2,190 h` timestep (`GWh`), not power (`GW`). Setting `dem = 1..16` therefore built **`1.37 MW` (`3/2190 GW`) active in 2020 → `18.26 MW` (`40/2190 GW`) active in 2060** (`28.77 MW` cumulative: `3+7+13+17+23 = 63 / 2190 GW`), staying inside Segment 1 (constant slope; zero learning-curve descent exercised — multi-segment descent would shift period ratios further).
- **Pure reporting-column bug**: `objective_MEUR` (`42.28`), `total_TAC_ETL_MEUR_yr` (`3.28`), and `total_NPV_ETL_MEUR` (`7.58`) match to **`+0.00%`**, whereas `total_invest_ETL_MEUR` inflates **`45.70` vs `25.04 MEUR` (`+82.54%`)** because `FINE-09.patch:701` shows every period multiplies by the final `2060` `annuity * CCF[0].mean()` scalar (replacing `annuity` with `annuities[(moduleName, ip)]`; `2020` alone: `9.14` vs `1.19 MEUR`, `+666.67%`). Patched satisfies `invest_ETL * CRF == TAC_ETL` for the `2020` single active vintage (`1.192214 × 0.080242587 = 0.095666`), while `2030–2060` `TAC_ETL` stacks active `20-yr` vintages (e.g., `2030`: `0.095666 + 2.781834 × 0.080242587 = 0.318888`).

## Raw Result JSONs & Reproducibility

All 9 standalone benchmark scripts (covering 11 bugs across 7 repos) live in [`impact_benchmarks_3/`](impact_benchmarks_3/):
- `bench_atlite_03.py`
- `bench_pypsaeur_03.py`, `bench_pypsaeur_04.py`, `bench_pypsaeur_05.py`
- `bench_ochre_03_09.py`
- `bench_rdtools_04_05.py`
- `bench_tespy_03.py`
- `bench_calliope_05.py`
- `bench_fine_09.py`

Each accepts `--repo <path> --out <json> --label <unpatched|patched>` and uses deterministic `seed=42`. Compact raw outputs (`17` JSON files, `68K` total) are retained at `/tmp/rgw_oss_3/impact_bench_3/results/`. All temporary clones and virtualenvs were removed immediately after each stage (`13Gi` free on `/System/Volumes/Data`).
