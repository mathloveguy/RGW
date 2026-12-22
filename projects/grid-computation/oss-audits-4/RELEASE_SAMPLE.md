# Do batch 4 findings outside the triage list hold in released software? A random sample

21 December 2026 · Release check of 8 of the 36 batch 4 reproductions outside the [twelve triage candidates](RELEASE_CHECK.md)

**All 8 sampled findings reproduce on the current PyPI release of their package, and all 8 fixes make their checks pass on copies of those releases.** [`release_check.py sample`](release_check.py) drew the 8 scripts at random with seed 20261221, the seed used for [batch 3's sample](../oss-audits-3/RELEASE_SAMPLE.md). Treating the draw as random, between 63.1% and 100% of the 36 scripts behave as recorded on the current releases (exact binomial 95% interval). Eight draws give a wide interval. That is a statement about reproduction. It does not establish that each behaviour is a defect, that it is unreported or how much it matters.

## Results

Each package was installed from PyPI into a clean Python 3.12 environment, which resolved NumPy 2.5.5 and pandas 3.1.2. Batch 4 scripts exit 1 when the recorded behaviour is present. Every exit 1 below was read to confirm that it came from the recorded check. Scripts were run with `python -I` from an empty directory. GRIDPATH-01, GRIDEM-02 and ANDES-02 take a repository path; they were given `/nonexistent` so that the installed release loads.

| Case | Release (published) | How run | Result on the release |
|---|---|---|---|
| PYMRIO-01 | pymrio 0.8.0 (15 Dec 2026) | Unchanged | Aggregating to one global region gives `D_imp_reg` = `D_exp_reg` = [509,616,409.14, 242,120,931.91] against [0, 0]. Two-region aggregation inflates `D_imp_reg` 1.77–3.58 times. |
| PYMRIO-02 | pymrio 0.8.0 | Unchanged | `x = [[20.0], [-0.0]]` gives NaN in `calc_A`, −inf and NaN in `calc_B`, and NaN in `calc_G`. |
| EEW-02 | eeweather 0.3.30 (20 May 2025) | `release_check.py eew02`, see below | A station with 9/10 coverage at `min_fraction_coverage=0.9`, and one with 10/10 at 1.0, are both rejected. |
| GSEE-02 | gsee 0.4.0 (26 Aug 2026) | Unchanged | `AttributeError: 'float' object has no attribute 'clip'` for a float input with raw efficiency 1.1291. |
| GRIDPATH-01 | gridpath 2026.15.0 (14 Dec 2026) | Path argument | `hyb_stor_adj` is None against [0.9, 0.9, 0.9, 0.9]. |
| GRIDEM-02 | gridemissions 0.1.10 (7 Jul 2024) | Path argument | `ValueError: operands could not be broadcast together with shapes (2,0) (2,)`. |
| ANDES-02 | andes 2.0.0 (12 Mar 2026) | Path argument | `Bp[0,0]` is −5.0 against −10.0 for `method='fdbx'`. |
| THERMO-02 | thermo 0.6.1 (13 Jul 2026) | Unchanged | Spurious `NotBoundedError: Between phases` for a one-sided bound. |

Four of the 8 silently change a result: PYMRIO-01, PYMRIO-02, EEW-02 and ANDES-02. GRIDPATH-01 returns None instead of the adjustment. GSEE-02, GRIDEM-02 and THERMO-02 raise errors.

**EEW-02 runs on older code.** The audit's code, `eeweather/sources/matching.py`, came from a redesign that, per the audit, was merged upstream. No release contains it: 0.3.30, the latest, has no `eeweather.sources`. The release's `eeweather/ranking.py:401` returns `fraction_coverage > min_fraction_coverage`, the same strict comparison. `release_check.py eew02` runs the audit's two boundary cases against the release's `select_station`, with the station loader and `ISDStation` replaced by stubs. It exits 1 on the release. On a copy with `>` changed to `>=` at line 401 it exits 0.

**Premise checks.** Reproduction alone does not show intent. For four cases the release itself points to the intended behaviour:
- **GSEE-02.** The `panel_relative_efficiency` docstring says "All parameters can be either float or pandas.Series".
- **ANDES-02.** `build_Bp` rejects any method outside `'fdpf'`, `'fdbx'` and `'dcpf'` at line 319, so the `'fdxb'` test at line 333 can never be true.
- **THERMO-02.** `flash_utils.py:2812` tests `max_bound is not None` twice.
- **PYMRIO-02.** `iomath.py` lines 171, 212 and 298 set `recix[recix == np.inf] = 0`, which clears +inf but not −inf.

The release does not document `min_fraction_coverage` in `select_station`. The docstring the audit cites belongs to the unreleased redesign. The other three cases rest on the earlier audit's reading.

## Fixes on the releases

The batch 4 patches for the seven other cases were applied to copies of the installed releases with [`../oss-audits-3/top25_patch_check.py`](../oss-audits-3/top25_patch_check.py), which accepts any `.patch` path:

    python ../oss-audits-3/top25_patch_check.py emissions-lca/patches/PYMRIO-01.patch SITE_PACKAGES OUTDIR

Each patch changes one source file and adds one test file. The test hunks were skipped because the wheels ship no tests. All seven source hunks applied without offset or fuzz. With `PYTHONPATH` set to the patched copy, each package was confirmed to load from that copy. All seven repros then exit 0:
- **PYMRIO-01.** `D_imp_reg` and `D_exp_reg` are [0, 0].
- **PYMRIO-02.** `calc_A`, `calc_B` and `calc_G` are finite.
- **GSEE-02.** The efficiency is 1.0000.
- **THERMO-02.** The solve gives V = 0.25000000.
- **GRIDPATH-01.** `hyb_stor_adj` is [0.9, 0.9, 0.9, 0.9].
- **GRIDEM-02.** `check_generation_by_source('A')` returns True.
- **ANDES-02.** `Bp[0,0]` is −10.0.

With EEW-02's one-character change, all 8 sampled fixes make their checks pass on the releases. This shows only that each fix removes the recorded behaviour. It does not show that the fix is complete or free of side effects.

**Incidental finding.** eeweather 0.3.30 imports `pytz` (in `access_api.py`, `cache.py` and `stations.py`) and `attrs` (in `access_api.py`), but its metadata declares neither. `import eeweather` fails in a clean environment until both are installed.

## Limits

- **Coverage.** The sample covers 8 of 36 scripts in 7 packages. The interval treats the sample as random draws from those 36. It says nothing about cases outside the sampled behaviour.
- **Fix tests.** The fixes were tested only by the sampled scripts. EEW-02's fix is a one-character edit to the release, not the audit's patch, which targets unreleased code.
- **Not checked.** No bundled test suite was run. Upstream issues, development branches and contribution rules were not readable from this session.

Reproduce: `python release_check.py sample` prints the draw. With eeweather 0.3.30 (plus `pytz` and `attrs`) installed, `python release_check.py eew02` runs the EEW-02 check. The other seven scripts run as shown above.
