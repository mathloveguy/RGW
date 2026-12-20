# Open-Source Grid UC, Expansion, Dynamics & Data Audit (`oss-audits-4/grid-uc-expansion`)

> **Status:** AI-authored local correctness audit only. Zero external GitHub actions were performed (no issues, PRs, comments, forks, or reactions opened). Any upstream submission awaits explicit owner review and authorization. All local PR drafts live in gitignored draft storage and are not included in this repository.

## Audited Repositories

All four repositories were shallow-cloned (`--depth 1`) at default-branch `HEAD`, left clean (`dirty=0`) after patch verification, and checked read-only against GitHub issues and PRs (all states).

| Repository | Branch @ Pinned SHA | License | Stars | Last Push (UTC) | Verified Bugs | Notes |
| --- | --- | --- | --- | --- | ---: | --- |
| `energy-modelling-toolkit/Dispa-SET` | `master @ b30cc1a4a16b51ef2a1b33b1647647766180864f` | `EUPL-1.2` | 98 | `2026-11-04T21:09:13Z` | 4 | `CONTRIBUTING.md` welcoming; no AI ban |
| `sylvan-energy/gridpath` *(redirect from `blue-marble/gridpath`)* | `develop @ 6107e220975f0c63240da7ff55969f77850e7032` | `Apache-2.0` | 138 | `2026-12-18T22:57:46Z` | 3 | No root `CONTRIBUTING*` or AI ban |
| `CURENT/andes` | `master @ 9341e6270cec68ebf118e67e612d28c85bc000b8` | `GPL-3.0-or-later` (`LICENSE`; GH API: `other`) | 404 | `2026-12-09T03:00:37Z` | 4 | `CONTRIBUTING.rst` welcoming; no AI ban (requests tests & `flake8`) |
| `catalyst-cooperative/pudl` | `main @ 42715c27a4c5de3fe215e48a7ed96d6e5a08f696` | `MIT` | 631 | `2026-12-20T08:57:27Z` | 4 | `CONTRIBUTING.rst:26-58` LLM policy (see below); pure-Python logic only, zero multi-GB downloads |

**Total verified, previously unreported bugs:** **15** (15 standalone reproducers, 15 minimal `.patch` files totaling 914 lines, 15 gitignored local PR drafts).

*These are code-level correctness defects verified with synthetic minimal reproducers and unit regression tests. They do not imply downstream adoption, upstream acceptance, or measured climate effects.*

---

## Summary of Verified Bugs

### `energy-modelling-toolkit/Dispa-SET` (`master @ b30cc1a4`)

