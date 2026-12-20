# Open-Source Emissions, Unit-Registry & Energy-Systems Audits — Batch 3 (`emissions-tools`)

Targeted local code audits, standalone reproducers, and minimal git fix patches across four previously unaudited open-source emissions-inventory, greenhouse-gas unit-conversion, energy-system optimization, and IAM-validation libraries.

> **Epistemic status & external-action boundary**: These are **AI-authored local code audits** verified against pinned upstream commits and standalone reproducers in isolated Python 3.12 virtualenvs under `/tmp/rgw_oss_3/emissions-tools/`. They are **not** independent maintainer reproductions, merged upstream fixes, or realized emissions reductions. **Zero** external GitHub issues, comments, forks, reactions, or pull requests were opened on any repository. All `.patch` files and PR drafts (8 local drafts in gitignored `workspace/agy/oss_3/emissions-tools/pr_drafts/`) are strictly local proposals pending explicit owner authorization.

---

## 1. Audited Repositories & Pinned Commits

All four repositories were shallow-cloned cleanly under `/tmp/rgw_oss_3/emissions-tools/`, left clean (`dirty=0`), and verified via `git ls-remote` to match live upstream `refs/heads/main` on `2026-12-20` (`DIW-Berlin/emobpy` returned 404 and `OSeMOSYS/otoole` had no commits since `2024-11-18`, so `TemoaProject/temoa` and `IAMconsortium/nomenclature` were selected; `pik-primap/primap2` redirects to `primap-community/primap2`):

