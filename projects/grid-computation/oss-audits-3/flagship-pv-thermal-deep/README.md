# Flagship PV, Thermal & Wind Deep Audit (Batch 3, Wave 5)

**Status:** AI-authored local audit — **11 previously unreported bugs** reproduced and patched locally (`11/11` repros exit `1` unpatched / `0` patched; `11/11` new pytest regression tests fail unpatched / pass patched; `11/11` patches pass `git apply --check --whitespace=error` individually, sequentially forward, and in reverse order). Pending human review and owner authorization. **Zero external GitHub mutations** (no issues, PRs, comments, forks, or reactions), zero git commits/pushes.

> **Epistemic boundary:** All results below are local AI-executed code reproductions and unit-test checks against shallow clones pinned on 2026-12-20. They do **not** constitute independent maintainer review, upstream acceptance/merge, real-world adoption, or measured climate/emissions reductions.

---

## Target Repositories, Pinned SHAs & Disk Footprint

Total temporary footprint under `/tmp/rgw_oss_3/flagship-pv-thermal-deep/`: **`1.0G`** (`floris 28M`, `oemof-solph 82M`, `pandapipes 28M`, `pvlib-python 116M`, `venv-pv-wind 321M`, `venv-sys 486M`). All 4 clones are clean (`DIRTY=0`).

| Repo | Branch & Pinned SHA | vs Batch 1 / 2 | License | `pushedAt` | `isArchived` | Bugs |
|---|---|---|---|---|---|---|
| `oemof/oemof-solph` | `dev @ cb22cd570f5d717f02c76d228b8bd07d70691f13` | unchanged vs B1 | REUSE (`MIT`, `CC-BY-4.0`, `CC0-1.0`; GH API reports `null`) | `2026-12-19T10:23:53Z` | `false` | `OEMOF-03..06` (4) |
| `e2nIEE/pandapipes` | `develop @ d0804a3f72a275a941aa5a079d0553dfabe374c3` | **moved** from B1 `8f845229` | BSD-3-Clause (`LICENSE`; GH API reports `other`) | `2026-12-18T08:17:37Z` | `false` | `PANDAPIPES-03..04` (2) |
| `pvlib/pvlib-python` | `main @ ebdc82bd1b5bf2d176cb3fc3b2b8e05030d01a5e` | **moved** from B1 `dc8ff6c4` | BSD-3-Clause (`LICENSE`) | `2026-12-19T20:19:41Z` | `false` | `PVLIB-03..04` (2) |
| `NatLabRockies/floris` | `main @ 8bcbbb1fbb11d0ae82c2ab4dd36fe0324e90b5b0` | unchanged vs B2 | BSD-3-Clause (`LICENSE.txt`) | `2026-12-10T18:45:30Z` | `false` | `FLORIS-05..07` (3) |

**Non-overlap with Batch 1 & Batch 2:** None of the 11 bugs touch `singlediode.py:186-190` (`PVLIB-01`), `modelchain.py:746-749` (`PVLIB-02`), `_invest_non_convex_flow_block.py`/`_shared.py:364-372` (`OEMOF-01`), `_generic_chp.py:500-536` (`OEMOF-02`), reverse-flow gas T in `derivative_toolbox*.py`/`result_extraction.py` (`PANDAPIPES-01`), `create.py:469` (`PANDAPIPES-02`), `turbopark.py:107` (`FLORIS-01`), `operation_models.py` (`FLORIS-02/03`), or `rotor_velocity.py:219-227` (`FLORIS-04`).

---

## Verified Bug Summary (`11/11`)

