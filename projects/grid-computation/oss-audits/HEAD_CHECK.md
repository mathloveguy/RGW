# Are the findings still worth reporting? Upstream HEAD check

**Of 11 candidate findings checked, 10 are still reportable and one (PP-03) was reported upstream on 23 December, so do not post it as new. None is fixed and none needs a run. The two context items (PYPSA-02, ATLITE-01) stay on hold.**

24 December 2026. This is an AI reading of upstream source, changelogs and issue searches. It is not a maintainer review. No code was run or installed. Nothing was posted, commented, opened or forked. OCHRE-01 and PANDAPIPES-02 are outside this check.

"Unchanged" means the cited code is the same as at the audited commit. "Newer release" means newer than the release tested in [REVIEW.md](REVIEW.md). "None found" means a bounded search found nothing, not that nothing exists.

| ID | Library (default branch) | HEAD and commit date | Cited lines unchanged | Newer release | Duplicate or fix found | Verdict |
|---|---|---|---|---|---|---|
| PP-01 | pandapower (`develop`) | `9860f086`, 7 Dec | Yes: `pandapower/build_gen.py` 157–177 | No (3.5.6) | None found | Still reportable |
| PP-02 | pandapower | `9860f086`, 7 Dec | Yes: `pf/runpp_3ph.py` 340–342, 463–473; `pd2ppc_zero.py` 490–532 | No | Related only: [PR 3405](https://github.com/e2nIEE/pandapower/pull/3405), [issue 3402](https://github.com/e2nIEE/pandapower/issues/3402), [PR 3423](https://github.com/e2nIEE/pandapower/pull/3423) | Still reportable |
| PP-03 | pandapower | `9860f086`, 7 Dec | Yes: `results_branch.py` 411 | No | [Issue 3426](https://github.com/e2nIEE/pandapower/issues/3426), open, 23 Dec | Already reported: do not post; add to that thread if the owner wishes |
| OEMOF-01 | oemof-solph (`dev`) | `cb22cd57`, 11 Dec | Yes: `flows/_invest_non_convex_flow_block.py` 225–289; `flows/_shared.py` 364–372 | Pre-release only (0.6.8a1, 11 Dec) | None found | Still reportable |
| OEMOF-02 | oemof-solph | `cb22cd57`, 11 Dec | Yes: `components/_generic_chp.py` 500–536 | Pre-release only | None found | Still reportable |
| PYPSA-01 | PyPSA (`master`) | `19feac89`, 23 Dec | Yes: `statistics/expressions.py` 1738 | No (1.4.0) | None found | Still reportable |
| PYPSA-03 | PyPSA | `19feac89`, 23 Dec | Yes: `optimization/optimize.py` 1371–1375 | No | None found | Still reportable |
| PVLIB-01 | pvlib (`main`) | `79f012c7`, 22 Dec | Yes: `singlediode.py` 186–190 | No (0.16.2) | Related only: [issue 1757](https://github.com/pvlib/pvlib-python/issues/1757), open since May 2023 | Still reportable, as a comment on 1757 |
| PVLIB-02 | pvlib | `79f012c7`, 22 Dec | Yes, moved to `modelchain.py` 756–759 | No | None found | Still reportable |
| OCHRE-02 | OCHRE (`main`; also `dev`) | `0bf05035`, 30 Nov 2025; `dev` `92a78e41`, 4 Jun | Yes: `Equipment/HVAC.py` 1192–1227 (`main`), 1235–1270 (`dev`) | No (0.9.2) | None found | Still reportable |
| PANDAPIPES-01 | pandapipes (`develop`) | `722f4961`, 22 Dec | Yes, shifted: `pf/result_extraction.py` 277–287 (water outlet) | No (0.19.0) | None found | Still reportable (water outlet only) |
| PYPSA-02 (context) | PyPSA | `19feac89`, 23 Dec | Yes: `constraints.py` 2763 (was 2761); `abstract.py` 774 | No; still in no release | The formula is documented (below) | Hold: do not report as a bug |
| ATLITE-01 (context) | atlite (`master`) | `f9b9e181`, 18 Dec | Yes: `pv/irradiation.py` 84–104 | No (0.8.0) | None found | Hold, as before |

No changelog or release note read here mentions any of the reportable behaviours.

## Notes where something changed or matters

**PP-03.** Issue 3426 is titled "runpp_3ph power-based transformer loading broadcasts ratings on the phase axis". It names the same commit, `9860f086`, and the same function, `_get_trafo_results_3ph`. It covers both symptoms: "Two or four transformers raise `ValueError`" and "three differently rated transformers can return incorrect loading values". It had no comments and no linked pull request when read. Its author says the testing was AI-assisted and offers a patch.

**PP-02.** Three open items edit or discuss nearby code. PR 3405 changes `runpp_3ph.py` near line 337. PR 3423 changes it near lines 451–457. Issue 3402 reports a different fault, where a shunt at the grid bus overwrites the source admittance. Neither PR's changes to `runpp_3ph.py` reach lines 463–473, and neither touches `pd2ppc_zero.py`. Recheck if either is merged. Mention them in any report.

**PVLIB-01.** Issue 1757 is about solver convergence near breakdown. Its comments do not mention a derivative, gradient or chain-rule factor.

**PVLIB-02.** The method moved down ten lines because a docstring above it grew. Its body is the same: `ac = self.system.get_ac('pvwatts', self.results.dc)`. The 0.16.2 change for [issue 1761](https://github.com/pvlib/pvlib-python/issues/1761) concerns the `sandia` and `adr` models, not this one.

**PANDAPIPES-01.** HEAD refactored mode handling in `result_extraction.py`. The last-section selection is unchanged: `indices_last_section = (np.cumsum(sections) - 1).astype(int)[connected_ind]` (line 282). The gas paths are also unchanged: `derivative_toolbox.py` 77–78 and `derivative_toolbox_numba.py` 100, 113 are identical, and the other `result_extraction.py` blocks moved up one line. [PR 886](https://github.com/e2nIEE/pandapipes/pull/886) is still open. [Issue 669](https://github.com/e2nIEE/pandapipes/issues/669) concerns `t_outlet_k` for circulation pumps, which is a different case.

**PYPSA-02.** The [storage guide](https://github.com/PyPSA/PyPSA/blob/19feac89932e53f5203847a8dafae9ee6abf05b9/docs/user-guide/optimization/storage.md) says `cycles_max` limits cycles "over all snapshots of the optimisation, including all investment periods". Its formula has snapshot weights and no period years. The same sentence is at the audited commit. [PR 2006](https://github.com/PyPSA/PyPSA/pull/2006) (merged 2 November) says "Like `e_sum_max`, the limit applies once over all investment periods, not per period." The upcoming release notes now weight `e_sum_max` by period `years`, so the two limits differ. The guide also says `N = N_life * Y / L` for an optimisation over `Y` years, which can mislead when periods are representative. At most this is a question to maintainers.

## Not checked

- No script was run. Release behaviour relies on the 21–22 December runs in [REVIEW.md](REVIEW.md). Source identity at HEAD does not show that behaviour elsewhere in the call path is unchanged.
- Only the cited files were compared.
- Searches used a few keywords per finding, plus recent issues and pull requests. GitHub Discussions, forums, mailing lists and forks were not searched.
- Only default branches were read, plus OCHRE `dev`. PyPSA's 2.0 development branch and most open pull request diffs were not read.
- Contribution rules were not rechecked. See the [limits in REVIEW.md](REVIEW.md#limits) before any post.

## Second check, 24 December 2026

A second AI session compared this note with GitHub's public records the same day. This is an AI check, not review by the maintainers. It confirmed the head commits of eleven repositories, the cited code and line numbers for eleven candidates, and the state of the cited issues and pull requests. It found nothing to correct. It did not test whether the stored patches still apply, repeat the duplicate searches, or establish who the author of the upstream pandapower report is.
