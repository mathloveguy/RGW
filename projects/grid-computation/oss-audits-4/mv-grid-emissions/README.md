# M&V and Grid Emissions Audit (`oss-audits-4/mv-grid-emissions`)

> **Epistemic & submission status:** AI-authored local code audits only. No GitHub issues, PRs, comments, forks, or reactions were created. All 5 local patches and PR drafts remain **pending owner review and authorization**. Verification results reflect local Python execution against pinned public commits — not independent maintainer review, adoption, or measured climate effects.

## Target Pool & Scope Resolution

| Repository | Status | Branch & Pinned SHA (live `git ls-remote`) | License | Stars | Last Push (UTC) | `CONTRIBUTING*` / AI Policy |
|---|---|---|---|---:|---|---|
| `jdechalendar/gridemissions` | Audited (`3` bugs) | `main` @ `696838bc82c74aa40ab54206b36aec2026908a2d` | MIT (`LICENSE:1-3`) | 43 | `2024-07-25T10:25:28Z` | No `CONTRIBUTING*` file; no AI/LLM ban |
| `opendsm/eeweather` (redirect from `openeemeter/eeweather`) | Audited (`2` bugs) | `master` @ `5dd19599788fafd59d3e3c71086041465c943900` | Apache-2.0 (`pyproject.toml:11`) | 52 | `2026-12-08T00:02:07Z` | `CONTRIBUTING.md` welcomes PRs, PEP 8, tests; no AI/LLM ban |
| `openeemeter/eemeter` → `opendsm/opendsm` | **Excluded** | redirects to `opendsm/opendsm` (`master`) | Apache-2.0 | — | `2026-12-16T16:08:55Z` | Already audited; excluded per assignment scope |

Candidate lookup notes: `openeeameter/eemeter`, `recurve-fx/eemeter`, `open-ee-meter/eemeter`, `LBNL-ETA/EEMeter`, and `WattTime/pywatttime` returned HTTP 404. `opendsm/eeweather` was selected as the active, permissive, unaudited M&V weather-normalization replacement.

## Verified Unreported Bugs (`5` total, `251` patch lines)

| ID | Repo & Location | Root Cause | Measured Distortion / Crash (Unpatched → Patched) | Repro & Patch | Patch Lines |
|---|---|---|---|---|---:|
| `GRIDEM-01` | `jdechalendar/gridemissions` `src/gridemissions/load.py:261` | `GraphData.has_field()` passes `field=field` (whole list) instead of loop element `field=f` to `self.get_cols()`. | `gd.has_field(['TI', 'D', 'NG'], region='A')` returns `True` when `A` only has `D` (→ `False`); on 2-row data, downstream `check_balance('A')` crashes with `ValueError: operands could not be broadcast together with shapes (2,2) (2,0)` (→ `True`). | [GRIDEM-01_repro.py](repros/GRIDEM-01_repro.py) · [GRIDEM-01.patch](patches/GRIDEM-01.patch) | 39 |
| `GRIDEM-02` | `jdechalendar/gridemissions` `src/gridemissions/load.py:347` | `GraphData.check_generation_by_source()` calls `self.has_field(["NG"])` without `region=region`. | When region `B` has `NG` and region `A` has `COL` without `NG` (2-row frame), `check_generation_by_source('A')` crashes with `ValueError: operands could not be broadcast together with shapes (2,0) (2,)` (→ skips cleanly, returning `True`). On a 1-row frame, NumPy broadcasts `(1, 0)` with `(1,)` and silently returns `True`. | [GRIDEM-02_repro.py](repros/GRIDEM-02_repro.py) · [GRIDEM-02.patch](patches/GRIDEM-02.patch) | 35 |
| `GRIDEM-03` | `jdechalendar/gridemissions` `src/gridemissions/workflows.py:183-186` | `_update_dataset()` computes `n_new = len(df_new.index.difference(df_hist.index))` **after** overwriting `df_hist` with `pd.concat([df_new, df_hist.loc[old_rows, :]])`. | Always logs `n_new = 0` and `n_updated = len(df_new)`: `'Added: 0 / Updated: 3'` for 2 new + 1 overlapping row (→ `'Added: 2 / Updated: 1'`). | [GRIDEM-03_repro.py](repros/GRIDEM-03_repro.py) · [GRIDEM-03.patch](patches/GRIDEM-03.patch) | 53 |
| `EEW-01` | `opendsm/eeweather` `eeweather/sources/pipeline.py:271-276` | `_upsample()` uses `up = df.resample(offset).asfreq()`, stopping at the last hourly timestamp and dropping `slots - 1` trailing bins of the final hour for `sum` columns (`precipitation`, `snowfall`) after dividing by `slots`. | Hourly `[4.0, 8.0, 12.0]` mm (`24.0 mm` total): `30min` gives `5` rows totaling **`18.0000 mm`** (`-6.0000 mm`, `50%` of final hour lost); `15min` gives `9` rows totaling **`15.0000 mm`** (`-9.0000 mm`, `75%` of final hour lost). Patched: exact **`24.0000 mm`** (`6` and `12` rows). In mixed frames, point-in-time columns stay `NaN` on the trailing bins. | [EEW-01_repro.py](repros/EEW-01_repro.py) · [EEW-01.patch](patches/EEW-01.patch) | 62 |
| `EEW-02` | `opendsm/eeweather` `eeweather/sources/matching.py:400` | `select_station()` checks `fraction_coverage > min_fraction_coverage` instead of `>=`, contradicting its docstring ("at least `min_fraction_coverage`"). | Rejects exact `90%` (`9/10`) at `min_fraction_coverage=0.9` and rejects **`100%` (`10/10`) complete stations** at `min_fraction_coverage=1.0` (`selected=False` → `True`). | [EEW-02_repro.py](repros/EEW-02_repro.py) · [EEW-02.patch](patches/EEW-02.patch) | 62 |

