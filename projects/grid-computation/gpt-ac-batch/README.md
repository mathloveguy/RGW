# GPT AC grid computation track

**Active through 13 December 2026, 10:00 KST.** This track develops independently checkable AC grid studies and narrow corrections to existing grid software. The intended route to climate benefit is better engineering decisions and reusable software. No external adoption or emissions effect has been established.

## Current result: a complete panel with independent demand uncertainty

The standard PGLib118 benchmark has a reviewed constructive result for the base case and all **177 connected single-branch removals**. In each of these 178 scenarios, a declared fixed operating policy supports every added zero-reactive-power injection at bus 78 from **0 to 20 MW**, together with **99 simultaneously independent demand deviations of ±0.1%**. At each demand bus, active and reactive demand share one multiplier in **[0.999, 1.001]**. The added injection is a separate uncertainty coordinate. Nine islanding removals remain excluded.

This result uses an explicit physical repair: generator bus 76 Qmax increases from 23 to 33 MVAr; branch row 20 (15–17) RATE_A increases from 151 to 205.8 MVA; branch row 21 (16–17) increases from 158 to 163.4 MVA. Every other rating remains original. The total rating increment is exactly **60.2 MVA**. Branch rows use zero-based indexing.

The earlier outage-7 policy fails at one permitted independent-demand corner: a separately certified local root has **Q92 between 9.01934557 and 9.01934889 MVAr**, exceeding its 9-MVAr upper limit. Lowering that scenario's fixed bus-92 voltage command by exactly **0.0005 pu** permits a proof over the whole declared 100-coordinate domain. No demand axis was removed, uncertainty range reduced or Q92 capability enlarged. The adverse-point certificate concerns its selected local root; it does not prove all roots or all policies fail.

The new affine proof preserves dependence on all uncertainty coordinates. A signed generator-output calculation closes five bounds that the initial enclosure left inconclusive. Independent equation, source and physical-output reviews pass. A separate fresh replay of all 178 cases matches every frozen mathematical fingerprint. The integrated wrapper's input-role correction also passes independent review; the v3 extraction replay subsequently passed all 178 cases.

Each scenario may have a different fixed policy. These are static existence and local uniqueness statements within certified tubes. They do not establish reachable corrective actions, ramps, dynamics, global uniqueness or operational N−1 security.

### Evidence and replay

The [role audit](INDEPENDENT_LOAD_PANEL_ROLE_REVIEW_v3.md) and [complete-panel review](INDEPENDENT_LOAD_PANEL_178_REVIEW_v2.md) describe the checks. Download the [full v3 replay](rgw_independent_load_panel_v3.zip) and follow the [delivery note](INDEPENDENT_LOAD_PANEL_178_PORTABLE_v3.md).

- [08:03 execution report](EXECUTION_RESULTS_0803KST.md): the development, exact contract and historical review states.
- [Complete-panel independent review](INDEPENDENT_LOAD_PANEL_178_REVIEW_v2.md), [input-role successor review](INDEPENDENT_LOAD_PANEL_ROLE_REVIEW_v3.md) and [preserved correction](INDEPENDENT_LOAD_PANEL_v2_ROLE_CORRECTION.md).
- Single-case full-domain portable proof ([ZIP](rgw_independent_load_feasibility_v2.zip)): run python run_feasibility.py. SHA256 ca084d57f27e2f2e4a83b8af580763d23c2b76e86da3bbe49cee5830c6231190. Actual fresh extraction passed with source-workspace reads, optimizer imports, network and subprocess use guarded.
- Exact adverse-point portable proof ([ZIP](rgw_adverse_independent_demand_point_v1.zip)): run python run_point.py. SHA256 5a96df9237bec4864f6110319ac5bb4cf8b9740b721cd25a87f40b570f270ad6.
- [Affine-kernel review](INDEPENDENT_LOAD_AFFINE_KERNEL_REVIEW_v1.md) and [signed-output review](INDEPENDENT_LOAD_SIGNED_OUTPUT_REVIEW_v2.md).

Independent review here means a separate AI process with independently written checks. It is distinct from outside power-engineering endorsement. The source is an ideal historical benchmark, and the uncertainty set is a declared stress geometry, not a calibrated forecast.

## Preserved original classification and planning bounds

| Contract | Established result |
|---|---|
| Original source, common demand multiplier | 175 scenarios feasible throughout 0–20 MW output and ±0.1% common demand; outages 7, 50 and 184 impossible throughout that rectangle under all permitted controls |
| Simple repaired source, common demand | All 178 scenarios feasible, with the same 60.2-MVA total rating increment and Q76max 33 |
| Separately retained tighter common-demand construction | Total rating increment 60.112019827 MVA |
| Necessary rating bound with Q76max 33 | At least 41.19294172 MVA, conservatively rounded down from the exact complete voltage-cover proof; arbitrary controls allowed |

The necessary/constructive bounds are on summed increments to ideal RATE_A values. They are not investment costs, equipment sizes, renewable capacity or a proved optimum. The independent-demand result uses the simple 60.2-MVA design; it does not silently extend the tighter design to the larger uncertainty set.

