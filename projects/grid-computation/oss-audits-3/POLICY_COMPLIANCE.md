# Batch 3 PR-Draft Policy Compliance & Submission-Readiness Audit (`POLICY_COMPLIANCE.md`)

> **Status & Privacy Scope**: Read-only local compliance audit executed `2026-12-21` via [`check_pr_drafts.py`](check_pr_drafts.py). **Zero** external GitHub mutations, **zero** `git commit`/`git push`, **zero** edits to prior audit files or drafts, **zero** references to `human_action_request.md`, and **zero** raw gitignored draft bodies reproduced here. All drafts remain local, AI-authored staging notes pending human review and explicit owner authorization.

---

## 1. Executive Summary (`175` Drafts / `55` Unique Repos / `18` Wave Dirs)

- **Scanned**: **`175` local `.md` drafts** across **`18` completed wave directories** under `workspace/agy/oss_3/*/pr_drafts/` (`0` unmapped drafts, `0` pending dirs; `flagship-core-deep` [`9`] and `bonus-fixes` [`3`] added and re-scanned in Milestone 2).
- **Unique bugs in Batch 3 drafts**: **`174` unique** (`175` minus `1` known cross-subdir duplicate: `renewables-bat/dem_01_dwd_try_missing_geopandas.md == risk-iam-storage/DEMAND-01.md` — submit `DEMAND-01` only). *(Batch 1 [`16`] and Batch 2 [`15`] live outside `workspace/agy/oss_3/`, giving `205` unique bugs total across Batches 1–3.)*
- **Unique repositories**: **`55`** (`54` from earlier `FRESHNESS_AND_DEDUP.md` snapshot plus `PyPSA/pypsa-eur`, audited in Waves 4 and 7).
- **Automated hygiene checks (`check_pr_drafts.py`, re-run live over all `175` drafts after adding `EGRET-` to `REPO_MAP`)**:
  - `COAUTHOR_AI_TAG`: **`0 / 175`** (passes `CLIMADA` zero-LLM-co-author gate).
  - `CONTAINS_LOCAL_PATH` (`/Users/`, `/tmp/`, `GoogleDrive`, `human_action_request.md`, `workspace/agy/`): **`0 / 175`**.
  - `CONTAINS_REPO_RELATIVE_REF` (`projects/grid-computation/` staging links): **`135 / 175`** drafts link to local patch/repro paths inside this repo — strip or replace with PR-relative context before external submission (`bonus-fixes` `3/3` drafts plus `CL-01.md`, `PGM-01/02.md`, `XCLIM-01/02.md`, `ENTSOE-01.md`, `temoa_01/02.md`, and `FINE-09.md` already have `repo_rel=False`).
  - `MISSING_TARGET_BRANCH`: **`0 / 175`** across all `16` non-default target-branch repos.
  - `MISSING_DCO_REMINDER`: **`0 / 3`** (`CityLearn`, `power-grid-model`).
  - `MISSING_LINOPY_AI_BANNER` / `MISSING_LINOPY_DETAILS_TAG`: **`0 / 2`** (`LINOPY-04.md`, `LINOPY-05.md`).
  - `MISSING_VERBATIM_POLICY_WARNING`: **`0 / 8`** (`PYPSAEUR-01..07`, `ATLITE-03`).
  - `PVLIB_HAS_HEADINGS` / `PVLIB_TOO_LONG`: **`0 / 2`** (`PVLIB-03.md`, `PVLIB-04.md`: both exactly `4` non-empty lines, `0` headings).
  - `XCLIM_MISSING_ASSISTED_BY_NOTE`: **`0 / 2`** (`XCLIM-01.md`, `XCLIM-02.md`: exact `Assisted-by:` matches).
  - `DUPLICATE_SKIP_USE_DEMAND_01`: **`1`** (`renewables-bat/dem_01_dwd_try_missing_geopandas.md`).
  - `ENTSOE_REFERENCES_OFFLINE_TEST`: **`4`** (`grid-flex-data/ENTSOE-01..04.md` — **expected flag**: drafts document local offline tests that must be folded into live `tests/test_pandas.py` before any upstream PR).

### Counts by Wave Directory & Policy Class

