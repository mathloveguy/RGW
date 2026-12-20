# Wave 6 Deep Audit — Flagship Building, Renewables, Thermal, and Energy-System Libraries (`flagship-buildings-thermal-deep`)

> **Epistemic & Authorization Status**: **AI-authored local audit only.** All bugs, reproductions, patches, and regression tests were produced and executed locally in isolated virtualenvs. **Zero external GitHub issues, PRs, comments, forks, or reactions were opened.** All findings remain local pending human review and explicit owner authorization. Local PR drafts live under gitignored `workspace/agy/oss_3/flagship-bt-deep/pr_drafts/` (`.gitignore:3:/workspace/`).

## 1. Audited Repositories (Pinned Live SHAs & Licenses)

All four repositories were shallow-cloned (`--depth 1`) into `/tmp/rgw_oss_3/flagship-bt-deep/`, verified against live `git ls-remote` refs, and left clean (`DIRTY=0`) after verification.

| Repository | Audited Branch | Pinned SHA (verified via `git ls-remote`) | Version | License | Local Clone |
|---|---|---|---|---|---|
| `NatLabRockies/OCHRE` | `dev` *(repo default `HEAD` is `main @ 0bf05035`; active dev branch is `dev`)* | `92a78e4161eeb26a0a35b96169a37f6f5229a3a0` | `0.9.2` | BSD-3-Clause | `/tmp/rgw_oss_3/flagship-bt-deep/OCHRE` |
| `PyPSA/atlite` | `master` (`HEAD`) | `f9b9e1814e4dc6dcf952f81a60dc81436f6e0308` | `0.0.post1.dev1+gf9b9e1814` | MIT | `/tmp/rgw_oss_3/flagship-bt-deep/atlite` |
| `oemof/tespy` | `dev` (`HEAD`) | `3583c054e15f3e77d05b161c40b455fcc954c16b` | `0.12.4.dev0` | MIT | `/tmp/rgw_oss_3/flagship-bt-deep/tespy` |
| `calliope-project/calliope` | `main` (`HEAD`) | `d871ceeeed7a724ee26b9b1fd45cac3a7e91c3e2` | `0.7.0` | Apache-2.0 | `/tmp/rgw_oss_3/flagship-bt-deep/calliope` |

Strict Batch 1/2 exclusions honored:
- `OCHRE`: skipped `OCHRE-01` (`Equipment.py:203-221`), `OCHRE-02` (`HVAC.py:1192-1227` ideal-capacity lockout), and open PR `#221` (`Battery.py:152` `"Zone Temperture (C)"`, `Envelope.py:445` `ft^2 -> cm^2`, plus `HVAC.py:865` cached `_max_enabled_speed`).
- `atlite`: skipped `ATLITE-01` (`irradiation.py:84-105`), `ATLITE-02` (`orientation.py:273-330`).
- `tespy`: skipped `TESPY-01` (`combustion/engine.py:588-596`), `#1152`, `#1077/#1080`, `pipe.py:543`, closed `#1131`, and closed `#1127`/`#1129`.
- `calliope`: skipped `CALLIOPE-01..04` (`milp.yaml:307,445`, `storage_inter_cluster.yaml`, `highs_backend_model.py:387`), `#914` (`base.yaml:1366` `total_generation` and dependent levelised-cost expressions), and intentional `base.yaml:815,1216`.

## 2. Summary of Verified, Previously Unreported Bugs (11 Total)

