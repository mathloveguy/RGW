# Wave 4 OSS Audit: PV, Wind Operational Assessment, and Solar Data Tools (`pv-wind-oa`)

> **Epistemic Status:** This is an **AI-authored local code audit and patch suite** pending owner review and authorization. **Zero external GitHub actions** (no issues, PRs, comments, forks, or reactions) and **zero git commits or pushes** were executed. All findings are local computational reproductions on pinned shallow clones; they do **not** represent independent maintainer review, upstream acceptance, adoption, or realized emissions reductions.

## 1. Audited Repositories & Pinned Commits

| Repository | Branch | Pinned SHA | License | Clone Size | Bugs Packaged | Upstream Policy Summary |
|---|---|---|---|---|---|---|
| `NatLabRockies/OpenOA` | `main` | `525c9754f468106c22e28dbff95c141b62347729` (PRs target `develop` @ `cf17ad9e197c4dce03553a5a617cb8e48529bfc3` — all 3 target file blobs byte-identical) | BSD-3-Clause (`LICENSE.txt`) | `169M` | `OPENOA-01..03` (3) | `contributing.md`: target `develop` unless urgent patch; no AI-submission ban found |
| `NatLabRockies/PVDegradationTools` (`pvdeg`) | `main` | `3e77ab77ba804e592112380d713673b1f3880054` | BSD-3-Clause (`LICENSE.md`; GitHub API reports `other` due to DOE notice) | `98M` | `PVDEG-01..04` (4) | `CONTRIBUTING.md`: no AI-submission or DCO restriction found |
| `NatLabRockies/bifacial_radiance` | `main` | `aac0f884484c64d7454471b63d33c9b2d2ce5bbb` | BSD-3-Clause (`LICENSE`) | `113M` | `BRAD-01..02` (2) | No `CONTRIBUTING*` or AI-policy file at root |
| `NatLabRockies/solar-data-tools` | `main` | `e1cd896e6bd86f2fb12bd4c588af4f3a64103e92` | BSD 2-Clause (`LICENSE`; GitHub API reports `other`) | `617M` | `SDT-01..03` (3) | `CONTRIBUTING.md`: requires `ruff` (`0.9.6`) + pre-commit hooks; no AI-submission or DCO ban found |

**Total temporary workspace under `/tmp/rgw_oss_3/pv-wind-oa/`:** `2.3G` (`venv-openoa`: `463M`, `venv-pv`: `923M`, 4 clean clones: `dirty=0`). Python `3.12.16`, `pytest 9.2.0`.

**Skipped / Handed-Off Candidates:**
- `pvlib/pvanalytics` and `NatLabRockies/bifacialvf`: dropped cleanly and handed off to concurrent `climate-indices` audit (`oss-climate-iam`) to preserve strict disjoint ownership.
- `DTUWindEnergy/PyWake`: GitHub mirror stale (last push `2024-11-25`); skipped.
- `NatLabRockies/pvdeg` and `NREL/pvdeg`: returned HTTP 404; resolved to canonical `NatLabRockies/PVDegradationTools`.
- `slacgismo/solar-data-tools`: redirects to `NatLabRockies/solar-data-tools`.

---

## 2. Verified Bug Summary (12 Previously Unreported Bugs)

All 12 reproducers exit `1` on unpatched `HEAD` and `0` after patching. All 12 patches are **strictly disjoint** (zero shared files across any two patches), pass `git apply --check --whitespace=error` individually and sequentially per repository, and include upstream-style pytest regression tests verified to **fail unpatched and pass patched**.

