# `PyPSA/pypsa-eur` Sector, Heating, and Industry Audit (Wave 7)

> **Status:** AI-authored local audit — **not submitted externally**. Zero GitHub issues, PRs, comments, forks, or reactions were created. Any external submission requires human review, human-authored descriptions per upstream policy below, and explicit owner authorization.

## Target Repository

- **Repository:** `PyPSA/pypsa-eur`
- **Branch / pinned commit:** `master @ 60e4bbcbe3c569391448b78fe240b9b297646497` (verified matching live `git ls-remote` `HEAD` and `refs/heads/master`)
- **License:** MIT (`# SPDX-License-Identifier: MIT` on all 5 audited scripts; `REUSE.toml` covers data/documentation files)
- **Non-overlap:** Excludes `scripts/time_aggregation.py` (`PYPSAEUR-01`) and `scripts/build_co2_sequestration_potentials.py` (`PYPSAEUR-02`) from `projects/grid-computation/oss-audits-3/flagship-grid-deep/`. IDs start at `PYPSAEUR-03`.
- **Environment:** CPython 3.12.16, `xarray 2026.12.0`, `bottleneck 1.6.1`, `numpy`, `pandas`, `scipy`, `geopandas`, `shapely`, `pytest` (optional heavy packages `atlite`, `country_converter`, `rioxarray`, `dask`, `pypsa` not installed in the lean temp venv).

## Summary of Unreported Bugs (`PYPSAEUR-03`–`PYPSAEUR-07`)

| ID | Severity | File:Line | Root Cause | Measured Distortion / Failure | Patch Lines |
| --- | --- | --- | --- | --- | ---: |
| `PYPSAEUR-03` | High (silent) | `scripts/build_solar_thermal_profiles.py:58` | `indicator.T.dot(np.diag(indicator.dot(stacked_pop)))` multiplies each region column by its total population scalar, which cancels identically in `M / nonzero_sum` (line 62). | Equal cell weights `[0.5, 0.5]` instead of `[0.999999, 0.000001]` for pop `[1e6, 1]`; `+50.00%` weighted yield bias on `[100, 200]`. | 82 |
| `PYPSAEUR-04` | High (silent) | `scripts/build_industry_sector_ratios.py:1109` | `non_ferrous_metals()` (`Alumina production`) divides final energy `s_fec["Alumina production: High-enthalpy heat"]` by `eff_met = ued / fec` instead of useful energy `s_ued[...]`. | `142.857` vs `100.000 MWh/t` (`+42.86%`, factor `1 / eff_met`) at `eff_met = 0.70`. Sole remaining `s_fec[...] / eff_*` hit in file. | 119 |
| `PYPSAEUR-05` | Medium-High (silent; `#2181` noted) | `scripts/build_ptes_operations/ptes_temperature_approximator.py:104-108` | `e_max_pu` subtracts unclipped `return_temperature` and applies only `.clip(min=0)`, omitting `min_ptes_bottom_temperature` floor and upper bound `1.0`. | `1.1818` vs `1.0000` (`+18.18%`) at `90/25 °C`; `0.8182` vs `0.6364` (`+28.57%`) at `70/25 °C`. On default config (`energy_totals_year: 2023 -> 2050`, 27 yr at `1%/yr`), DK scales to `57.18/30.42 °C` (`0.4864` vs `0.4032`, `+20.64%`); 30 yr demo in repro gives `+26.76%`. Feeds `Store.e_max_pu` at `prepare_sector_network.py:3387-3401` when `dynamic_capacity: true`. | 56 |
| `PYPSAEUR-06` | High (crash) | `scripts/build_surface_water_heat_potentials/approximators/river_water_heat_approximator.py:112` | Reads nonexistent `ambient_temperature.time.dt.hour.frequency`. | Unconditional `AttributeError: 'DataArray' object has no attribute 'frequency'` on every call. | 57 |
| `PYPSAEUR-07` | Medium-High (crash) | `scripts/build_surface_water_heat_potentials/build_sea_water_heat_potential.py:214` | Calls `onshore_regions.set_crs("EPSG:4326", inplace=True)` instead of reprojecting existing CRS (cf. `build_river_water_heat_potential.py:345`). | `ValueError` whenever `onshore_regions` already carries a projected CRS (e.g., `EPSG:3035`). | 111 |