| Repository | License | Branch | Pinned Commit SHA | Version / Notes | Confirmed Bugs |
| --- | --- | --- | --- | --- | --- |
| [`primap-community/primap2`](https://github.com/primap-community/primap2) | Apache-2.0 | `main` | `b02e590befa0f3af925e31f5a48727425205342d` | `0.14.0` (national GHG inventory compilation & CSG) | **2** (`PRIMAP-01..02`) |
| [`openscm/openscm-units`](https://github.com/openscm/openscm-units) | BSD-3-Clause | `main` | `c183647b146b06d99fb851a6f8a621dfaa27231f` | `0.6.4a1` (GHG/GWP Pint unit registry) | **1** (`OSCM-01`) |
| [`TemoaProject/temoa`](https://github.com/TemoaProject/temoa) | MIT | `main` | `2451dd9a76f08ead410e36a871302bffdfb0a239` | `4.1.0` (`CONTRIBUTING.md` targets PRs to `unstable`, live `bef0fa4eb10348d6fb2a0c2f452e93ab65bf0179`; both bugs confirmed on `unstable` as well) | **2** (`TEMOA-01..02`) |
| [`IAMconsortium/nomenclature`](https://github.com/IAMconsortium/nomenclature) | Apache-2.0 | `main` | `eb32ab9343f5fcf5a8c6d4de033a6345fb47ecb9` | `0.33.0` (IAMC codelist & data validation) | **3** (`NOM-01..03`) |

---

## 2. Verified, Unreported Bugs Summary (8 Bugs)

| ID | Repo & Pinned SHA | Location | Severity | Root Cause | Quantified Distortion (Unpatched vs Patched) | Patch, Repro & Test Result |
| --- | --- | --- | --- | --- | --- | --- |
| **PRIMAP-01** | `primap-community/primap2` `b02e590b` | `primap2/csg/_strategies/global_least_squares.py:105, 124-134` | High | `GlobalLSStrategy.fill` ignores `self.allow_negative` in both branches: with `allow_shift=True` it unconditionally rejects negative harmonized values; with `allow_shift=False` it never checks for negative values. | Case A (`allow_shift=True, allow_negative=True`, negative CO2 sink): raises `StrategyUnableToProcess` unpatched; patched fills `ts[0]=-5.0` (`-4.999999999999998`). Case B (`allow_shift=False, allow_negative=False`): silently fills **`ts[0]=-25.0`** unpatched; patched raises `StrategyUnableToProcess`. | [`primap_01.patch`](patches/primap_01.patch) / [`repro`](repros/primap_01_repro.py) — new assertions fail unpatched / pass patched; `pytest -q primap2/tests/csg/`: **`51 passed in 2.68s`** |
| **PRIMAP-02** | `primap-community/primap2` `b02e590b` | `primap2/_convert.py:191-192` | High | `DataArrayConversionAccessor._fill_category` hardcodes `"category (IPCC2006)"` instead of `new_dim` when handling multi-output conversion rules (`len(output_selection[new_dim]) > 1`). | Converting `category (A) → category (B)` with the repo's own `simple_categorisation_{a,b}.yaml` fixtures crashes with **`KeyError: 'category (IPCC2006)'`**; patched succeeds with `categories: ['1', '2', '3', '4', '5', 'A_(1+2)']`. | [`primap_02.patch`](patches/primap_02.patch) / [`repro`](repros/primap_02_repro.py) — new test fails unpatched (`KeyError`) / passes patched; `pytest -q primap2/tests/test_convert.py`: **`5 passed, 2 xpassed, 2 warnings in 1.37s`** |
| **OSCM-01** | `openscm/openscm-units` `c183647b` | `src/openscm_units/_unit_registry.py:403-406` | High | `_add_metric_conversions_from_df` skips `if math.isnan(val): continue` for gas `MIXTURES` (lines 417–418) but not for single-species rows in `metric_conversion.items()`. | Across the built-in `globalwarmingpotentials` table (`268` NaN cells across 11 metrics), **`236` species-metric pairs silently convert to `nan CO2 * megametric_ton / yr`** instead of raising `DimensionalityError` (e.g., `SARGWP100` `CFC13`: `64/68` NaNs; `AR4GWP100`: `42/46`; `AR6GWP100` `CH2Br2`: `14/18`). Patched: **`0`** silent NaN conversions. | [`oscm_01.patch`](patches/oscm_01.patch) / [`repro`](repros/oscm_01_repro.py) — new test fails unpatched (`DID NOT RAISE DimensionalityError`) / passes patched; `pytest -q tests/`: **`167 passed in 1.81s`** |
| **TEMOA-01** | `TemoaProject/temoa` `2451dd9a` (also on `unstable` `bef0fa4e`) | `temoa/extensions/unit_commitment/core/data_puller.py:207-261` | High | `poll_startup_cost_results` duplicates startup-emission cost computation and writes `CostType.EMISS` / `CostType.D_EMISS` into `exchange_costs` whenever `'-' in r`, while `poll_emissions` (`table_data_puller.py:573-599`) already includes `uc.poll_emission_results` in `emission_entries` (merged into `regular_entries`). `TableWriter._insert_cost_results` writes both ledgers to `output_cost`. | For exchange tech `R1-R2` (`3 starts × 10 cap × 2 emiss × 5 $/emiss × 1 yr = 300.00`): `output_cost` writes `('R1', 150.0), ('R2', 150.0), ('R1-R2', 300.0)` → **`SUM(emiss)=600.00, SUM(d_emiss)=600.00` (2.00× double-count)**. Patched: single row `('R1-R2', 300.0, 300.0)` (**`1.00×`**). | [`temoa_01.patch`](patches/temoa_01.patch) / [`repro`](repros/temoa_01_repro.py) — new test fails unpatched / passes patched; `pytest -q tests/test_unit_commitment_exchange_emissions.py tests/test_exchange_cost_ledger.py tests/test_emission_results.py`: **`32 passed in 0.49s`** |
| **TEMOA-02** | `TemoaProject/temoa` `2451dd9a` (also on `unstable` `bef0fa4e`) | `temoa/extensions/modeling_to_generate_alternatives/mga_sequencer.py:209`, `temoa/extensions/single_vector_mga/sv_mga_sequencer.py:120, 176, 183` | High | Both sequencers rebuild `cost_expression = total_cost_rule(instance)` after solving `instance.total_cost`, silently dropping `BuildAction`-appended extension costs (`unit_commitment` startup/startup-emission costs; `economies_of_scale` invest/fixed/variable costs) while RHS `tot_cost` retains them. Note: on `unstable`, PR `#392` even commented *"# Retain the choice-score cap, including the hurdle and extension costs."* above `total_cost_rule(instance)`. | On `test_week.sql` (linearized `unit_commitment`, `cost_epsilon=0.0`): `base_cost=1467.5438`, `total_cost_rule=1385.6972` (omits **`81.8465`**, **`5.58%`**). Secondary solve inside real `SvMgaSequencer.start()` maximizing startups reaches true cost **`1658.0200` (`+12.98%` over budget)** while logging `1467.54`. Patched (`instance.total_cost.expr`): **`1467.5438` (`-0.00%`)**. | [`temoa_02.patch`](patches/temoa_02.patch) / [`repro`](repros/temoa_02_repro.py) — new test fails unpatched (`1658.02 != 1467.54`) / passes patched; `pytest -q tests/test_mga_cost_cap.py tests/test_hull.py tests/test_extensions.py`: **`24 passed in 1.19s`** |
| **NOM-01** | `IAMconsortium/nomenclature` `eb32ab93` | `nomenclature/processor/data_validator.py:68-69` | High | `DataValidationValue.tolerance` computes `self.value * self.rtol + self.atol` instead of `abs(self.value) * self.rtol + self.atol`. | For net-negative CO2 / CDR target `value=-100.0, rtol=0.1`: computes **`tolerance=-10.0`**, inverted bounds **`lower_bound=-90.0 > upper_bound=-110.0`**, failing exact match `-100.0` twice with `DataValidationError`. Patched: `tolerance=10.0`, `lower_bound=-110.0`, `upper_bound=-90.0`, passes `DataValidator.apply()`. | [`nom_01.patch`](patches/nom_01.patch) / [`repro`](repros/nom_01_repro.py) — new test fails unpatched / passes patched; `pytest -q tests/test_validate_data.py`: **`19 passed, 53 warnings in 0.19s`** |
| **NOM-02** | `IAMconsortium/nomenclature` `eb32ab93` | `nomenclature/processor/data_validator.py:352-353` | Medium | `DataValidator.apply` unconditionally runs `pd.concat(output_list).to_excel(self.output_path, index=False)` when `self.output_path` is set, without checking whether `output_list` is non-empty. | Passing validation (`0` failed rows) with `output_path` set crashes with **`ValueError: No objects to concatenate`**. Patched (`if self.output_path and output_list:`): returns `df` cleanly without crashing. | [`nom_02.patch`](patches/nom_02.patch) / [`repro`](repros/nom_02_repro.py) — new test fails unpatched (`ValueError`) / passes patched; `pytest -q tests/test_validate_data.py`: **`19 passed, 53 warnings in 0.19s`** |
| **NOM-03** | `IAMconsortium/nomenclature` `eb32ab93` | `nomenclature/codelist.py:639-641` | Medium | `CodeList.filter_codes` passes `getattr(code, attr, None)` into `check_attribute_match`, which calls `re.match(pattern, code_value)` without guarding `code_value is None`. | String filter `include={"description": "hello"}` against codes where one omits `description` crashes with **`TypeError: expected string or bytes-like object, got 'NoneType'`** (same for nonexistent attributes). Patched: returns `False` for `None` and matches `['A']`. | [`nom_03.patch`](patches/nom_03.patch) / [`repro`](repros/nom_03_repro.py) — new test fails unpatched (`TypeError`) / passes patched; `pytest -q tests/test_codelist.py`: **`51 passed, 5 warnings in 15.51s`** |

> **Patch composition**: Every patch passes `git apply --check` both **individually** and **combined per repository** (`PRIMAP-01+02`, `OSCM-01`, `NOM-01+02+03`, `TEMOA-01+02`) against pinned `HEAD`.

---

## 3. Deduplication Query Log (Read-Only GitHub Searches, `2026-12-20`)

All searches used `gh issue list --repo <owner/repo> --state all --limit 50 --search "<q>"` and matching `gh pr list` calls; close matches were inspected directly via `gh issue view` / `gh pr view` / `gh pr diff` / `gh api`:

- **`primap-community/primap2`**:
  - `"GlobalLSStrategy"` (1 issue `#296` closed — processing-info logging when no overlap, inspected; 1 PR `#227`), `"allow_negative"` (0 issues; 1 PR `#288` introducing `LocalTrendsStrategy`, inspected), `"global_least_squares"` (0/0).
  - `"_fill_category"` (0/0), `"category (IPCC2006)"` (4 issues `#6, #83, #254, #19`; 6 PRs `#396, #269, #284, #199, #33, #29` — none report hardcoded `"category (IPCC2006)"`).
  - `"convert_to_gwp"` (1 issue `#181`, 1 PR `#391` — checked feature PR).
- **`openscm/openscm-units`**:
  - Full issue list (20 issues total, open + closed): none report NaN single-species GWP conversions (`#36` higher-order units, `#62` molecular weights, `#74` start fresh).
  - `"isnan"` (0/0), `"globalwarmingpotentials"` (0 issues; 3 PRs `#51, #29, #30`), `"SARGWP100"` (1 issue `#32`; 0 PRs), `"AR6GWP100"` (1 issue `#36`; 0 PRs), `"CFC13"` (0/0), `"CH2Br2"` (0/0), `"nan OR missing OR undefined"` (24 PRs, none skip NaN single-species rows).
- **`TemoaProject/temoa`**:
  - `"startup emission"` (3 issues `#386, #398, #391` — `#386` season-day weighting fixed in `#387`, `#398` myopic discounting fixed in `#399`), `"double count OR double-count OR poll_startup_cost"` (0/0), `"exchange_tech_cost_ledger OR split"` (3 unrelated issues `#397, #386, #214`).
  - `"total_cost_rule OR cost_cap OR mga"` (3 issues `#408` objective-interface design issue inspected in full, `#395` myopic UC output, `#21` closed old MGA), `"mga OR startup OR unit_commitment"` (PRs `#421` hull/reporting inspected — does not touch `total_cost_rule`, `#423, #422, #426, #399, #396, #392, #387, #350`). Verified via `gh api compare/main...unstable` and `contents/...?ref=unstable` that **both** `TEMOA-01` and `TEMOA-02` remain present on `unstable` (`bef0fa4e`).
- **`IAMconsortium/nomenclature`**:
  - `"DataValidationValue"` (1 issue `#542`; 2 PRs `#575, #532`), `"tolerance"` (1 issue `#471`; 4 PRs `#477, #370, #371, #237` — PR `#371` diff inspected: originally introduced `self.value * self.rtol + self.atol`), `"rtol"` (1 issue `#597`; 6 PRs incl. open `#604`, files checked — `MetaValidator` refactor).
  - `"output_path"` (0 issues; 3 PRs `#575, #532, #484` — PR `#484` diff inspected: introduced unguarded `pd.concat(output_list).to_excel`), `"No objects to concatenate"` (0/0), `"lower_bound"` (3 issues; 10 PRs), `"upper_bound"` (2 issues; 11 PRs).
  - `"check_attribute_match"` (0/0), `"filter_codes"` (0 issues; 2 PRs `#573, #489` — PR `#573` diff inspected: adds include validation only, no `None` guard).

---

## 4. Negative Findings, Rejected Leads & Already-Fixed Issues

| Repository | Location / Topic | Disposition | Evidence / Reason |
| --- | --- | --- | --- |
| `primap-community/primap2` | `primap2/_convert.py:186,195` (`rhs.sum` multiplying 1→N totals by N) | **Intentional (approved)** | Explicitly reviewed and approved in PR `#284` and asserted in `primap2/tests/test_convert.py:74,81,99` (`8.0/2.0/5.0` from `1.0`). |
| `primap-community/primap2` | `primap2/_aggregate.py:453-456` (`_all_vars_all_dimensions`) | Not a bug | Because every variable's dims are a subset of `self._ds.dims`, `len(var.dims) == len(self._ds.dims)` is equivalent to `set(var.dims) == set(self._ds.dims)`. |
| `primap-community/primap2` | `fill_all_na` on quantified DataArray / `convert_to_mass(CH4)` | Clean | Verified working (`Quantity([0., 0.], "gigagram * CO2 / yr")`, `0.03584229 gigagram * CH4 / yr`). |
| `openscm/openscm-units` | `N2O_conversions` (`14/44`, `1 g N → 2 g N2ON`) | **Intentional (approved)** | Explicitly discussed and approved in PR `#25`; `tests/unit/test_units.py:37-38` asserts `28 / 14`. |
| `openscm/openscm-units` | Mixtures sum/units, joint-unit collisions, GWP species lookup | Clean | `0` mixture sums `!= 100%`, `0` `str(c.units)` mismatches vs `gwp.as_frame()`, `0` pint collisions on `tCO2`/`MtC`/`TgCH4`, `0` missing core GWP species. |
| `TemoaProject/temoa` | `extensions/unit_commitment/components/startup.py:130` (missing `myopic_discounting_year`) | **Already fixed on `unstable`** | Reported in `#398` and merged to `unstable` in PR `#399` (`main` lags `unstable`). |
| `TemoaProject/temoa` | `temoa/_internal/exchange_tech_cost_ledger.py:57` (`if not r1 and r2:`) | Minor / not packaged | Operator-precedence typo: rejects `'-B'` with `ValueError` but accepts `'A-'` as `('A', '')`. Not packaged to keep wave focused on optimization/accounting bugs. |
| `TemoaProject/temoa` | `extensions/myopic/myopic_sequencer.py:336-339` (`SUM` without `COALESCE`) | Low impact / not packaged | `table_writer.py:790-793` writes `0`, and line 340 guards `if total_cost is not None else 0.0`. |

---

## 5. Test-Suite & Environment Notes

- **`IAMconsortium/nomenclature` Pint diskcache**: On this host, shared `~/Library/Caches/pint` referenced a removed Wave 1 virtualenv path, causing `FileNotFoundError` in `iam_units`. All `nomenclature` commands pass `IAM_UNITS_CACHE="/tmp/rgw_oss_3/emissions-tools/.iam_units_cache"`.
- **`IAMconsortium/nomenclature` working directory**: `tests/test_validate_data.py:174` calls `data_file.relative_to(Path.cwd())`, so pytest must run with `cwd=/tmp/rgw_oss_3/emissions-tools/nomenclature`. Baseline `tests/test_validate_data.py tests/test_validation.py tests/test_codelist.py`: `83 passed, 104 warnings in 18.38s` (warnings are `Pandas4Warning` / SQLAlchemy deprecations).
- **`IAMconsortium/nomenclature` CRLF**: `tests/test_codelist.py` uses CRLF (`834/834` lines); `nom_03.patch` preserves CRLF line endings cleanly.
- **`TemoaProject/temoa` `unit_commitment` solver**: `appsi_highs` and `highs` are both available in `venv-temoa`; `temoa_02_repro.py` and `tests/test_mga_cost_cap.py` set `UPDATE unit_commitment SET linearized = 1` on a temp SQLite copy of `test_week.sql` for deterministic `<1.3s` LP solves (`test_week.sql` integer MILP takes >30s on second solve).
- **`openscm/openscm-units`**: Baseline full `tests/` suite `165 passed in 6.19s`; with `OSCM-01` applied `167 passed in 1.81s`.

---

## 6. Upstream Contribution & AI-Submission Policies

- **`primap-community/primap2`**: `CONTRIBUTING.md` welcomes PRs; `.github/PULL_REQUEST_TEMPLATE.md` requests tests, docs, and `changelog/{pr}.thing.md`. No explicit AI ban found.
- **`openscm/openscm-units`**: No `CONTRIBUTING.md` or explicit AI ban found; `.github/pull_request_template.md` requests tests, docs, and a `changelog/` entry (`pyproject.toml` configures strict mypy, ruff numpy docstrings, 90% coverage).
- **`TemoaProject/temoa`**: `CONTRIBUTING.md` requires tests, mypy, ruff (`single` quotes, line length 100), Conventional Commits, opening an issue first for significant changes, and **targeting PRs to `unstable` (not `main`)**. No explicit AI ban found.
- **`IAMconsortium/nomenclature`**: **Open issue `#628`** (*"Add guidelines on LLM use in DEVELOPING.rst"*, opened `2026-12-09`, no body/comments yet) — check final policy before any external submission.

---

## 7. Quick Reproduction Commands

```bash
# Environments under /tmp/rgw_oss_3/emissions-tools/: venv-primap2, venv-openscm-units, venv-temoa, venv-nomenclature (Python 3.12)
R=projects/grid-computation/oss-audits-3/emissions-tools/repros
P=projects/grid-computation/oss-audits-3/emissions-tools/patches

# Run reproducers against unpatched HEAD (each expects EXIT=1):
/tmp/rgw_oss_3/emissions-tools/venv-primap2/bin/python $R/primap_01_repro.py
/tmp/rgw_oss_3/emissions-tools/venv-primap2/bin/python $R/primap_02_repro.py
/tmp/rgw_oss_3/emissions-tools/venv-openscm-units/bin/python $R/oscm_01_repro.py
/tmp/rgw_oss_3/emissions-tools/venv-temoa/bin/python $R/temoa_01_repro.py
/tmp/rgw_oss_3/emissions-tools/venv-temoa/bin/python $R/temoa_02_repro.py
IAM_UNITS_CACHE=/tmp/rgw_oss_3/emissions-tools/.iam_units_cache /tmp/rgw_oss_3/emissions-tools/venv-nomenclature/bin/python $R/nom_01_repro.py
IAM_UNITS_CACHE=/tmp/rgw_oss_3/emissions-tools/.iam_units_cache /tmp/rgw_oss_3/emissions-tools/venv-nomenclature/bin/python $R/nom_02_repro.py
IAM_UNITS_CACHE=/tmp/rgw_oss_3/emissions-tools/.iam_units_cache /tmp/rgw_oss_3/emissions-tools/venv-nomenclature/bin/python $R/nom_03_repro.py

# Apply a patch, verify reproducer & pytest, then revert cleanly (example: openscm-units):
git -C /tmp/rgw_oss_3/emissions-tools/openscm-units apply $P/oscm_01.patch
/tmp/rgw_oss_3/emissions-tools/venv-openscm-units/bin/python $R/oscm_01_repro.py
(cd /tmp/rgw_oss_3/emissions-tools/openscm-units && /tmp/rgw_oss_3/emissions-tools/venv-openscm-units/bin/pytest -q tests/)
git -C /tmp/rgw_oss_3/emissions-tools/openscm-units checkout -- .
```
