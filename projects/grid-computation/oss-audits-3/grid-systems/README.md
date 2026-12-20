# Open-Source Grid & Energy-System Audit 3 — `grid-systems`

> **Epistemic Status**: AI-authored local source-code audit verified in isolated local Python 3.12 virtualenvs (`highspy==1.15.1` for FINE/dhnx/urbs; `highspy<1.13` for VeraGrid). **Zero external GitHub actions** were taken (no issues, PRs, comments, forks, or reactions); all GitHub lookups were read-only (`gh issue list`, `gh pr list`, `gh issue view`, `gh pr view`, `gh api`). All findings, reproducers, and patches are local artifacts pending owner review and authorization — not maintainer reproductions, merged fixes, or realized emissions reductions.

## 1. Audited Repositories & Pinned Targets

All clones are clean shallow `--depth 1` checkouts under `/tmp/rgw_oss_3/grid-systems/`.

| Repository | Role | Default Branch | Pinned Commit SHA | License | Version | Stars / Open Issues | Last Push | Explicit AI Policy |
|---|---|---|---|---|---|---|---|---|
| `FZJ-IEK3-VSA/FINE` | Integrated energy-system optimization | `develop` | `a383de9c9229f20b4643fcec9320c8f6a18e9a09` | MIT (`LICENSE.txt`; GitHub SPDX `NOASSERTION`) | `2.7.1` | 103 / 78 | `2026-12-17` | None found in `README.md`, `.github/`, or `docs/` |
| `oemof/dhnx` | District heating network optimization | `dev` | `7cd69cb7d0b2a10cfd636c75d35e2204f113dae1` | MIT | `0.1.0a2` | 46 / 37 | `2026-12-14` | None found in `README.rst`, `.github/`, or `docs/` |
| `tum-ens/urbs` | Linear energy-system capacity expansion | `master` | `37487e67e905af3a21360f72c7075be20c533ad9` | GPL-3.0 | — | 211 / 34 | `2026-11-24` | None found in repo root or `.github/` |
| `SanPen/VeraGrid` | Power flow, linear/AC OPF, UC, GEP | `master` | `a46603c099c7d8303f79ad83bae6b7233e42c6cd` | MPL-2.0 | `veragridengine 7.0.4` | 657 / 14 | `2026-12-18` | None in `CONTRIBUTING.md`; PRs must target **`devel`** (`e7e7157a7a8a84c8d86bed05733af1aecb201d83`) and open/link an issue first |

*(Note: `gridstatus/gridstatus` @ `main` `dd84c02186b03dadf8473e879cb347badc663a6a` was cloned as the optional alternative to `tum-ens/urbs` and not audited once `urbs` installed and yielded 5 high-impact bugs.)*

## 2. Verified Bug Summary (15 Bugs, 15 Standalone Repros, 15 Minimal `.patch` Files)

All patches live in `patches/<id>.patch`, reproducers in `repros/<id>_repro.py`, and local gitignored PR drafts in `workspace/agy/oss_3/grid-systems/pr_drafts/<id>.md`. Every patch was checked with `git apply --check`, adds an upstream-style pytest regression test verified to **fail unpatched** and **pass patched**, and turns its reproducer from nonzero exit to `exit 0`.