| ID | File:Line | Root Cause & Quantified Distortion | Patch (lines) | Repro |
| --- | --- | --- | --- | --- |
| `DISPASET-01` | `dispaset/postprocessing/postprocessing.py:647, 682, 696` | `CostExPost` uses `=+` (overwrites `FixedCosts` with last unit only) and **negates** `CostShutDown` (`startups < 0`) and `CostRampDown` (`ramping < 0`), subtracting them instead of adding per `UCM.gms:770-772, 856-872`. Repro: `FixedCosts=[0,20,20]` vs `[100,20,20]`, `CostShutDown=[0,-300,0]` vs `[0,300,0]`, `CostRampDown=[-80,-320,0]` vs `[80,320,0]`; total **`-360 EUR`** vs **`+1,140 EUR`** (`1,500 EUR` / `-131.6%` sign flip). | [DISPASET-01.patch](patches/DISPASET-01.patch) (89) | [DISPASET-01_repro.py](repros/DISPASET-01_repro.py) |
| `DISPASET-02` | `dispaset/postprocessing/postprocessing.py:412-413` | `get_result_analysis` swaps `/ 1e6` MWh↔TWh scaling: `Curtailment` omits `/ 1e6` (`500.0` vs `0.0005 TWh`, **`1,000,000x` too large**), while `MaxCurtailemnt` divides by `1e6` (`0.0003` vs `300.0 MW`, **`1,000,000x` too small**), disagreeing with `ZoneData` lines `481-482`. | [DISPASET-02.patch](patches/DISPASET-02.patch) (87) | [DISPASET-02_repro.py](repros/DISPASET-02_repro.py) |
| `DISPASET-03` | `dispaset/preprocessing/utils.py:413-418` | `group_plants` checks `(plants['Sector1'] != np.nan).all()`, which is always `True` (`NaN != NaN`), so `groupby(..., dropna=True)` drops **100%** of `Sector1=NaN` rows (`0.0 MW` / `0` rows vs `300.0 MW` / `1` row) and shadows the `Sector2` branch on line 417 (`1` merged row vs `2` distinct `Sector2` rows). Fix uses `.notna().all()` and checks `Sector1 + Sector2` before `Sector1`-only. | [DISPASET-03.patch](patches/DISPASET-03.patch) (72) | [DISPASET-03_repro.py](repros/DISPASET-03_repro.py) |
| `DISPASET-04` | `dispaset/preprocessing/data_check.py:337, 342` | `check_chp` uses impossible chained comparisons `0 > plant_powertoheat > 10` and `0 > plant_powerlossfactor > 1` (always `False`), silently accepting invalid `p2h` `CHPPowerToHeat=-0.5`, `extraction` `CHPPowerToHeat=15.0`, and `CHPPowerLossFactor` `-0.2` / `1.5`. Fix uses explicit `x < 0 or x > max`. | [DISPASET-04.patch](patches/DISPASET-04.patch) (60) | [DISPASET-04_repro.py](repros/DISPASET-04_repro.py) |

- **Verification:** All 4 repros exit `1` unpatched and `0` patched; all 4 new pytest tests (`tests/unit/test_cost_ex_post.py`, `test_result_analysis_units.py`, `test_group_plants.py`, `test_check_chp.py`) fail unpatched (`1`) and pass patched (`0`); `git apply --check --whitespace=error` solo, stacked forward, and reverse clean. Stacked suite (`4` new tests + `test_data_check.py`, `test_utils.py`, `test_postprocess_filters.py` with `gams.core.gdx` stubbed): **`42 passed, 28 warnings in 0.68s`**.
- **Test environment note:** `dispaset/misc/gdx_handler.py:28` eagerly imports `gams.core.gdx`; `test_postprocess_reference.py` calls `input("GAMS path: ")`; `test_config_loader.py` requires `xlrd`; `test_ptdf*.py` hit pandas 3 string-index `KeyError: 0`. None are caused by these patches.

### `sylvan-energy/gridpath` (`develop @ 6107e220`)

| ID | File:Line | Root Cause & Quantified Distortion | Patch (lines) | Repro |
| --- | --- | --- | --- | --- |
| `GRIDPATH-01` | `ra_toolkit/project/availability/outages/create_availability_iteration_input_csvs.py:677` | `get_weighted_availability_adjustment` checks loop variable `if hybrid_stor:` (from the last row) instead of `if project_hyb_stor_outage_adjustment:` (mirroring line 672). When `A_hyb` has `hybrid_stor=1` and last unit `B_gen_only` has `hybrid_stor=0`, returns `hyb_stor_adj = None` instead of `[0.9, 0.9, 0.9, 0.9]` (and raises `UnboundLocalError` if empty). | [GRIDPATH-01.patch](patches/GRIDPATH-01.patch) (72) | [GRIDPATH-01_repro.py](repros/GRIDPATH-01_repro.py) |
| `GRIDPATH-02` | `gridpath/project/operations/operational_types/gen_hydro_water.py:664, 674` | `total_ramp_up_constraint_rule` and `total_ramp_down_constraint_rule` multiply MW ramp delta (`GenHydroWater_Ramp_Up_MW` / `Ramp_Down_MW`) by `mod.hrs_in_tmp[tmp]` when comparing against `total_ramp_up_limit_mw` / `total_ramp_down_limit_mw` (`db/db_schema.sql:3556`: `FLOAT`, MW; masked by `hrs_in_tmp=1` and `limit=0` in shipped example). With `hrs_in_tmp={1:4.0, 2:0.25}` and ramps `30, 40 MW` (`70 MW` vs `100 MW` limit), LHS is **`130.0` (`feasible=False`)** instead of **`70.0` (`feasible=True`)**. | [GRIDPATH-02.patch](patches/GRIDPATH-02.patch) (59) | [GRIDPATH-02_repro.py](repros/GRIDPATH-02_repro.py) |
| `GRIDPATH-03` | `gridpath/project/operations/operational_types/fuel_prod.py:306` | `fuel_in_storage_tracking_rule` executes `raise ("Linked horizons are not implemented yet for fuel production facilities.")`, raising `str` (`TypeError: exceptions must derive from BaseException`) instead of `NotImplementedError`. | [GRIDPATH-03.patch](patches/GRIDPATH-03.patch) (41) | [GRIDPATH-03_repro.py](repros/GRIDPATH-03_repro.py) |

