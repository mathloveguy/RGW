# Open-Source Renewable, Wind-Wake, Demand/Thermal & Battery Audits — Batch 3

Targeted local code audits, standalone reproducers, and minimal fix patches (each including an upstream-style `pytest` regression test) for five previously unaudited open-source libraries covering wind-turbine power modeling, wind-farm wakes, demand profiles, thermal/CSP components, and battery electrochemistry.

> **Epistemic status & external-action boundary**: These are **AI-authored local code audits** verified against pinned upstream commits and standalone reproducers in local virtualenvs (`2026-12-20T14:40Z`). They are **not** independent maintainer reviews, merged upstream fixes, real-world adoption, or realized emissions reductions. **Zero** external GitHub issues, pull requests, comments, forks, or reactions were opened. All 8 `.patch` files and 8 local PR drafts (in gitignored `workspace/agy/oss_3/renewables-bat/pr_drafts/`) are strictly local proposals pending explicit owner authorization.

---

## 1. Audited Repositories & Summary (8 Verified, Unreported Bugs Across 4 Repos)

None of the 5 audited repositories overlap the previously audited libraries (`PyPSA/PyPSA`, `pandapower`, `pvlib-python`, `oemof-solph`, `pandapipes`, `atlite`, `OCHRE`, `linopy`, `tespy`, `calliope`, `rdtools`, `floris`, `opendsm`).

| Repository | License | Default Branch & Pinned SHA | Live `pushedAt` (UTC) | `archived` | Bugs Packaged |
| --- | --- | --- | --- | --- | --- |
| `wind-python/windpowerlib` | MIT | `dev` @ `191d8ca894d6d830997630fa3599f048d6e8c7b4` | `2024-02-20T20:59:41Z` | `false` (inactive) | **2** (`WPL-01`, `WPL-02`) |
| `FraunhoferIWES/foxes` | MIT | `main` @ `9ac3092da7f37c318d4aa4f67f35c60428d52ecd` | `2026-12-16T11:51:29Z` | `false` | **3** (`FOXES-01`, `FOXES-02`, `FOXES-03`) |
| `pybamm-team/PyBaMM` | BSD-3-Clause | `main` @ `caa534ac52e581ff8f3fecad078b8d1f6472b527` | `2026-12-18T21:47:45Z` | `false` | **0** (source build blocked by missing `cargo >= 1.89`; PyPI `26.12.1.0` spot-checked) |
| `oemof/oemof-demand` (canonical for `oemof/demandlib`) | MIT | `dev` @ `fc05e6f2bec091d098ce8438252de3ac888aa1bd` | `2026-12-19T10:25:08Z` | `false` | **1** (`DEM-01`) |
| `oemof/oemof-thermal` | MIT | `dev` @ `e0c3c6dc68daca7df7f893c52bb0de2585b60cf4` | `2025-05-26T10:41:32Z` | `false` | **2** (`THERM-01`, `THERM-02`) |

