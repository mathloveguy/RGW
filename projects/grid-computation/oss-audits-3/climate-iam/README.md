# Open-Source Climate, IAM & Emissions-Accounting Audits — Batch 3 (`climate-iam`)

Targeted local code audits, standalone reproducers, and minimal git fix patches across four previously unaudited open-source climate-emulator, integrated-assessment scenario-analysis, time-series aggregation, and grid carbon-intensity libraries.

> **Epistemic status & external-action boundary**: These are **AI-authored local code audits** verified against pinned upstream commits and standalone reproducers in isolated Python 3.12 virtualenvs under `/tmp/rgw_oss_3/climate-iam/`. They are **not** independent maintainer reproductions, merged upstream fixes, or realized emissions reductions. **Zero** external GitHub issues, comments, forks, reactions, or pull requests were opened on any repository. All `.patch` files and PR drafts (10 local drafts in gitignored `workspace/agy/oss_3/climate-iam/pr_drafts/`) are strictly local proposals pending explicit owner authorization.

---

## 1. Audited Repositories & Pinned Commits

All four repositories were shallow-cloned cleanly under `/tmp/rgw_oss_3/climate-iam/`, left clean (`dirty=0`), and verified via `git ls-remote` to match live upstream default-branch `HEAD` on `2026-12-20`:

| Repository | License | Branch | Pinned Commit SHA | Version / Notes | Confirmed Bugs |
| --- | --- | --- | --- | --- | --- |
| [`OMS-NetZero/FAIR`](https://github.com/OMS-NetZero/FAIR) | Apache-2.0 | `master` | `95c9051eed6a3d423689a81b9db171b8064005a6` | `v2.2.5` (AR6 reduced-complexity climate emulator) | **4** (`FAIR-01..04`) |
| [`IAMconsortium/pyam`](https://github.com/IAMconsortium/pyam) | Apache-2.0 | `main` | `38839ca20d13c25e13a7718ac3ce7f353adb3cd2` | `pyam-iamc` dev (IPCC AR6/AR7 scenario analysis) | **2** (`PYAM-01..02`) |
| [`FZJ-IEK3-VSA/tsam`](https://github.com/FZJ-IEK3-VSA/tsam) | MIT | `develop` | `21a5180e1c7e875dfcf6e1a7fe63709f187e3f4a` | `tsam` v4 dev (time-series aggregation) | **2** (`TSAM-01..02`) |
| [`electricitymaps/electricitymaps-contrib`](https://github.com/electricitymaps/electricitymaps-contrib) | AGPL-3.0 (since `v1.5.0`; MIT pre-`cb9664f`) | `master` | `572c7b1bdf5dc5a9e74d599e491a9823d3c09775` | `3.5.0` (core emission-factor lookup & parsers; no live scraping) | **2** (`EMAPS-01..02`) |

---

## 2. Verified, Unreported Bugs Summary (10 Bugs)

| ID | Repo & Pinned SHA | Location | Severity | Root Cause | Quantified Distortion (Unpatched vs Patched) | Patch, Repro & Test Result |
| --- | --- | --- | --- | --- | --- | --- |
| **FAIR-01** | `OMS-NetZero/FAIR` `95c9051e` | `src/fair/gas_cycle/ch4_lifetime.py:86-88` | High | Regression from merged PR `#190` (`v2.2.5`): places `log_floor = np.log(0.01) ≈ -4.605` **inside** `np.log(np.fmax(1 + T*s, log_floor))` instead of `floor` (or outside `np.log`). | AR6 `sens=-0.0408/K`, `floor=0.01`: `T=25.0 K` (`1+T*s=-0.02`) returns **`nan`** (patched `0.01`); `T=24.4 K` (`0.00448`) returns **`0.004480`** (unclamped, patched `0.01`); `T=200 K` (`-7.16`) returns **`nan`** (patched `0.01`). | [`fair_01_ch4_lifetime_log_floor.patch`](patches/fair_01_ch4_lifetime_log_floor.patch) / [`repro`](repros/fair_01_ch4_lifetime_log_floor_repro.py) — new test fails unpatched / passes patched; all 4 combined: `51 passed in 2.40s` (`tests/unit_tests/`) + `2 passed in 15.75s` (`integration_tests/`, `reproduction_test.py`) |
| **FAIR-02** | `OMS-NetZero/FAIR` `95c9051e` | `src/fair/gas_cycle/__init__.py:67` | Medium | `(iirf > iirf_max) * iirf_max + iirf * (iirf < iirf_max)` uses strict inequalities, dropping exact boundary `iirf == iirf_max` to `0.0`. | AR6 CO2 (`g0=0.010178288, g1=11.41262243, iirf_max=100.0`): `iirf=99.999999 → 65.022247`, **`iirf=100.0 → 0.010178` (6,388.33× drop)**, `iirf=100.000001 → 65.022253`. Patched: `65.022253`. | [`fair_02_calculate_alpha_boundary.patch`](patches/fair_02_calculate_alpha_boundary.patch) / [`repro`](repros/fair_02_calculate_alpha_boundary_repro.py) — new test fails unpatched / passes patched; included in `51/51` + `2/2` |
| **FAIR-03** | `OMS-NetZero/FAIR` `95c9051e` | `src/fair/energy_balance_model.py:170,183,205-206,287-289` | High | For `timestep != 1`, `gamma_autocorrelation`, `forcing_vector[0]`, and `q_mat[0,0]` omit `* timestep`, `q_mat[1,1]` scales as `dt²` instead of `dt`, and `add_forcing()` updates `self.timestep` without rescaling `self.ocean_heat_capacity`. `timestep == 1` is bit-for-bit unchanged. | Deterministic step forcing (`gamma=2.0`, analytical `F_filt(0.5 yr)=0.632121`): `dt=0.5 → 0.864665` (**+36.79%**), `dt=0.1 → 0.999955` (**+58.19%**). `add_forcing(0.5 after init 1.0)`: unpatched `T0(10 yr)=0.502912` vs unpatched `dt=0.5` ref **`0.453996`** (ref also missing `* timestep` on `gamma`); patched **`0.450775` vs `0.450775`**. Stochastic 1-yr `Var(T0)` ratio `dt=0.25 / dt=1.0 =` **`0.2748`** (patched `1.0009`). Patched `tests/unit_tests/fair_test.py:226` `timestep=27→10` (see §5 note). | [`fair_03_ebm_timestep.patch`](patches/fair_03_ebm_timestep.patch) / [`repro`](repros/fair_03_ebm_timestep_repro.py) — new tests fail unpatched / pass patched; included in `51/51` + `2/2` |
| **FAIR-04** | `OMS-NetZero/FAIR` `95c9051e` | `src/fair/io/fill_from.py:253-256` | High | `"Aerosol-radiation interactions"` maps to lowercase `"Aerosols-radiation interactions"` and `"Aerosol-cloud interactions"` is copy-pasted to the same wrong string, whereas RCMIP v5.1.0 uses capitalized `"Aerosols-radiation Interactions"` and `"Aerosols-cloud Interactions"`. | `fill_from_rcmip()` crashes with **`MissingDataError`** for both aerosol forcing species; patched loads distinct AR6-scale `ssp245` 2020 forcings (**`ARI=-0.190973 W/m²`**, **`ACI=-0.855403 W/m²`**). | [`fair_04_rcmip_aerosol_mapping.patch`](patches/fair_04_rcmip_aerosol_mapping.patch) / [`repro`](repros/fair_04_rcmip_aerosol_mapping_repro.py) — new test fails unpatched / passes patched; included in `51/51` + `2/2` |
| **PYAM-01** | `IAMconsortium/pyam` `38839ca2` | `pyam/units.py:36-41` | High | `.replace("HFC43-10", "HFC4310").replace("HFC4310", "HFC4310mee")` corrupts valid GCAGES/Kyoto synonym units `"kt HFC4310mee/yr"` and `"kt HFC43-10mee/yr"` into `"kt HFC4310meemee/yr"`. (Note: naive `HFC43-?10(?!mee)` would leave the hyphen in `HFC43-10mee` and raise `DefinitionSyntaxError`; patched with `re.sub(r"HFC43-?10(?:mee)?", "HFC4310mee", ...)` covering all 4 notations.) | Both `convert_unit()` and `aggregate_kyoto_ghg()` crash with `DimensionalityError: Cannot convert from 'kt HFC4310meemee/yr'`; patched converts all 4 notations (`HFC43-10`, `HFC4310`, `HFC4310mee`, `HFC43-10mee`) to **`1.600000 Mt CO2e/yr`** (`AR6GWP100`) and **`66.800000 Mt CO2e/yr`** Kyoto sum. | [`pyam_01_hfc4310mee.patch`](patches/pyam_01_hfc4310mee.patch) / [`repro`](repros/pyam_01_hfc4310mee_repro.py) — `2 failed, 2 passed` unpatched (`pytest -k hfc4310mee`); both combined: `362 passed, 40 xfailed, 1988 warnings in 5.14s` (`test_units.py`, `test_emissions.py`, `test_feature_quantiles.py`, `test_feature_aggregate.py`) |
| **PYAM-02** | `IAMconsortium/pyam` `38839ca2` | `pyam/compute.py:135-148` | High | `IamComputeAccessor.quantiles(weights=...)` passes the global `w.values` array across all `(region, variable, unit)` groups to `wquantiles.quantile(df.loc[idx].values.T, w.values, q)` instead of aligning `w` to each group `idx`. | Crashes with **`TypeError: the length of data and weights must be the same`** whenever >1 region/unit group exists (or single-row unequal coverage). Patched yields `R1=19.0000`, `R2=190.0000` (weights `[1, 9]`), unequal-coverage `R2=100.0000`. | [`pyam_02_weighted_quantiles_multigroup.patch`](patches/pyam_02_weighted_quantiles_multigroup.patch) / [`repro`](repros/pyam_02_weighted_quantiles_multigroup_repro.py) — new test fails unpatched / passes patched; included in `362 passed, 40 xfailed` |
| **TSAM-01** | `FZJ-IEK3-VSA/tsam` `21a5180e` | `src/tsam/pipeline/rescale.py:113-117` | High | Computes `scale_ub = orig.max() / orig.mean()` instead of `1.0 / normalized_mean = (max - min) / (mean - min)` after `MinMaxScaler()` shifts `min → 0`. | Baseload (`min=50, mean=59, max=100`): clips peak **`97.368421 → 65.254237` (-32.98%)**. Negative mean (`load-70`): collapses to **`-44.5455` (dev `372.73%`)**. Centered (`mean=-2.368e-15`): **`-1.9879e+17` (dev `1.5798e+18%`)**. Built-in `testdata["Load"]` (`min=270, max=636.48`): clipped `533.0831 → 524.8145`. | [`tsam_01_rescale_scale_ub.patch`](patches/tsam_01_rescale_scale_ub.patch) / [`repro`](repros/tsam_01_rescale_scale_ub_repro.py) — new test fails unpatched / passes patched; full suite `--ignore=test/test_plot.py`: `666 passed, 144 skipped, 5 xfailed, 1 xpassed`, **7 expected golden CSV diffs** (see §5) |
| **TSAM-02** | `FZJ-IEK3-VSA/tsam` `21a5180e` | `src/tsam/pipeline/orchestrator.py:664-685`, `src/tsam/pipeline/rescale.py:97` | High | For partial trailing periods (`len % T != 0`), `rescale_representatives()` runs before the partial-period `cluster_counts` adjustment and sums `profiles_df` including padded head rows. | 78 h (`3.25`-day) series (`orig mean=35.384615`): reports **`deviation_pct=0.000000%`** while weighted-rep mean = **`41.079404` (+16.09%)**, reconstructed = **`42.754342` (+20.83%)**. Patched: weighted-rep mean **`35.384615` (+0.00%)**, rec `36.752649` (+3.87%). `testdata` `period=168h` (weekly): `-0.0789% → +0.0000%` weighted-rep (`-0.0690% → +0.0099%` rec). | [`tsam_02_partial_period_rescale.patch`](patches/tsam_02_partial_period_rescale.patch) / [`repro`](repros/tsam_02_partial_period_rescale_repro.py) — new test fails unpatched / passes patched; `period_week`/`period_48h` golden CSVs reflect old bug (see §5) |
| **EMAPS-01** | `electricitymaps/electricitymaps-contrib` `572c7b1b` | `electricitymap/contrib/config/emission_factors_lookup.py:89,90,92,146,147,149,198`, `model.py:428-444` | Medium–High | Unconditional `.replace(tzinfo=UTC)` overwrites non-UTC offsets on aware datetimes instead of converting with `.astimezone(UTC)`; `res.sort(key=itemgetter("datetime"))` sorts ISO strings lexicographically instead of by UTC instant (breaking mixed-offset lists); and `YearZoneModeEmissionFactor.validate_datetime_field` only converts `str` inputs, leaving aware non-UTC `datetime` objects unconverted. | Query `2022-01-01T00:00:00+05:00` (`2021-12-31T19:00:00Z`) returns **`2022` EF `700` (`global_exact_timely`)** instead of **`2020` EF `800` (`global_fallback_older`)**; entry `2022-01-01+05:00` queried at `2021-12-31T20:00Z` returns **`800`** instead of **`700`**; mixed-offset `[2022-01-01+05:00 (700), 2021-12-31T22:00Z (900)]` queried at `2021-12-31T18:00Z` returns **`900`** instead of **`700`**; `YearZoneModeEmissionFactor` fails to reject both `"2022-01-01T00:00:00+05:00"` and the equivalent aware `datetime` object as non-year-truncated. | [`emaps_01_ef_tz_replace.patch`](patches/emaps_01_ef_tz_replace.patch) / [`repro`](repros/emaps_01_ef_tz_replace_repro.py) — `5 failed in 1.06s` unpatched; `28 passed in 1.38s` patched (exact command in §5) |
| **EMAPS-02** | `electricitymaps/electricitymaps-contrib` `572c7b1b` | `electricitymap/contrib/config/emission_factors_lookup.py:89,146,151,172,177,182,190,216` | Medium | `res.sort(...)` sorts caller's list in place, and `ret["variant"] = variant.value` mutates shared `co2eq_parameters` dicts directly. | Input list order mutated (`['2022','2020'] → ['2020','2022']`); `r_2024['variant']` clobbered from `'global_fallback_latest'` to **`'global_exact_timely'`** after a `2022` call; subsequent `metadata=False` lookup leaks **`'variant': 'global_exact_timely'`**. | [`emaps_02_ef_mutation.patch`](patches/emaps_02_ef_mutation.patch) / [`repro`](repros/emaps_02_ef_mutation_repro.py) — new test fails unpatched / passes patched; `24 passed in 1.21s` patched (exact command in §5) |

> **Patch composition note**: `EMAPS-01` and `EMAPS-02` modify adjacent lines (`89-92` and `146-149`) of `emission_factors_lookup.py`; each applies cleanly independently against pinned `HEAD` (`572c7b1b`). `FAIR-01..04`, `PYAM-01..02`, and `TSAM-01..02` each compose cleanly together against their respective `HEAD`.

---

## 3. Deduplication Query Log (Read-Only GitHub Searches, `2026-12-20`)

All searches used `gh issue list --repo <owner/repo> --state all --limit 50 --search "<q>"` (or `--limit 20` on broadened follow-up queries) and matching `gh pr list` calls; close matches were inspected directly via `gh api` / `gh pr diff`.

- **`OMS-NetZero/FAIR`**:
  - `"ch4_lifetime"` (0/0), `"log_floor"` (0/0), `"thornhill"` (2 issues `#141, #106`; 1 PR `#99`), `"methane lifetime"` (5 issues; 3 PRs incl. `#190` merged). Inspected `#141` and PR `#190` diff directly: `FAIR-01` is a regression *introduced by PR `#190`* itself (`log_floor` placed inside `np.log(...)` on line 87).
  - `"iirf_max"` (0 issues; 2 old PRs `#21, #60`), `"calculate_alpha"` (0/0), `"iirf"` (1 issue `#193` — `expm1` precision loss in `step_concentration`, distinct; 3 old PRs).
  - `"timestep"` (5 issues incl. `#193, #145, #121, #140, #128`; 2 old PRs `#92, #81`), `"gamma_autocorrelation"` (2 unrelated issues; 0 PRs), `"ocean_heat_capacity"` (3 unrelated issues; 0 PRs), `"eb_matrix"` (0/0), `"stochastic"` (7 issues incl. `#133` body `"May need separation of stochastic and deterministic cases."` and `#198` heat-diagnostics forcing clarification; 0 PRs), `"EBM"` (2 issues `#198, #133`; 0 PRs).
  - `"fill_from_rcmip"` (2 issues `#122, #137`; 2 PRs `#197, #192`), `"species_to_rcmip"` (0 issues; 1 PR `#192`), `"Aerosol-cloud"` (0 issues; 3 PRs `#192, #110, #20`), `"Aerosols-radiation"` (0/0). Inspected PR `#192` `fill_from.py` diff directly: adds aviation species only and leaves lines 253–256 broken; PR `#197` addresses NOx biomass-burning units only.
- **`IAMconsortium/pyam`**:
  - `"HFC4310"` (0 issues; 1 PR `#952` introducing `aggregate_kyoto_ghg`), `"HFC43-10"` (0 issues; 1 PR `#952`), `"HFC4310mee"` (0/0).
  - `"quantiles"` (5 issues incl. `#757` groupby feature request — inspected directly; 3 PRs `#1014, #988, #686`), `"wquantiles"` (3 install issues; 0 PRs), `"weighted quantiles"` (1 issue `#717`; 2 PRs `#1014, #686`). None report the multi-group `w.values` mismatch crash.
- **`FZJ-IEK3-VSA/tsam`**:
  - `"scale_ub"` (0/0), `"normalize_column_means"` (0 issues; 4 unrelated PRs), `"scale_by_column_means"` (0 issues; 6 unrelated PRs), `"bounded_water_fill"` (0 issues; 2 PRs `#384, #376`), `"negative mean"` (0 issues; 1 PR `#437`), `"rescale"` (9 issues incl. `#478, #552, #480, #27, #17`; 32 PRs — inspected `#478, #552, #27, #17`, all unrelated empty-cluster/warning/extreme issues), `"rescale_representatives"` (2 issues `#478, #480`; 2 PRs `#481, #479`), `"partial period"` (0 issues; 6 PRs — none fix rescale order/padding target), `"padding"` (0 issues; 3 PRs).
- **`electricitymaps/electricitymaps-contrib`**:
  - `"emission_factors_lookup"` (0/0), `"replace(tzinfo=UTC)"` (0/0), `"replace(tzinfo"` (0/0), `"astimezone"` (0 issues; 17 unrelated parser PRs), `"YearZoneModeEmissionFactor"` (0 issues; 1 PR `#8529` adding the class), `"variant"` (5 unrelated issues; 31 unrelated PRs), `"mutate"` (1 unrelated issue `#2620`; 12 unrelated PRs).

---

## 4. Negative Findings, Rejected Leads & Already-Reported Duplicates

| Repository | Location / Topic | Disposition | Evidence / Reason |
| --- | --- | --- | --- |
| `OMS-NetZero/FAIR` | `src/fair/structure/units.py:140-154` `compound_convert["N"]["N2O"]` | Minor / not packaged | Returns `44.013/14.007 = 3.142` (no N₂ stoichiometry factor); RCMIP uses `Mt N2O/yr` natively, so not triggered by default RCMIP flows. |
| `OMS-NetZero/FAIR` | `src/fair/fair.py:1594` TOA imbalance forcing without efficacy | Open clarification thread | Already under discussion in `OMS-NetZero/FAIR#198`. |
| `OMS-NetZero/FAIR` | `src/fair/gas_cycle/forward.py` `1 - exp(-r)` cancellation on 1e9-yr CO2 box | **Duplicate** | Already reported in `OMS-NetZero/FAIR#193`. |
| `OMS-NetZero/FAIR` | `src/fair/fair.py:973-975` `_aviation_nox_indices` (`"aviation nox"` vs `"nox aviation"`) | Dead code / not packaged | Attribute is never read anywhere in `FAIR`. |
| `OMS-NetZero/FAIR` | `src/fair/energy_balance_model.py:312` `self.stochastic_d` property redraw in loop | Performance / edge note | Re-draws with fixed `self.seed` each iteration (`O(N²)` overhead; only diverges if `seed=None`); not packaged separately from `FAIR-03`. |
| `OMS-NetZero/FAIR` | `src/fair/fair.py:1195` cached `ghg_forcing_offset` across repeated `run()` | Minor / not packaged | Only stale if user mutates baseline/scale between repeated `run()` calls on same instance. |
| `IAMconsortium/pyam` | `pyam/aggregation.py:259,265-268` `_agg_weight(..., drop_negative_weights=True)` dropping whole group-year | **Intentional (tested)** | Explicitly asserted by `tests/test_feature_aggregate.py:301-319` (`exp = simple_df.filter(variable=v, region="World", year=2010)`). Rejected to avoid false positive! |
| `IAMconsortium/pyam` | `pyam/statistics.py:82-87` operator precedence `or not is_str(idx[1])` | Minor / not packaged | Input-validation typo only; no numerical distortion. |
| `IAMconsortium/pyam` | `pyam/timeseries.py:132-134` `cross_threshold` `int(y)+1` | Intentional convention | Standard half-open year-bin convention. |
| `electricitymaps/electricitymaps-contrib` | `electricitymap/contrib/parsers/lib/quality.py:88-101` `validate_exchange` capacity check | **Duplicate** | Already reported in `electricitymaps-contrib#8955`. |
| `electricitymaps/electricitymaps-contrib` | `JAO.py:211`, `ELEXON.py:496`, `US_SPP.py:187` `replace(tzinfo=UTC)` | Safe / guarded | All three guard with `if target_datetime.tzinfo is None:`. |
| `electricitymaps/electricitymaps-contrib` | `ES.py:302-323` `parse_date` `1A`/`1B`/`2A`/`2B` DST strings | Safe on API format | Mock JSONs confirm single-digit hour tags (`1A:00`, `1B:00`), which parse cleanly. |
| `electricitymaps/electricitymaps-contrib` | `config/` emission factors `2015–2026` (`direct <= lifecycle`) | Clean / no bug | `54,720` zone-year-mode records validated with `0` Pydantic errors. |
| `electricitymaps/electricitymaps-contrib` | `lib/models/events.py:96` `ProductionMix._corrected_negative_values` `PrivateAttr(set())` | Safe in Pydantic v1 | Tested: separate instances do not share set state (`m1={'coal'}`, `m2=set()`). |
| `electricitymaps/electricitymaps-contrib` | `parsers/DK.py:203` `itertools.groupby` on `Minutes5UTC` | Unverified API order | Depends on Energinet live response sort order; not packaged without offline proof. |

---

## 5. Test-Suite Interaction Notes

- **`FAIR-03` & `tests/unit_tests/fair_test.py:222-234`**: `test_run_runtime_warning()` calls `minimal_fair_run(stochastic_run=True, timestep=27)` expecting a `RuntimeWarning` (not a `ValueError`). Unpatched `gamma * 1` kept `expm` inside the warning zone; with `FAIR-03` properly scaling `gamma * dt`: `dt=1..5` emit no warnings, **`dt=10` emits `RuntimeWarning`**, and `dt=15,20,27` yield `gamma * dt ≈ 53..96` (Van Loan overflow → scipy `ValueError`). Per the test's own comment (*"big enough time step to trigger the warning but not too big"*), `fair_03_ebm_timestep.patch` updates `timestep=27` → `timestep=10`.
- **`TSAM-01`/`TSAM-02` & `test/test_golden_regression.py`**: Running the full `tsam` suite (`--ignore=test/test_plot.py`, optional `plotly` absent) with both patches applied yields `666 passed, 144 skipped, 5 xfailed, 1 xpassed` and **7 golden-CSV diffs** — all 7 are `test_api_matches_golden` on the exact two fixed behaviors:
  - 5 `samemean` cases (`segmentation_samemean`, `hierarchical_weighted_samemean`, `hierarchical_weighted_segmentation_samemean`, `samemean_unweighted`, `samemean_extremes`): `testdata["Load"]` (`min=270, mean=450.26, max=636.48`) was previously clipped at `524.8145` by buggy `max/mean=1.4136`; patched unclips to `533.0831` (`true ub=2.0331`).
  - 2 partial-period cases (`period_week` with `8760 % 168 = 24`, `period_48h` with `8760 % 48 = 24`): unpatched weighted-rep mean deviated `-0.0789%` (`168h`) and `-0.0199%` (`48h`); patched hits `+0.0000%` weighted-rep error on both (`+0.0099%` / `+0.0032%` reconstructed due to slicing only the start of the final period).
  - If accepted upstream, maintainers regenerate those 7 golden CSVs via `pytest test/test_golden_regression.py --update-golden`.
- **`EMAPS` test runner note**: `tests/config/test_config_model.py` imports top-level `parsers.*`, requiring `PYTHONPATH=$REPO:$REPO/electricitymap/contrib`. The targeted non-snapshot suites ran cleanly via:
  ```bash
  PYTHONPATH=$REPO:$REPO/electricitymap/contrib /tmp/rgw_oss_3/climate-iam/venv-emaps/bin/pytest -q \
    $REPO/tests/config/test_emission_factors.py::test_get_zone_specific_co2eq_parameter_identical_return \
    $REPO/tests/config/test_config_model.py \
    $REPO/tests/test_co2eq_parameters.py \
    $REPO/tests/config/test_emission_factors_tz.py   # EMAPS-01: 28 passed in 1.38s (EMAPS-02 with test_emission_factors_mutation.py: 24 passed in 1.21s)
  ```
  Running all of `tests/config/ --ignore=tests/config/test_emission_factors.py` with `EMAPS-01` applied yields `72 passed, 1 error in 1.45s` (`67` existing + `5` new tests; the sole error is `tests/config/test_config.py::test_data_centers_config`, which requires the optional `syrupy` `snapshot` fixture, absent in the minimal venv alongside the two snapshot tests in `tests/config/test_emission_factors.py`).

---

## 6. Upstream Contribution & AI-Submission Policies

- **`OMS-NetZero/FAIR`**: No `CONTRIBUTING.md` or explicit AI ban found in repo docs or issues (PR template requests tests, docs, example where applicable, and `CHANGELOG.rst` line). Note: open issue `#193` was explicitly disclosed as AI-found with no maintainer objection visible in repo metadata.
- **`IAMconsortium/pyam`**: `CONTRIBUTING.rst` welcomes PRs with tests, `numpydoc` docstrings, and `ruff` formatting; no CLA and no explicit AI ban found in repo docs or issues.
- **`FZJ-IEK3-VSA/tsam`**: **Explicit 3-rule AI policy in `AGENTS.md`**:
  1. AI-generated content **must** be marked with `> [!NOTE]\n> The following content was generated by AI.` (verbose logs/repros in `<details>`).
  2. **The human must write their own intent/motivation by hand** at the top of any non-trivial PR/issue.
  3. **Review conversations and replies must never be held through an agent.**
  (Both local drafts in `workspace/agy/oss_3/climate-iam/pr_drafts/tsam_*.md` enforce this structure.)
- **`electricitymaps/electricitymaps-contrib`**: `AGENTS.md` emphasizes public-visibility discipline (describe only what the diff shows; no private/internal references) and no explicit AI ban found. Note **AGPL-3.0** license since `v1.5.0`.

---

## 7. Quick Reproduction Commands

```bash
# Environments under /tmp/rgw_oss_3/climate-iam/: venv-fair, venv-pyam, venv-tsam, venv-emaps (Python 3.12)
# Run any reproducer against unpatched HEAD (expects EXIT=1):
/tmp/rgw_oss_3/climate-iam/venv-fair/bin/python projects/grid-computation/oss-audits-3/climate-iam/repros/fair_01_ch4_lifetime_log_floor_repro.py
/tmp/rgw_oss_3/climate-iam/venv-pyam/bin/python projects/grid-computation/oss-audits-3/climate-iam/repros/pyam_01_hfc4310mee_repro.py
/tmp/rgw_oss_3/climate-iam/venv-tsam/bin/python projects/grid-computation/oss-audits-3/climate-iam/repros/tsam_01_rescale_scale_ub_repro.py
/tmp/rgw_oss_3/climate-iam/venv-emaps/bin/python projects/grid-computation/oss-audits-3/climate-iam/repros/emaps_01_ef_tz_replace_repro.py

# Apply patch, run reproducer & pytest, then revert cleanly (example: FAIR):
git -C /tmp/rgw_oss_3/climate-iam/FAIR apply projects/grid-computation/oss-audits-3/climate-iam/patches/fair_01_ch4_lifetime_log_floor.patch
/tmp/rgw_oss_3/climate-iam/venv-fair/bin/python projects/grid-computation/oss-audits-3/climate-iam/repros/fair_01_ch4_lifetime_log_floor_repro.py
/tmp/rgw_oss_3/climate-iam/venv-fair/bin/python -m pytest -q /tmp/rgw_oss_3/climate-iam/FAIR/tests/unit_tests/gas_cycle_ch4_lifetime_test.py
git -C /tmp/rgw_oss_3/climate-iam/FAIR reset -q && git -C /tmp/rgw_oss_3/climate-iam/FAIR checkout -- . && git -C /tmp/rgw_oss_3/climate-iam/FAIR clean -fd
```
