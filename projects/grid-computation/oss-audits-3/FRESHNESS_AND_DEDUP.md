# Cross-Batch OSS Audit Freshness, Deduplication & Submission-Readiness Audit

> **Status & Scope**: Read-only cross-batch audit originally executed `2026-12-21` (`~00:52 KST` / `2026-12-20T15:52Z`) and **updated `2026-12-21` after all 18 Batch 3 audit subdirs landed** (inventory re-run via `python3 -B projects/grid-computation/oss-audits-3/check_batch_inventory.py`; live GitHub freshness table in §2 reflects the `2026-12-20T15:50Z` snapshot plus `calliope` live `main @ 79d9578b` observed in Wave 9 `#210`). **Zero** external GitHub mutations, **zero** `git commit`/`git push`, and **zero** edits to `oss-audits/`, `oss-audits-2/`, or any existing `oss-audits-3/` subdirectory README/patch. All findings across Batches 1–3 are **AI-authored local code audits** pending explicit owner review and authorization before any external contact or PR submission.

**Total Inventory**: **`206` packaged patches / reproducers across `55` unique patch-bearing repositories** (`16` Batch 1 + `15` Batch 2 + `175` Batch 3 across **`18` completed subdirectories**) — **`205` unique verified unreported bugs** after deduplicating **`1` cross-subdir duplicate (`DEM-01 == DEMAND-01`)**. **`0` unknown bug prefixes, `0` duplicate patch IDs** (after renaming `bonus-fixes/` collisions to `OEMOF-08` and `PP-09`).

---

## 1. Programmatic Cross-Batch Deduplication

Executed via [`check_batch_inventory.py`](check_batch_inventory.py) (read-only parser over all `206` `.patch` files; maps every bug ID prefix to its canonical GitHub repo and checks both `(repo, source_file)` pairs and exact `@@ -start,len @@` hunk overlaps):

```bash
python3 -B projects/grid-computation/oss-audits-3/check_batch_inventory.py
```

### Inventory Breakdown

| Batch / Subdir | Patches | Repros | Status |
| --- | ---: | ---: | --- |
| `oss-audits` (Batch 1) | 16 | 16 | Complete |
| `oss-audits-2` (Batch 2) | 15 | 15 | Complete |
| `oss-audits-3/bonus-fixes` | 3 | 3 | Complete (`OEMOF-08`, `PP-09`, `CLIMADA-06`) |
| `oss-audits-3/climate-iam` | 10 | 10 | Complete |
| `oss-audits-3/climate-indices` | 9 | 9 | Complete |
| `oss-audits-3/emissions-tools` | 8 | 8 | Complete |
| `oss-audits-3/flagship-buildings-thermal-deep` | 11 | 11 | Complete |
| `oss-audits-3/flagship-core-deep` | 9 | 9 | Complete |
| `oss-audits-3/flagship-grid-deep` | 6 | 6 | Complete |
| `oss-audits-3/flagship-opt-pv-deep` | 9 | 9 | Complete |
| `oss-audits-3/flagship-pv-thermal-deep` | 11 | 11 | Complete |
| `oss-audits-3/grid-data-ops` | 14 | 14 | Complete |
| `oss-audits-3/grid-flex-data` | 9 | 9 | Complete |
| `oss-audits-3/grid-systems` | 15 | 15 | Complete |
| `oss-audits-3/macro-energy` | 18 | 18 | Complete |
| `oss-audits-3/natlab-hybrids` | 8 | 8 | Complete |
| `oss-audits-3/pv-wind-oa` | 12 | 12 | Complete |
| `oss-audits-3/pypsaeur-sector-heat` | 5 | 5 | Complete |
| `oss-audits-3/renewables-bat` | 8 | 8 | Complete |
| `oss-audits-3/risk-iam-storage` | 10 | 10 | Complete |
| **Total** | **206** | **206** | **205 unique verified bugs (1 cross-subdir duplicate)** |

*(Note: `openscm/openscm-runner` and `opendsm/opendsm` were clean audits with 0 patches, `pvlib/pvlib-python` had a clean Wave 7 follow-up audit in `flagship-core-deep`, `pybamm-team/PyBaMM` was blocked by missing Rust `cargo >= 1.89` with 0 patches, and `emobpy` returned 404; so those non-patch repos do not appear in the `55` patch-bearing repos above.)*

### Cross-Subdir Repository & Hunk Overlaps

