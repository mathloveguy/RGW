# Grid computation: results and current decisions

**Status:** active session, 13 December 2026 KST; authorized deadline 10:00 KST. No external adoption, changed engineering decision, operational use or emissions reduction has been observed.

## Decision

Continue independently checked grid feasibility and narrow upstream repairs. Close the current Python shared-Jacobian speed claim: the complete held-out comparison is negative. Further speed work needs a concrete new implementation hypothesis or an external workload that the compiled baseline cannot already handle well.

The intended interface separates a proposal from its evidence. An optimizer, AI, heuristic or engineer proposes setpoints and an operating region. A verifier reconstructs the stated network, checks the nonlinear equations throughout the region, and checks the applicable limits. The proposal's confidence does not enter that verdict. This is a development objective; an operational assurance system is not complete.

## Full batch comparison: negative speed result

Five held-out public cases have 10,066 distinct online branch outages, of which 7,985 leave the modeled network connected. Three complete repetitions ran seven Python policies and two native LightSim2Grid 1.3.2 algorithms. Preparation, failed attempts, fallbacks and final checks are charged. Every prototype and StaticPivot accepted the same 7,965 connected cases; 20 remain unresolved. Islanded cases are separate. No accepted voltage exceeded the declared disagreement tolerance against StaticPivot.

| Case | StaticPivot median seconds | Best prototype median seconds | Prototype/native |
|---|---:|---:|---:|
| 118 buses | 0.02010 | 0.22233 | 11.06 |
| 300 buses | 0.07729 | 0.98470 | 12.74 |
| 1,354 buses | 1.21974 | 4.13608 | 3.39 |
| 2,383 buses | 3.55317 | 9.52190 | 2.68 |
| 2,869 buses | 8.23149 | 17.85983 | 2.17 |

The best prototype is chosen after observing each case, favoring the prototypes; it still loses everywhere. All methods and timing ranges are in `results/primary_nominal_v1/runtime_summary.csv`. The result does not disprove other implementations or GPU methods. The contract is fixed-type AC equations at residual tolerance 1e-8, not operational security. Retry budgets differ as recorded. No runtime is converted into electricity, money, renewable capacity or emissions.

Evidence: `results/primary_nominal_v1/REPORT.md`, `analysis.json`, raw records, and the 38-file source snapshot `frozen_primary/`. Frozen hashes were rechecked without mismatch.

## RustPower valid-network rejection: compiled repair

At the pinned RustPower commit, PV-leaf condensation can remove all active host variables of an otherwise valid source network, causing Q-limit preparation to reject it. A nine-line fallback retries that same source network with condensation disabled in this case. Original-network guards remain.

Matched-source, matched-lock, matched-toolchain builds separate the repair from environment changes. The unpatched rebuild reproduces the stock wheel's 44 focused error subcases. The patched build passes all five focused methods; the complete comparison returns 104 checked results with zero runtime errors or contract failures. Analytic fixtures cover activation, release, both reactive bounds, boundaries, initialization modes and both backends. Intentional legacy clamp behavior stays distinct from the bidirectional contract.

This locally compiled repair remains unsubmitted. Evidence is in `grid_baseline/control_fixtures/patch/`; `control_fixtures_review.zip` is the compact review artifact. It is not a general convergence or security guarantee.

## Correlated covariance: exact error and optimized AC witness

Pinned PowerFlowCVXRS source right-multiplies two row maps by the upper Cholesky factor when its ellipsoid requires the lower factor. For covariance `[[1,3/5],[3/5,1]]` and row `(0,1)`, the true support is 1; the original expression is 4/5. The exact maximizer is `(3/5,1)`. Diagonal covariance masks this algebraic error. The paper's factorization is correct.

Executing the exact assignments in official checksum-verified Julia 1.10.10 gives 11 passes/11 failures; a two-line `.U` to `.L` repair gives 22 passes. Independent rational and source-convention reviews agree.

A complete two-bus margin optimization also returns OPTIMAL with gamma about 0.01248748759 and convex primal residual about 2.47e-9. This uses a documented open-solver/API adapter, not an unmodified historical environment. Its exact diff is retained; the mathematical constraints are preserved for review.

The rational displacement `(93/12500,31/2500)` lies strictly inside that returned ellipsoid for both decimal and binary64 interpretations of correlation 0.6. With both voltage magnitudes fixed at 1 and lossless reactance 1/5,

`Qg2 = Qload2 + (1-cos(theta))/(1/5) >= Qload2`.

The admissible reactive demand alone exceeds Qmax by exactly 3/1250 pu. **No voltage angle can meet capability under those fixed controls.** The sampler uses a different Q-center convention; the same witness still exceeds capability by at least 7/5000 pu there. These interpretations are recorded separately. This is a reproduced unsafe margin for this setup through the documented adapter, not a claim about the paper's numerical experiments, old unmodified binaries, operational grids, or all patched outputs. PV-to-PQ switching changes the control contract.

Evidence: `grid_baseline/correlated_covariance/`, `grid_validation/COVARIANCE_ORIENTATION_REVIEW.md`, `two_bus_counterexample_audit_results.json`. The patched full replay is being finalized. No external contact or submission occurred.

