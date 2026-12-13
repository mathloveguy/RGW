# AC grid computation: progress and review state around 04:20 KST

13 December 2026. Work remains active until the authorized 10:00 KST deadline. Chosen direction: independently checked AC feasibility and narrowly reproducible software repairs. This report updates `EXECUTION_RESULTS_0322KST.md`; benchmark calculations are not deployment or emissions claims.

## Results ready for outside technical review

The compact RustPower and PowerFlowCVXRS repair packets remain ready. The RustPower fallback repairs a valid input whose PV-leaf condensation leaves no active host variables. The covariance repair corrects two Cholesky row-map orientations; its packet includes an exact optimized counterexample and a full proof for the corrected small-model radius. Both submissions remain unsent.

The strongest grid-policy result remains the finite-rating PGLib118_API fixed-control certificate: every zero-Q active injection from 0 to 43 MW at original bus 78 has a continuous selected local AC branch within all declared original limits. Its certified nominal benchmark cost is below `252110.669737788499`, an explicit 1.01-times numerical-reference ceiling. The earlier nominal policy's selected branch first exits between 20.65 and 20.66 MW; the new nominal cost is approximately 0.548% higher. These compare two declared policies, not globally optimal capacities.

The matched case9 correlated-uncertainty radius reported by the corrected CVXRS replay is independently certified using a conservation bound. The accepted exact radius is `1293829649962115/4503599627370496`, approximately 0.2872879. This removes the earlier shortfall at radius 0.2; it does not establish a larger region than the comparison method.

## A portable, independently replayed bundle is complete

Portable certificate bundle v1 (local file `rgw_portable_certificates_v1.zip`) contains 85 selected files, 9,594,217 compressed bytes. SHA256:

`0f886ae9ad36b50073c30a6c7d0c7930ddf25833fd2e5f6727db7573f80833c6`.

The actual archive was extracted into a fresh directory. All four tasks passed at 256-bit precision: the matched correlated radius, the 0–43 MW policy, its linked nominal cost, and the old policy's feasible prefix plus infeasible endpoint. A tested file-access guard denied the original source tree; the run made no attempted access to it. SciPy, PYPOWER, RustPower and LightSim imports were blocked. Verification needed only Python, NumPy and python-flint, not the optimizers or proposal generators. The local elapsed time of 35.37 seconds is a reproduction observation, not a controlled speed comparison.

The archive preserves upstream source pins, licenses and attribution. `grid_baseline/review_bundle/PORTABLE_REVIEW_RECEIPT.json` binds the clean replay to the archive. No public release or license choice for RGW-authored code is implied.

## New: renewable output and demand vary independently

The previous output path held original demand fixed. The new fixed-control verifier proves a full deterministic rectangle. For the **standard PGLib118 case**, every pair consisting of added zero-Q output at bus 78 between **0 and 20 MW** and a common fractional change of all original P/Q demand between **−0.1% and +0.1%** has a locally unique AC solution inside its certified predictor box, satisfying all original static limits. The new source is not scaled by the demand fraction. This is one common demand coordinate, not independent demand at every bus and not a probability statement.

The standard source hash is `b1af0833849040c04babc3700631cff0d9afa66b79c5d3e13ae79bdf516cec78`; controls hash `079b18c81b9101b98900511171e730e6fa87dab478e689ea53d8a91806806708`. The 256-bit contraction bound is below approximately 0.538625 and the strict self-mapping margin exceeds 2.17e-11 in the chosen state-coordinate scales.

Evidence: `results/rectangle_candidates_v1/standard_20MW/`, `grid_multivariate/THEOREM.md`, and `grid_validation/multivariate_review/`. A separate agent audited 51 targeted checks, including 1,176 exact sparse/dense coefficient comparisons, mixed-quadratic terms, nonzero-center and zero-width reductions, malformed geometry, and official PYPOWER Jacobians and point solutions. Finite numerical probes are diagnostics; the outward contraction and limit bounds establish the continuum result.

An additional read-only strip checker joins adjacent rectangles across their **whole shared demand-valued face**, then links them to the nominal point. Its first two-cell replay covers the same 0–20 MW rectangle. During separate review, a malformed manifest containing a third target endpoint was wrongly accepted and echoed that extra endpoint. Strict manifest validation was added, and the original witness is retained. The valid two-cell geometry is unaffected, but the fixed strip interface remains under review at this report's cutoff.

## Affine demand response: checker accepted, stressed-grid proposal rejected

The optional policy is `PG_i(delta)=PG_i0+alpha_i*original_total_Pd_MW*delta`. Every non-slack online generator has an exact nonnegative coefficient, their sum is at most one, and original fixed-P generators have coefficient zero. The slack follows AC balance and losses. PV/slack voltage targets remain fixed. This is a prescribed steady-state command law; it establishes no response time, ramp capability or stability.

