# CoCiP in pycontrails ignores high cirrus when weather is loaded in memory; five smaller defects

25 December 2026. This is an AI check of source code. A second AI session tried to refute it the same day and narrowed several claims; see [VERIFY.md](VERIFY.md). No independent expert has reviewed it. Nothing has been sent to the pycontrails maintainers or posted anywhere.

**We found six defects in released pycontrails code. Only COCIP-01 affects default CoCiP settings, and its effect is small: on two ERA5 dates it raised total net energy forcing (EF) by 0.1–0.3 %, and by 0.2–1.0 % in the tropics.** The 7–12 % changes below come from synthetic thick cirrus and are not typical (second AI check, 25 December 2026). The core equations we checked (contrail formation, ice, plume growth, the 2012 radiative forcing formulas) showed no defect. The findings do not overturn published CoCiP results, and none is an emissions reduction.

Code: [contrailcirrus/pycontrails](https://github.com/contrailcirrus/pycontrails), Apache-2.0, commit `33e42429a2713fd8dd4bd5544e568f19e1e95943` (23 December 2026, still the head of the default branch when checked). All six defects are also in release v0.67.0.

| ID | Defect | Consequence | Who is affected | Confidence |
|---|---|---|---|---|
| [COCIP-01](#cocip-01) | Cirrus more than about 40 hPa above cruise is dropped when weather is not dask-backed | Net EF +0.1 % to +0.3 % on two ERA5 dates; up to +12 % in synthetic thick cirrus (second AI check, 25 December 2026) | Default settings with in-memory data; mostly tropics near FL390 | High for the defect; low for the fleet effect |
| [COCIP-02](#cocip-02) | With contrail overlap on, `ef` receives half the overlap effect; RF scaling factors are lost | Overlap effect −1.5 % reported, −3.0 % implied | Experimental fleet option | High |
| [COCIP-03](#cocip-03) | `DryAdvection` uses wind shear along the plume, not across it | Plume width wrong by up to 7 times | `DryAdvection` with plume geometry; not CoCiP | High |
| [COCIP-04](#cocip-04) | `CocipGrid` kept a lean-burn threshold that `Cocip` changed | EF +63 % in affected cells | `vpm_activation` with soot index 1e11–1e12 per kg | High; rarely triggered |
| [COCIP-05](#cocip-05) | `CocipGrid` ignores two undocumented per-point parameters after the first step | A 13 % sensitivity reads as 0 % | Uncertainty studies that set them per point | High for the inconsistency; medium that it is supported use (second AI check, 25 December 2026) |
| [COCIP-06](#cocip-06) | Night waypoint count is the count at the end time | 41 reported, 145 true | Users of one summary statistic | High |

The scripts in [`repros/`](repros/) use synthetic weather. Each exits 1 now and 0 with its patch from [`patches/`](patches/).

## COCIP-01

**Natural cirrus above cruise level is dropped when the weather data is in memory.**

**Defect.** `tau_cirrus` is an optical depth summed downward from the top of the weather data. By default, if the data is not dask-backed, CoCiP first cuts the levels to cruise ± 40 hPa and then sums, so all cirrus higher up is missing.

**Where.** `pycontrails/models/cocip/cocip.py` lines 1086–1087 and 1219–1220; `pycontrails/models/cocipgrid/cocip_grid.py` lines 226–227. The sum is at `pycontrails/models/tau_cirrus.py` line 105. Present since v0.47.1 (commit `9b3c0281`).

**Evidence.** The model contradicts itself. With lazily loaded (dask) data, `tau_cirrus` is computed over all levels first. The same flight and the same weather therefore give two answers, depending only on whether `.load()` was called. The project's own `ARCO-ERA5.ipynb` tutorial calls `met.data.load()` before running CoCiP. **That tutorial is weak evidence of harm:** it requests levels only up to 41,000 ft (about 180 hPa), so most high cirrus is already absent from its data (second AI check, 25 December 2026).

**Size, synthetic flight at 10°N, 10.7 km, cirrus at 125–150 hPa:**

| Cirrus above cruise | Whole-column `tau_cirrus` | Default | EF ratio, night | EF ratio, day start | Mean net RF, day start (default / whole column) |
|---|---:|---:|---:|---:|---|
| Thin | 0.10 | 0.00 | 1.009 | 1.010 | −10.6 / −10.0 W/m² |
| Moderate | 0.24 | 0.00 | 1.021 | 1.028 | −10.6 / −9.4 W/m² |
| Thick | 0.75 | 0.00 | 1.067 | 1.125 | −10.6 / −7.5 W/m² |

`CocipGrid` gives a ratio of 1.071 for the thick case. The day-start EF is a small difference of warming and cooling, so its ratio is sensitive to the case chosen.

**Size on real weather.** We compared `tau_cirrus` from ERA5 at 238 hPa (about FL350), 12 UTC on two days, using levels from 50 hPa down ([script](repros/COCIP-01-era5.py)):

| Region | Date | Mean, whole column | Mean, default slab | Area losing more than 0.1 |
|---|---|---:|---:|---:|
| 20°S–20°N | 15 Jan 2019 | 0.372 | 0.291 | 14.7 % |
| 20°S–20°N | 15 Jul 2019 | 0.374 | 0.296 | 13.2 % |
| 30–60°N | 15 Jan 2019 | 0.022 | 0.022 | 0.0 % |
| 30–60°N | 15 Jul 2019 | 0.166 | 0.156 | 2.1 % |

**The loss is concentrated in the tropics and is almost zero for mid-latitude winter.**

**The area figures overstate the harm** (second AI check, 25 December 2026). At FL350 the tropical air is usually too warm for persistent contrails. On 15 January 2019, 14.7 % of the tropical area lost more than 0.1, but only 0.01 % both lost it and could hold a persistent contrail. The overlap peaks near FL390, at 3–4 %. Running `CocipGrid` on ERA5 gives this change in net EF:

| Weather | All latitudes | 20°S–20°N | 30–60°N |
|---|---:|---:|---:|
| 15 Jan 2019, changing in time | +0.19 % | +0.78 % | −0.004 % |
| 15 Jan 2019, 06 UTC held fixed | +0.30 % | +0.96 % | −0.009 % |
| 15 Jul 2019, 06 UTC held fixed | +0.06 % | +0.24 % | +0.06 % |

These weight every grid cell by area, not by air traffic. They are not a fleet estimate.

**Affected.** Anyone who passes weather with levels above the slab that is not dask-backed: after `.load()`, or opened with `xr.open_dataset` without `chunks` (second AI check, 25 December 2026). Data from `open_metdataset()`, `xr.open_mfdataset` or default `xr.open_zarr`, a precomputed `tau_cirrus`, or `compute_tau_cirrus_in_model_init=True` avoid it.

**Strongest reason we might be wrong.** A tutorial caveat says `tau_cirrus` is processed "on the smaller domain", so the order is deliberate, chosen to save memory. That note does not say the value changes. A user whose files stop near cruise level loses the same cirrus with or without the patch.

**Patch.** [COCIP-01.patch](patches/COCIP-01.patch) cuts longitude, latitude and time first, computes `tau_cirrus` on all levels, then cuts levels. This uses more memory than now.

## COCIP-02

**With contrail-contrail overlap on, `ef` receives only half the overlap effect, and RF scaling factors are lost.**

**Defect.** Each time step computes `ef` before the overlap correction replaces `rf_net`. The start of a step then uses corrected forcing and the end uses uncorrected forcing. Separately, the replacement never applies `rf_sw_enhancement_factor` or `rf_lw_enhancement_factor`.

**Where.** `cocip.py` lines 1196–1197 (overlap runs after `ef`), about 2800–2817 (`ef`) and 3056–3083 (replacement); `radiative_forcing.py` lines 1520–1603 (no factors). The overlap option dates from v0.45.0.

**Evidence.** EF is defined in the code as the mean of `rf_net × width` at the two ends of a step, times length and time. With overlap off, reported `ef` equals this value recomputed from the output. With overlap on, it does not.

| Six nearby flights | Reported change in EF | Change implied by reported `rf_net` |
|---|---:|---:|
| Night | −1.51 % | −3.03 % |
| Day | −4.10 % | −8.26 % |

Setting `rf_lw_enhancement_factor=1.5` with overlap on multiplies `rf_lw` by 1.000 instead of 1.5. In the upstream test fleet the overlap effect also doubles with the patch, from 2.0e8 to 4.0e8 J.

**Affected.** Fleet runs with `contrail_contrail_overlapping=True`, which is off by default and labelled experimental. The scaling part matters only with factors other than 1.

**Published overlap result.** The supplement of [Teoh et al. (2024)](https://acp.copernicus.org/articles/24/6071/2024/), section S4.3, post-processes waypoint outputs into net RF and does not use `ef`, so its 5 % overlap figure should not be affected (second AI check, 25 December 2026).

**Strongest reason we might be wrong.** The option is experimental and the authors may have accepted the lag. But the first and last contributions of each contrail never catch up, so it is not only a one-step delay.

**Patch.** [COCIP-02.patch](patches/COCIP-02.patch) corrects `ef` and the values derived from it, and applies the factors. **It changes one pinned upstream test value**, from 621500.1e8 to 621498.1e8 J. The forcing at contrail birth remains without overlap.

## COCIP-03

**`DryAdvection` widens plumes with the wind shear along their axis, not across it.**

**Defect.** The code unpacks `cos_a, sin_a = geo.azimuth_to_direction(...)`, but the function returns `(sin_a, cos_a)`. The function also gives an angle in longitude-latitude degrees, while wind shear in m/s needs the angle in metres.

**Where.** `pycontrails/models/dry_advection.py` line 437, since v0.46.0. `dry_advection.py` is just outside the audit scope; we include it because it reuses the CoCiP plume physics.

**Evidence.** For a plume pointing east, only north-south shear can widen it. `wind_shear_normal` is `dv/dz·cos a − du/dz·sin a`, which is `dv/dz` when `a = 0`. The model returns `−du/dz`.

| Plume direction, shear of 5 m/s per km | Normal/total shear, model | Expected | Width after 6 h, now | Patched |
|---|---:|---:|---:|---:|
| East, shear along the plume | −1.000 | 0.000 | 36.2 km | 5.2 km |
| East, shear across the plume | 0.000 | +1.000 | 5.2 km | 36.2 km |
| Northeast, eastward shear, 45°N | −0.817 | −0.707 | 29.9 km | 25.7 km |

**Affected.** `DryAdvection` with `azimuth`, `width` and `depth` set, which is its default. Pointwise runs, advected positions and CoCiP energy forcing are not affected. Neither is the APCEMM interface, which computes its own normal shear with the correct formula (second AI check, 25 December 2026). Default azimuth 0 (a north-south plume) in mainly westerly shear should be strongly narrowed.

**Strongest reason we might be wrong.** Upstream tests pin the current widths. They were recorded from the model output, not derived independently.

**Patch.** [COCIP-03.patch](patches/COCIP-03.patch) computes the angle from the azimuth directly. **It changes two pinned upstream test values**: 1018.5 to 763.6 m and 763.9 to 1026.3 m. The two nearly swap, as this defect predicts.

## COCIP-04

**`CocipGrid` still treats soot indices below 1e12 per kg as lean-burn engines; `Cocip` now uses 1e11.**

**Defect.** Commit `95319f30` (2 November 2026, v0.66.0) lowered the threshold in `cocip.py` only. The copy in `CocipGrid` was missed.

**Where.** `cocip_grid.py` line 1511 against `cocip.py` line 983.

**Evidence.** The 0.66.0 changelog says the change "prevents lean-burn vPM properties from being incorrectly assigned to rich-burn engines when using 100% SAF". In our test at 2e11, 5e11 and 9e11 per kg, `Cocip` uses rich-burn volatile particles and `CocipGrid` uses lean-burn ones. **That raises `CocipGrid` EF per metre by 63 %** in the test cell.

**Affected.** `CocipGrid` with `vpm_activation=True` (off by default) and a soot index between 1e11 and 1e12. The changelog puts the minimum for conventional engines near 1e12, at idle and descent, and calls the change immaterial for Jet A-1. Normal cruise is therefore not affected. **Treat this as a consistency fix** (second AI check, 25 December 2026).

**Strongest reason we might be wrong.** A separate grid threshold could be intended, but nothing says so.

**Patch.** [COCIP-04.patch](patches/COCIP-04.patch), one number.

## COCIP-05

**`CocipGrid` accepts wind-shear and sedimentation parameters per grid point but uses them only for the first step.**

**Defect.** `sedimentation_impact_factor` and `wind_shear_enhancement_exponent` given on the source are carried through every step. The step function then reads the global model parameters instead.

**Where.** `cocip_grid.py` lines 1736–1745 (reads `params`), against 1581–1602 (reads the point values) and 2395–2427 (carries them).

**Evidence.** The same value should give the same result whichever way it is supplied.

| Value | Change in EF, given per point | Change in EF, given as model parameter |
|---|---:|---:|
| `sedimentation_impact_factor` = 0.1 | −0.05 % | +12.71 % |
| `sedimentation_impact_factor` = 1.0 | +0.06 % | −13.85 % |
| `wind_shear_enhancement_exponent` = 0.3 | +1.13 % | −0.66 % |
| `wind_shear_enhancement_exponent` = 0.7 | −6.20 % | −2.19 % |

**Affected.** Ensemble studies that vary these by point would report far too little sensitivity to sedimentation. No warning is given. We do not know of anyone doing this.

**Strongest reason we might be wrong.** The per-point route is described only in a private function's docstring, and the public `CocipGrid.eval` docstring lists the allowed overrides without these two, so it may be unsupported (second AI check, 25 December 2026). In that case carrying the values is dead code and an error message would be a better fix.

**Patch.** [COCIP-05.patch](patches/COCIP-05.patch) reads the point value when present.

## COCIP-06

**`n_contrail_waypoints_at_night` does not count night.**

**Defect.** In `time_slice_statistics` the count filters on `is_at_t_end` instead of `is_night_time`. It duplicates the line above it.

**Where.** `pycontrails/models/cocip/output_formats.py` line 1011, since v0.45.0.

**Evidence.** The neighbouring percentage uses the right filter, so the two outputs disagree. In a window with 161 contrail waypoints, 145 at night, the function returns a count of 41 and a percentage of 90.1 %.

**Affected.** Only this diagnostic. No forcing changes.

**A related defect in the same function** (second AI check, 25 December 2026). Line 960 gives `thermo.rho_d` a pressure in hPa where it needs Pa. `mean_contrail_ice_water_path` is therefore 100 times too small. No patch is included here.

**Strongest reason we might be wrong.** None found.

**Patch.** [COCIP-06.patch](patches/COCIP-06.patch), one word.

## Examined and not counted

| Candidate | Why not |
|---|---|
| `percentage_cloud_contrail_overlap` looks inverted | Rejected. The first argument is contrail cover excluding cirrus overlap, so it is normally the smaller one |
| Squared shear enhancement in the dissipation rate | Deliberate (commit `e26a2283`) |
| Saturation, fall speed, habit weights, 2012 RF, wake vortex, solar geometry, near-pole advection, ice number, plume covariance | Consistent with derivation or with our memory of the published formulas |
| `new_ice_particle_number` omits the segment ratio in a small-loss branch | Practically never reached |
| Fleet `dt_integration` column grouped by waypoint without flight | Verbose diagnostic only; found by reading, not run |
| Overlap layers skip the top when 7000 m is not a multiple of `dz_overlap_m`; possible gap near 180° longitude | Non-default or experimental; found by reading, not run |
| `Cocip` with `vpm_activation=True` stops with a `TypeError` if `nvpm_ei_n` is a single number on the flight | Seen while writing a script. It fails loudly and arrays work; not investigated |
| Radiative heating compares heated plume air with unheated air below | Experimental option; a modelling judgement |
| `tau_cirrus` lacks the temperature correction of Sun (2001), which it cites | Unresolved. May follow the original Fortran |

**Not reached.** The 2025 RF coefficients and the radiative-heating coefficients were not compared with a source. We did not run real flight tracks or a fleet. The second check ran 300 invented straight tracks in ERA5 weather.

## Duplicate check

**The check is limited.** The changelog and git history at the pinned commit show no fix or description of these six. Four web searches aimed at the upstream issue tracker returned no matching report, but they returned almost no GitHub pages at all, and we could not query the tracker directly. The sibling audits [pycontrails-core](../pycontrails-core/FINDINGS.md) and [climaccf-openap](../climaccf-openap/FINDINGS.md) list different defects.

`CONTRIBUTING.md` has no rule on AI-assisted contributions. It asks for issues for bugs, and an issue before more involved changes. COCIP-01 and COCIP-02 would fall under the latter.

## How it was checked

- **Read:** the CoCiP, CocipGrid and physics modules named in the task, by eye. Parameter descriptions were skipped in part, as were a few dozen lines of `jet.py` and part of `dry_advection.py`.
- **Calculated:** every number in the synthetic tables comes from the six scripts, run on Python 3.13 with the commit installed. "Patched" values come from the same scripts after the patch. The upstream test totals in COCIP-02 come from the upstream test.
- **Real weather:** ERA5 temperature and cloud ice from the public [ARCO ERA5 archive](https://storage.googleapis.com/gcp-public-data-arco-era5/), two times only, thinned to 1°, with layer heights approximated from pressure.
- **Patches:** each applies alone with `git apply`, and all six apply together. Eight upstream test files (`test_cocip`, `test_cocip_grid`, `test_cocip_grid_parity`, `test_cocip_uncertainty`, `test_cocip_radiative_forcing`, `test_dry_advection`, `test_tau_cirrus`, `test_geo`) give 153 passed and 27 skipped before and after, **with the three pinned values changed as stated above**. The full upstream suite and type checks were not run.
- **From memory, not re-read in the first check:** the published CoCiP papers. The second check read the passages of Schumann (2012) on cirrus above the contrail and Teoh et al. (2024) on overlap.
- **Second AI check, 25 December 2026:** scripts, patches and tests rerun from a fresh clone; details in [VERIFY.md](VERIFY.md).
- **Unknown:** the effect on traffic-weighted contrail forcing, how many users load weather into memory, and whether the maintainers would agree.