| ID | Repo & Location | Root Cause | Unpatched Distortion / Failure (Verbatim) | Patched Result (Verbatim) | Patch / Repro |
|---|---|---|---|---|---|
| `OPENOA-01` | `OpenOA` `openoa/analysis/electrical_losses.py:130-132, 268, 303` | `monthly_meter` never set `True` for `("MS", "ME", "1MS")`; `process_meter()` divides by `scada.frequency` instead of `meter.frequency`; `calculate_electrical_losses()` calls `pd.to_timedelta(self.plant.scada.frequency)` on a `DataFrame` | `10min` SCADA + `1h` meter: `meter_daily rows=0, loss=nan` (expected `0.02`); `MS` meter: `monthly_meter=False` -> `AttributeError: 'ElectricalLosses' object has no attribute 'meter_daily'` (forced `True` -> `AttributeError: 'DataFrame' object has no attribute 'frequency'`) | `Case 1 loss=0.019999999999999907`, `meter_daily rows=5`; `Case 2 monthly_meter=True`, `loss=0.019999999999999796` | [patch](patches/OPENOA-01.patch) / [repro](repros/OPENOA-01_repro.py) |
| `OPENOA-02` | `OpenOA` `openoa/analysis/turbine_long_term_gross_energy.py:346, 371-376` | `filter_turbine_data()` computes `flag_neg` for negative `WTUR_W` but omits `scada_df.flag_neg` from `flag_final` | `5/5` negative-power rows (`-500.0 W` at `ws=4.804–4.876 m/s`): `flag_final=[False, False, False, False, False]` | `0` unflagged negative rows: `[True, True, True, True, True]` | [patch](patches/OPENOA-02.patch) / [repro](repros/OPENOA-02_repro.py) |
| `OPENOA-03` | `OpenOA` `openoa/utils/met_data_processing.py:331, 351` | Masks `NaN`/`-inf` log wind speeds to `0`, then sets `u[u == 0] = np.nan` before `u_ref`, dropping valid `1.0 m/s` readings (`np.log(1.0) == 0.0`) | `actual u_ref: [2. nan 5.65685425 9.]` vs `[1.41421356 1. 5.65685425 9.]` (`+41.42%` row-0 speed error; row-1 `NaN`) | `[1.41421356 1. 5.65685425 9.]` (`row 0 pct error: -0.00%`) | [patch](patches/OPENOA-03.patch) / [repro](repros/OPENOA-03_repro.py) |
| `PVDEG-01` | `PVDegradationTools` `pvdeg/degradation.py:895` | `degradation_spectral()` evaluates `np.exp(EApR / temp)` in Celsius instead of Kelvin (`temp + 273.15`); upstream test uses `Ea=0.0` default | `deg(25 C, Ea=50): actual=2.657732e-109, expected=1.355596e-13, ratio=1.961e-96`; `deg(0 C)=0.0`; `deg(-5 C)=inf` | `deg(25 C)=1.355596e-13` (`ratio=1.000e+00`); `deg(0 C)=2.1399704836018908e-14`; `deg(-5 C)=1.4194637056775804e-14` | [patch](patches/PVDEG-01.patch) / [repro](repros/PVDEG-01_repro.py) |
| `PVDEG-02` | `PVDegradationTools` `pvdeg/humidity.py:102` | `dew_yield()` squares `elevation` on the linear term of Beysens (2016) Eq. (5) (`1.04963 * elevation**2` instead of `1.04963 * elevation`); upstream test uses `elevation=1` | `elev=2.0 km: 0.02503267` vs `0.02440204` (`+2.58%`); `elev=3.0 km: 0.02883016` vs `0.02693828` (`+7.02%`) | `+0.00%` error across `0.0, 1.0, 2.0, 3.0 km` | [patch](patches/PVDEG-02.patch) / [repro](repros/PVDEG-02_repro.py) |
| `PVDEG-03` | `PVDegradationTools` `pvdeg/letid.py:162, 194, 302, 334` | `carrier_factor()` and `carrier_factor_wafer()` define `meas_jsc = 40` (unused) and pass caller `jsc` into `dn_lit` for `"wafer"` studies (11 entries in `DegradationDatabase.json`); `jsc` cancels out | `carrier_factor_wafer(D040 ab): jsc=40 -> 1.660661, jsc=20 -> 1.660661` (`ratio=1.000000`, exp `0.500000`); `D041 bc: 0.851941 -> 0.851941` (`ratio=1.000000`, exp `0.435275`) | `D040 ab: 1.660661 -> 0.830330` (`ratio=0.500000`); `D041 bc: 0.851941 -> 0.370829` (`ratio=0.435275`) | [patch](patches/PVDEG-03.patch) / [repro](repros/PVDEG-03_repro.py) |
| `PVDEG-04` | `PVDegradationTools` `pvdeg/diffusion.py:236, 245, 247` | `esdiffusion()` stability check uses `Eads` (edge seal) instead of `Eade` (encapsulant) — `536.7x` underestimate for `OX005`/`OX003` at `25 °C` — and writes `time_step[row]` while loop reads `time_step[row + 1]` | `OX005/OX003 25 C (100 h, w_s=1.5 cm, w_e=2.0 cm): min=-7.342801e+27, max=7.298264e+27` | `min=-9.735003e-16, max=3.032808e-05` (`test_diffusion_1d` golden CSV passes) | [patch](patches/PVDEG-04.patch) / [repro](repros/PVDEG-04_repro.py) |
| `BRAD-01` | `bifacial_radiance` `bifacial_radiance/spectral_utils.py:337-353` | `generate_spectra(ground_material='Seasonal')` inverts hemispheres (`lat < 0 -> north`, `lat > 0 -> south`), raises `UnboundLocalError` at `lat == 0`, and overwrites `ground_material` on iteration 0 | `lat=40 Jun -> 'DryGrass'`, `Jan -> 'Grass'`; `lat=-35 Jun -> 'Grass'`, `Jan -> 'DryGrass'`; `lat=0 -> UnboundLocalError`; multi-month `[Jan, Jul] -> ['Grass', 'Grass']` | `['Grass', 'DryGrass', 'DryGrass', 'Grass', 'Grass']`; multi-month `['DryGrass', 'Grass']` | [patch](patches/BRAD-01.patch) / [repro](repros/BRAD-01_repro.py) |
| `BRAD-02` | `bifacial_radiance` `bifacial_radiance/main.py:4295-4306` | `_getTrackingAngles(useMeasuredTrackerAngle=True)` passes signed `meastracker_angle` and tracker axis `azimuth` into `pvlib.irradiance.aoi()` and saves axis `azimuth` as `surface_azimuth` | Morning `theta=-45°`: `aoi=64.7503°` vs `14.3790°` (`+50.3712°` err), `surface_azimuth=180.0` vs `90.0`; afternoon `+45°`: `46.1802°` vs `14.2861°` (`+31.8941°` err), `180.0` vs `270.0` | Morning & afternoon `err=+0.0000°`, `surface_azimuth=90.0` / `270.0` | [patch](patches/BRAD-02.patch) / [repro](repros/BRAD-02_repro.py) |
| `SDT-01` | `solar-data-tools` `solardatatools/algorithms/clear_sky_detection.py:84-104` | `find_optimal_path()` comments out Viterbi backtracking and returns greedy `np.argmin(cum_loss, axis=0)` | `actual path: [0, 0, 1], cost=7.00` vs `optimal path: [1, 1, 1], cost=3.10` (`+125.8%` cost) | `actual path: [1, 1, 1], cost=3.10` | [patch](patches/SDT-01.patch) / [repro](repros/SDT-01_repro.py) |
| `SDT-02` | `solar-data-tools` `solardatatools/model_soiling.py:31-33, 57, 105-107, 133` | Checks `isinstance(np.random.seed, int)` (always `False` in `simulate_PV_time_series`, always `True` negated in seasonal variant) and passes truthy string `replace="False"` to `np.random.choice()` in both | `reproducible: False`; `replace kwargs: ['False', 'False']`; `seasonal unique cleaning_events: 84` (expected `100`) | `reproducible: True`; `[False, False]`; `100` | [patch](patches/SDT-02.patch) / [repro](repros/SDT-02_repro.py) |
| `SDT-03` | `solar-data-tools` `solardatatools/data_quality.py:28-34, 125-131` | `make_density_scores()` defaults `solver=None` (crashes `gfosd`), and `dataset_quality_score(use_advanced=True)` averages continuous density ratios (can exceed `1.0`) instead of boolean flags from `make_quality_flags()` | `AttributeError: 'NoneType' object has no attribute 'lower'` (with `solver="CLARABEL"`, ratio avg=`0.859760` on 100%-passing dataset; spike `max=1.003211`) | `dataset_quality_score(use_advanced=True)=1.0`; `make_density_scores()` default solver succeeds | [patch](patches/SDT-03.patch) / [repro](repros/SDT-03_repro.py) |