| ID | Repo & Pinned SHA | Location | Severity | Root Cause | Quantified Modeled Distortion / Failure | Patch & Verification |
| --- | --- | --- | --- | --- | --- | --- |
| **WPL-01** | `wind-python/windpowerlib` `191d8ca8` | `windpowerlib/wind_turbine.py:201, 211` | High | `sort_values(by="wind_speed")` return value is discarded, leaving unsorted user-supplied `power_curve` and `power_coefficient_curve` unsorted for `np.interp`. | `P actual [W]: [0.0, 0.0, 0.0, 0.0, 0.0]` vs `[428571.43, 1071428.57, 1500000.0, 2250000.0, 3000000.0]` (**-100%**); `Cp P actual [W]: [0.0, 0.0, 0.0]` vs `[280552.08, 1108353.89, 1821141.99]` (**-100%**). | [`wpl_01_unsorted_curves.patch`](patches/wpl_01_unsorted_curves.patch) — repro exits `1` unpatched / `0` patched; new test fails unpatched, passes patched (`9 passed, 3 warnings in 0.20s` in `test_wind_turbine.py`). |
| **WPL-02** | `wind-python/windpowerlib` `191d8ca8` | `windpowerlib/wind_farm.py:372-388` | High | Inside the fleet loop when estimating TI from `roughness_length`, overwrites local `turbulence_intensity` and mutates `kwargs["turbulence_intensity"]` on turbine 0, reusing turbine 0's TI for remaining turbines and `wind_farm_power_curves` smoothing. | Reordering `[60 m, 150 m]` vs `[150 m, 60 m]` (2×3 MW, `roughness_length=0.5`, `turbine_power_curves`) shifts the curve by **`191,960.09 W`** (`63,004.95 W` vs `51,525.88 W`, **`+22.28%`** at `3.0 m/s`). Also caused order-dependent golden values in `test_turbine_cluster_modelchain.py` (lines 143, 157, 207/221, 236; updated in patch). | [`wpl_02_wind_farm_ti_reuse.patch`](patches/wpl_02_wind_farm_ti_reuse.patch) — repro exits `1` unpatched / `0` patched (`0.00 W` diff on both `turbine_power_curves` and `wind_farm_power_curves`); combined full suite (`WPL-01` + `WPL-02`): `3 failed, 90 passed, 1 skipped, 112 warnings in 118.59s` vs baseline `3 failed, 87 passed, 1 skipped, 108 warnings in 22.58s` (same 3 pre-existing failures: 2 live OEDB timeout/column failures + 1 `Pandas4Warning` `recwarn` assertion). |
| **FOXES-01** | `FraunhoferIWES/foxes` `9ac3092d` | `foxes/models/wake_superpositions/ws_product.py:124-128, 170` | High | Stores raw multiplicative factor in a zero-initialized buffer, lazily filling `1.0` inside `add_wake()` only when `max(\|wake_delta\|) < 1e-14`. Skipped `add_wake()` leaves `0`, and a `-1.0` full deficit resets to `1.0` on the next wake. | Case A (crosswind 1000 m): `REWS=[[10., 0.]]`, `P=[[3448.4, 0.]] kW` (**-100%**). Case B (5 km, `max_wake_length_km=2`): `REWS=[[10., 0.]]`, `P=[[3448.4, 0.]] kW` (**-100%**). Case C (`d1=-1.0` then `d2=-0.2` at `10 m/s`): `final REWS: 8.0` vs **`0.0`**. | [`foxes_01_ws_product_unwaked_zero.patch`](patches/foxes_01_ws_product_unwaked_zero.patch) — stores `prod - 1` so `0.0` is identity; repro exits `1` unpatched / `0` patched; new test fails unpatched / passes patched (`0.03s`). |
| **FOXES-02** | `FraunhoferIWES/foxes` `9ac3092d` | `foxes/models/wake_models/wind/bastankhah16.py:264`; `foxes/models/wake_deflections/bastankhah2016.py:39` | High | Missing factor of `2` before `beta` in B&P (2016) Eq. (7.3) (`4*alpha*ti + beta*twoa` vs `4*alpha*ti + 2*beta*twoa` with `alpha=0.58, beta=0.077`), plus `Bastankhah2016Deflection` default typo `beta=0.07` (vs `0.077` in `Bastankhah2016.__init__:417`). | Betz `x0/D` (`ct=0.80, TI=0.05`): `6.4537` vs `5.0879` (**`+26.84%`**). Direct `Bastankhah2016Model X0/D` (NREL 5MW `ct=0.8000, TI=0.05`, Madsen): `6.4065` vs `5.0419` (**`+27.06%`**). Aligned 8 m/s power error: `x=5D TI=0.05` `352.72` vs `473.80 kW` (**`-25.56%`**); `x=4D TI=0.04` `189.42` vs `304.94 kW` (**`-37.88%`**); `x=7D TI=0.04` `439.52` vs `700.84 kW` (**`-37.29%`**); `x=10D TI=0.04` `871.35` vs `1058.04 kW` (**`-17.64%`**). Yaw 25° `x=5D TI=0.04`: `578.83` vs `782.31 kW` (**`-26.01%`**). | [`foxes_02_bastankhah16_beta_factor.patch`](patches/foxes_02_bastankhah16_beta_factor.patch) — repro exits `1` unpatched / `0` patched (`X0/D: 5.0419 vs 5.0419 (+0.00%)`, deflection `beta=0.077`); new test fails unpatched / passes patched (`0.01s`). Combined `foxes` suite (`01+02+03`): **`48 passed, 1 skipped in 1.43s`** (incl. `test_turbopark_defaults.py`, `test_turbopark_orsted_examples.py`, `test_source_style.py`). |
| **FOXES-03** | `FraunhoferIWES/foxes` `9ac3092d` | `foxes/models/wake_models/wind/turbopark.py:531` | Medium | `TurbOParkWakeIX` computes `beta = (1 - a) / (1 - 2 * a)` without clipping to `[0, 3]` (unlike `TurbOParkWake` at line 234). | At `Ct=1.25` under default `Madsen` induction (`a=0.571523`), unclipped `beta=-2.995358` -> `RuntimeWarning: invalid value encountered in sqrt` -> crash `ValueError: Invalid geometry for waked points: require finite R, D > 0, sigma > 0`. | [`foxes_03_turbopark_ix_negative_beta.patch`](patches/foxes_03_turbopark_ix_negative_beta.patch) — clips `beta` to `[0, 3]`; repro exits `1` unpatched / `0` patched (`REWS=[[8., 7.71782447]]`, `P=[[3571.43, 3369.87]] kW`); new test fails unpatched / passes patched (`0.15s`). |
| **DEM-01** | `oemof/oemof-demand` `fc05e6f2` | `src/oemof/demand/vdi/dwd_try.py:15-19, 50-58` | Medium | Optional `geopandas`/`shapely` import catches `ModuleNotFoundError: pass`, leaving `gpd` and `Point` unbound so `find_try_region()` raises `NameError` before reaching its `except ModuleNotFoundError` block. | Raises `NameError: name 'gpd' is not defined` instead of documented `ImportError`; upstream's own `test_dwd_try_missing_geopandas` fails on HEAD. | [`dem_01_dwd_try_missing_geopandas.patch`](patches/dem_01_dwd_try_missing_geopandas.patch) — binds `gpd = None; Point = None` and raises `ImportError`; adds `test_dwd_try_missing_shapely`; repro exits `1` unpatched / `0` patched; full suite: `1 failed, 47 passed in 4.22s` vs baseline `2 failed, 45 passed` (remaining failure is `test_find_try_region`, now raising the proper `ImportError` because optional `geopandas`/`shapely` are not installed). |
| **THERM-01** | `oemof/oemof-thermal` `e0c3c6dc` | `src/oemof/thermal/concentrating_solar_power.py:292-295` | High | `calc_irradiance(..., irradiance_method="horizontal")` only clamps `poa_horizontal_ratio < 0`; when `apparent_zenith > 90°` and `cos_poa_zen < 0`, `negative / negative` produces large positive spurious beam irradiance. | For `apparent_zenith=[85.0, 89.5, 90.5, 95.0, 120.0]` and `E_dir_hor=[100.0, 10.0, 5.0, 1.0, 0.0]`, outputs `[0.0, 0.0, 142.098858, 4.748241, 0.0] W/m²` (**`28.42×`** at `90.5°`, **`4.75×`** at `95.0°`). | [`therm_01_csp_below_horizon.patch`](patches/therm_01_csp_below_horizon.patch) — masks `cos_solar_zenith <= 0` to `0` under `np.errstate`; repro exits `1` unpatched / `0` patched; new test fails unpatched (`263.96 W/m²` at `90.5°`) / passes patched (`0.78s`). |
| **THERM-02** | `oemof/oemof-thermal` `e0c3c6dc` | `src/oemof/thermal/facades.py:77, 275, 410, 606, 753` (`pyproject.toml` unbounded `'oemof.solph >= 0.5.7'`) | High | All three facades assign to `self.subnodes`, a read-only property in `oemof.network>=0.5` (pulled by `oemof.solph==0.6.7`). Fixing `subnodes` exposes two more `solph 0.6` incompatibilities in `facades.py`: `custom_attributes` renamed to `custom_properties` (`:275`) and removed `_set_flows()` (`:410`). | Crashes all 3 facades on instantiation (`AttributeError: property 'subnodes' of 'StratifiedThermalStorage' object has no setter`); 5/5 upstream facade tests fail. | [`therm_02_facades_subnodes_setter.patch`](patches/therm_02_facades_subnodes_setter.patch) — fixes `subnodes` (`self.add(inflow)`), `custom_properties`, and `_set_flows()` compat; repro exits `1` unpatched / `0` patched; new test fails unpatched / passes patched (`0.87s`, verifies single `stc-inflow` registration and `solph.Model(es)` succeeds). Combined full suite (`THERM-01` + `THERM-02`): `5 failed, 50 passed, 21 warnings in 1.01s` vs baseline `5 failed, 48 passed` (remaining 5 hit `Model(timeindex=...)` in `test_constraints.py:98` and an out-of-scope `oemof.solph==0.6.7` `UnboundLocalError` in `GenericStorage._check_input_for_investment()`). |

