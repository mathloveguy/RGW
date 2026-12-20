# Wave 3 Macro-Energy Systems Code Audit (`macro-energy`)

> **Epistemic Status:** AI-authored local source audit, standalone reproducers, and minimal git patches verified strictly in a local Python `3.12.16` virtualenv (`/tmp/rgw_oss_3/macro-energy/venv`). **Zero external GitHub actions** (no issues, PRs, comments, forks, or reactions) were performed. All local PR drafts reside in gitignored `workspace/agy/oss_3/macro-energy/pr_drafts/` (`18` files, ignored via `.gitignore:3:/workspace/`). These results are **not** maintainer reproductions, merged fixes, or realized emissions reductions; any external contact or submission requires explicit owner authorization (and strict human review where required by upstream policy below).

## Scope, Pinned Commits, Licenses & Policies

| Repo | Branch | Pinned SHA | License (checked in repo) | Clone | Upstream AI / Contributing Policy |
|---|---|---|---|---|---|
| `PyPSA/powerplantmatching` | `master` | `4832b83fb64b91c29b1ff179c8e6302666721e55` | MIT (`LICENSES/MIT.txt`, `pyproject.toml`; bundled data/REUSE also includes `Apache-2.0`, `CC-BY-4.0`, `CC0-1.0`) | `56M` | **STRICT (`docs/ai.md`)**: *"Fully automated agentic submissions are not appropriate! Issues or pull requests generated end-to-end by automated tools, without meaningful human review or intent, are not appropriate and will be closed without review."* PR template requires human-written description, `docs/release_notes.md`, `docs/contributors.md`, and MIT consent. |
| `grid-parity-exchange/Prescient` | `main` | `8d8568f7ef562644d2483b3dd73e7d7cfbad843a` | BSD-3-Clause ("Revised BSD License", `LICENSE.txt`) | `105M` | `CONTRIBUTING.md`: PRs must pass tests/review and include tests; contributors agree to BSD license and authorization. No AI ban found. |
| `Breakthrough-Energy/PowerSimData` | `develop` | `42c8a804d7d093eed2754e0a754127e9734b2355` | MIT (`LICENSE`) | `43M` | No root `CONTRIBUTING*`; `.github/` contains `workflows/` only (no AI policy found). Note: `pushed_at: 2023-08-02` (inactive >3 yr — owner triage context). |
| `rwl/PYPOWER` | `master` | `c7f1cf50bedd34012b92fae4f092ec55617546a8` | BSD-3-Clause (`LICENSE`, clauses 1–3) | `3.6M` | No root `CONTRIBUTING*`; `.github/` contains `workflows/` only (no AI policy found). |

**Disk footprint (`du -sh /tmp/rgw_oss_3/macro-energy`):** **`473M`** total (`PYPOWER 3.6M`, `PowerSimData 43M`, `Prescient 105M`, `powerplantmatching 56M`, `venv 265M`, `build_patches.py 56K`). All 4 clones were restored clean (`dirty=0`).

**Skipped candidates:**
- `iiasa/message_ix` (`Apache-2.0`, `14.9M` history, `pushed_at: 2026-12-11`): requires `ixmp >= 3.12` (Java/JDBC + GAMS backend); substituted `rwl/PYPOWER`.
- `Breakthrough-Energy/PreREISE` (`MIT`, `379M` history, `pushed_at: 2023-08-14`): skipped to keep `/tmp` lean.
- `CLIMADA-project/climada_python` (`GPL-3.0`, `226M` history): not cloned.

**Shared virtualenv notes:** Python `3.12.16` with `numpy==1.26.4`, `scipy==1.14.1`, `pandas==2.2.3`, `networkx==3.7`, `pyomo==6.11.0`, `pytest==9.2.0` (`uv --no-cache`). Optional external runtime packages (`matplotlib` / `matplotlib.legend_handler` / `entsoe` / `cycler` / `seaborn` / `plotly` for `powerplantmatching`, `pypsa` / `fs` / `paramiko` for `PowerSimData`, and `egret` for `Prescient`) are stubbed strictly inside standalone repros and test runners without modifying any cloned repository.

---

## Verified Bug Summary (18 Bugs, 18 Repros, 18 Minimal Disjoint Patches)

