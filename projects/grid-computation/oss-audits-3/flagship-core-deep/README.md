# Wave 7 Audit — `flagship-core-deep`

> **Status:** AI-authored local audit — **pending owner review and authorization**. Zero external GitHub actions performed (no issues, PRs, comments, forks, or reactions opened; read-only `gh` queries only). All patches are local `.patch` artifacts; all gitignored PR drafts live in `workspace/agy/oss_3/flagship-core-deep/pr_drafts/`. No upstream adoption, maintainer agreement, or avoided emissions are claimed or inferred from local test runs.

## Pinned Repositories & Environment

Shallow clones under `/tmp/rgw_oss_3/flagship-core-deep/` (all verified `DIRTY=0` at handoff; `626M` total disk usage including `261M` `venv-core`):

| Repo | Branch & Pinned SHA | License | Size | Audit Outcome |
| --- | --- | --- | --- | --- |
| `oemof/oemof-solph` | `dev` @ `cb22cd570f5d717f02c76d228b8bd07d70691f13` | REUSE (MIT / CC-BY-4.0 / CC0-1.0) | 82M | **1 bug (`OEMOF-07`)** |
| `e2nIEE/pandapower` | `develop` @ `9860f086ccfa9b3a578b5a7c5c6a536e832fa183` | BSD-3-Clause (`LICENSE`) | 147M | **2 bugs (`PP-07`, `PP-08`)** |
| `grid-parity-exchange/Egret` | `main` @ `c2a3c638c441cd3b1b5c49be37f00130ed1661dd` | Revised BSD (`LICENSE.txt`) | 18M | **6 bugs (`EGRET-05..10`)** |
| `pvlib/pvlib-python` | `main` @ `ebdc82bd1b5bf2d176cb3fc3b2b8e05030d01a5e` | BSD-3-Clause | 116M | Clean deep audit (no new high-impact bugs; see notes) |

Environment: Python `3.12.16`, `pandas==3.0.6` (downgraded from `3.1.2` because `pandapower 4.0.0` `pyproject.toml` pins `pandas~=3.0.5`; `3.1.2` fails inside `pandapower/create/_utils.py:429` with `TypeError: Invalid value 'True' for dtype 'float64'`), `numpy==2.5.5`, `scipy==1.18.1`, `pyomo==6.11.0`, `highspy==1.16.1`, `pytest==9.2.0`, `pytest-timeout==2.4.0`, `requests==2.34.2`, `pytz==2026.6`.

## Summary Table of Verified Bugs (9 Total)

Every bug has a standalone reproducer (`repros/<ID>_repro.py`, exits `1` unpatched / `0` patched) and a minimal disjoint `.patch` (`patches/<ID>.patch`) with an upstream-style regression test verified failing unpatched and passing patched.

