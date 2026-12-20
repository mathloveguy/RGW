# Wave 6 Deep Audit: `flagship-opt-pv-deep`

> **Status & epistemic boundary**: This is an **AI-authored local code audit** (model runs + local automated tests only). **Zero external GitHub actions** (no issues, PRs, comments, forks, or reactions) were performed, and **no upstream adoption, maintainer agreement, or avoided climate emissions** are claimed. All 9 local PR/issue drafts live in gitignored `workspace/agy/oss_3/flagship-opt-pv-deep/pr_drafts/` and remain pending owner authorization.

## Target Pool, Pinned Revisions, and Environment

Shallow clones and virtualenv live under `/tmp/rgw_oss_3/flagship-opt-pv-deep/` (**1.0G total**: `venv-opt` 909M, `FINE` 74M, `rdtools` 26M, `linopy` 9.9M, `dhnx` 2.1M). All 4 clones were verified clean (`DIRTY=0`) after verification.

| Repository | Branch | Pinned Commit SHA | Last Pushed (UTC) | License | Stars | Editable Install Version |
| --- | --- | --- | --- | --- | ---: | --- |
| `PyPSA/linopy` | `master` | `1736a3581ef6a1707907f4c124118b0b2a321fd4` | `2026-12-18T19:05:39Z` | MIT (`LICENSE.txt`) | 266 | `linopy==0.0.post1.dev1+g1736a3581` |
| `NatLabRockies/rdtools` | `master` | `b5eb6e2d76f18b07fbb61bc3901c2a3b06612073` | `2026-10-20T01:06:49Z` | MIT (`LICENSE`) | 190 | `rdtools==3.2.1` |
| `FZJ-IEK3-VSA/FINE` | `develop` | `a383de9c9229f20b4643fcec9320c8f6a18e9a09` | `2026-12-17T15:55:47Z` | MIT (`LICENSE.txt`; GitHub API reports `NOASSERTION`) | 103 | `fine==2.7.1` |
| `oemof/DHNx` | `dev` | `7cd69cb7d0b2a10cfd636c75d35e2204f113dae1` | `2026-12-14T19:05:17Z` | MIT (`LICENSE`) | 46 | `dhnx==0.1.0a2` |

Key runtime versions in `/tmp/rgw_oss_3/flagship-opt-pv-deep/venv-opt` (Python `3.12.16`): `highspy==1.15.1`, `pyomo==6.11.0`, `oemof-solph==0.6.7`, `tsam==4.2.0`, `numpy==2.5.5`, `scipy==1.18.1`, `pandas==2.3.3` (downgraded from `3.0.6` by `gurobi-logtools==4.1.0`), `xarray==2026.12.0`, `xgboost==3.4.1`, `pytest==9.2.0`.

- **macOS `libomp.dylib` note for `rdtools`**: `xgboost` requires `libomp.dylib`. Without modifying Homebrew, `rdtools` reproducers and tests run cleanly with `DYLD_FALLBACK_LIBRARY_PATH=/tmp/rgw_oss_3/flagship-opt-pv-deep/venv-opt/lib/python3.12/site-packages/sklearn/.dylibs`.

## Summary of 9 Confirmed Unreported Bugs

Every bug has a standalone reproducer (`repros/<ID>_repro.py`) verified **exit 1 unpatched** / **exit 0 patched**, and a minimal git patch (`patches/<ID>.patch`) with an upstream-style pytest regression test verified **failing unpatched** / **passing patched**, **clean under `git apply --check --whitespace=error`**, and **clean under forward and reverse sequential stack application**.