Every reproducer exits **`1` unpatched** and **`0` patched**. Every patch was checked with `git apply --check` individually and combined per repo; every new pytest regression test **fails unpatched** and **passes patched**.

| ID | Repo | File:Line | Impact / Failure Mode | Unpatched Output | Patched Output | Patch / Repro |
|---|---|---|---|---|---|---|
| `ppm_01` | `powerplantmatching` | `powerplantmatching/heuristics.py:180-188` | `fill_missing_duration()` overwrites **all** non-`NaN` storage `Duration` values with fuel-type mean and mutates caller `df` | `[2.0, 10.0, NaN]` → **`[6.0, 6.0, 6.0]`** (and mutates caller `df`) | `[2.0, 10.0, 6.0]` (caller `df` intact) | [`patches/ppm_01.patch`](patches/ppm_01.patch) / [`repros/ppm_01_repro.py`](repros/ppm_01_repro.py) |
| `ppm_02` | `powerplantmatching` | `powerplantmatching/heuristics.py:294-303` | `aggregate_VRE_by_commissioning_year(agg_geo_by="wm")` uses removed pandas nested-dict renamer and ignores `NaN` coords | Raises `SpecificationError: nested renamer is not supported` | `Capacity=90.0, lat=53.0, lon=11.0` | [`patches/ppm_02.patch`](patches/ppm_02.patch) / [`repros/ppm_02_repro.py`](repros/ppm_02_repro.py) |
| `ppm_03` | `powerplantmatching` | `powerplantmatching/heuristics.py:514-555` | `gross_to_net_factors()` crashes on DataFrame `reference` (`if reference == "opsd":`) **and** ignores `aggfunc` (hardcodes `.ratio.mean()`) | Direct DF → `ValueError`; via `opsd` with `aggfunc="median"` → **`0.70`** (mean) vs **`0.90`** (median) | Direct DF returns `0.90` | [`patches/ppm_03.patch`](patches/ppm_03.patch) / [`repros/ppm_03_repro.py`](repros/ppm_03_repro.py) |
| `ppm_04` | `powerplantmatching` | `powerplantmatching/export.py:108-114` | `to_pypsa_network()` divides `sum(Duration * Capacity)` (skips `NaN`) by total `Capacity` (includes `NaN` rows) | Hydro `[10 h @ 100 MW, NaN @ 100 MW]` → **`max_hours=5.0`** (−50%); all-`NaN` Battery → **`0.0`** | Hydro `10.0`, Battery `NaN` | [`patches/ppm_04.patch`](patches/ppm_04.patch) / [`repros/ppm_04_repro.py`](repros/ppm_04_repro.py) |
| `ppm_05` | `powerplantmatching` | `powerplantmatching/cleaning.py:483-490, 528-536` | `aggregate_units()` divides weighted `Efficiency`/`Duration` sum by total `Capacity` including `NaN`-attribute units | `[0.8, NaN]` & `[10 h, NaN]` → **`Efficiency=0.4, Duration=5.0`** (−50%) | `Efficiency=0.8, Duration=10.0` | [`patches/ppm_05.patch`](patches/ppm_05.patch) / [`repros/ppm_05_repro.py`](repros/ppm_05_repro.py) |
| `prescient_01` | `Prescient` | `prescient/stats/daily_stats.py:146-154` | Hour-23 daily thermal make-whole uplift written only to `final_ops.thermal_uplift`, never propagated to `hourly_stats.thermal_uplift` before summing | `final_ops=340.0`, **`DailyStats.thermal_uplift=0.0`**, **`OverallStats=0.0`** (−100% dropped) | Both `340.0` | [`patches/prescient_01.patch`](patches/prescient_01.patch) / [`repros/prescient_01_repro.py`](repros/prescient_01_repro.py) |
| `prescient_02` | `Prescient` | `prescient/stats/hourly_stats.py:254-262` | `update_dict_avgs()` omits `1 / (self.sced_count + 1)` when a key first appears mid-hour | `[0, 0, 0, 100]` 15-min curtailment → **`100.0 MW`** (4.0× overstatement) | `25.0 MW` | [`patches/prescient_02.patch`](patches/prescient_02.patch) / [`repros/prescient_02_repro.py`](repros/prescient_02_repro.py) |
| `prescient_03` | `Prescient` | `prescient/engine/egret/data_extractors.py:182, 206` | `get_thermal_reserve_provided()` passes string `g` instead of `gdata`; `generator_is_in_scope()` calls `hasattr(g_dict, region_type)` on a `dict` | `zone Z1=0.0`, `area A1=0.0` (**100%** zonal/area RT reserve revenue dropped) | `50.0, 50.0` | [`patches/prescient_03.patch`](patches/prescient_03.patch) / [`repros/prescient_03_repro.py`](repros/prescient_03_repro.py) |
| `prescient_04` | `Prescient` | `prescient/engine/egret/data_extractors.py:342-357` | All 4 `get_storage_*` methods accept `storage` but index `[s]` | `NameError: name 's' is not defined` on all 4 methods | `5.0, 2.0, 12.5, 'battery'` | [`patches/prescient_04.patch`](patches/prescient_04.patch) / [`repros/prescient_04_repro.py`](repros/prescient_04_repro.py) |
| `prescient_05` | `Prescient` | `prescient/engine/data_extractors.py:489-491` | `get_all_storage_types()` calls `get_storage_soc_dispatch_level` instead of `get_storage_type` (copy-paste) | `{'bat1': 12.5}` (SOC float instead of fuel string) | `{'bat1': 'battery'}` | [`patches/prescient_05.patch`](patches/prescient_05.patch) / [`repros/prescient_05_repro.py`](repros/prescient_05_repro.py) |
| `powersimdata_01` | `PowerSimData` | `powersimdata/design/generation/curtailment.py:127` | `curtailable_max_gen` not clipped at `0`, allowing negative `net_demand` to inflate curtailment > 100% (8 assertions in upstream `test_curtailment.py` baked in this bug!) | **`1.500000` (150.0%)** on 2-hour repro; upstream `test_curtailment.py:58,60` baked `0.4000` from `-6 MW` in hour 2 | `0.666667` (66.7%); `test_curtailment.py` corrected (`0.38723404`, etc.) | [`patches/powersimdata_01.patch`](patches/powersimdata_01.patch) / [`repros/powersimdata_01_repro.py`](repros/powersimdata_01_repro.py) |
| `powersimdata_02` | `PowerSimData` | `powersimdata/design/transmission/mwmiles.py:41-68` | Early return drops all `new_branch` additions when `branch_id` absent; `rateA / scale * (scale - 1)` produces `NaN` for `scale=0` | `new_branch` only → **`0` lines / `0` MW-mi**; `scale=0` → **`mw_miles=nan`** | `1` line / `67,920.36` MW-mi; `scale=0` → `-6,792.04` | [`patches/powersimdata_02.patch`](patches/powersimdata_02.patch) / [`repros/powersimdata_02_repro.py`](repros/powersimdata_02_repro.py) |
| `powersimdata_03` | `PowerSimData` | `powersimdata/design/compare/helpers.py:13` | `_reindex_as_necessary()` passes a Python `set` to `.loc[...]`, breaking `compare/*` and `investment_costs.py` on pandas ≥ 2.0 | `TypeError: Passing a set as an indexer is not supported. Use a list instead.` | Reindexes cleanly via `Index.intersection` | [`patches/powersimdata_03.patch`](patches/powersimdata_03.patch) / [`repros/powersimdata_03_repro.py`](repros/powersimdata_03_repro.py) |
| `powersimdata_04` | `PowerSimData` | `powersimdata/output/output_data.py:87`, `powersimdata/scenario/analyze.py:188` | `construct_load_shed()` omits `.get_profile("demand")`; `Analyze.get_load_shed()` omits `ct` (binding `infeasibilities` to `ct` and defaulting `infeasibilities=None`) | `AttributeError` on real `TransformProfile` lacking `.columns` (`ValueError: zones don't match between zone_demand and bus dataframes` in mocked repro); silent all-zero load shed via `Analyze.get_load_shed()` | Calls `.get_profile("demand")` and passes `self.get_ct()` (`{1: 6.0, 2: 4.0}`) | [`patches/powersimdata_04.patch`](patches/powersimdata_04.patch) / [`repros/powersimdata_04_repro.py`](repros/powersimdata_04_repro.py) |
| `pypower_01` | `PYPOWER` | `pypower/total_load.py:107`, `pypower/scale_load.py:113` | Boolean `csr_matrix` `Cld` negated (`-Cld * gen[:, PMIN]` / `-Cld * Q`), crashing on SciPy ≥ 1.13 when dispatchable loads exist | `NotImplementedError: negating a boolean sparse array is not supported` | `Pd=365.0, Qd=125.0`; `scale_load QUANTITY` passes (`Pd=345.21, disp=54.00`) | [`patches/pypower_01.patch`](patches/pypower_01.patch) / [`repros/pypower_01_repro.py`](repros/pypower_01_repro.py) |
| `pypower_02` | `PYPOWER` | `pypower/scale_load.py:121` | `bus[:, PD] != 0 or bus[:, QD] != 0` fails when `len(load) == 1` and `load_zone` is omitted | `ValueError: The truth value of an array with more than one element is ambiguous` | `Scaled total Pd=472.5` (`1.5×`) | [`patches/pypower_02.patch`](patches/pypower_02.patch) / [`repros/pypower_02_repro.py`](repros/pypower_02_repro.py) |
| `pypower_03` | `PYPOWER` | `pypower/opf_costfcn.py:145, 155, 163` | `return_hessian=True` slices `gencost[ng + 1:2 * ng, :]` (drops gen 0 Q-cost Hessian), evaluates `if any(qcost):` on 2D array, and checks `issparse(N)` without `N.nnz > 0` | `ValueError` + off-by-one slice shape `(2, 7)` instead of `(3, 7)` | `Qg Hessian diag=[1000.0, 400.0, 400.0]` | [`patches/pypower_03.patch`](patches/pypower_03.patch) / [`repros/pypower_03_repro.py`](repros/pypower_03_repro.py) |
| `pypower_04` | `PYPOWER` | `pypower/makePTDF.py:65-66` | Docstring specifies `nb x 1` slack column vector, yet `if len(slack.shape) == 1:` routes `(nb, 1)` into matrix multiply branch | Returns shape **`(9, 1)`** instead of **`(9, 9)`** | Returns `(9, 9)`, matching 1D slack weights | [`patches/pypower_04.patch`](patches/pypower_04.patch) / [`repros/pypower_04_repro.py`](repros/pypower_04_repro.py) |