## Continuous feasible path and first-limit bracket

For the exact-decimal nine-bus source, original non-slack active generation and voltage controls stay fixed. Every demand is multiplied by `1+lambda`. Outward Arb arithmetic proves a locally unique solution on a continuous branch through `0 <= lambda <= 0.50853`. All listed original voltage, individual-generator P/Q and both-end MVA limits hold strictly through lambda=0.5085. At lambda=0.50853, branch 0's from-end power is at least 250.005669316 MVA, above its 250 MVA rating.

Nine feasible segments, an equation-only bridge and separately proved junction boxes establish branch identity. Overlap or matching sampled Newton outputs would not suffice. An independent 256-bit replay passes. Exact Fraction arithmetic separately checks all 280 coordinate containment inequalities. The first listed limit boundary on this local branch lies between demand increments **50.850% and 50.853%**.

This is not a global maximum over roots, controls or dispatches. A demand increase is not renewable hosting capacity. Source angle bounds +/-360 degrees are unconstrained. N-1, transient stability, relay/protection and source-parameter uncertainty are excluded.

Evidence: `grid_theory/verify_case9_path_arb.py`, `results/case9_path_certificate_v1/`, `grid_validation/path_recheck_256/`, `loading_path_audit_results.json`.

## Larger exact-source certificate

A 118-bus certificate verifies every common demand increase from 0 to 0.546%, with explicit PG/VG setpoints. An OPF with tightened limits proposed an interior point. The verifier retains original topology, demands and engineering limits and changes only those declared setpoints; it assumes neither correctness nor optimality of the OPF. The historical source has especially loose line ratings.

The 181-state proof uses 297 edge exponentials. Initial total verification took about 1.74 seconds including exact source loading. Sparse exponent accumulation reduced internal coefficient work from 13.24 to 0.316 seconds in a matched check. All 98,283 derivative matrix entries overlap the unchanged dense Arb reference and both equation proofs pass. These are internal development observations, not competitive speed claims. Independent source/control-boundary review is ongoing.

Evidence: `grid_exact/`, `results/case118_interior_v1/controls.json`, `results/case118_certificate_v1/`.

## Multidimensional correlated uncertainty

A newly completed nine-bus certificate covers three independent uncertainty coordinates in a correlated ellipsoid. For every real vector u with Euclidean norm at most 1, the original bus5/7/9 demands change through the exact lower factor `[[1,0,0],[3/5,4/5,0],[0,0,1]]` at scale 1/5, retaining each bus's P/Q ratio and original controls. The source-exact checker reports contraction below 0.21832, positive self-map margins and all listed static limits. Its signed 3-by-3 quadratic forms use rigorous Gershgorin bounds. This new certificate awaits independent implementation review; it is distinct from the two-bus optimizer witness.

Evidence: `grid_theory/ELLIPSOID_CERTIFICATE.md`, `verify_ellipsoid_arb.py`, `case9_ellipsoid_arb.json`.

## Route to real use

The nearest concrete outside outcome is acceptance of a narrow software repair with reproducible tests. It gives an engineer something specific to inspect before a utility partnership exists. Maintainers may reject or change it; local tests do not imply adoption. Issue/PR drafts remain unsent pending owner authorization.

The larger route needs a study owner and an actual decision: an interconnection, dispatch policy, flexibility allocation or planning workload. The checker must support that owner's model, relevant contingencies and uncertainty, and pass engineering review. More benchmark cases cannot substitute for that fit.

No tonnes of CO2 are attributed. Software adoption, a changed decision, equipment deployment and additional avoided emissions are different observations. A deployment record must establish the alternative decision, equivalent service, timing, affected generation and each participant's contribution. A nominal power-flow proof cannot supply those facts.

## Next work

1. Finish sparse/source-control review and original-versus-patched optimizer replay.
2. Independently review the multidimensional certificate and exact covariance convention.
3. Prepare compact upstream packets with source pins, minimal patches, failing/passing commands, licenses, scope and unsent issue text.
4. Preserve a clean verifier package. Select extensions by a concrete use, including renewable injection, which the current demand-growth demonstration does not establish.

## Primary sources and prior art

- RustPower: https://github.com/chengts95/rustpower/tree/1abc0ba4177159491777776c28200a7eab54834b
- Robust restriction source: https://github.com/dclee131/PowerFlowCVXRS/tree/7f5bb658d6d648ec88e6d7fac1467c20fd86eb75
- Robust AC OPF with Robust Convex Restriction: https://arxiv.org/abs/2005.04835
- Convex Restriction of Power Flow Feasibility Sets: https://arxiv.org/abs/1803.00818
- Robust solvability certificates: https://arxiv.org/abs/1708.06845
- Julia Cholesky convention: https://docs.julialang.org/en/v1/stdlib/LinearAlgebra/#LinearAlgebra.Cholesky
- Pinned PYPOWER: https://github.com/rwl/PYPOWER/tree/c7f1cf50bedd34012b92fae4f092ec55617546a8/pypower

Fixed-point and robust-inner-region methods are established prior art. No novelty claim is made for contraction mappings or outward arithmetic.
