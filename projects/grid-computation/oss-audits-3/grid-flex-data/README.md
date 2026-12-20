# Open-Source Grid Data, Validation, Climate-Energy & Flexibility Audits — Batch 3 (Wave 3)

Targeted local code audits, standalone reproducers, and minimal fix patches (each including an upstream-style `pytest` regression test) across four active Python repositories: `fboerman/entsoe-py`, `PowerGridModel/power-grid-model`, `Ouranosinc/xclim` (substituting for `DIW-Berlin/emobpy`, which returned `NOT FOUND`), and `citylearn-project/CityLearn`.

> **Epistemic status & external-action boundary**: These are **AI-authored local code audits** verified against pinned upstream commits and standalone reproducers in local virtualenvs (`2026-12-20T15:14Z`). They are **not** independent maintainer reviews, merged upstream fixes, real-world adoption, or realized emissions reductions. **Zero** external GitHub issues, pull requests, comments, forks, or reactions were opened. All 9 `.patch` files and 9 local PR drafts (in gitignored `workspace/agy/oss_3/grid-flex-data/pr_drafts/`) are strictly local proposals pending explicit owner authorization.

---

## 1. Audited Repositories & Summary (9 Verified, Unreported Bugs Across 4 Repos)

None of the 4 audited repositories overlap any previously audited repo (`PyPSA/PyPSA`, `pandapower`, `pvlib-python`, `oemof-solph`, `pandapipes`, `atlite`, `OCHRE`, `linopy`, `tespy`, `calliope`, `rdtools`, `floris`, `opendsm`, `wind-python/windpowerlib`, `FraunhoferIWES/foxes`, `pybamm-team/PyBaMM`, `oemof/demandlib`, `oemof/oemof-thermal`, `NatLabRockies/BLAST-Lite`, `NatLabRockies/HOPP`, `NatLabRockies/flasc`, `pvlib/solarfactors`, `NatLabRockies/reV`).

| Repository | License | Branch & Pinned SHA | Live `pushedAt` (UTC) | `archived` | Clone Size | Bugs Packaged |
| --- | --- | --- | --- | --- | ---: | --- |
| `fboerman/entsoe-py` | MIT | `master` @ `2de114ce6dba908dcf7e02179278371514ffcd9b` | `2026-11-24T22:31:53Z` | `false` | `6.7M` | **4** (`ENTSOE-01`..`04`) |
| `PowerGridModel/power-grid-model` | MPL-2.0 | `main` @ `889ed216b32b4372e2effd56237cfd710a8bb951` | `2026-12-18T10:46:10Z` | `false` | `19M` | **2** (`PGM-01`, `PGM-02`) |
| `Ouranosinc/xclim` | Apache-2.0 | `main` @ `856b29603c25e5a21f5eb323f9c7afcb3396dc6f` | `2026-12-18T20:48:52Z` | `false` | `7.1M` | **2** (`XCLIM-01`, `XCLIM-02`) |
| `citylearn-project/CityLearn` | MIT | `master` @ `8bd905f30acb10f71b4b345a154f2707c58af430` | `2026-12-19T14:26:02Z` | `false` | `1.4G` (`1.2G` in `data/`) | **1** (`CL-01`) |
| `DIW-Berlin/emobpy` *(unavailable)* | — | — | — | — | — | **0** (`gh repo view` returned `NOT FOUND`; substituted with `Ouranosinc/xclim`) |