- **Verification:** All 3 repros exit `1` unpatched and `0` patched; all 3 new pytest tests (`test_hybrid_stor_mixed_units.py`, `test_gen_hydro_water_total_ramp_units.py`, `test_fuel_prod_linked_horizon.py`) fail unpatched and pass patched; solo, stacked forward, and reverse clean. Stacked suite (3 new tests + `test_create_availability_iteration_input_csvs.py`, `test_gen_hydro_water.py`, `test_fuel_prod.py`): **`16 passed, 16 warnings in 9.89s`**.

### `CURENT/andes` (`master @ 9341e627`)

| ID | File:Line | Root Cause & Quantified Distortion | Patch (lines) | Repro |
| --- | --- | --- | --- | --- |
| `ANDES-01` | `andes/models/line/line.py:216, 220` | `Line.a2.e_str` and `Line.v2.e_str` use sending-end `gh`/`bh` instead of receiving-end `gk`/`bk`, making `g2`, `b2`, `gk`, `bk` dead in PFlow/TDS and disagreeing with `Line.build_ybus()` (line 277). With `g1=b1=0, g2=0.05, b2=0.20`, PFlow gives `v2=1.0, a2=0.0` with Y-bus mismatch **`P2=0.050000 pu, Q2=-0.200000 pu`**. | [ANDES-01.patch](patches/ANDES-01.patch) (47) | [ANDES-01_repro.py](repros/ANDES-01_repro.py) |
| `ANDES-02` | `andes/models/line/line.py:333` | `Line.build_Bp` checks `'fdxb'` typo instead of `'fdbx'` (validated on line 319), retaining line resistance `r` in `Bp`. For `r=0.1, x=0.1`, returns **`Bp[0,0]=-5.0`** instead of **`-10.0`** (**50% error**). | [ANDES-02.patch](patches/ANDES-02.patch) (35) | [ANDES-02_repro.py](repros/ANDES-02_repro.py) |
| `ANDES-03` | `andes/io/matpower.py:355-362` | `system2mpc` uses fancy-index assignment `bus[pq_pos, 2] = ...` and `bus[shunt_pos, 4] = ...`, overwriting co-located `PQ`/`Shunt` entries instead of summing. With 2 PQs (`0.4+j0.1`, `0.6+j0.2`) and 2 shunts (`0.02+j0.05`, `0.03+j0.10`) on bus 2, exports `Pd=60, Qd=20, Gs=3, Bs=10` instead of `100, 30, 5, 15`. Fix uses `np.add.at`. | [ANDES-03.patch](patches/ANDES-03.patch) (51) | [ANDES-03_repro.py](repros/ANDES-03_repro.py) |
| `ANDES-04` | `andes/routines/pflow.py:320-321` | `PFlow.run` reads `self.mis[-2]` unchecked (raises `IndexError` when `niter==0` leaves `len(self.mis)==1`) and uses `np.argmax(np.abs(system.dae.xy))` (logs largest variable value instead of largest mismatch `system.dae.fg`). | [ANDES-04.patch](patches/ANDES-04.patch) (72) | [ANDES-04_repro.py](repros/ANDES-04_repro.py) |