| ID | Repo | File:Line | Impact / Quantified Distortion | Patch (lines / files) | Dedup Status |
|---|---|---|---|---|---|
| `fine_01_soc_offset_keys` | `FZJ-IEK3-VSA/FINE` | `fine/storage.py:1007-1014, 1025-1034, 1175-1184` | 3-tuple key checks against 4-tuple dicts `(loc, compName, ip, period)` silently drop `socOffsetUp`/`socOffsetDown` in `cyclicState` (non-TSA & TSA) and `connectInterSOC`. Unpatched repro: `ConstrCyclicState_stor` omits offset terms; `offsetUp=0.0`, `obj=21,900.00 EUR` in both non-TSA and TSA cases. | `fine_01_soc_offset_keys.patch` (94 / 2) | Unreported (`0/0` hits) |
| `fine_02_tsa_soc_bounds_period_order` | `FZJ-IEK3-VSA/FINE` | `fine/storage.py:1471, 1488, 1537, 1554, 1566, 1580` | `operationModeSOCwithTSA` and `minSOCwithTSAprecise` index `processedStateOfChargeMax/Min` by calendar period `pInter` instead of `esM.periodsOrder[ip][pInter]`. Unpatched repro (`n_clusters=1`, 48h): crashes with `KeyError: (1, 0)`; silently uses wrong typical period when `pInter < n_clusters`. | `fine_02_tsa_soc_bounds_period_order.patch` (79 / 2) | Unreported (`0/0` hits) |
| `fine_03_conversion_dynamic_cyclic_wrap` | `FZJ-IEK3-VSA/FINE` | `fine/subclasses/conversionDynamic.py:453` | Cyclic min up/down-time wrap sums `L` previous startup/shutdown indicators instead of `L - 1`, forcing `L + 1` consecutive ON/OFF steps across `t=0`. Unpatched (`N=10, upTimeMin=3`, blocked at `t=1`): includes `start[8]` at `t=1`, forces 4h run `op_bin=[1,0,0,0,0,0,0,1,1,1]`, annualized cost **`35,040.00 EUR` vs `26,280.00 EUR` (`+33.3%`)**. | `fine_03_conversion_dynamic_cyclic_wrap.patch` (42 / 2) | Unreported (checked `#77, #765`) |
| `fine_04_partload_xsegments_endpoint` | `FZJ-IEK3-VSA/FINE` | `fine/subclasses/conversionPartLoad.py:221-224` | `checkAndCorrectDiscretizedPartloads()` overwrites `xSegments[0]` and `ySegments[0]` instead of `[-1]` when last `xSegment > 1`. `[0.0, 0.5, 1.05]` / `[0.5, 0.55, 0.61]` becomes `[1.0, 0.5, 1.05]` / `[0.60454545, 0.55, 0.61]`. | `fine_04_partload_xsegments_endpoint.patch` (30 / 2) | Unreported (`0/0` hits) |
| `fine_05_conversion_oprate_minmax_df` | `FZJ-IEK3-VSA/FINE` | `fine/conversion.py:349` | `if not (operationRateMax >= operationRateMin).all():` raises `ValueError: The truth value of a Series is ambiguous` when both bounds are DataFrames (even valid ones). Fixed with `.all(axis=None)`. | `fine_05_conversion_oprate_minmax_df.patch` (30 / 2) | Unreported (checked `#155` etc.) |
| `fine_06_check_ramp_rates_logic` | `FZJ-IEK3-VSA/FINE` | `fine/utils.py:980, 987` | `checkRampRates()` uses `and` instead of `or`: silently accepts `-0.5` and `0.0` for `rampUpMax`/`rampDownMax` and crashes with unintended `TypeError: '<=' not supported...` on strings. Line 989 also misreports `rampUpMax` for `rampDownMax`. | `fine_06_check_ramp_rates_logic.patch` (48 / 2) | Unreported |
| `dhnx_01_calc_power_enthalpy` | `oemof/dhnx` | `src/dhnx/optimization/precalc_hydraulic.py:907-911` | Computes `mf * (cp_vl * T_vl_K - cp_rl * T_rl_K)` instead of `mf * (h_vl - h_rl)`. Error vs `IF97::Water` enthalpy (`mf=3 kg/s`): **`+4.336%`** at `80/50 °C` (`393,070.3` vs `376,736.0 W`), **`+5.289%`** at `90/50 °C, 5 bar`, **`+2.523%`** at `60/50 °C`, **`-3.930%`** at `40/10 °C`, **`+10.312%`** at `120/70 °C, 5 bar`. Existing `tests/test_precalc_hydraulic.py:30` hardcoded `393070.3261`; updated in patch along with docstring line 886. | `dhnx_01_calc_power_enthalpy.patch` (58 / 2) | Unreported (`0/0` hits) |
| `dhnx_02_catch_up_results_flow` | `oemof/dhnx` | `src/dhnx/optimization/optimization_models.py:730, 744` | `df.at[r, "flow"] = c[ahp + ".flow"]` runs unconditionally for every `ahp in active_hp`, clobbering earlier invested pipe types' flows to `0.0`. In DHNx's own `discrete_DN_numbers` example (HiGHS), **`16/17` invested pipes report `flow = 0.0`**. Line 730 also passes built-in `id` instead of `r`. | `dhnx_02_catch_up_results_flow.patch` (51 / 2) | Unreported (`0/0` hits for `catch_up_results`/`active_hp`; `#66` closed) |
| `dhnx_03_geopandas_import_annotation` | `oemof/dhnx` | `src/dhnx/gistools/geometry_operations.py:325` | Bare `lines_all: gpd.GeoDataFrame` annotation evaluated at import time via `dhnx/__init__.py:10` -> `connect_points.py:25`, crashing `import dhnx` with `ImportError` whenever optional `[gis]` extra is absent (even after PR `#184` / issue `#183`). Fixed with `from __future__ import annotations`. | `dhnx_03_geopandas_import_annotation.patch` (30 / 2) | Unreported follow-on after `#183`/`#184` |
| `urbs_01_dcpf_tra_block_tuples` | `tum-ens/urbs` | `urbs/features/transmission.py:197-200` | `add_transmission_dc()` references undeclared `m.tra_block_tuples`, crashing every DCPF model on `master` with `AttributeError`. | `urbs_01_dcpf_tra_block_tuples.patch` (40 / 2) | Unreported (`0/0` hits) |
| `urbs_02_intertemporal_cap_pro_parens` | `tum-ens/urbs` | `urbs/model.py:625-630` | Misplaced closing parenthesis puts `- sum(m.cap_decommissioned[...])` inside `if (sit, pro, stf_built, stf) in m.operational_pro_tuples`, crashing every intertemporal model on `master` with `TypeError: Cannot create a Set ... received 'int'`. | `urbs_02_intertemporal_cap_pro_parens.patch` (42 / 2) | Unreported (`0/0` hits) |
| `urbs_03_specific_transmission_cost_dpf` | `tum-ens/urbs` | `urbs/features/transmission.py:459-469` | Ignores TP/DC split (unlike `transmission_cost` lines 422-432): crashes mixed TP+DC models with `KeyError` on `e_tra_abs` and reports `e_tra_in + e_tra_abs` (`2×` positive flow, `0` negative flow) on DC lines. *(Depends on `urbs_01` to pass `add_transmission_dc`.)* | `urbs_03_specific_transmission_cost_dpf.patch` (59 / 2) | Distinct from open PR `#328` (which targets `weburbs`, fixes `basevoltage` & `sum(...)`) |
| `urbs_04_specific_process_costs` | `tum-ens/urbs` | `urbs/model.py:939, 942, 945-946` | (1) `Revenue`/`Purchase` copy system-wide totals onto every process (**`25.0×` inflation**: `126,609,375.00` vs `5,064,375.00` on `single_year_example.xlsx`, `timesteps=range(0, 5)`; `168h` `Purchase=5,272,907.23` would likewise be duplicated 25×, whereas `storage.py:393-398` and `transmission.py:482-487` use `0`). (2) `Start-up` lacks `(stf, sit, pro) in m.pro_start_up_tuples` guard and writes `m.start_up[(tm,) + stf, sit, pro]` -> `TypeError: can only concatenate tuple (not "int") to tuple` whenever `m.mode['onoff']` is True. | `urbs_04_specific_process_costs.patch` (55 / 2) | Unreported (`0/0` hits) |
| `urbs_05_dcpf_missing_dt` | `tum-ens/urbs` | `urbs/features/transmission.py:332-337` | `def_dc_power_flow_rule()` omits `m.dt` factor (compare `res_transmission_input_by_capacity_rule` line 359: `m.dt * m.cap_tra`), making DCPF flows off by `1/dt` (**`2.00×`** at `dt = 0.5`). *(Depends on `urbs_01` to pass `add_transmission_dc`.)* | `urbs_05_dcpf_missing_dt.patch` (41 / 2) | Distinct from closed `#288` (Ohm vs p.u. unit) |
| `veragrid_01_uc_cost_sbase_scaling` | `SanPen/VeraGrid` | `linear_opf_generation.py:176,178,181,184`; `linear_opf_storage_and_loads.py:92,95,130,175` | `cost_0`, `startup_cost`, and `shut_down_cost` are not divided by `Sbase`, inflating them by **`Sbase` (`100×` at default `Sbase=100` MVA)** relative to `cost_1 * p_pu` (contradicts `ac_opf_derivatives.py:477`, `ac_opf_problem.py:1249`, `test_gslv_linear_opf.py:92-94`). Unpatched UC (`G1: 600 EUR`, `G2: 1250 EUR`): picks **`G2` (`1250 EUR`)** at `Sbase=100` vs **`G1` (`600 EUR`)** at `Sbase=1`; snapshot (`Cost0=5, Cost=10, P=50, Sbase=100`) reports **`1000.00 EUR` vs `505.00 EUR`**. | `veragrid_01_uc_cost_sbase_scaling.patch` (99 / 3) | Unreported (checked `#348, #397, #254`) |

