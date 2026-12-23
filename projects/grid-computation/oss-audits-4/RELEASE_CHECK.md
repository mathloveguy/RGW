# Do batch 4's twelve triage candidates hold in released software?

21 December 2026 · Release check of the [twelve batch 4 cases](../oss-audits-3/OWNER_TRIAGE_PACK.md#batch-4-oss-audits-4-top-12-permissive-winners) ranked for owner triage

**Eleven of the twelve reproduce on the current PyPI release of their package. The twelfth, OGE-01, has no PyPI release, so it was not checked.** Every case that ran gave the same numbers as the audit's pinned development commit. Two findings change how cases should be reported:

- **FLUIDS-02 is a convention dispute, not a slip.** The release's formula, docstring, doctests and unit tests all agree with the code.
- **TEASER-01 affects only a reported total.** The Modelica models are unaffected.

Checking that a result reproduces is not maintainer review. It does not establish novelty, and it says nothing about adoption or emissions.

## Results

Each package was installed from PyPI into a clean environment (Python 3.12; 3.13 for PUDL). Batch 4 scripts exit 1 when the recorded behaviour is present. Every exit 1 below was read to confirm it came from the recorded check.

| Case | Release (published) | How run | Result on the release |
|---|---|---|---|
| BIOSTEAM-01 | biosteam 2.56.2 (20 Dec 2026) | Unchanged | Steam-turbine HPS duty 1,272.38 kJ/hr against 4,580,571.17 (3,600.00×). Cost $0.012544/hr against about $45.16. |
| BIOSTEAM-02 | biosteam 2.56.2 | Unchanged | Work rises 100× for a 10× flow. Outlet 6,159.38 K against 986.18 K. |
| ELZ-02 | electrolyzer 0.2.1 (27 Feb 2026) | Options path adapted, see below | PEM `d_eol` 0.203017 V at dt = 1 s, 61.879974 V at 60 s and 0.003113 V at 3,600 s. Alkaline stacks raise `AttributeError` (`n`). |
| ELZ-03 | electrolyzer 0.2.1 | Unchanged | Ten replacements of a 10-year stack over 25 years, against two. |
| THERMO-01 | thermo 0.6.1 (13 Jul 2026), fluids 1.3.1 | Unchanged | Argon ∫Cp/T dT 128 against 9.6446. CO −46.6%. Benzene 300→301 K gives 0, and `Chemical('benzene').Sm` changes by 0.000001 J/mol/K over that kelvin, against 0.4523 J/mol/K from quadrature. |
| FLUIDS-01 | fluids 1.3.1 (23 Jun 2026) | Unchanged | SIA weir flow +81.68% at the doctest point, +122.89% and +214.24% at the other two, against Rehbock and Ackers. |
| FLUIDS-02 | fluids 1.3.1 | Unchanged | At an 18 °C base, CDD(−10 °C) = 28 and HDD(+35 °C) = 17. See the scope note. |
| OGE-01 | none on PyPI | Not run | `open-grid-emissions`, `oge` and `open_grid_emissions` all return 404. Git tags could not be read from this session. |
| SIL-01 | silicone 1.3.0 (19 Oct 2022) with pandas 2.3.3 | Unchanged | Positive-only database: the 2050 net-zero row is dropped silently. Negative-only: `ValueError`. With current pandas the release fails earlier, see below. |
| PUDL-01 | catalystcoop.pudl 2025.12.1 (13 Dec 2025) | Release function run alone, see below | Annual cooling-water rates are 448.831169× one conversion. Monthly rates are converted once, as intended. |
| GRIDPATH-02 | gridpath 2026.15.0 (14 Dec 2026) | Installed package, not a clone | Total ramp 130.0 against 70.0 MW, so a feasible schedule fails the 100 MW limit. |
| TEASER-01 | teaser 1.3.1 (11 Dec 2025) | Unchanged | `sum_heat_load` reaches 2.00× after one recalculation and 3.00× after two. A single `Project.calc_all_buildings()` call after `add_residential` doubles it. |

**How the three adapted cases were run.** [`release_check.py`](release_check.py) holds the helpers:

- **ELZ-02.** The script reads its options from the audit's `/tmp` clone. The adapted copy takes the path as an argument and changes nothing else. It was run against `tests/inputs/test_modeling_options.yaml` from the 0.2.1 sdist, and two other option files shipped in the sdist give the same numbers.
- **PUDL-01.** The release requires GDAL 3.12.0, which is not available here, so it does not install. The repro's dependency stubs do not cover the release's imports; it stops at `pytz` and then at `mlflow`. The helper therefore runs only the release's cooling-system function, taken from the wheel, with its pudl helpers replaced by identities or a date builder. It exits 1 on the release file. It exits 0 once the second `*= cfs_in_gpm` statement (lines 1335–1337) is removed.

**Premise checks.**

| Case | What the release itself says |
|---|---|
| BIOSTEAM-01 | `add_heat_utility` documents `unit_duty` in kJ/hr, while `_set_power` passes `power_utility.consumption`, which `PowerUtility` documents in kW. |
| ELZ-02 | `calc_mass_flow_rate` documents kg/s and does not depend on `dt`, so dividing by `dt` has no basis. |
| GRIDPATH-02 | `GenHydroWater_Ramp_Up_MW` is bounded below by the MW difference between consecutive timepoints. The limit parameter is named `total_ramp_up_limit_mw`. The effect appears only when timepoints are not one hour long. |
| PUDL-01 | The function's own comment says all 2008–2012 flows are cubic feet per second. The same columns are then multiplied again by a second, broader mask. |

**Scope notes.**

- **FLUIDS-02.** `heating_degree_days` documents and computes max(T − T_base, 0), and its doctests and the release's unit tests encode that.
  - The conventional definition counts heating degrees below the base, and the docstring cites Wikipedia's "Heating degree day" article. That article was not reread here.
  - The stored patch swaps the formulas, docstrings, doctests and tests. It would change the result of every existing call.
  - This should be raised with the maintainer as a question about the convention, not submitted as a fix.
- **TEASER-01.** `Building.sum_heat_load` feeds the model report's "Calculated Heat Load". The AixLib zone records use each zone's own `heat_load`, which is computed correctly. Exported Modelica models are therefore unaffected.
- **SIL-01.** silicone 1.3.0 does not cap pandas. Under pandas 3.1.2, `TimeDepRatio` raises the "sign not seen" `ValueError` even for a positive-only database and a positive target with no zeros (`release_check.py silicone-pandas`). Under pandas 2.3.3 the same input works.
  - This is consistent with copy-on-write: the release assigns ratios with chained indexing (`scaling["pos"][year] = …`), which pandas 3 never writes back.
  - The [22 December review](../oss-audits-3/TRIAGE_REVIEW.md) found the same pattern in silicone's source and lists it as SIL-03, with a patch.

## Fixes on the releases

The source hunks of each case's patch were applied to a copy of the installed release with [`../oss-audits-3/top25_patch_check.py`](../oss-audits-3/top25_patch_check.py), passing the patch file as the case. Its test hunks were skipped. **All 11 fixes make their repro exit 0 on the release copy.** For PUDL-01, the patched release file went through the same `release_check.py pudl01` harness.

- No case needed hand-porting.
- BIOSTEAM-01 and BIOSTEAM-02 apply once `compressor.py`, which has CRLF line endings, is converted to LF.
- SIL-01 and PUDL-01 apply at a line offset.
- ELZ-02's fix also removes the alkaline `AttributeError`.

FLUIDS-02's patch passes too, but that only shows the swap does what it says. Whether the convention should change is still the maintainers' call. These runs test each fix against its own repro, not the rest of the package.

## Limits

Twelve cases in nine repositories were selected and eleven were run. They are a ranked selection, not a random sample, so nothing here estimates the share of the other 36 that persist.

Upstream issues, development branches and contribution rules could not be read from this session, so a fix made after the pinned commits would not have been seen. Patches were tested only against their own repros on release copies (see above); no bundled test suite was run.

PUDL's PyPI release is a year older than the audited commit. PUDL is mainly distributed as data products, which were not examined.

**Rerun, 23 December 2026.** A separate AI session reinstalled the same versions on Python 3.12 and ran nine cases: BIOSTEAM-01, BIOSTEAM-02, ELZ-03, THERMO-01, FLUIDS-01, FLUIDS-02, SIL-01, GRIDPATH-02 and TEASER-01. All gave the recorded numbers.

Reproduce: create a clean environment per package and install one pinned line: `biosteam==2.56.2`; `electrolyzer==0.2.1`; `thermo==0.6.1 fluids==1.3.1 scipy`; `silicone==1.3.0 "pandas<3"`; `gridpath==2026.15.0`; `teaser==1.3.1`. For PUDL, download the 2025.12.1 wheel and run `release_check.py pudl01` with numpy and pandas installed. Run each repro from an empty directory. GRIDPATH-02 takes a path that does not exist, so the installed package is used, and ELZ-02 takes the adapted copy described above.