Local gitignored PR drafts (not staged or committed) are stored outside `projects/` in `workspace/agy/oss-audits-4-drafts/mv-grid-emissions/pr_drafts/` (`GRIDEM-01..03.md` targeting `main`, `EEW-01..02.md` targeting `master`; zero local-path or attribution leaks verified).

## Verification Summary

Environment: Python `3.14.6` (`numpy==2.5.5`, `pandas==2.3.3`, `pytest==9.2.0`, `cvxpy==1.10.0`, `osqp==1.1.3`, `scipy==1.18.1`, `shapely==2.2.0`, `pyproj==3.8.0`, `syrupy==7.0.4`, `seaborn` for `gridemissions.viz` import in `workflows.py`).

- **Patch hygiene:** All 5 patches pass `git apply --check --whitespace=error` individually, stacked forward, and stacked in reverse (`DIRTY=0` restored on both clones).
- **Standalone reproducers:** All `5/5` reproducers exit `1` unpatched and exit `0` patched with the exact outputs tabulated above.
- **Added pytest regression tests (separate file per patch to avoid stack conflicts):**
  - `gridemissions` (`test/test_has_field.py`, `test/test_check_gen_by_source.py`, `test/test_update_dataset_counts.py`): **`3 failed in 0.93s`** unpatched → **`3 passed in 0.89s`** patched.
  - `eeweather` (`tests/sources/test_upsample_accumulation.py`, `tests/sources/test_select_station_boundary.py`): **`5 failed in 0.04s`** unpatched → **`5 passed in 0.01s`** patched.
- **Upstream offline test suites (patched clones):**
  - `jdechalendar/gridemissions` (`test_has_field.py`, `test_check_gen_by_source.py`, `test_update_dataset_counts.py`, `test_emissions.py`, `test_graphdata.py`, `test_graphdata2.py`, `test_workflows.py`, `test_configure.py`): **`30 passed, 1 failed, 20 warnings in 16.53s`** (`38 snapshots passed, 1 snapshot failed`). The sole failure, `test/test_workflows.py::test_opt_cleaner`, fails **identically on unpatched `HEAD`** (`1 failed, 4 deselected in 4.45s`, `AssertionError` snapshot mismatch while logging `All checks passed!` twice), attributable to solver/BLAS float drift under `osqp==1.1.3` / `cvxpy==1.10.0` / `numpy==2.5.5` vs the 2024 snapshot (`setup.py` comments `numpy==1.26.4` for 2024 `osqp`). Live EIA API test modules were not run.
  - `opendsm/eeweather` (`python -m pytest -o addopts="" -m "not live"` across `tests/sources/*`, `tests/test_location.py`, `tests/test_station.py`, `tests/test_cache.py`, `tests/test_exceptions.py`, with `filterwarnings=["error"]`): **`366 passed, 1 deselected in 7.40s`**, **`22 snapshots passed`**, `EXIT=0`. (`tests/build/*` and `tests/registry/*` were not executed in that invocation; `syrupy==7.0.4` ran cleanly despite `pyproject.toml` specifying `syrupy>=5,<6`.)

