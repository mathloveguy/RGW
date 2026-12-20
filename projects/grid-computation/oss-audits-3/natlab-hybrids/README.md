# Open-Source Battery-Lifetime, Hybrid Dispatch, Wind-SCADA & Bifacial-PV Audits — Batch 3 (Wave 2)

Targeted local code audits, standalone reproducers, and minimal fix patches (each including an upstream-style `pytest` regression test) across four active Python repositories: `NatLabRockies/BLAST-Lite`, `NatLabRockies/HOPP`, `NatLabRockies/flasc`, and `pvlib/solarfactors` (substituting for `NatLabRockies/reV`, skipped after checkout hit 1.1 GB and low disk space).

> **Epistemic status & external-action boundary**: These are **AI-authored local code audits** verified against pinned upstream commits and standalone reproducers in local virtualenvs (`2026-12-20T14:55Z`). They are **not** independent maintainer reviews, merged upstream fixes, real-world adoption, or realized emissions reductions. **Zero** external GitHub issues, pull requests, comments, forks, or reactions were opened. All 8 `.patch` files and 8 local PR drafts (in gitignored `workspace/agy/oss_3/natlab-hybrids/pr_drafts/`) are strictly local proposals pending explicit owner authorization.

---

## 1. Audited Repositories & Summary (8 Verified, Unreported Bugs Across 4 Repos)

None of the 4 audited repositories (nor skipped `NatLabRockies/reV`) overlap any previously audited repo (`PyPSA/PyPSA`, `pandapower`, `pvlib-python`, `oemof-solph`, `pandapipes`, `atlite`, `OCHRE`, `linopy`, `tespy`, `calliope`, `rdtools`, `floris`, `opendsm`, `windpowerlib`, `foxes`, `PyBaMM`, `oemof-demand`, `oemof-thermal`).

| Repository | License | Branch & Pinned SHA | Live `pushedAt` (UTC) | `archived` | Bugs Packaged |
| --- | --- | --- | --- | --- | --- |
| `NatLabRockies/BLAST-Lite` | BSD-3-Clause in `LICENSE` (note `pyproject.toml` classifier says Apache-2.0) | `main` @ `991591726c07c74b5d8131e9090fee190d2e5d57` | `2026-11-03T00:00:15Z` | `false` | **3** (`BLAST-01`, `BLAST-02`, `BLAST-03`) |
| `NatLabRockies/HOPP` | BSD-3-Clause | `main` @ `7d1905ea2b1db17600eeb04be02d7a59e365540a` | `2026-04-10T22:16:51Z` | `false` | **2** (`HOPP-01`, `HOPP-02`) |
| `NatLabRockies/flasc` | BSD-3-Clause | `main` @ `8c718603c679106559251e21bb2559000b7a64d7` | `2026-10-01T23:07:39Z` | `false` | **2** (`FLASC-01`, `FLASC-02`) |
| `pvlib/solarfactors` | BSD-3-Clause | `main` @ `ecbfc863657e239817603a43898ae173c7ccad9c` | `2026-01-15T22:33:51Z` | `false` | **1** (`SF-01`) |
| `NatLabRockies/reV` *(skipped)* | BSD-3-Clause | `main` @ `c1b55a676f9905d5c4c7b596405fc68a339d6236` | `2026-12-18T06:30:10Z` | `false` | **0** (checkout unpacked to 1.1 GB while host hit 177 MiB free + requires `NLR-PySAM>=8` & GIS stack; removed to free disk) |

