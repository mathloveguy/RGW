# Realistic End-to-End Impact Benchmarks — Batch 3 Wave 2 (`IMPACT_BENCHMARKS_2.md`)

> **Epistemic Status**: AI-authored local benchmark suite executed in isolated, one-at-a-time Python 3.12 virtualenvs against pinned `--depth 1` clones (unpatched vs verified Batch 3 `.patch` applied; editable installs or `PYTHONPATH=<clone>` verified via `__file__` before running). All climate, weather, wind, XML, grid-load, and battery traces are **deterministic synthetic profiles** (except `URBS-04`, which runs `tum-ens/urbs`'s bundled `Input/single_year_example.xlsx`, and `TEMOA-02`, which runs `TemoaProject/temoa`'s bundled `tests/testing_data/test_week.sql` with `unit_commitment.linearized = 1`). No proprietary utility trace, real ENTSO-E API capture, or field measurement is bundled. None of these results represent maintainer reproductions, adoption, or realized emissions reductions. All temporary clones and virtualenvs under `/tmp/rgw_oss_3/impact_bench_2/` were deleted immediately after saving the 20 JSON outputs in `/tmp/rgw_oss_3/impact_bench_2/results/` (`80K`, JSONs only). Zero external GitHub mutations and zero `git commit`/`git push` actions were performed.

## Purpose

Following [`IMPACT_BENCHMARKS.md`](IMPACT_BENCHMARKS.md) (10 bugs across 9 repos), this second benchmark wave evaluates **11 additional verified Batch 3 bugs across 9 repositories** spanning climate emulation, PV degradation, wind met-tower processing, ENTSO-E grid accounting, multi-period capacity expansion / MGA / unit commitment, RPS policy reporting, hybrid battery dispatch, and TSAM-segmented seasonal storage expansion. `SanPen/VeraGrid` was skipped because of its ~`3.6 GiB` install footprint under host disk constraints (`~13 GiB` free).

## Summary Matrix (Unpatched vs Patched)

