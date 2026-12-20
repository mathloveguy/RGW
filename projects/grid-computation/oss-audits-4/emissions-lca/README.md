# Open-Source Emissions, IAM Infilling, MRIO & LCA Audits — Batch 4 (`emissions-lca`)

Targeted local code audits, standalone reproducers, and minimal git fix patches across four previously unaudited open-source electricity-emissions, IAM downscaling/infilling, multi-regional input-output (MRIO), and life-cycle assessment (LCA) libraries.

> **Epistemic status & external-action boundary**: These are **AI-authored local code audits** verified against pinned live upstream commits and standalone reproducers in isolated Python 3.11 virtualenvs under `/tmp/rgw_oss_4/emissions-lca/`. They are **not** independent maintainer reproductions, merged upstream fixes, actual deployments, or measured emissions reductions. **Zero** external GitHub issues, comments, forks, reactions, or pull requests were opened on any repository. All 8 `.patch` files and 8 local drafts (in gitignored `workspace/agy/oss-audits-4-drafts/emissions-lca/`) are strictly local proposals pending explicit owner authorization.

---

## 1. Audited Repositories & Pinned Commits

All four repositories were shallow-cloned (`--depth 1`) under `/tmp/rgw_oss_4/emissions-lca/`, verified via `git ls-remote` to match live upstream default-branch `HEAD` on `2026-12-21`, and left clean (`DIRTY=0`). Note two resolved repository paths from the initial target list: `IAMconsortium/silicone` -> `GranthamImperial/silicone`, and `brightway-lca/brightway25-calc` -> `brightway-lca/brightway2-calc`.

