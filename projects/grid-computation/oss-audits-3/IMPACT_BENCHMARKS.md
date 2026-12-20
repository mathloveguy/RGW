# Realistic End-to-End Impact Benchmarks — Batch 3 (`IMPACT_BENCHMARKS.md`)

> **Epistemic Status**: AI-authored local benchmark suite executed in isolated temporary Python 3.12 virtualenvs against pinned `--depth 1` clones (unpatched vs verified Batch 3 `.patch` applied; `FOXES-02` compares unpatched `Bastankhah2016` against the algebraically equivalent `beta=2.0*0.077` without deflection). Synthetic deterministic profiles (`seed=42`) are explicitly labeled below; **no real CO2Stop CSV, proprietary utility trace, or empirical field dataset is bundled**. None of these numbers represent maintainer reproductions, field measurements, or realized emissions reductions. All temporary clones and virtualenvs under `/tmp/rgw_oss_3/impact_bench/` were deleted immediately after saving JSON results. Zero external GitHub mutations and zero git commits/pushes were performed.

## Purpose

Unit-test reproducers isolate worst-case triggers (e.g., `100×` toy dispatch cost, `-38%` aligned single-turbine wake error, `-75%` 6-point SOC cycle). This report evaluates **10 verified Batch 3 bugs** across **9 repositories and 7 climate/energy domains** on realistic multi-turbine, multi-bus, multi-year, full-year, or full-table benchmarks to separate **systemic full-scale distortions** from **masked, reporting-only, or horizon-dependent effects**.

## Summary Matrix (Unpatched vs Patched)