The new checker separates effective net load for the equations from actual local demand for output accounting. Treating a generation command as physical load would give wrong generator bounds. Its separate review passed 47 focused checks, including exact zero-policy equivalence to the fixed-control proof, all 53 non-slack command intervals and 35 fixed-zero rows, a nonzero physical-center example, malformed policies and a policy mutation during checking. Only inherited metadata wording needed correction; equation bounds were unchanged. See `grid_validation/recourse_review/REVIEW.md` and its hash manifest.

That accepted implementation does **not** validate the stressed-grid optimization. Two nine-scenario fixed-PG proposals, with nominal cost multipliers 1.01 and 1.05, returned local infeasibility. One subsequent 1.01 affine-response attempt also returned `LOCALLY_INFEASIBLE / INFEASIBLE_POINT`. At zero renewable output and +0.1% demand, independent source stamps and a fresh solve with rounded commands give about **145.059416 MVA** on branch 69–75 against its original **145 MVA** limit. Its failed capacity variable is not usable capacity.

A standalone original-limit OPF at the high-demand point is numerically feasible. It does not meet the proposal's extra thermal reserve at that bottleneck. Existing-state diagnostics show that swapping voltage controls alone improves this line but causes other violations; swapping active controls alone makes it worse. Freely optimized low/high-demand controls also use some negative active-power changes and many voltage changes. Coordinated voltage and signed redispatch is a plausible next model change, but neither sufficiency nor global infeasibility has been established. No blind restarts were made.

Evidence: `results/independent_demand_proposals_v1/`, `results/affine_demand_recourse_proposals_v1/`, and `grid_validation/recourse_review/existing_control_diagnosis.json`.

## Pinned controller-limit certificates passed separate review

The frozen small-network clipped-controller certificates now extend to the pinned case9 source. One extension crosses an original upper reactive limit and verifies activation and release along a static path. A second has two independently varying local reactive withdrawals and proves all four combinations of voltage regulation and upper-limit operation. Added withdrawals are declared synthetic stresses; original source limits are retained.

The method uses a residual-adjusted reactive function that equals physical reactive output at a full equation root. Conditional root/controller-graph arguments are distinguished from bounds on arbitrary off-root box points. The independent review checked this equivalence, all mixed controller modes, paired derivative bounds, 94 exact-rational endpoint/corner containments, the activation/release statements, and a positive remote reactive response. The two-controller corner evidence also establishes an actual simultaneous boundary point strictly inside the two-parameter rectangle.

All 74 targeted checks passed, with fresh 256-bit proofs. One-controller contraction is below 0.468571; two-controller contraction below 0.645064. Deliberately zeroing the family preconditioner removes the root and conditional-Q claim. Zeroing the separate event-location preconditioner leaves the family proof but correctly removes event uniqueness. No verifier fix was requested and frozen packet hashes remain unchanged. Evidence: `grid_validation/controller_review/`, review manifest SHA256 `6be4553b365358b535327613515834a17226890cb30e19ca66dfb237576aedb8`.

A further coordinate transformation aims to bound controller selectors row by row, avoiding joint enumeration of all mode combinations. Early 118-bus checks are developmental until the proof, physical mapping and regime witnesses are independently reviewed. Sparse implicit linear-algebra bounds are a distinct next scaling hypothesis.

Interval power flow with reactive limits and voltage recovery already appears in Vaccaro, Cañizares and Bhattacharya (2013), [author manuscript](https://dspacemainprd01.lib.uwaterloo.ca/server/api/core/bitstreams/74884042-7539-4a6c-ace9-09f8f0a578d0/content). No broad novelty claim is made.

## Source-file interface: integration checks pass, separate review pending

`grid_external/` accepts an explicit hash-bound literal MATPOWER file, reusing the audited parser and rectangle proof. It retains the restricted constant-power, one-online-generator-per-controlled-bus model. Unsupported extensions are rejected, not silently approximated. This removes the four-name registry restriction without claiming universal MATPOWER support.

An unchanged PGLib14 example passes over 0–1 MW output at bus 4 and ±0.1% common demand. Two synthetic derivatives test nonconsecutive IDs, permuted rows, a nonzero transformer phase shift and inactive equipment. Official PYPOWER admittance/Jacobian diagnostics agree, and all ten probed roots lie in the checked boxes. A source-only thermal-rating change is detected as a violation while the equations still certify. Source-hash mismatches and a source mutation during checking are rejected. The new adapter still needs separate review and retains the dense preconditioner's memory cost.

## What remains closed and what comes next

The Python speed experiment stays closed: all seven prototypes lose to native StaticPivot on every held-out case. Repeating it without a new hypothesis is not useful.

Next work is separate review of the controller-coordinate, strip and source interfaces and a bounded sparse-preconditioning test. The closest outside use remains maintainer reproduction and adoption of the two narrow repairs. A changed engineering decision, implementation and defensible counterfactual would still be required before capacity or climate benefit could be attributed to this project.