| ID | Repo & Pinned SHA | Location | Severity | Root Cause | Quantified Modeled Distortion / Failure | Patch & Verification |
| --- | --- | --- | --- | --- | --- | --- |
| **ENTSOE-01** | `fboerman/entsoe-py` `2de114ce` | `entsoe/parsers.py:192-204` (`_calc_nett_and_drop_redundant_columns`) | High | (1) `if drop_redundant and len(df.columns.levels[-1]) == 1:` runs before `elif nett:`, dropping single-metric `Actual Consumption` without negating. (2) `per_plant=True, nett=True` iterates `df.columns.levels[-2]` to index level 0, though `name.reverse()` (`parsers.py:799`) orders `(plant, psrtype, metric)`. (3) `per_plant=True, include_eic=True, nett=True` places `eic` at level `-1` and `metric` at `-2`. | Case 1 returns **`[500.0, 600.0]`** instead of **`[-500.0, -600.0]`**; Case 2 raises **`KeyError: 'Hydro Pumped Storage'`**; Case 3 raises **`KeyError: 'Actual Aggregated'`**. | [`ENTSOE-01.patch`](patches/ENTSOE-01.patch) — [`ENTSOE-01_repro.py`](repros/ENTSOE-01_repro.py) exits `1` unpatched / `0` patched; offline pytest (4 tests incl. PR `#534` non-nett single-EIC guard): `3 failed, 1 passed` unpatched, `4 passed` patched. *(Note upstream no-offline-tests policy in §4.)* |
| **ENTSOE-02** | `fboerman/entsoe-py` `2de114ce` | `entsoe/parsers.py:424` (`_parse_aggregated_bids_timeseries`) | High | `for dt, point in zip(tx, points):` ignores XML `<position>`, unlike `_parse_activated_balancing_energy_prices_timeseries` (`parsers.py:624`). | When `position=2` is omitted, `position=3` (`300.0`) shifts to **`01:00Z`** instead of **`02:00Z`**, leaving `02:00Z` as `nan`. | [`ENTSOE-02.patch`](patches/ENTSOE-02.patch) — [`ENTSOE-02_repro.py`](repros/ENTSOE-02_repro.py) exits `1` unpatched / `0` patched; offline pytest fails unpatched, passes patched. |
| **ENTSOE-03** | `fboerman/entsoe-py` `2de114ce` | `entsoe/parsers.py:324` (`parse_imbalance_volumes`) | Medium-High | PR `#411` added `include_resolution=True`, but line 324 still runs `df = df.bfill(axis=1).iloc[:, 0]`, dropping `Resolution` and risking cross-column backfill of missing volumes with resolution values. | Returns **`Series`** with **`dtype=object`** instead of `DataFrame` with `['Imbalance Volume', 'Resolution']`. | [`ENTSOE-03.patch`](patches/ENTSOE-03.patch) — [`ENTSOE-03_repro.py`](repros/ENTSOE-03_repro.py) exits `1` unpatched / `0` patched; offline pytest (multi- & single-series): `2 failed` unpatched, `2 passed` patched (`include_resolution=False` `Series` contract unchanged). |
| **ENTSOE-04** | `fboerman/entsoe-py` `2de114ce` | `entsoe/series_parsers.py:79` (`_parse_datetimeindex`) | Medium | Daily/multi-day October DST fall-back trim checks `end.hour == start.hour + 1`, missing midnight wraparound (`23 -> 0`). | Europe/London `2025-10-25T23:00Z` to `2025-10-27T00:00Z` (`P1D`) emits **`len=2`** (`2025-10-25 23:00Z`, `2025-10-26 23:00Z`) instead of **`len=1`**. | [`ENTSOE-04.patch`](patches/ENTSOE-04.patch) — [`ENTSOE-04_repro.py`](repros/ENTSOE-04_repro.py) exits `1` unpatched / `0` patched; combined `entsoe-py` offline pytest (`01..04`): `8 passed, 8 warnings in 0.16s` (vs `7 failed, 1 passed` unpatched). |
| **PGM-01** | `PowerGridModel/power-grid-model` `889ed216` | `src/power_grid_model/validation/_rules.py:1004-1029` (`all_same_current_angle_measurement_type_on_terminal`) | High | `np.setdiff1d(measurement_sorted_indices, terminal_sorted_indices)` compares inverse indices from two unrelated `np.unique()` calls and indexes `sorted_values`. PR `#1004` only tested 2 sensors on one terminal (`measured_object=[3, 3]`). | `id=10,11` mixed on `obj=1` + `id=12` alone on `obj=2` flags **`ids=[12]`** instead of **`[10, 11]`**. | [`PGM-01.patch`](patches/PGM-01.patch) — [`PGM-01_repro.py`](repros/PGM-01_repro.py) exits `1` unpatched / `0` patched; new multi-terminal pytest fails unpatched, passes patched. |
| **PGM-02** | `PowerGridModel/power-grid-model` `889ed216` | `src/power_grid_model/validation/_rules.py:1172-1180` (`any_voltage_angle_measurement_if_global_current_measurement`) | High | Indexes `data[voltage_sensor_type]` without checking `voltage_sensor_type in data` (upstream test always passed empty `"bar"`/`"baz"` arrays). | Both no-voltage-sensor and `asym_voltage_sensor`-only cases crash with **`KeyError: sym_voltage_sensor`**. | [`PGM-02.patch`](patches/PGM-02.patch) — [`PGM-02_repro.py`](repros/PGM-02_repro.py) exits `1` unpatched / `0` patched; E2E `validate_input_data(..., CalculationType.state_estimation)` returns `['MissingVoltageAngleMeasurementError']`; combined `tests/unit/validation/` (`01+02`, `-o addopts=""`, C-ext overlay): **`344 passed, 71 skipped, 16 xfailed in 0.61s`** (vs `2 failed` new tests unpatched). |
| **XCLIM-01** | `Ouranosinc/xclim` `856b2960` | `src/xclim/compute/converters.py:3137-3146` (`_wind_power_factor`) | Medium-High | Missing `if np.isnan(v): return np.nan` guard inside `@vectorize`; all three `<` comparisons evaluate `False` for `NaN` and fall through to `return 0.0`. | `[0.0, 8.0, nan, 15.0] m/s` returns **`[0.0, 0.21777984, 0.0, 1.0]`** instead of **`[0.0, 0.21777984, nan, 1.0]`** in both compute and indicator layers. | [`XCLIM-01.patch`](patches/XCLIM-01.patch) — [`XCLIM-01_repro.py`](repros/XCLIM-01_repro.py) exits `1` unpatched / `0` patched; `tests/test_indices.py::TestWindPowerPotential::test_nan_preserved` fails unpatched, passes patched. |
| **XCLIM-02** | `Ouranosinc/xclim` `856b2960` | `src/xclim/compute/converters.py:3042` (`wind_power_potential`) | High | `@declare_units(air_density="[air_density]")` uses an undefined pint dimension (`src/xclim/data/variables.yml:18` defines `air_density` with `dimensions: "[density]"`). | Every call passing `air_density` (`1.225 kg/m^3`) crashes with **`ValueError: [air_density] is not defined as dimension in the pint UnitRegistry`** in both compute and indicator layers. | [`XCLIM-02.patch`](patches/XCLIM-02.patch) — [`XCLIM-02_repro.py`](repros/XCLIM-02_repro.py) exits `1` unpatched / `0` patched; combined `xclim` (`01+02`: `test_converters.py` + `test_wind.py` + `TestWindPowerPotential`): **`38 passed in 2.53s`** (vs `2 failed in 2.26s` new tests unpatched). |
| **CL-01** | `citylearn-project/CityLearn` `8bd905f3` | `citylearn/internal/kpi.py:1460-1480` (`CityLearnKPIService._ramping_final`) | Low-Medium *(latent internal helper)* | When `net_export=False`, differences are computed before masking `series < 0.0`, contradicting `CostFunction.ramping` (`citylearn/cost_function.py:48-61`). No current repository caller passes `net_export=False`, so zero bundled-dataset results change. | `[-10, 5, 8]`: **`18.0`** vs `8.0`; `[5, -10, 5]`: **`15.0`** vs `5.0` (`down_ramp=False`) and **`15.0`** vs `10.0` (`down_ramp=True`) — `4/4` mismatches. | [`CL-01.patch`](patches/CL-01.patch) — [`CL-01_repro.py`](repros/CL-01_repro.py) exits `1` unpatched / `0` patched; `test_ramping_kpi.py` `4 failed` unpatched; `test_ramping_kpi.py` + `test_equity_kpi_formulas.py` + `test_physics_invariants.py`: **`19 passed in 1.29s`**. *(Pre-existing `test_m12_m15_m16_...` fails unpatched & patched only due to missing optional `pyarrow`.)* |

