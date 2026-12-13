# Closest prior art and a decision for the affine-box certificate work

13 December 2026 KST. Bounded primary-source assessment; no new solve, installation, policy search, external contact or publication.

## Recommendation

**Continue one matched evaluation and the portable verification work. Pivot the research framing toward dependable verification of existing power-system models.** The evidence does not support a claim that independent load boxes, affine predictors, logarithmic voltages, sparse nonlinear bounds or contraction certificates are new. Closely related methods already combine several of these ideas. The present contribution is a concrete, independently reviewed implementation with unusually explicit source, control, uncertainty and acceptance contracts. Whether that makes an operational study materially better remains untested.

The next evaluation should answer one useful question: can the corrected, established robust-convex-restriction method certify the same frozen 100-coordinate physical contract, and what does a complete accepted certificate cost? An API extension is needed; that is not a mathematical limitation of the established method. Do not expand the kernel or claim superiority while this comparison is missing.

## What exactly needs comparison

For the present fixed policy, the verified statement has the form

\[
\forall t\in[-1,1]^{100}\quad
\exists x\in x_0+Xt+[-r,r]:\quad F(x,t)=0,\qquad g(x,t)\le0.
\]

The 100 coordinates represent one added zero-Q injection at bus 78 over 0–20 MW and 99 independently varying original demands. Each demand's P and Q share a factor in [0.999,1.001]. All demands may vary simultaneously. The new injection is separate from demand scaling. Non-slack PG and PV/slack voltage magnitudes are fixed; the slack supplies active imbalance and every original generator's reactive output is recovered from its actual balance. The selected equation root is unique within its parameter-dependent tube and continuous in the parameters. These are local static statements, with no global-root or dynamic-security conclusion. [Reviewed equation contract](INDEPENDENT_LOAD_AFFINE_KERNEL_REVIEW_v1.md); [reviewed physical-output integration](INDEPENDENT_LOAD_SIGNED_OUTPUT_REVIEW_v2.md).

This distinguishes three questions often blurred in comparisons: computing point solutions; enclosing possible solutions under interval data; and proving that **every** allowed parameter has a physically feasible solution. An outer enclosure alone need not prove the last statement. Conversely, a valid existence certificate based on Brouwer need not also prove our tube-local uniqueness to qualify for the common physical-feasibility comparison.

## Six closest works

These are selected for mathematical proximity, not an exhaustive literature or software census. Paper statements below are separated from what we have actually replayed.

### 1. Rump (2010): the verification foundation