---

## 2. Deduplication Query Log (Read-Only GitHub Searches, `2026-12-20T14:40Z`)

All searches used `gh issue list --repo <owner/repo> --state all --limit 50 --search "<q>"` and `gh pr list --repo <owner/repo> --state all --limit 50 --search "<q>"` (zero write calls):

| Repository | Query | Issues | PRs | Inspection Note |
| --- | --- | ---: | ---: | --- |
| `wind-python/windpowerlib` | `"sort_values"` | 0 | 0 | Clean |
| `wind-python/windpowerlib` | `"unsorted"` | 0 | 0 | Clean |
| `wind-python/windpowerlib` | `"turbulence_intensity"` | 0 | 0 | Clean |
| `wind-python/windpowerlib` | `"assign_power_curve"` | 1 | 0 | `#70` (unrelated) |
| `wind-python/windpowerlib` | `"smoothing"` | 0 | 0 | Clean |
| `wind-python/windpowerlib` | `"roughness"` | 2 | 0 | `#75`, `#9` (unrelated) |
| `FraunhoferIWES/foxes` | `"WSProduct"` | 0 | 0 | Clean |
| `FraunhoferIWES/foxes` | `"ws_product"` | 0 | 0 | Clean |
| `FraunhoferIWES/foxes` | `"Bastankhah2016"` | 0 | 0 | Clean |
| `FraunhoferIWES/foxes` | `"Bastankhah"` | 0 | 0 | Clean |
| `FraunhoferIWES/foxes` | `"0.077"` | 0 | 0 | Clean |
| `FraunhoferIWES/foxes` | `"TurbOParkWakeIX"` | 0 | 0 | Clean |
| `FraunhoferIWES/foxes` | `"turbopark"` | 1 | 1 | Issue `#65` (`CLOSED`, inspected directly: `Iterative` downwind `mdata` ordering bug, unrelated); PR `#5` (`TurbOPark model added`) |
| `oemof/oemof-demand` | `"geopandas"` | 1 | 2 | `#102`, PRs `#103`, `#100` (unrelated) |
| `oemof/oemof-demand` | `"find_try_region"` | 0 | 1 | PR `#50` (original feature add) |
| `oemof/oemof-thermal` | `"poa_horizontal_ratio"` | 0 | 0 | Clean |
| `oemof/oemof-thermal` | `"zenith"` | 0 | 0 | Clean |
| `oemof/oemof-thermal` | `"subnodes"` | 0 | 0 | Clean |
| `oemof/oemof-thermal` | `"custom_attributes"` | 0 | 0 | Clean |
| `oemof/oemof-thermal` | `"0.6"` | 0 | 0 | Clean |
| `oemof/oemof-thermal` | `"solph"` | 18 | 19 | Latest PRs `#185` (`Update for solph 0.5`), `#186` (`Release v0.0.6`); latest issue `#184` (`Examples depend on solph v0.4`) — none cover `solph 0.6` / `subnodes` |