| ID | Repo | File:Line | Severity | Bug Summary | Unpatched Output (`EXIT=1`) | Patched Output (`EXIT=0`) |
| --- | --- | --- | --- | --- | --- | --- |
| `OEMOF-07` | `oemof/oemof-solph` | `src/oemof/solph/constraints/integral_limit.py:149-155` | CRITICAL | `generic_integral_limit` (and wrapper `emission_limit`) omits `* om.tsam_weighting[t]` in `TSAM_MODE`, capping unweighted typical-period sums instead of weighted totals. | `limit=40.00, unweighted=40.00, true_weighted=120.00, ratio=3.00x` | `limit=40.00, unweighted=13.33, true_weighted=40.00, ratio=1.00x` |
| `PP-07` | `e2nIEE/pandapower` | `pandapower/estimation/state_estimation.py:220-228,300,367,431` | HIGH | `perform_chi2_test` & `perform_rn_max_test` pass `calculate_voltage_angles` (`bool`) as 3rd positional arg `zero_injection` to `estimate()`, silently injecting phantom `aux_bus` zero-injection measurements (`IDX=-1`). | `KeyError: "None of [Index([-1], dtype='int64')] are in the [index]"` (and `len(r)=13` vs `11` on `chi2`) | `perform_chi2_test len(r)=11`, `perform_rn_max_test len(r)=11` |
| `PP-08` | `e2nIEE/pandapower` | `pandapower/grid_equivalents/ward_generation.py:184-185,293` | HIGH | Divides p.u. Schur-complement shunt admittance `Y_eq` by `vm_pu**2` when writing `ward.pz_mw/qz_mvar` & `xward.pz_mw` (rated at `1.0 p.u.` per `build_bus.py:941,948`), inflating admittance by `1/V²` (+21.9% at `V=0.9056`) while `eq_power` hides it at the base case. | `ward max|ps_mw|=0.916778, max|qs_mvar|=3.615950`, `xward max|ps_mw|=0.916778`, `at V0=1.10 p.u.: delta_P=0.932508 MW, delta_Q=-3.573077 Mvar` | All `0.000000` |
| `EGRET-05` | `grid-parity-exchange/Egret` | `egret/model_library/transmission/branch.py:787,795-798` | HIGH | `declare_eq_contingency_branch_power_ptdf_approx` checks `m.pf` instead of `m.pfc` and indexes 1D `[branch_name]` instead of `[contingency_name, branch_name]`. | `KeyError: "Index 'l1' is not valid for indexed component 'pfc'"` | `PASS` for both `Var` and `Expression` `m.pfc` |
| `EGRET-06` | `grid-parity-exchange/Egret` | `egret/model_library/transmission/branch.py:1037-1041` | HIGH | `declare_ineq_p_contingency_branch_thermal_bounds` iterates undefined `con_set` instead of `index_set`. | `NameError: name 'con_set' is not defined` | `PASS` |
| `EGRET-07` | `grid-parity-exchange/Egret` | `egret/model_library/transmission/tx_calc.py:707` | HIGH | `calculate_ptdf_factorization` checks `if mapping_bus_to_idx is None:` (already populated at line 662) instead of `if mapping_branch_to_idx is None:` when building interface matrix. | `TypeError: object of type 'NoneType' has no len()` | `PASS: returned 6 items including interface matrix shape (1, 1).` |
| `EGRET-08` | `grid-parity-exchange/Egret` | `egret/model_library/transmission/tx_calc.py:337,357-363` | HIGH | `_calculate_Bd` references undefined `buses` when `base_point=BasePointType.SOLUTION`. | `NameError: name 'buses' is not defined` | `PASS: Bd[0,0]=-9.957962` |
| `EGRET-09` | `grid-parity-exchange/Egret` | `egret/model_library/transmission/tx_calc.py:600,643` | HIGH | `_calculate_pf_constant` & `_calculate_pfl_constant` use `tn - tm + shift` instead of `tn - tm - shift`, contradicting their docstrings (`:568,:609`) and AC branch equations (`branch.py:436-450`). | `FLATSTART pf_c: got=1.736482, expected=-1.736482`; `SOLUTION pf_c: got=1.581502, expected=-1.609677`; `SOLUTION pfl_c: got=0.042205, expected=0.041923` | Exact match on all three |
| `EGRET-10` | `grid-parity-exchange/Egret` | `egret/model_library/transmission/tx_calc.py:276` | MEDIUM | `calculate_va_degrees_from_vj_vr` uses `math.atan(vj/vr)` instead of `math.atan2(vj, vr)` (`ZeroDivisionError` at `vr=0`, 180° quadrant wrap for `vr<0`, e.g. `-45.0°` vs `+135.0°`). | `ZeroDivisionError: float division by zero` | `90 deg: got=90.0, 135 deg: got=135.0, -135 deg: got=-135.0` |

### Notable Secondary Observation (Not Patched — Requires Design/Snapshot Decision)

- **`Egret` `branch.py:197,555` (`declare_eq_branch_dva` / `declare_eq_branch_power_btheta_approx`)**: writes `pf == b * (va[from] - va[to] + shift)` with `b = -1 / (tau * x) < 0`. On a 2-bus line (`x=0.1`, `shift=0`, `50 MW` from `b1` to `b2`), this sets `va(b1)=0.0°`, `va(b2)=+2.8648°` (inverted vs AC flow `-49.98 MW` at those angles). Egret's own golden test file `pglib_opf_case3_lmbd_btheta_dcopf_losses_solution.json` has those inverted angles baked in (`1(0.000) -> 3(0.288), pf=46.01 MW`), whereas `ptdf_dcopf_losses_solution.json` has the standard sign (`1(0.000) -> 3(-0.301), pf=42.84 MW`). Changing `branch.py:555` would invalidate existing golden snapshots, so it is reported here for upstream design confirmation rather than patched.
- **`Egret` `branch.py:1086,1130`**: checks `angle_diff_min > 89` inside the `angle_diff_max < 90` branch (minor warning typo).
- **`Egret` `tx_calc.py:322,405`**: `_calculate_J11` and `_calculate_L11` omit `- shift` for `BasePointType.SOLUTION` (noted; `EGRET-09` focuses on the sign-flipped constant terms).
- **`Egret` `EGRET-09` snapshot caveat**: `pglib_opf_case300_ieee_ptdf_dcopf_losses_solution.json` contains 1 transformer with `transformer_phase_shift=-11.4°` (`test_dcopf_losses.py` requires `ipopt` and `parameterized`, neither installed in `venv-core`).

