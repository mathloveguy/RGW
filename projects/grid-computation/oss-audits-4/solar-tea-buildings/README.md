# Open-Source Solar & Building-Envelope Audits — Batch 4 (`solar-tea-buildings`)

Targeted local code audits, standalone reproducers, and minimal git fix patches across two active, permissive Python solar-PV and building-energy libraries.

> **Epistemic status & external-action boundary**: These are **AI-authored local code audits** verified against pinned live upstream commits and standalone reproducers in an isolated Python 3.12 virtualenv under `/tmp/rgw_oss_4/solar-tea-buildings/`. They are **not** independent maintainer reproductions, merged upstream fixes, deployments, or realized emissions reductions. **Zero** external GitHub issues, comments, forks, reactions, or pull requests were opened. All 4 `.patch` files and 4 local drafts (in gitignored `workspace/agy/oss-audits-4-drafts/solar-tea-buildings/`) are strictly local proposals pending explicit owner authorization.

---

## 1. Audited & Skipped Repositories

All four candidate repos were checked via GitHub API and `git ls-remote` on `2026-12-21` (matching live default-branch `HEAD`). Both audited clones are clean (`DIRTY=0`):

| Repository | License | Branch | Pinned Commit SHA | Status | Confirmed Bugs |
| --- | --- | --- | --- | --- | --- |
| [`renewables-ninja/gsee`](https://github.com/renewables-ninja/gsee) | BSD-3-Clause | `main` | `b2988a12fa5c85195e4fe723dc3eaadf77eee75e` | **Audited** (pushed `2026-09-01`) | **2** (`GSEE-01..02`) |
| [`RWTH-EBC/TEASER`](https://github.com/RWTH-EBC/TEASER) | MIT | `main` | `92ec587c7cb25837879db52e2cd0cd46763ceaf4` | **Audited** (pushed `2026-12-11`) | **2** (`TEASER-01..02`) |
| `NatLabRockies/ProFAST` | Noncommercial internal-research EULA (`NOASSERTION`) | `main` | `124c4d3cc515b590549ec4d75de89343fc9e1c36` | **Skipped (license)** — `LICENSE` grants noncommercial, internal research use only (not a permissive OSS license) | — |
| `SunPower/pvfactors` | BSD-3-Clause | `master` | `21d48655ce6acd3ab1955f98212cbdd3e3cc8351` | **Skipped (stale/dep)** — last pushed `2022-03-03`; pins `shapely<2`, fails import (`cannot import name 'lgeos'`) on Shapely `2.2` / Python `3.12` | — |

---

## 2. Verified, Unreported Bugs Summary (4 Bugs)

| ID | Repo & SHA | Location | Severity | Root Cause | Quantified Distortion (Unpatched -> Patched) | Patch / Repro |
| --- | --- | --- | --- | --- | --- | --- |
| **GSEE-01** | `gsee` `b2988a12` | `src/gsee/core/solarposition.py:384-396` | Medium–High | `sun_angles()` broadcasts and indexes `altitude` by `idx_site` for partial sunrise/sunset timesteps, but passes `pressure`, `temperature`, and `atmos_refract` raw. | Per-site `(2,)` atmospheric arrays crash with **`ValueError: operands could not be broadcast together with shapes (4,) (2,)`** -> matches single-site calls exactly. | [`GSEE-01.patch`](patches/GSEE-01.patch) / [`GSEE-01_repro.py`](repros/GSEE-01_repro.py) |
| **GSEE-02** | `gsee` `b2988a12` | `src/gsee/pv.py:160-161` | Medium | `SingleDiodePanel.panel_relative_efficiency()` calls `efficiency.clip(upper=1.0)` for `temperature_correction_method="clip_high_efficiency"`, failing on Python `float` scalars (docstring allows `float` or `pd.Series`). | `(1000.0 W/m², -30.0 °C)` (raw `1.1291`): crashes with **`AttributeError: 'float' object has no attribute 'clip'`** -> **`1.0000`** (`0.0 W/m² -> 0.0000`). | [`GSEE-02.patch`](patches/GSEE-02.patch) / [`GSEE-02_repro.py`](repros/GSEE-02_repro.py) |
| **TEASER-01** | `TEASER` `92ec587c` | `teaser/logic/buildingobjects/building.py:427-436` | High | `Building.calc_building_parameter()` resets `area_rt` and `area_gf` to `0`, but omits `self.sum_heat_load = 0` (`PR#522` only reset it in `retrofit_building()` line 495). | Because `add_residential()` runs `calc_building_parameter()` on construction, true zone sum **`9,761.93 W`** becomes **`19,523.86 W` (`2.00×`)** on 1st user call and **`29,285.79 W` (`3.00×`)** on 2nd -> **`9,761.93 W` (`1.00×`)**. | [`TEASER-01.patch`](patches/TEASER-01.patch) / [`TEASER-01_repro.py`](repros/TEASER-01_repro.py) |
| **TEASER-02** | `TEASER` `92ec587c` | `teaser/logic/buildingobjects/buildingphysics/window.py:187-194` | Low–Medium | `Window.calc_equivalent_res()` comments out `* 1000` (`# *1000`, `kJ -> J`) and omits `* self.area`, inconsistent with `Wall.calc_equivalent_res()` (`wall.py:183, 248`). | 4 m² pane (`0.01 m, 2500 kg/m³, 0.84 kJ/(kg·K)`): **`21.0000 J/K`** (**`4,000.0×` low**) -> **`84,000.0 J/K`**. *(Bundled `MaterialTemplates.json` sets glass `density=0, heat_capac=0` and `win.c1` is not read by `one..five_element.py`.)* | [`TEASER-02.patch`](patches/TEASER-02.patch) / [`TEASER-02_repro.py`](repros/TEASER-02_repro.py) |

---

## 3. Verification Matrix

All 4 patches pass solo `git apply --check --whitespace=error`, pair-wise sequential forward apply, and reverse (`-R`) apply cleanly (`DIRTY=0` on both clones).

| Repo (Venv) | Repro Exit (Unpatched -> Patched) | New Test (Unpatched -> Patched) | Upstream Pytest Result (Patched Pair) |
| --- | --- | --- | --- |
| `gsee` (`venv`, Python `3.12.16`, `pvlib`, `xarray`) | `GSEE-01`: `1 -> 0`<br>`GSEE-02`: `1 -> 0` | `GSEE-01`: FAIL (`ValueError`) -> PASS<br>`GSEE-02`: FAIL (`AttributeError`) -> PASS | `pytest -o addopts="" -q -m "not reference" tests/test_core_solarposition.py tests/test_pv.py tests/test_api_multisite.py tests/test_core_diffuse.py` -> **`70 passed, 1 skipped`** *(baseline `test_climate.py` has 3 pre-existing `ImportError`s needing optional `gsee-climate-data`)* |
| `TEASER` (`venv`, Python `3.12.16`) | `TEASER-01`: `1 -> 0`<br>`TEASER-02`: `1 -> 0` | `TEASER-01`: FAIL (`19523.86 != 9761.93`) -> PASS<br>`TEASER-02`: FAIL (`21.0 != 84000.0`) -> PASS | `tests/test_data.py` + `tests/test_window_eq_res.py` + `tests/test_tabula_sfh.py` + `tests/test_partial_retrofit.py`: `138 passed` prior to adding `import pytest` to `TEASER-01`, then both new tests verified `PASS` stacked cleanly |

---

## 4. Deduplication Query Log & Excluded Leads (`2026-12-21`, Read-Only `gh`)

- **`renewables-ninja/gsee`**: `"atmos_refract"` (`0` issues, `0` PRs), `"pressure"` (`0`/`0`), `"clip_high_efficiency"` (`0`/`0`), `"SingleDiodePanel"` (`0`/`0`), `"relative_eff"` (`0`/`0`), `"sun_angles"` (`0` issues, `PR#10 [OPEN]` legacy trig PR). All clear.
- **`RWTH-EBC/TEASER`**: `"calc_building_parameter sum_heat_load"` (`0`/`0`), `"sum_heat_load"` (`0` issues, merged `PR#522` `2018-07-02` only patched `retrofit_building()` line 495), `"window.py"` (`0`/`0`), `"window c1"` (`#826 [OPEN] Negative Resistance` — unrelated rooftop `r_rest_ow`).
- **Excluded duplicates / locked-in behaviors in `TEASER`**:
  - `t_bt_layer` omitted in `two/three/four/five_element.py` `_calc_inner_elements()` -> **excluded (duplicate of open `#845` / `PR#846`)**.
  - `c1_korr` vs `c1` for single inner wall (`two_element.py:969`) -> **excluded (duplicate of open `#734`)**.
  - `r_rest_ow` outer resistance term under `merge_windows=True` (`two_element.py:914`, `0.000010 K/W = 0.35%` on `iwu` SFH) -> **observed only**, because `tests/test_data.py:48-96, 131` lock in the existing `r_rest_ow` convention.

---

## 5. Upstream Policies & Quick Repro Commands

- Neither `renewables-ninja/gsee` (BSD-3-Clause) nor `RWTH-EBC/TEASER` (MIT) ships an AI-ban or `CONTRIBUTING` restriction file.

```bash
PYTHONPATH=/tmp/rgw_oss_4/solar-tea-buildings/gsee/src \
  /tmp/rgw_oss_4/solar-tea-buildings/venv/bin/python -B \
  projects/grid-computation/oss-audits-4/solar-tea-buildings/repros/GSEE-01_repro.py

PYTHONPATH=/tmp/rgw_oss_4/solar-tea-buildings/TEASER \
  /tmp/rgw_oss_4/solar-tea-buildings/venv/bin/python -B \
  projects/grid-computation/oss-audits-4/solar-tea-buildings/repros/TEASER-01_repro.py
```