---

## 3. Clean Audits, Minor Notes, Out-of-Scope & `PyBaMM` Record

### `pybamm-team/PyBaMM` (`main` @ `caa534ac52e581ff8f3fecad078b8d1f6472b527`, BSD-3-Clause)
- **Source build blocker**: `packages/pybamm/hatch_build.py` requires Rust `cargo >= 1.89` (`cargo=MISSING` on this host), so `HEAD` could not be compiled or patched in-place. Runtime spot-checks used PyPI `pybamm==26.12.1.0` (`pybammsolvers==0.14.1`, `casadi==3.8.1`).
- **Inspected clean**: `sei_growth.py`, `base_sei.py`, `sei_thickness.py`, `total_sei.py`, `plating.py`, `base_plating.py`, `crack_propagation.py`, `base_mechanics.py`, `loss_active_material.py`, `one_state_hysteresis_ocp.py`, `one_state_differential_capacity_hysteresis_ocp.py`, `base_hysteresis_ocp.py`, `lumped.py`, `base_thermal.py`, `surface/lumped.py`, `pouch_cell/x_full.py`, `pouch_cell_1D_current_collectors.py`, `electrode_soh.py`, `reaction_driven_porosity.py`, `reaction_driven_porosity_ode.py`, `butler_volmer.py`, `marcus.py`, `tafel.py`, `coupled_ion_electron_transfer.py`, `equivalent_circuit_elements/{thermal,rc_element,diffusion_element,ocv_element}.py`, `full_diffusion.py`, `fickian_diffusion.py` (Arrhenius sign, plating, LAM LLI eq., contact resistance `V_stack`/`V_cell`, pouch cell thermal BCs, CIET linear-response slope, `DiffusionElement` mass balance, `RCElement` energy balance, and `DFN({"particle size": "distribution"})` runtime run on `26.12.1.0`).
- **Existing upstream issues (do not duplicate)**: `#6090` (Wycisk differential-capacity hysteresis deviation), `#5038` (Wycisk `orphans`), `#5263` (SPM SEI on cracks).
- **Minor unpatched note**: `L_sei_cr0` initial condition (`sei_growth.py:302`, `reaction_driven_porosity.py:62`) uses `5e-13 m` without subtracting `L_sei_cr0` in porosity change.