| Bug ID | Repo @ Pinned SHA | Realistic Benchmark | Toy Repro Distortion | Realistic Scale Distortion (Unpatched vs Patched) | Verdict |
|---|---|---|---|---|---|
| **`OSCM-01`** | `openscm/openscm-units` `c183647b` | Full built-in `globalwarmingpotentials` table (`11 × 104 = 1,144` cells) | `236` silent `NaN`s | **`236 / 1,144` (`20.63%`)** silently convert to `NaN` (`88.1%` of `268` missing cells; `SARGWP100` `61.5%`, `AR4GWP100` `40.4%`, `AR6GWP100` `13.5%`); sample 3-gas sum -> `nan` (patched: **`0`**, raises `DimensionalityError`) | **Systemic — high** |
| **`PYPSAEUR-02`** | `PyPSA/pypsa-eur` `60e4bbcb` | 200-unit synthetic CO2Stop-schema sweep (`~500 Gt` neutral log-normal, `10%–90%` `NaN` `HCDAUGHTER`) | `-220 / -310 / -420 Mt` (4-row fixture) | **`-14.2%` to `-92.7%`** neutral storage wiped (`50% NaN`: **`217.5` vs `508.8 Gt`**, **`-291.3 Gt` / `-57.2%`**; `10% NaN`: `-22.8%`; `90% NaN`: `-92.7%`; patched: `0.0 Gt` loss) | **Systemic — high** *(if `HCDAUGHTER` contains `NaN`)* |
| **`DEMAND-02`** | `oemof/oemof-demand` `fc05e6f2` | Full-year `15-min` (`35,040` steps) German BDEW `EFH` + `GHD` heat demand (`1 GWh/yr`) | Day-6 `-26.8%` (`+4.67 °C`) | Annual sum **`±0.01%`** (rescaled), **yet** `EFH`: max daily err **`66.29%`**, p95 **`24.13%`**, winter MAE **`4.49%`**, peak **`+4.15%`**, max temp err **`3.42 °C`**; `GHD`: max **`55.45%`**, p95 **`22.23%`**, peak **`+3.74%`** (patched: max daily `~1.35%`, peak `-0.03%`) | **High on daily/peak**, negligible annual sum |
| **`FOXES-02`** | `FraunhoferIWES/foxes` `9ac3092d` | 80-turbine (`400 MW`) Horns Rev 1-style farm (`8×10`, `7D`, `7°` stagger), 108-state Weibull wind rose | `-25.6%` to `-37.9%` (single aligned turbine) | `TI=0.06`: AEP **`1,717.7` vs `1,734.6 GWh/yr` (`-16.93 GWh`, `-0.98%`)**, wake loss **`12.16%` vs `11.29%` (`+7.66%` rel.)**, worst sector `-6.89%`. `TI=0.04`: **`-32.26 GWh` (`-1.88%`)**, wake loss **`+13.36%` rel.**, worst sector `-14.21%` | **Material** *(offshore finance scale, much smaller than aligned toy)* |
| **`FINE-03`** | `FZJ-IEK3-VSA/FINE` `a383de9c` | CCGT `upTimeMin=4`, `partLoadMin=0.3`, outage at `t=1`, horizon `N ∈ {24, 168, 720}` | `+33.3%` (`N=10`) | When wrap start triggers (`dem[N-4]=0`): **`+55.56%`** (`N=24 h` cluster), **`+8.36%`** (`N=168 h`), **`+1.97%`** (`N=720 h`), fixed **`240.0` vs `0.0 MWh`** backup. When continuously ON across `N-4`: **`0.00%`** | **High on short/typical-day clusters**, decays with `N` |
| **`PP-04`** | `e2nIEE/pandapower` `9860f086` | IEEE `case14` (`sn_mva=100.0`) + `200 MW` P-mode VSC HVDC link | `-99.0%` (`-0.10` vs `-10.0 MW`) | `vsc1.p_mw`: **`-2.0` vs `-200.0 MW` (`-99.0%`)**, `vsc1.p_dc_mw`: `+2.0` vs `+200.0 MW`; **AC angles, AC line flows & DC line flow: `0.000000%` diff** | **Reporting-only — severe** *(does not corrupt PF solution)* |
| **`CYDETS-01`** | `oemof/cydets` `60241a29` | Full-year `8,760 h` PV+storage SOC vs `24 h` diurnal slice | `-75.0%` first cycle; `5×` rev pair | Full-year `8,760 h`: `891` cycles both, EFC **`288.88` vs `288.99` (`-0.037%`)**, fatigue `ΣDoD²` **`-0.016%`** (`rev`: `-0.306%` / `-0.431%` -> exact `0.0` symmetry). **`24 h` slice**: EFC **`-42.59%`**, fatigue **`-72.80%`** | **Negligible annual**, **severe on 24 h slices** |
| **`PYPSAEUR-01`** | `PyPSA/pypsa-eur` `60e4bbcb` | EU-scale leap year 2020 (`~439 TWh` load, `70 GW` wind + CCGT), `1h–24h` | `-1` to `-24 h` | `1h`: load **`-0.012%`**, opex/CO₂ **`-0.009%`** (`-1.57 MEUR`, `-0.008 MtCO₂`); `3h`: load **`-0.035%`**, opex/CO₂ **`-0.027%`** (`-4.62 MEUR`); `6h`: load **`-0.070%`**, opex/CO₂ **`-0.055%`** (`-9.36 MEUR`); `24h`: load **`-0.308%`**, opex/CO₂ **`-0.274%`** (`-1.35 TWh`, **`-46.47 MEUR`**, **`-0.25 MtCO₂`**) | **Small %**, non-trivial EUR at `24h` |
| **`BLAST-03`** | `NatLabRockies/BLAST-Lite` `99159172` | 20-yr grid cycling (`LFP_250Ah` + `NMC111_75Ah`), `assemble_one_year_input()` | `-5 days/yr` (`-1.37%`) | Calendar span **`19.726` vs `20.003 yr` (`-101 d`)**. `LFP_250Ah`: SOH **`77.36%` vs `77.06%` (`+0.29 pp`)**, `80%` EOL **`+32.9 d`**, EFC **`-1.31%`**. `NMC111_75Ah`: `80%` EOL **`+5.6 d`**, deep-knee SOH **`-0.64 pp`** | **Modest** *(`<1%` EOL shift)* |
| **`PYPSA-04`** | `PyPSA/PyPSA` `fe3ff3d7` | (a) `720 h` coal/CCGT/VRE (`p_min_pu=0.30–0.35 >= SU-RU`); (b) `168 h` flex CCGT (`p_min_pu=0.15 < SU-RU=0.50`) | `100.00×` (`50k` vs `500 EUR`) | (a) **Masked**: cost **`-0.016%`** (`-4,547 EUR`), CO₂ **`-0.027%`** (inside `0.1%` MIP gap). (b) Flex `168 h`: cost **`+0.053%`** (`+2,328 EUR`, *within `0.271%` `time_limit` gap from HiGHS stdout*), curtailment **`+6.99%`** (`115.6` vs `108.0 MWh`), `~1,005 MWh` dispatch shifted `ccgt_flex_1 -> ccgt_flex_2` | **Condition-masked** *(large only when `p_min_pu < SU-RU` or `SD-RD`)* |

