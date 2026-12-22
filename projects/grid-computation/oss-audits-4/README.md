# Open-Source Climate, Energy, Process & Emissions Audits — Batch 4 (`oss-audits-4`)

Master index for Batch 4 of local, AI-authored correctness audits across **18 previously unaudited open-source repositories** (`6` subdirectories, **`48` verified unreported bugs**, `48` standalone `EXIT=1 -> 0` reproducers, `48` minimal `.patch` files, and `48` gitignored local PR/issue drafts under `workspace/agy/oss-audits-4-drafts/`).

> **Epistemic status & external-action boundary**: Every entry below is an **AI-authored local code audit** verified by a separate AI verifier (`oss-verifier`) against pinned live upstream commits (`git ls-remote` verified `2026-12-21`). These results are **not** independent human/maintainer reviews, merged upstream fixes, operational deployments, or realized emissions reductions. **Zero** external GitHub issues, PRs, comments, forks, or reactions were opened. All patches and local PR/issue drafts remain pending explicit owner review and authorization.

> **21 December 2026 release check.** [11 of the 12 triage candidates](RELEASE_CHECK.md) reproduce on the current PyPI releases; OGE-01 has no release. FLUIDS-02's code matches its own docstring, doctests and tests, so its patch is a breaking convention change. TEASER-01 affects the reported building total but not the exported Modelica models. On copies of the releases, all 11 audit fixes make their repros pass. A [random sample of 8 of the other 36 cases](RELEASE_SAMPLE.md) also reproduces on the releases, and its 8 fixes pass on release copies; EEW-02 needed adapting because the audit's module is not in any release. Treat the counts below as AI audit results.

---

## 1. Cumulative Totals (Batches 1–4)

| Batch | Directory | Verified Bugs (Raw / Unique) | Patch-Bearing Repos | Status |
| --- | --- | ---: | ---: | --- |
| Batch 1 | [`../oss-audits/README.md`](../oss-audits/README.md) | `16 / 16` | `7` | Verified (`2026-12-17`; freshness `2026-12-20`) |
| Batch 2 | [`../oss-audits-2/README.md`](../oss-audits-2/README.md) | `15 / 15` | `5` | Re-verified (`2026-12-20`) |
| Batch 3 | [`../oss-audits-3/README.md`](../oss-audits-3/README.md) | `175 / 174` | `43` *(55 unique across B1–B3)* | Verified (`2026-12-21`) |
| **Batch 4** | *(this directory, 6 subdirs)* | **`48 / 48`** | **`18`** | **Verified (`2026-12-21`)** |
| **Total (B1–B4)** | | **`254 / 253`** | **`73`** | Zero duplicates in B4 (`DEM-01 == DEMAND-01` in B3 only) |

---

## 2. Batch 4 Subdirectories (`6` Subdirs, `48` Verified Bugs)

| Subdirectory | Repos Audited | Verified Bugs | Bug IDs |
| --- | ---: | ---: | --- |
| [`heat-buildings-process/`](heat-buildings-process/README.md) | 4 | **12** | `BIOSTEAM-01..04`, `ELZ-01..04`, `HT-01..02`, `HPLIB-01..02` |
| [`emissions-lca/`](emissions-lca/README.md) | 4 | **8** | `OGE-01..02`, `SIL-01..02`, `PYMRIO-01..02`, `BW2C-01..02` |
| [`grid-uc-expansion/`](grid-uc-expansion/README.md) | 4 | **15** | `DISPASET-01..04`, `GRIDPATH-01..03`, `ANDES-01..04`, `PUDL-01..04` |
| [`solar-tea-buildings/`](solar-tea-buildings/README.md) | 2 | **4** | `GSEE-01..02`, `TEASER-01..02` |
| [`mv-grid-emissions/`](mv-grid-emissions/README.md) | 2 | **5** | `GRIDEM-01..03`, `EEW-01..02` |
| [`process-thermo/`](process-thermo/README.md) | 2 | **4** | `THERMO-01..02`, `FLUIDS-01..02` |
| **Total** | **18** | **48** | *(All verified clean; `/tmp/rgw_oss_4/` cleaned up after verification)* |

