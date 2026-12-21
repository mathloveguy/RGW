# Do the batch 2 findings hold in released software?

21 December 2026 · Release check of the [15 reproductions in five libraries](README.md)

**All 15 reproduce on the current PyPI releases, LINOPY-03 only under an opt-in mode.** Ten earlier scripts run unchanged and print their recorded result. Five need the current release's API; [`release_check_adapted.py`](release_check_adapted.py) covers them. Checking reach changes the order of priority. Nine cases can silently change model results under documented use. Six are crashes or have narrow reach. No batch 2 report has been submitted.

## Checks on released packages

Each library was installed from PyPI into a clean Python 3.12 environment with `highspy`. All releases predate the audit of 20 December 2026 except tespy, published the same day.

| Release | Published | Cases | How run | Result |
|---|---|---|---|---|
| linopy 0.10.1 | 21 Oct 2026 | LINOPY-01, -02, -03 | Adapted: dense mode only; LINOPY-03 under both semantics | LINOPY-01: dual objective 0.0001 against primal 10. LINOPY-02: window constants [15, 30, 45, 45] and an infeasible model where [NaN, NaN, 45, 45] and an optimum of 30 are expected. LINOPY-03: dual equals primal (23) under the default legacy semantics; `dualize()` raises the auxiliary-coordinate error under opt-in v1 semantics. |
| tespy 0.12.3.post1 | 20 Dec 2026 | TESPY-01 | Unchanged | As recorded. Case A does not converge. Cases B and C converge despite the wrong Jacobian entries (0.0 against −83,933.5, and −85,767.3 against −87,735.6). |
| calliope 0.7.0 | 1 Sep 2026 | CALLIOPE-01, -03 | Unchanged | As recorded. |
| calliope 0.7.0 | 1 Sep 2026 | CALLIOPE-02, -04 | Adapted: bundled time-clustering example, because the earlier scripts read a test model from a local clone | CALLIOPE-04: `verbose_strings()` raises on the int64 `clusters` coordinate. CALLIOPE-02: a non-cyclic battery set to start half full has 3,025.739 kWh capacity. Inter-cluster storage on the first day is 0.5000 instead of 1,512.870, and one representative day's storage reads 1,512.87 after its first hour. The recurring offset on later days reusing that cluster was not traced in this example. |
| rdtools 3.2.1 | 8 Jul 2026 | RDTOOLS-01, -02, -03 | Unchanged | As recorded. |
| floris 4.7 | 13 Oct 2026 | FLORIS-01, -02, -03, -04 | Unchanged | As recorded. |

## Scope notes

**LINOPY-02.** The release docstring of `rolling()` says the default `min_periods=None` equals the window size, with shorter windows becoming NA. The implementation ignores `min_periods` whether given or not. The earlier patch enforces only an explicit value, to keep an upstream test that expects partial startup windows by default. A report should raise the conflicting default instead of settling it silently.

**LINOPY-03.** In 0.10.1 the default semantics is legacy, marked deprecated. The crash appears only after `linopy.options["semantics"] = "v1"`. It matters when v1 becomes the default.

**TESPY-01.** A wrong Jacobian entry affects Newton convergence, not a converged solution whose residuals are correct. Only Case A, with the first cooling-water inlet flow free and the second fixed, fails to solve. Case B leaves a zero entry and Case C omits a reference factor; both still converge. Treat this as a solve failure in one configuration, not a wrong result.

**FLORIS-01.** The solver passes one thrust coefficient per turbine (`Cts[:, :, None, None]`), so the reduction over axis 3 does nothing and no clamp is applied. That matters only for thrust coefficients between 0.96, where the clamp would start, and 1. Among the four bundled turbines, only NREL 5MW reaches that range. Its table gives 1.132 at 3 m/s, 0.999 at 4 m/s and 0.918 at 5 m/s, so linear interpolation puts it there between about 4.0 and 4.5 m/s. The −40.11% figure is a wake deficit at Ct 0.99, not an energy effect. The defect is real but practically narrow. It is in the `turbopark` model; `turboparkgauss` clamps element-wise.

**FLORIS-04.** The helper has no internal callers, so only external code calling it fails, and it fails loudly.

**CALLIOPE-04.** Standard solves are unaffected; only the optional readable-name export fails.