| ID | Repo & Location | Root Cause | Unpatched Output (Verbatim) | Patched Output (Verbatim) | Patch / Repro |
|---|---|---|---|---|---|
| `OEMOF-03` | `oemof-solph` `src/oemof/solph/components/_generic_storage.py:1662-1687` | `GenericInvestmentStorageBlock._inter_storage_balance_rule` ignores `tsa_parameters[p]["segments"]` and applies only the final timestep's `loss_rate` raised to `m.timeincrement[t] * timesteps` (unlike `GenericStorageBlock` lines 865-874). | `expected=0.460800, GenericStorage=0.460800, GenericInvestmentStorage=0.262144, rel_err=43.1111%` (`EXIT=1`) | `expected=0.460800, GenericStorage=0.460800, GenericInvestmentStorage=0.460800, rel_err=0.0000%` (`EXIT=0`) | [OEMOF-03.patch](patches/OEMOF-03.patch) / [OEMOF-03_repro.py](repros/OEMOF-03_repro.py) |
| `OEMOF-04` | `oemof-solph` `src/oemof/solph/processing.py:661` | `_calculate_soc_from_inter_and_intra_soc` adds `i_offset * tsa_period["timesteps"]` using cumulative `i_offset` instead of `len(tsa_period["order"])`, double-counting prior periods. | `IndexError: index 12 is out of bounds for axis 0 with size 12` (`EXIT=1`) | `got_t9=0.910000, expected_t9=0.910000` (`EXIT=0`) | [OEMOF-04.patch](patches/OEMOF-04.patch) / [OEMOF-04_repro.py](repros/OEMOF-04_repro.py) |
| `OEMOF-05` | `oemof-solph` `src/oemof/solph/components/_generic_storage.py:1001-1005, 1951-1955` | Both `GenericStorageBlock` and `GenericInvestmentStorageBlock` iterate `m.TIMESTEPS_ORIGINAL` and read `self.storage_content[n, t + 1]` in `TSAM_MODE`; neither exists. | `AttributeError: 'Model' object has no attribute 'TIMESTEPS_ORIGINAL'` for both `GenericStorage` and `GenericInvestmentStorage` (`EXIT=1`) | `GenericStorage: got=961.115277, expected_from_soc=961.115277`; `GenericInvestmentStorage: got=766.245994, expected_from_soc=766.245994` (`EXIT=0`) | [OEMOF-05.patch](patches/OEMOF-05.patch) / [OEMOF-05_repro.py](repros/OEMOF-05_repro.py) |
| `OEMOF-06` | `oemof-solph` `src/oemof/solph/constraints/storage_level.py:132-177, 281-327` | TSAM branches index `m.flow` as 4-tuple `(i, o, p, t)` instead of 3-tuple `(i, o, t)`, omit multi-period `inter_i` offset, use `g` instead of `g + 1` in `_outputs_tsam` loss decay, and read `intra_storage_delta[..., g + 1]` instead of `g` in `_inputs_tsam`. | `KeyError: 'Index \'("<oemof.solph.buses._bus.Bus: \'b_mux\'>", "<oemof.solph.buses._bus.Bus: \'b_out\'>", 0, 0)\' is not valid for indexed component \'flow\''` (`EXIT=1`) | `inter_coeff_out=-0.090000 (expected -0.090000), in_uses_g1=False` (`EXIT=0`, solved w/ HiGHS) | [OEMOF-06.patch](patches/OEMOF-06.patch) / [OEMOF-06_repro.py](repros/OEMOF-06_repro.py) |
| `PANDAPIPES-03` | `pandapipes` `src/pandapipes/component_models/pipe_component.py:345` | `Pipe.get_internal_results` indexes `node_pit[m_nodes, IdxNode.TINIT]` using internal *branch* indices `m_nodes` instead of endpoint node indices `from_nodes`/`to_nodes`. | Case 1 (`hgas`, 2 pipes, 280/380 K): `got=[2.00348993 2.72111518], expected=[2.18237296 2.54209444], max_rel_err=8.1967%`; Case 2 (5-pipe, 4-junction mesh): `IndexError: index 9 is out of bounds for axis 0 with size 9` (`EXIT=1`) | Case 1: `got=[2.18237296 2.54209444], expected=[2.18237296 2.54209444], max_rel_err=0.0000%`; Case 2: `OK (no IndexError)` (`EXIT=0`) | [PANDAPIPES-03.patch](patches/PANDAPIPES-03.patch) / [PANDAPIPES-03_repro.py](repros/PANDAPIPES-03_repro.py) |
| `PANDAPIPES-04` | `pandapipes` `src/pandapipes/pf/result_extraction.py:251-256` | `extract_branch_results_with_internals` indexes `res_branch` (`t_outlet_k`) with sorted-group cumulative section counts from `_sum_by_group` without mapping back to `branch_pit` row order or slicing `[f:t]`. | `use_numba=False` & `True`: `t_to=[313.044932684527, 280.7786762852284], t_outlet=[280.7786762852284, 313.044932684527], max_err=32.2663 K` (`EXIT=1`) | `use_numba=False` & `True`: `t_outlet=[313.044932684527, 280.7786762852284], max_err=0.0000 K` (`EXIT=0`) | [PANDAPIPES-04.patch](patches/PANDAPIPES-04.patch) / [PANDAPIPES-04_repro.py](repros/PANDAPIPES-04_repro.py) |
| `PVLIB-03` | `pvlib-python` `pvlib/ivtools/sdm/_fit_desoto_pvsyst_sandia.py:195-196, 220` | 3-arg `np.logical_and(u, ee > 400, ~nans)` writes to temporary `out=~nans` instead of taking a 3-way AND, leaking NaNs in `rsh` and `rs`. | Case 1 (`rsh` NaN): `ValueError: NaN, inf or invalid value detected in weights, estimation infeasible.`; Case 2 (`rs` NaN): `R_s=nan` (`EXIT=1`) | Case 1: `R_sh_ref=90.000000, R_s=0.300000`; Case 2: `R_s=0.3` (`EXIT=0`) | [PVLIB-03.patch](patches/PVLIB-03.patch) / [PVLIB-03_repro.py](repros/PVLIB-03_repro.py) |
| `PVLIB-04` | `pvlib-python` `pvlib/ivtools/sdm/_fit_desoto_pvsyst_sandia.py:51` | `_initial_iv_params` computes `np.expm1(isc[j] / nnsvth[j])` omitting `rs[j] *` (dimensional mismatch A/V; contradicts line 69 `np.expm1(rs * isc / nnsvth)`). | `iph=[nan], io=[nan], rs=[0.00936145], u=[ True]` (line 51 intermediate: `1.659e+108 A` vs true `9.5 A`) (`EXIT=1`) | `iph=[9.49732369], io=[2.6822653e-10], rs=[0.00936145], u=[ True]` (`EXIT=0`) | [PVLIB-04.patch](patches/PVLIB-04.patch) / [PVLIB-04_repro.py](repros/PVLIB-04_repro.py) |
| `FLORIS-05` | `floris` `floris/optimization/load_optimization/load_optimization.py:521-527` | `optimize_power_setpoints` drops `exp_ws_std` and `exp_thrust` inside the loop, scoring candidates with `(1.0, 1.0)` against a baseline scored with caller exponents. | `p_opt=[[1000000000000.0, 5000000.0]], reported=104.43, true_at_opt=-661691.21` (`EXIT=1`) | `p_opt=[[0.001, 0.001]], reported=0.00, true_at_opt=0.00` (`EXIT=0`) | [FLORIS-05.patch](patches/FLORIS-05.patch) / [FLORIS-05_repro.py](repros/FLORIS-05_repro.py) |
| `FLORIS-06` | `floris` `floris/optimization/load_optimization/load_optimization.py:484-485` | Default `power_setpoint_initial=None` calls `.max()` on Python `list` `power_thrust_table["power"]` and tiles to `(n_findex, 1)` instead of `(n_findex, n_turbines)`. | `AttributeError: 'list' object has no attribute 'max'` (after fixing line 484 alone: `ValueError: power_setpoints has a size of 1 in the 1st dimension, must be equal to n_turbines=2`) (`EXIT=1`) | `p_opt=[[5000000.0, 5000000.0]], nr_opt=[104.42599580176427]` (`EXIT=0`) | [FLORIS-06.patch](patches/FLORIS-06.patch) / [FLORIS-06_repro.py](repros/FLORIS-06_repro.py) |
| `FLORIS-07` | `floris` `floris/optimization/yaw_optimization/yaw_optimizer_sr.py:127-165` | `_calc_powers_with_memory` references `Ny` inside `np.tile(het_sm_orig, (Ny, 1))[~idx, :]` when `eval_multiple_passes` is `False` (2D `yaw_angles_subset`). | `UnboundLocalError: cannot access local variable 'Ny' where it is not associated with a value` (`EXIT=1`) | `farm_powers=[2126989.4873253563]` (`EXIT=0`) | [FLORIS-07.patch](patches/FLORIS-07.patch) / [FLORIS-07_repro.py](repros/FLORIS-07_repro.py) |