- **`18` repositories appear in >1 audited subdir** (expected after Waves 4–7 flagship deep audits and `bonus-fixes/`): `CLIMADA-project/climada_python`, `FZJ-IEK3-VSA/FINE`, `NatLabRockies/OCHRE`, `NatLabRockies/floris`, `NatLabRockies/rdtools`, `PyPSA/PyPSA`, `PyPSA/atlite`, `PyPSA/linopy`, `PyPSA/pypsa-eur`, `calliope-project/calliope`, `e2nIEE/pandapipes`, `e2nIEE/pandapower`, `grid-parity-exchange/Egret`, `oemof/dhnx`, `oemof/oemof-demand`, `oemof/oemof-solph`, `oemof/tespy`, and `pvlib/pvlib-python`.
- **`3` cross-subdir hunk overlaps detected across `40` shared `(repo, source_file)` pairs — ONLY `1` is a true duplicate bug**:
  - **TRUE DUPLICATE — `oemof/oemof-demand` :: `src/oemof/demand/vdi/dwd_try.py`**
    - `oss-audits-3/renewables-bat/dem_01_dwd_try_missing_geopandas` (`lines 16-22, 47-60`)
    - `oss-audits-3/risk-iam-storage/DEMAND-01` (`lines 12-23, 48-53`)
    - **Same root cause**: module-level `try: import geopandas as gpd; from shapely import Point except ModuleNotFoundError: pass` leaves `gpd`/`Point` unbound, causing `NameError` in `find_try_region()` instead of `ImportError` (also fails upstream's own `test_dwd_try_missing_geopandas`).
    - **Triage recommendation**: submit **only one** patch upstream (do not submit both). `DEMAND-01` moves both imports directly inside `find_try_region()`'s `try:` block (cleaner — avoids defining module-level `None` globals and handles `importlib.reload` cleanly). `DEMAND-02` and `DEMAND-03` in `src/oemof/demand/bdew/heat_building.py` are **distinct, non-duplicate** bugs.
  - **Adjacent context overlap only (DISTINCT) — `NatLabRockies/OCHRE` :: `ochre/Equipment/HVAC.py`**
    - `oss-audits/ochre_02_ashp_lockout_ideal_capacity` (`1208-1217`) vs `oss-audits-3/flagship-buildings-thermal-deep/OCHRE-06` (`1211-1218`): ideal-capacity lockout (`OCHRE-02`) vs `"ER Capacity"` key typo (`OCHRE-06`, lines `1214-1215`); rebase if applying both.
  - **1-line context boundary overlap only (DISTINCT) — `e2nIEE/pandapower` :: `pandapower/pf/run_dc_pf.py`**
    - `oss-audits-3/flagship-grid-deep/PP-04` (`145-153`) vs `oss-audits-3/bonus-fixes/PP-09` (`153-160`): VSC `VSC_VALUE_DC * baseMVA` (`PP-04`, lines `148-150`) vs PR `#3175` regression (`PP-09`, lines `108, 156-157`); verified stacking cleanly in `bonus-fixes/`.
- **Same-subdir overlapping source-file hunks (`1` pair, distinct bugs)**:
  - `electricitymaps/electricitymaps-contrib` :: `electricitymap/contrib/config/emission_factors_lookup.py` — `emaps_01_ef_tz_replace` (`86-95, 143-152`) vs `emaps_02_ef_mutation` (`86-92, 143-154`): adjacent lines, distinct bugs (timezone conversion vs in-place mutation); already noted in `climate-iam/README.md:37` to apply individually or rebase.
- **Other shared `(repo, source_file)` pairs (`36` remaining of `40` total)**: **0 source-line overlaps** — all strictly disjoint bugs in the same file (run `check_batch_inventory.py` to inspect full list).
- **Known test-file hunk note (outside source-file check)**: `PyPSA/linopy` `linopy_01` and `linopy_03` both append at line 644 of `test/test_dualization.py` (documented in `oss-audits-2/README.md:128,245`).
- **Resolved ID collisions (`0` remaining)**: `bonus-fixes/` renamed its distinct bugs from `OEMOF-07`/`PP-07` to **`OEMOF-08`** (`_generic_storage.py`) and **`PP-09`** (`run_dc_pf.py`/`newtonpf.py`) so all `206` patch stems across Batches 1–3 are globally unique (`duplicate_patch_stems: {}`).

---

## 2. Live Freshness & Open-PR Check on Batch 1 + Batch 2 (Read-Only `gh`, `2026-12-20T15:50Z`)

### Previously Submitted External PRs

| PR | Live State | Details |
| --- | --- | --- |
| `chengts95/rustpower#18` | **MERGED** | `mergedAt: 2026-12-19T17:08:48Z`, merge commit `662024ffc524c20939dff4133770aaed9999ab65`. Complete; no action needed. |
| `dclee131/PowerFlowCVXRS#4` | **OPEN** | `MERGEABLE`, `reviewDecision: ""`, `0` comments, `updatedAt: 2026-12-15T07:04:15Z`. No maintainer response yet. |

### All 12 Batch 1 + Batch 2 Repositories (Live Default-Branch `HEAD` vs Pinned SHA)

Checked via `gh api repos/<repo>/commits/<branch>`, `compare/<pin>...<live>`, and `gh issue/pr list --search "updated:>=2026-12-19"`:

| Batch | Repository | Branch | Pinned SHA | Live SHA | Movement | Audited Files Touched? | New Matching Issues/PRs (`>=2026-12-19`) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `PyPSA/PyPSA` | `master` | `fe3ff3d7` | `fe3ff3d7` | **SAME** | No | None (`PR #2288` multi-period voltage angles in `optimize.py`, `#2279` ramps, `#2278` `add()` — all distinct) |
| 1 | `e2nIEE/pandapower` | `develop` | `9860f086` | `9860f086` | **SAME** | No | None (`PR #3423` inspected: NaN `LoadflowNotConverged` check in `runpp_3ph.py`, distinct from `PP-02` `gs_eg0`) |
| 1 | `pvlib/pvlib-python` | `main` | `dc8ff6c4` | `ebdc82bd` | **MOVED (+3)** | **0/2** (`whatsnew*`, `epw.py`, `spa.py`, `tracking.py`) | None (`PR #3044` inspected: input-validation tests only in `test_singlediode.py` / `test_solarposition.py`) |
| 1 | `oemof/oemof-solph` | `dev` | `cb22cd57` | `cb22cd57` | **SAME** | No | None |
| 1 | `e2nIEE/pandapipes` | `develop` | `8f845229` | `d0804a3f` | **MOVED (+8)** | **0/2** (PR `#893` `from_to_node_col_tuples`, abstract branch/topology/plotting files) | None |
| 1 | `PyPSA/atlite` | `master` | `def60c45` | `f9b9e181` | **MOVED (+3)** | **0/2** (`#568` GloFAS, `#569` CSP docs, `#567` AI policy `docs/contributing/ai.md`) | None (`#564` closed Cutout.dx/dy) |
| 1 | `NatLabRockies/OCHRE` | `main` / `dev` | `0bf05035` / `92a78e41` | `0bf05035` / `92a78e41` | **SAME** | No | None |
| 2 | `PyPSA/linopy` | `master` | `1736a358` | `1736a358` | **SAME** | No | None (`PR #1250` NetCDF tuple labels) |
| 2 | `oemof/tespy` | `dev` | `5411c38c` | `3583c054` | **MOVED (+16, NEW!)** | **0/1** (`#1166/#1167` sectioned HX, `#1168/#1169` Separator, `v0.12.4 dev`, py314 CI; `combustion/engine.py` untouched) | None |
| 2 | `calliope-project/calliope` | `main` | `d871ceee` | `79d9578b` *(Wave 9, `#210`)* | **MOVED** (`d871ceee` → `79d9578b` as of Wave 9 `#210`; `CALLIOPE-05.patch` still applies cleanly w/ `--whitespace=error`) | `base.yaml:1431` unaffected | None noted |
| 2 | `NatLabRockies/rdtools` | `master` | `b5eb6e2d` | `b5eb6e2d` | **SAME** | No | None |
| 2 | `NatLabRockies/floris` | `main` | `8bcbbb1f` | `8bcbbb1f` | **SAME** | No | None (`#1222` wind-rose 360° edges) |

**Result**: **All `31/31` Batch 1+2 bugs remain unreported and untouched upstream** on `2026-12-20T15:50Z` (subsequently `calliope-project/calliope` `main` moved from `d871ceee` to `79d9578b` by Wave 9 `#210`, where `CALLIOPE-05.patch` still applies cleanly and reproduces the bug identically). Notice `oemof/tespy` moved `+16` commits since Batch 2's `2026-12-20T00:36Z` check — zero overlap with `combustion/engine.py`. *(File-level `compare` diff check only on the initial 4 moved HEADs; local repros were not re-executed against moved Batch 1+2 HEADs except `CALLIOPE-05` in Wave 9.)*

---

## 3. Submission-Readiness & AI-Policy Snapshot (`54` Earlier Patch-Bearing Repos; `55` Total Incl. `PyPSA/pypsa-eur`)

*(Note: for the complete Wave 4–9 policy-compliance audit covering all `55` repos incl. `PyPSA/pypsa-eur`, `163+` drafts, and Top-20 submission priorities, see [`POLICY_COMPLIANCE.md`](POLICY_COMPLIANCE.md) and [`README.md`](README.md). The table below retains the `2026-12-20T15:50Z` `54`-repo GitHub metadata snapshot verbatim.)*

- **Tier 1 (High-Impact Active)**: widely used active repos (`pushed >= 2026-06` and high adoption/stars or flagship AR6/grid/climate impact) with silent high-severity numerical/CO₂/cost/power-flow bugs.
- **Tier 2 (Active Specialized / Medium Impact)**: active repos with narrower user base, specialized module scope, or crash/edge-case severity.
- **Tier 3 (Inactive / Dormant or Latent)**: last push before `2025-12` (>1 year inactive) OR latent/low-impact helper with no current callers.
- **Caveat**: `Issue-first?` / `DCO?` reflect only what was explicitly observed in each batch's audit record (`"—"` means not flagged as required in that audit's README; always verify `CONTRIBUTING*` right before any authorized external PR).