| Bug ID | Repo @ Pinned SHA | Realistic Benchmark | Toy Repro Distortion | Realistic Scale Distortion (Unpatched vs Patched) | Verdict |
|---|---|---|---|---|---|
| **`PVDEG-01`** | `NatLabRockies/PVDegradationTools` `3e77ab77` | `8,760 h` synthetic climates (`Ea=50 kJ/mol`): Munich, Phoenix, Singapore, positive-only `13.9–65.8 °C` | Overflow / order-of-magnitude error | Munich (`1,174 h ≤ 0 °C`): **`inf`** vs `9.762e-11`. Phoenix (`5 h ≤ 0 °C`): **`2.27e37×`** underestimate. Singapore (`0 h ≤ 0 °C`): **`3.79e51×`** underestimate. Positive-only (`0 h ≤ 0 °C`): **`5.11e34×`** underestimate | **Systemic — catastrophic** *(breaks every climate, even zero-freezing)* |
| **`HOPP-01`** | `NatLabRockies/HOPP` `7d1905ea` | Full-year `8,760`-step (`8,760 h`, `dt ∈ {0.25, 0.5, 1, 2} h`) `10 MWh / 5 MW` battery (`grid_limit=15 MW`) | `soc_inventory` residual `-0.325..-0.375` | **`7,015 / 8,760` (`80.08%`)** infeasible steps (`tol=1e-4`) vs **`0`**; max residual **`0.7462`** vs `1.11e-16`; cumulative drift **`13,996.94 MWh`** vs `2.63e-13`; charged **`2.94×`** (`9,160.78` vs `3,113.88 MWh`), discharged **`3.33×`** (`9,129.42` vs `2,744.07 MWh`) | **Systemic — severe** *(infeasible + ~3× ghost throughput)* |
| **`OEMOF-03`** | `oemof/oemof-solph` `cb22cd57` | `12` typical periods × `4` variable segments (`[6, 6, 8, 4]` h = `288 h`), investment storage | Exact `inter_balance` coeff mismatch | `0.2%→2.0%/h`: obj **`+110.88%`** (`1.042M` vs `0.494M EUR`), storage **`-49.03%`** (`16,688` vs `32,743 MWh`), gas **`6,571 MWh` (`2,431 tCO₂`) vs `0.0`**. `0.1%→0.5%/h`: obj **`+24.48%`**, storage **`+24.74%`**, gas `0.0` both | **Systemic — high** *(under- or overbuilds storage; flips gas backup)* |
| **`TEMOA-02`** | `TemoaProject/temoa` `2451dd9a` | Real `SvMgaSequencer.start()` on bundled `test_week.sql` (linearized UC, `ε ∈ {0, 5, 10}%`) | `+12.98%` at `ε=0%` | True cost exceeds MGA budget by **`+12.98%`** (`ε=0%`), **`+12.36%`** (`ε=5%`, `+17.98%` vs base), **`+9.42%`** (`ε=10%`, `+20.36%` vs base). Patched: **`~0.00%`** (`≤ 3.3e-13%`) | **Systemic — high** *(breaks MGA cost cap under UC/extensions)* |
| **`ENTSOE-01`** | `fboerman/entsoe-py` `2de114ce` | `8,760 h` `GL_MarketDocument` XML (`10.71 TWh/yr` PHS consumption in `500 TWh / 150 MtCO₂` grid) | `[+500, +600]` vs `[-500, -600]`; `KeyError` | PHS **`+10.71`** vs **`-10.71 TWh`** (`21.42 TWh` swing); net gen `510.71` vs `489.29 TWh`; implied grid EF **`293.71` vs `306.57 g/kWh` (`-4.19%`)** -> patched `0.00%`. `per_plant=True, nett=True`: **`KeyError`** -> patched `ok` | **Systemic — high** *(flips sign of PHS consumption + crashes `per_plant`)* |
| **`TEMOA-01`** | `TemoaProject/temoa` `2451dd9a` | `3`-period (`2025/30/35`), `3`-corridor triangle exchange-tech UC ledger (`TableWriter._insert_cost_results`) | `2.00×` (`R1-R2` single corridor) | **`18` vs `9` `output_cost` rows**; `SUM(emiss)` **`46.66M` vs `31.10M` (`1.50×`*)**, `SUM(d_emiss)` **`32.28M` vs `21.52M` (`1.50×`*)** -> patched `1.00×` (*see §5 overwrite discovery) | **High — accounting** *(does not alter LP objective; double-counts `output_cost`)* |
| **`FAIR-03`** | `OMS-NetZero/FAIR` `95c9051e` | `1750–2100` EBM (`gamma=2.0`): smooth `SSP2-4.5`/`SSP5-8.5` ramps (`dt=1, 0.5, 0.25`) + `add_forcing` mismatch + stochastic `Var(T0)` | `+36.8%` / `+58.2%` step; `0.275×` var | Smooth ramps: tiny (**`+0.005..+0.014 °C`**, `+0.20%..+0.30%` at `dt=0.5/0.25`). **`add_forcing(0.5 after init 1.0)`**: **`+0.312 °C` (`+12.21%`)** (`2.868` vs `2.556 °C`). `Var(T0)` ratio `dt=0.25/1.0`: `1.0186` vs `1.0000` | **Conditional — severe on `dt` mismatch**, minor on smooth ramps |
| **`OPENOA-03`** | `NatLabRockies/OpenOA` `525c9754` | `8,760 h` Weibull wind (`50/100 m`, `α=0.14`, `0.1 m/s` vs integer `1 m/s` SCADA quantization) | Drops `(1.0, 1.0)` to `NaN` | `0.1 m/s`: `7` vs `0` NaN h, `mean u_ref` **`+0.070%`**, `u³`/CF proxy **`+0.080%`** -> patched `0.000%`. Integer `1 m/s`: `275` vs `33` NaN h (`242` valid `1 m/s` h lost), `mean u_ref` **`+2.920%` vs `+0.393%` (`+2.527 pp`)**, CF proxy **`+3.241%` vs `+0.378%` (`+2.863 pp`)** | **Material on integer `1 m/s` logs**, negligible at `0.1 m/s` |
| **`SWITCH-04`** | `switch-model/switch` `239d62cb` | `3`-period (`2025/35/45`), `3`-zone (`50–65 TWh/yr`, `40/70/95%` RPS) `rps_simple.post_solve` | `1,000×` (`TotalSalesInPeriodGWh`) | `TotalSalesInPeriodGWh`: **`1,000.0×`** (`50M` vs `50k`, `58M` vs `58k`, `65M` vs `65k`); implied `RPS / Sales` **`0.040/0.070/0.095%`** vs **`40.0/70.0/95.0%`** -> patched `1.0×` | **Reporting-only — severe** *(CSV unit mismatch; LP unaffected)* |
| **`URBS-04`** | `tum-ens/urbs` `37487e67` | Bundled `Input/single_year_example.xlsx` (`year=2019`, `25` process tuples) at `168 h` & `720 h` | Duplicated `Purchase`/`Revenue` | `objective_total_cost` diff `≤ 4.4e-13%`. `sum(m.process_costs)` **`Purchase` & `Revenue`: `25.0×`** (`131.82M` vs `5.27M` at `168 h`; `133.07M` vs `5.32M` at `720 h` -> patched `0.0`); `sum_m_process_costs` **`+0.482%`** (`168 h`), **`+0.429%`** (`720 h`) | **Reporting-only — scales as `N_pro`** *(LP objective unaffected)* |
| **`FAIR-02`** | `OMS-NetZero/FAIR` `95c9051e` | `10,001`-point continuous `linspace(50, 150, 10001)` sweep of `calculate_alpha` around `iirf_max=100.0` | `6,388×` drop at exact `100.0` | At exact `100.0`: **`0.010178` vs `65.022253` (`6,388.3×` drop)**; only **`1 / 10,001`** grid point hits (`237` vs `236` entries `< 1.0`) | **Measure-zero on smooth floats** *(catastrophic only on exact equality)* |