Note on `OEMOF-05` `GenericStorage` (`961.115277`) vs `GenericInvestmentStorage` (`766.245994`): `GenericStorageBlock` enforces `balanced_cstr` (`inter[4] == inter[0] = 193.89`) in `TSAM_MODE`, whereas `GenericInvestmentStorageBlock` (`_generic_storage.py:1660-1705`) **silently omits `balanced_cstr` in `TSAM_MODE`**, giving `inter[0]=391.717, inter[4]=0.0`. Both match the exact reconstructed end-of-step `sum(soc_end * storage_costs)` to `< 1e-6`. That separate `balanced_cstr` omission is recorded below as an unpatched bonus observation.

---

## Test Suite & Patch Verification Results

Every patch passed:
- `git apply --check --whitespace=error <ID>.patch` individually
- Sequential forward **and** sequential reverse-order `git apply --whitespace=error` across all patches sharing a repo (`OEMOF-03..06`, `PANDAPIPES-03..04`, `PVLIB-03..04`, `FLORIS-05..07`)
- New upstream-style pytest regression test: **`rc=1` unpatched -> `rc=0` patched** (`11/11`)
- Standalone reproducer: **`rc=1` unpatched -> `rc=0` patched** (`11/11`)

Combined patched upstream pytest runs:
- **`oemof/oemof-solph`**: `9 passed in 0.43s` (`tests/test_tsam_processing.py`, `test_storage_invest_tsam_segments.py`, `test_storage_costs_tsam.py`, `test_storage_level.py::test_storage_level_constraint_tsam`). **Environment caveat:** `tests/test_constraints/test_storage_level.py::test_storage_level_constraint` and `tests/test_scripts/test_solph/test_tsam/test_*` hardcode solver `'cbc'` (absent in lean macOS env; `highspy==1.15.1` used in our new tests).
- **`e2nIEE/pandapipes`**: `140 passed, 24 warnings in 9.02s` (`src/pandapipes/test/api/test_components/test_pipe.py` + `src/pandapipes/test/pipeflow_internals/`, covering both `numba` and `numpy` backends).
- **`pvlib/pvlib-python`**: `53 passed, 2 skipped, 3033 warnings, 1 error in 9.94s` (`tests/ivtools/`). **Environment caveat:** sole error is `tests/ivtools/sdm/test_desoto.py::test_fit_desoto_init_guess` missing optional `pytest-mock` fixture `'mocker'`; 0 failures.
- **`NatLabRockies/floris`**: `11 passed in 0.80s` (`tests/load_optimization_test.py`, `tests/load_optimization_default_init_test.py`, `tests/yaw_optimization_integration_test.py`).