| Wave Dir (`workspace/agy/oss_3/`) | Drafts | Status | Policy Class | Repos | Drafts |
| --- | ---: | --- | --- | ---: | ---: |
| `bonus-fixes` | 3 | Complete | `permissive` (13 explicit + 21 default) | 34 | 118 |
| `climate-iam` | 10 | Complete | `strict_ai` (human-rewrite / strict gates) | 10 | 32 |
| `climate-indices` | 9 | Complete | `t3_inactive` (last push > 1 yr / low cadence) | 6 | 16 |
| `emissions-tools` | 8 | Complete | `conditional` (issue-first / `#628` / DCO) | 4 | 8 |
| `flagship-bt-deep` *(maps to `flagship-buildings-thermal-deep/`)* | 11 | Complete | `t3_latent` (DCO + 0 current callers) | 1 | 1 |
| `flagship-core-deep` | 9 | Complete | **Total** | **55** | **175** |
| `flagship-opt-pv-deep` | 9 | Complete | | | |
| `flagship-pv-thermal-deep` | 11 | Complete | | | |
| `grid-data-ops` | 14 | Complete | | | |
| `grid-flex-data` | 9 | Complete | | | |
| `grid-systems` | 15 | Complete | | | |
| `macro-energy` | 18 | Complete | | | |
| `natlab-hybrids` | 8 | Complete | | | |
| `pv-wind-oa` | 12 | Complete | | | |
| `pypsaeur-sector-heat` | 5 | Complete | | | |
| `renewables-bat` | 8 | Complete | | | |
| `risk-iam-storage` | 10 | Complete | | | |

---

## 2. Per-Repo Compliance Gate Matrix (Non-Trivial Rules)

### A. Strict AI / Human-First Repositories (`10` repos, `32` drafts)

| Repository | Drafts | Target Branch | Required Upstream Gate | Checker Result |
| --- | ---: | --- | --- | --- |
| `PyPSA/PyPSA` | 1 (`PYPSA-04`) | `master` | Open PR `#2287` proposes strict human-written AI rules + vouching (`#2186`). | `flags=[]` (human + `#2287` warning present) |
| `PyPSA/pypsa-eur` | 7 (`PYPSAEUR-01..07`) | `master` | `doc/contributing.md:65-87` bans end-to-end automated PRs; human-written description; `doc/release_notes.md` `Bugfix:` bullet. | `flags=[]` (all 7 include policy warning; Waves 7 drafts include verbatim block) |
| `PyPSA/atlite` | 1 (`ATLITE-03`) | `master` | `docs/contributing/ai.md` (`#567`) bans end-to-end automated PRs; human-written description. | `flags=[]` (verbatim warning present) |
| `PyPSA/powerplantmatching` | 5 (`ppm_01..05`) | `master` | `docs/ai.md` bans automated PRs; human-written description, MIT consent, release notes. | `flags=[]` (human + `docs/ai.md` notes present) |
| `PyPSA/linopy` | 2 (`LINOPY-04..05`) | `master` | `AGENTS.md`: start with `> [!NOTE]` AI banner, collapse verbose logs in `<details>`, human-written replies. | `flags=[]` (both pass banner + `<details>`) |
| `FZJ-IEK3-VSA/tsam` | 2 (`tsam_01..02`) | `develop` | `AGENTS.md`: AI banner + human writes intent/motivation + no agent review replies. **Tooling gate**: 7 golden CSV diffs (`--update-golden` sign-off). | `flags=[]` (both pass banner, `<details>`, human-intent reminder, `develop`) |
| `Ouranosinc/xclim` | 2 (`XCLIM-01..02`) | `main` | `AI_POLICY.md`/`AGENTS.md`: human-drafted PR text, `Assisted-by:` trailer, disclosure section, `CHANGELOG.rst`, no AI edits to CI/docs/dotfiles, no training. | `flags=[]` (both include `Assisted-by:`, `repo_rel=False`) |
| `CLIMADA-project/climada_python` | 6 (`CLIMADA-01..06`) | **`develop`** | `AI_POLICY.md` (`#1342`): **zero LLM co-author tags** (auto-closed otherwise); human owns every line. **Tooling gate**: full GIS CI suite pending. | `flags=[]` (`0` co-author tags, `develop` noted) |
| `fboerman/entsoe-py` | 4 (`ENTSOE-01..04`) | `master` | `CONTRIBUTING.md`: no AI walls of text; **prohibits offline tests** (fold into live `tests/test_pandas.py` with API key before PR). | **`ENTSOE_REFERENCES_OFFLINE_TEST` (4/4)** — drop offline test files prior to submission |
| `pvlib/pvlib-python` | 2 (`PVLIB-03..04`) | `main` | `AGENTS.md`: **strict issue-first** (≤5 lines, zero headings; do **not** open uninvited PR; human posts). *(B1 `PVLIB-01/02` outside `oss_3` also follow issue-first.)* | `flags=[]` (`4` lines, `0` headings each) |

### B. Conditional / Non-Default Branch / DCO / Pre-Submission Tooling Gates