---

## 2. Deduplication Query Log (Read-Only GitHub Searches, `2026-12-20T15:13Z`)

All searches used `gh issue list --repo <owner/repo> --state all --limit 50 --search "<q>"` and `gh pr list --repo <owner/repo> --state all --limit 50 --search "<q>"` (zero write calls):

| Repository | Query | Issues | PRs | Inspection Note |
| --- | --- | ---: | ---: | --- |
| `fboerman/entsoe-py` | `"nett"` | 9 | 3 | Includes `#126` (`CLOSED` 2021-08-14, pre-rewrite `Net Generation Calculation Bug`) and PR `#534` (`MERGED` 2026-11-16, added `drop_redundant=not include_eic`); all 3 `ENTSOE-01` failures persist on `2de114ce`. |
| `fboerman/entsoe-py` | `"Actual Consumption"` | 13 | 1 | Same `#126` / PR `#534` family; none report the single-metric `nett=True` sign inversion on `2de114ce`. |
| `fboerman/entsoe-py` | `"per_plant"` | 4 | 1 | PR `#534` (`MERGED`, non-nett EIC preservation); none report `per_plant=True, nett=True` `KeyError`. |
| `fboerman/entsoe-py` | `"include_eic"` | 4 | 1 | PR `#534` (`MERGED`); none report `per_plant=True, include_eic=True, nett=True` `KeyError`. |
| `fboerman/entsoe-py` | `"aggregated_bids"` | 1 | 2 | `#339` (`CLOSED`, API change), PR `#267` (`MERGED`, initial parser), PR `#296` (`MERGED`, decorator `if`-clause); none report ignored `<position>`. |
| `fboerman/entsoe-py` | `"imbalance_volumes"` | 0 | 0 | Clean |
| `fboerman/entsoe-py` | `"include_resolution"` | 2 | 3 | `#455`/`#457` (imbalance prices XML/zip), PR `#411` (`MERGED` 2025-07-23, introduced `include_resolution`), PR `#464` (`MERGED`, comma in position), PR `#465` (`CLOSED`, overlapping imbalance volumes). |
| `fboerman/entsoe-py` | `"end.hour"` | 2 | 0 | `#279`/`#280` (`CLOSED` 2023-11, introduced `end.hour == start.hour + 1` without `% 24`). |
| `fboerman/entsoe-py` | `"London DST"` | 0 | 0 | Clean |
| `fboerman/entsoe-py` | `"P1M"` | 4 | 1 | Includes **`#530`** (`CLOSED` 2026-11-16, `Erroneous timestamps`) — **excluded duplicate** (still persists on `2de114ce`, see §3). |
| `PowerGridModel/power-grid-model` | `"all_same_current_angle_measurement_type_on_terminal"` | 0 | 1 | PR `#1004` (`MERGED` 2025-05-27, single-terminal test only `measured_object=[3, 3]`). |
| `PowerGridModel/power-grid-model` | `"MixedCurrentAngleMeasurementTypeError"` | 0 | 0 | Clean |
| `PowerGridModel/power-grid-model` | `"any_voltage_angle_measurement_if_global_current_measurement"` | 0 | 0 | Clean (function added in PR `#996`, `MERGED` 2025-05-30). |
| `PowerGridModel/power-grid-model` | `"MissingVoltageAngleMeasurementError"` | 0 | 0 | Clean |
| `PowerGridModel/power-grid-model` | `"sym_voltage_sensor KeyError"` | 0 | 0 | Clean |
| `Ouranosinc/xclim` | `"wind_power_potential"` | 0 | 1 | PR `#1471` (`MERGED` 2023-09-28, initial indicator PR). |
| `Ouranosinc/xclim` | `"air_density"` | 0 | 0 | Clean |
| `Ouranosinc/xclim` | `"_wind_power_factor"` | 0 | 0 | Clean |
| `Ouranosinc/xclim` | `"degree_days_below_approximation"` | 0 | 0 | Note PR `#2498` (`MERGED` 2026-12-18) fixed two threshold-index bugs separately. |
| `citylearn-project/CityLearn` | `"_ramping_final"` | 0 | 0 | Clean |
| `citylearn-project/CityLearn` | `"ramping net_export"` | 0 | 0 | Clean |

