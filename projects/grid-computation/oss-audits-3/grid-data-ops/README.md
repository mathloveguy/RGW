# Wave 2 Audit: `grid-data-ops` (`Egret`, `switch`, `otoole`, `gridstatus`)

> **Epistemic Status**: AI-authored local code audit executed in isolated Python `3.12.16` virtualenvs under `/tmp/rgw_oss_3/grid-data-ops/`. All 14 findings below are reproduced locally (`exit 1` unpatched / `exit 0` patched) with minimal disjoint git patches and upstream-style pytest regression tests (`fail` unpatched / `pass` patched). **Zero external GitHub actions** (no issues, PRs, comments, forks, or reactions) have been taken; all PR drafts live locally under gitignored `workspace/agy/oss_3/grid-data-ops/pr_drafts/`. This is *not* maintainer confirmation, merged upstream code, independent expert review, or realized emissions reduction.

## Audited Repositories, Pinned SHAs, Licenses, and Submission Policies

| Repository | Branch | Pinned `HEAD` SHA | Version | License (checked in repo) | `CONTRIBUTING*` / AI Policy |
|---|---|---|---|---|---|
| `grid-parity-exchange/Egret` | `main` | `c2a3c638c441cd3b1b5c49be37f00130ed1661dd` | `0.6.3.dev0` | BSD-3-Clause ("Revised BSD License" in `LICENSE.txt`; GitHub SPDX `NOASSERTION`) | `CONTRIBUTING.md` present (BSD contribution disclaimer; no AI ban) |
| `switch-model/switch` | `master` | `239d62cbe9baeec3bb05e56487241bdea60740af` | `2.0.9.post0` | Apache-2.0 (`LICENSE`; GitHub SPDX `NOASSERTION`) | No `CONTRIBUTING*` file in repo root |
| `OSeMOSYS/otoole` | `master` | `4142997d99478101e172fb91c2d7b4ebcabe9ced` | `1.1.5` | MIT (`LICENSE.txt` / `setup.cfg`) | `CONTRIBUTING.rst` present (standard fork/PR + tox/pre-commit guide; no AI ban) |
| `gridstatus/gridstatus` | `main` | `dd84c02186b03dadf8473e879cb347badc663a6a` | `0.37.0` | BSD-3-Clause | `CONTRIBUTING.md` present (no AI ban) |

All clones were shallow (`--depth 1`) and verified clean (`dirty=0`) after verification. Total `/tmp/rgw_oss_3/grid-data-ops/` footprint (`du -sh`): `~619M` (`venv-pyomo` `236M`, `venv-gridstatus` `218M`, `venv-otoole` `121M`, 4 repos `~44M`: `Egret` `18M`, `gridstatus` `15M`, `switch` `6.9M`, `otoole` `4.1M`; plus `36K` `build_and_verify.py`).

## Verified Unreported Bugs (14 Total)