## Detailed Notes & Caveats Per Benchmark

### 1. `OSCM-01` — `openscm/openscm-units` (`bench_oscm_01.py`)
- Exhaustive scan of all `11` IPCC metric columns × `104` species (`1,144` cells) in bundled `globalwarmingpotentials==0.13.2`.
- Per-metric silent `NaN` conversions (unpatched -> patched `0` everywhere):
  - `SARGWP100`: `64/104` (`61.5%`, `4` raised) | `AR4GWP100`: `42/104` (`40.4%`, `4` raised)
  - `TARGWP500`: `18/104` (`17.3%`) | `TARGWP100`, `TARGWP20`: `15/104` (`14.4%` each)
  - `AR5GWP100`, `AR6GWP100`, `AR6GWP20`, `AR6GWP500`, `AR6GTP100`: `14/104` (`13.5%` each, `4` raised) | `AR5CCFGWP100`: `12/104` (`11.5%`, `4` raised).
- Sample inventory sum (`100 Mt CO2 + 1 Mt CH4 + 0.01 Mt CFC13` under `SARGWP100`): silently yields **`nan`** unpatched -> raises `DimensionalityError` patched.

### 2. `PYPSAEUR-02` — `PyPSA/pypsa-eur` (`bench_pypsaeur_02.py`)
- **Synthetic schema caveat**: Real CO2Stop database files are external and not bundled here. This benchmark builds a deterministic `200`-unit log-normal table matching CO2Stop's exact column names scaled to `~500 Gt` neutral potential (`55%` `EST_*`, `45%` `STORE_CAP_*`) and sweeps `STORE_CAP_HCDAUGHTER` `NaN` fraction:
  - `10% NaN` (`25` units): neutral `399.1` vs `517.0 Gt` (`-22.8%`; cons `-21.9%`, opt `-23.2%`)
  - `25% NaN` (`45` units): neutral `442.2` vs `515.4 Gt` (`-14.2%`; cons `-13.7%`, opt `-14.4%`)
  - `50% NaN` (`103` units): neutral `217.5` vs `508.8 Gt` (`-57.2%`; cons `-56.1%`, opt `-57.7%`)
  - `75% NaN` (`149` units): neutral `109.6` vs `505.8 Gt` (`-78.3%`; cons `-77.3%`, opt `-78.7%`)
  - `90% NaN` (`184` units): neutral `36.7` vs `501.5 Gt` (`-92.7%`; cons `-92.4%`, opt `-92.8%`)
- Heavy-tailed unit sizes explain why `10% NaN` (`-22.8%`) exceeded `25% NaN` (`-14.2%`) in this draw — losing even one or two giant saline aquifers wipes tens of Gt. Note also that `hc` is redrawn inside the `nan_frac` loop (strictly paired unpatched-vs-patched within each `nan_frac`, not across levels), explaining why patched neutral totals vary slightly (`517.0 -> 501.5 Gt`). Open issue `PyPSA/pypsa-eur#2117` separately debates whether `HCDAUGHTER` should be subtracted vs added.

### 3. `DEMAND-02` — `oemof/oemof-demand` (`bench_demand_02.py`)
- Deterministic 2025 German-like weather year (`10 °C` mean, seasonal + diurnal + AR(1) synoptic cold snaps/warm fronts clamped to `[-10, 30] °C`), `1,000,000 kWh/yr` `EFH` (`building_class=1`) and `GHD` (`building_class=0`).
- **Residual patched difference (`~1.35%` max daily, `0.093 °C` max daily temp)**: comes solely from linearly interpolating `1h` endpoints onto `15-min` timestamps (which slightly shifts daily average temperatures vs the `1h` discrete mean), NOT from `np.roll`. Unpatched winter MAE drops `40×` (`4.49% -> 0.11%` `EFH`, `4.99% -> 0.13%` `GHD`).