| Repository | License | Branch | Pinned Commit SHA | Domain | Confirmed Bugs |
| --- | --- | --- | --- | --- | --- |
| [`singularity-energy/open-grid-emissions`](https://github.com/singularity-energy/open-grid-emissions) | MIT | `main` | `ed4d7a0820752c70d5c62fb7af74696e6157c4fa` | Hourly US grid generation & consumed emissions | **2** (`OGE-01..02`) |
| [`GranthamImperial/silicone`](https://github.com/GranthamImperial/silicone) | BSD-3-Clause | `master` | `bdf982f527373558dc8f91a38dd1b7cee023b957` | IAM emissions infilling & scenario crunchers | **2** (`SIL-01..02`) |
| [`IndEcol/pymrio`](https://github.com/IndEcol/pymrio) | **LGPL-3.0** | `master` | `ed59ca6ca3960f358af07a5c53c719461e976a61` | Environmentally extended MRIO accounting | **2** (`PYMRIO-01..02`) |
| [`brightway-lca/brightway2-calc`](https://github.com/brightway-lca/brightway2-calc) | BSD-3-Clause | `main` | `98c9293dd46c357fc21713078a2efa323fe03f94` | Brightway matrix LCA & Monte Carlo engine | **2** (`BW2C-01..02`) |

---

## 2. Verified, Unreported Bugs Summary (8 Bugs)

| ID | Repo & Pinned SHA | Location | Severity | Root Cause | Quantified Distortion (Unpatched -> Patched) | Patch / Repro |
| --- | --- | --- | --- | --- | --- | --- |
| **OGE-01** | `open-grid-emissions` `ed4d7a08` | `src/oge/consumed.py:467-498` | High | `HourlyConsumed.output_results()` sums `emission_col` skipping `NaN` (unsolved hours) while summing `net_consumed_mwh` across all hours, and `.sum()` defaults to `min_count=0`. | 1/4 equal-demand hours unsolved (`1000 lb/MWh` solved hours): monthly & annual CO₂ rate **`750.00 lb/MWh` (-25.00%)** -> **`1000.00 lb/MWh` (+0.00%)**; all-`NaN` NOx period **`0.0`** -> **`nan`**. | [`OGE-01.patch`](patches/OGE-01.patch) / [`OGE-01_repro.py`](repros/OGE-01_repro.py) |
| **OGE-02** | `open-grid-emissions` `ed4d7a08` | `src/oge/emissions.py:138-140` | Medium | `add_geothermal_emission_factors()` aggregates generator rows via `groupby("plant_id_eia", dropna=False).sum()` without `min_count=1`, turning all-missing plant EFs into zeros (violating `CONTRIBUTING.md`). | All-`NaN` 2-generator plant (`plant_frac=[0.6, 0.4]`): CO₂, NOx, and SO₂ all **`0.0 lb/MMBtu`** -> **`nan`**. (Partial-`NaN` generator renormalization left unchanged.) | [`OGE-02.patch`](patches/OGE-02.patch) / [`OGE-02_repro.py`](repros/OGE-02_repro.py) |
| **SIL-01** | `silicone` `bdf982f5` | `src/silicone/database_crunchers/time_dep_ratio.py:211 vs 225` | High | For `x == 0` (e.g. net-zero CO₂ in 2050), sign validation maps `0 -> "pos"` while multiplication maps `0 -> "neg"`. | Positive-only infiller DB: `0.0 * NaN` causes `pyam.IamDataFrame` to **silently drop the 2050 row** (`columns=[2020]`) -> **`2050=0.0`**. Negative-only DB: raises **`ValueError`** -> **`2050=0.0`**. | [`SIL-01.patch`](patches/SIL-01.patch) / [`SIL-01_repro.py`](repros/SIL-01_repro.py) |
| **SIL-02** | `silicone` `bdf982f5` | `src/silicone/database_crunchers/rms_closest.py:256-273, 298-311` | High | `_filter_for_overlap()` checks `value_counts() == len(leaders)` without counting distinct `variable` names; `_select_closest()` uses `fill_value=0` when summing per-variable RMS errors. | 2-leader (`CO2`, `CH4`) case where `MissingCH4` has 2 regions of `CO2` and 0 rows of `CH4`: assigns `0.0` error to missing `CH4` and selects **`999.0 kt N2O/yr`** over complete closer scenario **`1.0`** (**999.0× distortion**). | [`SIL-02.patch`](patches/SIL-02.patch) / [`SIL-02_repro.py`](repros/SIL-02_repro.py) |
| **PYMRIO-01** | `pymrio` `ed59ca6c` | `pymrio/core/mriosystem.py:978-990, 3182-3237` | High | `D_imp`/`D_exp` are omitted from `Extension.__non_agg_attributes__`, so `IOSystem.aggregate()` linearly sums them across merged regions, counting intra-regional trade as international imports/exports. | `pymrio.load_test().calc_all()`: `region_agg="global"` gives `D_imp_reg = D_exp_reg =` **`[509616409.14, 242120931.91]`** (**100%** of global trade) -> **`[0.0, 0.0]`**; 2-region `["A"]*3+["B"]*3` inflates `D_imp_reg` **`1.77×–3.58×`** (exact ratios below) -> **`1.0×`**. | [`PYMRIO-01.patch`](patches/PYMRIO-01.patch) / [`PYMRIO-01_repro.py`](repros/PYMRIO-01_repro.py) |
| **PYMRIO-02** | `pymrio` `ed59ca6c` | `pymrio/tools/iomath.py:171, 212, 298` | High | `recix[recix == np.inf] = 0` fails to clear `-np.inf` from `1 / (-0.0)`, contaminating `calc_A`, `calc_B`, `calc_G` (and `calc_S`, `calc_S_Y` via `calc_A`). | `x=[[20.0],[-0.0]]`: `calc_A -> [[0.5, nan],[0.25, nan]]`, `calc_B -> [[0.5, 0.0],[-inf, nan]]`, `calc_G -> [[1.0,-0.0],[nan, nan]]` -> all finite `0.0` (patched with `np.isinf`). | [`PYMRIO-02.patch`](patches/PYMRIO-02.patch) / [`PYMRIO-02_repro.py`](repros/PYMRIO-02_repro.py) |
| **BW2C-01** | `brightway2-calc` `98c9293d` | `src/bw2calc/caching_lca.py:19, 34` | High | `lci_calculation()` passes scalar `key` instead of `[key]` to `ResultCache.add(...)`, `__next__()` calls `super().__next__(self)`, and `value == 0` divides by zero poisoning the cache. | Crashes on first `lci()` (`TypeError: object of type 'int' has no len()`); crashes on `next(lca)`; poisons cache on zero demand -> all three work (`supply=[1.0]`, `cache[0]=[0.5]`; `0.0` skipped; `next()` resets cache to `[0.25]`). | [`BW2C-01.patch`](patches/BW2C-01.patch) / [`BW2C-01_repro.py`](repros/BW2C-01_repro.py) |
| **BW2C-02** | `brightway2-calc` `98c9293d` | `src/bw2calc/partitioned_lca.py:263-267` | High | `group_name.startswith(sn + "_")` matches any stochastic database sharing `static_db + "_"` as a prefix. | `static_databases=["bg"]` with stochastic `"bg_extra"`: `static_packages=['bg', 'bg_extra']`, `stochastic_packages=[]` (suppressing MC sampling on `"bg_extra"`) -> `['bg']` and `['bg_extra']`. | [`BW2C-02.patch`](patches/BW2C-02.patch) / [`BW2C-02_repro.py`](repros/BW2C-02_repro.py) |

### Detailed `PYMRIO-01` Numbers & Design Trade-Off (Option A vs Option B)

On `pymrio.load_test().calc_all()` with `region_agg=["A", "A", "A", "B", "B", "B"]`:
- Unpatched `D_imp_reg`: `emission_type1, air` = `2.728749e+08` (A), `2.367415e+08` (B); `emission_type2, water` = `7.490488e+07` (A), `1.672160e+08` (B).
- Freshly recomputed `D_imp_reg`: `emission_type1, air` = `1.543808e+08` (A, ratio **`1.767544×`**), `6.607141e+07` (B, ratio **`3.583116×`**); `emission_type2, water` = `2.377671e+07` (A, ratio **`3.150346×`**), `5.135242e+07` (B, ratio **`3.256245×`**).
- Existing `tests/test_aggregation.py` (`lines 49, 87-88, 94-95, 144, 148, 169, 206`) locks in preserving summed disaggregated `D_cba`/`D_pba`.
- **Option A (patched here)**: Recomputes only `D_imp`/`D_exp` from aggregated `(S, L_agg, Y_agg, x_diag)` without mutating `self.L`/`self.A` (preserving `reset_to_flows()` semantics and all existing tests). Trade-off: introduces a Leontief aggregation-bias gap (`81,948,283.16` max abs diff on 2-region `load_test()`, `0.0` on global) between summed `D_cba_reg - D_pba_reg` and fresh `D_imp_reg - D_exp_reg` (unpatched matches to `8.94e-08` only because inflated intra-regional trade cancels on both sides).
- **Option B (flagged in draft issue)**: Add `D_cba`, `D_pba`, `D_imp`, `D_exp` to `Extension.__non_agg_attributes__` so all four are recomputed after `calc_all()` (breaking `tests/test_aggregation.py` assumptions).

---

## 3. Verification Matrix

All 8 patches pass solo `git apply --check --whitespace=error`, pair-wise sequential forward apply, and reverse (`-R`) apply cleanly, leaving all 4 clones `DIRTY=0`.

| Repo (Venv) | Repro Exit (Unpatched -> Patched) | New Pytest Test (Unpatched -> Patched) | Upstream Pytest Command & Result (Patched Pair) |
| --- | --- | --- | --- |
| `open-grid-emissions` (`venv_oge`, `numpy==1.26.4`, `pandas==2.3.3`) | `OGE-01`: `1 -> 0`<br>`OGE-02`: `1 -> 0` | `OGE-01`: FAIL (`750.0 != 1000.0`) -> PASS<br>`OGE-02`: FAIL (`0.0` not `NaN`) -> PASS | `PYTHONPATH=src pytest -o addopts="" -q test/test_consumed.py test/test_emissions.py` -> **`26 passed in 1.73s`** |
| `silicone` (`venv_np2`, `numpy==2.4.6`, `pandas==2.3.3`, `pyam-iamc==4.1.0`) | `SIL-01`: `1 -> 0`<br>`SIL-02`: `1 -> 0` | `SIL-01`: FAIL (missing `2050`; `ValueError`) -> PASS<br>`SIL-02`: FAIL (`999.0 != 1.0`) -> PASS | `PYTHONPATH=src pytest -o addopts="" -q tests/integration/crunchers/test_cruncher_time_dep_ratio.py tests/integration/crunchers/test_cruncher_rms_closest.py tests/unit/` -> **`127 passed, 4 failed`** *(all 4 confirmed identical pre-existing failures on unpatched HEAD under pandas 2.3.3 / pyam 4.1.0: `test_relationship_negative_specific[False]`, `test_multiple_units_breaks_infiller_follower[test_years-False]`, `test_multiple_units_breaks_infiller_leader[test_years-False]`, `test_find_matching_scenarios_differential`)* |
| `pymrio` (`venv_np2`, `numpy==2.4.6`, `pandas==2.3.3`) | `PYMRIO-01`: `1 -> 0`<br>`PYMRIO-02`: `1 -> 0` | `PYMRIO-01`: FAIL (`5.096164e8 != 0.0`) -> PASS<br>`PYMRIO-02`: FAIL (`nan`/`-inf`) -> PASS | `PYTHONPATH=. pytest -o addopts="" -q tests/test_aggregation.py tests/test_math.py tests/test_math_alignment.py tests/test_core.py` -> **`144 passed in 2.61s`** |
| `brightway2-calc` (`venv_np2`, `numpy==2.4.6`, `bw-processing==2.0`, `matrix-utils==1.0`) | `BW2C-01`: `1 -> 0`<br>`BW2C-02`: `1 -> 0` | `BW2C-01`: FAIL (`TypeError: object of type 'int' has no len()`) -> PASS<br>`BW2C-02`: FAIL (`['bg', 'bg_extra'] != ['bg']`) -> PASS | `PYTHONPATH=src pytest -o addopts="" -q tests/test_result_cache.py tests/test_partitioned_lca.py` -> **`33 passed in 0.82s`** |

Note on `BW2C-01` test/repro warning: `CachingLCA(..., use_arrays=True)` emits a `DeprecationWarning` recommending `calculation_config=CalculationConfig(...)`; it does not affect behavior or `src/bw2calc/caching_lca.py`.

---

## 4. Deduplication Query Log (Read-Only GitHub Searches, `2026-12-21`)

All queries used read-only `gh issue list --state all --limit 50 --search` and `gh pr list --state all --limit 50 --search` (plus `gh pr view` for close matches):

| Repo | Search Term | Issues | PRs | Inspected Close Matches / Conclusion |
| --- | --- | --- | --- | --- |
| `open-grid-emissions` | `"consumed monthly rate"` | 4 | 10 | `#485` (Centralia 2021 retired unit), `#392`, `#214`, `#188`; merged `PR#422` & `PR#504` (both precede pinned `ed4d7a08`) — **OGE-01 unreported** |
| `open-grid-emissions` | `"geothermal min_count"` | 0 | 1 | Merged `PR#453` (`Add monthly storage charge/discharge data`, precedes `ed4d7a08`) — **OGE-02 unreported** |
| `silicone` | `"time_dep_ratio zero"` / `"TimeDepRatio"` | 0 / 0 | 0 / 0 | No matches — **SIL-01 unreported** |
| `silicone` | `"rms_closest value_counts"` / `"RMSClosest"` | 0 / 1 | 0 / 2 | `#141`/`PR#142` (speedup), `PR#30` (same follower/leader barrier) — **SIL-02 unreported** |
| `pymrio` | `"aggregate D_imp"` / `"aggregate D_cba"` | 0 / 1 | 0 / 0 | `#140` (`Regional totals for impact footprints?`, closed) — **PYMRIO-01 unreported** |
| `pymrio` | `"negative zero iomath"` / `"isinf"` | 0 / 1 | 0 / 0 | `#97` (`Performing a simple disaggregation`, open) — **PYMRIO-02 unreported** |
| `brightway2-calc` | `"CachingLCA"` / `"result_cache"` | 0 / 0 | 0 / 0 | No matches — **BW2C-01 unreported** |
| `brightway2-calc` | `"_classify_packages"` / `"static_databases"` | 0 / 0 | 0 / 0 | No matches — **BW2C-02 unreported** |

---

## 5. Rejected, Clean & Minor Leads (Recorded to Prevent Duplicate Work)

| Repo | Location / Item | Status | Note |
| --- | --- | --- | --- |
| `silicone` | `src/silicone/stats.py:323-355` | **Rejected** | `tests/unit/test_stats.py:285-289, 385-402` explicitly assert `Var(|rho|)` (absolute correlation). Docstring at `stats.py:263` is misleading and `stats.py:295` omits `{}` in a `print`. |
| `silicone` | `src/silicone/utils.py:610-613` (`_make_weighting_series`) | **Low / Future** | Under pandas `2.3.3`, assigning floats into `int64` upcasts with `FutureWarning` (no silent truncation; may error on pandas 3.0). |
| `brightway2-calc` | `src/bw2calc/utils.py:610-622` (`snap_cancelled_entries`) | **Rejected** | `matrix_utils` already drops aggregated entries whenever any duplicate row is `NaN`, so `snap_cancelled_entries` never sees a nonzero residual there. |
| `brightway2-calc` | `src/bw2calc/result_cache.py:62` (`ResultCache.reset`) | **Minor follow-up** | `delattr(self, "array")` without `hasattr` check crashes if `next(lca)` is called before any value is cached. |
| `brightway2-calc` | `src/bw2calc/multi_lca.py:184` | **Minor typo** | Logging prints `matrix=matrix` instead of `matrix_dict` inside the `matrix_list_labels` loop. |
| `open-grid-emissions` | `np.NaN` in `src/oge/emissions.py` | **Rejected** | `pyproject.toml:27-28` intentionally pins `pyarrow<26` because `pudl` requires `numpy<2`. |
| `open-grid-emissions` | `fill_missing_factors_based_on_pm_fuel` (`emissions.py:1298-1318`) | **Clean** | On actual bundled CSVs: `dup_denoms=0, only_mmbtu_combos=0` for both NOx and SO₂. |
| `open-grid-emissions` | `ipcc_gwp.csv` | **Methodology note** | Uses AR6 non-fossil CH₄ (`GWP20=79.7`, `GWP100=27.0`); not treated as a bug. |
| `open-grid-emissions` | `src/oge/gross_to_net_generation.py:652` | **Dead code** | Leftover no-op slice; line 553 already filters zero-gross `cems_only`. |
| `pymrio` | `pymrio/tools/iomath.py:360` (`calc_S_Y` 1-col `y`) | **Clean** | Returned expected `c1=0.1, c2=0.1`. |

---

## 6. Upstream Contribution & AI Policies

- **`singularity-energy/open-grid-emissions`** (`AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, MIT): Strict `ruff`, Google docstrings, `merge(..., validate=...)`, `groupby(..., dropna=...)`, `sum(..., min_count=1)` (blanks != zeros), no bare `assert` in production code. `AGENTS.md`/`CLAUDE.md` explicitly instruct reading `CONTRIBUTING.md` before PRs; no AI ban found.
- **`GranthamImperial/silicone`** (BSD-3-Clause): No `CONTRIBUTING`, `AGENTS.md`, or AI-ban file present; `CHANGELOG.rst` tracks merged PRs (add entry if maintainer accepts).
- **`IndEcol/pymrio`** (`AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.rst`, **LGPL-3.0**): **Issue-first workflow** — file/discuss an issue before opening a PR against `master`. Uses `ruff` (double quotes), NumPy docstrings, and `poe test`/`poe fulltest`/`poe check`. Repository ships `AGENTS.md`/`CLAUDE.md`; no AI ban found. Note **LGPL-3.0** license terms when contributing externally.
- **`brightway-lca/brightway2-calc`** (BSD-3-Clause): No `CONTRIBUTING` or AI-ban file present; `CHANGES.md` records releases.

---

## 7. Quick Reproduction Commands

```bash
# Open-Grid-Emissions (unpatched exits 1; apply OGE-01.patch / OGE-02.patch for exit 0)
PYTHONPATH=/tmp/rgw_oss_4/emissions-lca/open-grid-emissions/src \
  /tmp/rgw_oss_4/emissions-lca/venv_oge/bin/python -B \
  projects/grid-computation/oss-audits-4/emissions-lca/repros/OGE-01_repro.py

# Silicone (same pattern for SIL-02)
PYTHONPATH=/tmp/rgw_oss_4/emissions-lca/silicone/src \
  /tmp/rgw_oss_4/emissions-lca/venv_np2/bin/python -B \
  projects/grid-computation/oss-audits-4/emissions-lca/repros/SIL-01_repro.py

# pymrio (same pattern for PYMRIO-02)
PYTHONPATH=/tmp/rgw_oss_4/emissions-lca/pymrio \
  /tmp/rgw_oss_4/emissions-lca/venv_np2/bin/python -B \
  projects/grid-computation/oss-audits-4/emissions-lca/repros/PYMRIO-01_repro.py

# brightway2-calc (same pattern for BW2C-02)
PYTHONPATH=/tmp/rgw_oss_4/emissions-lca/brightway2-calc/src \
  /tmp/rgw_oss_4/emissions-lca/venv_np2/bin/python -B \
  projects/grid-computation/oss-audits-4/emissions-lca/repros/BW2C-01_repro.py
```