| ID | Repo | File:Line | Bug Summary | Quantified Distortion / Failure | Patch | Repro |
|---|---|---|---|---|---|---|
| `egret_01` | `Egret` | `egret/model_library/unit_commitment/startup_costs.py:208,217` | `MLR_startup_costs` with `garver_2bin_vars` omits `if t >= next_lag:` guard and misspells `linear_coefs.apppend(-1.)` | `KeyError` on negative time index (`t < next_lag`) and `AttributeError: 'list' object has no attribute 'apppend'` (`t > next_lag`) | [`egret_01.patch`](patches/egret_01.patch) | [`egret_01_repro.py`](repros/egret_01_repro.py) |
| `egret_02` | `Egret` | `egret/model_library/unit_commitment/ramping_limits.py:211` | `damcikurt_ramping_2period` (`two_period_ramp_up_rule`) references `m.UnitStart[g, i]` instead of `m.UnitStart[g, t+i]` (cf. line 222 `UnitStop[g, t+i]`) | For `t=3, j=2`, inspects `UnitStart[1, 2]` instead of `[4, 5]`; with `SU=320, Pmin=150, RU=60`, restricts `t=5` max power above `Pmin` from `230 MW` to `120 MW` (`110 MW` error) when `UnitStart[1]=UnitStart[2]=0` | [`egret_02.patch`](patches/egret_02.patch) | [`egret_02_repro.py`](repros/egret_02_repro.py) |
| `egret_03` | `Egret` | `egret/model_library/unit_commitment/startup_costs.py:742,757,831` | `pochet_wolsey_startup_costs` leaves `UnitOnT0State` unscaled by `TimePeriodLengthHours` and compares `t - tp` (periods) against unscaled `StartupLags` (hours) instead of `ScaledStartupLags` | At 30-min resolution (`lags=[0.5, 1.5] h` = `[1, 3]` periods, `initial_status=-1 h`): `ShutdownTimePeriods[0]=0` instead of `-1`; at `t=4`, arc `(2, 4)` (1.0 h off < 1.5 h) misses hot-start discount (`$500` vs `$100`, **5x startup cost distortion**) | [`egret_03.patch`](patches/egret_03.patch) | [`egret_03_repro.py`](repros/egret_03_repro.py) |
| `egret_04` | `Egret` | `egret/model_library/unit_commitment/production_costs.py:213,252` | `KOW_production_costs_super_tight` returns `m.PowerGenerationPiecewisePoints[g,t][i] <= 0.` instead of `m.PiecewiseProduction[g,t,i] <= 0.` when `RU == 0` or `RD == 0` | Pyomo `ValueError` crash on `i=0` (`0.0 <= 0.0` resolves to `True`); infeasible numeric constraint on `i >= 1` | [`egret_04.patch`](patches/egret_04.patch) | [`egret_04_repro.py`](repros/egret_04_repro.py) |
| `switch_01` | `switch` | `switch_model/energy_sources/fuel_costs/markets.py:507-508` | `_load_simple_cost_data` loop `for z, rfm in ...: if z == z` shadows outer load zone `z` | Unconditionally raises `ValueError` rejecting `fuel_cost.csv` for `ZoneB` whenever any other zone (`ZoneA`) uses an RFM for the same fuel | [`switch_01.patch`](patches/switch_01.patch) | [`switch_01_repro.py`](repros/switch_01_repro.py) |
| `switch_02` | `switch` | `switch_model/generators/extensions/hydro_system.py:317-321` | `Set_res_initial_vol_If_Setting_res_final_vol` compares indexed Pyomo `Param` objects directly to `float("inf")` instead of indexing `[r, ts]` | Check always evaluates to `True`, silently allowing `res_final_vol=0.072` with `res_initial_vol=inf` (unconstrained initial water volume) | [`switch_02.patch`](patches/switch_02.patch) | [`switch_02_repro.py`](repros/switch_02_repro.py) |
| `switch_03` | `switch` | `switch_model/balancing/operating_reserves/spinning_reserves.py:349,378` | Both `Hawaii` and `3+5` reserve rules fall back to stale parameter name `m.lz_demand_mw` instead of `m.zone_demand_mw` when `local_td` is absent | `AttributeError: 'SwitchAbstractModel' object has no attribute 'lz_demand_mw'` during model construction | [`switch_03.patch`](patches/switch_03.patch) | [`switch_03_repro.py`](repros/switch_03_repro.py) |
| `switch_04` | `switch` | `switch_model/policies/rps_simple.py:170` | `post_solve` exports `total_demand_in_period(m, p)` (MWh) without `/ 1000` under `TotalSalesInPeriodGWh` (lines 163-165 divide by `1000`) | **1000x unit distortion** in `rps_energy.csv` (`2000.0` instead of `2.0` GWh for 2000 MWh demand) | [`switch_04.patch`](patches/switch_04.patch) | [`switch_04_repro.py`](repros/switch_04_repro.py) |
| `otoole_01` | `otoole` | `src/otoole/results/result_package.py:1129` | `capital_recovery_factor` broadcasts `REGION`-indexed `values` via `crf[:] = values` onto `(REGION, TECHNOLOGY)` DataFrame | `ValueError: setting an array element with a sequence.` for any multi-region, multi-technology model falling back to `DiscountRate` (`len(R) >= 2, len(T) >= 2`) | [`otoole_01.patch`](patches/otoole_01.patch) | [`otoole_01_repro.py`](repros/otoole_01_repro.py) |
| `otoole_02` | `otoole` | `src/otoole/results/result_package.py:1219` | `discount_factor` assigns `discount_rate["YEAR"] = ...` directly on caller's DataFrame | Mutates `DiscountRate` in place (`['VALUE']` -> `['VALUE', 'YEAR']`), polluting `ResultsPackage._package` | [`otoole_02.patch`](patches/otoole_02.patch) | [`otoole_02_repro.py`](repros/otoole_02_repro.py) |
| `otoole_03` | `otoole` | `src/otoole/write_strategies.py:75-88` | `WriteExcel._form_parameter_template` mutates `self.user_config[parameter_name]["indices"]` in place (`remove("YEAR")` / `extend(...)`) | Permanently corrupts shared schema dict: 1st call per parameter yields `['REGION', 'TECHNOLOGY', 2020, 2021]` and `['REGION', 'TECHNOLOGY', 'VALUE']`; a 2nd call appends `'VALUE'` again (`['REGION', 'TECHNOLOGY', 2020, 2021, 'VALUE']`, `['REGION', 'TECHNOLOGY', 'VALUE', 'VALUE']`) | [`otoole_03.patch`](patches/otoole_03.patch) | [`otoole_03_repro.py`](repros/otoole_03_repro.py) |
| `gridstatus_01` | `gridstatus` | `gridstatus/ercot.py:1180-1184` | `Ercot._process_post_settlements_load_data` passes `ambiguous=True, nonexistent="shift_forward"` to `.dt.tz_convert(...)` | `TypeError: DatetimeIndex.tz_convert() got an unexpected keyword argument 'ambiguous'` for any tz-aware `Interval End` | [`gridstatus_01.patch`](patches/gridstatus_01.patch) | [`gridstatus_01_repro.py`](repros/gridstatus_01_repro.py) |
| `gridstatus_02` | `gridstatus` | `gridstatus/ercot.py:1208-1246` | `_process_post_settlements_load_data` strips `" DST"`, localizes both repeated `02:00` rows to CST (`01:00-06:00`), then shifts `duplicate_indices[1]` (CST) instead of `duplicate_indices[0]` (CDT) | Silently swaps the two repeated 1-2 AM hourly load values on DST fall-back days (`[800, 2400, 1600, 3200]` instead of `[800, 1600, 2400, 3200]`) | [`gridstatus_02.patch`](patches/gridstatus_02.patch) | [`gridstatus_02_repro.py`](repros/gridstatus_02_repro.py) |
| `gridstatus_03` | `gridstatus` | `gridstatus/caiso/caiso.py:671-675` | `CAISO._parse_rtm_forecast_7day_csv` hardcodes `ambiguous=True` unconditionally | On DST fall-back days, collapses repeated `01:xx` timestamps onto PDT (`-07:00`), producing duplicate `Interval End` timestamps (3 in minimal repro; 12 in a full 5-min hour) and losing the PST hour | [`gridstatus_03.patch`](patches/gridstatus_03.patch) | [`gridstatus_03_repro.py`](repros/gridstatus_03_repro.py) |