**Limits.** Upstream issues, pull requests and contribution rules were not readable from this session, so the earlier duplicate searches of 20 December were not repeated. The bundled tests were not run against any patch; fixes were checked only with the cases' own scripts (see [Fixes on the releases](#fixes-on-the-releases)). A release reproduction shows that installed versions behave this way, not that maintainers regard it as a defect.

## Fixes on the releases

21 December 2026 · Each of the 15 patches was applied to a copy of the installed release with [`../oss-audits-3/top25_patch_check.py`](../oss-audits-3/top25_patch_check.py), skipping test hunks, and the case was rerun with `PYTHONPATH` set to the copy. **All 15 fixes remove the recorded behaviour on the releases.**

| Cases | How applied | Check | Result |
|---|---|---|---|
| CALLIOPE-01, -03; FLORIS-01 to -04; RDTOOLS-01 to -03; TESPY-01 | Patch applies unchanged | Earlier script with `--verify-fix` | All ten print `RESULT: FIX VERIFIED` and exit 0. As a control, `--verify-fix` against the unpatched releases exits 1 for all ten. |
| CALLIOPE-04 | Patch applies at an offset | `release_check_adapted.py calliope` | `verbose_strings()` no longer raises. |
| CALLIOPE-02 | Patch applies unchanged | Same | The non-cyclic battery's first-day inter-cluster storage is 2,734.7205 kWh, half of its 5,469.441 kWh capacity. No representative day starts at half capacity. The fix changes the optimal capacity from 3,025.739 kWh. |
| LINOPY-03 | Patch applies with offset and fuzz 2 | `release_check_adapted.py linopy` | Under v1 semantics `dualize()` works, and the dual objective equals the primal objective of 23. |
| LINOPY-01 | Hand-ported: the hunk's context differs. The same five lines are inserted after `m1 = m.copy()` in `dualize`. | Same | The dual objective is 10, equal to the primal objective. |
| LINOPY-02 | Hand-ported: the patch targets the development branch's sparse `CSRStore`, which 0.10.1 lacks. Only the dense-mode edits are made: the `min_periods` field, the masking in `sum()`, and passing `min_periods` from `rolling()`. | Same, plus a solve | The window constants are [NaN, NaN, 45, 45]. The model is optimal at 30. Without the third edit the copy still gives [15, 30, 45, 45] and infeasible. |

`top25_patch_check.py` holds the two hand-ports in `PORTS`. A fix that makes its repro pass is not shown to be complete or free of side effects. Under the adapted script, LINOPY-01 and -02 cover only linopy's dense mode, and the sparse-mode part of the LINOPY-02 patch was not tested on any release.

## Decisions by case

Priority follows reach: silent changes to results under documented inputs come first.

| ID | Priority | Reason |
|---|---|---|
| CALLIOPE-01 | First | Documented minimum unit count builds no constraint unless a maximum is also set. |
| CALLIOPE-02 | First | Non-cyclic inter-cluster storage mixes a fraction with energy and adds the initial charge inside a representative day. |
| CALLIOPE-03 | First | Distance-only purchase cost of transmission is dropped from the objective. |
| RDTOOLS-02 | First | A dataset starting inside an outage reads the final meter value as the starting energy. |
| RDTOOLS-03 | First | Rolled-up production omits the first interval of later periods; a full day for daily data. |
| LINOPY-01 | First | `dualize()` gives wrong dual objectives and values for any scaled model. |
| LINOPY-02 | First | `min_periods` is ignored; raise the docstring conflict. |
| RDTOOLS-01 | Second | Lower Tukey fence ignores `k`, unlike the docstring. |
| FLORIS-02 | Second | Derated thrust is NaN below cut-in and ignores the averaging method. |
| TESPY-01 | Second | One configuration fails to solve. |
| FLORIS-03 | Second | Advanced wake control raises where it promises a warning and baseline power. |
| LINOPY-03 | Later | Only under opt-in semantics. |
| CALLIOPE-04 | Later | Optional diagnostic output only. |
| FLORIS-04 | Later | Exported helper with no internal callers. |
| FLORIS-01 | Later | `turbopark` model with thrust coefficients between 0.96 and 1 only. |

Before any report, search each project's issues and development branch, and follow its contribution and AI-use rules.