### Note on `powersimdata_01` and upstream `test_curtailment.py`
In `powersimdata/design/generation/tests/test_curtailment.py`, `mock_plant` has `coal Pmin = 50 MW`, `nuclear Pmax * 0.95 = 171 MW`, `ng Pmin = 10 MW` (`firm_no_hydro = 231 MW`). In hour 2 (`demand = 325 MW`, `hydro = 100 MW`, `wind + solar = 70 MW`), `firm_generation = 331 MW`, so `net_demand = -6 MW`. Unclipped `curtailable_max_gen` summed `[50, 39, -6, 109, 90] = 282 MWh`, reporting `1 - 282/470 = 0.400000` (claiming 188 MWh curtailed when hour 2 can curtail at most 70 MWh). Clipping at `0` gives `[50, 39, 0, 109, 90] = 288 MWh`, i.e., `1 - 288/470 = 0.38723404`. All 8 affected assertions in `test_curtailment.py` (lines 58, 60, 66, 68, 72, 74, 78, 83) were updated in `powersimdata_01.patch`.

---

## Combined Patch & Upstream Test Suite Verification

| Repo | Baseline Suite | Combined Patched Suite | Notes |
|---|---|---|---|
| `PyPSA/powerplantmatching` | `3 failed, 4 passed in 0.80s` (`test_cleaning.py`, `test_utils.py`, `-W default`) | **`3 failed, 9 passed in 0.80s`** | Same 3 pre-existing `FileNotFoundError: Java is not installed` failures in `test_aggregate_units` (matches upstream PR `#353`). All 5 new tests pass. |
| `grid-parity-exchange/Prescient` | Simulator tests require `egret` + solver (not installed) | **`5 passed in 0.09s`** (all 5 new tests) | All 5 regression tests load target modules cleanly via `importlib` in `prescient/stats/tests/` without importing `egret`. |
| `Breakthrough-Energy/PowerSimData` | `98 passed, 217 warnings in 1.69s` (`design/{generation,transmission,investment}/tests/`) | **`103 passed, 226 warnings in 1.59s`** (`rc=0`, incl. `design/compare/tests/`, `output/tests/`) | Zero regressions; `powersimdata_01.patch` updates the 8 baked-in assertions in `test_curtailment.py`. |
| `rwl/PYPOWER` | `test_pypower.py`: `2 failed, 1 passed in 4.27s` (`t_ext2int2ext`); individual `t_*` (25 checked): 19 passed, 6 failed (`t_ext2int2ext`, `t_pf`, `t_total_load`, `t_scale_load`, `t_dcline`, `t_auction_pips`) | **`4 passed in 0.15s`** + 21/21 `t_*` run with zero exceptions (`t_total_load: ok`; `t_scale_load: 267/275` — 8 pre-existing `t_is.py` shape-only `int` `(1,)` vs `np.int64` `()` mismatches, all numerically `got=0 exp=0`) | `t_total_load` now passes `ok` and `t_scale_load` no longer raises (`NotImplementedError` / `ValueError` fixed); the 8 remaining `t_scale_load` prints are pre-existing `t_is.py` shape checks (`quiet=False` hits `TypeError` at `t_is.py:81`). |