## Verification Summary

All 14 patches pass `git apply --check` individually and **combined per repo** (completely disjoint hunks). Every new regression pytest fails unpatched and passes patched; every standalone repro exits `1` unpatched and `0` patched.

| Repo | Environment | Combined Patched Suite Result | Notes |
|---|---|---|---|
| `Egret` | `venv-pyomo` (`Pyomo 6.9.1`, `highspy 1.15.1`) | `15 passed in 0.56s` (`egret/data/tests` + 4 new tests) | `egret/models/tests/test_unit_commitment.py` requires `cbc`/`glpk`/`gurobi` (not installed in lean venv). Note: `egret_02.patch` preserves an existing trailing space from upstream line 211 (`git apply` whitespace warning only). |
| `switch` | `venv-pyomo` (`Pyomo 6.9.1`, `highspy 1.15.1`) | `9 passed, 1 warning in 0.33s` (`utilities_test.py`, `upgrade_test.py` + 4 new tests) | Full `examples_test.py` skipped (expects `cbc`/`glpk`). |
| `otoole` | `venv-otoole` (`pandas 3.1.2`, `pytest 9.2.0`) | `17 failed, 238 passed, 1 skipped in 6.01s` (`pytest -o addopts=""`) | Run with `-o addopts=""` because `setup.cfg` sets `--cov --cov-report` (omitted from lean `venv-otoole`). Baseline unpatched: `17 failed, 235 passed, 1 skipped in 6.45s` (+3 new passing tests, **0 new regressions**; baseline failures are CLI PATH / `TestReadGlpk` fixtures). |
| `gridstatus` | `venv-gridstatus` (`pandas 2.3.3`, `pytz 2026.6`) | `18 passed, 15 warnings in 0.06s` (3 new tests + `test_base.py`, `test_logger.py`, `test_version.py`, `test_public_certificates.py`) | `test_utils.py` and `test_decorators.py` require `time_machine` (not installed in lean offline venv); network/VCR tests intentionally skipped. |