*Note on primary-source verification:* Beysens (2016) Eq. (5) was cross-checked verbatim via web search: `(18.0132 - 1.04963 * H + 0.21891 * H^2) * 10^-3 * T_d` (linear `H`, not `H^2`).

---

## 3. Upstream Test Suite Results (Patched HEAD)

| Repository | Command / Subset | Unpatched New Regression Tests | Patched New Regression Tests | Patched Upstream Suite |
|---|---|---|---|---|
| `OpenOA` | `test/unit/` | `4 failed` (`OPENOA-01..03`) | `4 passed, 1 warning in 0.06s` | `80 passed, 10 warnings, 18 subtests passed in 6.44s` |
| `PVDegradationTools` | `tests/test_{degradation,humidity,letid,diffusion}.py` | `4 failed` (`PVDEG-01..04`) | `4 passed in 1.34s` | `58 passed in 2.71s` |
| `bifacial_radiance` | `tests/test_{mismatch,groundobj,load,performance}.py`, `test_customTrackerAngles`, + 2 new tests (Radiance binaries absent) | `2 failed` (`BRAD-01..02`) | `2 passed in 0.80s` | `25 passed` + `3 passed in 0.91s` (`test_customTrackerAngles`, `test_performance.py` from `tests/`) |
| `solar-data-tools` | `tests/solardatatools/` | `3 failed` (`SDT-01..03`) | `3 passed in 1.56s` | `37 passed, 1 skipped, 5 warnings in 15.52s` |

