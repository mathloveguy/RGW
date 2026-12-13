# Checked renewable-output policies and software repairs

**13 December 2026 KST; active session, deadline 10:00.** This updates `EXECUTION_RESULTS_0230KST.md`.

## New checked policy result

On pinned PGLib118_API, one fixed-control policy accommodates **every added renewable-output level from 0 to 43 MW** at original PQ bus 78, with zero added Q. Original non-slack PG and PV/slack voltage setpoints remain fixed. Slack P balances the network; Q outputs follow the AC equations. Topology, original demand and all original engineering limits remain unchanged. The 35 fixed-zero-P generators remain exact zero.

| Policy | Certified output range or boundary | Nominal benchmark cost interval |
|---|---:|---:|
| Earlier nominal interior dispatch | Feasible 0–20.65 MW; connected 20.66 MW solution violates slack P minimum | [250737.5937359679,250737.5937363079] |
| Shared controls, 1.01× reference ceiling | Every output 0–43 MW feasible | [252110.4176267631,252110.4176271024] |
| Shared controls, 1.05× reference ceiling | Every output 0–43 MW feasible | [254176.1049436402,254176.1049439795] |

The main policy costs approximately **0.548% more** than the earlier nominal policy. Its exact ceiling is 252110.669737788499, with a proved margin greater than 0.2521106860. The underlying numerical local-OPF reference is 249614.5244928599; it is not a globally certified optimum. These are benchmark cost units, not actual money or emissions. The higher-budget policy adds no certified benefit in this comparison.

The previous 0–0.80 MW single-box certificate was only sufficient. It must not be used as the original policy's physical capacity. A seven-segment continuation now proves feasibility through 20.65 MW. At 20.66 MW, a rigorously connected point requires slack P in [−0.005326060192,−0.005326045340] MW, below its zero minimum. This brackets the first exit on the selected continuous local branch, not a maximum over unrelated roots or different policies. The bridge's focused independent review is in progress.

### Verification and reproduction

The main 43 MW certificate uses 11 intervals and 10 independently proved junction points. Outward Arb arithmetic reconstructs exact source decimal values and treats proposal binary64 numbers as exact dyadics. A componentwise contraction proves a unique local root throughout each interval; separate bounds check voltages, generator P/Q, both branch ends' apparent power and source angle limits. Point-box containment establishes identity across joins and links the nominal cost point to the same branch.

Independent 256-bit replay passes, together with 3,801 exact Fraction containment inequalities. Official PYPOWER agrees on nominal cost with balance residual below 5.4e−14 pu. Fourteen malformed manifests, a forged cached success with B=0, and an equation-certified but too-wide junction are rejected. A reporting-only branch-identity flag on failed runs was corrected and retested; accepted results were unaffected. The cost checker independently reconstructs slack injection over its point box and uses exact other PG controls and source cost coefficients. The cost guarantee is nominal only.

Read `results/shared_control_proposals_v1/README.md`, `grid_validation/shared_control_review/REVIEW.md`, and the files in `results/shared_control_paths_v1/`. Recompute with `grid_exact/verify_affine_path.py` and `grid_exact/verify_nominal_cost.py`; they do not trust saved verdicts. Baseline boundary files are in `results/nominal_policy_path_v1/`, `nominal_policy_bridge_v1/`, and `nominal_policy_boundary_certificate_v1/`, using `grid_exact/verify_limit_bridge.py`. A compact portable bundle is being prepared.

The PGLib source is commit `dc6be4b2f85ca0e776952ec22cbd4c22396ea5a3`, SHA256 `8a2c3bc2f086181a67d786b93397477189563d3c5615fc47c7df063f5a64a7ef`. Its 186 branches have positive ratings 72–7218 MVA and ±30-degree angle limits. These are statistically generated historical benchmark parameters, not measured current equipment limits. The source parser and independent 9,742-value comparison are in `grid_pglib/` and `grid_validation/PGLIB_INPUT_REVIEW.md`.

## Repairs and established-method comparison

The [covariance v2 packet](covariance_review_v2.zip) adds an exact full-region proof for the corrected two-bus radius, including decimal, binary64 and native-admittance interpretations. All v1 entries remain. Its SHA256 is `e3c7a6036b6ee5cb86dc5f5e04a5ba2fff940ada53a79c4c01acbcd6a6190833`. The original optimized radius contains an exact all-angle impossibility witness. The full optimizer uses a disclosed API/open-solver adapter; the paper formula is correct and default diagonal covariance masks the source error.

The [matched case9 comparison](case9_matched_comparison.zip) discloses its Q/P and angle-sentinel adapters. Corrected CVXRS reports radius ≈0.2872879 versus the initial outward certificate 0.2. Therefore no superiority is claimed. A conservation-based outward proof now covers the exact binary64 baseline-reported radius, with separate 256-bit review. Its slack-P lower bound exceeds 10.03309552 MW against the 10 MW minimum. See `grid_baseline/ellipsoid_extension/accepted_baseline_radius/` and `CONSERVATION_CERTIFICATE.md`; no larger-region or speed claim is implied.

The RustPower packet (local archive) contains the nine-line fallback, matched pinned-source builds and 104 checked repaired results. Both repairs have unsent drafts; maintainer reproduction and adoption remain the nearest outside milestones.

## Next independent work

A frozen coupled three-bus certificate covers two independently varying Q loads and every mixed controller mode through activation/release. Its nonzero mutual-line current excludes an inert embedding. See `grid_theory/control_switching/COUPLED_RESULT.md`; pinned case9 extension is next. The clip/median controller law has prior art in [Cheng and Dinavahi](https://arxiv.org/abs/2611.39214). Robust AC OPF and feasible paths are established, including [Lee et al.](https://arxiv.org/abs/2005.04835); this work does not claim to invent them.

The next substantive gap is independent demand and renewable uncertainty. Exact-source static certificates do not establish uncertain measurement coverage, N−1 operation, dynamic security, protection, ramping, actual-grid capacity or measured climate effects. Human domain review and actual changed decisions remain separate. No avoided emissions are attributed. The negative Python-vs-native speed result stays closed unless a new hypothesis changes the comparison.