*(Additional zero-hit / inspected background queries during discovery covered `parse_loads`, `dst`, `position`, `Resolution`, `bfill`, `MonthBegin`, `P1Y` on `entsoe-py`; `all_valid_clocks`, `ids_valid_in_update_data_set`, `not_all_missing`, `global_angle`, `asym_voltage_sensor`, `voltage_angle`, `current_sensor`, `MissingVoltageAngle` on `power-grid-model`; and `degree_days_above_approximation`, `wind power`, `wind_profile`, `density dimension`, `declare_units` on `xclim`.)*

---

## 3. Excluded Duplicates & Minor Unpackaged Observations

- **EXCLUDED duplicate — `fboerman/entsoe-py` `#530` (`CLOSED` 2026-11-16T17:07:35Z, `Erroneous timestamps`)**: `entsoe/series_parsers.py:108` (`P1M`/`P1Y` anchored `1MS`/`12MS` `MonthBegin` offset causes `2025-01-31T23:00Z + 0*1MS = 2025-02-01T23:00Z`, colliding with `position=2` and dropping Month 1, and shifts `P1Y` `2024-12-31T23:00Z` to `2025-01-01T23:00Z` / `2025-12-01T23:00Z`). Reported in `#530` and closed as supposedly fixed, **yet still persists on `2de114ce`** — recorded here to avoid duplicate reporting, not packaged as unreported.
- **Minor / unpackaged observations** (not reproduced as standalone patches in this batch):
  - `fboerman/entsoe-py`: `parse_loads(..., process_type='A31')` raises `ValueError: cannot reindex on an axis with duplicate labels` (`parsers.py:110-123`); `parse_installed_capacity_per_plant` discards `series.sort_index()` return value (`parsers.py:232`); `parse_offshore_unavailability` dict-overwrites duplicate asset names (`parsers.py:1007`); PR `#465` (`CLOSED`) notes overlapping imbalance volumes.
  - `PowerGridModel/power-grid-model`: `all_valid_clocks` (`_rules.py:968-971`) flags missing `clock = -128` as `TransformerClockError` (masked when `validate_required_values` runs first); `ids_valid_in_update_data_set` (`_rules.py:738`) contains a dead guard (`if np.all(id_field_is_nan) and not np.all(~id_field_is_nan):`).
  - `Ouranosinc/xclim`: `degree_days_above_approximation` (`_threshold.py:922-934`) returns `4.0` instead of `NaN` for `(tasmax=NaN, tasmin=20, tas=22, thresh=18)`; `degree_days_exceedance_date` (`_threshold.py:3272`) returns `never_reached=-1` on an all-`NaN` series. PR `#2498` (`MERGED` 2026-12-18) separately fixed two small threshold-index bugs.
  - `citylearn-project/CityLearn`: `CostFunction.one_minus_thermal_resilience` (`cost_function.py:322`) masks `power_outage <= 0.0` whereas `normalized_unserved_energy` (`cost_function.py:362`) masks `== 0.0`.