| Repository | Drafts | Target Branch | Gate / Action Required Before Any PR |
| --- | ---: | --- | --- |
| `SanPen/VeraGrid` | 1 (`veragrid_01`) | **`devel`** | **Issue-first** per `CONTRIBUTING.md`; rebase/verify patch against `devel`. |
| `TemoaProject/temoa` | 2 (`temoa_01..02`) | **`unstable`** | **Issue-first** for significant changes; Conventional Commits, `ruff`, `mypy`; target `unstable` (not `main`). |
| `IAMconsortium/nomenclature` | 3 (`nom_01..03`) | `main` | Check resolution of **open issue `#628`** (*"Add guidelines on LLM use in DEVELOPING.rst"*). Preserve CRLF in `tests/test_codelist.py` (`nom_03`). |
| `PowerGridModel/power-grid-model` | 2 (`PGM-01..02`) | `main` | **DCO sign-off** (`git commit -s`); CI enforces `--cov-fail-under=95`. |
| `citylearn-project/CityLearn` | 1 (`CL-01`) | `master` | **DCO sign-off** (`git commit -s`); no assistant notes/paths/logs; `ruff` check; **T3 latent** (`net_export=False` has `0` callers today). |
| `NatLabRockies/solar-data-tools` | 3 (`SDT-01..03`) | `main` | **`ruff==0.9.6`** formatting gate before PR. |
| `iiasa/ixmp4` | 1 (`IXMP4-01`) | `main` | **Full DB/API pytest not yet executed** (`SQLAlchemy`/`psycopg`/`litestar`/`alembic` absent in lean venv; AST + `py_compile` only). |
| `NatLabRockies/bifacialvf` | 5 (`BVF-01..05`) | `main` | **`BVF-02` golden fixture** (`TRACKED_ENDTOEND_GTIFRONT`) intentionally untouched pending maintainer sign-off. |
| `FZJ-IEK3-VSA/FINE` | 9 (`fine_01..06`, `FINE-07..09`) | **`develop`** | **`FINE-07`** updates `test_ramping_constraints.py`; **`FINE-09`** updates `test_etl_NPV` hardcoded `2060` annuity (`0.902734 -> 0.971516`). |
| `oemof/oemof-demand` | 4 (**3 unique**) | **`dev`** | **Duplicate skip**: submit **`DEMAND-01`** only (skip `renewables-bat/dem_01_dwd_try_missing_geopandas.md`); run `tox` before PR. |
| `e2nIEE/pandapower` | 6 (`PP-04..09`) | **`develop`** | Target `develop`; `[upcoming release]` changelog entry; Google docstrings. *(Note `PP-04` is reporting-only per `IMPACT_BENCHMARKS.md`; `PP-09` restores merged PR `#3175` regression.)* |
| `e2nIEE/pandapipes` | 2 (`PANDAPIPES-03..04`) | **`develop`** | Target `develop`. |
| `oemof/oemof-solph` / `tespy` / `dhnx` | 6 / 2 / 1 | **`dev`** | Target `dev` (`OEMOF-03..08` incl. `flagship-core-deep` `OEMOF-07` & `bonus-fixes` `OEMOF-08`; `tespy`: `docs/whats_new/*`; `dhnx`: note `in_1_sum_max` semantics & pre-existing `example_01`/`_02` failures). |
| `grid-parity-exchange/Egret` | 10 (`egret_01..04`, `EGRET-05..10`) | `main` | BSD license agreement checkbox in `.github/PULL_REQUEST_TEMPLATE.md`. |
| `NatLabRockies/OCHRE` | 7 (`OCHRE-03..09`) | **`dev`** | Default `HEAD` is `main`, active PRs target **`dev`**; link issue. |
| `NatLabRockies/OpenOA` | 3 (`OPENOA-01..03`) | **`develop`** | Target `develop`. |
| `electricitymaps/electricitymaps-contrib` | 2 (`emaps_01..02`) | `master` | `AGENTS.md` public-visibility hygiene; **AGPL-3.0**. Overlapping hunk lines (`86-95`/`143-154`) — rebase second PR after first. |
| `openscm/openscm-units` | 1 (`oscm_01`) | `main` | Changelog entry + strict `mypy` / `ruff` numpy docstrings / 90% coverage. |
| `primap-community/primap2` | 2 (`primap_01..02`) | `main` | `changelog/{pr}.thing.md` fragment. |
| **T3 Inactive (exclude from priority)** | 16 drafts | various | `windpowerlib` (2, `2024-02`), `oemof-thermal` (2, `2025-05`), `switch` (4, `2025-07`), `otoole` (3, `2024-11`), `solarfactors` (1, `2026-01` low cadence), `PowerSimData` (4, `2023-08`). |