Original classification portable package ([ZIP](rgw_complete_classification_v2.zip)), both common-demand constructions ([ZIP](rgw_conditional_designs_v1.zip)), [reviewed 41.19-MVA theorem](RATING_LOWER_BOUND_41MVA_v7.md), [lower-bound review](RATING_LOWER_BOUND_REVIEW_v7.md), and portable exact lower-bound replay ([ZIP](rgw_exact_rating_lower_bound_v7.zip)).

The last package runs python run_lower_bound.py; SHA256 0c173319463238aa1188afc9d88b54db5ce2684722191c8356c2d755e9bd3bca. It uses exact rational arithmetic and a complete three-case voltage partition. On 14 December 2026 a Claude session replayed it on Python 3.14.3 with numpy 2.4.4, reporting the version as the pinned 2.3.5 through a wrapper. It reproduced the three case proofs, the aggregate and 41.19294172755583 MVA in 1.0 seconds. The pinned version is therefore not needed for this result. The adverse-point package was not replayed, because python-flint is not installed. The global bound is the minimum across those cases. A separate reviewed parent-tube argument connects the four common-demand outage-7 cells to one continuous static solution branch.

## What the literature changes about the project

The [primary-source assessment](PRIOR_ART_AND_PROJECT_DECISION_v1.md) identifies close precedents for affine uncertainty, logarithmic-voltage representations, inverse preconditioning, nonlinear remainders and self-mapping feasibility. These ingredients should not be advertised as new.

The demonstrated contribution is a dependable implementation: exact model and control semantics, complete physical-output recovery, outward acceptance, immutable inputs, explicit failures and independent replay. A [matched evaluation](MATCHED_EVALUATION_PROTOCOL_v1.md) against corrected PowerFlowCVXRS is being prepared for exactly the same source, controls and 100-coordinate box. Its current API requires an explicit uncertainty-map/support adapter; that is not a mathematical limitation of the method. A solver proposal will remain unaccepted until its own sufficient conditions are checked.

A separately reviewed source-sparse predictor-defect calculation reduces one equation-bound routine's work while preserving the same tube. Its initial 4.43× routine timing does not describe complete verification or native power-flow performance. A bounded complete-call measurement is tracked separately. Seven earlier Python batch prototypes lost to native StaticPivot; that speed claim remains closed.

## Other completed evidence

- The distinct PGLib118_API source has a regional connected-outage shortage of 93.81 MW, an exact transport-capacity optimum of 482.29 MW, and a reviewed loss-aware necessary AC capacity bound above 529.00004 MW. There is no matching AC construction or optimum claim.
- Synthetic controller fixtures have reviewed continuous coverage of fourteen independent axes and a separate 53-controller witness with at least two physical roots at one parameter. They do not establish stability or real controller behavior.
- A reviewed 1,354-bus policy covers a 0–0.01% common-demand increase. Four absent reactive-limit sides and 559 unrated branches remain explicit. The pinned apparent-power model differs from the upstream PEGASE current-limit convention.

These retained results are audit fixtures and research evidence. Expanding their counts is a lower priority than finding a useful matched engineering task.

## Route to outside use

Both upstream corrections were submitted as pull requests on 15 December 2026 KST against the unchanged upstream HEADs (`1abc0ba4177159491777776c28200a7eab54834b` and `7f5bb658d6d648ec88e6d7fac1467c20fd86eb75`):

- **RustPower PV-leaf condensation fallback** (9-line fallback in `src/kron_ecs/extract.rs` + `scripts/test_qlim_empty_host.py`): [chengts95/rustpower#18](https://github.com/chengts95/rustpower/pull/18).
- **PowerFlowCVXRS Cholesky factor orientation** (2-line `.U` → `.L` fix in `src/main.jl`, backed by [covariance_review_v2.zip](covariance_review_v2.zip)): [dclee131/PowerFlowCVXRS#4](https://github.com/dclee131/PowerFlowCVXRS/pull/4).

Both PRs are open and await upstream maintainer reproduction and review. Neither has been merged or adopted yet.

The [outside-use experiment](EXTERNAL_USE_EXPERIMENT_v1.md) proposes maintainer reproduction first, then a source-bound certificate used in an actual engineering decision. A benchmark calculation, accepted patch, changed decision and measured physical effect are different stages. No tonnes are attributed to this session.

Earlier packages include the [four-task replay](rgw_portable_certificates_v1.zip) and [v6 rating bound](rgw_exact_rating_lower_bound_v6.zip).

## Reading the historical reports

The [case9 comparison](case9_matched_comparison.zip) and [covariance review](covariance_review_v2.zip) include the original source notices. The owner authorized public release of all eight archives and the v3 delivery note on 13 December 2026. Release statements inside the original files reflect their earlier review status. Third-party notices remain in effect. Historical reports refer to these by filename and record commands and hashes for their original review environments. Files identified as working files and local checkpoints are outside this repository.

## Durable handoff

Checkpoint09 guide (local archive) restores the 08:16 KST research state from checkpoint07 and six verified overlay parts. It covers 13,617 current files. Later reviews and portable successors are saved separately. Session workspace (local archive) contains later checkpoints and status files. Preserve frozen editions and failures; use the current README and session status to distinguish accepted results from work in progress.