---

## 4. Upstream `CONTRIBUTING`, `AGENTS.md` & AI-Submission Policies

| Repository | Policy Files | Key Requirements Before Any Upstream PR |
| --- | --- | --- |
| `fboerman/entsoe-py` | `CONTRIBUTING.md` | AI assistance allowed with human verification; **no copy-pasted AI walls of text** ("will be closed and not read"). **Explicitly prohibits offline tests**: *"Never create offline tests, always integrate into the live ones."* Local patches include offline `tests/test_*_offline.py` strictly for credential-free local verification — drop those files and fold tests into live `tests/test_pandas.py` (with an API key) before submitting upstream. |
| `PowerGridModel/power-grid-model` | `.github/dco.yml`, `README.md:47` (no standalone `CONTRIBUTING.md` or `AI_POLICY.md`) | DCO sign-off required (`git commit -s`); `README.md:47` points to project-maintained AI agent skills (`power-grid-model-ai`). `pyproject.toml` sets `--cov-fail-under=95` in pytest `addopts` (pass `-o addopts=""` for subset runs). |
| `Ouranosinc/xclim` | `AI_POLICY.md`, `AGENTS.md` | PR descriptions **must be drafted by a human** (AI summaries rejected). Require `Assisted-by: <tool name>` commit trailer, AI disclosure under `### Other information:`, `CHANGELOG.rst` entry under `(unreleased)`, and forbid AI edits to CI/CD, `tox` configs, docs, or dotfiles. Requests repository code not be used for AI model training. |
| `citylearn-project/CityLearn` | `CONTRIBUTING.md`, `AGENTS.md` | DCO sign-off required (`git commit -s`). AI assistance allowed if a human reviews/understands/verifies every change and writes the PR description without assistant notes/paths/logs. New `.py` files need SPDX MIT headers; run `ruff check citylearn tests scripts/manual scripts/ci` and `git diff --check`. Bundled-dataset number changes require a versioned setting (`CL-01` changes zero bundled-dataset results). |

---

## 5. Reproduction Environments & Commands

