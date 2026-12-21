# Open-Source Climate & Grid Software Audits — Batch 2

Targeted code audits, self-contained reproductions, and minimal local fix patches for correctness bugs across five previously unexamined open-source energy optimization, thermal-system, solar-degradation, and wind-farm Python libraries.

> **21 December 2026 update.** Read the [release check](REVIEW.md) before using these results. All 15 reproduce on the current PyPI releases, LINOPY-03 only under linopy's opt-in v1 semantics. On copies of the releases all 15 fixes make their checks pass; LINOPY-01 and -02 had to be hand-ported. Nine cases can silently change results; six are crashes or have narrow reach, including FLORIS-01. The severity labels below predate that check.

> **Epistemic status & upstream policy**: These are **AI-authored local code audits** verified against pinned upstream commits and standalone reproducers in local virtualenvs. They are **not** independent maintainer reproductions, merged upstream fixes, or realized emissions reductions. No GitHub issues, comments, forks, or pull requests have been opened on any external repository. All `.patch` files and PR drafts (15 local drafts in gitignored `workspace/agy/energy-oss/pr_drafts/`) are strictly local proposals pending explicit owner authorization.

---

## 1. Live Status of Existing Open Upstream PRs

Checked read-only via `gh pr view` on `2026-12-20T00:35Z` (`09:35 KST`; no comments posted):