### 4. `FOXES-02` — `FraunhoferIWES/foxes` (`bench_foxes_02.py`)
- `8 × 10` Horns Rev 1-style parallelogram (`7D` spacing, `7°` row tilt, `NREL5MW`, `D=126 m`, `400 MW` rated), `12` directions × `9` wind-speed bins (`4..20 m/s`, `Weibull A=10.5 m/s, k=2.2`, dominant WSW/W), `Bastankhah2016` (`ws_linear`, `k=0.04`), comparing unpatched `beta=0.077` vs the algebraically equivalent BP2016 reference `beta=2.0*0.077=0.154` (without deflection; mathematically identical to applying `foxes_02_bastankhah16_beta_factor.patch`).
- Free-stream AEP = `1,955.45 GWh/yr`. Realistic wind-rose averaging cuts the single-turbine aligned `-25.6%..-37.9%` error down to **`-0.98%` (`TI=0.06`) / `-1.88%` (`TI=0.04`)** farm-wide AEP — still **`17–32 GWh/yr` per `400 MW` offshore farm**, material relative to typical offshore P50 uncertainty.

### 5. `FINE-03` — `FZJ-IEK3-VSA/FINE` (`bench_fine_03.py`)
- Tested **two** cases:
  - **Untriggered (negative control)**: unit runs continuously through `t = N - min_up` -> `0.00%` error across `N = 24, 168, 720` (`backup_mwh = 0.0`).
  - **Triggered (`op_max[1] = 0`, `op_max[N - 4] = 0`)**: fixed `240.0 MWh` forced onto `200 EUR/MWh` backup instead of `60 EUR/MWh` CCGT across every horizon, producing annualized objective inflation of **`+55.56%` (`N=24 h`: `34.34M` vs `22.07M EUR`)**, **`+8.36%` (`N=168 h`: `22.70M` vs `20.95M EUR`)**, and **`+1.97%` (`N=720 h`: `21.21M` vs `20.80M EUR`)**. Especially severe in typical-day (`24 h`) TSA-clustered FINE runs.