*Note:* `BRAD-01` and `BRAD-02` regression tests add `monkeypatch.chdir(tmp_path)` so `RadianceObj` does not leave the pytest process in `tmp_path` for subsequent tests (verified cleanly in `25 passed` / `3 passed` runs; the unpatched failure checks were run prior to adding `monkeypatch.chdir(tmp_path)` with identical assertions).

---

## 4. Read-Only GitHub Deduplication Log

All queries executed read-only via `gh issue list --repo <r> --state all --limit 50 --search "<q>"` and `gh pr list --repo <r> --state all --limit 50 --search "<q>"`.

| Repository | Query | Issues / PRs | Close-Match Inspection |
|---|---|---|---|
| `NatLabRockies/OpenOA` | `monthly_meter` | 0 / 0 | None |
| `NatLabRockies/OpenOA` | `scada.frequency` | 0 / 0 | None |
| `NatLabRockies/OpenOA` | `process_meter` | 0 / 0 | None |
| `NatLabRockies/OpenOA` | `plot_monthly_losses` | 0 / 0 | None |
| `NatLabRockies/OpenOA` | `flag_neg` | 0 / 0 | None |
| `NatLabRockies/OpenOA` | `compute_shear` | 1 / 2 | `#12 [CLOSED]`, PR `#189 [MERGED]`, PR `#49 [MERGED]` — unrelated to `log(1.0) == 0.0` collision |
| `NatLabRockies/PVDegradationTools` | `degradation_spectral` | 0 / 0 | None |
| `NatLabRockies/PVDegradationTools` | `dew_yield` | 0 / 0 | None |
| `NatLabRockies/PVDegradationTools` | `meas_jsc` | 0 / 0 | None |
| `NatLabRockies/PVDegradationTools` | `calc_dn` | 0 / 0 | None |
| `NatLabRockies/PVDegradationTools` | `esdiffusion` | 0 / 0 | None |
| `NatLabRockies/PVDegradationTools` | `Eads` | 0 / 0 | None |
| `NatLabRockies/PVDegradationTools` | `Eade` | 0 / 0 | None |
| `NatLabRockies/PVDegradationTools` | `time_step` | 0 / 0 | None |
| `NatLabRockies/bifacial_radiance` | `generate_spectra` | 0 / 1 | PR `#586 [MERGED]` — EPW errors, unrelated |
| `NatLabRockies/bifacial_radiance` | `winter` | 2 / 1 | Unrelated |
| `NatLabRockies/bifacial_radiance` | `Seasonal` | 0 / 0 | None |
| `NatLabRockies/bifacial_radiance` | `DryGrass` | 0 / 0 | None |
| `NatLabRockies/bifacial_radiance` | `useMeasuredTrackerAngle` | 0 / 0 | None |
| `NatLabRockies/bifacial_radiance` | `meastracker_angle` | 0 / 0 | None |
| `NatLabRockies/bifacial_radiance` | `mismatch_fit2` | 0 / 1 | PR `#520 [MERGED]` — unrelated |
| `NatLabRockies/bifacial_radiance` | `fillcleanedSensors` | 0 / 0 | None |
| `NatLabRockies/bifacial_radiance` | `calculatePerformance` | 4 / 2 | `#418, #373, #512, #523`, PR `#543, #514` — unrelated |
| `NatLabRockies/solar-data-tools` | `ClearSkyDetection` | 0 / 0 | None |
| `NatLabRockies/solar-data-tools` | `find_optimal_path` | 0 / 0 | None |
| `NatLabRockies/solar-data-tools` | `simulate_PV_time_series` | 0 / 0 | None |
| `NatLabRockies/solar-data-tools` | `random_seed` | 0 / 0 | None |
| `NatLabRockies/solar-data-tools` | `replace` | 3 / 3 | Unrelated |
| `NatLabRockies/solar-data-tools` | `dataset_quality_score` | 0 / 0 | None |
| `NatLabRockies/solar-data-tools` | `make_density_scores` | 0 / 0 | None |
| `NatLabRockies/solar-data-tools` | `solver None` | 2 / 0 | `#147 [CLOSED]`, `#33 [CLOSED]` — unrelated |
| `NatLabRockies/solar-data-tools` | `soiling_seperation` | 0 / 0 | None |
| `NatLabRockies/solar-data-tools` | `LossFactorAnalysis` | 0 / 1 | PR `#123 [MERGED]` — initial feature |