## Patch Verification & Test Suite Results

All 9 patches passed `git apply --check --whitespace=error`, forward apply, reverse `--check` + reverse apply, and left every clone `DIRTY=0`.

- **`oemof-solph` (`OEMOF-07`)**:
  - New test `test_integral_limit_tsam_weighting`: unpatched `AssertionError: assert np.float64(120.0) == 40.0 ± 4.0e-05`; patched `1 passed, 1 deselected in 0.37s`.
  - `tests/test_constraints/` with `cbc` mapped to `highs` (`cbc` not installed): `6 passed, 1 failed in 0.17s`. The sole failure (`test_storage_level_constraint` at `tests/test_constraints/test_storage_level.py:102`) also fails identically on unpatched `HEAD` with `highs` (solver tie-breaking difference on degenerate optimal flow).
- **`pandapower` (`PP-07`, `PP-08`)**:
  - New tests fail unpatched: `PP-07` (`assert 13 == 11`), `PP-08` (`array([-0.91677813, -0.91677813])`).
  - Baseline `pytest test/estimation/ test/grid_equivalents/`: `271 passed, 2 xfailed, 20 warnings in 60.86s`.
  - Combined patched (`PP-07` + `PP-08`): `273 passed, 2 xfailed, 20 warnings in 67.12s` (0 new failures).
- **`Egret` (`EGRET-05..10`)**:
  - All 6 new unittest files fail unpatched (`returncode=1`) and pass patched (`returncode=0`).
  - Combined patched `egret/model_library/transmission/tests/ --ignore=egret/model_library/transmission/tests/test_baseMVA_scaling.py`: `39 passed in 0.68s` (33 existing + 6 new). (`test_baseMVA_scaling.py` imports `test_unit_commitment.py`, which raises `RuntimeError: No MIP/LP solver found for unit commitment tests`; `test_dcopf.py` requires `parameterized` and `ipopt`.)

## Read-Only GitHub Deduplication Log (`--state all --limit 50`)

- **`oemof/oemof-solph`**:
  - `integral_limit tsam`, `emission_limit tsam`: 0 issues, 0 PRs.
  - `generic_integral_limit`: 0 issues, 6 PRs (`#1375` open docstring-only; others unrelated historical).
  - `tsam_weighting`: 1 issue (`#1376` startup_costs), 3 PRs (`#1378` inspected — `_results.py` variable costs only; `#980`, `#1006` historical).
- **`e2nIEE/pandapower`**:
  - `perform_chi2_test`: 1 issue (`#1451` closed unrelated `LinAlgError`), 1 PR (`#3241` bipolar VSC).
  - `perform_rn_max_test`: 0 issues, 1 PR (`#3241`).
  - `chi2_analysis`: 2 issues (`#1451`, `#1290`), 1 PR (`#3326` open — inspected, adds SE options to `pandapowerNet._options`, does not fix `calculate_voltage_angles -> zero_injection` leak).
  - `remove_bad_data`: 2 issues (`#1451`, `#1290`), 0 PRs.
  - `zero_injection calculate_voltage_angles`: 3 issues (`#2436`, `#1290`, `#768`), 1 PR (`#939`).
  - `ward_generation`, `xward_parameter_no_power`, `ward_parameter_no_power`, `get_equivalent ward` (issues): 0 matches.
  - `ward pz_mw`: 3 issues (`#3402`, `#1919` 3ph, `#3369` `calc_sc`), 1 PR (`#3281` 3ph).
  - `ward equivalent` / `get_equivalent ward` (PRs): `#2282` (multiple ward placement) and `#1678` (tests/tutorials/`retain_original_internal_indices`) inspected and unrelated.
- **`grid-parity-exchange/Egret`**:
  - `declare_eq_contingency_branch_power_ptdf_approx`, `declare_ineq_p_contingency_branch_thermal_bounds`, `calculate_ptdf_factorization`, `mapping_branch_to_idx`, `_calculate_Bd`, `_calculate_pf_constant`, `_calculate_pfl_constant`, `transformer_phase_shift`, `calculate_va_degrees_from_vj_vr`: 0 issues, 0 PRs.
  - `con_set`: 0 issues, 1 PR (`#44`, 7 yr old PTDF implementation).
  - `btheta` / `phase shift sign` / `eq_pf_branch` / `va_from`: PR `#341` inspected (`VirtualPTDFMatrix.calculate_LMP` lazy-mode fix, unrelated); others 0/historical.
