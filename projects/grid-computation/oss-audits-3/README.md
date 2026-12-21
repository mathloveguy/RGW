# Open-Source Climate, Grid & Energy-Systems Code Audits — Batch 3 Master Index

> **Epistemic Status & External-Action Boundary**: Every finding indexed here is an **AI-authored local code audit** verified by a separate AI verifier (`oss-verifier`) against pinned shallow upstream clones, standalone reproducers (`EXIT=1` unpatched -> `EXIT=0` patched), minimal git `.patch` files (`git apply --check --whitespace=error`), and upstream-style regression tests. None of these findings represent independent human/maintainer reviews, merged upstream fixes (except the two prior Batch 1/2 PRs tracked in §1), real-world adoption, or measured climate/emissions reductions. **Zero external GitHub issues, pull requests, comments, forks, or reactions** were opened during Batch 3, and **zero** `git commit`/`git push` actions were performed. All local PR/issue drafts remain gitignored under `workspace/agy/oss_3/*/pr_drafts/` pending explicit owner authorization.

> **21 December 2026 release sample.** [14 randomly drawn cases](RELEASE_SAMPLE.md) all reproduce on the current PyPI releases; 13 of their fixes (two hand-ported) make their repros pass on release copies; LINOPY-04's patch needs development-branch code. A [Top 25 release check](TOP25_RELEASE_CHECK.md) reproduced 21 of the 22 triage candidates not checked before; PP-09 is already fixed in pandapower 3.5.6 and affects only `develop`. All 21 audit fixes, applied to copies of the releases, make their repros pass. Novelty, intent and impact were not re-tested; treat the counts below as AI audit results.

---

## Executive Summary (Batches 1–3 Combined)

| Metric | Count | Verification Note |
| --- | ---: | --- |
| **Batch 1** ([`../oss-audits/`](../oss-audits/)) | **16** patches / **16** repros | `100%` verified; see [`FRESHNESS_AND_DEDUP.md`](FRESHNESS_AND_DEDUP.md) |
| **Batch 2** ([`../oss-audits-2/`](../oss-audits-2/)) | **15** patches / **15** repros | `100%` verified; see [`FRESHNESS_AND_DEDUP.md`](FRESHNESS_AND_DEDUP.md) |
| **Batch 3** (this folder, **18** audit subdirs) | **175** raw patches / **175** raw repros | **174 unique** after deduplicating `DEM-01 == DEMAND-01` (`oemof-demand`) |
| **Batches 1–3 Grand Total** | **206** raw / **205 unique verified bugs** | Verified from filesystem `patches/*.patch` & `repros/*.py` on `2026-12-21` |
| **Unique patch-bearing repositories** | **55** | `54` from `FRESHNESS_AND_DEDUP.md` + `PyPSA/pypsa-eur` (Waves 4 & 7); clean/blocked repos noted below |
| **Local gitignored PR/issue drafts (Batch 3)** | **175** | `164` matching subdir names + `11` under `workspace/agy/oss_3/flagship-bt-deep/pr_drafts/` (`flagship-buildings-thermal-deep/`) |

*(Note: `FRESHNESS_AND_DEDUP.md` [`152` raw / `151` unique] and `POLICY_COMPLIANCE.md` [`163` drafts / `162` unique] were executed prior to the final `flagship-core-deep/` [`+9`] and `bonus-fixes/` [`+3`] additions; this master index reconciles all `18` verified Batch 3 subdirectories totaling **`175` raw / `174` unique** Batch 3 bugs and **`205` unique** across Batches 1–3.)*

---

## 1. Live Status of Existing External PRs (Batches 1–2)

Read-only `gh pr view` check executed `2026-12-21`:

| PR | Live State | Details |
| --- | --- | --- |
| [`chengts95/rustpower#18`](https://github.com/chengts95/rustpower/pull/18) | **`MERGED`** | Merged `2026-12-19T17:08:48Z` — *"Fix prepare_qlim rejection when plant condensation empties host active set"*. Complete. |
| [`dclee131/PowerFlowCVXRS#4`](https://github.com/dclee131/PowerFlowCVXRS/pull/4) | **`OPEN`** | *"Use lower Cholesky factor (.L) in zeta and xi ellipsoid support terms"*. Awaiting maintainer response. |

---

## 2. All 18 Verified Batch 3 Audit Subdirectories (`175` Raw / `174` Unique)

| # | Subdirectory | Repos Audited (Pinned SHAs) | Patches / Repros | Drafts | Flagship / Notable Bugs & Clean/Blocked Notes |
| ---: | --- | --- | ---: | ---: | --- |
| 1 | [`grid-systems/`](grid-systems/README.md) | `FINE` (`a383de9c`), `dhnx` (`7cd69cb7`), `urbs` (`37487e67`), `VeraGrid` (`a46603c0`) | 15 | 15 | `FINE-01..06` (cyclic wrap, SOC keys/bounds), `dhnx_01..03`, `urbs_01..05` (`process_costs` `25×`), `veragrid_01` (`100×` UC cost) |
| 2 | [`grid-data-ops/`](grid-data-ops/README.md) | `Egret` (`c2a3c638`), `switch` (`239d62cb`), `otoole` (`4142997d`), `gridstatus` (`dd84c021`) | 14 | 14 | `egret_01..04` (UC), `switch_01..04` (`1,000×` CSV), `otoole_01..03`, `gridstatus_01..03` (DST load swaps) |
| 3 | [`macro-energy/`](macro-energy/README.md) | `powerplantmatching` (`4832b83f`), `Prescient` (`8d8568f7`), `PowerSimData` (`42c8a804`), `PYPOWER` (`c7f1cf50`) | 18 | 18 | `ppm_01..05` (`-50%` eff/duration), `prescient_01..05`, `powersimdata_01..04`, `pypower_01..04` |
| 4 | [`pv-wind-oa/`](pv-wind-oa/README.md) | `OpenOA` (`525c9754`), `PVDegradationTools` (`3e77ab77`), `bifacial_radiance` (`aac0f884`), `solar-data-tools` (`e1cd896e`) | 12 | 12 | `PVDEG-01..04` (Arrhenius °C->K catastrophic), `OPENOA-01..03` (`1 m/s` shear), `BRAD-01..02`, `SDT-01..03` (`ruff==0.9.6`) |
| 5 | [`climate-iam/`](climate-iam/README.md) | `FAIR` (`95c9051e`), `pyam` (`38839ca2`), `tsam` (`21a5180e`), `electricitymaps-contrib` (`572c7b1b`) | 10 | 10 | `FAIR-01..04` (CH₄ `NaN`, EBM `dt!=1`, RCMIP crash), `PYAM-01..02`, `TSAM-01..02` (`-33%` peak, `+16%` mean), `emaps_01..02` *(adjacent hunk overlap)* |
| 6 | [`climate-indices/`](climate-indices/README.md) | `scmdata` (`d1552dfb`), `pvanalytics` (`06fd5969`), `bifacialvf` (`bbbf90f1`), `openscm-runner` (`738b711a`, **clean**) | 9 | 9 | `SCMDATA-01..02`, `PVAN-01..02`, `BVF-01..05` (`BVF-02` golden untouched); **`openscm-runner` clean (0 bugs)** |
| 7 | [`emissions-tools/`](emissions-tools/README.md) | `primap2` (`b02e590b`), `openscm-units` (`c183647b`), `temoa` (`2451dd9a`), `nomenclature` (`eb32ab93`) | 8 | 8 | `OSCM-01` (`20.6%` GWP `NaN`), `PRIMAP-01..02`, `TEMOA-01..02` (`1.5×/2×` ledger, `+13%` MGA), `NOM-01..03` |
| 8 | [`grid-flex-data/`](grid-flex-data/README.md) | `entsoe-py` (`2de114ce`), `power-grid-model` (`889ed216`), `xclim` (`856b2960`), `CityLearn` (`8bd905f3`) | 9 | 9 | `ENTSOE-01..04` (PHS sign flip, `-4.19%` EF), `PGM-01..02`, `XCLIM-01..02`, `CL-01` *(latent)*; `DIW-Berlin/emobpy` `404` |
| 9 | [`natlab-hybrids/`](natlab-hybrids/README.md) | `BLAST-Lite` (`99159172`), `HOPP` (`7d1905ea`), `flasc` (`8c718603`), `solarfactors` (`ecbfc863`) | 8 | 8 | `HOPP-01..02` (`80.1%` infeasible, `~3×` ghost throughput), `BLAST-01..03` (`360 d/yr`), `FLASC-01..02`, `SF-01`; `reV` skipped |
| 10 | [`renewables-bat/`](renewables-bat/README.md) | `windpowerlib` (`191d8ca8`), `foxes` (`9ac3092d`), `oemof-demand` (`fc05e6f2`), `oemof-thermal` (`e0c3c6dc`) | 8 | 8 | `FOXES-01..03` (`-0.98..-1.88%` farm AEP), `WPL-01..02`, `THERM-01..02`, **`DEM-01` *(duplicate of `DEMAND-01`!)***; `PyBaMM` blocked (Rust `cargo>=1.89`) |
| 11 | [`risk-iam-storage/`](risk-iam-storage/README.md) | `cydets` (`60241a29`), `oemof-demand` (`fc05e6f2`), `climada_python` (`cc0b2151`), `ixmp4` (`d9c99d05`) | 10 | 10 | `DEMAND-01..03` (`66.3%` daily heat err), `CYDETS-01` (`-42.6%` 24 h EFC), `CLIMADA-01..05` (`-8.33%` NPV), `IXMP4-01` *(AST only)* |
| 12 | [`flagship-grid-deep/`](flagship-grid-deep/README.md) | `pypsa-eur` (`60e4bbcb`), `PyPSA` (`fe3ff3d7`), `pandapower` (`9860f086`) | 6 | 6 | `PYPSAEUR-01..02` (leap day `-24 h`, CO₂ storage `-14..-93%`), `PYPSA-04` (`SU>RU` floor), `PP-04..06` (`DroopControl`, `PQController`) |
| 13 | [`flagship-pv-thermal-deep/`](flagship-pv-thermal-deep/README.md) | `oemof-solph` (`cb22cd57`), `pandapipes` (`d0804a3f`), `pvlib-python` (`ebdc82bd`), `floris` (`8bcbbb1f`) | 11 | 11 | `OEMOF-03..06` (`+110.9%` obj, `-49%` storage), `PANDAPIPES-03..04`, `PVLIB-03..04`, `FLORIS-05..07` |
| 14 | [`flagship-buildings-thermal-deep/`](flagship-buildings-thermal-deep/README.md) | `OCHRE` (`92a78e41`), `atlite` (`f9b9e181`), `tespy` (`3583c054`), `calliope` (`d871ceee`) | 11 | 11* | `ATLITE-03` (line rating DNI), `CALLIOPE-05` (`-7.35 pp` curt.), `OCHRE-03..09`, `TESPY-02..03` (`+81%` Second Law); *drafts in `flagship-bt-deep/` |
| 15 | [`flagship-opt-pv-deep/`](flagship-opt-pv-deep/README.md) | `linopy` (`1736a358`), `rdtools` (`b5eb6e2d`), `FINE` (`a383de9c`), `DHNx` (`7cd69cb7`) | 9 | 9 | `LINOPY-04..05`, `RDTOOLS-04..06` (`-25%` insol avg, `100×` CODS), `FINE-07..09` (`NPV` annuity), `DHNX-04` |
| 16 | [`pypsaeur-sector-heat/`](pypsaeur-sector-heat/README.md) | `PyPSA/pypsa-eur` (`60e4bbcb`) | 5 | 5 | `PYPSAEUR-03..07` (solar-thermal pop cancel, alumina `+42.9%`, PTES `+20.6%`, river/sea heat crashes) |
| 17 | [`flagship-core-deep/`](flagship-core-deep/README.md) | `oemof-solph` (`cb22cd57`), `pandapower` (`9860f086`), `Egret` (`c2a3c638`), `pvlib-python` (`ebdc82bd`, **clean**) | 9 | 9 | `OEMOF-07` (`integral_limit` TSAM `3×`), `PP-07..08` (SE `zero_injection`, `ward_generation`), `EGRET-05..10` (`tx_calc`/branch); **`pvlib` clean** |
| 18 | [`bonus-fixes/`](bonus-fixes/README.md) | `oemof-solph` (`cb22cd57`), `pandapower` (`9860f086`), `climada_python` (`cc0b2151`/`0b335bf1`); `temoa` *(dropped dup `#400`)* | 3 | 3 | `OEMOF-08` (TSAM `i` vs `k`), **`PP-09` (PR `#3175` regression, `100×`/`10,000×`)**, `CLIMADA-06` (`yimp_eai==0` `NaN`); `temoa #375/#400` dropped |
| — | **Total (18 audit folders)** | **55 unique patch-bearing repos** | **175** *(174 uniq)* | **175** | `DEM-01 == DEMAND-01` duplicate (`1` cross-subdir dedup). |

*(All 18 patch-bearing audit folders live alongside the 3 benchmark script folders `impact_benchmarks/`, `impact_benchmarks_2/`, and `impact_benchmarks_3/`.)*

---

## 3. Cross-Cutting Companion Reports & Tooling

| File / Folder | Status | Purpose & Key Result |
| --- | --- | --- |
| [`FRESHNESS_AND_DEDUP.md`](FRESHNESS_AND_DEDUP.md) + [`check_batch_inventory.py`](check_batch_inventory.py) | **Verified** | Live freshness check on all 12 B1+B2 repos (`31/31` still open/untouched), programmatic cross-batch hunk dedup (caught `DEM-01 == DEMAND-01`). |
| [`POLICY_COMPLIANCE.md`](POLICY_COMPLIANCE.md) + [`check_pr_drafts.py`](check_pr_drafts.py) | **Verified** | Automated audit of local drafts (`0` LLM co-author tags, `0` local paths, `0` missing target branches; flags `126` staging links to strip & `entsoe-py` offline tests). *(Re-run post-`flagship-core-deep`/`bonus-fixes` to include the newest 12 clean drafts.)* |
| [`IMPACT_BENCHMARKS.md`](IMPACT_BENCHMARKS.md) + [`impact_benchmarks/`](impact_benchmarks/) | **Verified** | Part 1 (`10` bugs, `11` scripts): `OSCM-01` (`20.6%` GWP `NaN`), `PYPSAEUR-02` (`-14..-93%`), `DEMAND-02` (`66.3%` daily), `FOXES-02` (`-0.98..-1.88%` farm AEP), `FINE-03` (`+55.6%` at `24 h`), `PP-04` (reporting-only `-99%`), `CYDETS-01` (`-42.6%` `24 h`), `PYPSAEUR-01` (`-46.5 MEUR` at `24 h`), `BLAST-03`, `PYPSA-04`. |
| [`IMPACT_BENCHMARKS_2.md`](IMPACT_BENCHMARKS_2.md) + [`impact_benchmarks_2/`](impact_benchmarks_2/) | **Verified** | Part 2 (`11` bugs, `9` scripts): `PVDEG-01` (`inf`/`10^34–10^51×`), `HOPP-01` (`80.1%` infeasible, `~3×` throughput), `OEMOF-03` (`+110.9%` obj, `-49%` storage, `2,431 tCO₂`), `TEMOA-02` (`+9.4..+13.0%`), `ENTSOE-01` (`-4.19%` EF), `TEMOA-01` (`1.5×`/`2.0×`), `FAIR-03` (`+0.312 °C` mismatch), `OPENOA-03` (`+2.86 pp` `1 m/s`), `SWITCH-04` (`1,000×` CSV), `URBS-04` (`25×` `process_costs`), `FAIR-02` (measure-zero `1/10,001`). |
| [`IMPACT_BENCHMARKS_3.md`](IMPACT_BENCHMARKS_3.md) + [`impact_benchmarks_3/`](impact_benchmarks_3/) | **Verified** (`#210`) | Part 3 (`11` bugs, `7` repos, `9` scripts, `17` JSONs = `68K`): `ATLITE-03` (`+42.7 A` / `+5.11%` `NS_80C`), `PYPSAEUR-05` (`+35.1%` DK PTES), `PYPSAEUR-03` (`-14.2..+31.8%`), `PYPSAEUR-04` (`+42.9%` alumina), `OCHRE-09` (`+65.0%` reporting), `OCHRE-03` (`2,083–3,333×` EBM), `RDTOOLS-04` (`-2.92%/yr` dropout bias), `RDTOOLS-05` (`100×` soiling), `TESPY-03` (`-37.49 pp` `η_ex`), `CALLIOPE-05` (`-4.60 pp` curt. on live `main @ 79d9578b`), `FINE-09` (`+82.5%` `invest_ETL`, `1.37→18.26 MW`). |
| [`HEAT_AND_CARBON_MODEL_RISKS.md`](HEAT_AND_CARBON_MODEL_RISKS.md) | **Verified** (`#201`) | Cross-direction synthesis mapping Batch 1–3 modeling bugs (`206` raw / `205` unique) across 6 pipeline stages onto P5 `industrial-heat/marginal/` heat-electrification and carbon-accounting pitfalls. |

---

## 4. Upstream Submission Priority Lists (Matching `POLICY_COMPLIANCE.md`)

*(Excludes `T3` inactive/latent drafts, `DEM-01` duplicate, and unrun DB-stack `IXMP4-01`; newest verified high-impact additions from `flagship-core-deep/` & `bonus-fixes/` — notably **`PP-09`** [PR `#3175` regression, `100×`/`10,000×`], **`OEMOF-07`** [`3×` TSAM integral limit], **`OEMOF-08`** [TSAM `i` vs `k`], and **`PP-08`** [`ward_generation`] — are also strong permissive-policy candidates!)*

### Top-10 Cleanest Permissive-Policy High-Impact Bugs
1. **`OSCM-01`** (`openscm/openscm-units`, `main`, BSD-3): **`236 / 1,144` (`20.63%`)** IPCC GWP cells silently convert to `NaN CO₂e`
2. **`DEMAND-02`** (`oemof/oemof-demand`, `dev`, MIT): `15-min` German `EFH`/`GHD` max daily err **`66.29%` / `55.45%`**, peak `+4.15%` / `+3.74%`
3. **`OEMOF-03`** (`oemof/oemof-solph`, `dev`, MIT): TSAM investment storage **`+110.88%` obj**, `-49.03%` storage, `2,431 tCO₂` proxy gas vs `0.0`
4. **`FOXES-02`** (`FraunhoferIWES/foxes`, `main`, MIT): `400 MW` farm **`-16.93 GWh/yr` (`-0.98%`)** at `TI=0.06`, **`-32.26 GWh/yr` (`-1.88%`)** at `TI=0.04`
5. **`PVDEG-01`** (`NatLabRockies/PVDegradationTools`, `main`, BSD-3): Arrhenius °C->K — Munich `inf`, Singapore `3.79e51×`, positive-only `5.11e34×`
6. **`FINE-03`** (`FZJ-IEK3-VSA/FINE`, `develop`, MIT): cyclic `upTimeMin` wrap **`+55.56%`** cost (`N=24 h`), `+8.36%` (`168 h`), `+1.97%` (`720 h`)
7. **`PP-05`** (`e2nIEE/pandapower`, `develop`, BSD-3): `DroopControl` double-negative positive feedback + no-deadband `TypeError`
8. **`PANDAPIPES-03`** (`e2nIEE/pandapipes`, `develop`, BSD-3): `Pipe.get_internal_results` branch-vs-node indexing (`8.20%` err; `IndexError`)
9. **`TESPY-03`** (`oemof/tespy`, `dev`, MIT): `CombustionEngine.entropy_balance()` Second Law error **`+1,307.80 W/K (+81.1%)`**
10. **`HOPP-01`** (`NatLabRockies/HOPP`, `main`, BSD-3): variable-`dt` heuristic battery **`7,015/8,760` (`80.08%`)** infeasible, `13,996.94 MWh` drift, `~3×` throughput

### Top-10 Strict-Human-Rewrite Flagship Bugs
*(Require human-authored descriptions and full manual ownership — never submit unedited AI prose.)*
1. **`PYPSA-04`** (`PyPSA/PyPSA`, `master`, MIT — open `#2287` AI rules / `#2186` vouching)
2. **`LINOPY-04`** (`PyPSA/linopy`, `master`, MIT — `AGENTS.md` `> [!NOTE]` AI banner + `<details>` + human replies)
3. **`PYPSAEUR-02`** (`PyPSA/pypsa-eur`, `master`, MIT — `doc/contributing.md:65-87` + release notes + `#2117` context)
4. **`PYPSAEUR-03`** (`PyPSA/pypsa-eur`, `master`, MIT — `doc/contributing.md:65-87` + release notes)
5. **`PYPSAEUR-04`** (`PyPSA/pypsa-eur`, `master`, MIT — `doc/contributing.md:65-87` + release notes)
6. **`ATLITE-03`** (`PyPSA/atlite`, `master`, MIT — `docs/contributing/ai.md` `#567` strict ban on automated PRs)
7. **`ENTSOE-01`** (`fboerman/entsoe-py`, `master`, MIT — fold offline tests into live `tests/test_pandas.py`)
8. **`TSAM-01`** (`FZJ-IEK3-VSA/tsam`, `develop`, MIT — `AGENTS.md` banner + human intent + 7 golden diffs)
9. **`CLIMADA-01`** (`CLIMADA-project/climada_python`, `develop`, GPL-3.0 — `AI_POLICY.md` `#1342`, **zero LLM co-author tags**, full GIS CI)
10. **`PVLIB-03`** (`pvlib/pvlib-python`, `main`, BSD-3 — **4-line zero-heading issue first**, await maintainer PR invite)

---

## 5. Upstream AI-Policy, DCO & Target-Branch Gates (Quick Reference)

- **Strict AI / Human-First Repos (`10` repos)**: `PyPSA/PyPSA` (`#2287`), `PyPSA/pypsa-eur` (`doc/contributing.md:65-87`), `PyPSA/atlite` (`docs/contributing/ai.md`), `PyPSA/powerplantmatching` (`docs/ai.md`), `PyPSA/linopy` (`AGENTS.md`), `FZJ-IEK3-VSA/tsam` (`AGENTS.md`), `Ouranosinc/xclim` (`AI_POLICY.md` / `Assisted-by:`), `CLIMADA-project/climada_python` (`AI_POLICY.md` — **no LLM co-author tags**), `fboerman/entsoe-py` (`CONTRIBUTING.md` — **no offline-test PRs**), `pvlib/pvlib-python` (`AGENTS.md` — **issue-first, ≤5 lines, no headings**). Also check `IAMconsortium/nomenclature#628` and `NatLabRockies/flasc#273` before any submission.
- **DCO Sign-Off (`git commit -s`)**: `PowerGridModel/power-grid-model`, `citylearn-project/CityLearn`.
- **Non-Default Target Branches**:
  - `devel`: `SanPen/VeraGrid` *(also issue-first)*
  - `unstable`: `TemoaProject/temoa` *(also issue-first)*
  - `develop`: `OpenOA`, `CLIMADA-project/climada_python`, `pandapower`, `pandapipes`, `tsam`, `FINE`, `PowerSimData`
  - `dev`: `OCHRE`, `oemof-solph`, `tespy`, `dhnx`, `oemof-demand`, `windpowerlib`, `oemof-thermal`
- **Other Pre-PR Gates**: `solar-data-tools` (`ruff==0.9.6`), `ixmp4` (full DB/API pytest not yet run), `bifacialvf` (`BVF-02` golden update), `FINE` (`FINE-07`/`FINE-09` golden updates), `electricitymaps-contrib` (`AGPL-3.0`, rebase overlapping hunk).