---

## 5. Additional Unbundled Observations & Low-Impact / Rejected Leads

- **`solar-data-tools/solardatatools/algorithms/soiling.py:143-144` (`SDT-04` excluded as low-impact typo):** writes `0.9 * cvx.pos(cvx.diff(s1, k=1)) + (1 - 0.1) * cvx.neg(cvx.diff(s1, k=1))` (`1 - 0.1 == 0.9`, symmetric weights despite `# w3: asymmetric slopes`). On synthetic 400-day sawtooth data, MAE changed only from `0.006325` to `0.006315` (0.9/0.1) vs `0.006317` (0.1/0.9); logged rather than packaged.
- **`solar-data-tools/solardatatools/model_soiling.py:124-127`:** on short windows (e.g., `2020-01-01` to `2020-04-10`, random phase), `(2 - soiling_seasonality_scale) * soiling_seasonality.max() + soiling_seasonality` can go negative, raising `ValueError: probabilities are not non-negative`.
- **`solar-data-tools/solardatatools/algorithms/loss_factor_analysis.py:204-207`:** YoY degradation divides by `self.energy_model[1][365:]` (end-of-year) rather than `[:-365]` (start-of-year); ambiguous intent, not patched.
- **`OpenOA/openoa/analysis/electrical_losses.py:374-376`:** `plot_monthly_losses()` indexes `monthly_energy["corrected_energy"]`, which is absent when `monthly_meter=True`.
- **`PVDegradationTools/pvdeg/letid.py:389`:** `calc_dn` docstring says `[K]`, while the implementation and `tests/test_letid.py:148` expect Celsius (code intentionally unchanged).
- **`PVDegradationTools/pvdeg/data/DegradationDatabase.json:1021`:** entry `D040` lists `"temperature_bc": {"value": 135, "units": "K"}` (likely meant `135 °C = 408 K`).
- **`PVDegradationTools/pvdeg/diffusion.py:218-220`:** `time_step` uses `dtype=np.int8` (overflows above `127` substeps), and `to_numpy(dtype=np.float32)` can yield a read-only view under `pandas 3.x` on homogeneous `float64` DataFrames (`ValueError: assignment destination is read-only` at line 219).
- **`PVDegradationTools/pvdeg/fatigue.py:92-96`:** `CellTemp == reversal_temp` triggers crossing flag even when temperature touches without crossing.
- **`bifacial_radiance/bifacial_radiance/spectral_utils.py:337-338`:** month `10` appears in both `north` and `south` lists; left unchanged in `BRAD-01.patch` pending maintainer preference.
- **`bifacial_radiance/bifacial_radiance/performance.py:307-311`:** `fillcleanedSensors=True` populates `POA_eff` from `filledBack`, while `Grear_mean` uses raw `Wm2Back`.
- **Clean negative check (`PVDegradationTools/pvdeg/degradation.py:638`):** `_T_eq_arrhenius()` does subtract `273.15` before returning `Teq`; no bug there.