| ID | Repo & Pinned SHA | Location | Severity | Root Cause | Quantified Modeled Distortion / Failure | Patch & Verification |
| --- | --- | --- | --- | --- | --- | --- |
| **BLAST-01** | `NatLabRockies/BLAST-Lite` `99159172` | `blast/models/degradation_model.py:325-327` | Medium-High | `soc[prior_breakpoint:breakpoint + 1] = soc_` overwrites `soc[breakpoint]` before computing `soc_[-1] - soc[breakpoint]`, so the continuity shift added to `soc[breakpoint + 1:]` is always `0.0` when `is_conserve_energy_throughput=True` (distinct from open issue `#7`). | `orig_soc=[0.5, 0.8, 0.6, 0.7, 0.5]`, `bp=2`, `q=0.80`: `seg0_end=0.625000`, `intended_shift=0.025000`, `actual_shift=0.000000`, `seg1_start=0.700000` vs **`0.725000`**. | [`blast_01_soc_breakpoint_shift.patch`](patches/blast_01_soc_breakpoint_shift.patch) — repro exits `1` unpatched / `0` patched; new test fails unpatched (`0.7 != 0.725`), passes patched (`0.90s`). |
| **BLAST-02** | `NatLabRockies/BLAST-Lite` `99159172` | `blast/utils/functions.py:123-126` | Medium-High | `make_inputs_periodic()` passes `t_secs[idx:]` (length `N`) as `xp` and `[soc[idx], soc[0]]` (length `2`) as `fp` to `numpy.interp()`. | Guaranteed crash (`ValueError: fp and xp are not of the same length.`) whenever `len(t_secs[idx:]) != 2` (e.g., 48 h hourly input, `interp_time_window_hours=6.0`). | [`blast_02_make_inputs_periodic.patch`](patches/blast_02_make_inputs_periodic.patch) — repro exits `1` unpatched / `0` patched (`End SOC: 0.2 Start SOC: 0.2`); new test fails unpatched, passes patched (`0.95s`). |
| **BLAST-03** | `NatLabRockies/BLAST-Lite` `99159172` | `blast/utils/functions.py:169` | Medium | `assemble_one_year_input()` hardcodes `31104000` s (`360` days) instead of `365 * 24 * 3600 = 31536000` s (cf. `tile_to_one_year()` at line 201). | Silently drops **5 full days (120 hours = `1.37%` of a year)**: returns `8640` hourly rows (`360.0` days, `max_Time_s=31100400`) instead of `8760` (`365.0` days). | [`blast_03_assemble_one_year_360d.patch`](patches/blast_03_assemble_one_year_360d.patch) — repro exits `1` unpatched / `0` patched (`8760` rows, `max_Time_s=31532400`, zero NaNs); combined `BLAST-Lite/tests` (`01+02+03`, `numpy==1.26.4`): `1 failed, 25 passed, 1 warning in 1.12s` vs baseline `1 failed, 22 passed, 1 warning in 1.27s` (same pre-existing `TestCrate::test_one_c`, covered by open PR `#11`). |
| **HOPP-01** | `NatLabRockies/HOPP` `7d1905ea` | `hopp/simulation/technologies/dispatch/power_storage/simple_battery_dispatch_heuristic.py:149, 157, 192-206` | High | (1) `update_soc()` hardcodes `self.time_duration[0]` instead of timestep `t`'s duration. (2) `_fix_dispatch_model_variables()` clamps fixed `soc` to `[min_soc, max_soc]` while fixing `charge_power`/`discharge_power` to unclamped `dispatch_factor * maximum_power`. | Variable `dt=[0.5, 2.0, 1.0, 1.0]`, `dispatch=-0.5` from `soc=0.5`: `soc[1]=0.617263` vs `0.900000` (clamped from `0.96905`). Clamping case (`initial_soc=85%`, `dispatch=-0.8`): `soc=0.9000`, `charge_MW=4.0000`, `rhs=1.2252`, **`soc_inventory` residual `-0.3252` (`t=0`) and `-0.3752` (`t=1`)** (Pyomo infeasible). | [`hopp_01_heuristic_soc_infeasible.patch`](patches/hopp_01_heuristic_soc_infeasible.patch) — repro exits `1` unpatched / `0` patched (`t=0: charge_MW=0.5330, residual=0.0000`); new test fails unpatched, passes patched (`0.64s`, `--noconftest`, stubbed `PySAM`). |
| **HOPP-02** | `NatLabRockies/HOPP` `7d1905ea` | `hopp/simulation/technologies/dispatch/power_storage/one_cycle_battery_dispatch_heuristic.py:126-132, 151-157` | Medium | `_discharge_battery()` and `_charge_battery()` compare and assign energy remaining (`hours`) directly to `fixed_dispatch[idx]` (power fraction) without dividing by `self.time_duration[idx]`. | With `dt=0.5 h`, `max_charge_fraction=0.9`, `1.0 h` target: exponential decay across all 8 price slots `[-0.9, -0.55, -0.275, -0.1375, -0.06875, -0.034375, -0.0171875, -0.00859375]` (`sum=0.995703125`), charging during the highest-price peak slot (symmetric bug on discharge). | [`hopp_02_one_cycle_dt_scaling.patch`](patches/hopp_02_one_cycle_dt_scaling.patch) — repro exits `1` unpatched / `0` patched (`[-0.9, -0.9, -0.2, 0, ...]`, `sum=1.0`); combined `HOPP` heuristic tests (`01+02`, `--noconftest`): `2 passed in 0.60s`. |
| **FLASC-01** | `NatLabRockies/flasc` `8c718603` | `flasc/data_processing/time_operations.py:196-198` | High | `df_downsample(..., min_periods=k)` constructs `N_counts` with `*_N` column names (`ws_N`, `wd_sin_N`, `wd_cos_N`) and runs `df_mean[N_counts < min_periods] = None` against `df_mean` (`ws`, `wd`). Mismatched column labels cause pandas to mask nothing. | Bin 0 with 1/5 valid sample (`min_periods=4`) silently retains `ws=5.0` and `wd=30.0` instead of `NaN`. | [`flasc_01_downsample_min_periods.patch`](patches/flasc_01_downsample_min_periods.patch) — repro exits `1` unpatched / `0` patched (`ws=NaN, wd=NaN` for bin 0; `6.0, 40.0` for bin 1); new test fails unpatched, passes patched (`0.99s`). |
| **FLASC-02** | `NatLabRockies/flasc` `8c718603` | `flasc/data_processing/time_operations.py:390-396` | Low-Medium | `df_resample_by_interpolation()` indexes `circular_cols[0]` without checking `len(circular_cols) == 0`. | Passing `circular_cols=[]` crashes with `IndexError: list index out of range`. | [`flasc_02_resample_empty_circular_cols.patch`](patches/flasc_02_resample_empty_circular_cols.patch) — repro exits `1` unpatched / `0` patched (`[5.0, 6.0, 7.0, 8.0, 9.0]`); combined `flasc` tests (`01+02` + `circular_statistics_test.py` + `dataframe_manipulations_test.py`): `13 passed in 1.14s`. |
| **SF-01** | `pvlib/solarfactors` `ecbfc863` | `pvfactors/viewfactors/calculator.py:156` | Medium | `VFCalculator.build_ts_vf_aoi_matrix()` aliases `self.vf_matrix` without `.copy()` and mutates `self.vf_matrix` (and `pvarray.ts_vf_matrix` saved in `pvfactors/engine.py:205`) in-place when `vf_aoi_methods` is enabled. | `vf_mat is vf_aoi` is `True`; `max\|diff\|=0.143377`; surface 15 row sum drops from **`1.000000` -> `0.854002`**, violating geometric view-factor conservation. | [`sf_01_vf_matrix_mutation.patch`](patches/sf_01_vf_matrix_mutation.patch) — repro exits `1` unpatched / `0` patched (`vf_mat is vf_aoi? False \| max\|diff\|=0.000000`); `test_viewfactors` + `test_irradiance`: `29 passed, 10 warnings in 0.14s`. |