| ID | Severity | Repo & Location | Root Cause | Unpatched Output (exit 1) | Patched Output (exit 0) | Patch Lines |
| --- | --- | --- | --- | --- | --- | ---: |
| `LINOPY-04` | CRITICAL | `PyPSA/linopy` `linopy/persistent/snapshot.py`, `linopy/persistent/diff.py` | `ModelSnapshot.capture`, `ModelDiff.from_snapshot`, `ModelDiff.from_models`, and `Solver.solve(model=...)` omit variable `solver_scaling`, constraint `scaling`, and objective `scaling`; in-place updates push raw unscaled values into scaled solver models (10x-100x wrong optima or false infeasibility). | `[var_lower] status=infeasible obj=nan (expected 12.0, x=4.0) ok=False` / `[var_coef] a=0.025 obj=0.025 (expected a=2.5, obj=2.5) ok=False` / `[con_rhs] y=0.5 obj=1.5 (expected y=5.0, obj=15.0) ok=False` / `[obj_scale] raw_obj=10.0 model_obj=0.1 (expected raw=1000.0, model=10.0) ok=False` | 4/4 `ok=True`: `obj=12.0`, `a=2.5 obj=2.5`, `y=5.0 obj=15.0`, `raw_obj=1000.0 model_obj=10.0` | 317 |
| `LINOPY-05` | MEDIUM | `PyPSA/linopy` `linopy/piecewise.py:539-561` | `_breakpoints_from_slopes` stringifies entity keys via `str(k)` / `str(key)`, crashing `add_piecewise_formulation` on integer (non-string) entity coordinates. | `FAIL: ValueError: Breakpoint coordinates for dimension 'unit' must match.` | `OK: y=[5.0, 9.0] (expected [5.0, 9.0])` | 81 |
| `RDTOOLS-04` | HIGH | `NatLabRockies/rdtools` `rdtools/aggregation.py:25-26` | `aggregation_insol` excludes `NaN` `energy_normalized` from the numerator while keeping its `insolation` in the denominator (-25% bias when 1 of 4 equal intervals is `NaN`). | `aggregation_insol=0.750000 (expected 1.000000)` | `aggregation_insol=1.000000 (expected 1.000000)` | 34 |
| `RDTOOLS-05` | HIGH | `NatLabRockies/rdtools` `rdtools/soiling.py:1773` | `CODSAnalysis.run_bootstrap` `small_soiling_signal` branch stores fractional `(1 - result_df.soiling_ratio).mean()` instead of percent (`* 100`); `soiling_cods:2429` divides by `100`, understating upper soiling-loss bound by 100x. | `small_soiling_signal=True soiling_loss[2]=0.007373 (expected 0.737299%)` | `small_soiling_signal=True soiling_loss[2]=0.737299 (expected 0.737299%)` | 46 |
| `RDTOOLS-06` | MEDIUM | `NatLabRockies/rdtools` `rdtools/soiling.py:2227-2228` | `CODSAnalysis._set_control_input` rebinds local `cleaning_events = [...]` instead of mutating in place (`cleaning_events[:] = [...]`, unlike lines 2232/2234/2238), discarding duplicate-neighbor pruning. | `cleaning_events after _set_control_input: [10, 11, 12] (expected [10])` | `cleaning_events after _set_control_input: [10] (expected [10])` | 40 |
| `FINE-07` | HIGH | `FZJ-IEK3-VSA/FINE` `fine/conversion.py:1070-1114` | `interPeriodRamping` constrains cluster-ID transitions `p - 1 -> p` instead of chronological `esM.periodsOrder[ip]` (misses self-transitions and constrains non-occurring boundaries). | `periodsOrder[0]=[0, 2, 1] actual_transitions=[(0, 1), (1, 2)] expected=[(0, 2), (2, 1)]` | `periodsOrder[0]=[0, 2, 1] actual_transitions=[(0, 2), (2, 1)] expected=[(0, 2), (2, 1)]` | 160 |
| `FINE-08` | HIGH | `FZJ-IEK3-VSA/FINE` `fine/expansionModules/piecewiseLinearCostFunction.py:678-682` | `getEconomicsPwlcf` checks `if y > 0` twice instead of `if y >= 0`, treating period `0` (`startYear`) as historical stock and splitting its `TAC_ETL`/`NPVcontribution_ETL` equally across all regions. | `2025 commissioning: locA=2.000, locB=0.000` / `2025 TAC_ETL: locA=8.884346, locB=8.884346 (expected locA=17.768692, locB=0.000000)` | `2025 TAC_ETL: locA=17.768692, locB=0.000000 (expected locA=17.768692, locB=0.000000)` | 87 |
| `FINE-09` | HIGH | `FZJ-IEK3-VSA/FINE` `fine/expansionModules/piecewiseLinearCostFunction.py:562, 609, 701` | `invest_ETL`/`invest_EOS` uses stale loop scalar `annuity` from the final `(moduleName, commisYear)` iteration instead of `annuities[(moduleName, ip)]` (+32.1% in 2-period repro; -7.1% in upstream's own `test_etl_NPV` `ip=2030`, where line 138 hardcoded the stale `2060` value `0.902734`). | `2025 invest_ETL=234.732706 (expected 177.686918), 2026 invest_ETL=234.732706` | `2025 invest_ETL=177.686918 (expected 177.686918), 2026 invest_ETL=234.732706` | 115 |
| `DHNX-04` | HIGH | `oemof/DHNx` `src/dhnx/optimization/add_components.py:15, 262, 302, 313, 335, 346` | Stacked `oemof.solph >= 0.6.2` migration defects (`pyproject.toml:54`): passes removed `summed_max` kwarg to `solph.Flow`, and imports deprecated `oemof.network.Transformer` (bare `Node` subclass rejecting `conversion_factors`) instead of `oemof.solph.components.Converter`. | `invest=False: FAIL TypeError: Flow.__init__() got an unexpected keyword argument 'summed_max'` (and after only fixing `summed_max`: `TypeError: Node.__init__() got an unexpected keyword argument 'conversion_factors'`) | `invest=False: OK (9 nodes)` / `invest=True: OK (9 nodes)` | 103 |

Total patch footprint: **983 lines across 9 patches**.

## Test Verification & Explicit Caveats

### Combined Patched Stack Verification

All patches per repo applied cleanly in forward order, passed all 9 reproducers (`EXIT=0`), passed the suites below, and reverted cleanly in reverse order (`DIRTY=0` on all 4 clones):

- **`PyPSA/linopy`** (`LINOPY-04` + `LINOPY-05`):
  - `test_persistent_apply_update.py`, `test_persistent_snapshot_diff.py`, `test_persistent_snapshot_buffers.py`, `test_persistent_solver_orchestrator.py`, `test_scaling.py`, `test_piecewise_constraints.py`: **`3 failed, 342 passed, 63 skipped, 13 warnings in 2.94s`**.
  - **Caveat (pre-existing failures)**: The 3 failures (`TestSignParameter::test_lp_consistency_with_sos2`, `test_lp_matches_sos2_on_multi_dim_variables`, `test_lp_consistency_with_sos2_both_directions`) were reproduced identically on **unpatched `master`** (`ValueError: Solver highs does not support SOS constraints...` without `reformulate_sos=True`). Zero new regressions.
- **`NatLabRockies/rdtools`** (`RDTOOLS-04` + `RDTOOLS-05` + `RDTOOLS-06`):
  - `aggregation_test.py`, `soiling_cods_test.py`: **`11 passed, 710 warnings in 17.25s`** (all 6 pre-existing `soiling_cods_test.py` tests remained green after `RDTOOLS-05` and `RDTOOLS-06`).
  - **Caveat**: `rdtools.soiling` is explicitly marked experimental by upstream.
- **`FZJ-IEK3-VSA/FINE`** (`FINE-07` + `FINE-08` + `FINE-09`):
  - `test_ramping_constraints.py`, `test_rampDownMax.py`, `test_endogenousTechnologicalLearning.py`, `test_economiesOfScale.py`, `test_pwlcf_invest.py`: **`10 passed, 6 warnings in 2.06s`**.
  - **Caveat on upstream tests updated**:
    - `test_ramping_constraints.py` previously hardcoded `(0, 1)` even though `aggregateTemporally(numberOfTypicalPeriods=2)` yields `periodsOrder[0] = array([1, 0])`; `FINE-07.patch` updates it to derive `(p_prev, p_curr)` from `esM.periodsOrder[0][:2]`.
    - `test_endogenousTechnologicalLearning.py:138` (`test_etl_NPV`) previously hardcoded `0.902734` (the `2060` final-period annuity) for `ip=2030`, where true `TAC_ETL * 10 = 0.971516` (`2020`: `0.971516`, `2030`: `0.971516`, `2040`: `0.942166`, `2050`: `0.902734`, `2060`: `0.902734`, summing to `esM.pyM.Obj() == 4.6906658`, vs unpatched `5 * 0.902734 = 4.513670`, `-3.8%`). `FINE-09.patch` updates line 138 to `0.971516`.
- **`oemof/DHNx`** (`DHNX-04`):
  - `test_add_transformer_uses_converter_and_full_load_time_max`: **`1 passed, 2 deselected in 1.16s`**.
  - Combined `tests/test_optimization.py`, `tests/test_errors.py`, `tests/test_units.py`, `tests/test_precalc_hydraulic.py`: **`16 failed, 20 passed, 2 warnings in 4.97s`**.
  - **Caveats (pre-existing / optional deps)**:
    - `test_optimization_example_01` fails identically on **unpatched `dev`** with `ValueError: Constraint 'HeatPipelineBlock.heat_loss_equation_on_off[...]' does not have a proper value. Found _FakeSequence [...]` (`src/dhnx/optimization/oemof_heatpipe.py:273`, unrelated to `DHNX-04`).
    - `test_optimization_example_02` fails because `cbc` is not installed (`No executable found for solver 'cbc'`).
    - 14 failures in `tests/test_precalc_hydraulic.py` are missing optional dependencies (`CoolProp`, `pandapipes`).
  - **Caveat on `in_1_sum_max` semantics**: `oemof.solph 0.6.7` requires `nominal_capacity` on the same flow as `full_load_time_max`, so `DHNX-04.patch` places `full_load_time_max=t["in_1_sum_max"]` on `b_out_1`. Because the column name `in_1_sum_max` suggests an input-side limit, callers treating it as an input-energy cap rather than output full-load hours would see a factor of `eff_out_1` difference; upstream maintainers should confirm intended semantics.

### Unpatched Regression-Test Failure Checks

Each new pytest test was run with the production fix reverted:
- `LINOPY-04` (`test_scaling_preserved_across_in_place_updates[highs]`): failed (`infeasible`, `1 failed, 3 skipped, 56 deselected`).
- `LINOPY-05` (`test_slopes_with_integer_entity_coords`): failed (`ValueError: Breakpoint coordinates for dimension 'unit' must match.`).
- `RDTOOLS-04` (`test_aggregation_insol_ignores_nan_energy_in_denominator`): failed (`0.75 != 1.0`, `1 failed, 2 passed`).
- `RDTOOLS-05` (`test_soiling_cods_small_signal_percent_units`): failed (`1 failed, 6 deselected`).
- `RDTOOLS-06` (`test_set_control_input_removes_neighboring_events`): failed (`[10, 11, 12] != [10]`).
- `FINE-07` (`test_interperiod_ramping_follows_periods_order`): failed (`{(1, 0), (2, 0)} != {(0, 2), (2, 1)}`).
- `FINE-08` (`test_etl_period0_cost_allocation_follows_commissioning`): failed (`ACTUAL: 8.884346`, `DESIRED: 17.768692`).
- `FINE-09` (`test_pwlcf_invest_uses_per_period_annuity`): failed (`ACTUAL: 234.732706`, `DESIRED: 177.686918`).
- `DHNX-04` (`test_add_transformer_uses_converter_and_full_load_time_max`): failed (`TypeError: Flow.__init__() got an unexpected keyword argument 'summed_max'`).

## Read-Only GitHub Duplicate-Search Log

All queries ran read-only with `gh issue list --repo <r> --state all --limit 50 --search "<q>"` and `gh pr list --repo <r> --state all --limit 50 --search "<q>"`. **0 duplicates found.**

- **`PyPSA/linopy`**: `persistent scaling`, `solver_scaling persistent`, `ModelDiff scaling`, `Slopes integer`, `Slopes coords`, `scaling update`, `persistent scaled`. Close matches inspected: `#884` (ragged NaN breakpoints under `v1`, unrelated), `#718` (PR introducing persistent updates, no scaling support).
- **`NatLabRockies/rdtools`**: `aggregation_insol NaN`, `aggregation NaN`, `soiling_loss`, `small_soiling_signal`, `CODS unit`, `aggregation_insol`, `missing insolation`, `CODS percent`. Close matches inspected: `#313` (`0` vs `NaN` in `quantile_clip_filter`/95th-pct renorm), `#396` (`run_bootstrap` previously returning `None`), `#330` (CODS updates), `#114` (`1D` vs `24h` resample error), `#479` (SRR refactor PR).
- **`FZJ-IEK3-VSA/FINE`**: `interPeriodRamping`, `periodsOrder ramping`, `getEconomicsPwlcf`, `invest_ETL`, `TAC_ETL`, `ramping typical`, `ETL location`, `pwlcf`. Close matches inspected: `#391` (closed legacy feature request), `#440` (closed intra-period ramping), `#515`/`#516` (closed/merged pandas <2.3 summary fix), `#813` (result-state cleanup), `#495` (merged pandas <2.3 fix).
- **`oemof/DHNx`**: `summed_max`, `in_1_sum_max`, `add_transformer`, `direction bidirectional`, `full_load_time_max`, `transformer`, `conversion_factors`, `Converter`. Close matches inspected: `#164` (PR existing pipes); `conversion_factors` and `Converter` returned 0 issues and 0 PRs.

## Dropped, False-Alarm, and Secondary Unpatched Leads

- **False alarms / rejected**:
  - `rdtools/normalization.py:324-327` (`_delta_index`): `index.shift(-1)` shifts timestamps backward, so `index - index.shift(-1)` correctly yields `+1.0` hour.
  - `rdtools/clearsky_temperature.py:112-116` (`solar_noon_offset`): sign verified correct for west-of-meridian sites.
  - `FINE/expansionModules/piecewiseLinearCostFunction.py:136-142` (`linearizeLearningCurveEtl` geometric series): verified consistent (`1/16+2/16+4/16+8/16 = 15/16`).
  - `FINE/transmission.py:1091-1132` (`opexOp` overwrite): explicitly documented legacy behavior in upstream docstring.
  - `FINE/expansionModules/transformationPath.py:181` (`step != nbOfSteps + 1`): harmless extra `getStock` call.
  - `rdtools/soiling.py:2199` (`Ps[-1]` in `_forward_pass`): stylistically rough but returns final iteration value when `N > 0`.
  - `oemof/dhnx/optimization_models.py:604-611` (`flow-1` vs `flow-2` signed comparison): works for `flow-1 < 0, flow-2 = 0`; only theoretical conflict if both are nonzero with `flow-2 < 0 < flow-1` or `flow-2 < flow-1 <= 0`.
- **Secondary unpatched leads (not patched in Wave 6)**:
  - `oemof/DHNx` `src/dhnx/optimization/oemof_heatpipe.py:273`: `HeatPipelineBlock.heat_loss_equation_on_off` returns `_FakeSequence` under `oemof.solph 0.6.7`, causing `test_optimization_example_01` to crash on unpatched `dev`.
  - `rdtools/soiling.py:2588` (`_force_periodicity`): returns `NaN` on leap day (`dayofyear=366`, observed `2020-12-31: nan`).
  - `rdtools/soiling.py:2549-2550` (`_make_seasonal_samples`): `(doy - shift) % 365 + 1` maps `doy 1 -> 2` and `365 -> 1` even when `shift=0`.
  - `rdtools/soiling.py:1523-1524`: attribute assignment `df_out.SR_high` / `SR_low` dropped on missing columns.
  - `rdtools/soiling.py:2098-2165`: `pruning_iterations=0` leaves SR all-NaN.
  - `rdtools/soiling.py:1863`: dropped ADF reps mismatch `parameters` length in `_parameters_n_weights`.
  - `rdtools/clearsky_temperature.py:80-81`: `lon=180` / `lat=-90` off-by-1 grid index.

## Upstream Contributing & AI Policies

- **`NatLabRockies/rdtools/.github/CONTRIBUTING.md`**: links to ReadTheDocs contributing guide; no AI policy file in repo.
- **`FZJ-IEK3-VSA/FINE` & `oemof/DHNx`**: no `CONTRIBUTING.md` or `AGENTS.md` in repo.
- **`PyPSA/linopy/CONTRIBUTING.md` -> `AGENTS.md`** (both local drafts `LINOPY-04.md` and `LINOPY-05.md` comply verbatim by starting with the `> [!NOTE]` alert and placing verbose output inside `<details>`):

````markdown
# AGENTS.md

Contribution rules and conventions for linopy, for humans and AI agents alike.

## AI-assisted contributions

You're welcome to help author code, pull requests and issues. But the
conversation around a change — PR and issue descriptions, comments and review
discussions — is how maintainers and contributors understand each other, so it
must stay human and honest. Two rules:

1. **AI-generated content must be marked**, preferably with a GitHub note alert
   at the top of the generated section. Put verbose additional context (logs, generated analysis, long
   reproductions) in a collapsed `<details>` block so it doesn't drown the
   discussion.

   Don't silently mix hand-written and generated prose.

   ```markdown
   > [!NOTE]
   > The following content was generated by AI.

   What was implemented and how

   <details>
   <summary>Full benchmark output</summary>

   ...verbose content here...

   </details>
   ```

2. **Conversations are not held through an agent.** Posting bare information via
   an agent — e.g. a log, a benchmark result, a reproduction — is fine as long
   as it's marked (see rule 1). But discussion itself — replies, answers to
   questions, review back-and-forth — must be written by the human. Don't let an
   agent argue, agree or decide on your behalf.

## Development workflow

- Manage the environment with [`uv`](https://docs.astral.sh/uv/) and work inside
  the project virtualenv.
- Run the test suite with `pytest`, lint and format with `ruff`
  (`ruff check --fix .`), and type-check with `mypy`.
- For the authoritative, detailed commands (extras, coverage, GPU and benchmark
  runs) see [`doc/contributing/contributing.md`](doc/contributing/contributing.md).

## Project conventions

- Branch off `master` for every change and open pull requests via the GitHub CLI
  (`gh`).
- Write tests for new features and bug fixes under `test/` as `test_*.py`, using
  linopy's own assertions (`assert_linequal`, `assert_varequal`, …) where
  useful. Run the tests after making changes and make sure they pass.
- Keep temporary, non-tracked scripts in `dev-scripts/`.

## Architecture in one paragraph

linopy is a linear optimization library built on xarray: variables, constraints
and expressions are dimension-labelled N-dimensional structures. Arithmetic on
them broadcasts and aligns by dimension and builds expressions lazily, which are
turned into the solver format only at solve time. Solvers sit behind an abstract
interface with both file-based and direct-API backends. Keep new features
consistent with this xarray-based, lazily-evaluated design.
````

## Reproduction Commands

```bash
BASE=/tmp/rgw_oss_3/flagship-opt-pv-deep
VENV="$BASE/venv-opt"
OMP_DIR="$VENV/lib/python3.12/site-packages/sklearn/.dylibs"
AUDIT="$PWD/projects/grid-computation/oss-audits-3/flagship-opt-pv-deep"

# Unpatched repros (each exits 1)
"$VENV/bin/python" "$AUDIT/repros/LINOPY-04_repro.py"
"$VENV/bin/python" "$AUDIT/repros/LINOPY-05_repro.py"
DYLD_FALLBACK_LIBRARY_PATH="$OMP_DIR" "$VENV/bin/python" "$AUDIT/repros/RDTOOLS-04_repro.py"
DYLD_FALLBACK_LIBRARY_PATH="$OMP_DIR" "$VENV/bin/python" "$AUDIT/repros/RDTOOLS-05_repro.py"
DYLD_FALLBACK_LIBRARY_PATH="$OMP_DIR" "$VENV/bin/python" "$AUDIT/repros/RDTOOLS-06_repro.py"
"$VENV/bin/python" "$AUDIT/repros/FINE-07_repro.py"
"$VENV/bin/python" "$AUDIT/repros/FINE-08_repro.py"
"$VENV/bin/python" "$AUDIT/repros/FINE-09_repro.py"
"$VENV/bin/python" "$AUDIT/repros/DHNX-04_repro.py"

# Apply stacks and re-verify (each exits 0), then revert cleanly
git -C "$BASE/linopy" apply "$AUDIT/patches/LINOPY-04.patch" "$AUDIT/patches/LINOPY-05.patch"
git -C "$BASE/rdtools" apply "$AUDIT/patches/RDTOOLS-04.patch" "$AUDIT/patches/RDTOOLS-05.patch" "$AUDIT/patches/RDTOOLS-06.patch"
git -C "$BASE/FINE" apply "$AUDIT/patches/FINE-07.patch" "$AUDIT/patches/FINE-08.patch" "$AUDIT/patches/FINE-09.patch"
git -C "$BASE/dhnx" apply "$AUDIT/patches/DHNX-04.patch"
# (revert with: git -C "$BASE/<repo>" reset --hard HEAD && git -C "$BASE/<repo>" clean -fd)
```