---

## 6. Local PR Drafts (Gitignored)

All 12 local drafts live under `workspace/agy/oss_3/pv-wind-oa/pr_drafts/` (verified ignored by `.gitignore:3:/workspace/`):
`OPENOA-01.md`, `OPENOA-02.md`, `OPENOA-03.md`, `PVDEG-01.md`, `PVDEG-02.md`, `PVDEG-03.md`, `PVDEG-04.md`, `BRAD-01.md`, `BRAD-02.md`, `SDT-01.md`, `SDT-02.md`, `SDT-03.md`.

## 7. Quick Reproduction

```bash
BASE=/tmp/rgw_oss_3/pv-wind-oa
AUD=projects/grid-computation/oss-audits-3/pv-wind-oa

# Unpatched repros (all exit 1)
for id in OPENOA-01 OPENOA-02 OPENOA-03; do "$BASE/venv-openoa/bin/python" "$AUD/repros/${id}_repro.py"; done
for id in PVDEG-01 PVDEG-02 PVDEG-03 PVDEG-04 BRAD-01 BRAD-02 SDT-01 SDT-02 SDT-03; do "$BASE/venv-pv/bin/python" "$AUD/repros/${id}_repro.py"; done

# Check clean patch application
for p in OPENOA-01 OPENOA-02 OPENOA-03; do git -C "$BASE/OpenOA" apply --check --whitespace=error "$AUD/patches/$p.patch"; done
for p in PVDEG-01 PVDEG-02 PVDEG-03 PVDEG-04; do git -C "$BASE/PVDegradationTools" apply --check --whitespace=error "$AUD/patches/$p.patch"; done
for p in BRAD-01 BRAD-02; do git -C "$BASE/bifacial_radiance" apply --check --whitespace=error "$AUD/patches/$p.patch"; done
for p in SDT-01 SDT-02 SDT-03; do git -C "$BASE/solar-data-tools" apply --check --whitespace=error "$AUD/patches/$p.patch"; done
```
