# Do batch 3 findings hold in released software? A random sample

21 December 2026 · Release check of 14 of the [175 batch 3 reproductions](README.md)

**All 14 sampled findings reproduce on the current PyPI release of their package.** Checking every case was out of reach, so [`release_sample.py`](release_sample.py) drew 14 scripts at random with seed 20261221. Treating the draw as random, the share of the 175 scripts that behave as recorded on the current releases is 76.8–100% (exact binomial 95% interval). That is a statement about reproduction. It does not establish that each behaviour is a defect, that it is unreported or how much it matters.

## Results

Each package was installed from PyPI into a clean Python 3.12 environment. Batch 3 scripts exit 1 when the recorded behaviour is present. Every exit 1 below was read to confirm that it came from the recorded check, not an unrelated error.

| Case | Release (published) | How run | Result on the release |
|---|---|---|---|
| TSAM-02 | tsam 4.2.0 (18 Dec 2026) | Unchanged | Weighted representative mean 41.0794 against an original mean of 35.3846 (+16.09%), while the reported rescaling deviation is 0.0000%. |
| BVF-01 | bifacialvf 0.2.0 (22 Jun 2026) | Unchanged | The TMY3 sunset hour is shifted to 20:44, after the 19:32 sunset, at −11.59° apparent elevation. |
| BVF-05 | bifacialvf 0.2.0 | Unchanged | `rowSpacing` deviates from true solar time at 8–11 h (−11.34% at 10 h). The release contains `tst = 8.877  ##DLL Forced value`. |
| PVAN-01 | pvanalytics 0.2.2 (27 Nov 2024) | Unchanged | `clipping`, documented as a Series, raises "truth value of a Series is ambiguous" at `clipping or False`. |
| OCHRE-04 | ochre-nrel 0.9.2 (1 Dec 2025) | Unchanged | Two-speed cooling starts in stage 2 instead of stage 1 in Time, Time2 and Setpoint control. |
| PP-08 | pandapower 3.5.6 (7 Oct 2026) and 3.3.3 | Constructors adapted by `release_sample.py --adapt` | The Ward equivalent of a passive external network carries 0.917 MW and 3.616 Mvar of injections that should be zero. At 1.10 pu it differs from the full network by 0.933 MW and −3.573 Mvar. |
| FINE-09 | fine 2.7.1 (24 Aug 2026) | Lowercase alias, see below | Invest ETL for 2025 is 234.733 against 177.687, the same value as for 2026. |
| LINOPY-04 | linopy 0.10.1 (21 Oct 2026) | Unchanged | Persistent in-place updates ignore scaling: a coefficient of 0.025 against 2.5, and objective values off by the scale factors. |
| FLORIS-07 | floris 4.7 (13 Oct 2026) | Unchanged | `UnboundLocalError` for `Ny` with a 2D yaw subset and heterogeneous inflow. |
| POWERSIMDATA-01 | powersimdata 0.5.5 (10 Dec 2022) | pandas 2.2.3, NumPy 1.26.4, SciPy 1.13.1 | Temporal curtailment 150.0% against 66.7%. With current pandas, NumPy and SciPy the script fails earlier for unrelated reasons; the release pins none of them. |
| OPENOA-02 | openoa 3.3.1 (18 Dec 2026) | Unchanged | Five negative-power rows are flagged by the range check but not in `flag_final`. |
| WPL-02 | windpowerlib 0.2.2 (20 Feb 2024) | Unchanged | The smoothed wind farm power curve depends on turbine order, by up to 191,960 W. |
| DEMAND-03 | oemof.demand 0.2.3a3 (20 Oct 2026; only pre-releases exist) | Path argument pointing nowhere, so the installed package loads | `KeyError` at −25, −21, 40.5 and 45 °C. |
| IXMP4-01 | ixmp4 0.17.0 (16 Oct 2026) | Path argument pointing at the installed package | NaN from `float`, `np.float64` and `np.float32` stays a float NaN. The source comment says NaN should become None. |

Eleven of the 14 silently change a result. PVAN-01, FLORIS-07 and DEMAND-03 raise errors.

**Premise checks.** Reproduction alone does not show intent. For four cases the release itself states the intended behaviour: the pvanalytics docstring, the bifacialvf debug comment, the ixmp4 source comment, and the zero injections of a Ward equivalent of a passive network. The other ten rest on the earlier audit's reading.

**Incidental finding.** The fine 2.7.1 wheel installs its package as `FINE`, while its own modules import `fine`. On a case-sensitive file system, such as Linux, `import FINE` and `import fine` both fail. A symbolic link named `fine` was used to run FINE-09.

## Fixes on the releases

21 December 2026 · Each sampled case's patch was applied to a copy of the installed release with [`top25_patch_check.py`](top25_patch_check.py) (test hunks skipped, CRLF files converted to LF), and the repro was rerun with `PYTHONPATH` set to the copy. Each package was confirmed to load from the copy. DEMAND-03 again received a path pointing nowhere. IXMP4-01 received the copy's path.

**11 of the 14 patches apply, and all 11 repros then exit 0:**
- **Applied unchanged:** TSAM-02, BVF-01, BVF-05, PVAN-01, FLORIS-07, POWERSIMDATA-01, OPENOA-02, WPL-02 and IXMP4-01.
- **Applied after conversion or at an offset:** FINE-09 after CRLF → LF and at an offset; DEMAND-03 at an offset.

Results:
- **TSAM-02.** The rescaled representative mean equals the unpadded original mean.
- **FINE-09.** Invest ETL for 2025 is 177.686918, as expected.
- **WPL-02.** The power curve no longer depends on turbine order: the difference is 0.00 W.
- **DEMAND-03.** −25, −21, 40.5 and 45 °C fall cleanly into the boundary intervals.

**Hand-ported.** Two patches fail on context but port directly. Both ports are kept in `top25_patch_check.py`'s `PORTS`.
- **PP-08.** pandapower 3.5.6 has the same three expressions at a different indentation. The adapted repro then exits 0. The Ward and extended-Ward injections on the passive external network are 0, and the full and equivalent networks agree at 1.10 pu.
- **OCHRE-04.** ochre-nrel 0.9.2 has the same code in single quotes. The repro then exits 0: all three control modes start in stage 1.

**Not tested: LINOPY-04.** Three of its four hunks apply to linopy 0.10.1. The patch imports `_non_unit` from `linopy.persistent.snapshot`, which exists only on the development branch, so the copy fails to import.

## Limits

The sample covers 14 of 175 scripts in 13 repositories. Upstream issues, development branches and contribution rules were not readable from this session. No bundled test suite was run against any patch; fixes were checked only with the cases' own repros. The interval treats the sample as random draws from the batch and says nothing about cases outside the sampled behaviour.

Reproduce: `python release_sample.py --adapt DIR` prints the sample and writes the adapted PP-08 script; each package's setup is listed above.
