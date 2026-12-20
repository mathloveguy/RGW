# Wave 4 OSS Audit: Storage, Demand Profiles, Climate Risk & IAM (`risk-iam-storage`)

> **Status**: AI-authored local audit complete (`2026-12-21`). **Pending explicit owner authorization** before any external disclosure, issue, or pull request. Zero external GitHub writes, zero `git commit`, and zero `git push` were performed.

## Pinned Repositories

| Repository | Audited Branch | Pinned Commit SHA | License | Version | Upstream AI Policy |
|---|---|---|---|---|---|
| `oemof/cydets` | `master` | `60241a29dc709d3194dae419cb44f8579192f1e0` | MIT | `2.0` | None found in repo or GH issues/PRs |
| `oemof/oemof-demand` | `dev` | `fc05e6f2bec091d098ce8438252de3ac888aa1bd` | MIT | `0.2.3a3` | None found in repo or GH issues/PRs (`CONTRIBUTING.rst` requests `tox`, `CHANGELOG.rst`, `AUTHORS.rst` on merge) |
| `CLIMADA-project/climada_python` | `main` | `cc0b21516a156384f718e328c59b60138dc1775c` | GPL-3.0 | `6.2.0` | **Strict `AI_POLICY.md`** (PR `#1342`) — see below; PR template recommends base `develop` (`0b335bf1e3f8b6b5cc9eea1073306b137a56712f`) |
| `iiasa/ixmp4` | `main` | `d9c99d05eca97dc20d4e79c8749da5751520e866` | MIT | `v0.17.0` (latest release) | None found in repo or GH issues/PRs |

All four audited live heads were verified with `git ls-remote --heads` against the pinned SHAs above. For `CLIMADA-project/climada_python`, `gh api repos/CLIMADA-project/climada_python/compare/main...develop` confirmed `develop` is 15 commits ahead / 1 behind `main` with **zero changes** to any of the 5 audited source files.

## Verified Findings (10 Unreported Bugs)