- **Verification:** All 4 repros exit `1` unpatched and `0` patched; all 4 new pytest tests (`test_line_asymmetric_shunt.py`, `test_line_build_bp_fdbx.py`, `test_matpower_colocated_devices.py`, `test_pflow_nonconvergence_log.py`) fail unpatched and pass patched; solo, stacked forward, and reverse clean. Stacked suite (4 new unit tests + `tests/integration/test_case.py` + `tests/integration/test_known_good.py`): **`30 passed, 3 failed (optional matplotlib/xlsxwriter missing in lean venv), 14 warnings in 5.58s`**.

### `catalyst-cooperative/pudl` (`main @ 42715c27`)

| ID | File:Line | Root Cause & Quantified Distortion | Patch (lines) | Repro |
| --- | --- | --- | --- | --- |
| `PUDL-01` | `src/pudl/transform/eia923.py:1417-1419` | `_core_eia923__monthly_cooling_system_information` multiplies `annual_average_{consumption,discharge,withdrawal}_rate_cubic_feet_per_second` by `cfs_in_gpm = 448.8311688` via `cooling_water_rate_cols` (line 1416), then multiplies all `endswith("_cubic_feet_per_second")` columns by `cfs_in_gpm` a **second time** (`201,449.418086×` instead of `448.831169×`). Repro: consumption `201449.418086` vs `448.831169`, discharge `402898.836173` vs `897.662338`, withdrawal `604348.254259` vs `1346.493506` (all **`448.831169×`** too large; leaves `range(2008, 2013)` mask untouched pending raw 2012 Excel check). | [PUDL-01.patch](patches/PUDL-01.patch) (71) | [PUDL-01_repro.py](repros/PUDL-01_repro.py) |
| `PUDL-02` | `src/pudl/helpers.py:1537-1544` | `groupby_agg_label_unique_source_or_mixed` builds a `list` instead of a `set`, so repeated identical `fuel_cost_per_mmbtu_source` values (e.g. `['original', 'original']` or `['eiaapi', nan, 'eiaapi']`) trigger `len(sources) > 1` and are mislabeled **`'mixed'`** instead of **`'original'`** / **`'eiaapi'`** in `out_eia923__{monthly,yearly}_fuel_receipts_costs` (and `mcoe.py:562`). | [PUDL-02.patch](patches/PUDL-02.patch) (47) | [PUDL-02_repro.py](repros/PUDL-02_repro.py) |
| `PUDL-03` | `src/pudl/output/eia923.py:550-556` | `generation_fuel_combined_agg_eia923` discards the return value of `gfn.assign(fuel_mmbtu_per_unit=...)` (unlike sibling `out_eia923__generation_fuel_combined` at line 263, which assigns `gfn_agg = gfn_agg.assign(...)`), leaving `fuel_mmbtu_per_unit` as **`NaN`** for all `energy_source_code == "NUC"` rows even when `fuel_consumed_units != 0` (repro: plant 2 `nan` vs `25.0`, while zero-unit plant 3 remains `NaN`). | [PUDL-03.patch](patches/PUDL-03.patch) (66) | [PUDL-03_repro.py](repros/PUDL-03_repro.py) |
| `PUDL-04` | `src/pudl/transform/eia923.py:1845` | `_core_eia923__energy_storage` passes singular `["fuel_unit"]` to `pudl.helpers.simplify_strings` instead of plural `["fuel_units"]` (`package_data/eia923/column_maps/energy_storage.csv` and line 1847), silently skipping normalization before `.map(...)`. Repro: `["Megawatthours", "  MCF ", "Barrels", "Short Tons"]` -> **`[nan, nan, nan, nan]`** instead of `['mwh', 'mcf', 'barrels', 'short_tons']`. | [PUDL-04.patch](patches/PUDL-04.patch) (45) | [PUDL-04_repro.py](repros/PUDL-04_repro.py) |