All 4 clones under `/tmp/rgw_oss_3/grid-flex-data/` are kept clean (`git status --short` empty, `dirty=0`). Host disk headroom after Wave 3 setup: `11Gi` free on `/System/Volumes/Data`. Dedicated CPython `3.12.16` virtualenvs (`pytest==9.2.0`):
- `venv-entsoe` (`99M`): editable `entsoe-py==1.0.0`, `pandas==3.1.2`, `numpy==2.5.5`, `beautifulsoup4==4.15.0`
- `venv-pgm` (`47M`): PyPI wheel `power-grid-model==1.13.262` (with compiled `_core/power_grid_model_c` shared library; repo is **not** editable-installed so compiled `_core` is not shadowed), `numpy==2.5.5`
- `venv-xclim` (`426M`): editable `xclim==1.0.2-beta.8`, `xarray==2026.12.0`, `pint==0.26.2`, `numba==0.68.1`, `numpy==2.5.5`, `pandas==3.1.2`, plus `pooch`, `filelock`, `pip`, `pytest-xdist`, `h5netcdf`, `h5py` for upstream `conftest.py` (`v2025.4.29` cache fetched to `~/Library/Caches/xclim-testdata/`)
- `venv-citylearn` (`102M`): editable `citylearn==3.10.1`, `pandas==3.1.2`, `numpy==2.5.5`, `gymnasium==1.4.0` (no `pyarrow`/`torch`/`sklearn`/`ray`)

Every reproducer in `repros/` **exits `1` on unpatched `HEAD`** and **exits `0` after applying its patch**; all patches for each repo are disjoint and pass `git apply --check` both individually and sequentially:

```bash
ROOT="$PWD/projects/grid-computation/oss-audits-3/grid-flex-data"
B="/tmp/rgw_oss_3/grid-flex-data"

# 1. entsoe-py (offline verification only — upstream requires live tests)
git -C "$B/entsoe-py" apply "$ROOT/patches/ENTSOE-01.patch" "$ROOT/patches/ENTSOE-02.patch" "$ROOT/patches/ENTSOE-03.patch" "$ROOT/patches/ENTSOE-04.patch"
"$B/venv-entsoe/bin/pytest" -q "$B/entsoe-py/tests/test_generation_nett_offline.py" "$B/entsoe-py/tests/test_aggregated_bids_offline.py" "$B/entsoe-py/tests/test_imbalance_volumes_resolution_offline.py" "$B/entsoe-py/tests/test_datetimeindex_dst_offline.py"
git -C "$B/entsoe-py" reset --hard HEAD && git -C "$B/entsoe-py" clean -fd

# 2. power-grid-model (requires temporary overlay combining repo src/ + wheel _core/power_grid_model_c)
git -C "$B/power-grid-model" apply "$ROOT/patches/PGM-01.patch" "$ROOT/patches/PGM-02.patch"
# Set PYTHONPATH=<overlay> and run:
#   "$B/venv-pgm/bin/pytest" -q -o addopts="" "$B/power-grid-model/tests/unit/validation/"
git -C "$B/power-grid-model" reset --hard HEAD && git -C "$B/power-grid-model" clean -fd

# 3. xclim
git -C "$B/xclim" apply "$ROOT/patches/XCLIM-01.patch" "$ROOT/patches/XCLIM-02.patch"
"$B/venv-xclim/bin/pytest" -q -o addopts="" "$B/xclim/tests/test_converters.py" "$B/xclim/tests/test_wind.py" "$B/xclim/tests/test_indices.py::TestWindPowerPotential"
git -C "$B/xclim" reset --hard HEAD && git -C "$B/xclim" clean -fd

# 4. CityLearn
git -C "$B/CityLearn" apply "$ROOT/patches/CL-01.patch"
"$B/venv-citylearn/bin/pytest" -q -o addopts="" "$B/CityLearn/tests/unit/test_ramping_kpi.py" "$B/CityLearn/tests/unit/test_equity_kpi_formulas.py" "$B/CityLearn/tests/unit/test_physics_invariants.py"
git -C "$B/CityLearn" reset --hard HEAD && git -C "$B/CityLearn" clean -fd
```

Local gitignored PR drafts (not staged, not submitted):
- `workspace/agy/oss_3/grid-flex-data/pr_drafts/{ENTSOE-01,ENTSOE-02,ENTSOE-03,ENTSOE-04,PGM-01,PGM-02,XCLIM-01,XCLIM-02,CL-01}.md`