## Detailed Notes, Patch Paths & Caveats

### 1. `PVDEG-01` — `NatLabRockies/PVDegradationTools` (`bench_pvdeg_01.py`)
- **Pinned SHA / patch**: `3e77ab77ba804e592112380d713673b1f3880054` | [`pv-wind-oa/patches/PVDEG-01.patch`](pv-wind-oa/patches/PVDEG-01.patch)
- **JSONs**: `PVDEG-01_{unpatched,patched}.json`. Evaluates Arrhenius spectral degradation over `8,760` synthetic hourly temperatures (`Ea=50 kJ/mol`). Because unpatched code plugs °C directly into `exp(-Ea / (R*T))`, **every** climate breaks catastrophically — not just freezing climates (`Munich`: `inf` from `1,174 h ≤ 0 °C`; `Phoenix`: `1.762e-47` vs `3.996e-10`; `Singapore`, `0 h ≤ 0 °C`: `7.656e-62` vs `2.902e-10`; `Positive_only_20_60C`, `13.9–65.8 °C`: `1.202e-44` vs `6.138e-10`).

### 2. `HOPP-01` — `NatLabRockies/HOPP` (`bench_hopp_01.py`)
- **Pinned SHA / patch**: `7d1905ea2b1db17600eeb04be02d7a59e365540a` | [`natlab-hybrids/patches/hopp_01_heuristic_soc_infeasible.patch`](natlab-hybrids/patches/hopp_01_heuristic_soc_infeasible.patch)
- **JSONs**: `HOPP-01_{unpatched,patched}.json`. `10 MWh / 5 MW` grid battery (`SOC ∈ [0.10, 0.90]`, `initial_SOC=0.50`, `PySAM` stubbed) over `365 × 24 = 8,760` variable-`dt` steps (`[0.25, 0.25, 0.5, 1.0, 2.0, 2.0, 1.0, 1.0] × 3 = 24 h/day`), `gen=10.0 MW`, `grid_limit=15.0 MW` (allows genuine cycling: patched executes `1,243` charge and `2,475` discharge active steps; `min_soc=0.10`, `max_soc=0.90`, `final_soc=0.10`).
- Note: An initial run using `grid_limit=10.0 MW` left zero discharge headroom (`total_discharged_mwh=0.0`), pinning SOC at `0.90` after hour 2 (`3,768 / 8,760 = 43.01%` infeasible steps, `8,589.73 MWh` drift); `bench_hopp_01.py` was updated to `grid_limit=15.0 MW` and re-run for the reported JSONs above (`7,015 / 8,760 = 80.08%` infeasible, `13,996.94 MWh` drift; apparent unpatched RTE `9,129.42 / 9,160.78 = 99.66%` vs patched `2,744.07 / 3,113.88 = 88.12%` reflecting `+4 MWh` initial SOC drawdown).