---

## Read-Only GitHub Duplicate-Search Log & Close Matches

All queries used read-only `gh issue list --repo <r> --state all --limit 50 --search "<q>"` and `gh pr list ...`, plus full open-issue/PR listings on all 4 repos and `gh issue view` / `gh pr view` / `gh api` on close matches:

- **`PyPSA/powerplantmatching`**: searched `fill_missing_duration`, `Duration`, `aggregate_VRE`, `nested renamer`, `gross_to_net`, `aggfunc`, `reference`, `to_pypsa_network`, `max_hours`, `weighted_duration`, `aggregate_units`, `Efficiency`, plus all open issues & PRs.
  - Close matches inspected: Issue `#352` / PR `#353` (*"Matched plants mix retired and active units: DateIn, DateOut and Efficiency"*) — distinct bug (active vs retired vintage selection, not `NaN` weight denominator). PR `#351` (*cross_matches*) — unrelated. **0 duplicates** for `ppm_01..05`.
- **`grid-parity-exchange/Prescient`**: searched `thermal_uplift`, `uplift`, `update_dict_avgs`, `average`, `generator_is_in_scope`, `reserve_provided`, `get_storage`, `penetration_rate`, `curtailment`, `get_all_storage_types`, `storage`, plus all open issues & PRs.
  - Close matches inspected: PR `#156` [MERGED Nov 2022] (*"Uplift payments"* — introduced `daily_stats.py:146-154`!), PR `#88` [MERGED Apr 2021] (*overall payment report*), Issue `#20` [CLOSED], Issue `#142` [OPEN] (headroom meaning in Egret vs Prescient), Issue `#177` [OPEN] (last-day lookahead crash), Draft PR `#184` (RTS-GMLC storage CSV format). **0 duplicates** for `prescient_01..05`.