### Other Repos — Clean Checks & Minor Unpackaged Notes
- **`wind-python/windpowerlib`**: `power_output.py` Svenningsen density correction exact; `density.py:66` uses `101330 Pa` vs `101325 Pa` (from Hau 2008); `power_curves.py:133-136` missing parens on `.format(...)` error message; `power_curves.py:174` matches Staffell & Pfenninger (2016) (docstring typo at line 99); `power_curves.py:249` rejects `int` efficiency; `data.py:289` logs stale `broken_turbine_data` variable.
- **`FraunhoferIWES/foxes`**: `turbopark.py:243-256` (`TurbOParkWake` Eq. 4 derivative), `crespo_hernandez.py:309-314`, `iec_ti.py:284-293`, `rankine_half_body.py:224-259`, `self_similar.py:198, 358-378`, `CpCt_from_two.py:211-214, 369-391`, `_aggregation.py:304-308` checked clean. Minor notes: `windio/read_attributes.py:327` `"Batankhah2016"` string typo (not packaged pending windIO schema confirmation); `jensen.py:234` unused `self.sbeta_factor`. Note: `WSProduct` on a 36-sector rose for 2 aligned turbines had `0/72` zero entries (because `st_sel` was non-empty in wake-facing cases), whereas crosswind and `max_wake_length_km` cases fail with `REWS=0.0`.
- **`oemof/oemof-demand`**: `ElecSlp` 2023/2024 integrals (`h0=1.000000`, `h0_dyn=1.000038/1.000679`), `ILP 15min` integral `1000.0`, `G25`/`H25` 2023/2024 integrals verified clean. Notes: `HeatBuilding` `np.roll(temperature, 24/48/72)` wraps Dec 29–31 onto Jan 1 and `-22°C` raises `KeyError: -22` (boundary/design behavior); `vdi/regions.py:479` mutates `climate.energy_factors` in-place when `zero_summer_heat_demand=True` (minor).
- **`oemof/oemof-thermal`**: `stratified_thermal_storage.py`, `cogeneration.py` (`iea`/`efficiency`/`finnish`), `solar_thermal_collector.py` verified clean. Notes: `compression_heatpumps_and_chillers.py:107, 111` length-1 `DatetimeIndex` `Series` raises `KeyError: 0` (minor); `concentrating_solar_power.py:373-381` uses odd powers `aoi**3, aoi**5` for `Andasol` (minor for `aoi >= 0`). **Out-of-scope upstream `oemof.solph==0.6.7` bug observed during `THERM-02` verification**: `oemof/solph/components/_generic_storage.py:373` raises `UnboundLocalError: cannot access local variable 'is_investment'` when `GenericStorage.__init__()` is called with `invest_relation_input_capacity` before `inputs` is populated.