| ID | Repo | File & Line | Severity | Root Cause | Measured Impact (Unpatched → Patched) | Patch / Repro |
|---|---|---|---|---|---|---|
| `OCHRE-03` | `OCHRE` | `ochre/Equipment/HVAC.py:598` | High | `make_equivalent_battery_model()` writes `self.capacity_ideal` (thermal W) into `EBM Baseline Power (kW)` instead of `self.capacity_ideal * self.eir / 1000` (cf. line 596 `EBM Max Power (kW)`). | `3000.0 kW` vs `0.9 kW` (**3,333.3×** error next to `Max Power=1.5 kW`) | [`OCHRE-03.patch`](patches/OCHRE-03.patch) / [`OCHRE-03_repro.py`](repros/OCHRE-03_repro.py) |
| `OCHRE-04` | `OCHRE` | `ochre/Equipment/HVAC.py:815-861` | High | `DynamicHVAC.run_two_speed_control()` reads `prev_speed_idx = self.speed_idx` *after* `super().run_thermostat_control()` sets it to `n_speeds` (`2`), so `time_in_speed (0) < min_time_in_speed[1]` overwrites Stage 1 back to Stage 2 on startup from Off (and `Setpoint` `else:` reads mutated `self.speed_idx=2`). | `speed_idx=2 → 1` on turn-on from Off in `Time` (`26.0 °C`), `Time2` (`26.0 °C`), and `Setpoint` (`24.6 °C`, `SP=24`, `DB=1`) | [`OCHRE-04.patch`](patches/OCHRE-04.patch) / [`OCHRE-04_repro.py`](repros/OCHRE-04_repro.py) |
| `OCHRE-05` | `OCHRE` | `ochre/Equipment/HVAC.py:1023, 1081` | High | Dead typo key `"eir_plf"` instead of `"eir_plr"` (read at line 921) silently drops PLF cycling degradation overrides for single-speed `AirConditioner` (`SEER < 13`) and `HeatPumpHeater` (`HSPF >= 7`). | At `T_ext=30 °C`, `PLR=0.2`: AC EIR mult `0.2484 → 0.2792` (**−11.02%**); HP EIR mult `0.3767 → 0.3470` (**+8.57%**) | [`OCHRE-05.patch`](patches/OCHRE-05.patch) / [`OCHRE-05_repro.py`](repros/OCHRE-05_repro.py) |
| `OCHRE-06` | `OCHRE` | `ochre/Equipment/HVAC.py:1214-1215` | High | `ASHPHeater.update_external_control()` `"ER Capacity"` checks/writes `f"{self.end_use} Capacity (W)"` (HP capacity) instead of `f"{self.end_use} ER Capacity (W)"` (declared at line 1139). | Control `{"ER Capacity": 2500.0}`: HP `4000 → 2500 W` while ER stays `10000 W` → HP stays `4000 W`, ER becomes `2500 W` | [`OCHRE-06.patch`](patches/OCHRE-06.patch) / [`OCHRE-06_repro.py`](repros/OCHRE-06_repro.py) |
| `OCHRE-07` | `OCHRE` | `ochre/Equipment/HVAC.py:1226, 1232` | High | `ASHPHeater.parse_duty_cycles()` computes `combo_duty_cycle = 1 - er - hp` (negative when `er + hp > 1`), inflating both components and crashing `assert sum(duty_cycles) == 1`. Exact float `==` also fails on valid pairs like `(0.8, 0.3)`. | `(0.6, 0.7)`: `AssertionError` → `[0.3, 0.3, 0.4, 0.0]`; `(0.8, 0.3)` → `[0.7, 0.1, 0.2, 0.0]` | [`OCHRE-07.patch`](patches/OCHRE-07.patch) / [`OCHRE-07_repro.py`](repros/OCHRE-07_repro.py) |
| `OCHRE-08` | `OCHRE` | `ochre/Equipment/WaterHeater.py:349-352` | High | `ElectricResistanceWaterHeater.run_duty_cycle_control()` in ideal-capacity mode mutates `self.duty_cycle_by_mode` without forwarding a 3-mode `duty_cycles` list to `super()` (always raises `OCHREException`) and fails to clamp `d_upper <= d_er_total` (negative `d_lower`). | `run_duty_cycle_control([0.1])` on cold tank: `OCHREException` → valid non-negative modes summing to `1.0` with `Upper+Lower=0.1` | [`OCHRE-08.patch`](patches/OCHRE-08.patch) / [`OCHRE-08_repro.py`](repros/OCHRE-08_repro.py) |
| `OCHRE-09` | `OCHRE` | `ochre/Models/Envelope.py:491` | Medium-High | `Zone.update_infiltration()` omits `(1 - self.sens_recovery_eff)` in `forced_vent_heat` for balanced HRV/ERV ventilation, breaking reported heat-gain conservation (line 460 applies the factor to `sensible_flow`). | `ACH=0.35`, `vent_cfm=200`, `SRE=0.8`: `forced_vent_heat` `-2278.94 → -455.79 W` (**5.0×**); sum `-3687.34 → -1864.19 W` (**+97.8%** conservation error fixed) | [`OCHRE-09.patch`](patches/OCHRE-09.patch) / [`OCHRE-09_repro.py`](repros/OCHRE-09_repro.py) |
| `ATLITE-03` | `atlite` | `atlite/convert.py:1878-1890` | High | `convert_line_rating()` passes horizontal `ds["influx_direct"]` (`fdir`, W/m²) directly as normal solar irradiance in IEEE Std 738 Eq. (8) `qs = alpha * Q * A * sin(Phi_s)` instead of `influx_direct / sin(solar_altitude)` (masked by `solar_altitude=pi/2` in `test_ieee_sample_case`). | Fixed `DNI=1027 W/m²`, E–W line, south sun: `alt=60°` `+16.03 A (+1.57%)`, `45°` `+34.73 A (+3.40%)`, `30°` `+58.61 A (+5.74%, qs 2.00× low)`, `15°` `+85.78 A (+8.40%, qs 3.86× low)` → `+0.00 A` across all elevations | [`ATLITE-03.patch`](patches/ATLITE-03.patch) / [`ATLITE-03_repro.py`](repros/ATLITE-03_repro.py) |
| `TESPY-02` | `tespy` | `src/tespy/components/heat_exchangers/base.py:1240` | High | `HeatExchanger.entropy_balance()` reads `self.get_attr(f"pr{i + 1}").val` instead of `.val_SI`. With `nw.units.set_defaults(ratio="%")`, `pr.val=90.0` instead of `0.90`. | Water HX (`pr1=pr2=90%`): `S_irr1` `1.0706` (**7.64×**) → `0.1401 W/K`; `S_irr2` `-0.8526` (**negative**) → `0.1175 W/K` | [`TESPY-02.patch`](patches/TESPY-02.patch) / [`TESPY-02_repro.py`](repros/TESPY-02_repro.py) |
| `TESPY-03` | `tespy` | `src/tespy/components/combustion/engine.py:1049, 1074, 1083-1084` | High | `CombustionEngine.entropy_balance()` has three errors: (1) `pr{i+1}.val` instead of `.val_SI`; (2) sign-inverted `P_irr_i = (1 / eta_mech - 1) * P` (negative since `P < 0`; docstring `:967,:1021` requires `(1 - 1 / eta_mech) * P`); (3) sign-inverted `S_Q{1,2}irr = S_Q{1,2}2 - S_Q{1,2}1` (should be `+` since `Q1, Q2 < 0`). | `P_irr_i` `-69,751.22 → +69,751.22 W`; `S_Q1irr` `963.44 → 216.56 W/K` (**4.45×**); `S_Q2irr` `698.63 → 137.71 W/K` (**5.07×**); Second Law balance error **`+1307.80 W/K (+81.1%) → -2.27e-13 W/K`**; `ratio='%'` `S_irr1` `3.6636 → 4.5738 W/K` | [`TESPY-03.patch`](patches/TESPY-03.patch) / [`TESPY-03_repro.py`](repros/TESPY-03_repro.py) |
| `CALLIOPE-05` | `calliope` | `src/calliope/math/base.yaml:1431` | High | `total_curtailment` omits `* timestep_weights` in both numerator and denominator (compare `systemwide_capacity_factor` at `base.yaml:1354-1355`). | 4-hour weighted test (`w=[10,10,1,1]`, `sumax=[10,10,2,2]`, `su=[5,5,2,2]`): `0.416667 → 0.490196` (**−7.35 pp** error resolved) | [`CALLIOPE-05.patch`](patches/CALLIOPE-05.patch) / [`CALLIOPE-05_repro.py`](repros/CALLIOPE-05_repro.py) |