- **`Breakthrough-Energy/PowerSimData`**: searched `curtailment`, `mw_miles`, `mwmiles`, `new_branch`, `rateA`, `shared_indices`, `construct_load_shed`, `clean_capacity_scaling`, plus all open issues & PRs.
  - Close matches inspected: PR `#463` [MERGED Apr 2021] (*added `new_branch` to `mwmiles.py:57-58` while leaving line 41 early-return!*), PR `#401` [MERGED] (*introduced `temporal_curtailment`*). **0 duplicates** for `powersimdata_01..04`.
- **`rwl/PYPOWER`**: searched `total_load`, `boolean sparse`, `scale_load`, `opf_costfcn`, `return_hessian`, `qcost`, `toggle_reserves`, `dcline`, `makePTDF`, `scipy`, `sparse`, `ambiguity`, `ambiguous`, `IndexError`, `NameError`, `pandas`, plus all open issues & 30 recent PRs.
  - Close matches inspected: Issue `#97` [OPEN] (*`opf_hessfcn.py:106` `if any(qcost):`*) and PR `#98` [OPEN] (diff inspected via `gh api repos/rwl/PYPOWER/pulls/98/files`: touches `opf_costfcn.py:105` and `opf_hessfcn.py:104-106`, does **NOT** touch `opf_costfcn.py:145, 155, 163` — `pypower_03` cross-references `#97`/`#98` explicitly!). Issues `#17`/`#99` (`case30pwl` empty `ipol`), `#76` (`makePTDF` column index exceeds matrix dimensions, no mention of `(nb, 1)` shape). **0 duplicates** for `pypower_01..04`.