---

## Read-Only GitHub Duplicate-Check Log & Dropped Leads

All queries were read-only (`gh issue list` / `gh pr list` `--state all --limit 15..20 --search "<q>"`, plus `gh pr view` / `gh issue view` on close matches; executed 2026-12-20):

### Dropped Duplicates (Caught by Dedup — NOT Patched Here)
- **`oemof/oemof-solph`**:
  - `investment_limit()` & `additional_investment_flow_limit()` omitting/crashing on `InvestNonConvexFlowBlock` (`constraints/investment_limit.py:36-50, 140-158`; repro showed `invest=10.0, actual_inv_cost=1050.0, limit=10.0` and `AttributeError`/`KeyError`) -> **OPEN PR #1366** (*Include InvestNonConvexFlowBlock in investment limit constraints*).
  - `startup_costs()` omitting `* m.tsam_weighting[t]` (`flows/_shared.py:572-576`) -> **OPEN Issue #1376** & **OPEN PR #1379** (*Weight NonConvex start-up costs by TSAM occurrences*).
- **`e2nIEE/pandapipes`**:
  - `FluidPropertyInterExtra.get_at_integral_value` (`fluids.py:264`, duplicated `upper_limit_arg`) and `FluidPropertyLinear.get_at_integral_value` (`fluids.py:438-445`, `.values` in non-`Series` branch) -> **OPEN PR #889** (*Fix get_at_integral_value of interpolated and linear fluid properties*).
  - `HeatConsumer._register_hydraulic_equations` `QE_TR` mode `mask_ign` / missing `~mask_ign` (`heat_consumer_component.py:188-200`) -> **OPEN PR #891** (*Fix heat_consumer QE_TR mode for negative qext_w*, which notes positive `qext_w` with `t_out >= t_in` intentionally has no physical solution).