## Duplicate Check Log (Read-Only `gh`)

All searches used `--state all --limit 50` on both `gh issue list` and `gh pr list`:

- **`grid-parity-exchange/Egret`**:
  - `apppend`, `MLR_startup_costs`, `garver_2bin`, `delta_ineq` -> 0 issues, 0 PRs.
  - `damcikurt_ramping_2period`, `two_period`, `ramp_up` -> 0 issues, 0 PRs.
  - `pochet_wolsey`, `StartupLags` -> 0 issues; 1 unrelated PR (`#143`, 2020 UC build-time optimization).
  - `KOW_production_costs_super_tight` -> Issue `#313` (inspected: different sign-order bug in `generation_limits.py:305-306`), 0 PRs.
- **`switch-model/switch`**:
  - `fuel_cost`, `ZONE_RFMS` -> 0 issues; PR `#40` (2016 feature, unrelated).
  - `res_initial_vol`, `res_final_vol`, `hydro_system` -> 0 issues; PRs `#52/#61/#69/#114/#117/#148` (module history / 2.0.9 release, none report bypassed `BuildCheck`).
  - `lz_demand_mw`, `spinning_reserves`, `Hawaii` -> PRs `#85/#86/#89/#93/#120` (inspected `#89`/`#120`: reserve feature PRs; stale `lz_demand_mw` fallback unreported).
  - `TotalSalesInPeriodGWh`, `GWh`, `rps_simple` -> 0 issues; PR `#84` (2017 dispatch sets, unrelated).
- **`OSeMOSYS/otoole`**:
  - `capital_recovery_factor`, `DiscountRateIdv` -> Issues `#117/#197/#217/#220/#228` and PRs `#213/#234/#236` (inspected `#217/#220/#234/#236`: empty DataFrame / missing `DiscountRateIdv` fallback / `pva` input choice; none report `crf[:] = values` multi-region broadcast crash).
  - `discount_factor`, `result_package` -> Issue `#242` / PR `#243` (inspected: multi-region `discount_factor` fix that *introduced* the in-place mutation at line 1219).
  - `_form_parameter_template`, `user_config`, `WriteExcel` -> Issues `#67/#73/#128/#153/#155/#214`, PRs `#134/#136/#140/#172` (none report in-place mutation of `user_config[...]["indices"]`).
  - Also inspected Issue `#245` (HiGHS `.sol` naming) and PR `#246` (GraphViz fuel labels) — unrelated.
