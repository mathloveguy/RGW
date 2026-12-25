# All six defects survive a second check, but one had already been reported upstream and two claims needed restating

25 December 2026. Second AI check of [FINDINGS.md](FINDINGS.md), made to try to refute it. It is not expert review. Nothing has been sent or posted.

**None of the six is refuted.** Each repro exits 1 on the pinned commit and 0 with its patch, in fresh clones and new virtual environments. **OPENAP-01 is not new:** it is [openap issue 73](https://github.com/junzis/openap/issues/73), opened 14 December 2026 and still open.

| ID | Verdict | What changed |
| --- | --- | --- |
| OPENAP-02 | Confirmed | Convention now read in the ICAO databank text; GTP20 effect run in the optimiser |
| ACCF-01 | Confirmed | Nothing |
| ACCF-02 | Confirmed with narrower claim | "Every hour becomes night" holds when the surface file has more steps; other mismatches behave differently |
| ACCF-03 | Confirmed with restated claim | All north-south derivatives flip sign, not one shear term; the patch leaves a curvature term out |
| ACCF-04 | Confirmed | The 32 % is not scripted; another flight gives 64 % to 0 % |
| OPENAP-01 | Confirmed, already reported | Marked as a duplicate; do not file |

## Per finding

### OPENAP-02: NOx metrics per kg N applied to NO2 (confirmed)

**Claim after checking.** In opentop 2.11 every `gwp*` and `gtp*` objective weights NOx 3.28 times too heavily.

| Attempt to refute | Result |
| --- | --- |
| The coefficients are from another source, with another unit | All 24 equal Table 5 of [Lee et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC7468346). The code comment names other papers, but the earlier values in the 2022 history (637, 216, 122) are the paper's Table F.1a |
| The NOx metrics are per kg NO2 | No. Table 5's CO2-equivalents imply 1.43 Tg of NOx. Table 1 gives 15.14 g/kg fuel, so 4.95 Tg as NO2. 1.43 Tg N is 4.71 Tg NO2; 1.43 Tg NO2 would be 3.5 times too little. Sensitivities are per Tg(N) |
| OpenAP returns nitrogen | No. It interpolates ICAO databank indices, defined as NO "calculated as if" NO2 ([EASA introduction, definitions](https://www.easa.europa.eu/en/downloads/45576/en)) |
| Something converts it later | No. `_calc_emission` passes `emission.nox` straight to `obj_climate` |

**Optimiser runs** (`Cruise`, `m0=0.85`, released then corrected weight; all finished solves report success):

| Case | Released | Corrected |
| --- | --- | --- |
| A320 Amsterdam-Madrid, fuel only | FL402, 4,542 kg | (same) |
| A320, `gwp20` | FL372, 4,628 kg | FL380, 4,586 kg |
| A320, `gwp100` | FL386, 4,565 kg | FL396, 4,546 kg |
| A320, `gtp20` | FL150-274, 10,271 kg | FL401-408, 4,571 kg |
| B77W London-New York, fuel only | FL389, 67,743 kg | (same) |
| B77W, `gwp20` | FL375, 68,664 kg | FL380, 68,314 kg |
| B77W, `gwp100` | FL385, 68,066 kg | FL388, 67,809 kg |
| B77W, `gtp20` | not finished within the 25-minute limit on the whole script | not run |

**Consequence, conservatively.** For GWP the route changes are small (0.4-1 % of fuel). The reported CO2-equivalent changes much more. For GTP20 the released result is unusable, at least in the A320 case. Affected are users of these six objectives; we found no evidence of operational use.

**Residual doubt.** Table 5 does not print the NOx unit, and its implied 14.4 g NO2/kg is 5 % below Table 1. The ICAO definition was read in EASA's text, not in Annex 16.

### ACCF-01: percent read as fraction (confirmed)

The documentation's input table gives `r` in [%], so the input in the repro is what users are told to supply. The only conversion is `if np.max(A) > 100` (`weather_store.py:278`). `quantify_climaccf.py` reproduces 99.4 % flagged against 0.0 %, merged aCCF × 13.2, and 51/18/1 % of random boxes. pycontrails converts `%` itself, so its users are reached only if the unit label is missing. **Residual doubt:** how many real inputs have no value above 100 %. Continental multi-time files nearly always have one. The patch's threshold of 5 for unlabelled data is a heuristic, and a fraction wrongly labelled `%` would now be divided.

### ACCF-02: other time steps in the surface file (confirmed, narrower)

No documentation says the two files must share a time axis, and OLR is matched by time stamp. Run with levels at 09 and 12 UTC:

| Surface times | Solar radiation used | OLR |
| --- | --- | --- |
| 09, 10, 11, 12 | zero: all night, silently | correct |
| 10, 13 | 10 for 09, 13 for 12, silently | zero, silently |
| 09 | copied to both, silently | zero at 12 |
| 09, 12 for levels 09, 10, 11, 12 | `IndexError` | |

Through pycontrails, hourly radiation with 3-hourly levels gives 0 % day-time on a grid and along a flight. The shipped-sample figures (95 % to 0 %, contrail × 1.90, merged × 1.48) reproduce. **Residual doubt:** how often users mix time axes; the common ERA5 download uses one. pycontrails [issue 289](https://github.com/contrailcirrus/pycontrails/issues/289) may be related, unverified.

### ACCF-03: potential vorticity from winds (confirmed, restated)

Isobaric PV is −g[(f + ζ)∂θ/∂p − (∂v/∂p)(∂θ/∂x) + (∂u/∂p)(∂θ/∂y)], with ζ = ∂v/∂x − ∂u/∂y + u·tan φ/a. MetPy 1.6.3 implements this without the last term when `dx`, `dy` are passed. With ascending latitude, CLIMaCCF's `dy` is negative, so ∂u/∂y **and** ∂θ/∂y flip. The code would be right for descending latitudes; `WeatherStore` flips them to ascending.

**Independent real sample.** ERA5 at 250 hPa, 15 January 2020 12 UTC, 24-72° N, all longitudes, 0.5°, from `gs://weatherbench2` (`1959-2023_01_10-full_37-1h-0p25deg-chunk-1.zarr`):

| Derivation | Correlation with ERA5 PV | RMSE, PVU |
| --- | ---: | ---: |
| Released | 0.61 | 2.17 |
| Patched | 0.98 | 0.57 |
| Our own formula, with curvature term | 0.98 | 0.54 |

Patched and own formula differ by 0.14 PVU RMSE. On the shipped sample, 0.72 to 0.99 and 2.12 to 0.41 reproduce. The patched ensemble and single-forecast functions agree on a synthetic field. **Residual doubt:** small effect on the merged aCCF (−4 % to +2 % at the 1st and 99th percentiles).

### ACCF-04: humidity divided in place (confirmed)

On a flight from 39° to 55° N, 11 June 2018, persistent-contrail waypoints go from 64 % to 0 % at the second and third model built from one in-memory `met`, and the mean merged aCCF halves. With dask-backed data all three models agree. pyNEATS commit [47f4b4e](https://github.com/eurocontrol-asu/PyNeats/commit/47f4b4e) describes the same division. **Residual doubt:** how many users load weather into memory before building more than one model.

### OPENAP-01: longwave term without optical depth (confirmed, already reported)

`rf_net` at optical depth 0 returns 108 W/m² for OLR 240 W/m² and 220 K; no reading of "net contrail forcing" allows that. The code cites no paper. Its constants match the sphere constants in pycontrails' implementation of Schumann et al. (2012), whose longwave term carries the missing factor. The patched values agree with that implementation. No internal OpenAP or opentop caller of `rf_net` was found. **Residual doubt:** the 2012 paper itself was not reachable.

## Tests, both states

| Suite | Released | Patched |
| --- | --- | --- |
| CLIMaCCF `test/test_main.py` | 1 passed | 1 passed; all 11 output variables identical |
| pycontrails `tests/unit/test_accf.py` | 6 passed | 6 passed |
| openap `tests` (with jax) | 199 passed, 2 failed, 1 skipped | 199 passed, 2 failed, 1 skipped |
| opentop `tests` | 523 passed, 58 skipped | 523 passed, 58 skipped |

The two openap failures are in `test_optional_plotting.py` in both states. No existing test detects any of the six. The repros test what they claim; OPENAP-02's compares one coefficient with 114 × 14.007/46.0055, so it restates the unit assumption and cannot test it.

## Upstream state

`git fetch` on 25 December 2026 showed no commit after any pinned one. No duplicate was found for OPENAP-02, ACCF-01, ACCF-03 or ACCF-04, and none certain for ACCF-02. Read as web pages: the open issues of openap and openap-top, closed opentop issue titles, both CLIMaCCF issues and its two pull requests, pycontrails searches for "ACCF" and "relative_humidity", and pull-request titles of openap (first page) and opentop. This is not a full search of either tracker.

## What was changed

[FINDINGS.md](FINDINGS.md): title, date, ACCF-02 and ACCF-03 wording, the GTP20 sentence, the OPENAP-01 duplicate, test and duplicate-check statements. [USE.md](USE.md): date and one note. Patches and repros are unchanged. Issue drafts are in the untracked `workspace/claude/contrails-drafts/` (ACCF-01 to 04, OPENAP-01 as a comment for issue 73, OPENAP-02).

## How it was checked

**Read in full:** the functions and files named above, the six patches and repros. **Read in part:** Lee et al. 2021 (Tables 1 and 5, F.1a, the NOx sensitivity passages), the EASA databank introduction (definitions). **Run:** repros, both quantify scripts, the tests above, the optimiser cases, the pycontrails flight cases, the time-axis cases and the PV comparison; the last four used scratch scripts that are not kept. **From web-page summaries:** the issue and pull-request lists. **Not reachable:** Schumann et al. 2012. **Unknown:** how many users or publications relied on an affected path. No avoided emissions follow from any of this.