| Tier | Repo (Batch/Subdir) | Stars | Last Push (UTC) | License | Target Branch | Bugs (Unique) | Issue-first / DCO | Explicit AI-Submission Policy | Max Climate / Decision Impact |
| --- | --- | ---: | --- | --- | --- | ---: | --- | --- | --- |
| **T1** | `PyPSA/PyPSA` (B1) | 2,295 | `2026-12-18` | MIT | `master` | 3 | — / — | **Open PR `#2287`** (`2026-12-18`) proposes strict human-written AI rules + vouching (`#2186`) | Storage CO₂ `-78.4%` (`1.13 Mt`), cost `-39.3%`, OPEX `-420%`, grid loss `-80.3%` |
| **T1** | `e2nIEE/pandapower` (B1) | 1,353 | `2026-12-18` | BSD-3 (GH `NOASSERTION`) | `develop` | 3 | — / — | None noted in B1 | OPF `2.0 pu` wipeout / divergence; hidden `105.5%` trafo overload; `-696%` 3ph power error |
| **T1** | `pvlib/pvlib-python` (B1) | 1,760 | `2026-12-19` | BSD-3-Clause | `main` | 2 | **Issue first** (`AGENTS.md`) / — | **`AGENTS.md`**: concise issue first, await invite; uninvited PRs closed without review; ≤5 bullets | PV `P_mp -5.14%`; `ModelChain` `+43.8–88.5%` fake AC across Volts/Amps cols |
| **T1** | `oemof/oemof-solph` (B1) | 440 | `2026-12-19` | MIT (GH `NOASSERTION`) | `dev` | 2 | — / — | None noted in B1 | Brownfield CO₂ `+104.5%`, phantom CAPEX `+150%`; CHP CO₂ `+96.1%` |
| **T1** | `e2nIEE/pandapipes` (B1) | 254 | `2026-12-18` | BSD-3 (GH `NOASSERTION`) | `develop` | 2 | — / — | None noted in B1 | H₂ pipe ΔP `-10.63%`; DH heat loss **`5.44×` (`+443.9%`)** (`text_k=0 K`) |
| **T1** | `PyPSA/atlite` (B1) | 423 | `2026-12-18` | MIT | `master` | 2 | — / — | **STRICT (`PR #567`, `docs/contributing/ai.md`)**: human-written PR/issue text, human-reviewed & tested; end-to-end automated submissions closed without review | Reindl Kelvin→°C POA `-47.1%` / PV CF `-41.9%`; noon CSP `-100%` |
| **T1** | `PyPSA/linopy` (B2) | 266 | `2026-12-18` | MIT | `master` | 3 | — / — | **`AGENTS.md`**: begin with `> [!NOTE] The following content was generated by AI.`, collapse logs, human-written replies | `dualize()` objective **`100,000×`** off; `rolling(min_periods)` makes feasible LP infeasible |
| **T1** | `oemof/tespy` (B2) | 448 | `2026-12-20` | MIT | `dev` | 1 | — / — | None noted in B2 | `CombustionEngine` Jacobian `0.0` / solver crash |
| **T1** | `calliope-project/calliope` (B2) | 383 | `2026-12-14` | Apache-2.0 | `main` | 4 | — / — | None found in `CONTRIBUTING.md`/`.github/` | Silent dropped `min_systemwide` & `cost_purchase_per_distance`; `+50` phantom inter-cluster SOC jump |
| **T1** | `OMS-NetZero/FAIR` (B3/`climate-iam`) | 163 | `2026-10-15` | Apache-2.0 | `master` | 4 | — / — | None found (open `#193` disclosed AI-found without objection) | AR6 CH₄ lifetime `NaN`; EBM `dt!=1` `+58.2%` forcing err; RCMIP aerosol crash |
| **T1** | `IAMconsortium/pyam` (B3/`climate-iam`) | 303 | `2026-12-07` | Apache-2.0 | `main` | 2 | — / — | None found in `CONTRIBUTING.rst` | GCAGES/Kyoto `HFC4310mee` crash; multi-group weighted quantiles crash |
| **T1** | `FZJ-IEK3-VSA/tsam` (B3/`climate-iam`) | 185 | `2026-12-18` | MIT | `develop` | 2 | — / — | **STRICT (`AGENTS.md`)**: AI note banner + **human writes own intent/motivation** + **no agent review replies** | Rescale peak clipping `-33.0%`; partial-period weighted-rep mean **`+16.1%`** while reporting `0%` dev |
| **T1** | `electricitymaps/electricitymaps-contrib` (B3/`climate-iam`) | 4,060 | `2026-12-18` | **AGPL-3.0** | `master` | 2 | — / — | `AGENTS.md` (public-visibility hygiene; no AI ban) | Wrong-year EF lookup on non-UTC aware datetimes; shared dict mutation |
| **T1** | `CLIMADA-project/climada_python` (B3/`risk-iam-storage`) | 507 | `2026-12-18` | **GPL-3.0** | **`develop`** | 5 | — / — | **STRICT (`AI_POLICY.md`, PR `#1342`)**: human owns/understands every line; **PRs listing an LLM as co-author closed without discussion** | Unsorted `DiscRates` NPV **`-8.33%`**; `lam=0` silently overridden; single-year CB `NaN` |
| **T1** | `Ouranosinc/xclim` (B3/`grid-flex-data`) | 412 | `2026-12-18` | Apache-2.0 | `main` | 2 | — / — | **STRICT (`AI_POLICY.md`, `AGENTS.md`)**: human-drafted PR text; `Assisted-by:` trailer; disclosure section; no AI edits to CI/docs/dotfiles; no training on code | `wind_power_potential` crashes every call w/ `air_density`; `NaN -> 0.0` |
| **T1** | `fboerman/entsoe-py` (B3/`grid-flex-data`) | 759 | `2026-11-24` | MIT | `master` | 4 | — / — | **`CONTRIBUTING.md`**: no copy-pasted AI walls of text; **prohibits offline tests** (must fold into live tests) | `Actual Consumption` sign flip `+500` vs `-500`; shifted balancing bid timestamps |
| **T1** | `gridstatus/gridstatus` (B3/`grid-data-ops`) | 461 | `2026-12-17` | BSD-3-Clause | `main` | 3 | — / — | None found in `CONTRIBUTING.md` | ERCOT fall-back DST silently swaps 1–2 AM load; CAISO drops PST hour |
| **T1** | `SanPen/VeraGrid` (B3/`grid-systems`) | 657 | `2026-12-18` | MPL-2.0 | **`devel`** | 1 | **Issue first** / — | None in `CONTRIBUTING.md` | UC `cost_0`/`startup_cost` inflated **`100×`** (`Sbase=100`), flips unit commitment |
| **T1** | `PowerGridModel/power-grid-model` (B3/`grid-flex-data`) | 266 | `2026-12-18` | MPL-2.0 | `main` | 2 | — / **DCO (`git -s`)** | Project maintains `power-grid-model-ai` skills (`README.md:47`) | Wrong sensor IDs flagged in state-estimation validation; `KeyError` crash |
| **T1** | `PyPSA/powerplantmatching` (B3/`macro-energy`) | 238 | `2026-12-18` | MIT (GH `NOASSERTION`) | `master` | 5 | — / — | **STRICT (`docs/ai.md`)**: *"Fully automated agentic submissions are not appropriate!... closed without review"* (human description, MIT consent, release notes) | Storage `max_hours` & unit `Efficiency` **`-50%`** (`NaN` denom); overwrites all non-NaN `Duration` |
| **T1** | `NatLabRockies/OpenOA` (B3/`pv-wind-oa`) | 263 | `2026-12-18` | BSD-3-Clause | **`develop`** | 3 | — / — | None found in `contributing.md` | Electrical loss `NaN`/crash; `-500 W` rows unflagged; wind shear `+41.4%` error |
| **T1** | `NatLabRockies/floris` (B2) | 307 | `2026-12-10` | BSD-3-Clause | `main` | 4 | — / — | None found in `CONTRIBUTING.md`/`.github/` | Legacy `TurbOPark` wake deficit `-40.1%`; derated `Ct` `NaN`/`-12.2%` |
| **T1** | `NatLabRockies/rdtools` (B2) | 190 | `2026-10-20` | MIT | `master` | 3 | — / — | None found | Outage loss wrap-around drops `2.49 kWh`; monthly rollup drops 1 day (`-3.6%`) |
| **T2** | `NatLabRockies/OCHRE` (B1) | 76 | `2026-06-29` | BSD-3-Clause | **`dev`** | 2 | Link issue / — | None noted in B1 (`pull_request_template.md`) | Residential ZIP P/Q swapped (`12–13×`); winter ASHP peak **`+43.0%`** |
| **T2** | `NatLabRockies/PVDegradationTools` (B3/`pv-wind-oa`) | 54 | `2026-12-09` | BSD-3 (GH `NOASSERTION`) | `main` | 4 | — / — | None found in `CONTRIBUTING.md` | Arrhenius missing `+273.15` (`1.96e-96×`!); diffusion `±7.34e+27`; dew `+7.0%` |
| **T2** | `NatLabRockies/bifacial_radiance` (B3/`pv-wind-oa`) | 112 | `2026-09-25` | BSD-3-Clause | `main` | 2 | — / — | None found at root | Inverted seasonal hemispheres; measured tracker AOI **`+50.4°`** |
| **T2** | `NatLabRockies/solar-data-tools` (B3/`pv-wind-oa`) | 103 | `2026-12-04` | BSD-2 (GH `NOASSERTION`) | `main` | 3 | — / — | None found (`CONTRIBUTING.md`: `ruff==0.9.6`) | Clear-sky Viterbi `+125.8%` cost; broken seed/soiling; `solver=None` crash |
| **T2** | `NatLabRockies/BLAST-Lite` (B3/`natlab-hybrids`) | 84 | `2026-11-03` | BSD-3 (`pyproject`: Apache) | `main` | 3 | — / — | None found (AI-labeled PRs `#11/#12` open) | Drops 5 days/yr (`-1.37%`); broken periodic interp; zero SOC continuity shift |
| **T2** | `NatLabRockies/HOPP` (B3/`natlab-hybrids`) | 42 | `2026-04-10` | BSD-3-Clause | `main` | 2 | — / — | None found at root | Heuristic battery SOC infeasible (`-0.375` residual); wrong `dt` scaling |
| **T2** | `NatLabRockies/flasc` (B3/`natlab-hybrids`) | 47 | `2026-10-01` | BSD-3-Clause | `main` | 2 | — / — | Open PR `#273` adds `AGENTS.md` | `min_periods` silently masks nothing |
| **T2** | `NatLabRockies/bifacialvf` (B3/`climate-indices`) | 35 | `2026-06-22` | BSD-3 (GH `NOASSERTION`) | `main` | 5 | — / — | None found | TMY3 sunset `-11.6°` below horizon; debug `tst=8.877` (`-315%` spacing); copy-paste front/back |
| **T2** | `pvlib/pvanalytics` (B3/`climate-indices`) | 148 | `2026-07-08` | MIT | `main` | 2 | — / — | None found | Daytime `Series` crash; `filtering=False` `UnboundLocalError` |
| **T2** | `FZJ-IEK3-VSA/FINE` (B3/`grid-systems`) | 103 | `2026-12-17` | MIT (GH `NOASSERTION`) | `develop` | 6 | — / — | None found | Cyclic wrap `+33.3%` cost; dropped `socOffset`; wrong TSA period order |
| **T2** | `tum-ens/urbs` (B3/`grid-systems`) | 211 | `2026-11-24` | **GPL-3.0** | `master` | 5 | — / — | None found | Crashes every DCPF & intertemporal model; `25×` cost dup; DCPF `2×` missing `dt` |
| **T2** | `oemof/dhnx` (B3/`grid-systems`) | 46 | `2026-12-14` | MIT | `dev` | 3 | — / — | None found | `cp*T` vs enthalpy **`+10.3%`** (`120/70°C`); `16/17` pipes report `0.0` flow |
| **T2** | `oemof/oemof-demand` (B3/`renewables-bat`+`risk-iam-storage`) | 77 | `2026-12-19` | MIT | `dev` | 4 (**3 uniq**) | — / — | None found (`CONTRIBUTING.rst`; open PR `#107` discloses Codex) | `15min` heat demand **`-26.8%`** (`+4.67°C`); `KeyError` `<= -21°C`; `NameError` (`DEM-01 == DEMAND-01`) |
| **T2** | `oemof/cydets` (B3/`risk-iam-storage`) | 41 | `2026-12-17` | MIT | `master` | 1 | — / — | None found | Battery SOC `doc` **`-75.0%`** (5× rev distortion; `20–30%` random series) |
| **T2** | `TemoaProject/temoa` (B3/`emissions-tools`) | 116 | `2026-12-18` | MIT | **`unstable`** | 2 | **Issue first** (sig. changes) / — | None found (`CONTRIBUTING.md`: Conventional Commits, ruff, mypy) | Startup-emission **`2.00×` double-count**; MGA `+12.98%` budget breach |
| **T2** | `IAMconsortium/nomenclature` (B3/`emissions-tools`) | 24 | `2026-12-18` | Apache-2.0 | `main` | 3 | — / — | **Open issue `#628`** (`2026-12-09`, *"Add guidelines on LLM use"*) — re-check before PR | Negative CO₂/CDR target validation inverted bounds |
| **T2** | `primap-community/primap2` (B3/`emissions-tools`) | 11 | `2026-12-18` | Apache-2.0 | `main` | 2 | — / — | None found in `CONTRIBUTING.md` | Negative CO₂ sink rejected / silent negative fill when disallowed |
| **T2** | `openscm/openscm-units` (B3/`emissions-tools`) | 9 | `2026-03-06` | BSD-3-Clause | `main` | 1 | — / — | None found | **`236`** species-metric pairs silently return `nan CO2e` |
| **T2** | `openscm/scmdata` (B3/`climate-indices`) | 10 | `2026-06-19` | BSD-3-Clause | `main` | 2 | — / — | None found | Wrong intercept unit (`/ second`); broken on `xarray 2026.12` |
| **T2** | `FraunhoferIWES/foxes` (B3/`renewables-bat`) | 41 | `2026-12-16` | MIT | `main` | 3 | — / — | **`AGENTS.md`/`CLAUDE.md`** explicitly support AI agents (`public`/`restricted`) | `WSProduct` unwaked `-100%`; B&P2016 `x0/D +27.1%` / power `-37.9%` |
| **T2** | `grid-parity-exchange/Egret` (B3/`grid-data-ops`) | 176 | `2026-11-08` | BSD-3 (GH `NOASSERTION`) | `main` | 4 | — / — | None found in `CONTRIBUTING.md` | `pochet_wolsey` `5×` startup cost; `damcikurt` wrong `UnitStart` index (`110 MW`) |
| **T2** | `grid-parity-exchange/Prescient` (B3/`macro-energy`) | 41 | `2026-05-29` | BSD-3 (GH `NOASSERTION`) | `main` | 5 | — / — | None found in `CONTRIBUTING.md` | Hour-23 uplift `-100%`; curtailment **`4.0×`**; RT reserves `-100%` |
| **T2** | `rwl/PYPOWER` (B3/`macro-energy`) | 417 | `2026-08-01` | BSD-3 (GH `NOASSERTION`) | `master` | 4 | — / — | None found | SciPy ≥ 1.13 crash on dispatchable loads; `opf_costfcn` off-by-one; `makePTDF` shape |
| **T2** | `iiasa/ixmp4` (B3/`risk-iam-storage`) | 14 | `2026-10-16` | MIT | `main` | 1 | — / — | None found | `value is np.nan` misses `float('nan')` / `np.float64('nan')` *(DB pytest unrun)* |
| **T3** | `citylearn-project/CityLearn` (B3/`grid-flex-data`) | 666 | `2026-12-19` | MIT | `master` | 1 | — / **DCO (`git -s`)** | `CONTRIBUTING.md`/`AGENTS.md`: human review & description (no assistant paths/logs) | **Latent** (`net_export=False` has 0 current callers in repo) |
| **T3** | `wind-python/windpowerlib` (B3/`renewables-bat`) | 402 | **`2024-02-20`** | MIT | `dev` | 2 | — / — | None found | **Inactive >2.8 yr** (unsorted curves `-100%`; TI reuse `+22.3%`) |
| **T3** | `oemof/oemof-thermal` (B3/`renewables-bat`) | 36 | **`2025-05-26`** | MIT | `dev` | 2 | — / — | None found | **Inactive >1.5 yr** (CSP below-horizon `28.4×`; broken `solph 0.6` facades) |
| **T3** | `switch-model/switch` (B3/`grid-data-ops`) | 159 | **`2025-07-07`** | Apache-2 (GH `NOASSERTION`) | `master` | 4 | — / — | None found | **Inactive >1.4 yr** (`1000×` GWh export error; hydro `inf` bypass) |
| **T3** | `OSeMOSYS/otoole` (B3/`grid-data-ops`) | 33 | **`2024-11-18`** | MIT | `master` | 3 | — / — | None found in `CONTRIBUTING.rst` | **Inactive >2 yr** (`crf` multi-region crash; in-place mutations) |
| **T3** | `pvlib/solarfactors` (B3/`natlab-hybrids`) | 18 | `2026-01-15` | BSD-3-Clause | `main` | 1 | — / — | None found | Low commit cadence (~11 mo); in-place `vf_matrix` mutation (`-0.146` row sum) |
| **T3** | `Breakthrough-Energy/PowerSimData` (B3/`macro-energy`) | 65 | **`2023-08-02`** | MIT | `develop` | 4 | — / — | None found | **Inactive >3.3 yr** (curtailment `150%` baked into tests; `new_branch` dropped) |