*(Also verify `doc/contributing` / `AGENTS.md` one more time immediately before any authorized external PR; `NatLabRockies/flasc` had open PR `#273` proposing `AGENTS.md`, and `flagship-core-deep` is still pending.)*

---

## 3. Human-First Top-20 Submission Priority List

Excludes all **`T3` inactive/latent** drafts (`17`), the **`DEM-01` duplicate** (`1`), unrun DB-stack **`IXMP4-01`** (`1`), and pure-reporting/low-impact items where higher-impact silent physics/accounting defects exist. Impact metrics come from [`IMPACT_BENCHMARKS.md`](IMPACT_BENCHMARKS.md), [`IMPACT_BENCHMARKS_2.md`](IMPACT_BENCHMARKS_2.md), and the verified Wave READMEs.

### Top-10 Cleanest Permissive-Policy High-Impact Bugs

| # | ID | Repo (`target`) | License | Measured Impact (Realistic or Verified Repro) | Remaining Pre-PR Step |
| ---: | --- | --- | --- | --- | --- |
| 1 | `OSCM-01` | `openscm/openscm-units` (`main`) | BSD-3 | **`236 / 1,144` (`20.63%`)** IPCC GWP cells silently convert to `NaN CO2e` (`SARGWP100` `61.5%`, `AR6GWP100` `13.5%`). | Add changelog entry; run `ruff`/`mypy`. |
| 2 | `DEMAND-02` | `oemof/oemof-demand` (`dev`) | MIT | `15-min` German `EFH`/`GHD`: max daily err **`66.29%`/`55.45%`**, winter MAE `4.49%`/`4.99%` → `0.11%`/`0.13%`, peak `+4.15%`/`+3.74%`. | Run `tox`; strip repo-rel link. |
| 3 | `OEMOF-03` | `oemof/oemof-solph` (`dev`) | MIT | TSAM `GenericInvestmentStorageBlock` loss: **`+110.88%` obj**, `-49.03%` storage, `2,431 tCO₂` proxy gas vs `0.0` (`0.2%→2.0%/h`). | Human review; target `dev`. |
| 4 | `FOXES-02` | `FraunhoferIWES/foxes` (`main`) | MIT | `AGENTS.md` AI-friendly! `400 MW` farm: **`-16.93 GWh/yr` (`-0.98%`)** at `TI=0.06`, **`-32.26 GWh/yr` (`-1.88%`)** at `TI=0.04`. | Human review; strip repo-rel link. |
| 5 | `PVDEG-01` | `NatLabRockies/PVDegradationTools` (`main`) | BSD-3 | Arrhenius missing `+273.15`: Munich `inf`, positive-only `13.9–65.8 °C` `5.11e34×`, Singapore `3.79e51×`. | Human review; strip repo-rel link. |
| 6 | `FINE-03` | `FZJ-IEK3-VSA/FINE` (`develop`) | MIT | Cyclic wrap on `upTimeMin`: **`+55.56%`** cost (`N=24 h`), `+8.36%` (`N=168 h`), `+1.97%` (`N=720 h`) when triggered. | Human review; target `develop`. |
| 7 | `PP-05` | `e2nIEE/pandapower` (`develop`) | BSD-3 | `DroopControl` double-negative positive feedback (`+2.00` vs `-2.00 Mvar`) + no-deadband `TypeError`. | Changelog + Google docstrings. |
| 8 | `PANDAPIPES-03` | `e2nIEE/pandapipes` (`develop`) | BSD-3 | `Pipe.get_internal_results` indexes `node_pit` with branch indices (`8.20%` err; `IndexError` on 5-pipe mesh; distinct from `#894`). | Human review; target `develop`. |
| 9 | `TESPY-03` | `oemof/tespy` (`dev`) | MIT | `CombustionEngine.entropy_balance()`: Second Law balance error **`+1,307.80 W/K (+81.1%) → -2.27e-13 W/K`**. | Add `docs/whats_new/*` entry. |
| 10 | `HOPP-01` | `NatLabRockies/HOPP` (`main`) | BSD-3 | Heuristic battery (`15 MW` limit, variable `dt`): **`7,015/8,760` (`80.08%`)** infeasible vs `0`; `13,996.94 MWh` SOC drift. | Human review; strip repo-rel link. |

