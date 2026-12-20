# Bonus Follow-Up Fixes Audit (`bonus-fixes`)

**Status:** AI-authored local code audit — **3 previously unreported (or silently regressed) high-impact bugs** reproduced, patched, and regression-tested locally (`3/3` repros exit `1` unpatched -> `0` patched; `3/3` new tests fail unpatched -> pass patched; `3/3` patches pass `git apply --check --whitespace=error` both solo and stacked with prior Batch 3 patches on clean clones). **1** target (`TemoaProject/temoa` `ExchangeTechCostLedger.get_entries()`) was caught as already fixed on `unstable` by merged PR `#400` and **dropped**. **1** observation (`oemof-solph` `GenericInvestmentStorageBlock` `balanced_cstr` omission in `TSAM_MODE`) was **intentionally deferred** because an existing upstream test explicitly documents the current unbalanced behavior. All temp clones/venvs under `/tmp/rgw_oss_3/bonus-fixes/` were deleted immediately after verification. **Zero external GitHub mutations** (no issues, PRs, comments, forks, or reactions), zero `git commit`, and zero `git push`.

> **Epistemic boundary:** All results below are local AI-executed code reproductions and unit-test checks against pinned `--depth 1` clones verified via `git ls-remote` on `2026-12-21`. They are **not** independent maintainer reviews, merged upstream fixes, real-world adoption, or measured climate/emissions reductions.

---

## Target Repositories, Pinned Live SHAs & Licenses

| Repo | Branch & Live Pinned SHA | License | Bugs Packaged | Target PR Branch | Upstream AI Policy |
| --- | --- | --- | --- | --- | --- |
| `oemof/oemof-solph` | `dev @ cb22cd570f5d717f02c76d228b8bd07d70691f13` | REUSE (`MIT`, `CC-BY-4.0`, `CC0-1.0`) | **1** (`OEMOF-08`) | `dev` | No explicit AI ban found in `CONTRIBUTING*` / `.github/` |
| `e2nIEE/pandapower` | `develop @ 9860f086ccfa9b3a578b5a7c5c6a536e832fa183` | BSD-3-Clause | **1** (`PP-09`, regression of PR `#3175`) | `develop` | No explicit AI ban found in `CONTRIBUTING.md` |
| `CLIMADA-project/climada_python` | `main @ cc0b21516a156384f718e328c59b60138dc1775c` (`develop @ 0b335bf1e3f8b6b5cc9eea1073306b137a56712f`, `yearsets.py:310-322` identical) | GPL-3.0 | **1** (`CLIMADA-06`) | `develop` | **Strict `AI_POLICY.md` (PR `#1342`)**: zero LLM co-author tags; human must understand, own, and defend every line (`"An LLM wrote it"` rejected) |
| `TemoaProject/temoa` | `main @ 2451dd9a76f08ead410e36a871302bffdfb0a239` (`unstable @ bef0fa4eb10348d6fb2a0c2f452e93ab65bf0179`) | MIT | **0** (*already fixed on `unstable` by merged PR `#400`*) | `unstable` | Issue-first for significant changes; PRs target `unstable` |

---

## Verified Bug Summary (`3/3`)