## 3. Upstream Test Suite Verification (Patched HEAD)

All clones were restored clean (`git reset --hard && git clean -fd`) after testing.

- **`FZJ-IEK3-VSA/FINE`** (all 6 patches applied together, `venv-fine`):
  - Relevant suites (`test_minSOCwithTSAprecise.py`, `test_storageTimeseriesSetup.py`, `test_conversiondynamic.py`, `test_conversionPartLoad.py`, `test_operationRateMin.py`, `test_ramping_constraints.py`, `test_rampDownMax.py`, `test_utils.py`, plus all 6 new regression test files): **`93 passed, 15 warnings in 6.79s`** (0 failures, 0 regressions).
- **`oemof/dhnx`** (all 3 patches applied together, `venv-dhnx`):
  - Full `pytest tests`: **`54 passed, 2 failed, 2 warnings in 9.42s`**.
  - The 2 failures are pre-existing baseline failures identical on unpatched HEAD (`48 passed, 2 failed, 2 warnings in 10.55s` before adding 6 new/parametrized passing tests):
    - `test_optimization_example_01`: fails *before* solving inside `solph.Model(self.es)` with `ValueError: Constraint 'HeatPipelineBlock.heat_loss_equation_on_off[...]' does not have a proper value. Found _FakeSequence [...]` (unpatched `oemof_heatpipe.py` / `oemof-solph==0.6.7` baseline issue, recorded as a pre-existing failure not touched by our 3 patches).
    - `test_optimization_example_02`: fails at solve time with `pyomo.common.errors.ApplicationError: No executable found for solver 'cbc'` because the `cbc` executable is not installed locally.