### 6. `PP-04` — `e2nIEE/pandapower` (`bench_pp_04.py`)
- Built-in IEEE `case14()` (`sn_mva=100.0` default) coupled across buses `0` and `13` via a `200 MW` P-mode VSC HVDC link. (Note: `bench_pp_04.py` requires `pandas==3.0.6` due to `pandas==3.1.2` `LossySetitemError` in `pandapower`'s `create_vsc` empty-table setter.)
- `vsc1.p_mw` (`-2.0` vs `-200.0 MW`) and `vsc1.p_dc_mw` (`+2.0` vs `+200.0 MW`) are off by **`-99.0%`**, whereas `dc_line.p_from_mw` (`200.0 MW`), `bus13.va_degree` (`24.184628°`), `ac_line0.p_from_mw` (`19.185366 MW`), max AC line loading (`110.522230 MW`), and total `|PF|` (`423.828860 MW`) agree to `0.000000`.

### 7. `CYDETS-01` — `oemof/cydets` (`bench_cydets_01.py`)
- Deterministic `8,760 h` PV+storage SOC trace starting at overnight low `SOC=0.15`. Full-year cycle count is unchanged (`891` cycles), EFC shifts `-0.037%` (reversed `-0.306%`), and `ΣDoD²` shifts `-0.016%` (reversed `-0.431%`) — because only the single `t=0` boundary cycle is corrupted. On a `24 h` single-day slice, that boundary cycle dominates: **`-42.59%` EFC** and **`-72.80%` `ΣDoD²`**. Patched achieves exact `0.000000` forward/reverse symmetry on both horizons.

### 8. `PYPSAEUR-01` — `PyPSA/pypsa-eur` (`bench_pypsaeur_01.py`)
- Synthetic 2020 leap-year EU-scale demand (`~439.1 TWh`, winter-peaking) with `70 GW` wind and residual CCGT (`70 EUR/MWh`, `0.37 tCO₂/MWh`), executing `scripts/time_aggregation.py`'s averaging block directly:
  - `1h`: `8,783` vs `8,784 h` (`-0.051 TWh`, `-1.57 MEUR`, `-0.0083 MtCO₂`)
  - `3h`: `8,781` vs `8,784 h` (`-0.152 TWh`, `-4.62 MEUR`, `-0.0244 MtCO₂`)
  - `6h`: `8,778` vs `8,784 h` (`-0.306 TWh`, `-9.36 MEUR`, `-0.0495 MtCO₂`)
  - `24h`: `8,760` vs `8,784 h` (`-1.352 TWh`, `-46.47 MEUR`, `-0.2456 MtCO₂`)

### 9. `BLAST-03` — `NatLabRockies/BLAST-Lite` (`bench_blast_03.py`)
- 20-year deterministic diurnal cycling (`SOC 0.10–0.90`, continental ambient `15 °C` mean, `±11 °C` seasonal [`4–26 °C` seasonal mean] and `±4 °C` diurnal [`0–30 °C` hourly range], tiled from `assemble_one_year_input()`): `8,640` vs `8,760` rows/yr (`19.726` vs `20.003 yr` simulated).
- `LFP_250Ah` (`Lfp_Gr_250AhPrismatic`): `SOH` `77.36%` vs `77.06%` (`+0.29 pp`), `80%` EOL `16.588` vs `16.498 yr` (`+32.9 d`), `EFC` `5,985.3` vs `6,065.0` (`-1.31%`).
- `NMC111_75Ah` (`Nmc111_Gr_Kokam75Ah_Battery`): `80%` EOL `12.558` vs `12.543 yr` (`+5.6 d`), deep-knee final `SOH` `7.29%` vs `7.93%` (`-0.64 pp`; note omitting 5 cool Dec 27–31 days slightly accelerates late-life degradation knee in this empirical curve).

### 10. `PYPSA-04` — `PyPSA/PyPSA` (`bench_pypsa_04.py`, `bench_pypsa_04_flex.py`)
- **Masked regime (`720 h` coal/CCGT/OCGT/VRE)**: `coal_1` (`p_min_pu=0.35`, `140 MW >= 100 MW` spurious floor), `ccgt_1/2` (`p_min_pu=0.30`, `105 MW == 105 MW`), and `ccgt_mod` (`45 MW == 45 MW`) all satisfy `p_min_pu >= max(SU - RU, SD - RD)`. Result: `29,229,289` vs `29,233,836 EUR` (`-0.016%`, inside `0.1%` MIP gap), CO₂ `-0.027%`.
- **Flexible regime (`168 h` spring VRE week, `p_min_pu=0.15 < SU - RU = 0.50`)**: unpatched solved optimal (`4,412,709 EUR`, `22,886 tCO₂`, `115.6 MWh` curtailment); patched hit `45s` `time_limit` at `0.271%` gap (value read from HiGHS stdout; `PYPSA-04_flex_patched.json` persists `condition: "time_limit"`, `objective_eur: 4410380.39`, `co2_t: 22890.14`, `curtailment_mwh: 108.03`, `ocgt_peak: 38.34 MWh`). Aggregate cost difference (`+0.053%`) is **within the `0.271%` solver gap** and therefore inconclusive, while unpatched curtailment was `+7.55 MWh` (`+6.99%`) higher and `~1,005 MWh` shifted between `ccgt_flex_1` and `ccgt_flex_2`. Larger cost distortions require cycling fleets with high start/shut costs or strict peaker scarcity where `p_min_pu << SU - RU`.

## Reproducibility

All 11 standalone benchmark scripts (covering 10 verified Batch 3 bugs) live in [`impact_benchmarks/`](impact_benchmarks/):
- `bench_pypsa_04.py`, `bench_pypsa_04_flex.py`
- `bench_pypsaeur_01.py`, `bench_pypsaeur_02.py`
- `bench_pp_04.py`
- `bench_foxes_02.py`
- `bench_demand_02.py`
- `bench_cydets_01.py`
- `bench_oscm_01.py`
- `bench_blast_03.py`
- `bench_fine_03.py`

Each accepts `--repo <path>` (where source import is used) and `--out <json>`, uses deterministic `seed=42`, and runs cleanly in lean Python 3.12 virtualenvs against the corresponding Batch 3 pinned SHAs and `.patch` files.