- **`gridstatus/gridstatus`**:
  - `tz_convert`, `_process_post_settlements_load_data`, `post_settlements` -> 0 matches for post-settlements; unrelated `#14/#96/#163/#166` and PRs `#13/#555/#601/#842/#1017`.
  - `DST ERCOT load`, `02:00 DST` -> PR `#658` (inspected: introduced `get_hourly_load_post_settlements`; reviewer noted "once the DST issue is worked out"; no follow-up reports the `duplicate_indices[1]` swap).
  - `rtm_forecast_7day`, `seven-day resource adequacy` -> PR `#826` (inspected: introduced `_parse_rtm_forecast_7day_csv`; no unit test for DST fall-back).

## Rejected, Clean, and Additional Unpatched Findings

- **Rejected lead (`switch` `spinning_reserves_advanced.py:140-144`)**: Suspected `GenFixedContingency` `initialize=lambda m: m.options.fixed_contingency` would raise `TypeError` for missing `(b, t)` arguments. Live test proved Pyomo 6.9.1 accepts 1-arg constant initializers (`7 entries = 50.0`, exit `0`); dropped.
- **Clean checks**: `Egret/egret/model_library/transmission/tx_calc.py:50-119` (`calculate_y_matrix` transformer pi-model signs checked algebraically); `gridstatus/gridstatus/epa/epa.py:34-53,290-334` (`_standard_offset` intentionally uses PUDL Jan 2011 standard time); `gridstatus/gridstatus/miso.py:2011-2017` (uses fixed `EST` UTC-5, no DST); `gridstatus/gridstatus/caiso/daily_energy_storage.py:182-189` (`wall_clock_interval_starts` handles DST cleanly).
- **Additional minor unpatched findings (not patched to stay focused)**:
  - `switch`: `switch_model/hawaii/hi_spinning_reserves.py:83` also uses stale `m.lz_demand_mw`; `switch_model/generators/extensions/hydro_system.py:535` has `"mod.wnode_constant_inflow"` / `"mod.wnode_constant_consumption"` prefix typo in `optional_params`; `switch_model/balancing/operating_reserves/spinning_reserves_advanced.py:717` has trailing `]` typo in `optional_params=["gen_reserve_type_max_share]"]`; `switch_model/balancing/unserved_load.py:16` references stale dependency `"switch_model.balancing.load_areas"`; `switch_model/generators/core/commit/discrete.py:18` references stale `"switch_model.operations.unitcommit"`.
  - `otoole`: `src/otoole/validate.py:84-86` passes `schema["name"]` as a second `ValueError` arg instead of `.format(...)`.
  - `Egret`: `egret/model_library/unit_commitment/ramping_limits.py:495-496` has duplicate dict key `'status_vars': None` overwritten on line 496.
  - `gridstatus`: unassigned `utils.move_cols_to_front(...)` calls (column order only) in `nyiso.py:284`, `ercot_api/ercot_api.py:557,670,830,976,1058`, `ieso.py:3453,4218,4296`, and `spp.py:766,1047,1085`; dead `pd.concat(all_queues)` in `utils.py:412`; `ercot.py:6300` handles 25-hour fall-back days cleanly (verified `[00:00-05:00, 01:00-05:00, 01:00-06:00, 02:00-06:00, ...]`).

## Local Reproduction Commands

```bash
ROOT=/tmp/rgw_oss_3/grid-data-ops
REPROS="$PWD/projects/grid-computation/oss-audits-3/grid-data-ops/repros"
PATCHES="$PWD/projects/grid-computation/oss-audits-3/grid-data-ops/patches"

# Egret & switch (venv-pyomo)
for id in egret_01 egret_02 egret_03 egret_04 switch_01 switch_02 switch_03 switch_04; do
  "$ROOT/venv-pyomo/bin/python" "$REPROS/${id}_repro.py"
done

# otoole (venv-otoole)
for id in otoole_01 otoole_02 otoole_03; do
  "$ROOT/venv-otoole/bin/python" "$REPROS/${id}_repro.py"
done

# gridstatus (venv-gridstatus)
for id in gridstatus_01 gridstatus_02 gridstatus_03; do
  "$ROOT/venv-gridstatus/bin/python" "$REPROS/${id}_repro.py"
done
```