---

## 3. Audited Repositories, Live Pinned SHAs, Licenses & Policy Gates (`18` Repos)

| Repository | Subdir | Branch @ Pinned SHA | License | Bugs | Policy / Submission Notes |
| --- | --- | --- | --- | ---: | --- |
| [`BioSTEAMDevelopmentGroup/biosteam`](https://github.com/BioSTEAMDevelopmentGroup/biosteam) | `heat-buildings-process` | `master @ 435f506e5265aefcd1dbdf7620ea38f1168f21c7` | UIUC/NCSA (`LICENSE.txt`; `setup.py`: MIT) | 4 | Ships `AGENTS.md`; no AI ban; `if __name__ == '__main__':` in tests |
| [`NatLabRockies/electrolyzer`](https://github.com/NatLabRockies/electrolyzer) | `heat-buildings-process` | `main @ e91e9198215ac3ee75cd9997159491d55073a17d` | Apache-2.0 | 4 | Redirected from `NREL/electrolyzer`; no AI ban |
| [`CalebBell/ht`](https://github.com/CalebBell/ht) | `heat-buildings-process` | `master @ 85e0ee686ec91b35919925fd31d73d140a9de135` | MIT | 2 | No `CONTRIBUTING*` or AI ban |
| [`FZJ-IEK3-VSA/hplib`](https://github.com/FZJ-IEK3-VSA/hplib) | `heat-buildings-process` | `main @ 125c2ef6c3fc38043368daac1352557fd2a90106` | MIT | 2 | No `CONTRIBUTING*` or AI ban |
| [`singularity-energy/open-grid-emissions`](https://github.com/singularity-energy/open-grid-emissions) | `emissions-lca` | `main @ ed4d7a0820752c70d5c62fb7af74696e6157c4fa` | MIT | 2 | `AGENTS.md`/`CLAUDE.md`/`CONTRIBUTING.md` (`ruff`, `dropna=False`, `min_count=1`); no AI ban |
| [`GranthamImperial/silicone`](https://github.com/GranthamImperial/silicone) | `emissions-lca` | `master @ bdf982f527373558dc8f91a38dd1b7cee023b957` | BSD-3-Clause | 2 | Resolved from `IAMconsortium/silicone`; `CHANGELOG.rst`; no AI ban |
| [`IndEcol/pymrio`](https://github.com/IndEcol/pymrio) | `emissions-lca` | `master @ ed59ca6ca3960f358af07a5c53c719461e976a61` | **LGPL-3.0** | 2 | **Issue-first workflow** (`CONTRIBUTING.rst`); `AGENTS.md`/`CLAUDE.md`; no AI ban; `PYMRIO-01` frames Option A vs B |
| [`brightway-lca/brightway2-calc`](https://github.com/brightway-lca/brightway2-calc) | `emissions-lca` | `main @ 98c9293dd46c357fc21713078a2efa323fe03f94` | BSD-3-Clause | 2 | Resolved from `brightway25-calc`; no AI ban |
| [`energy-modelling-toolkit/Dispa-SET`](https://github.com/energy-modelling-toolkit/Dispa-SET) | `grid-uc-expansion` | `master @ b30cc1a4a16b51ef2a1b33b1647647766180864f` | **EUPL-1.2** | 4 | `CONTRIBUTING.md` welcoming; no AI ban |
| [`sylvan-energy/gridpath`](https://github.com/sylvan-energy/gridpath) | `grid-uc-expansion` | `develop @ 6107e220975f0c63240da7ff55969f77850e7032` | Apache-2.0 | 3 | Redirected from `blue-marble/gridpath`; target **`develop`**; no AI ban |
| [`CURENT/andes`](https://github.com/CURENT/andes) | `grid-uc-expansion` | `master @ 9341e6270cec68ebf118e67e612d28c85bc000b8` | **GPL-3.0-or-later** | 4 | `CONTRIBUTING.rst` welcoming (`flake8` + tests); no AI ban |
| [`catalyst-cooperative/pudl`](https://github.com/catalyst-cooperative/pudl) | `grid-uc-expansion` | `main @ 42715c27a4c5de3fe215e48a7ed96d6e5a08f696` | MIT | 4 | **`CONTRIBUTING.rst:26-58` LLM policy** (target `main`, concise human-reviewed diffs with LLM disclosure) |
| [`renewables-ninja/gsee`](https://github.com/renewables-ninja/gsee) | `solar-tea-buildings` | `main @ b2988a12fa5c85195e4fe723dc3eaadf77eee75e` | BSD-3-Clause | 2 | No `CONTRIBUTING*` or AI ban |
| [`RWTH-EBC/TEASER`](https://github.com/RWTH-EBC/TEASER) | `solar-tea-buildings` | `main @ 92ec587c7cb25837879db52e2cd0cd46763ceaf4` | MIT (`License.md`/`setup.py`) | 2 | No `CONTRIBUTING*` or AI ban |
| [`jdechalendar/gridemissions`](https://github.com/jdechalendar/gridemissions) | `mv-grid-emissions` | `main @ 696838bc82c74aa40ab54206b36aec2026908a2d` | MIT | 3 | **Inactive >2.4 yr** (last push `2024-07-25`); no `CONTRIBUTING*` or AI ban |
| [`opendsm/eeweather`](https://github.com/opendsm/eeweather) | `mv-grid-emissions` | `master @ 5dd19599788fafd59d3e3c71086041465c943900` | Apache-2.0 | 2 | Redirected from `openeemeter/eeweather`; **watch open `PR#116`** (AI tool policy + DCO `Signed-off-by`) before any submission |
| [`CalebBell/thermo`](https://github.com/CalebBell/thermo) | `process-thermo` | `master @ 2bb466e98439c2395a004e7095d07f9b97a5a0f0` | MIT | 2 | No `CONTRIBUTING*` or AI ban |
| [`CalebBell/fluids`](https://github.com/CalebBell/fluids) | `process-thermo` | `master @ 7737f7051109d4de62cfccfc38af37a9214c3103` | MIT | 2 | `docs/developers.rst` welcoming; no AI ban; `FLUIDS-01` disjoint from open `PR#116` |

---

## 4. Skipped & Excluded Candidates

| Candidate | Reason | Subdir |
| --- | --- | --- |
| `epri-dev/StorageVET` | HTTP 404 on GitHub API | `heat-buildings-process` |
| `NatLabRockies/ProFAST` (`124c4d3c`) | Restrictive **noncommercial, internal-research-only EULA** (`LICENSE`), not permissive OSS | `solar-tea-buildings` |
| `SunPower/pvfactors` (`21d48655`) | Stale (`2022-03-03`); pins `shapely<2`, fails import (`cannot import name 'lgeos'`) on Shapely `2.2` / Python `3.12` | `solar-tea-buildings` |
| `openeemeter/eemeter` (`-> opendsm/opendsm`) | Redirects to already-audited `opendsm/opendsm` (Batch 1 clean audit); excluded to avoid re-auditing | `mv-grid-emissions` |

---

## 5. Verification & Cross-Links

- **All `48/48` bugs verified clean by `oss-verifier`** (`2026-12-21`): live SHAs, licenses, AI policies, broadened read-only GitHub duplicate searches (`0` duplicates), `EXIT=1 -> 0` standalone repros, unpatched-fail -> patched-pass regression tests, solo + stacked forward/reverse `git apply --check --whitespace=error`, and gitignored local PR/issue drafts (`0` `/Users/`, `/tmp/`, or `Co-Authored-By` leaks).
- **Local PR/issue drafts**: Stored strictly in gitignored `workspace/agy/oss-audits-4-drafts/<subdir>/` (never committed or uploaded).
- **Curated submission queue**: See [`../oss-audits-3/OWNER_TRIAGE_PACK.md`](../oss-audits-3/OWNER_TRIAGE_PACK.md) for the Top 25 Batch 1–3 permissive bugs plus the Batch 4 Top 12 append section.