| ID | Repo | Severity | File:Line | Root Cause & Quantified Impact | Repro Exit (Unpatched -> Patched) | Patch |
|---|---|---|---|---|---|---|
| `CYDETS-01` | `oemof/cydets` | High | `src/cydets/algorithm.py:332-334` | `soc_find_start` falls back to `t += [0]` when no earlier peak is `>=` peak `c`. If `series[0]` is a non-peak low endpoint, `[0, indices[c]]` encloses and erases the true cycle `[indices[0], indices[c]]` in `cycling()`. On `[0.2, 0.8, 0.0, 1.0, 0.5, 1.0]`, cycle 0 `doc` drops from `0.8` to `0.2` (**`-75.0%`**); on `[3, 2, 0, 0, 3, -3, 2, -2]` vs reversed, `doc` shifts from `0.833333` to `0.166667` (5x distortion). Violates time-reversal symmetry on **1,511/5,000 (30.2%)** random integer series unpatched vs **0/20,000** patched. Also removes bogus `[t_start=0, doc=0.0]` row on `VALUES` with `drop_zero_docs=False`. | `1 -> 0` | `patches/CYDETS-01.patch` |
| `DEMAND-01` | `oemof/oemof-demand` | Medium | `src/oemof/demand/vdi/dwd_try.py:15-19, 50-57` | Module-level `try: import geopandas as gpd; from shapely import Point except ModuleNotFoundError: pass` swallows import errors, so `find_try_region()` raises `NameError: name 'gpd' is not defined` instead of entering `except ModuleNotFoundError` and raising the documented `ImportError`. Exposed live by upstream's own `test_dwd_try_missing_geopandas`. | `1 -> 0` | `patches/DEMAND-01.patch` |
| `DEMAND-02` | `oemof/oemof-demand` | High | `src/oemof/demand/bdew/heat_building.py:116-137` | `HeatBuilding.weighted_temperature()` calls `np.roll(temperature, 24/48/72)` *after* reindexing daily means back to `self.df.index`, hardcoding row lags to hourly resolution. On a 15-min 10-day `0 °C -> 10 °C` step, day-6 `temperature_geo` jumps from `5.3333 °C` to `10.0000 °C` (**`+4.67 °C`** error) and day-6 heat demand drops from `970.37` to `709.93` kWh (**`-26.8%`**). Fix rolls daily means by `1/2/3` before reindexing (`1h` max abs diff = `0.0`, `15min` day-6 demand = `970.37` kWh). | `1 -> 0` | `patches/DEMAND-02.patch` |
| `DEMAND-03` | `oemof/oemof-demand` | Medium | `src/oemof/demand/bdew/heat_building.py:207-211` | `HeatBuilding.get_temperature_interval()` indexes `intervals` dict covering only integer keys `-20..40`; rounded `temperature_geo <= -21` or `> 40` crashes with `KeyError` (`-25`, `-21`, `41`, `45`). Fix clamps `min(max(i, -20), 40)` to boundary intervals `1` and `10`. | `1 -> 0` | `patches/DEMAND-03.patch` |
| `CLIMADA-01` | `CLIMADA-project/climada_python` | High | `climada/entity/disc_rates/base.py:115-121` | `DiscRates.select()` uses `np.isin(self.years, year_range)`, preserving `self.years` order instead of `year_range` order and retaining duplicate years. Unsorted `DiscRates([2022, 2020, 2021], [0.20, 0.00, 0.10])` produces NPV **`266.6667`** vs expected **`290.9091`** (**`-8.33%`**) under `climada.util.finance.net_present_value`'s recurrence; duplicate years crash with `ValueError: Wrong input sizes 4, 4, 3.`. Fix indexes `[np.flatnonzero(self.years == y)[0] for y in year_range]` (matching `append()`'s `found[0]` convention) with `dtype=int`. | `1 -> 0` | `patches/CLIMADA-01.patch` |
| `CLIMADA-02` | `CLIMADA-project/climada_python` | High | `climada/util/yearsets.py:73-74` | `if not lam:` treats explicit `lam=0` / `0.0` as falsy and silently overrides it with `np.sum(imp.frequency)`. On `frequency=[0.5, 0.5]`, `lam=0`, `seed=0`, 3 sampled years yield `[2, 1, 1]` events instead of `[0, 0, 0]`. Fix checks `if lam is None:`. | `1 -> 0` | `patches/CLIMADA-02.patch` |
| `CLIMADA-03` | `CLIMADA-project/climada_python` | Medium | `climada/util/interpolation.py:129`, `climada/engine/impact.py:2395` | `np.squeeze(...)` collapses 1-element value arrays from shape `(1,)` to 0-D `()`, crashing both `preprocess_and_interpolate_ev` and `ImpactFreqCurve.interpolate` with `IndexError: too many indices for array: array is 0-dimensional, but 1 were indexed` (even though `_stepfunction_ev` supports length-1 arrays). Fix wraps both in `np.atleast_1d(...)`. | `1 -> 0` | `patches/CLIMADA-03.patch` |
| `CLIMADA-04` | `CLIMADA-project/climada_python` | Low-Medium | `climada/engine/impact.py:2174` | `Impact.concat` documents `imp_list` as `Iterable of climada.engine.impact.Impact`, but iterates over it multiple times; generators/iterators exhaust during `check_unique_attr("crs")` and crash with `StopIteration` at line 2187. Fix adds `imp_list = list(imp_list)`. | `1 -> 0` | `patches/CLIMADA-04.patch` |
| `CLIMADA-05` | `CLIMADA-project/climada_python` | Medium | `climada/engine/cost_benefit.py:1208-1215` | When `present_year == future_year` (`n_years == 1`), `CostBenefit._time_dependency_array(imp_time_depen)` computes `0 ** p / 0 ** p = [nan]` with a `RuntimeWarning`, propagating `NaN` into total risk and benefit calculations. Fix guards `if imp_time_depen and n_years > 1:` so single-year snapshots return `[1.0]`. | `1 -> 0` | `patches/CLIMADA-05.patch` |
| `IXMP4-01` | `iiasa/ixmp4` | Low-Medium | `ixmp4/core/meta.py:158` | `numpy_to_pytype()` checks `if value is np.nan:`. Identity comparison misses `float("nan")`, `np.float64("nan")`, and `np.float32("nan")`, breaking the ignore/delete-on-NaN contract exercised in `tests/core/test_meta.py:34`. Fix uses `if isinstance(value, (float, np.floating)) and np.isnan(value):`. *(See verification caveat below.)* | `1 -> 0` | `patches/IXMP4-01.patch` |

## Test & Patch Verification Matrix

Every `.patch` file passed `git apply --check` both individually and applied sequentially per repository, and all four clones were reverted cleanly (`DIRTY=0`).