Note on `OCHRE-04` and `OCHRE-09` patch disjointness from open PR `#221`:
- `OCHRE-04.patch` edits `HVAC.py:815-860` (last context line `862`), strictly disjoint from PR `#221`'s edit at `HVAC.py:865`.
- `OCHRE-09.patch` edits `Envelope.py:491`, strictly disjoint from PR `#221`'s edit at `Envelope.py:445`.

Note on `ATLITE-03` design caveat for human reviewer:
- The patch guards `sin(altitude) <= sin(1°)` (matching `atlite/pv/irradiation.py:163,383`) and uses `xr.where` for `xr.DataArray` (preserving Dask laziness/coords) and `np.where` for scalar/dict inputs. It does not clip `Q_normal` to the solar constant (`~1367 W/m²`), add diffuse irradiance, or modify stale docstring item 3 (`convert.py:1809`); a human reviewer should weigh those choices before submission.

## 3. Verification Matrix

| Repo / Patches | `git apply --check --whitespace=error` | Standalone Repro (unpatched → patched) | New Regression Test (unpatched → patched) | Upstream Pytest Suite (patched HEAD) | Clone State |
|---|---|---|---|---|---|
| `OCHRE` (`OCHRE-03..09`, 7 disjoint patches) | All 7 individual OK; sequential forward & reverse OK | 7/7 `EXIT=1` → 7/7 `EXIT=0` | `OCHRE-03` 1 fail, `OCHRE-04` 3 fail, `OCHRE-05` 1 fail, `OCHRE-06` 1 fail, `OCHRE-07` 2 fail, `OCHRE-08` 1 fail, `OCHRE-09` 1 fail → all pass | `test/test_equipment/test_hvac*.py test/test_equipment/test_waterheater*.py test/test_models/test_envelope*.py`: **`88 passed, 1 skipped in 2.52s`** | `DIRTY=0` |
| `atlite` (`ATLITE-03`) | Individual OK; reverse OK | `EXIT=1` → `EXIT=0` | `4 failed, 12 deselected` → pass | `test/test_dynamic_line_rating.py`: **`16 passed, 9 warnings in 10.71s`** | `DIRTY=0` |
| `tespy` (`TESPY-02, 03`) | Both individual OK; sequential forward & reverse OK | 2/2 `EXIT=1` → 2/2 `EXIT=0` | `TESPY-02` 1 fail, `TESPY-03` 1 fail → both pass | `test_entropy_analysis.py test_combustion_entropy.py test_heat_exchangers.py test_combustion.py -k "not test_CombustionChamberNO"`: **`87 passed, 3 skipped [REFPROP], 1 deselected [optional pyromat] in 5.37s`** | `DIRTY=0` |
| `calliope` (`CALLIOPE-05`) | Individual OK; reverse OK | `EXIT=1` → `EXIT=0` | `1 failed, 4 warnings` → pass | `-o addopts="" tests/test_total_curtailment_weights.py tests/model_test.py tests/example_models/example_models_test.py`: **`74 passed, 28 skipped`**; 20 failed + 66 errors all traced to missing optional `cbc` executable (`86` occurrences of `No executable found for solver 'cbc'`, causing 1 indirect `test_spores_break_on_infeasible` `DID NOT WARN`) | `DIRTY=0` |