---

## 4. Upstream `CONTRIBUTING` & AI-Submission Policies

| Repository | Policy Files Found at Root | Summary |
| --- | --- | --- |
| `wind-python/windpowerlib` | None at root | No AI restriction found; `doc/getting_started.rst:164` and `README.rst:158` link contributing guidance. Note: repo last pushed `2024-02-20`. |
| `FraunhoferIWES/foxes` | `AGENTS.md`, `CLAUDE.md` | Explicitly supports AI coding agents; references `docs/data-classification.md` (AI tools allowed on `public` / `restricted` data) and `docs/development.md`. No `CONTRIBUTING*` file. |
| `pybamm-team/PyBaMM` | `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `CONTRIBUTING.md` | Explicitly supports AI coding agents (`AGENTS.md` symlinked across tools). `CONTRIBUTING.md` requires a `changelog.d/<PR number>.<type>` fragment for user-visible PRs and uses `comment-slop==0.3.0`. |
| `oemof/oemof-demand` | `CONTRIBUTING.rst` | Welcomes PRs with tests (`tox`), changelog, and `AUTHORS.rst`; no AI restriction found. |
| `oemof/oemof-thermal` | None at root | No `CONTRIBUTING*` file or AI restriction found. |

---

## 5. Reproduction Environments & Commands

All 5 shallow clones under `/tmp/rgw_oss_3/renewables-bat/` are kept clean (`dirty=0`). Dedicated Python `3.12.16` virtualenvs:
- `venv-wpl`: editable `windpowerlib==0.2.3.dev0` (`numpy==2.5.5`, `pandas==3.1.2`, `pytest==9.2.0`)
- `venv-foxes`: editable `foxes==1.10.4` (`scipy==1.18.1`, `xarray==2026.12.0`, `pytest==9.2.0`)
- `venv-oemof`: editable `oemof-demand==0.2.3a3` + `oemof-thermal==0.0.9a2` (`oemof-solph==0.6.7`, `oemof-network==0.5.3`, `pvlib==0.16.2`, `pytest==9.2.0`)
- `venv-pybamm`: PyPI `pybamm==26.12.1.0` (`pybammsolvers==0.14.1`, `casadi==3.8.1`)

Each reproducer in `repros/` **exits `1` on unpatched `HEAD`** and **exits `0` after applying its patch** (note: `foxes_02_bastankhah16_beta_factor_repro.py` passes both fixed-HEAD assertions while its printed power comparison uses `beta=2*0.077` as the unpatched-HEAD reference trick):

```bash
ROOT="$PWD/projects/grid-computation/oss-audits-3/renewables-bat"