| Repo | Environment | Unpatched New Tests | Patched Suite Result | Notes / Caveats |
|---|---|---|---|---|
| `oemof/cydets` | Python 3.12 (`venv-cydets`: `cydets==2.0`, `numpy==2.5.5`, `pandas==3.1.2`, `pytest==9.2.0`) | `1 failed, 40 deselected` (`test_soc_find_start_does_not_emit_non_peak_zero`) | `41 passed in 0.18s` (baseline `40 passed`) | Full upstream test suite run. |
| `oemof/oemof-demand` | Python 3.12 (`venv-demand`: `oemof-demand==0.2.3a3`, `numpy==2.5.5`, `pandas==3.1.2`, `pytest==9.2.0`) | `4 failed, 48 deselected` (incl. `test_dwd_try_missing_geopandas`) | `51 passed, 1 failed in 3.56s` (`--ignore=tests/test_examples.py`; no `matplotlib`) | Sole remaining failure is `test_find_try_region` because optional `geopandas` is absent; previously failed with `NameError`, now raises documented `ImportError`. |
| `CLIMADA-project/climada_python` | Python 3.12 (`venv-climada`: `numpy==2.5.5`, `scipy==1.18.1`, `pandas==3.1.2`, `pytest==9.2.0`) | `6 run, 3 failures, 3 errors` | `37 tests OK in 0.007s` (`TestChecker`, `TestConstructor`, `TestAppend`, `TestSelect`, `TestNetPresValue`, `TestYearSets`, `TestFitMethods`, `TestImpactConcat`, `TestFreqCurve`, plus `TestRiskFuncs.test_time_dependency_single_year`) | Heavy GIS/data deps (`gdal`, `cartopy`, `fiona`, `cfgrib`, `tables`, `h5py`, etc.) intentionally omitted on constrained disk; unit runner stubs missing optional modules at import time (plus `Entity.from_excel` / `Hazard.from_hdf5` / `climada.test.get_test_file` for module-level fixtures in `test_impact.py` and `test_cost_benefit.py`). Re-run full CI suite with real deps before any upstream submission. |
| `iiasa/ixmp4` | AST execution in `venv-cydets` (`numpy==2.5.5`) + `py_compile` | N/A (DB/API stack not installed) | `IXMP4-01_repro.py` exits `0`; `git apply --check` OK; `py_compile` OK on patched `meta.py` & `test_meta.py` | **Caveat**: full `ixmp4` runtime (`SQLAlchemy`, `psycopg[binary]`, `litestar`, `scse-toolkit`, `alembic`) was **not** installed. `tests/core/test_meta.py` hunk was syntax-checked only, not executed against a database/HTTP backend; `repros/IXMP4-01_repro.py` executes the real `numpy_to_pytype` AST node directly from `ixmp4/core/meta.py`. |

## Read-Only GitHub Deduplication Log

All queries ran read-only with `gh issue list` / `gh pr list` (`--state all --limit 50` or `--limit 20`) and `gh issue view` / `gh pr view`.

- **`oemof/cydets`**:
  - Listed entire issue/PR history (`4` issues: `#2, #5, #6, #7`; `14` PRs: `#1, #3, #4, #9-#19`), plus search `soc_find_start OR reversal OR symmetry OR t_start OR cycling OR narrow` (0 issues, 1 PR `#17` — version 2.0 integer positions, already merged in pinned SHA). Zero matches for `CYDETS-01`.
- **`oemof/oemof-demand`**:
  - Searched: combined `geopandas OR dwd_try OR find_try_region OR weighted_temperature OR np.roll OR intervals OR KeyError OR G25`, plus individual queries `temperature`, `dwd_try`, `interval`, `15min`, `NameError`, `KeyError`, `roll`, `heat_building`, `geopandas`, `geometric_series`.
  - Close matches inspected: **PR `#107` (OPEN, `maoji-y`)** — covers `src/oemof/demand/bdew/_profiles25.py` interval averaging (including Codex-assisted disclosure). Excluded `_profiles25.py` from this audit to avoid duplicating `#107`. Zero matches for `DEMAND-01`, `DEMAND-02`, or `DEMAND-03`.
- **`CLIMADA-project/climada_python`**:
  - Searched: combined `DiscRates OR impact_yearset OR lam OR preprocess_and_interpolate_ev OR _time_dependency_array OR Impact.concat`, plus individual queries `DiscRates`, `yearset`, `interpolate`, `time_dep`, `Impact.concat`, `squeeze`, `0-dimensional`, `lam=0`, `present_year`, `select`, `concat generator`.
  - Close matches inspected directly:
    - `#819` (CLOSED), `#820` (CLOSED), `#823` (MERGED): `sample_from_poisson` failing when `lam == 1`, unrelated to `impact_yearset`'s `if not lam:`.
    - `#703` (MERGED): `at_event` list-vs-array in `yearsets`.
    - `#1075` (MERGED): sampling without replacement / correction factor in `yearsets`.
    - `#1252` (MERGED): added `ImpactFreqCurve.interpolate` (did not address length-1 `np.squeeze`).
    - `#1174` (MERGED): skipped `ImpactForecast` test for `Impact.concat`.
    - `#933` (CLOSED): `impact_calc.py:412` inhomogeneous array shape, unrelated to `Impact.concat` generator exhaustion.
    - `#1362` (MERGED): `HazardForecast.from_xarray_raster` squeeze fix, unrelated to `interpolation.py` / `ImpactFreqCurve.interpolate`.
  - Zero matches for `CLIMADA-01..05`.