- **`pvlib/pvlib-python`**:
  - `scaling wvm dt`: 3 issues (`#3025` open — explicit `dt` ignored on pandas Series), 2 PRs (`#3027` open).
  - `wvm days`, `dt.seconds wvm`: 0 issues, 0 PRs.

## Confirmed Duplicates, Rejected Leads & Clean Audits

- **DUPLICATE — `pandapower` `estimation/results.py:52-73`**: out-of-service shunts/wards/xwards added to `res_bus_est`/`res_shunt_est` and duplicate buses overwritten (`loc[bus] +=`). Independently reproduced, then dropped as duplicate of open PR `#3392` (`Respect in_service and sum per bus for shunts and wards in SE results`).
- **DUPLICATE — `oemof-solph`**:
  - `flows/_shared.py:572-575` (`startup_costs` missing `tsam_weighting`): issue `#1376` / open PR `#1379`.
  - `constraints/investment_limit.py:36-50`: open PR `#1366`.
  - `flows/_investment_flow_block.py:468,487` (`full_load_time_max/min` missing `tsam_weighting`): open PR `#1367` (and `#1370`).
  - `components/_offset_converter.py:504,581`: open PR `#1365`.
- **DUPLICATE — `pandapower` `shortcircuit/currents.py:372,539`**: `ITH_T / baseI[fb]` — issue `#3369` Finding 10.
- **CLEAN / NO NEW HIGH-IMPACT BUGS — `pvlib/pvlib-python`**: audited `snow.py`, `shading.py`, `soiling.py`, `tracking.py`, `albedo.py`, `temperature.py`, `iam.py`, `bifacial/{infinite_sheds,utils,ants2d,loss_models}.py`, `spectrum/{spectrl2,mismatch,irradiance,response}.py`, `inverter.py`, `scaling.py`, `modelchain.py`. Noted minor edge case `pvlib/scaling.py:261-262` (`dt.seconds` drops `dt.days`, raising `OverflowError` on daily-frequency inputs, outside WVM's high-frequency domain; `scaling.wvm` also has open `#3025`/`#3027`).
- **REJECTED**: `oemof-solph` `_shared.py:215-238` (`_min_downtime_constraint`, feasible near horizon end); `pvlib` `temperature.py` inverse pairs & `snow.py:160,169` mutually exclusive branches; `pandapower` `estimation/algorithm/estimator.py` `QCEstimatorOpt` (`drho_dr = 0.001` hack) and `QLEstimatorOpt` (derivative matches cost).

## Upstream Contribution & AI Policies (Quoted Verbatim)

- **`pvlib/pvlib-python` (`AGENTS.md`)**:
  - `"Do not open a pull request unless a member of the pvlib team has invited one in that issue."`
  - `"A human must review everything and post it. Do not open issues or PRs, or post comments, yourself."`
  - `"PR text: the checklist from .github/PULL_REQUEST_TEMPLATE.md, then at most five bullets. Issue comments: at most five lines. No headings."`
  - `".github/PULL_REQUEST_TEMPLATE.md"`: `"[ ] I attest that all AI-generated material has been vetted for accuracy and is in compliance with the pvlib license"`
- **`e2nIEE/pandapower` (`CONTRIBUTING.md`)**: no AI-specific restriction found (`grep` returned 0 hits). Requires `"Do not forget to updated the changelog file with the changes you have done. Add a line directly under the [upcoming release] heading."` and Google-style docstrings.
- **`oemof/oemof-solph` (`CONTRIBUTING.rst`, `.github/PULL_REQUEST_TEMPLATE.md`)**: no AI-specific restriction found (`grep` returned 0 hits). Requires passing tests, optional changelog note (`docs/whatsnew/next_version.rst`, currently `v0-6-8.rst`), and template bullets.
- **`grid-parity-exchange/Egret` (`CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md`)**: no AI-specific restriction found (`grep` returned 0 hits). Requires tests covering the issue and BSD license legal acknowledgement: `"I agree my contributions are submitted under the BSD license."` (from `.github/PULL_REQUEST_TEMPLATE.md`; `CONTRIBUTING.md` uses `"You agree your contributions are submitted under the BSD license (see LICENSE.txt)."`).

## How to Reproduce

```bash
PY=/tmp/rgw_oss_3/flagship-core-deep/venv-core/bin/python
for id in OEMOF-07 PP-07 PP-08 EGRET-05 EGRET-06 EGRET-07 EGRET-08 EGRET-09 EGRET-10; do
  $PY projects/grid-computation/oss-audits-3/flagship-core-deep/repros/${id}_repro.py
done
```