Total patch size: **425 lines** across 5 disjoint `.patch` files (`patches/PYPSAEUR-0{3..7}.patch`).

### Minimal Fixes

- **`PYPSAEUR-03`:** Extract `build_population_weighted_matrix(indicator, pop_layout)` using `scipy.sparse.diags(stacked_pop).dot(indicator.T)` (avoids dense `N_cells x N_cells` allocation while handling both sparse and dense `indicator`).
- **`PYPSAEUR-04`:** Change `s_fec["Alumina production: High-enthalpy heat"]` to `s_ued["Alumina production: High-enthalpy heat"]` (matches line 1120 and the module docstring).
- **`PYPSAEUR-05`:** Floor `return_temperature` at `self.bottom_temperature` with `xr.where(...)` and apply `.clip(min=0, max=1)`.
- **`PYPSAEUR-06`:** Reject `< 2` timesteps with `ValueError`, infer `step_hours` from median `ambient_temperature.time.diff("time") / np.timedelta64(1, "h")`, and set `time_steps_per_day = max(1, int(round(24 / step_hours)))`.
- **`PYPSAEUR-07`:** Call `set_crs("EPSG:4326")` only when `onshore_regions.crs is None`, otherwise `onshore_regions.to_crs("EPSG:4326")`.

## Verification Matrix

| ID | `git apply --check --whitespace=error` | Repro Unpatched | Repro Patched | New Pytest Test Unpatched | New Pytest Test Patched |
| --- | --- | --- | --- | --- | --- |
| `PYPSAEUR-03` | PASS | EXIT=1 (`[0.5, 0.5]`) | EXIT=0 (`[0.999999, 1e-6]`) | FAIL (rc=2, missing extracted helper) | PASS (stubbed `scripts._helpers`) |
| `PYPSAEUR-04` | PASS | EXIT=1 (`142.857 MWh/t`) | EXIT=0 (`100.000 MWh/t`) | FAIL (rc=1, `142.857 != 100.0`) | PASS (stubbed `scripts._helpers`, `country_converter`) |
| `PYPSAEUR-05` | PASS | EXIT=1 (`1.1818`, `0.8182`, `0.4720`) | EXIT=0 (`1.0`, `0.6364`, `0.3723`) | FAIL (rc=1) | PASS (native `--noconftest`) |
| `PYPSAEUR-06` | PASS | EXIT=1 (`AttributeError`) | EXIT=0 (`13.149 °C`) | FAIL (rc=1, 4 failed) | PASS (native `--noconftest`, 4 passed) |
| `PYPSAEUR-07` | PASS | EXIT=1 (`ValueError`) | EXIT=0 (`EPSG:4326`) | FAIL (rc=1, `EPSG:3035` failed, `None` passed) | PASS (native `--noconftest`, 2 passed) |

- **Sequential forward apply:** All 5 patches apply cleanly with `--whitespace=error`.
- **Combined patched test run:** `7 passed, 2 warnings in 0.33s` (native `test_ptes_temperature_approximator.py`, `test_river_water_heat_approximator.py`, `test_build_sea_water_heat_potential.py`; warnings are upstream `Pandas4Warning` on `set_index(..., inplace=True)` at line 213) + `4 passed in 0.20s` (stubbed `test_build_solar_thermal_profiles.py`, `test_build_industry_sector_ratios.py`, and existing `test_build_industry_sector_ratios_endogenous.py`).
- **Sequential reverse apply:** `DIRTY_AFTER_REVERSE=0`; final clone state `FINAL_DIRTY=0`.

## Read-Only GitHub Deduplication Log

All queries ran read-only with `gh issue list` and `gh pr list --repo PyPSA/pypsa-eur --state all --limit 50`:

| Query | Issues | PRs | Overlap Assessment |
| --- | --- | --- | --- |
| `solar_thermal OR build_solar_thermal_profiles` | `#78,#1138,#1824,#1907,#1928,#2194` | `#204,#1105` | Docs/tutorial/unrelated |
| `build_solar_thermal_profiles` | `#78,#2194,#1138,#1824` | `#1105` | No weight bug reported |
| `pop_layout solar_thermal` | none | none | Unreported |
| `alumina OR s_fec` | none | `#611,#1167,#1875,#2476` | `#2476` (MERGED) fixed printing & media reproduction only |
| `Alumina` | none | `#1875,#1167` | Temporal load / JRC-IDEES 2021 migration |
| `build_industry_sector_ratios` | `#78,#1367` | `#611,#2252,#2354,#2448` | Unrelated |
| `ptes_temperature_approximator OR e_max_pu ptes` | none | `#1612,#1765,#2181` | `#1612` (MERGED) added unclipped formula; `#1765` (CLOSED); `#2181` (OPEN) adds `ptes_approximator.py` without editing `ptes_temperature_approximator.py` |
| `ptes_temperature_approximator` | none | `#1765` | Closed refactor |
| `e_max_pu ptes` | none | `#2181,#1612` | Disclosed `#2181` alternative model |
| `river_water_heat_approximator OR surface_water_heat` | none | none | Unreported |
| `river_water_heat_approximator` | none | none | Unreported |
| `build_sea_heat_potential` | none | `#1618` | MERGED feature PR that introduced it |
| `sea_water_heat OR set_crs` / `sea_water_heat` / `set_crs` | none | none | Unreported |
| `skip_na OR central_heating_temperature_approximator` / `skip_na` | none | none | Investigated below (non-bug for NaN distortion) |
| `booster_heat_pump` | `#1907,#1928` | `#1664,#1697,#1893` | Open PR `#1893` replaces buggy block (excluded below) |

### Open-PR-Addressed Finding (NOT Counted as New Bug)

- **`scripts/prepare_sector_network.py:3618-3619` (PTES booster heat pump energy balance):** `efficiency = 1 / (cop - 1)` paired with `efficiency2 = 1 - 1 / cop` violates energy conservation (`sum_in = 1.50 MW` at `COP=2`). Excluded because merged PR `#1697` (*"fix: disable PTES booster HP by default, enable in test config"*) already disabled it by default and open PR `#1893` (*"Refactor: update heat source handling, introduce PyPS-onic pre-heating for geothermal and PTES"*) deletes this block and replaces it with preheating.

## Clean Audits, Rejected Leads, and Minor Notes

- **Rejected lead — `central_heating_temperature_approximator.py:100` (`skip_na=True`):** Tested live in `xarray 2026.12.0` both with and without `bottleneck 1.6.1`, without `bfill`. Because `min_periods` is omitted, `rolling(time=3).mean()` produces the exact same NaN pattern for `skip_na=True`, `skipna=True`, `skipna=False`, and default args. Not a temperature-distortion bug.
- **Minor notes (not patched):**
  - `scripts/build_ptes_operations/ptes_temperature_approximator.py:71`: docstring says `"Return temperature clipped at the minimum PTES temperature"` while line 78 returns scalar `self.min_ptes_bottom_temperature`.
  - `scripts/build_industry_sector_ratios.py:453`: `str(max(2018, year))` lacks `min(2022, ...)` (cf. `build_industrial_production_per_country.py:274`).
  - `scripts/build_geothermal_heat_potential.py:180`: `str.contains("|".join(not_eu_27))` uses substring regex matching.
  - `scripts/build_surface_water_heat_potentials/approximators/sea_water_heat_approximator.py:38-44`: accesses `_data_resolution` before `_validate_and_reproject_input()` reprojects to `EPSG:3035` (callers via `build_sea_water_heat_potential.py:163` reproject first).
  - `scripts/prepare_sector_network.py:3544` vs `3628`: `if` instead of `elif` attempts duplicate `n.add("Link", ...)` for limited heat sources (skipped with PyPSA warning).