---

## Negative, Clean & Additional Unpatched Findings

**Verified valid / rejected leads (do not re-audit):**
- `PowerSimData/powersimdata/design/investment/investment_costs.py:182` + `data/transformer_cost.csv`: CSV is strictly upper-triangular; diagonal mirroring is **correct**.
- `PyPSA/powerplantmatching/powerplantmatching/export.py:62-68` (`map_bus`): returns `bus=NaN` cleanly on empty `buses` with SciPy `1.14.1` (no crash).
- `rwl/PYPOWER/pypower/modcost.py`: `SCALE_X` and `SHIFT_X` polynomial transforms match exact `0.0` error on `case9`.
- `rwl/PYPOWER/pypower/totcost.py`: PW_LINEAR evaluated `[0, 25, 50, 75, 100]` → `[0, 50, 100, 200, 300]` exact.
- `rwl/PYPOWER/pypower/toggle_reserves.py:253-266`: `prc` and `mu["Pmax"]` do **not** alias (`is` returns `False`).

**Additional lower-priority / design-ambiguity findings logged (not patched):**
- `Prescient/prescient/stats/daily_stats.py:82-84` vs `overall_stats.py:70-73`: inconsistent `renewables_penetration_rate` denominator (`power_generated` vs `cumulative_demand` — `50.0%` vs `33.3%` when load shedding occurs); left unpatched pending maintainer definition.
- `PowerSimData/powersimdata/design/compare/transmission.py:18`: operator precedence bug `if not ("rateA" in branch1.columns) and ("rateA" in branch2.columns):` skips validation if `branch2` (or both) lacks `rateA`.
- `PowerSimData/powersimdata/input/transform_grid.py:205`: `_scale_branch_capacity` executes `x /= factor`, producing `inf` when `factor == 0`.
- `PowerSimData/powersimdata/design/investment/investment_costs.py:397-403, 530`: storage downsizing is not filtered by `Pmax >= 0.01` (unlike `plant` line 394); `bus_reg.append(...)` removed in pandas 2.0.
- `rwl/PYPOWER`: `toggle_dcline.py` (incomplete Python port: `ppc.gencost`, `c_` vs `r_`, `idx_dcline.LOSS1` attribute); `toggle_reserves.py:375` (`r.zones` AttributeError in `savecase`); `t/t_pf.py:151-152` (shallow dict copy mutating `ppc0['bus']` causing `IndexError: 19`); `t/t_ext2int2ext.py:37` (calls `e2i_data(ppce)` missing 2 args). Note open issues `#18` (`LODF`) and `#104` (`case9` integer `gen` array).

---

## Local Reproduction Commands

```bash
PY=/tmp/rgw_oss_3/macro-energy/venv/bin/python
BASE=/tmp/rgw_oss_3/macro-energy
ME="$PWD/projects/grid-computation/oss-audits-3/macro-energy"

# Example: verify unpatched failure (exit 1), apply patch, verify fix (exit 0), restore clean
$PY "$ME/repros/prescient_01_repro.py"    # exits 1 (DailyStats.thermal_uplift=0.0 vs 340.0)
git -C "$BASE/Prescient" apply "$ME/patches/prescient_01.patch"
$PY "$ME/repros/prescient_01_repro.py"    # exits 0 (340.0)
git -C "$BASE/Prescient" reset --hard HEAD && git -C "$BASE/Prescient" clean -fd
```

Note: `repros/prescient_*_repro.py` load target files directly from `/tmp/rgw_oss_3/macro-energy/Prescient` to bypass `egret` imports; `ppm_*`, `powersimdata_*`, and `pypower_*` import editable installs from `/tmp/rgw_oss_3/macro-energy/venv`.