| Repository & PR | Status | Maintainer Response / Action Needed |
| --- | --- | --- |
| [`chengts95/rustpower#18`](https://github.com/chengts95/rustpower/pull/18) — *Fix prepare_qlim rejection when plant condensation empties host active set* | **MERGED** (`mergedAt: 2026-12-19T17:08:48Z` / `2026-12-20 02:08 KST`, merge commit `662024ff`) | Maintainer had commented (`2026-12-16T03:19:56Z`) calling it a corner case outside intended Kron-reduction use as PV/PQ node types are being removed in an unreleased solver, then merged the PR on `2026-12-19T17:08:48Z`. Complete; no further action needed. |
| [`dclee131/PowerFlowCVXRS#4`](https://github.com/dclee131/PowerFlowCVXRS/pull/4) — *Use lower Cholesky factor (.L) in zeta and xi ellipsoid support terms* | **OPEN** (`MERGEABLE`, no review decision, `updatedAt: 2026-12-15T07:04:15Z`) | Zero maintainer comments or review requests to date. No action needed. |

---

## 2. Audit Summary (15 Verified, Unreported Bugs Across 5 Newly Audited Libraries)

Five active, permissively licensed open-source repositories were cloned cleanly under `/tmp/rgw_oss_2/` at pinned upstream `HEAD` (verified still matching live default-branch `HEAD` on `2026-12-20T00:36Z`; none overlap the 7 libraries audited in [`oss-audits/`](../oss-audits/README.md) or `opendsm`):

1. **`PyPSA/linopy`** (MIT, `master` @ `1736a3581ef6a1707907f4c124118b0b2a321fd4`) — **3 verified, unreported bugs**.
2. **`oemof/tespy`** (MIT, `dev` @ `5411c38c43880a6ab826a0c60e50477b64d1d28a`, `v0.12.3.dev0`) — **1 verified, unreported bug**.
3. **`calliope-project/calliope`** (Apache-2.0, `main` @ `d871ceeeed7a724ee26b9b1fd45cac3a7e91c3e2`, `0.7.0`) — **4 verified, unreported bugs**.
4. **`NatLabRockies/rdtools`** (MIT, `master` @ `b5eb6e2d76f18b07fbb61bc3901c2a3b06612073`, `3.2.1`) — **3 verified, unreported bugs**.
5. **`NatLabRockies/floris`** (BSD-3-Clause, `main` @ `8bcbbb1fbb11d0ae82c2ab4dd36fe0324e90b5b0`, `v4.7`) — **4 verified, unreported bugs** (3 medium/high, 1 low-severity exported helper).

| ID | Repo & Pinned SHA | Location | Severity | Root Cause | Quantified Modeled Distortion | Patch & Upstream Tests |
| --- | --- | --- | --- | --- | --- | --- |
| **LINOPY-01** | `PyPSA/linopy` `1736a358` | `linopy/dualization.py:544-563`, `:71`, `:381-399`, `:459-460` | High | `dualize()` keeps non-unit `var.scaling`, `con.scaling`, and `objective.scaling` on `m1 = m.copy()`, lifts bounds with `scaling=1.0`, reads scaled `M.A`/`M.c`, and builds dual objective from unscaled `con.rhs`. | Both dense and CSR sparse: Case 1 `primal_obj=10` vs `dual_obj=0.0001` (**100,000×** off; `dual_var=2e-05` vs `2`). Case 2 active-set flip: `dual_c=0`, `dual_lb=0.07`, `dual_obj=0.14` vs `21` (**150×** off). Case 3 (max): `0.8` vs `40` (**50×** off). | [`linopy_01_dualize_scaling.patch`](patches/linopy_01_dualize_scaling.patch) (incl. test) — `78 passed, 3 warnings in 2.53s` (`test_dualization.py`, `test_scaling.py`) |
| **LINOPY-02** | `PyPSA/linopy` `1736a358` | `linopy/expressions.py:927-952`, `:2192`, `:2742` | High | `LinearExpressionRolling.sum()` ignores explicit `min_periods` in both dense and CSR sparse modes (`DatasetRolling.construct()` does not apply `min_periods` masking). | `x.rolling(t=3, min_periods=3).sum() >= 25` with `0 <= x <= 10`: unpatched keeps partial windows (`consts=[15.0, 30.0, 45.0, 45.0]`, `has_terms=[True]*4`), turning a feasible LP (`obj=30.0`) **`infeasible`**. | [`linopy_02_rolling_min_periods.patch`](patches/linopy_02_rolling_min_periods.patch) (incl. test) — `1588 passed, 78 warnings in 19.95s` (`test_linear_expression.py`, `test_csr.py`) |
| **LINOPY-03** | `PyPSA/linopy` `1736a358` | `linopy/dualization.py:458-460` | Medium | `_add_dual_objective()` sums scalar constraint terms retaining non-dimension auxiliary coords, raising `ValueError` in `enforce_aux_conflict()`. | Dense and CSR sparse: summing `x.sel(i="a") >= 2` and `x.sel(i="b") >= 3` inside `dualize()` crashes (`Auxiliary coordinate 'i' has conflicting values across operands: left='a', right='b'`); patched yields `primal_obj=dual_obj=23.0`. | [`linopy_03_dualize_aux_coords.patch`](patches/linopy_03_dualize_aux_coords.patch) (incl. test) — `40 passed, 3 warnings in 0.93s` (`test_dualization.py`) |
| **TESPY-01** | `oemof/tespy` `5411c38c` | `src/tespy/components/combustion/engine.py:588-596` | High | `CombustionEngine.energy_balance_deriv()` gates both cooling mass-flow Jacobian terms on `if i0.m.is_var:`, unconditionally accesses `i1.m.J_col`, and omits `_factor`. | Case A (`i0.m` free, `i1.m` fixed): raises `ValueError` (`data_containers.py:1846`), caught by solver fallbacks and surfaced as `AssertionError: Calculation did not converge!`. Case B (`i0.m` fixed, `i1.m` free): writes **`0.0`** vs `-83933.517858`. Case C (`i1.m = Ref(i0.m, 2.0, 0.0)`): writes `-85767.310942` vs **`-87735.559791`**. | [`tespy_01_combustion_engine_deriv.patch`](patches/tespy_01_combustion_engine_deriv.patch) (incl. test) — `46 passed, 8 failed in 4.37s` (all 8 = missing optional `pyromat`; 3/3 new tests pass) |
| **CALLIOPE-01** | `calliope-project/calliope` `d871ceee` | `src/calliope/math/milp.yaml:307` | High | `unit_capacity_min_systemwide_milp` has `where: "purchased_units AND purchased_units_max_systemwide"` instead of `purchased_units_min_systemwide`. | Setting `purchased_units_min_systemwide=3` without `max_systemwide` silently builds **`0` constraint rows** and buys `units=1.0` (violating min=3); patched builds `1` row and buys `units=3.0`. | [`calliope_01_unit_cap_min_systemwide.patch`](patches/calliope_01_unit_cap_min_systemwide.patch) (incl. test) — new test fails unpatched / passes patched; targeted suite `70 passed, 90 warnings in 60.73s` (`math_test.py`: identical 23 pre-existing failures in Phase 1) |
| **CALLIOPE-02** | `calliope-project/calliope` `d871ceee` | `src/calliope/math/storage_inter_cluster.yaml:28-37`, `:102-103` | High | When `cyclic_storage=False`, `balance_storage_inter` sets `storage_inter_cluster[0] = storage_initial` (dimensionless) instead of `storage_initial * storage_cap`, while intra-cluster `storage[0]` still adds `storage_initial * storage_cap` onto every day reusing cluster 0. | `cap=100`, `init=0.5`, 5 days `[c0, c1, c1, c0, c0]`, demand `[0, 50]` (model energy units): `sic=[0.5, 50.5, 25.25, 0., 50.]` (`+0.5` surplus on day 0→1 and **`+50.0` phantom jump** on day 3→4 reusing cluster 0), `weighted_gen=49.5000` vs true **`50.0000`**. | [`calliope_02_storage_inter_cluster_init.patch`](patches/calliope_02_storage_inter_cluster_init.patch) (incl. test) — new test fails unpatched / passes patched; targeted suite `70 passed` (see §6) |
| **CALLIOPE-03** | `calliope-project/calliope` `d871ceee` | `src/calliope/math/milp.yaml:445` | High | `cost_investment_purchase` uses `where: cost_purchase AND purchased_units`, omitting `cost_purchase_per_distance` (unlike `base.yaml:1210`). | Distance-only transmission capex (`distance=100`, `cost_purchase_per_distance=50`, `cost_purchase` omitted): **`inv_purchase=0.0000`** (`total_cost=20.000000`) vs **`5000.0000`** (`20.045662`) when `cost_purchase=0.0` is explicit. | [`calliope_03_cost_purchase_per_distance.patch`](patches/calliope_03_cost_purchase_per_distance.patch) (incl. test) — new test fails unpatched / passes patched; targeted suite `70 passed` (see §6) |
| **CALLIOPE-04** | `calliope-project/calliope` `d871ceee` | `src/calliope/backend/highs_backend_model.py:387` | Medium | `HighsBackendModel.verbose_strings()` calls `da.coords[i].str.replace(" ", "_")` on integer coordinates (e.g. `clusters` in `storage_inter_cluster`). Standard solves without `verbose_strings()` are unaffected. | Raises `ValueError: invalid literal for int() with base 10: '_'`; patched with `.astype(str).str.replace(...)` completes cleanly (`err=None`). | [`calliope_04_highs_verbose_strings_int_coord.patch`](patches/calliope_04_highs_verbose_strings_int_coord.patch) (incl. test) — new test fails unpatched / passes patched; `highs_backend_model_test.py` passes (`67/67`) |
| **RDTOOLS-01** | `NatLabRockies/rdtools` `b5eb6e2d` | `rdtools/filtering.py:1035` | Medium | `_tukey_fence(series, k=1.5)` hardcodes `lower_fence = p25 - 1.5 * iqr` instead of `k * iqr`. | `_tukey_fence(k=3.0)` returns `(-3.0, 8.0)` vs `(-6.0, 8.0)`; `directional_tukey_filter(k=4.0)` drops `-0.06` (`False`) while keeping `+0.06` (`True`), biasing retained PV data upward. | [`rdtools_01_tukey_lower_fence.patch`](patches/rdtools_01_tukey_lower_fence.patch) (incl. test) — `217 passed, 531 warnings in 2.93s` (`filtering_test.py`, `availability_test.py`) |
| **RDTOOLS-02** | `NatLabRockies/rdtools` `b5eb6e2d` | `rdtools/availability.py:442` | High | `_calc_loss_system()` evaluates `all_times[all_times.get_loc(start) - 1]`; when dataset begins inside an outage (`loc=0`), wraps to `all_times[-1]`. | Reads final meter reading (`23,055.47` Wh) as `energy_start`, classifying the outage as `'unknown'` with `loss=nan` (dropping **`2,488.52` Wh** outage loss); patched yields `energy_start=0.00, type='real', loss=2488.52` (see §6 assumption note). | [`rdtools_02_availability_start_wrap.patch`](patches/rdtools_02_availability_start_wrap.patch) (incl. test) — new test fails unpatched / passes patched; `217 passed, 531 warnings in 2.93s` |
| **RDTOOLS-03** | `NatLabRockies/rdtools` `b5eb6e2d` | `rdtools/availability.py:553-555` | High | `_combine_losses()` computes `actual_production = resampled_cumulative.last() - resampled_cumulative.first()`, dropping the first interval of every subsequent rollup period (impact depends on first-interval output; midnight-starting sub-daily PV data has ~0 Wh at `00:00`, whereas daily data loses a full day). | Daily data rolled up monthly loses 1 full day (**`3.57%` Feb, `3.23%` Mar**): `[72000.0, 64800.0, 72000.0]` vs `[72000.0, 67200.0, 74400.0]` (Feb/Mar each drop `2,400` Wh; Jan period 0 has no prior reading and falls back to `.first()`, losing `2,400` vs `74,400`). | [`rdtools_03_availability_rollup_first.patch`](patches/rdtools_03_availability_rollup_first.patch) (incl. test) — new test fails unpatched / passes patched; `217 passed, 531 warnings in 2.93s` |
| **FLORIS-01** | `NatLabRockies/floris` `8bcbbb1f` | `floris/core/wake_velocity/turbopark.py:107` | High | `np.min(..., 3, keepdims=True)` reduces over axis 3 instead of clamping element-wise with `np.minimum(..., 3.0)` (cf. `turboparkgauss.py:116`; triggers for `Ct > 0.96` or multi-point axis 3). Note: affects legacy `TurbOParkVelocityDeficit`, not `TurbOParkGauss`. | At `Ct=0.99`, `raw=5.5` (unclamped), jumping `epsilon` **`0.433013 → 0.586302` (+35.40%)** and reducing downstream wake deficit `delta` at `x=5D, TI=0.06` from **`0.228537 → 0.136868` (-40.11%)**. | [`floris_01_turbopark_clamp.patch`](patches/floris_01_turbopark_clamp.patch) (incl. test) — new test fails unpatched / passes patched; `29 passed in 0.44s` |
| **FLORIS-02** | `NatLabRockies/floris` `8bcbbb1f` | `floris/core/turbine/operation_models.py:353-360` | High | `SimpleDeratingTurbine.thrust_coefficient()` omits `average_method`/`cubature_weights` calling `SimpleTurbine.power(...)` and divides `power_setpoints / base_powers` unguarded. | Below cut-in (`setpoint=0`): emits `RuntimeWarning` and returns **`Ct=nan`** (patched `0.0` via `where=base_powers > 0`). Under `simple-mean` shear (`[4,6,8] m/s`, `500 kW`): **`Ct=0.409948`** vs **`0.466667` (-12.15%)**. | [`floris_02_simple_derating_ct.patch`](patches/floris_02_simple_derating_ct.patch) (incl. test) — new test fails unpatched / passes patched; `29 passed in 0.44s` |
| **FLORIS-03** | `NatLabRockies/floris` `8bcbbb1f` | `floris/core/turbine/operation_models.py:545, 555` | Medium | `AWCTurbine.power()` executes `raise UserWarning(...)` instead of `warnings.warn(..., UserWarning)`. | Crashes on unsupported modes (despite `"Returning baseline power."`) and near/above-rated wind speeds (`12 m/s`); patched emits 2 `UserWarning`s and returns `p_other=2000000.0`, `p_rated=1960000.0`. | [`floris_03_awc_raise_warning.patch`](patches/floris_03_awc_raise_warning.patch) (incl. test) — new test fails unpatched / passes patched; `29 passed in 0.44s` |
| **FLORIS-04** | `NatLabRockies/floris` `8bcbbb1f` | `floris/core/rotor_velocity.py:219-227` | Low | `rotor_effective_velocity()` passes 7 positional args (leading `turbine_type_map`) to `rotor_velocity_tilt_cosine_correction()`, which accepts 6. | Guaranteed `TypeError` on every external call (exported at `floris/core/__init__.py:34`, 0 internal callers in `v4.7`); patched returns `[[6.41506866]]` matching `np.cbrt(np.mean(vel**3))`. | [`floris_04_rotor_effective_velocity.patch`](patches/floris_04_rotor_effective_velocity.patch) (incl. test) — new test fails unpatched / passes patched; `29 passed in 0.44s` |

---

## 3. Deduplication Queries (Read-Only GitHub Searches, `2026-12-20T00:35Z` / `09:35 KST`)

All searches used `gh issue list --repo <owner/repo> --state all --limit 50 --search "<q>"` and `gh pr list --repo <owner/repo> --state all --limit 50 --search "<q>"` (broadened beyond initial exact-identifier queries; all 5 pinned SHAs verified unchanged against live upstream `HEAD`):

- **`PyPSA/linopy`**:
  - **LINOPY-01**: `"dualize"` (2 issues `#1247, #109`, 5 PRs `#1246, #1183, #1121, #626, #759`), `"dualization"` (1 issue `#109`, 5 PRs `#1121, #1012, #1042, #843, #626`), `"scaling"` (15 issues, 35 PRs — `#1077` / PR `#1083` closed/merged fix solve-log scaled objective display, none touch `dualization.py`).
  - **LINOPY-02**: `"min_periods"` (0/0), `"rolling sum"` (16 issues, 11 PRs — none address `min_periods`).
  - **LINOPY-03**: `"auxiliary coordinate"` (11 issues, 22 PRs), `"conflicting values"` (5 issues, 4 PRs). Related-but-distinct: `#791` (closed as intended for *user* `x[i] + x[j]`) and PR `#858` (docs for `isel drop=True`); `LINOPY-03` crashes *internally* inside `m.dualize()` on a valid primal using `.drop_vars("i")` in its objective.
- **`oemof/tespy`**:
  - **TESPY-01**: `"CombustionEngine"` (2 issues `#1158, #698`, 2 PRs `#1105, #699`), `"energy_balance_deriv"` (0/0), `"combustion engine cooling"` (0/0), `"engine ref"` (0/0), `"J_col"` (0/0), `"combustion engine"` (3 issues, 5 PRs). Issue `#1158` (closed `2026-12-17`) body inspected directly: 6 unrelated combustion items (none involve cooling mass-flow Jacobian `i1.m.J_col` or `_factor`).
- **`calliope-project/calliope`**:
  - **CALLIOPE-01**: `"unit_capacity_min_systemwide"` (0/0), `"purchased_units_min_systemwide"` (0 issues, 1 unrelated PR `#754`), `"systemwide"` (10 issues, 10 PRs — none match).
  - **CALLIOPE-02**: `"balance_storage_inter"` (0/0), `"storage_inter_cluster"` (5 issues, 4 PRs — none match), `"storage_initial"` (7 issues, 5 PRs — `#650` default/cyclic docs and `#732` `operate` mode inspected, unrelated).
  - **CALLIOPE-03**: `"cost_purchase"` (3 issues `#781, #352, #766`, 1 PR `#754` — `#766` inspected, unrelated v0.6 transmission purchase cost schema), `"per_distance"` (1 closed issue `#33`, 0 PRs).
  - **CALLIOPE-04**: `"verbose_strings"` (0 issues, 3 PRs `#660, #856, #435`), `"coords_in_name"` (0/0).
- **`NatLabRockies/rdtools`**:
  - **RDTOOLS-01**: `"tukey"` (0/0), `"directional_tukey"` (0/0).
  - **RDTOOLS-02**: `"start_minus_one"` (0/0), `"availability"` (6 issues, 20 PRs — none match), `"outage"` (4 issues, 5 PRs — none match), `"cumulative"` (2 issues `#203, #341`, 1 PR `#131` — none match).
  - **RDTOOLS-03**: `"actual_production"` (0/0), `"rollup"` (0 issues, 1 PR `#428`).
- **`NatLabRockies/floris`**:
  - **FLORIS-01**: `"turbopark"` (7 issues, 28 PRs — none touch `np.min` axis clamp), `"epsilon"` (2 closed issues `#1069, #264`, 0 PRs).
  - **FLORIS-02**: `"SimpleDerating"` (0/0), `"derating"` (3 issues, 10 PRs — none match).
  - **FLORIS-03**: `"AWC"` (7 issues, 8 PRs), `"AWCTurbine"` (1 issue `#1091`, 3 PRs), `"UserWarning"` (0 issues, 4 unrelated PRs). PR `#1081` (merged `2025-03-14`, closing `#1080`) inspected: fixed mixed `awc_modes` inputs, not `raise UserWarning(...)`.
  - **FLORIS-04**: `"rotor_effective_velocity"` (0 issues, 1 PR `#649` — unrelated), `"rotor_velocity"` (0/0), `"tilt_cosine"` (0/0).

---

## 4. Negative Findings, False Leads & Already-Reported Duplicates

Recorded so later sessions do not repeat rejected investigations:

| Repository | Location / Topic | Disposition | Reason / Upstream Ref |
| --- | --- | --- | --- |
| `PyPSA/linopy` | `SOS2` masked slots | Clean / no bug | Checked during audit; masked slots handled correctly. |
| `PyPSA/linopy` | `dual5` unbounded free variable skip | Documented behavior | Explicitly documented at `dualization.py:378-379`. |
| `PyPSA/linopy` | `rolling(min_periods=None)` partial startup windows | Intentional (tests) | Asserted by `test_linear_expression_rolling_with_const` (`test/test_linear_expression.py:2217-2229`) despite docstring wording (`linopy/expressions.py:2174-2177`). `LINOPY-02` therefore masks only when `min_periods is not None`. |
| `PyPSA/linopy` | `ModelSnapshot` / `ModelDiff` omitting `scaling` | Minor / not packaged | Observed secondary gap; not a solver correctness bug on its own. |
| `oemof/tespy` | `SteamTurbine` supercritical `p > p_crit` crash | **Duplicate** | Already reported in `oemof/tespy#1152`. |
| `oemof/tespy` | `HAConnection` condensate sensible enthalpy below dew point | **Overlaps existing** | Tied to open feature/issue threads `#1077` (humidity separation) and `#1080`. |
| `oemof/tespy` | `HAConnection` dry-air basis (`Hda`/`Sda`/`Vda`) | Intentional | Consistent with TESPy docs and unit tests. |
| `oemof/tespy` | `pipe.py:543` Wallentén (1991) formula | Verified exact | Algebraically matches reference equation. |
| `calliope-project/calliope` | `base.yaml:1366` `total_generation` (`flow_out + flow_export * timestep_weights`) | **Duplicate** | Already reported in `calliope-project/calliope#914` (Oct 31, 2026). |
| `calliope-project/calliope` | `base.yaml:815` `set_storage_initial` skipping `storage_initial==0` | Intentional | Intended cyclic wrap behavior. |
| `calliope-project/calliope` | `base.yaml:1216` `* 0.5` transmission cost | Correct | Compensates for two link endpoints per transmission line. |
| `calliope-project/calliope` | `base.yaml:1431` `total_curtailment` omits `timestep_weights` | Minor / not packaged | 0 issues/PRs on `"total_curtailment"`; left out of scope pending deeper check. |
| `NatLabRockies/rdtools` | `clearsky_temperature.py:152-157` afternoon peak | Correct | ~4 PM local solar time peak is physically correct. |
| `NatLabRockies/rdtools` | `normalization.py:325` `index - index.shift(-1)` | Correct | Evaluates `+dt` as expected. |
| `NatLabRockies/rdtools` | `filtering.py:956` `two_way_window_filter` | Clean / no bug | Retains `59/60` expected test points. |
| `NatLabRockies/rdtools` | `clearsky_temperature.py:80-81` boundary rounding (`lon_index == lons` / `lat_index == lats`) | Minor / not packaged | Boundary edge case only; not packaged. |
| `NatLabRockies/floris` | `PeakShavingTurbine.power` `Ct*(1-a)` fraction | Correct | Equals `Cp` identically by actuator-disc momentum theory. |
| `NatLabRockies/floris` | `gauss.py:213-225` `rC` veer rotation | Correct | Algebraically exact. |
| `NatLabRockies/floris` | `gauss.py:132` `yaw_i *= -1` | Safe in caller | `sequential_solver` passes a copy (`effective_yaw_i`). |
| `NatLabRockies/floris` | `turbopark.py:102` `Cts` mutation | Safe in caller | `turbopark_solver` recomputes `Cts` each loop iteration. |
| `NatLabRockies/floris` | `yaw_optimizer_sr.py:160-165` (`YawOptimizationSR._calc_powers_with_memory`) | Secondary / not packaged | References `Ny` when `eval_multiple_passes=False` (`UnboundLocalError`) and tiles full `het_sm_orig` instead of `fmodel_subset`; left out of scope. |

---

## 5. Reproduction Commands & Environment Notes

### Environment Setup (`/tmp/rgw_oss_2/`)

All 5 clones are kept clean (`dirty=0`) under `/tmp/rgw_oss_2/` with dedicated Python 3.12 virtualenvs (note: pin `highspy!=1.14.0,!=1.16.0,!=1.16.1`; both `venv-linopy` and `venv-calliope` use `highspy==1.15.1`):

```bash
# 1. PyPSA/linopy @ 1736a3581ef6a1707907f4c124118b0b2a321fd4 (venv-linopy, highspy==1.15.1)
# 2. oemof/tespy @ 5411c38c43880a6ab826a0c60e50477b64d1d28a (venv-tespy, coolprop==8.1.0)
# 3. calliope-project/calliope @ d871ceeeed7a724ee26b9b1fd45cac3a7e91c3e2 (venv-calliope, highspy==1.15.1, pyomo==6.11.0)
# 4. NatLabRockies/rdtools @ b5eb6e2d76f18b07fbb61bc3901c2a3b06612073 (venv-rdtools)
# 5. NatLabRockies/floris @ 8bcbbb1fbb11d0ae82c2ab4dd36fe0324e90b5b0 (venv-floris)
```

### Reproducing Unpatched Bugs & Verifying Patches

Every repro script exits `0` on unpatched `HEAD` (`RESULT: BUG CONFIRMED`) and exits `0` with `--verify-fix` after applying its patch (`RESULT: FIX VERIFIED`). Run with `python -B`.

```bash
ROOT="$PWD/projects/grid-computation/oss-audits-2"

# 1. PyPSA/linopy (NOTE: linopy_01 and linopy_03 both append at line 644 of test/test_dualization.py;
#    apply each individually!)
for pair in \
  "linopy_01_dualize_scaling.patch:repro_linopy_01_dualize_scaling.py" \
  "linopy_02_rolling_min_periods.patch:repro_linopy_02_rolling_min_periods.py" \
  "linopy_03_dualize_aux_coords.patch:repro_linopy_03_dualize_aux_coords.py"; do
  patch="${pair%%:*}"; repro="${pair##*:}"
  /tmp/rgw_oss_2/venv-linopy/bin/python -B "$ROOT/$repro"
  git -C /tmp/rgw_oss_2/linopy apply "$ROOT/patches/$patch"
  /tmp/rgw_oss_2/venv-linopy/bin/python -B "$ROOT/$repro" --verify-fix
  git -C /tmp/rgw_oss_2/linopy checkout -- .
done
# Pytest checks (apply patch first):
#   linopy_01: pytest -q test/test_dualization.py test/test_scaling.py          -> 78 passed, 3 warnings
#   linopy_02: pytest -q test/test_linear_expression.py test/test_csr.py        -> 1588 passed, 78 warnings
#   linopy_03: pytest -q test/test_dualization.py                               -> 40 passed, 3 warnings

# 2. oemof/tespy
/tmp/rgw_oss_2/venv-tespy/bin/python -B "$ROOT/repro_tespy_01_combustion_engine_deriv.py"
git -C /tmp/rgw_oss_2/tespy apply "$ROOT/patches/tespy_01_combustion_engine_deriv.patch"
/tmp/rgw_oss_2/venv-tespy/bin/python -B "$ROOT/repro_tespy_01_combustion_engine_deriv.py" --verify-fix
(cd /tmp/rgw_oss_2/tespy && /tmp/rgw_oss_2/venv-tespy/bin/pytest -q \
  tests/test_components/test_combustion.py \
  tests/test_components/test_combustion_balances.py \
  tests/test_components/test_combustion_entropy.py)  # 46 passed, 8 failed (all missing optional pyromat)
git -C /tmp/rgw_oss_2/tespy checkout -- .

# 3. calliope-project/calliope (all 4 patches apply cleanly together)
for r in repro_calliope_01_unit_cap_min_systemwide.py \
         repro_calliope_02_storage_inter_cluster_init.py \
         repro_calliope_03_cost_purchase_per_distance.py \
         repro_calliope_04_highs_verbose_strings.py; do
  /tmp/rgw_oss_2/venv-calliope/bin/python -B "$ROOT/$r"
done
git -C /tmp/rgw_oss_2/calliope apply \
  "$ROOT/patches/calliope_01_unit_cap_min_systemwide.patch" \
  "$ROOT/patches/calliope_02_storage_inter_cluster_init.patch" \
  "$ROOT/patches/calliope_03_cost_purchase_per_distance.patch" \
  "$ROOT/patches/calliope_04_highs_verbose_strings_int_coord.patch"
for r in repro_calliope_01_unit_cap_min_systemwide.py \
         repro_calliope_02_storage_inter_cluster_init.py \
         repro_calliope_03_cost_purchase_per_distance.py \
         repro_calliope_04_highs_verbose_strings.py; do
  /tmp/rgw_oss_2/venv-calliope/bin/python -B "$ROOT/$r" --verify-fix
done
(cd /tmp/rgw_oss_2/calliope && /tmp/rgw_oss_2/venv-calliope/bin/pytest -o addopts="" -q \
  tests/math/unit_cap_min_systemwide_test.py \
  tests/math/storage_inter_cluster_init_test.py \
  tests/math/cost_purchase_per_distance_test.py \
  tests/backend/highs_backend_model_test.py)  # 70 passed, 90 warnings in 60.73s
# Full math_test.py (code hunks unchanged from Phase 1): 188 passed, 23 pre-existing failures
git -C /tmp/rgw_oss_2/calliope checkout -- .
rm -f /tmp/rgw_oss_2/calliope/tests/math/unit_cap_min_systemwide_test.py \
      /tmp/rgw_oss_2/calliope/tests/math/storage_inter_cluster_init_test.py \
      /tmp/rgw_oss_2/calliope/tests/math/cost_purchase_per_distance_test.py

# 4. NatLabRockies/rdtools (macOS: xgboost needs scikit-learn's bundled libomp.dylib)
RD_DYLD="/tmp/rgw_oss_2/venv-rdtools/lib/python3.12/site-packages/sklearn/.dylibs"
for r in repro_rdtools_01_tukey_lower_fence.py \
         repro_rdtools_02_availability_start_wrap.py \
         repro_rdtools_03_availability_rollup_first.py; do
  DYLD_LIBRARY_PATH="$RD_DYLD" /tmp/rgw_oss_2/venv-rdtools/bin/python -B "$ROOT/$r"
done
git -C /tmp/rgw_oss_2/rdtools apply \
  "$ROOT/patches/rdtools_01_tukey_lower_fence.patch" \
  "$ROOT/patches/rdtools_02_availability_start_wrap.patch" \
  "$ROOT/patches/rdtools_03_availability_rollup_first.patch"
for r in repro_rdtools_01_tukey_lower_fence.py \
         repro_rdtools_02_availability_start_wrap.py \
         repro_rdtools_03_availability_rollup_first.py; do
  DYLD_LIBRARY_PATH="$RD_DYLD" /tmp/rgw_oss_2/venv-rdtools/bin/python -B "$ROOT/$r" --verify-fix
done
(cd /tmp/rgw_oss_2/rdtools && DYLD_LIBRARY_PATH="$RD_DYLD" /tmp/rgw_oss_2/venv-rdtools/bin/pytest -q \
  rdtools/test/filtering_test.py rdtools/test/availability_test.py)  # 217 passed, 531 warnings in 2.93s
git -C /tmp/rgw_oss_2/rdtools checkout -- .

# 5. NatLabRockies/floris (NOTE: cd /private/tmp/rgw_oss_2/floris so macOS /tmp -> /private/tmp
#    symlink does not trip farm.py:174's internal vs external turbine library path equality check!)
for r in repro_floris_01_turbopark_clamp.py \
         repro_floris_02_simple_derating_ct.py \
         repro_floris_03_awc_raise_warning.py \
         repro_floris_04_rotor_effective_velocity.py; do
  /tmp/rgw_oss_2/venv-floris/bin/python -B "$ROOT/$r"
done
git -C /tmp/rgw_oss_2/floris apply \
  "$ROOT/patches/floris_01_turbopark_clamp.patch" \
  "$ROOT/patches/floris_02_simple_derating_ct.patch" \
  "$ROOT/patches/floris_03_awc_raise_warning.patch" \
  "$ROOT/patches/floris_04_rotor_effective_velocity.patch"
for r in repro_floris_01_turbopark_clamp.py \
         repro_floris_02_simple_derating_ct.py \
         repro_floris_03_awc_raise_warning.py \
         repro_floris_04_rotor_effective_velocity.py; do
  /tmp/rgw_oss_2/venv-floris/bin/python -B "$ROOT/$r" --verify-fix
done
(cd /private/tmp/rgw_oss_2/floris && /tmp/rgw_oss_2/venv-floris/bin/pytest -q \
  tests/turbine_operation_models_unit_test.py \
  tests/wake_unit_tests.py \
  tests/rotor_velocity_unit_test.py \
  tests/turboparkgauss_unit_test.py \
  tests/reg_tests/turbopark_regression_test.py \
  tests/reg_tests/turboparkgauss_regression_test.py)  # 29 passed in 0.44s
git -C /tmp/rgw_oss_2/floris checkout -- .
```

---

## 6. Uncertainties, Scope Limits & Upstream Submission Policies

- **Patch test-hunk coverage**: **All 15 patches now include upstream pytest regression tests** (`linopy_01..03`, `tespy_01`, and `rdtools_01` included tests in Phase 1; `rdtools_02..03`, `calliope_01..04`, and `floris_01..04` were upgraded in Wave 3 via `workspace/agy/swarm_oss_audits/build_wave3_patches.py` and verified by `verify_wave3_patches.sh` — **10/10 new tests fail on unpatched HEAD and pass after patching**, and all patches within `rdtools`, `calliope`, and `floris` apply cleanly together with zero hunk conflicts). Note that `calliope_01..03` add three standalone `tests/math/*_test.py` files (remove them after `git checkout -- .` as shown in §5).
- **Pre-existing test failures in local envs**:
  - `oemof/tespy`: 8 optional-dependency `ModuleNotFoundError: No module named 'pyromat'` failures in NOx combustion tests (all 46 non-pyromat tests, including all 3 new regression tests, pass). Also note `tespy_01` reads `i0.m._factor` / `i1.m._factor` unconditionally before checking `is_var`; verified safe inside TESPy's solver via `src/tespy/solver/problem.py:298-312`, which assigns every ungrouped variable a singleton reference with `factor=1.0`.
  - `calliope-project/calliope`: 23 failures in `tests/math/math_test.py` — **byte-for-byte identical failure set** unpatched (`23 failed, 188 passed, 455 warnings in 251.97s`) vs all 4 patches applied (`23 failed, 188 passed, 455 warnings in 324.91s`): `16` `test_all_math_registered` requiring the uninstalled `pytest-order` plugin, plus `7` custom-math tests (`TestDemandSharePerTimestepDecision::test_demand_share_per_timestep_decision_sum`, `TestPeakMonthCost::test_net_import_share_max`, `TestPiecewiseCosts::test_piecewise`, `TestPiecewiseEfficiency::test_piecewise`, `TestSOS2PiecewiseCosts::test_piecewise`, `TestSharePerTimestep::test_demand_share_per_timestep_equals_per_tech`, `TestSharePerTimestep::test_supply_share_per_timestep_equals_per_tech`). All `test_math[...]` LP snapshot checks and all `tests/backend/highs_backend_model_test.py` tests pass.
- **Residual patch assumptions (`rdtools`)**:
  - `RDTOOLS-02`: falling back to `start_minus_one = start` eliminates wrap-around when the cumulative meter begins at `0` (or does not increment inside interval 0 prior to the outage); a non-zero end-of-interval reading on interval 0 could still omit interval 0's energy, which cannot be recovered without a preceding sample. Upstream `test__calc_loss_system_startend` only asserts `start`/`end` timestamps (not `energy_start`, `type`, or `loss`), which is why this bug escaped tests.
  - `RDTOOLS-03`: period 0 has no preceding period reading and still falls back to `.first()` (in `repro_rdtools_03`, Jan is `72,000` vs `74,400` Wh for 31 daily steps). An all-`NaN` interior rollup period would also make `last.shift(1)` `NaN` and fall back to `.first()` for the first period after the gap.
  - `FLORIS-02`: using `where=base_powers > 0` returns `Ct=0.0` whenever `base_powers == 0` (even if a caller passed `power_setpoints > 0` below cut-in), matching `SimpleDeratingTurbine.power()` returning `0.0`.
- **Patch combination note**: `linopy_01_dualize_scaling.patch` and `linopy_03_dualize_aux_coords.patch` both append at line 644 of `test/test_dualization.py`; apply them individually or rebase the test hunk if combining. All other patches within each repository apply cleanly together.
- **macOS environment notes**: `NatLabRockies/rdtools` requires `DYLD_LIBRARY_PATH` pointing to `sklearn/.dylibs` so `xgboost` finds `libomp.dylib` without `brew install libomp`. `NatLabRockies/floris` unit tests that compare `default_turbine_library_path` against `self.turbine_library_path` (`farm.py:174`) must be run from `/private/tmp/rgw_oss_2/floris` rather than via the `/tmp` symlink.
- **Upstream AI-disclosure policies**:
  - `PyPSA/linopy` (`AGENTS.md`): AI-generated PR/issue content **must** begin with `> [!NOTE] The following content was generated by AI.` and collapse verbose logs in `<details>`; follow-up replies must be human-written. Included in all 3 local `linopy` drafts.
  - `calliope-project/calliope` and `NatLabRockies/floris`: no AI-disclosure policy found in `CONTRIBUTING.md` or `.github/` at pinned commits.
- **No external submissions**: 15 local PR drafts sit in `workspace/agy/energy-oss/pr_drafts/` pending explicit owner authorization before any upstream posting.
- **Verification rerun (`2026-12-20`)**:
  - Phase 1: All 15 repro scripts (unpatched `BUG CONFIRMED` and `--verify-fix` `FIX VERIFIED`), all 15 `git apply --check`/`apply` steps, all 5 pytest runs (incl. unpatched Calliope `math_test.py` baseline diff), and broadened read-only GitHub duplicate queries re-executed cleanly.
  - Wave 3: All 10 newly added regression test hunks (`rdtools_02..03`, `calliope_01..04`, `floris_01..04`) verified individually fail-on-unpatched / pass-on-patched (`10/10`), plus combined suites passed (`rdtools`: `217 passed, 531 warnings in 2.93s`; `calliope` targeted: `70 passed, 90 warnings in 60.73s` — code hunks unchanged from Phase 1's `math_test.py` check; `floris`: `29 passed in 0.44s`), with all 5 `/tmp/rgw_oss_2/*` clones restored to `0` dirty/untracked files.