- **Clean / exact checks:** `build_ates_potentials.py:33-85`, `build_direct_heat_source_utilisation_profiles.py`, `build_cop_profiles/*` (Jensen 2018 Lorentz COP + Staffell 2012), `build_heat_totals.py`, `build_existing_heating_distribution.py`, `build_industrial_energy_demand_per_country_today.py`, `build_industrial_production_per_country.py`, `build_industrial_energy_demand_per_node.py`, `build_industry_sector_ratios_endogenous.py`, `build_industry_sector_ratios_intermediate.py`, `build_co2_totals.py`, `build_biomass_potentials.py:450-489`, and checked `prepare_sector_network.py` blocks (`capture_efficiency_loss:911-943`, `add_industry_heat:4688-4804`, `cement_kiln_parameters:5027-5074`, `add_waste_heat:6309-6436`).

## Verbatim Upstream AI Policy (`PyPSA/pypsa-eur/doc/contributing.md:65-87`)

```markdown
## AI-based Contributions

To handle the influx of AI-assisted contributions and protect maintainer time, we have established some basic principles.

We do not impose general restrictions on the use of AI for external contributions.
But we require that all contributions, whether AI-assisted or not, adhere to the same standards of quality, relevance, and maintainability.
This boils down to:

1. PR and issue descriptions must be written by you; do not post unedited and verbose AI-generated content.
2. Review, understand and test the content and quality of your contribution, especially if you used AI.
3. Keep the code simple. AI tools often produce verbose or over-engineered code. Review and trim it back before submitting.
4. Before you submit large contributions, coordinate with the maintainers in issues to ensure they align with the project's goals.
5. Minimize the review burden on us by keeping your contributions focused, don't solve multiple issues in one PR.

!!! warning

    Fully automated agentic submissions are not appropriate! Issues or pull requests generated end-to-end by automated tools, without meaningful human review or intent, are not appropriate and will be closed without review.

We will close AI-based contributions without further review and mark AI-generated comments as spam.

Repeated violations may result in a temporary or permanent ban of accounts from contributing to the project.

Why? Because the PyPSA-Eur project has limited maintainer capacity, so their time budget should be respected.
```

## Local Artifacts

- **Patches:** `projects/grid-computation/oss-audits-3/pypsaeur-sector-heat/patches/PYPSAEUR-0{3..7}.patch`
- **Reproducers:** `projects/grid-computation/oss-audits-3/pypsaeur-sector-heat/repros/PYPSAEUR-0{3..7}_repro.py`
- **Gitignored PR drafts (human-review staging only):** `workspace/agy/oss_3/pypsaeur-sector-heat/pr_drafts/PYPSAEUR-0{3..7}.md`

## Quick Reproduction

```bash
PY=/tmp/rgw_oss_3/pypsaeur-sector-heat/venv-pypsaeur/bin/python
REPO=/tmp/rgw_oss_3/pypsaeur-sector-heat/pypsa-eur
PDIR=projects/grid-computation/oss-audits-3/pypsaeur-sector-heat/patches
RDIR=projects/grid-computation/oss-audits-3/pypsaeur-sector-heat/repros

# Unpatched (expect EXIT=1 for all 5)
for n in 03 04 05 06 07; do "$PY" "$RDIR/PYPSAEUR-${n}_repro.py"; echo "EXIT=$?"; done

# Apply, verify (expect EXIT=0 for all 5), and revert
for n in 03 04 05 06 07; do git -C "$REPO" apply --whitespace=error "$PDIR/PYPSAEUR-${n}.patch"; done
for n in 03 04 05 06 07; do "$PY" "$RDIR/PYPSAEUR-${n}_repro.py"; echo "EXIT=$?"; done
for n in 07 06 05 04 03; do git -C "$REPO" apply -R "$PDIR/PYPSAEUR-${n}.patch"; done
```

## Epistemic Scope

These are AI-authored, locally reproduced synthetic unit checks against `master @ 60e4bbcbe3c569391448b78fe240b9b297646497`. No full Snakemake Europe run, independent human maintainer review, upstream submission, adoption, or realized emissions impact is claimed.