- **`iiasa/ixmp4`**:
  - Searched: `nan`, `meta`, `numpy_to_pytype`, `is np.nan`.
  - Close matches inspected directly: PR `#30` (MERGED — introduced `numpy_to_pytype` with `if value is np.nan:`), PR `#257` (CLOSED — datetime meta handling for `#256`). Zero matches for `IXMP4-01`.

## Upstream AI Policy Summary

- **`CLIMADA-project/climada_python` (`AI_POLICY.md`, merged via PR `#1342`)**:
  - Does not ban LLM development tools outright, but reserves the right to close LLM slop without review and ban bot-like automated mass PRs.
  - Submitter must certify they understand the code, hold copyright/legal right, and accept full technical and legal responsibility (`"An LLM wrote it"` is explicitly rejected).
  - **Verbatim rule**: *"Pull requests that have an LLM product listed as co-author can't be merged and will be closed without further discussion... If you used LLM tools during development, you may still submit – but you must remove any LLM co-author tags and take full ownership of every line."*
  - Target branch `develop` if unsure.
- **`oemof/cydets`, `oemof/oemof-demand`, `iiasa/ixmp4`**: No AI ban found in repo policy files or GitHub issue/PR searches. (`oemof/oemof-demand` PR `#107` explicitly discloses Codex assistance and remains open.)

## Skipped, Excluded, and Minor Non-Patched Notes

- **Skipped candidates**: `FZJ-IEK3-VSA/VencoPy` (404), `DLR-VE/vencopy` (404), `oemof/windpowerlib` (404), `tum-ens/rivus` (dormant since `2018-01-02`), `FZJ-IEK3-VSA/FINE` (`660 MB`, skipped for disk hygiene), `IAMconsortium/common-definitions` (YAML definitions, not Python code).
- **Excluded duplicate area**: `oemof/oemof-demand` `src/oemof/demand/bdew/_profiles25.py` (`G25` `:05` offset / interval averaging) — left untouched because open PR `#107` actively modifies `BDEW25Profile.__init__`.
- **Minor non-patched notes**:
  - `oemof/cydets` `src/cydets/algorithm.py:461-463`: `cycling()`'s docstring states *"only the most narrow precycle is kept"*, whereas lines 477-479 actually retain the **widest** precycle (which maximizes `doc` on nested cycles sharing a minimum, e.g., `[0, 1, 0.5, 0.8, 0, 0.6, 0.2, 1, 0]`: `doc=1.0` vs `0.6`). Do **not** invert lines 478-479; only the docstring wording contradicts the implementation.
  - `CLIMADA-project/climada_python` `climada/util/yearsets.py:317`: when `lam=0` is honored and default `correction_fac=True` is kept, `calculate_correction_fac` divides `imp_eai / 0.0` (`inf`, yielding `nan` scaled impacts). Left outside `CLIMADA-02`'s minimal 1-line fix; flagged in `pr_drafts/CLIMADA-02.md`.
  - `oemof/oemof-demand` `src/oemof/demand/bdew/heat_building.py`: `HeatBuilding` docs say `temperature` is a `pandas.Series` (passing an `np.ndarray` raises `AttributeError` on `.values` at line 354) — minor docstring/input-validation note, not patched.

## Quick Reproducer & Patch Commands

```bash
V=/tmp/rgw_oss_3/risk-iam-storage
A=projects/grid-computation/oss-audits-3/risk-iam-storage

# Run unpatched reproducers (each exits 1 unpatched, 0 patched):
$V/venv-cydets/bin/python  $A/repros/CYDETS-01_repro.py
$V/venv-demand/bin/python  $A/repros/DEMAND-01_repro.py
$V/venv-demand/bin/python  $A/repros/DEMAND-02_repro.py
$V/venv-demand/bin/python  $A/repros/DEMAND-03_repro.py
$V/venv-climada/bin/python $A/repros/CLIMADA-01_repro.py
$V/venv-climada/bin/python $A/repros/CLIMADA-02_repro.py
$V/venv-climada/bin/python $A/repros/CLIMADA-03_repro.py
$V/venv-climada/bin/python $A/repros/CLIMADA-04_repro.py
$V/venv-climada/bin/python $A/repros/CLIMADA-05_repro.py
$V/venv-cydets/bin/python  $A/repros/IXMP4-01_repro.py

# Check patches apply cleanly (individually or sequentially per repo):
git -C $V/cydets apply --check "$PWD/$A/patches/CYDETS-01.patch"
git -C $V/oemof-demand apply --check "$PWD/$A/patches/DEMAND-0"{1,2,3}".patch"
git -C $V/climada_python apply --check "$PWD/$A/patches/CLIMADA-0"{1,2,3,4,5}".patch"
git -C $V/ixmp4 apply --check "$PWD/$A/patches/IXMP4-01.patch"
```

Local gitignored PR drafts are stored in `workspace/agy/oss_3/risk-iam-storage/pr_drafts/<ID>.md`.