### 3. `OEMOF-03` — `oemof/oemof-solph` (`bench_oemof_03.py`)
- **Pinned SHA / patch**: `cb22cd570f5d717f02c76d228b8bd07d70691f13` (`dev`) | [`flagship-pv-thermal-deep/patches/OEMOF-03.patch`](flagship-pv-thermal-deep/patches/OEMOF-03.patch)
- **JSONs**: `OEMOF-03_{unpatched,patched}.json`. Models `12` sequential typical periods × `4` variable segments (`[6, 6, 8, 4]` h = `24 h/period`, `288 h` total), summer-heavy PV surplus vs winter demand peak, `gas` backup (`120 EUR/MWh`, `0.37 tCO₂/MWh` proxy), and `GenericStorage(nominal_capacity=Investment(ep_costs=15, maximum=50000), balanced=True)`.
- Unpatched uses `(1 - loss_rate[last_seg]) ** (4 * 4)` (`16 h` at the final segment's loss rate!), yielding `inter_period_retention_coeff_p0 = 0.723798` vs exact `0.886166` (`variable_0.2pct_to_2.0pct_per_h`) and `0.922931` vs exact `0.947355` (`mild_0.1pct_to_0.5pct_per_h`). Because the larger loss rate hits during peak-ambient/final segment `4`, unpatched **over-penalizes** inter-period storage carryover — underbuilding storage (`-49.03%`) and forcing `6,571.31 MWh` of backup gas in the `0.2%→2.0%/h` case, or **overbuilding** storage (`+24.74%`) to compensate for phantom losses in the `0.1%→0.5%/h` case.
- **Unpatched secondary observation (NOT fixed by `OEMOF-03.patch`)**: `GenericInvestmentStorageBlock._storage_inter_maximum_level_rule` (`src/oemof/solph/components/_generic_storage.py:1852,1864`) indexes `n.loss_rate[t]` via `i` (`order` position) rather than `k` (cluster ID), raising `IndexError` whenever `len(order) > n_clusters`. Also `solph.processing.results(m)` raised `ValueError` in `_disaggregate_segmentation` on this segmented setup, so `bench_oemof_03.py` reads Pyomo variables directly via `pyo.value(...)` weighted by `es.timeincrement[t]`.

### 4. `TEMOA-02` — `TemoaProject/temoa` (`bench_temoa_01_02.py`)
- **Pinned SHA / patch**: `2451dd9a76f08ead410e36a871302bffdfb0a239` (`main`, editable install verified) | [`emissions-tools/patches/temoa_02.patch`](emissions-tools/patches/temoa_02.patch)
- **JSONs**: `TEMOA_{unpatched,patched}.json`. Runs real `SvMgaSequencer.start()` on bundled `tests/testing_data/test_week.sql` (`unit_commitment.linearized = 1`, `appsi_highs`, `construct_obj` patched to maximize startups so omitted startup/emission terms actively push cost up).
- `base_cost = 1467.5438`:
  - `eps_0pct` (budget `1467.5438`): unpatched `1658.0200` (`+12.98%` vs budget & base) vs patched `1467.5438` (`-1.11e-13%`).
  - `eps_5pct` (budget `1540.9210`): unpatched `1731.3971` (`+12.36%` vs budget, `+17.98%` vs base) vs patched `1540.9210` (`-1.89e-13%`).
  - `eps_10pct` (budget `1614.2981`): unpatched `1766.3453` (`+9.42%` vs budget, `+20.36%` vs base) vs patched `1614.2981` (`-3.33e-13%`).
- Note: `temoa_02.patch` also fixes `MgaSequencer` (`mga_sequencer.py`), which shares the same `total_cost_rule(instance)` pattern.

### 5. `TEMOA-01` — `TemoaProject/temoa` (`bench_temoa_01_02.py`)
- **Pinned SHA / patch**: `2451dd9a76f08ead410e36a871302bffdfb0a239` (`main`, editable install verified) | [`emissions-tools/patches/temoa_01.patch`](emissions-tools/patches/temoa_01.patch)
- **JSONs**: `TEMOA_{unpatched,patched}.json`. 3-period (`2025, 2030, 2035`, `period_length=5`, `global_discount_rate=0.05`), 3-corridor triangle (`R1-R2`, `R2-R3`, `R1-R3`) sharing tech `"tx"`, written through `TableWriter._insert_cost_results` into in-memory SQLite.
- Expected undiscounted startup-emission cost = `3 × 3 × 24 × 2 × 100 × 1.8 × 80 × 5 = 31,104,000.0`; expected discounted = `21,523,258.91`.
- Unpatched writes `18` `output_cost` rows (`9` `R_i-R_j` + `9` endpoint rows), summing to `46,656,000.0` (`emiss`) and `32,284,888.36` (`d_emiss`) — **`1.50×`** rather than `2.00×`. Patched writes `9` rows summing to `31,104,000.0` and `21,523,258.91` (**`1.00×`**).
- **Unpatched secondary bug discovery (NOT fixed by `temoa_01.patch`)**: Verified via pinned `gh api` read of `temoa/_internal/exchange_tech_cost_ledger.py:150-159`: `ExchangeTechCostLedger.get_entries()` calls `region_costs[r1, period, tech, vintage].update({cost_type: ...})` instead of accumulating (`+=`). When ≥2 corridors share `(endpoint, period, tech, vintage)`, each subsequent corridor silently **overwrites** the prior entry — so in our 3-corridor triangle, `exchange_entries` kept only `3 endpoints × 3 periods × 1 corridor's half = 15,552,000.0` (`0.50×`), turning `TEMOA-01`'s `2.00×` double-count into `1.50×`. That overwrite affects any exchange cost type (`INVEST`, `FIXED`, `VARIABLE`, `EMISS`) when corridors share a tech/vintage at a node.

### 6. `ENTSOE-01` — `fboerman/entsoe-py` (`bench_entsoe_01.py`)
- **Pinned SHA / patch**: `2de114ce6dba908dcf7e02179278371514ffcd9b` (`master`) | [`grid-flex-data/patches/ENTSOE-01.patch`](grid-flex-data/patches/ENTSOE-01.patch)
- **JSONs**: `ENTSOE-01_{unpatched,patched}.json`. Full-year `8,760 h` `GL_MarketDocument` XML containing `Hydro Pumped Storage` with `Actual Consumption` only (`10.711136 TWh/yr`) in a `500 TWh / 150 MtCO₂` synthetic grid.
- Unpatched reports `+10.711136 TWh` instead of `-10.711136 TWh` (`21.422272 TWh` swing), distorting net generation (`510.71` vs `489.29 TWh`) and implied grid emission factor (`293.71` vs `306.57 g/kWh`, `-4.19%`). Patched returns exact `0.00%` error and fixes `per_plant=True, nett=True` (`KeyError: 'Hydro Pumped Storage'` -> `ok:[60.0, 100.0]`).

### 7. `FAIR-02` & `FAIR-03` — `OMS-NetZero/FAIR` (`bench_fair_02_03.py`)
- **Pinned SHA / patches**: `95c9051eed6a3d423689a81b9db171b8064005a6` (`master`) | [`climate-iam/patches/fair_02_calculate_alpha_boundary.patch`](climate-iam/patches/fair_02_calculate_alpha_boundary.patch), [`climate-iam/patches/fair_03_ebm_timestep.patch`](climate-iam/patches/fair_03_ebm_timestep.patch)
- **JSONs**: `FAIR_{unpatched,patched}.json`.
- **`FAIR-03`** (`1750–2100`, `gamma=2.0`, `C=[8, 100]`, `κ=[1.2, 0.7]`, `ε=1.2`):
  - `dt=1.0 yr`: bit-for-bit identical (`SSP2-4.5`: `2.550710 °C`; `SSP5-8.5`: `4.818008 °C`).
  - Smooth forcing ramps (`f(t) = target * ((t-1750)/350)^2.6`): small differences (`SSP2-4.5`: `+0.005041 °C` / `+0.197%` at `dt=0.5`, `+0.007576 °C` / `+0.296%` at `dt=0.25`; `SSP5-8.5`: `+0.009522 °C` / `+0.197%` at `dt=0.5`, `+0.014310 °C` / `+0.296%` at `dt=0.25`).
  - `add_forcing(timestep=0.5)` after `init(timestep=1.0)` on `SSP2-4.5` (`701` steps): **`2.867863 °C` vs `2.555778 °C` (`+0.312085 °C`, `+12.21%`)**.
  - Deterministic 1-yr `Var(T0)` ratio (`dt=0.25 / dt=1.0`), propagated via `cov = a_d @ cov @ a_d.T + q_d` from `np.cov(ebm.stochastic_d)` (`n_timesteps=20000`, `sigma_eta=0.5`, `sigma_xi=0.5`, `seed=42`): `1.018638` unpatched vs `0.999984` patched (much smaller than the toy `0.2748` ratio when `sigma_xi` is matched to `sigma_eta`).
- **`FAIR-02`**: On `np.linspace(50, 150, 10001)` (`iirf_max=100.0`), only **`1`** exact hit occurs (`alpha = 0.010178288` vs `65.022253`, a **`6,388.3×`** drop; `237` vs `236` entries `< 1.0`). Real-world impact on smooth floating-point integrations is effectively measure-zero unless an exact boundary (`iirf == iirf_max`) is constructed or clamped upstream.

### 8. `OPENOA-03` — `NatLabRockies/OpenOA` (`bench_openoa_03.py`)
- **Pinned SHA / patch**: `525c9754f468106c22e28dbff95c141b62347729` (`main`) | [`pv-wind-oa/patches/OPENOA-03.patch`](pv-wind-oa/patches/OPENOA-03.patch)
- **JSONs**: `OPENOA-03_{unpatched,patched}.json`. `8,760 h` Weibull (`A=8.5 m/s, k=2.0`, `50 m` & `100 m`, `α=0.14`, cubic power curve proxy `3–12 m/s`).
- `scada_0.1ms_quantized`: unpatched drops `7` `(1.0, 1.0)` hours to `NaN` (`mean u_ref +0.070%`, `u³` `+0.080%`, CF proxy `+0.080%`); patched drops `0` (`0.000%`, `max_abs_err = 7.11e-15 m/s`).
- `scada_1ms_integer`: unpatched drops `275` hours vs `33` patched (`242` valid `1.0 m/s` hours lost; remaining `33` are genuine `0.0 m/s` rounded values). `mean u_ref` bias drops from **`+2.920%` to `+0.393%`** (`+2.527 pp`), `u³` proxy **`+3.243%` to `+0.378%`**, CF proxy **`+3.241%` to `+0.378%`** (`+2.863 pp`). Note: patched `max_abs_err_ms = 1.0` occurs on `(0.0, 1.0)` integer-rounded rows where `np.log(0.0)` is legitimately masked to `NaN` and `compute_shear` falls back to the single non-zero reading (`1.0 m/s`), whereas the analytical `exp_u = sqrt(w1 * w2)` denominator equals `0.0`.

### 9. `SWITCH-04` — `switch-model/switch` (`bench_switch_04.py`)
- **Pinned SHA / patch**: `239d62cbe9baeec3bb05e56487241bdea60740af` (`master`) | [`grid-data-ops/patches/switch_04.patch`](grid-data-ops/patches/switch_04.patch)
- **JSONs**: `SWITCH-04_{unpatched,patched}.json`. 3-period (`2025/2035/2045`), 3-zone (`50/58/65 TWh/yr` demand, `40%/70%/95%` RPS target) invocation of `rps_simple.post_solve`. Reporting-only CSV bug: `TotalSalesInPeriodGWh` is exported in MWh (`1,000.0×` too large: `50M`, `58M`, `65M` vs `50k`, `58k`, `65k GWh`), collapsing implied `RPS / Sales` to `0.040%`, `0.070%`, `0.095%` (patched: `40.0%`, `70.0%`, `95.0%`). Optimization constraints and the adjacent `RPS` share column are unaffected.

### 10. `URBS-04` — `tum-ens/urbs` (`bench_urbs_04.py`)
- **Pinned SHA / patch**: `37487e67e905af3a21360f72c7075be20c533ad9` (`master`) | [`grid-systems/patches/urbs_04_specific_process_costs.patch`](grid-systems/patches/urbs_04_specific_process_costs.patch)
- **JSONs**: `URBS-04_{unpatched,patched}.json` (`168 h`) and `URBS-04_720_{unpatched,patched}.json` (`720 h`). Solves `urbs`'s bundled `Input/single_year_example.xlsx` (`year=2019`, `25` process tuples) with `appsi_highs`.
- Optimization objective (`m.costs` sum: `28.53B` at `168 h`, `31.96B` at `720 h`) agrees to `≤ 4.4e-13%` (`reporting-only`). Inside `m.process_costs`, `Purchase` and `Revenue` are each copied across every one of the `25` process tuples (**`25.0×` exact inflation**):
  - `168 h`: `Purchase` `131,822,680.67` vs true `5,272,907.23` (patched `0.0`); `Revenue` `-4,251.06` vs true `-170.04` (patched `0.0`); `sum_m_process_costs` `+0.482%` (`27.464B` vs `27.332B`).
  - `720 h`: `Purchase` `133,069,732.75` vs true `5,322,789.31` (patched `0.0`); `Revenue` `-63,561.12` vs true `-2,542.44` (patched `0.0`); `sum_m_process_costs` `+0.429%` (`31.157B` vs `31.024B`).

## Reproduction Scripts

All 9 standalone scripts live in [`projects/grid-computation/oss-audits-3/impact_benchmarks_2/`](impact_benchmarks_2/):
- `bench_fair_02_03.py` (`FAIR-02`, `FAIR-03`)
- `bench_pvdeg_01.py` (`PVDEG-01`)
- `bench_openoa_03.py` (`OPENOA-03`)
- `bench_entsoe_01.py` (`ENTSOE-01`)
- `bench_temoa_01_02.py` (`TEMOA-01`, `TEMOA-02`; `--repo <temoa>`)
- `bench_urbs_04.py` (`URBS-04`; `--repo <urbs> --hours {168,720}`, `PYTHONPATH=<urbs>`)
- `bench_switch_04.py` (`SWITCH-04`; `PYTHONPATH=<switch>`)
- `bench_hopp_01.py` (`HOPP-01`; `--repo <HOPP>`, stubs `PySAM`, requires only `numpy`, `pyomo`, `pint`)
- `bench_oemof_03.py` (`OEMOF-03`)

## Cross-Wave Takeaway (Combined `IMPACT_BENCHMARKS.md` + `IMPACT_BENCHMARKS_2.md`, 21 Bugs)

Separating **unit-test toy triggers** from **realistic-scale runs** sharpens submission prioritization markedly:
- **Highest systemic real-world distortions**: `PVDEG-01` (`inf` / `10^34×–10^51×`), `HOPP-01` (`80.1%` infeasible, `~3×` ghost throughput), `OEMOF-03` (`+110.9%` cost, `-49%` storage, `0 -> 2,431 tCO₂`), `TEMOA-02` (`+9.4%..+13.0%` budget overshoot), `ENTSOE-01` (`-4.19%` implied grid EF + `KeyError`), alongside Wave 1's `OSCM-01`, `PYPSAEUR-02`, `DEMAND-02`, `FOXES-02`, and `FINE-03`.
- **High-impact reporting/accounting distortions (LP unaffected)**: `TEMOA-01` (`1.50×` triangle / `2.00×` single-corridor `output_cost`), `SWITCH-04` (`1,000×` CSV sales column), `URBS-04` (`N_pro ×` = `25×` `process_costs` purchase/revenue), plus Wave 1's `PP-04` (`-99%` VSC reporting).
- **Condition-dependent / quantization-dependent / measure-zero**: `FAIR-03` (`+12.2%` on `add_forcing` `dt` mismatch vs `+0.2%..+0.3%` on smooth ramps), `OPENOA-03` (`+2.86 pp` CF bias on integer `1 m/s` SCADA vs `+0.08%` at `0.1 m/s`), `FAIR-02` (`1 / 10,001` exact boundary hit).