- **`tum-ens/urbs`** (all 5 patches applied together, `venv-urbs`):
  - `urbs` ships no existing pytest suite. New tests (`pytest tests -q`): **`5 passed, 158 warnings in 4.07s`**.
  - Baseline `Input/single_year_example.xlsx` solve (`appsi_highs`, `timesteps=range(0, 169)` = 168h; 8760h timed out/cancelled locally): **unpatched = `optimal`, `total_cost=28531364769.96`, `Purchase=5272907.23`**; **patched (all 5 patches) = `optimal`, `total_cost=28531364769.96`, `Purchase=5272907.23`** (exact parity; `Purchase` stays in `m.costs['Purchase']` and is no longer duplicated 25× in `m.process_costs`).
- **`SanPen/VeraGrid`** (`veragrid_01` applied, `venv-veragrid`):
  - `pytest src/tests/LinearOPF --ignore=src/tests/LinearOPF/test_sddp.py -q`: **`158 passed in 22.62s`** (0 regressions; `156` unpatched tests collected excluding `test_sddp.py`, plus `2` new tests in `veragrid_01`).
  - Full `src/tests/LinearOPF` totals (`156 + 46 = 202` unpatched / `204` patched, where `test_sddp.py` collects `46` tests): unpatched gave **`11 failed, 191 passed in 85.35s`**, and `@oss-verifier` confirmed patched gives **`11 failed, 193 passed in 25.97s`** — all 11 failures are identical pre-existing `test_sddp.py` failures (unrelated SDDP convergence/block-cost tests, e.g. `test_sddp_block_cost_weights_duration` returning `nan`).

## 4. Additional Unpatched Observations, Duplicates & Rejected Leads

Recorded to avoid duplicate effort and keep scope disciplined:

| Repo | Location | Status | Notes |
|---|---|---|---|
| `FZJ-IEK3-VSA/FINE` | `fine/subclasses/conversionPartLoad.py:644-666` | Known / closed (`#351`) | Duplicate `segmentCapacityConstraint` definition in `hasSegmentation=True` branch missing `ip` index; closed issue `#351` explicitly lists `1. segmentCapacityConstraint`. Not re-reported. |
| `FZJ-IEK3-VSA/FINE` | `fine/conversion.py:1097-1105` | Confirmed lead (unpatched) | `ramping_inter_period` with TSA links typical period `p - 1` to `p` in cluster-ID order instead of chronological `esM.periodsOrder[ip]` (verified `periodsOrder={0: [1,0,1,0,1,0]}` only emitted `0->1`, omitting `1->0`). Deferred for focused follow-up. |
| `FZJ-IEK3-VSA/FINE` | `fine/transmission.py:1098-1131` | Rejected (intentional) | `opexOp` NPV overwrite is explicitly documented as a preserved legacy quirk. |
| `FZJ-IEK3-VSA/FINE` | `fine/subclasses/lopf.py:118` | Rejected (intentional) | `reactances2dim[loc[0]][loc[1]]` matches FINE's documented `[column][row]` convention (`utils.py:2726`). |
| `FZJ-IEK3-VSA/FINE` | `fine/expansionModules/piecewiseLinearCostFunction.py:136-142` | Rejected (exact) | Geometric spacing sums to `1 - 0.5^N` as intended. |
| `FZJ-IEK3-VSA/FINE` | `fine/utils.py:3082-3104` | Rejected (works) | `checkSimultaneousChargeDischarge` works properly via `dropna()`. |
| `FZJ-IEK3-VSA/FINE` | `fine/storage.py:1358` | Rejected (no crash) | `SOCMaxSimple` with `hasCapacityVariable=False` declared cleanly in live probe. |
| `FZJ-IEK3-VSA/FINE` | `fine/subclasses/lopf.py:207` | Rejected (unused/no crash) | `LinearOptimalPowerFlow` declared cleanly in live probe (`ConstrBasePhaseAngle_lopf`). |
| `oemof/dhnx` | `src/dhnx/optimization/optimization_models.py:604-609` | Code-spotted lead (unpatched) | `get_hp_results` compares signed `flow-1 > flow-2` rather than `abs(flow-1) > abs(flow-2)`. |
| `oemof/dhnx` | `src/dhnx/optimization/precalc_hydraulic.py:286, 310` | Doc/unit mismatch | Docstrings state roughness `k` in `[mm]`, while callers pass `[m]` (`delta_p_internal` multiplies by `0.001`). |
| `oemof/dhnx` | `src/dhnx/optimization/precalc_hydraulic.py` (`delta_p_internal` vs `delta_p_pandapipes`) | Rejected (not a bug) | Agrees within `<=0.01%` at `v=0.5, 1.5 m/s` (`-1.01%` at `5.0 m/s`); `+108.68%` at `v=0.001 m/s` is laminar vs turbulent regime difference. |
| `oemof/dhnx` | `src/dhnx/optimization/optimization_models.py:149` | Minor no-op | `v.columns.astype("str")` return value discarded. |
| `tum-ens/urbs` | `urbs/features/transmission.py:326-329` | Code-spotted lead (unpatched) | `e_tra_out = eff * e_tra_in` creates phantom energy if `eff < 1` and reverse DC flow (`e_tra_in < 0`) occurs. (Not yet triggered in `single_year_example.xlsx` solve, where reverse flows were `0`.) |
| `tum-ens/urbs` | Open PRs `#328`, `#329` | Existing open PRs | Both target `weburbs` (`basevoltage` JSON key / `sum(...)` generator; `output.py` `swaplevel` dropping index level names). Not duplicated. |
| `tum-ens/urbs` | `Input/Intertemporal_example` under pandas 3.1 | Environmental/input quirk | Parses `'inf'` in `CO2 budget` as string `'inf'` (`TypeError: must be real number, not str` at `model.py:734`) and omits `Weight` and `Cost limit` rows required when switching `mode` to `intertemporal`. |
| `SanPen/VeraGrid` | `linear_opf_generation.py:631`; `linear_opf_vars.py:63` | Verified secondary lead (unpatched) | GEP branch omits `bus_vars.Pinj[local_t, bus_idx] += gen_vars.p[local_t, k]` (live: `Normal Pinj=[60, 0, -60]` vs `GEP Pinj=[0, 0, -60]`), and `BusVars.get_values` omits `* Sbase` on `Pgen` (`[0.6, 0, 0]`). |
| `SanPen/VeraGrid` | `linear_opf_generation.py:546` | Suspicious lead (unpatched) | `money_factor = np.power(1.0 + gen_data_t.discount_rate[k] / 100.0, year)` uses `+year` (compounding forward instead of `-year` discounting); confirm intended economic convention before patching. |
| `SanPen/VeraGrid` | `linear_opf_generation.py:415` | Rejected (no crash) | Non-dispatchable generator with `P=0` solved cleanly (`[[0., 50.]]`). |
| `SanPen/VeraGrid` | `linear_opf_generation.py:77-122` (`quadratic_costs=True`) | Rejected (exact) | Both `Sbase=100` and `Sbase=10` returned `gen_cost=1750.0` (matches `0.5*50^2 + 10*50`). |