Disk usage: `/tmp/rgw_oss_3/flagship-bt-deep` = `2.3G` (4 clean clones + 4 lean `uv --no-cache` Python 3.12 virtualenvs, `pyarrow<20` in `venv-ochre`, `highspy==1.15.1` in `venv-calliope`, no `eccodeslib` in `venv-atlite`).

## 4. Read-Only GitHub Deduplication Log

All searches used read-only `gh issue list` / `gh pr list --state all --limit 50` (no external mutations).

- **`NatLabRockies/OCHRE`**:
  - `"EBM Baseline"`: 0 issues, 0 PRs.
  - `"run_two_speed_control"`: 0 issues, 0 PRs.
  - `"eir_plf"`: 0 issues, 0 PRs.
  - `"ER Capacity"`: 2 issues (`#126` memory optimization, `#127` strip-heat cutout temperature — inspected directly, unrelated), 2 PRs (`#106` merged `"New controls"`, `#207` ruff formatting).
  - `"parse_duty_cycles OR combo_duty_cycle OR er_duty_cycle"`: 0 issues, 0 PRs.
  - `"d_lower"`: 0 issues, 0 PRs.
  - `"forced_vent_heat"`: 0 issues, 0 PRs.
  - Broadened `"HRV OR ERV OR heat recovery OR two speed OR stage 1 OR PLF OR part load"` / PR `"HRV OR ERV OR two speed OR eir OR duty cycle"`: 7 issues (`#1, #4, #99, #101, #114, #139, #191`), 5 PRs (`#106, #140, #159, #205, #206`) — none report `OCHRE-03..09`.
  - Open PR `#221` inspected directly via `gh pr diff 221`: fixes `Battery.py:152` `"Zone Temperture (C)"`, `Envelope.py:445` `ft^2 -> cm^2`, and caches `_max_enabled_speed` at `HVAC.py:865` — zero overlap with `OCHRE-03..09`.