| ID | Repo & Location | Severity | Root Cause | Unpatched -> Patched Output (Verbatim / Measured) | Patch, Repro & Test Result |
| --- | --- | --- | --- | --- | --- |
| **`OEMOF-08`** | `oemof/oemof-solph` `src/oemof/solph/components/_generic_storage.py:718, 750, 1852, 1889` | High | All four `_storage_inter_{minimum,maximum}_level_rule` methods (both `GenericStorageBlock` and `GenericInvestmentStorageBlock`) call `t = m.get_timestep_from_tsam_timestep(p, i, g)` using occurrence position `i` (`0..len(order)-1`) instead of cluster index `k = m.es.tsa_parameters[p]["order"][i]`, even though `tk` is computed from `k` on the adjacent line. | Case A (`order=[0, 1, 0]`, `len(order) > n_clusters=2`): **`IndexError: index 4 is out of bounds for axis 0 with size 4`** for both storage blocks -> patched **`OK`**. Case B (`order=[1, 0]`, `i=0, k=1, g=1`): reads cluster 0 (`loss=0.9800, max=0.60, min=0.10`) instead of cluster 1 (`loss=0.8000, max=0.90, min=0.30`) -> patched exact match (`0.8000, 0.90, 0.30`). | [`OEMOF-08.patch`](patches/OEMOF-08.patch) / [`OEMOF-08_repro.py`](repros/OEMOF-08_repro.py) — repro `EXIT=1 -> 0`; new pytest `2 failed in 0.42s` unpatched -> **`6 passed in 0.37s`** patched (incl. `tests/test_tsam_processing.py`); stacks cleanly forward & reverse with `OEMOF-03..06.patch` (`DIRTY=0`). |
| **`PP-09`** | `e2nIEE/pandapower` `pandapower/pf/run_dc_pf.py:108, 156-157`, `pandapower/pypower/newtonpf.py:286, 861` | Critical (regression) | All 5 lines of merged PR [`#3175`](https://github.com/e2nIEE/pandapower/pull/3175) (`2026-10-05`, closing `#3105`, merged with no regression test) are absent on `develop @ 9860f086`: `DC_PD` omits `/ baseMVA` (`run_dc_pf.py:108`, `newtonpf.py:286`), `DC_IF`/`DC_IT` omit `/ baseMVA` (`run_dc_pf.py:156-157`), and `newtonpf.py:861` omits `* baseMVA` when writing `bus_dc[..., DC_PD]`. | `sn_mva=100.0, load_dc=10.0 MW`: `rundcpp`: `p_from_mw` **`1000.0000`** vs `10.0000` (**`100.0×`**), `i_from_ka` **`263.157895`** vs `0.026316` (**`10,000.0×`**). `runpp`: `p_from_mw` **`1001.4725`** vs `10.000147` (**`100.1×`**), `i_from_ka` **`2.635454`** vs `0.026316` (**`100.1×`**), `pl_mw` **`1.4725`** vs `0.000147` (**`10,000×`**), `source_dc.p_dc_mw` `10.014725` vs `10.000147` (exact balance). | [`PP-09.patch`](patches/PP-09.patch) / [`PP-09_repro.py`](repros/PP-09_repro.py) — repro `EXIT=1 -> 0`; new pytest `2 failed, 1 passed` unpatched (`sn_mva=10, 100`) -> **`28 passed, 1 xpassed, 253 warnings in 3.30s`** patched (`test_dc_load_unit_conversion.py`, `test_rundcpp.py`, `test_facts_b2b_vsc.py`, `--noconftest -o addopts=""`); stacks cleanly forward & reverse with `PP-04..06.patch` (`DIRTY=0`). |
| **`CLIMADA-06`** | `CLIMADA-project/climada_python` `climada/util/yearsets.py:315-317` | Medium-High | `calculate_correction_fac(imp_per_year, imp)` divides `imp_eai / yimp_eai` without guarding `yimp_eai == 0`. Any all-zero sampled yearset (rare-event Poisson draw, zero-impact scenario, or explicit `lam=0` with default `correction_fac=True`) yields `inf` or `nan`, so `impact_yearset_from_sampling_vect` multiplies `0.0 * inf = nan`, silently turning every sampled year into `NaN`. | Case 1 (`imp_eai=0.30, yimp_eai=0.0`): `fac=inf`, `at_event=[nan, nan, nan, nan, nan]` + `RuntimeWarning`. Case 2 (`imp_eai=0.00, yimp_eai=0.0`): `fac=nan`, `at_event=[nan, nan, nan, nan, nan]`. Patched: warns and returns `1.0`, preserving finite `at_event=[0., 0., 0., 0., 0.]`. | [`CLIMADA-06.patch`](patches/CLIMADA-06.patch) / [`CLIMADA-06_repro.py`](repros/CLIMADA-06_repro.py) — repro `EXIT=1 -> 0`; stubbed `TestYearSets` (`climada.util.dates_times` & `climada.engine.Impact` stubbed in lean venv without GIS stack): `1 failed` (`inf != 1.0`) unpatched -> **`7 passed in 0.023s`** patched; stacks cleanly forward & reverse with `CLIMADA-01..05.patch` (`DIRTY=0`). |

> **Stacking & hygiene note:** All 3 patches passed `git apply --check --whitespace=error` solo, sequential forward stacking with all prior Batch 3 patches for their repo, and full reverse unapply (`DIRTY=0`).

---

## Dropped Duplicate & Deferred Items

1. **`TemoaProject/temoa` — `ExchangeTechCostLedger.get_entries()` overwrite (`temoa/_internal/exchange_tech_cost_ledger.py:150-159`) — DROPPED (ALREADY FIXED ON `unstable`):**
   - Present on `main @ 2451dd9a` (explaining `1.50×` vs `2.00×` in `IMPACT_BENCHMARKS_2.md`'s 3-corridor triangle), **already reported in open issue `#375`** (*"output_cost drops exchange-technology costs when a region is linked to more than one region"*) and **already fixed on `unstable @ bef0fa4e` by merged PR `#400`** (`2026-11-06`, *"Sum exchange technology costs over every link of a region in output_cost"*). Verified both `if partner_cost:` and `else:` branches on `unstable` accumulate via `r*_costs.get(cost_type, 0.0) + ...`.
   - Note: `TEMOA-01` and `TEMOA-02` (in `emissions-tools/`) remain present on `unstable` (`bef0fa4e`).
2. **`oemof/oemof-solph` — `GenericInvestmentStorageBlock` omitting `balanced_cstr` in `TSAM_MODE` (`_generic_storage.py:1660-1704`) — DEFERRED (existing test pins current behavior):**
   - Existing upstream test `tests/test_scripts/test_solph/test_tsam/test_storage_invest_tsam_integration.py:152-153` explicitly comments: *"# In this example SOC can e zero, as last SOC does not have to be equal to first SOC in investment mode (maybe this should be changed?)"*. Adding `balanced_cstr` silently would break that test; flagged as an upstream design question rather than patched unilaterally.
3. **`oemof/oemof-solph` — `(1 - n.loss_rate[tk]) ** (g * m.timeincrement[tk])` segment-duration approximation (`_generic_storage.py:731, 762, 1864, 1905`) — NOTED:**
   - Kept out of `OEMOF-08.patch` to keep `OEMOF-08` strictly minimal (`i -> k` only). Under non-uniform segment lengths, `g * m.timeincrement[tk]` assumes equal durations prior to step `g` rather than summing `segments[(k, s)]` for `s in range(g)`.

---

## Read-Only GitHub Deduplication Log (`2026-12-21`)

All searches ran read-only with `gh issue list --repo <r> --state all --limit 50 --search "<q>"` and matching `gh pr list` calls:

- **`TemoaProject/temoa`**: `get_entries` (`0` issues / PR `#400` MERGED), `ExchangeTechCostLedger` (`#375` OPEN / PR `#400` MERGED), `exchange_tech_cost_ledger` (`0/0`), `region_costs` (`#375` / `#400`), `overwrite exchange` (`#375` / `#400`) -> **DROPPED**.
- **`oemof/oemof-solph`**: `get_timestep_from_tsam_timestep` (`0/0`), `storage_inter_maximum_level` (`0/0`), `storage_inter_minimum_level` (`0/0`), `balanced_cstr tsam` (`0/0`), `balanced GenericInvestmentStorage` (`0/0`), `_disaggregate_segmentation` (`0/0`), `tsam max_storage_level` (`0` / PR `#1355` MERGED, unrelated `MIN_INVESTSTORAGES` last-timepoint fix).
- **`e2nIEE/pandapower`**: `DC_PD` (`#3105` CLOSED / PR `#3175` MERGED), `run_dc_pf` (`0` / PR `#3175`), `load_dc baseMVA` (`#3105` / `0`), `dc_line baseMVA` (`#1100` CLOSED / `0`), `3175` (`#2105` unrelated / PR `#3175`), `3105` (`#3105` / PR `#3175`). Zero open issues/PRs report the regression on `develop`.
- **`CLIMADA-project/climada_python`**: `calculate_correction_fac` (`0` / PR `#240` initial feature), `correction_fac` (`0/0`), `yearsets` (`#1090, #695, #819` closed; PRs `#1075, #823, #703` merged — none guard `yimp_eai == 0`), `imp_eai` (`0/0`), `lam=0` (`0` / PRs `#1075, #823, #240`), `zero division` (`0` / PRs `#844, #180` unrelated).

---

## Local Drafts & Environment Notes

- Gitignored local PR drafts: `workspace/agy/oss_3/bonus-fixes/pr_drafts/{OEMOF-08,PP-09,CLIMADA-06}.md` (zero local paths, zero staging references, zero LLM co-author tags, explicit target branches `dev`/`develop`/`develop`).
- `pandapower`: requires `pandas==3.0.6` in lean venvs (`pandas==3.1.2` hits `LossySetitemError` in `create_vsc`); run pytest with `--noconftest -o addopts=""` when `pytest-timeout` is absent.
- `climada_python`: full CI with GIS stack (`gdal`, `cartopy`, `h5py`, etc.) was **not** installed locally; re-run full CI before any upstream PR submission.