## 5. Read-Only GitHub Deduplication Query Log

All queries used `--state all --limit 50` for both `gh issue list` and `gh pr list`.

- **`FZJ-IEK3-VSA/FINE`**:
  - `"socOffset"` (`0/0`), `"ConstrSOCMinPrecise"` (`0/0`), `"doPreciseTsaModeling"` (`0/0`), `"upTimeMin"` (2 issues: `#765, #77` — `#77` inspected, unrelated hourly unit change), `"fromTimeStepPrevious"` (`0/0`), `"checkAndCorrectDiscretizedPartloads"` (`0/0`), `"xSegments"` (`0/0`), `"operationRateMin"` (5 issues: `#842,#610,#498,#155,#96` — `#155` feature add), `"interPeriodRamping"` (`0/0`), `"segmentCapacityConstraint"` (1 closed issue `#351` inspected — **excluded as known**), `"phaseAngleBounds"` (`0/0`), `"conversionPartLoad OR minimum up OR socOffset OR operationRateMin OR interPeriod"` (21 issues, 15 PRs — `#123` inspected, closed divide-by-zero).
- **`oemof/dhnx`**:
  - `"calc_power"` (`0/0`), `"enthalpy"` (`0/0`), `"catch_up_results"` (`0/0`), `"active_hp"` (`0/0`), `"geopandas"` (7 issues incl. `#183` inspected, 6 PRs incl. `#184` inspected), `"multiple"` (5 issues incl. `#66` inspected, 6 PRs), `"precalc_hydraulic"` (0 issues, 1 PR `#181` inspected), `"flow OR ImportError OR optional OR geometry_operations OR direction OR enthalpy"` (13 issues, 20 PRs — `#164` inspected, merged PR for existing pipes).
- **`tum-ens/urbs`**:
  - `"tra_block_tuples"` (`0/0`), `"def_process_capacity_rule"` (`0/0`), `"decommissioned"` (`0/0`), `"specific_transmission_cost"` (0 issues, 1 open PR `#328` inspected), `"def_specific_process_costs_rule"` (`0/0`), `"revenue_costs"` (`0/0`), `"dc_power_flow"` (`0/0`), `"start_up"` (`0/0`), `"onoff OR on-off OR dt OR Intertemporal"` (14 issues incl. `#280, #34` inspected; 8 PRs incl. `#283` inspected), plus `#288` and `#329` inspected directly.
- **`SanPen/VeraGrid`**:
  - `"Cost0 OR Sbase OR startup_cost OR shutdown_cost OR unit commitment"` (13 issues, 0 PRs — `#397, #254` inspected), `"generation expansion OR Pinj OR discount_rate"` (1 issue, 1 PR), `"cost_0 OR cost0 OR scaling OR Sbase OR linear_opf"` (11 issues incl. `#348` inspected, 0 PRs).

## 6. Reproducing Locally

```bash
# Example (FINE):
/tmp/rgw_oss_3/grid-systems/venv-fine/bin/python projects/grid-computation/oss-audits-3/grid-systems/repros/fine_03_conversion_dynamic_cyclic_wrap_repro.py
git -C /tmp/rgw_oss_3/grid-systems/FINE apply --check projects/grid-computation/oss-audits-3/grid-systems/patches/fine_03_conversion_dynamic_cyclic_wrap.patch

# Example (dhnx):
/tmp/rgw_oss_3/grid-systems/venv-dhnx/bin/python projects/grid-computation/oss-audits-3/grid-systems/repros/dhnx_02_catch_up_results_flow_repro.py

# Example (urbs):
/tmp/rgw_oss_3/grid-systems/venv-urbs/bin/python projects/grid-computation/oss-audits-3/grid-systems/repros/urbs_01_dcpf_tra_block_tuples_repro.py

# Example (VeraGrid):
/tmp/rgw_oss_3/grid-systems/venv-veragrid/bin/python projects/grid-computation/oss-audits-3/grid-systems/repros/veragrid_01_uc_cost_sbase_scaling_repro.py
```

*Note for `SanPen/VeraGrid`: before any authorized external PR, open/link an issue and rebase/verify `veragrid_01_uc_cost_sbase_scaling.patch` against `devel` (`e7e7157a7a8a84c8d86bed05733af1aecb201d83`) per `CONTRIBUTING.md`.*