- **`PyPSA/atlite`**:
  - `"convert_line_rating OR influx_direct"`: 4 issues (`#62, #315, #355, #509`), 5 PRs (`#20, #77, #205, #492, #504`).
  - Broadened `"line rating OR solar OR irradiance OR IEEE"` / PR `"line rating OR dynamic line OR solar"`: 38 PRs incl. `#206` & `#207` (inspected directly via `gh pr diff 206` / `gh pr view 207`: `#206` added `sin(Phi_s)` 3D conductor incidence angle while leaving horizontal `Q = ds["influx_direct"]` unchanged; `#207` only fixed dict input keys).
  - `"return_capacity"`: 3 issues (`#81, #324, #489`), 2 PRs (`#20, #473`).
- **`oemof/tespy`**:
  - `"entropy_balance"`: 0 issues, 0 PRs.
  - `"P_irr_i OR eta_mech OR T_v_inner"` / PR `"eta_mech OR T_v_inner OR entropy"`: 0 issues, 5 PRs (`#13, #172, #215, #318, #1129`; `#1129` inspected directly: fixed `#1127` incompressible wrapper entropy, unrelated).
- **`calliope-project/calliope`**:
  - `"total_curtailment"`: 0 issues, 0 PRs.
  - `"curtailment"`: 7 issues (`#212, #268, #277, #295, #638, #767, #914`), 2 PRs (`#150, #839`). Inspected `#914` and `#295` directly: `#914` concerns `total_generation` (`flow_out + flow_export * timestep_weights`) and levelised cost (excluded; never mentions `total_curtailment`); `#295` is the old feature request to add curtailment postprocessing.
  - `"timestep_weights"`: 5 issues (`#637, #781, #826, #831, #914`), 0 PRs (`#826` inspected directly: cluster reindex mismatch in `time.py`, closed/already fixed).

## 5. Dropped, Minor, and Verified-Clean Leads (Prevents Duplicate Work)

- **Dropped (already in open `OCHRE` PR `#221`)**: `ochre/Equipment/Battery.py:152` (`"Zone Temperture (C)"` typo) and `ochre/Models/Envelope.py:445` (`convert(area, "ft^2", "cm^2")` 10.764× error).
- **Verified non-bugs (do not report)**:
  - `atlite/pv/solar_panel_model.py`: `solarpanel/*.yaml` values are already in Kelvin (`r_tmod: 298`, `Tstd: 298`, `Tamb: 293`, `NOCT: 318`).
  - `atlite/datasets/era5.py:155`: shear exponent formula is algebraically exact.
  - `atlite/hydro.py:265-268`: code computes `m * m^2 = m^3` correctly (comment *"multiplied by 1000"* is stale).
  - `atlite/pv/irradiation.py:140-159`: low-elevation `R_b` spike is masked by `altitude_threshold=1.0` at line 383.
  - `tespy/src/tespy/components/combustion/engine.py:1043, 1074`: `T_v_inner` and `eta_mech` are `ConfigParameter` (`data_containers.py:1007`), which has no unit scaling or `.val_SI`.
  - `tespy`: verified clean/exact equations in `ntu.py`, `sectioned.py`, `turbocompressor.py`, `polynomial_compressor_with_cooling.py`, `water_electrolyzer.py`, `fuel_cell.py`, `combustion/base.py`, `pipe.py:448-489`, `mixtures.py`, `solutions/{libr_water,nh3_water}.py`, `wrappers/incompressible.py`, `heat_exchangers/base.py:1266` (docstring `:1226` typo only), and `valve.py` / `merge.py` / `simple.py` / `turbomachinery/base.py` / `displacementmachinery/base.py` `entropy_balance()`.
  - `calliope`: `base.yaml:1392-1404` `unmet_sum` is exact because `unused_supply <= 0`; `milp.yaml:352` is exact.