---

## 2. Deduplication Query Log (Read-Only GitHub Searches, `2026-12-20T14:55Z`)

All searches used `gh issue list --repo <owner/repo> --state all --limit 50 --search "<q>"` and `gh pr list --repo <owner/repo> --state all --limit 50 --search "<q>"` (zero write calls):

| Repository | Query | Issues | PRs | Inspection Note |
| --- | --- | ---: | ---: | --- |
| `NatLabRockies/BLAST-Lite` | `"make_inputs_periodic"` | 0 | 0 | Clean |
| `NatLabRockies/BLAST-Lite` | `"rescale_soc"` | 0 | 0 | Clean |
| `NatLabRockies/BLAST-Lite` | `"assemble_one_year"` | 0 | 0 | Clean |
| `NatLabRockies/BLAST-Lite` | `"distribution"` | 0 | 0 | Clean |
| `NatLabRockies/BLAST-Lite` | `"breakpoint"` | 2 | 1 | Issues `#7` (`prior_breakpoint = breakpoint + 1` skipped interval), `#3` / PR `#4` (old slicing bug) — all inspected; none cover overwritten `soc[breakpoint]` continuity shift (`BLAST-01`). |
| `NatLabRockies/BLAST-Lite` | `"Crate"` | 0 | 1 | PR `#11` (`Weight the C-rate stressor by sampling interval length`) — **duplicate, skipped**. |
| `NatLabRockies/BLAST-Lite` | `"trapz"` | 1 | 1 | Issue `#6` (NumPy 2 `np.trapz` removal) & PR `#11` — **duplicate, skipped**. |
| `NatLabRockies/HOPP` | `"SimpleBatteryDispatchHeuristic"` | 0 | 1 | PR `#36` (`CLOSED`, `New batt heuristic`) |
| `NatLabRockies/HOPP` | `"OneCycleBatteryDispatchHeuristic"` | 0 | 1 | PR `#36` (`CLOSED`, `New batt heuristic`) |
| `NatLabRockies/HOPP` | `"update_soc"` | 0 | 0 | Clean |
| `NatLabRockies/HOPP` | `"discharge_current_ub_soc"` | 0 | 0 | Clean |
| `NatLabRockies/HOPP` | `"min_operating_cost_objective"` | 0 | 2 | PR `#471` (`ldes`), PR `#305` (`MERGED`, `Refactor hopp solver`) |
| `NatLabRockies/flasc` | `"min_periods"` | 0 | 0 | Clean |
| `NatLabRockies/flasc` | `"df_downsample"` | 3 | 3 | Issues `#28`, `#52` (`return_index_mapping`), `#15`; PRs `#35` (pandas refactor), `#46`, `#53` — none mention `min_periods` / `*_N` mismatch. |
| `NatLabRockies/flasc` | `"df_resample_by_interpolation"` | 0 | 0 | Clean |
| `NatLabRockies/flasc` | `"df_movingaverage"` | 2 | 2 | Unrelated |
| `NatLabRockies/flasc` | `"circstd"` | 0 | 1 | PR `#23` (unrelated) |
| `NatLabRockies/flasc` | `"time_operations"` | 0 | 1 | PR `#23` (unrelated) |
| `pvlib/solarfactors` | `"vf_matrix"` | 0 | 0 | Clean |
| `pvlib/solarfactors` | `"vf_aoi"` | 0 | 0 | Clean |
| `pvlib/solarfactors` | `"circumsolar"` | 0 | 0 | Clean |
| `pvlib/solarfactors` | `"perez_diffuse_luminance"` | 1 | 0 | Issue `#6` (`maximum recursion depth`, unrelated) |
| `pvlib/solarfactors` | `"perez"` | 1 | 0 | Issue `#6` (same) |