### Clean Queries for Retained Bugs (Zero Matching Reports)
- `oemof/oemof-solph`: `inter_storage_balance` (0/0), `TIMESTEPS_ORIGINAL` (0/0), `storage_costs tsam` (0/PR#1353 feature branch), `storage_costs` (closed #1185/#1091, merged #962/#1186 — none TSAM), `GenericInvestmentStorageBlock segments` (closed #608 unrelated), `storage_level_constraint tsam` (0/PR#1353, merged #980), `storage_level_constraint` (merged #1327/#936/#980), `t_offset` (0/0), `_calculate_soc_from_inter_and_intra_soc` (0/0).
- `e2nIEE/pandapipes`: `get_internal_results` (0/PR#894 *OPEN* — inspected verbatim: only supports multiple pipe indices, does **not** touch `pipe_component.py:345` `m_nodes` bug!), `Pipe.get_internal_results` (I#309 unrelated / PR#894), `m_nodes` (0/0), `indices_last_section` (0/0), `res_mean_hydraulics` (0/0), `extract_branch_results_with_internals` (0/merged #648), `t_outlet_k` (I#669 `circ_pump_pressure`, I#495 closed, PR#652 `MF_TR`), `component_list order` (0/0).
- `pvlib/pvlib-python`: `logical_and _extract_sdm_params` (0/0), `logical_and` (0/0), `fit_desoto_sandia nan` (I#1228 general IV-fitting Q&A, inspected / PR#708 port), `fit_desoto_sandia` (I#959/#1715/#2252/#2321/#2315/#1311, PR#2256/#2322/#708), `_extract_sdm_params` (0/PR#2322 `dEgdT` sign), `_initial_iv_params` (0/0), `fit_pvsyst_sandia` (I#959/#2252/#1046, PR#2256/#708), `betaiph` (0/0), `fit_sandia_cocontent` (0/0), `fit_sandia_simple` (I#1228/#959/#2665 closed).
- `NatLabRockies/floris`: `optimize_power_setpoints` (0/PR#1054 initial merge), `exp_ws_std` (0/0), `exp_thrust` (0/0), `power_setpoint_initial` (0/0), `load_optimization` (0/PR#1054), `power_thrust_table max` (closed I#684 / PR#734 unrelated), `YawOptimizationSR Ny` (I#1106/#673/#401 closed, PR#678/#281 merged), `heterogeneous_inflow_config YawOptimizationSR` (0/0).

### Unpatched Secondary / Minor Observations (Not Claimed as Patched Bugs)
- `pvlib/ivtools/sde.py:358`: `_fit_sandia_cocontent` has the same missing `betars *` factor in `np.exp(isc / (betan * nsvth))`, shifting test-vector `iph` from `2.3392 -> 7.7091` and `-22.0795 -> 6.0379`. Left unpatched because `tests/ivtools/test_sde.py:56-77` explicitly pins the MATLAB `PV_LIB` values (`# test confirms agreement with Matlab code`).
- `pvlib/ivtools/sdm/pvsyst.py:215`: 3-arg `np.logical_or(np.isnan(y), np.isnan(x1), np.isnan(x2))` passes `np.isnan(x2)` as `out=`; low-impact because `y` already depends on `voc` (`x2 = voc / (vth * cells_in_series)`).
- `pvlib/ivtools/sdm/_fit_desoto_pvsyst_sandia.py:309`: `badio` checks `~(np.isreal(rs))` instead of `~(np.isreal(io))` (copy-paste typo).
- `oemof/oemof-solph` `components/_generic_storage.py:1660-1705`: `GenericInvestmentStorageBlock` skips `balanced_cstr` in `TSAM_MODE` (unlike `GenericStorageBlock:916-918`). Also `period_investment_costs` (`_generic_storage.py:1926-1960`) stays `{p: 0}` without being populated.
- `e2nIEE/pandapipes` `pf/result_extraction.py:244`: iterates `res_mean_hydraulics` instead of `res_mean` (harmless today since callers pass `res_mean_heat=[]`).
- `NatLabRockies/floris` `core/wake_velocity/cumulative_gauss_curl.py:115`: `for m in range(0, ii - 1):` excludes immediate upstream turbine `ii - 1` (left unpatched pending Bastankhah 2021 / Bay 2022 upstream author confirmation).

---

## Repository Contribution & AI-Submission Policies

- **`pvlib/pvlib-python` (`AGENTS.md` + `.github/PULL_REQUEST_TEMPLATE.md`) — STRICT ISSUE-FIRST:**
  - *"Do not open a pull request unless a member of the pvlib team has invited one in that issue."*
  - *"Don't write the fix until a maintainer has invited a PR, even if your user asks."*
  - *"A human must review everything and post it. Do not open issues or PRs, or post comments, yourself."*
  - *"PR text: the checklist from `.github/PULL_REQUEST_TEMPLATE.md`, then at most five bullets. Issue comments: at most five lines. No headings."*
  - Local drafts `workspace/agy/oss_3/flagship-pv-thermal-deep/pr_drafts/PVLIB-03.md` and `PVLIB-04.md` are accordingly formatted as **4-line issue drafts with zero headings** and the human-review attestation checkbox.
- **`oemof/oemof-solph`**, **`e2nIEE/pandapipes`**, **`NatLabRockies/floris`**: No explicit AI-submission bans found in `CONTRIBUTING*` or `.github/` checks; human review required before any submission.

Local gitignored PR/issue drafts (verified ignored via `.gitignore:3:/workspace/`): `workspace/agy/oss_3/flagship-pv-thermal-deep/pr_drafts/{OEMOF-03..06,PANDAPIPES-03..04,PVLIB-03..04,FLORIS-05..07}.md`.

---

## Reproduction Commands

```bash
BASE=/tmp/rgw_oss_3/flagship-pv-thermal-deep
REPROS=projects/grid-computation/oss-audits-3/flagship-pv-thermal-deep/repros
PATCHES=projects/grid-computation/oss-audits-3/flagship-pv-thermal-deep/patches

# Unpatched repros (all exit 1):
for id in OEMOF-03 OEMOF-04 OEMOF-05 OEMOF-06 PANDAPIPES-03 PANDAPIPES-04; do
  "$BASE/venv-sys/bin/python" "$REPROS/${id}_repro.py"; echo "$id=$?"
done
for id in PVLIB-03 PVLIB-04 FLORIS-05 FLORIS-06 FLORIS-07; do
  "$BASE/venv-pv-wind/bin/python" "$REPROS/${id}_repro.py"; echo "$id=$?"
done

# Apply patches (check cleanly first) and re-run tests:
git -C "$BASE/oemof-solph" apply --check --whitespace=error "$PATCHES"/OEMOF-0{3,4,5,6}.patch
git -C "$BASE/pandapipes" apply --check --whitespace=error "$PATCHES"/PANDAPIPES-0{3,4}.patch
git -C "$BASE/pvlib-python" apply --check --whitespace=error "$PATCHES"/PVLIB-0{3,4}.patch
git -C "$BASE/floris" apply --check --whitespace=error "$PATCHES"/FLORIS-0{5,6,7}.patch
```