### How to Reproduce

Clone each repo cleanly at the pinned SHA above, then:

1. **`jdechalendar/gridemissions`:** Install editable without dependencies (`uv pip install --no-build-isolation --no-deps -e <ge_repo>`) because `src/gridemissions/__init__.py:23` calls `importlib.metadata.version("gridemissions")`; install `seaborn` for `GRIDEM-03` (`workflows.py` imports `gridemissions.viz`). Run `python repros/GRIDEM-0{1,2,3}_repro.py <ge_repo>`, then apply `patches/GRIDEM-0{1,2,3}.patch` and re-run.
2. **`opendsm/eeweather`:** Run `python repros/EEW-0{1,2}_repro.py <eew_repo>`, then apply `patches/EEW-0{1,2}.patch` and re-run. Run tests via `python -m pytest -o addopts="" -m "not live" ...` (working directory `<eew_repo>`).

## Read-Only GitHub Deduplication Log

No mutating `gh` commands were run.

- **`jdechalendar/gridemissions`** (total repo counts: `23` issues, `34` PRs — all listed with `--state all`): **0 duplicates** matching `has_field`, `check_generation_by_source`, or `_update_dataset`.
- **`opendsm/eeweather`** (total repo counts: `22` issues, `99` PRs): listed all `22` issues and `50` recent PRs, plus targeted `--state all --limit 50 --search` across both PRs and issues for:
  - `upsample` → PR `#107` `[CLOSED]` *"Label how much of a value was interpolated rather than observed"* (unrelated)
  - `min_fraction_coverage` → no matches
  - `select_station` → PR `#104` `[MERGED]` *"Redesign eeweather around a location-first, source-agnostic API"*; Issue `#29` `[CLOSED]` *"select_station breaks when some metadata values in rank_stations result are NaNs"* (unrelated)
  - `precipitation` → PR `#105` `[MERGED]` *"Serve gridded weather from NASA POWER through a location-keyed source"* (unrelated)
  - Result: **0 duplicates** for `EEW-01` or `EEW-02`.

## Verified-Clean Paths & Deferred Minor Observations

- **`jdechalendar/gridemissions`:**
  - Verified clean: `emissions.py:64-66, 149-152` algebraic signs (`Imp = (-ID).clip(min=0)` balances `TI + D = NG`).
  - Deferred minor observations (not patched): `emissions.py:77` mutates caller `F` in-place; `emissions.py:105` checks `api_module` arg rather than `self.api_module`; `workflows.py:94,109,113` `THRESH_DATE` inclusive on both pre/post slices; `ampd.py:144` uses `0.29329722222222` vs exact `0.29307107` MWh/MMBtu (`+0.077%`); `ampd.py:220` checks `"timed_out"` vs line `97` `"timedout"`; `eia_api_v2.py:311,322` mutable default `params={}` mutated with `api_key`; `clean.py:110` `f"{ba}_ID" in col` substring risk; `load.py:313` asymmetric `ID` partner edge case.
- **`opendsm/eeweather`:**
  - Verified clean: `nasa_power/source.py:301-318` `cell_for` longitude wraparound; `base.py:134-165` `parse_normals_csv` LST→UTC fold; `engine.py:217` `limit_direction="both"` intentional per CalTRACK 2.3.3.
  - Deferred minor observations (not patched): `matching.py:330-335` `combine_ranked_stations` mutates `rankings[0]["rank"]` in-place when `len == 1`; `pipeline.py:353` `data_gap_warnings` uses `index[1] - index[0]` for non-uniform `MS` offsets; `engine.py:534` `load_cached_data` assumes year suffix (observations-only); `ghcnh/source.py:102` `tz_localize("UTC")` assumes naive UTC.