[Verification methods: Rigorous results using floating-point arithmetic](https://doi.org/10.1017/S096249291000005X), especially Theorem 13.3 and Algorithm 13.4, gives interval nonlinear verification using an approximate inverse, the residual, and an enclosed Jacobian. Numerical approximations are inputs to a subsequent rigorous test. This is the established foundation for our treatment of an untrusted numerical inverse, nonzero residual and enclosure defect. [Author-hosted text](https://www.tuhh.de/ti3/rump/intlab/ActaNumerica2010.pdf).

The official implementation ecosystem includes [INTLAB](https://www.tuhh.de/ti3/rump/intlab/). We did not install or replay it here, and do not assume its licensing matches the MIT comparator. General validated numerics is not a new contribution of RGW.

### 2. Vaccaro, Cañizares and Villacci (2010): affine uncertain power flow

[An Affine Arithmetic-Based Methodology for Reliable Power Flow Analysis in the Presence of Data Uncertainty](https://doi.org/10.1109/TPWRS.2009.2032774), Section III, preserves dependence through common noise symbols and uses affine forms and optimization to enclose uncertain power flow. Its algorithm also discusses reactive limits and PV/PQ switching. [Institutional author manuscript](https://dspacemainprd01.lib.uwaterloo.ca/server/api/core/bitstreams/c5d87021-6777-444e-a64d-f5978b782d56/content).

Shared uncertainty symbols can mathematically represent paired P/Q loads; preserving that dependence is established practice. We have not reproduced this paper's full arithmetic, source semantics or uniform-existence claim for our fixture. No runnable official revision was established in this bounded review. That availability statement is not evidence of a theoretical inability.

### 3. Liao et al. (2017): Taylor inclusion for uncertain power flow

[Interval method for uncertain power flow analysis based on Taylor inclusion function](https://doi.org/10.1049/iet-gtd.2016.1344), Sections 2–3.3 and equations 26–28, uses a nominal solution and derivative information to construct uncertain state and branch-power bounds. Its computational purpose includes reducing expensive interval iterations. This is close precedent for sensitivity-plus-remainder reasoning. We have not audited its rounding or proved that its reported enclosures satisfy our exact quantifiers and limits. Numerical examples or comparisons with Monte Carlo cannot substitute for that audit.

### 4. Nguyen, Dvijotham and Turitsyn (2019): closest power-specific theoretical predecessor

[Constructing Convex Inner Approximations of Steady-State Security Regions](https://doi.org/10.1109/TPWRS.2018.2868752), [arXiv1708.06845v3](https://arxiv.org/html/1708.06845v3), already uses input-affine equations, an inverse-Jacobian sensitivity term plus nonlinear remainder, structured uncertainty boxes and self-mapped regions. Its power representation uses logarithmic voltages and sparse branch nonlinearities. See equations 7–13, Section IV and Appendix A, Corollary 3.

The specialized numerical formulation uses admittance-type inputs with a power-interval conversion, so it is not automatically our constant-P/Q implementation. Its test limits are customized; reactive and thermal constraints are included only for cases below 300 buses. Its reported 1354-bus example therefore cannot be compared by bus count alone. The general input-affine theorem is highly relevant regardless of those implementation choices.

### 5. Lee, Nguyen, Dvijotham and Turitsyn (2019): sparse convex restriction

[Convex Restriction of Power Flow Feasibility Sets](https://doi.org/10.1109/TCNS.2019.2930896), [arXiv1803.00818v2](https://arxiv.org/html/1803.00818v2), develops sparse nonlinear basis functions, self-mapped polytopes and local dependency-based envelope construction. See Sections II-A/C and III-C/E. Avoiding enumeration of every global parameter/state corner is consequently not a new idea.

The displayed power-flow example varies active injections while reactive PQ data and PV voltage controls are fixed. The general formulation is broader, but extending that example to our paired P/Q directions and exact physical-output contract still needs an explicit implementation. We did not independently replay a code revision tied specifically to this paper.

### 6. Lee, Turitsyn, Molzahn and Roald (2021 version): robust convex restriction

[Robust AC Optimal Power Flow with Robust Convex Restriction, arXiv2005.04835v4](https://arxiv.org/html/2005.04835v4), Sections II-C/D and IV, treats robust existence and operating limits with uncertainty and active-power recourse. Lemmas 3–4 provide linear support bounds; Theorems 1–2 give sufficient feasibility conditions. Its ellipsoidal uncertainty is different from our product box, but box support for an explicit affine injection map is a standard extension. The single-slack choice is within its distributed-slack model.

This is the most practical available comparator: its official MIT repository is already pinned and locally runnable with disclosed compatibility and covariance corrections. The published mathematics should not be conflated with restrictions in that particular API.

## Why independent paired loads do not establish novelty

For each original load bus, one column of an affine forcing matrix contains its active and reactive changes. A separate column represents zero-Q injection at bus 78. Writing these columns explicitly gives an input-affine equation with a 100-dimensional box. Sharing a column between P and Q preserves their declared coupling; keeping the injection separate preserves independence. This algebra is compatible with general parameterized verification and input-affine self-mapping frameworks above. It does not require a new uncertainty concept.

Likewise, inverse preconditioning, interval residual and derivative defects, signed affine accumulation before taking absolute values, support-function bounds, and Taylor remainders are standard mathematical ingredients. Our sparse complex-exponential implementation avoids a tensor of all parameter-pair derivatives; that is a concrete implementation choice to measure, not by itself a discovery or scalability claim. This review has not exhaustively ruled out novelty in every low-level formula, and supplies no such novelty claim.

## What this implementation actually demonstrates

The combined, independently reviewed affine-v1 equation kernel and generator-v2 successor certify the complete stated domain for **one standard PGLib118 outage7 policy**. The equation proof uses 181 state coordinates and 100 uncertainty coordinates; its contraction upper bound is below 0.961547. The final generator recovery closes the five Q bounds that were inconclusive in v1; the independently checked Q85 upper enclosure is below22.994990687 MVAr against 23. These are sufficient enclosures, not exact extrema. [Equation review](INDEPENDENT_LOAD_AFFINE_KERNEL_REVIEW_v1.md); [output review](INDEPENDENT_LOAD_SIGNED_OUTPUT_REVIEW_v2.md).

The practical strengths demonstrated are:

- **A precise model contract.** Exact source literals, individual capability limits, both-terminal apparent-power ratings, taps, shunts, status, fixed commands and actual local demand are tracked explicitly.
- **A separate acceptance layer.** Floating candidates and solver statuses do not grant feasibility. Outward arithmetic includes the actual inverse and predictor defects, then checks the physical inequalities on the same accepted tube.
- **Reproducible input binding.** Immutable captured input bytes, dependency hashes, negative fixtures and independent replay prevent a result from silently describing different source/control data.
- **Useful failure distinctions.** An inconclusive bound, failed numerical proposal, certified point violation and full-domain impossibility have different meanings. Earlier failures remain available rather than being overwritten by a successful successor.

These are implementation and assurance achievements. The full trust base still includes the parser, proof code, arithmetic library, runtime and hardware; this is not proof-assistant verification. The 99 independent load ranges are a declared stress geometry, not a calibrated probability model. The source is a benchmark, not today's operating grid. No emissions reduction, utility adoption, dynamic security or general capacity maximum has been demonstrated. Expanded panel results have a separate integration review and are not used to inflate the scope of this assessment.

## What the available comparator establishes so far

The inspected official [PowerFlowCVXRS source](https://github.com/dclee131/PowerFlowCVXRS/blob/7f5bb658d6d648ec88e6d7fac1467c20fd86eb75/src/main.jl) is commit `7f5bb658d6d648ec88e6d7fac1467c20fd86eb75`; source SHA256 `0fa20d9a8e5bef621b327c9ee99e515c38833da2d063e0139813681f72fd7f36`. The 05:51 KST read-only refresh still found that head. The locked adapter already uses Julia 1.10.10, JuMP 1.32.1, PowerModels 0.21.7 and Clarabel 0.11.1. Its mathematical and compatibility diffs are preserved. [Prior source/API review](ROBUST_TOOL_MATCHED_COMPARISON_v1.md); refresh record (working file `../../notes/UPSTREAM_REFRESH_20261213.json`).

The unchanged routine uses active-load covariance directions and a prescribed reactive slope. Our independent extra injection and exact box need an explicit direction-matrix and support adapter. The unit Euclidean ball omits allowed box corners; a containing ellipsoid enlarges the problem. Neither substitution is a matched comparison. The regularized Q slope also needs the already demonstrated exact-ratio correction. These are concrete adapter issues, not proof that convex restriction cannot handle independent loads. No matched 118-bus robust optimization was run in this assessment.

There is already a caution against superiority claims: the earlier disclosed matched case9 CVXRS run proposed radius 0.2872878934661294, above our initial 0.2. A subsequent separate outward calculation certified that proposed radius using our verification machinery. The numerical run reported a near-feasible status; neither its status alone nor that cross-verification proves the solver's internal certificate exact or establishes a timing advantage. [Frozen result](case9_matched_comparison.zip) (see `result.json`); separate accepted-radius binding (local file `rgw_portable_certificates_v1.zip`) (see `target_binding.json`).

## One evaluation worth doing, and a stopping rule

[MATCHED_EVALUATION.md](MATCHED_EVALUATION_PROTOCOL_v1.md) specifies a single frozen source/policy/domain comparison. Adapt the corrected CVXRS uncertainty support to the exact box, preserve its own sufficient-condition family, and independently validate any positive certificate with outward arithmetic. Compare input agreement, accepted physical coverage, complete setup/proposal/check cost and failure reasons. Do not force the comparator through our stronger contraction condition or retune policies to favor either method.

If both methods certify the domain at similar complete cost, the sensible direction is a verification layer around established optimization tools, with stronger interoperability and diagnostics. Stop adding mathematical kernels solely to increase coordinates or bus count. If a matched evaluation reveals a meaningful accepted-coverage, replay-cost or source-fidelity advantage, predeclare a small holdout study before further development. A single win would justify that next experiment, not a general superiority claim.

For the climate project, the next practical question is whether an engineer could use such a checked result to change a real connection, reinforcement or operating study. That requires an authorized realistic model, an actual decision and comparison with the current workflow. None exists in this workspace yet. The present evidence justifies a bounded attempt to make trustworthy certificates useful; it does not justify treating benchmark proofs as impact already delivered.

## Evidence and search boundary

`PRIMARY_SOURCES.json` records exact primary links, versions, locations and short excerpts. `REVIEW_MANIFEST.json` binds this report and the inspected local evidence. This was a focused review of six mathematically close works plus their available official code, with a limited recent-source discovery check. No absence of a found API or repository is taken as proof of absence in the field. All author artifacts and environments were left unchanged.