*(Verify exact tier sums: T1 = 23, T2 = 24, T3 = 7 → **`23 + 24 + 7 = 54` unique patch-bearing repos**; unique bugs sum = `151`.)*

---

## 4. Recommended Owner Triage Order (When Authorizing Submissions)

1. **Issue-first / fast-check blockers before opening any PR**:
   - **`pvlib/pvlib-python`** (`PVLIB-01/02`) — open concise GitHub issues first and await invite.
   - **`SanPen/VeraGrid`** (`veragrid_01`) — open issue first; rebase against `devel`.
   - **`TemoaProject/temoa`** (`TEMOA-01/02`) — open issue for significant changes; target `unstable`.
   - **`IAMconsortium/nomenclature`** (`NOM-01..03`) — check resolution of open `#628` (LLM policy).
   - **`fboerman/entsoe-py`** (`ENTSOE-01..04`) — convert offline tests to live tests before PR.
2. **Strict human-ownership AI policies (never submit unedited AI text or LLM co-author trailers)**:
   - `CLIMADA-project/climada_python` (`AI_POLICY.md`, **no LLM co-author tags**), `PyPSA/atlite` (`#567`), `PyPSA/PyPSA` (`#2287`), `PyPSA/powerplantmatching` (`docs/ai.md`), `FZJ-IEK3-VSA/tsam` (`AGENTS.md`), `Ouranosinc/xclim` (`AI_POLICY.md`), `PyPSA/linopy` (`AGENTS.md`).
3. **Deduplication reminder**: for `oemof/oemof-demand`, submit **only `DEMAND-01`** (skip `dem_01_dwd_try_missing_geopandas`) alongside `DEMAND-02` and `DEMAND-03`.
4. **Pre-submission CI checks still owed** (flagged honestly in subdir READMEs): full GIS `climada_python` CI suite (`CLIMADA-01..05`), live DB/API `ixmp4` pytest (`IXMP4-01`), `ruff==0.9.6` on `solar-data-tools` (`SDT-01..03`), `egret`/`cbc` tests on `Egret`/`switch`/`dhnx`, and `tox` on `oemof-demand`.