- **Verification:** Executed on **Python 3.14.6 + `pandas==3.1.2`, `numpy==2.5.5`, `pyarrow==26.0.1`, `pydantic==2.14.4`, `pydantic-settings==2.16.4`, `sqlalchemy==2.1.10`, `duckdb==2.0.1`, `pytest==9.2.0`** (matching `pyproject.toml` pins `requires-python = ">=3.14,<3.15.0a0"` and `pandas>=3.1,<4`). All 4 repros exit `1` unpatched and `0` patched; all 4 new zero-stub upstream-style pytest files (`tests/unit/transform/eia923_cooling_test.py`, `tests/unit/helpers_unique_source_test.py`, `tests/unit/output/eia923_test.py`, `tests/unit/transform/eia923_energy_storage_test.py`) fail unpatched (`EXIT=1`) and pass patched; solo, stacked forward, and reverse `git apply --check --whitespace=error` clean. Stacked suite (4 new tests + upstream `tests/unit/transform/eia923_test.py`): **`38 passed in 0.51s`**.
- **Test environment note:** Optional heavy dependencies (`dagster`, `geopandas`, `polars`, `pandera`, `pint`, `frictionless`, etc.) were stubbed in the lean repro/pytest runner; full `pudl.metadata.classes.PUDL_PACKAGE` schema init hit a `np.int64` validation error under this un-locked subset, so `PUDL_PACKAGE.encode` and `apply_pudl_dtypes` were identity-stubbed in the lean runner for `PUDL-01/03/04` (`PUDL-02` imports `pudl.helpers` with zero `pudl` stubs). None of the unit-conversion, string-normalization, or aggregation logic was mocked. All 4 patches are 45–71 lines (well below PUDL's `<500` LOC PR guideline). Note: `pudl` also has zero Python 3.12 syntax errors, though Python 3.12 lacks PEP 649 deferred annotations (`pudl/helpers.py:2378`).

---

## Read-Only GitHub Deduplication Log

All queries used read-only `gh issue list --repo <r> --state all --limit 50 --search "<q>"` and `gh pr list --repo <r> --state all --limit 50 --search "<q>"`, plus `gh issue view` / `gh pr view` on close matches.

- **`energy-modelling-toolkit/Dispa-SET`**: Searched `CostExPost`, `FixedCosts`, `CostShutDown`, `CostRampDown`, `OutputCurtailedPower`, `Curtailment`, `group_plants`, `Sector2`, `PTDF_matrix`, `new_feeder`, `boundary_sector`, `interconnections`, `get_imports`, `gams.core`, `check_chp`, `CHPPowerToHeat`, `check_MinMaxFlows`, `adjust_flexibility`, `get_result_analysis`, `PTDF`, `process_boundary_sector_interconnections`. Inspected `#29` (closed, old penalty update), `#24` (closed, `get_units_operation_cost`), `#108` (open, spillage in curtailment), PR `#15` (merged, country codes), PR `#37` (closed, RoW detection). Zero duplicates.
- **`sylvan-energy/gridpath`**: Searched `fuel_prod`, `dr.py`, `DR_Energy_Balance`, `Ramp_Down_When_On_Headroom`, `tx_dcopf`, `parallel`, `gen_hydro_water`, `hybrid_stor`, `create_availability_iteration_input_csvs`, `total_ramp_up_limit`, `linked horizons`, `Ramp_Down_When_On`, `tx_dcopf parallel`, `stor_stress_hrz`. Closest PRs `#1514`, `#1533`, `#1461`, `#1443` and issues `#17`, `#585`, `#1102`, `#1111` are unrelated. Zero duplicates.
- **`CURENT/andes`**: Searched `gk`, `fdbx`, `fdxb`, `system2mpc`, `build_Bp`, `self.mis`, `g2`, `b2`. Only unrelated hits (PR `#437`, issue `#84`). Zero duplicates.
- **`catalyst-cooperative/pudl`**: Searched:
  - `cooling_system_information OR cfs_in_gpm OR cubic_feet_per_second`, `448.83 OR gallons_per_minute OR cooling water OR annual_average_withdrawal` -> inspected PR `#3405` (merged, originally introduced cooling transforms; no report of double multiplication).
  - `groupby_agg_label_unique_source_or_mixed OR fuel_cost_per_mmbtu_source`, `fuel_cost_per_mmbtu_source OR unique_source OR mixed` -> inspected issue `#3889` (closed) & PR `#3892` (merged, rolling fuel cost average bug); PR `#4525` (dbt schema metadata). Zero duplicates.
  - `generation_fuel_combined fuel_mmbtu_per_unit OR gfn.assign`, `nuclear fuel_mmbtu_per_unit` -> 0 matches for `gfn.assign`; 5 issues / 1 PR unrelated to discarded `.assign()`. Zero duplicates.
  - `energy_storage fuel_units OR fuel_unit`, `simplify_strings fuel_unit OR energy_storage fuel_units` -> inspected PR `#3546` (merged, originally introduced `_core_eia923__energy_storage`); no report of singular/plural typo. Zero duplicates.
  - `cmi_with_msha OR mine_id_msha OR entity_coalmine` -> inspected open issue `#3213` and closed PR `#1991` (**confirmed duplicate — excluded from reported bugs!**).

---

## Deferred Observations, Known Issues & Negative Leads

Recording these avoids duplicate effort in future audits:

- **`energy-modelling-toolkit/Dispa-SET`**:
  - `dispaset/preprocessing/boundary_sector.py:85, 89`: missing `interconnections` import (`NameError`).
  - `dispaset/preprocessing/data_check.py:48` (`.count()` vs `.sum()`), `122` (`(df_min > df_max).any()` ambiguous truthiness on DataFrame), `406-413` (`> 1` shadows `> 24`).
  - `dispaset/preprocessing/utils.py:867-967` (`PTDF_matrix` indexes `feeder` instead of `new_feeder` after dropping unavailable lines + pandas 3 string-index `KeyError: 0`), `1176-1177` (`adjust_flexibility` stale `z`), `1196` (missing `abs`).
  - `dispaset/postprocessing/postprocessing.py:295, 898` (`key[:len(z)] == z` prefix collision), `658` (pandas 3 `bool`->`float64` `TypeError` in `CostExPost`), `1353/1417` (`get_frequency_security_constraints` `.append`/precedence).
  - `dispaset/GAMS/UCM.gms:1269` (`EQ_Boundary_Sector_Storage_balance` missing `*TimeStep`); `dispaset/solve_linopy.py` is a stub; `dispaset/misc/gdx_handler.py:28` eagerly imports `gams.core.gdx`.
- **`sylvan-energy/gridpath`**:
  - `gridpath/project/operations/operational_types/dr.py:205-211, 226-229`: deprecated module (`energy_balance_rule` omits `hrs_in_tmp * tmp_weight`, `energy_budget_rule` omits `tmp_weight`).
  - `gridpath/transmission/operations/operational_types/tx_dcopf.py:340, 396`: known `# TODO` for parallel edges.
  - `gridpath/project/operations/operational_types/gen_commit_cap.py:1009-1022`: marked `# TODO: bug`, harmless because `Ramp_Down_When_On_MW` is unused on the first linear timepoint.
  - `gridpath/project/operations/operational_types/fuel_prod.py:396`: stale docstring says "negative", but caller `aggregate_project_fuel_burn.py` subtracts it so `+Release_Fuel` is actually correct.
- **`CURENT/andes`**:
  - `andes/interop/pandapower.py:250` (`# mS` comment typo; value is `uS`, matches `g_us_per_km`), `310` (`_to_pp_trafo` ignores `g`/`b1`/`b2`).
  - `andes/models/line/line.py:200` (`r+1e-8, x+1e-8` regularization vs `build_ybus`), `339` (`build_Bp` stores into `self.Bdc` rather than `self.Bp`).
- **`catalyst-cooperative/pudl`**:
  - **Duplicate (already reported, NOT patched):** `src/pudl/transform/eia923.py:1210` (`cmi_df.drop(cmi_df[cmi_df["mine_id_msha"] > 0].index)` discards return value) — already tracked in open issue `#3213` and closed PR `#1991`.
  - `src/pudl/helpers.py:1464-1493` (`generate_rolling_avg`): inner merge on line 1484 drops missing months so rolling averages operate over observed rows rather than calendar months (and `output/ferc1.py:751` calls it on annual data with `freq="MS"`). Existing `tests/unit/helpers_test.py:985-1037` explicitly locks in the current DFO missing-month outputs, so this was **not** patched as an unambiguous bug.
  - `src/pudl/analysis/mcoe.py:562, 576-581`: `one_fuel_agg` computes `fuel_cost_per_mmbtu_source` with `groupby_agg_label_unique_source_or_mixed`, then line 579 does not merge that column back (keeps the per-row value and calls `drop_duplicates`).
  - `src/pudl/helpers.py:1434` (`if any("zip_code" for col in df.columns):` always `True` when non-empty; harmless because line 1435 filters); `helpers.py:3184-3185` (`parse_address` duplicates `OccupancyType`); `helpers.py:986, 991-992` (`cleanstrings_series` mutates caller `str_map` in place and casts `np.nan`/`pd.NA` to `"nan"`/`"<NA>"`).
  - `src/pudl/transform/eia923.py:636` (legacy `plants_eia923` discards `drop_duplicates` return value); `eia923.py:888-899` (`_aggregate_duplicate_boiler_fuel_keys` appears unused; multiplies `relative_cols` by `fuel_fraction` before `.sum()` which underweights when one duplicate is `NaN`).
  - `src/pudl/transform/eia923.py:1415` (`range(2008, 2013)` excludes 2013 while the comment says "between 2008 and 2013"; docstring says 2013 changed to GPM, so untouched without raw Excel files); `eia923.py:1448-1470` (`cooling_system_information_continuity` sets `n_outliers_allowed=3`, masking jumps across the 3 annual rate columns).

---

## Upstream `CONTRIBUTING*` & AI-Submission Policies

- **`energy-modelling-toolkit/Dispa-SET`**: `CONTRIBUTING.md` welcomes PRs; no AI/LLM prohibition.
- **`sylvan-energy/gridpath`**: No root `CONTRIBUTING*` file; no AI/LLM prohibition found.
- **`CURENT/andes`**: `CONTRIBUTING.rst` welcomes PRs; no AI/LLM prohibition; requests tests and `flake8` compliance.
- **`catalyst-cooperative/pudl`**: `CONTRIBUTING.rst:26-58` defines an **LLM use policy**:
  1. All PRs are reviewed by a human; optimize for human reviewability.
  2. When reviewing/self-reviewing, write a human synthesis ("what changed? Why? What did you learn?").
  3. Briefly disclose LLM usage in the PR description so reviewers know what to expect.
  4. No proprietary LLM tooling lock-in.
  5. Keep PRs `<500` LOC and target `main`.
  - All 4 local `PUDL-01..04` PR drafts include a brief LLM-disclosure placeholder and target `main` at 45–71 lines each.

## Local Artifacts

- Patches: `projects/grid-computation/oss-audits-4/grid-uc-expansion/patches/` (15 `.patch` files)
- Reproducers: `projects/grid-computation/oss-audits-4/grid-uc-expansion/repros/` (15 `*_repro.py` files)
- Clean shallow clones retained temporarily for independent verification at `/tmp/rgw_oss_4/grid-uc-expansion/{Dispa-SET,gridpath,andes,pudl}` (lean venv deleted).
- Gitignored PR drafts: `workspace/agy/oss-audits-4-drafts/grid-uc-expansion/pr_drafts/` (15 `.md` files).