---

## 3. Duplicates Skipped, Clean Checks & Minor Unpackaged Notes

- **`NatLabRockies/BLAST-Lite` duplicates skipped**:
  - `Crate` / `np.trapz` (`degradation_model.py:551`, causing upstream's own `TestCrate::test_one_c` to fail under `numpy==1.26.4`): already covered by open PR **`#11`** and issue `#6`.
  - `prior_breakpoint = breakpoint + 1` skipped interval between breakpoints: open issue **`#7`**.
  - `_update_power_state` collapse after near-idle step: open issue **`#9`**.
  - Kokam 75 Ah active-material loss blow-up: open issue **`#10`**.
  - `update_battery_state_repeating` unscaled `delta_efc` when `is_conserve_energy_throughput=False`: open PR **`#12`**.
  - Minor unpackaged notes: `functions.py:314-320` (`decimate_and_rescale_profile` lacks convergence guard when `[0, 1]` clipping caps EFCs); `functions.py:385-387` (`simulate_battery_life_distribution` uses `np.linspace(0, len(...), output_len)` instead of `len(...) - 1`). `_update_sigmoid_state` (`degradation_model.py:129`) algebra verified exact.
- **`NatLabRockies/HOPP` clean / intentional / minor notes**:
  - `linear_voltage_convex_battery_dispatch.py:187-259` all 4 McCormick envelope bounds verified algebraically exact.
  - `power_storage_dispatch.py:338-347` (`soc_inventory_rule`) verified exact.
  - `power_storage_dispatch.py:104-112` (`min_operating_cost_objective` subtracts `cost_per_charge * battery_charge` with comment `# Try to incentivize battery charging`) and `1 / time_weighting_factor` in `max_gross_profit_objective` (used uniformly across all 8 dispatch modules): treated as intentional heuristic design choices, not packaged.
  - `linear_voltage_nonconvex_battery_dispatch.py:230-234` (`discharge_current_ub_soc` uses `maximum_discharge_current * soc0` instead of `capacity * soc0 / time_duration`): minor conservatism/design note, not packaged.
  - `hybrid_dispatch.py:207` (`time_weighting_factor` getter reads `self.blocks[t + 1]`): minor, not packaged.
- **`NatLabRockies/flasc` clean / minor notes**:
  - `circular_statistics.py` verified clean (`0/360` NaN `wd_std` on constant integer angles `0..359°` in `df_movingaverage`).
  - `model_fitting/turbulence_estimator.py:57, 105` has dead-code issues (`df_pairs.append` removed in pandas 2+, `self.fi` vs `self.fm`), marked `# TODO IS THIS USED ANYWHERE?` — skipped as dead prototype.
- **`pvlib/solarfactors` existing / clean notes**:
  - Open issue `#14` / PR `#41` cover front-side horizon band shading (skipped). Open issues `#42` / `#44` / PR `#45` cover zero-length divide warnings (skipped).
  - `pvfactors/irradiance/utils.py:252-259` (`gaussian_shading`) sign verified exact. `perez_diffuse_luminance` checked with sun behind panel at `solar_zenith=[60, 90, 92, 88]` (recursion populated `luminance_circumsolar` cleanly for `z <= 90`, `0.0` at `z=92`).
- **`NatLabRockies/reV` skipped**: shallow clone at `c1b55a676f9905d5c4c7b596405fc68a339d6236` unpacked to 1.1 GB while the host briefly hit 177 MiB free disk (also requires `NLR-PySAM>=8` and optional `rasterio`/`rioxarray` GIS stack); deleted after recording SHA to restore disk headroom (`7.2 GiB` free).

---

## 4. Upstream `CONTRIBUTING` & AI-Submission Policies

| Repository | Policy Files at Root | Notes |
| --- | --- | --- |
| `NatLabRockies/BLAST-Lite` | None at root | No `CONTRIBUTING*` or AI restriction found; note existing AI-authored PRs (`#11`, `#12`) are open and clearly labeled. |
| `NatLabRockies/HOPP` | None at root | No `CONTRIBUTING*` or AI restriction found at root. |
| `NatLabRockies/flasc` | None at root | Open PR **`#273`** (`add agents file`, opened 1 day ago) proposes adding `AGENTS.md` emphasizing established style, concise human-readable code/tests, and leaving major git actions to the user. |
| `pvlib/solarfactors` | None at root | No `CONTRIBUTING*` or AI restriction found at root. |

---

## 5. Reproduction Environments & Commands

All 4 remaining clones under `/tmp/rgw_oss_3/natlab-hybrids/` are kept clean (`dirty=0`). Dedicated Python `3.12.16` virtualenvs:
- `venv-blast`: editable `blast-lite==1.1.3` (`numpy==1.26.4` per `pyproject.toml`, `h5pyd==0.18.0`, `setuptools==84.2.1`, `pytest==9.2.0`)
- `venv-hopp`: editable `hopp==3.4.2` (`--no-deps` + `pyomo==6.11.0`, `pint==0.26.2`, `numpy==2.5.5`, `pandas==3.1.2`, `scipy==1.18.1`, `pytest==9.2.0`; `NREL-PySAM` wheel skipped to preserve host disk — tests use minimal `PySAM` stubs only when `PySAM` is absent)
- `venv-flasc`: editable `flasc==2.5` (`floris==4.7`, `pandas==2.3.3`, `numpy==2.5.5`, `polars==2.2.0`, `res-wind-up==0.7.3`, `bokeh==3.10.2`, `pytest==9.2.0`)
- `venv-solarfactors`: editable `solarfactors==1.6.1` (`pvlib==0.16.2`, `shapely==2.2.0`, `numpy==2.5.5`, `pandas==3.1.2`, `pytest==9.2.0`)

Every reproducer in `repros/` **exits `1` on unpatched `HEAD`** and **exits `0` after applying its patch**; all patches for each repo are disjoint and pass `git apply --check` together:

```bash
ROOT="$PWD/projects/grid-computation/oss-audits-3/natlab-hybrids"
B="/tmp/rgw_oss_3/natlab-hybrids"

# 1. BLAST-Lite
git -C "$B/BLAST-Lite" apply "$ROOT/patches/blast_01_soc_breakpoint_shift.patch" "$ROOT/patches/blast_02_make_inputs_periodic.patch" "$ROOT/patches/blast_03_assemble_one_year_360d.patch"
"$B/venv-blast/bin/pytest" "$B/BLAST-Lite/tests" -q --tb=short
git -C "$B/BLAST-Lite" checkout -- . && rm -f "$B/BLAST-Lite/tests/test_utils_periodic.py" "$B/BLAST-Lite/tests/test_assemble_one_year.py"

# 2. HOPP (heuristic unit tests with --noconftest)
git -C "$B/HOPP" apply "$ROOT/patches/hopp_01_heuristic_soc_infeasible.patch" "$ROOT/patches/hopp_02_one_cycle_dt_scaling.patch"
"$B/venv-hopp/bin/pytest" --noconftest "$B/HOPP/tests/hopp/test_simple_battery_heuristic.py" "$B/HOPP/tests/hopp/test_one_cycle_heuristic_dt.py" -q
git -C "$B/HOPP" checkout -- . && rm -f "$B/HOPP/tests/hopp/test_simple_battery_heuristic.py" "$B/HOPP/tests/hopp/test_one_cycle_heuristic_dt.py"

# 3. flasc
git -C "$B/flasc" apply "$ROOT/patches/flasc_01_downsample_min_periods.patch" "$ROOT/patches/flasc_02_resample_empty_circular_cols.patch"
"$B/venv-flasc/bin/pytest" "$B/flasc/tests/df_time_operations_test.py" "$B/flasc/tests/test_resample_empty_circular_cols.py" "$B/flasc/tests/circular_statistics_test.py" "$B/flasc/tests/dataframe_manipulations_test.py" -q
git -C "$B/flasc" checkout -- . && rm -f "$B/flasc/tests/test_resample_empty_circular_cols.py"

# 4. solarfactors
git -C "$B/solarfactors" apply "$ROOT/patches/sf_01_vf_matrix_mutation.patch"
"$B/venv-solarfactors/bin/pytest" "$B/solarfactors/pvfactors/tests/test_viewfactors" "$B/solarfactors/pvfactors/tests/test_irradiance" -q
git -C "$B/solarfactors" checkout -- .
```

## 6. Local PR Drafts (Gitignored, Pending Owner Authorization)

Under `workspace/agy/oss_3/natlab-hybrids/pr_drafts/`:
- `blast_01_soc_breakpoint_shift.md`
- `blast_02_make_inputs_periodic.md`
- `blast_03_assemble_one_year_360d.md`
- `hopp_01_heuristic_soc_infeasible.md`
- `hopp_02_one_cycle_dt_scaling.md`
- `flasc_01_downsample_min_periods.md`
- `flasc_02_resample_empty_circular_cols.md`
- `sf_01_vf_matrix_mutation.md`