- **Minor / non-silent API or doc observations (not patched in Wave 6)**:
  - `atlite/convert.py:1671` (`runoff`): `if "return_capacity" in params:` triggers tuple indexing even when `return_capacity=False` with `smooth=True`.
  - `atlite/datasets/glofas.py:306`: ignores `data_format="grib2"` and hardcodes `"netcdf"`; lines 246–251 send a month×day Cartesian product when `monthly_requests=False`.
  - `calliope/src/calliope/backend/helper_functions.py:822` vs `:870` (`SumNextN`): LaTeX math string shows `N+1` terms while `slice(i, i + int(N))` sums `N` terms.
  - `ochre/Equipment/EV.py:350`: potential `ZeroDivisionError` if `max_power_ctrl == 0` in `Remaining Charge Time (min)` lambda.

## 6. Upstream Contributing & AI Policies

### `PyPSA/atlite` — `docs/contributing/ai.md` (PR `#567`, CC-BY-4.0, quoted verbatim)
> # AI-based Contributions
>
> We do not impose general restrictions on the use of AI for external contributions.
> But we require that all contributions, whether AI-assisted or not, adhere to the same standards of quality, relevance, and maintainability.
> This boils down to:
>
> 1. PR and issue descriptions must be written by you; do not post unedited and verbose AI-generated content.
> 2. Review, understand and test the content and quality of your contribution, especially if you used AI.
> 3. Keep the code simple. AI tools often produce verbose or over-engineered code. Review and trim it back before submitting.
> 4. Before you submit large contributions, coordinate with the maintainers in issues to ensure they align with the project's goals.
> 5. Minimize the review burden on us by keeping your contributions focused, don't solve multiple issues in one PR.
>
> !!! warning
>
>     Fully automated agentic submissions are not appropriate! Issues or pull requests generated end-to-end by automated tools, without meaningful human review or intent, are not appropriate and will be closed without review.
>
> We will close AI-based contributions without further review and mark AI-generated comments as spam.
>
> Repeated violations may result in a temporary or permanent ban of accounts from contributing to the project.
>
> Why? Because the atlite project has limited maintainer capacity, so their time budget should be respected.

### Other Three Repositories
- **`NatLabRockies/OCHRE`**: No `CONTRIBUTING.md` or explicit AI policy file found in repo root/top 3 levels; active PRs target `dev`.
- **`oemof/tespy`**: `CONTRIBUTING.md` points to `docs/community/contribute.rst` — PRs target `dev`, follow PEP8/numpydoc, add tests and `docs/whats_new/*` entry; no explicit AI ban found.
- **`calliope-project/calliope`**: `CONTRIBUTING.md` points to `docs/contributing.md` — PRs target `main`, use `ruff`/Google docstrings, tests, and `CHANGELOG.md`; no explicit AI ban, but `docs/contributing.md:225` states: *"Note that by contributing to Calliope, e.g., through opening a pull request or submitting a patch, you represent that your contributions are your own original work and that you have the right to license them, and you agree that your contributions are licensed under the Apache 2.0 license."*

## 7. Quick Reproduction Commands

```bash
# Unpatched HEAD (each exits 1)
V=/tmp/rgw_oss_3/flagship-bt-deep
R=projects/grid-computation/oss-audits-3/flagship-buildings-thermal-deep/repros
for id in OCHRE-03 OCHRE-04 OCHRE-05 OCHRE-06 OCHRE-07 OCHRE-08 OCHRE-09; do
  "$V/venv-ochre/bin/python" "$R/${id}_repro.py"
done
"$V/venv-atlite/bin/python"   "$R/ATLITE-03_repro.py"
"$V/venv-tespy/bin/python"    "$R/TESPY-02_repro.py"
"$V/venv-tespy/bin/python"    "$R/TESPY-03_repro.py"
"$V/venv-calliope/bin/python" "$R/CALLIOPE-05_repro.py"
```

## 8. Deliverables
- Report: `projects/grid-computation/oss-audits-3/flagship-buildings-thermal-deep/README.md`
- Patches (11): `projects/grid-computation/oss-audits-3/flagship-buildings-thermal-deep/patches/{OCHRE-03,OCHRE-04,OCHRE-05,OCHRE-06,OCHRE-07,OCHRE-08,OCHRE-09,ATLITE-03,TESPY-02,TESPY-03,CALLIOPE-05}.patch`
- Reproducers (11): `projects/grid-computation/oss-audits-3/flagship-buildings-thermal-deep/repros/*_repro.py`
- Local gitignored PR drafts (11): `workspace/agy/oss_3/flagship-bt-deep/pr_drafts/*.md`