# 1. windpowerlib (both patches apply together cleanly)
/tmp/rgw_oss_3/renewables-bat/venv-wpl/bin/python "$ROOT/repros/wpl_01_unsorted_curves_repro.py"
/tmp/rgw_oss_3/renewables-bat/venv-wpl/bin/python "$ROOT/repros/wpl_02_wind_farm_ti_reuse_repro.py"
git -C /tmp/rgw_oss_3/renewables-bat/windpowerlib apply "$ROOT/patches/wpl_01_unsorted_curves.patch" "$ROOT/patches/wpl_02_wind_farm_ti_reuse.patch"
/tmp/rgw_oss_3/renewables-bat/venv-wpl/bin/pytest /tmp/rgw_oss_3/renewables-bat/windpowerlib/tests -q --tb=short
git -C /tmp/rgw_oss_3/renewables-bat/windpowerlib checkout -- .

# 2. foxes (all 3 patches apply together cleanly)
git -C /tmp/rgw_oss_3/renewables-bat/foxes apply "$ROOT/patches/foxes_01_ws_product_unwaked_zero.patch" "$ROOT/patches/foxes_02_bastankhah16_beta_factor.patch" "$ROOT/patches/foxes_03_turbopark_ix_negative_beta.patch"
/tmp/rgw_oss_3/renewables-bat/venv-foxes/bin/pytest \
  /tmp/rgw_oss_3/renewables-bat/foxes/tests/2_models/model_smoke/test_wake_superpositions.py \
  /tmp/rgw_oss_3/renewables-bat/foxes/tests/2_models/model_smoke/test_wake_models.py \
  /tmp/rgw_oss_3/renewables-bat/foxes/tests/2_models/model_smoke/test_wake_deflections.py \
  /tmp/rgw_oss_3/renewables-bat/foxes/tests/2_models/test_turbopark_defaults.py \
  /tmp/rgw_oss_3/renewables-bat/foxes/tests/2_models/test_turbopark_orsted_examples.py \
  /tmp/rgw_oss_3/renewables-bat/foxes/tests/4_utils/test_source_style.py -q --tb=short
git -C /tmp/rgw_oss_3/renewables-bat/foxes checkout -- .

# 3. oemof-demand
git -C /tmp/rgw_oss_3/renewables-bat/demandlib apply "$ROOT/patches/dem_01_dwd_try_missing_geopandas.patch"
/tmp/rgw_oss_3/renewables-bat/venv-oemof/bin/python "$ROOT/repros/dem_01_dwd_try_missing_geopandas_repro.py"
/tmp/rgw_oss_3/renewables-bat/venv-oemof/bin/pytest /tmp/rgw_oss_3/renewables-bat/demandlib/tests -q --tb=short
git -C /tmp/rgw_oss_3/renewables-bat/demandlib checkout -- .

# 4. oemof-thermal (both patches apply together cleanly)
git -C /tmp/rgw_oss_3/renewables-bat/oemof-thermal apply "$ROOT/patches/therm_01_csp_below_horizon.patch" "$ROOT/patches/therm_02_facades_subnodes_setter.patch"
/tmp/rgw_oss_3/renewables-bat/venv-oemof/bin/python "$ROOT/repros/therm_01_csp_below_horizon_repro.py"
/tmp/rgw_oss_3/renewables-bat/venv-oemof/bin/python "$ROOT/repros/therm_02_facades_subnodes_setter_repro.py"
/tmp/rgw_oss_3/renewables-bat/venv-oemof/bin/pytest /tmp/rgw_oss_3/renewables-bat/oemof-thermal/tests -q --tb=short
git -C /tmp/rgw_oss_3/renewables-bat/oemof-thermal checkout -- .
```

## 6. Local PR Drafts (Gitignored, Pending Owner Authorization)

Under `workspace/agy/oss_3/renewables-bat/pr_drafts/` (confirmed ignored by `.gitignore:3:/workspace/`):
- `wpl_01_unsorted_curves.md`
- `wpl_02_wind_farm_ti_reuse.md`
- `foxes_01_ws_product_unwaked_zero.md`
- `foxes_02_bastankhah16_beta_factor.md`
- `foxes_03_turbopark_ix_negative_beta.md`
- `dem_01_dwd_try_missing_geopandas.md`
- `therm_01_csp_below_horizon.md`
- `therm_02_facades_subnodes_setter.md`