*(Strong permissive runners-up: `CALLIOPE-05` [`-7.35 pp` weighted curtailment], `RDTOOLS-04` [`-25%` insolation-weighted avg] / `RDTOOLS-05` [`100×` CODS bound], `FAIR-03` [`+0.312 °C` `add_forcing` `dt` bug], `OPENOA-03` [`+3.24%` CF proxy on integer winds], `CYDETS-01` [`-42.59%` EFC on `24 h` slices], `OCHRE-03..09`, `gridstatus_01..03` DST fixes, and conditional issue-first `veragrid_01` [`100×` UC cost on `devel`] / `temoa_01..02` [`1.50×` emiss / `+12.98%` MGA on `unstable`].)*

### Top-10 Strict-Human-Rewrite Flagship Bugs

*(Require human-authored text and full manual ownership per each repo's policy — never post unedited AI prose.)*

| # | ID | Repo (`target`) | License | Policy Blocker | Measured Impact |
| ---: | --- | --- | --- | --- | --- |
| 1 | `PYPSA-04` | `PyPSA/PyPSA` (`master`) | MIT | Open `#2287` strict AI rules + `#2186` vouching | `SU>RU`/`SD>RD` output-floor defect (`100×` toy; `+6.99%` curtailment, `~1,005 MWh` dispatch shift in flex `168 h`). |
| 2 | `LINOPY-04` | `PyPSA/linopy` (`master`) | MIT | `AGENTS.md`: `> [!NOTE]` banner + `<details>` + human replies | Persistent updates drop variable/constraint/obj scaling (`infeasible`, `100×` optima). |
| 3 | `PYPSAEUR-02` | `PyPSA/pypsa-eur` (`master`) | MIT | `doc/contributing.md:65-87` + release note + `#2117` context | `HCDAUGHTER` `NaN` wipes **`-14.2%` to `-92.7%`** neutral CO₂ storage (`-291.3 Gt` at `50% NaN`). |
| 4 | `PYPSAEUR-03` | `PyPSA/pypsa-eur` (`master`) | MIT | `doc/contributing.md:65-87` + release note | Solar thermal population scalar cancels (`[0.5, 0.5]` equal weights; `+50.00%` bias on `[100, 200]`). |
| 5 | `PYPSAEUR-04` | `PyPSA/pypsa-eur` (`master`) | MIT | `doc/contributing.md:65-87` + release note | Alumina methane divides `s_fec` by `eff_met` (**`+42.86%`** at `eff=0.70`; distinct from `#2476`). |
| 6 | `ATLITE-03` | `PyPSA/atlite` (`master`) | MIT | `docs/contributing/ai.md` (`#567`) strict ban | Line rating passes horizontal `influx_direct` instead of `DNI` (`+58.6 A` / `+5.74%` at `30°`, `+85.8 A` at `15°`). |
| 7 | `ENTSOE-01` | `fboerman/entsoe-py` (`master`) | MIT | No AI walls; **fold offline test into live suite** | `Actual Consumption` sign flip: **`21.42 TWh` PHS swing**, implied EF `-4.19%` (`293.71` vs `306.57 g/kWh`). |
| 8 | `TSAM-01` | `FZJ-IEK3-VSA/tsam` (`develop`) | MIT | `AGENTS.md` banner + human intent + no agent replies; 7 golden diffs | `scale_ub` clips peaks (`-32.98%` baseload; collapses negative/centered means). |
| 9 | `CLIMADA-01` | `CLIMADA-project/climada_python` (`develop`) | GPL-3.0 | `AI_POLICY.md` (`#1342`) **no LLM co-author tags**; full GIS CI | Unsorted `DiscRates` NPV **`-8.33%`** (`CLIMADA-02..05` bundled review candidate). |
| 10 | `PVLIB-03` | `pvlib/pvlib-python` (`main`) | BSD-3 | **4-line zero-heading issue first**, await PR invite | 3-arg `np.logical_and` leaks `NaN` in `rsh`/`rs` (`ValueError` / `R_s=nan`; follow with `PVLIB-04`). |

*(Strong strict-policy runners-up: `PYPSAEUR-01` [`-24 h` / `-46.47 MEUR` at `24h` leap day], `PYPSAEUR-06` [unconditional `AttributeError` in river-water temp], `ppm_01..05` [`-50%` efficiency/storage `max_hours` under `docs/ai.md`], `TSAM-02` [`+16.09%` partial-period mean], `XCLIM-01/02` [`Assisted-by:` trailer required].)*

---

## 4. Reproduce Check

```bash
python3 projects/grid-computation/oss-audits-3/check_pr_drafts.py
# Optional structured dump:
python3 projects/grid-computation/oss-audits-3/check_pr_drafts.py --json
```

*(Note: scanning all 175 drafts is strictly read-only and never modifies files or contacts GitHub.)*
