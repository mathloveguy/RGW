# AC residual checks: two reproduced failure modes

**13 December 2026, KST. Authoring/review: GPT research session.**

**Evidence status:** mathematical derivations, executable numerical witnesses,
and independent AI implementation checks. No external expert review, deployment,
or emissions reduction. These findings concern checks in an experimental
pipeline; they are not claims that a published solver falsely declared a grid
safe.

## 1. Scope and why this question was selected

RGW is testing whether a useful computational contribution can enter an existing
power-system analysis workflow. A current published method uses a shared
reference Jacobian and small terminal corrections for AC N-1 power flow:
https://arxiv.org/html/2611.03012v1 . Its original Julia/CUDA archive could not
be obtained through the available reader in this session, and no GPU is present.
The code here is an independent CPU algebra experiment, not a reproduction of
the authors' implementation or hardware results.

The declared model has constant-power injections, one slack bus and fixed
PV/PQ types. It checks steady-state equations and specified controls. Generator
reactive limits do not change bus types. Connectivity, unsupported islands,
numerical failure and any reported inequality violations remain distinct.

The strongest accessible performance comparator is LightSim2Grid 1.3.2's native
batch contingency implementation, including KLU and its static-pivot variant.
Official PYPOWER 5.1.21 provides a separately implemented model/derivative
reference. Treating a Python prototype's improvement over another Python
prototype as an industry speedup would be unjustified.

## 2. Intermediate inverse-column residuals can accept a bad corrected step

For a terminal correction write J=A+UKV^T. Let z and W approximate A^-1 b and
A^-1 U. Form H=I+KV^T W, solve Hy=KV^T z, and return s=z-Wy. With exact small
solve, the exact identity is

    J s - b = (A z-b) - (A W-U)y.

Consequently, separately small errors in z and W do not establish a small
residual for the final direction. The coefficient y can amplify them. The
working proof also includes an inexact small solve, errors in reference inverse
applications, nonnormality, and the precise connection to inexact Newton.

### Standard benchmark witness

The pinned PYPOWER case57 contains a connected outage of branch 28-29
(zero-based branch row 39). Starting from the solved base case, direct
log-voltage Newton reaches its declared tolerance in four updates. At the state
after three exact updates, the following happens for an intermediate-column
stopping criterion with eta=0.1:

| Quantity | Observed value |
|---|---:|
| Source-column residual criterion at its first passing inner term | 0.0969853 |
| Corrected linear residual / current nonlinear residual | 2.20106187 |
| Nonlinear residual after taking the full candidate step / current residual | 2.20079551 |

The source criterion passes while the actual full direction does not satisfy
the intended inexact-Newton forcing condition; the nonlinear residual increases.
This was independently reproduced using official PYPOWER derivatives and dense
LAPACK solves. It is a visited state of a convergent direct-Newton trajectory.
It is not asserted to be a state visited by the published GPU implementation.

The development scan found other examples, but the single reproducible witness
is the principal evidence. A failure of this inner criterion is not a false
nonlinear convergence result: a final nonlinear residual check can still reject
or correct the candidate.

### Implemented check

For the Neumann recurrence the corrected residual can be recovered from its next
block without another application of the reference inverse. The implementation
uses that expression as an early-stop candidate, then directly recomputes the
current-J residual. The final guard matters in finite precision. In a separate
float32-inverse stress probe, the hot-start recurrence estimate was identically
zero while the true relative residual reached about 5.98e-6; ordinary residual
refinement substantially reduced it.

Adaptive forcing and low-rank numerical instability are established subjects.
The result here is a checked failure example and an implementation contract,
not a claim to have invented inexact Newton or iterative refinement. Relevant
prior work includes:

- Eisenstat and Walker, https://doi.org/10.1137/0917003
- Idema's power-flow thesis, https://diamhomes.ewi.tudelft.nl/~kvuik/numanal/idema_thesis.pdf
- Approximate SMW analysis, https://arxiv.org/abs/2504.04554
- Sherman-Morrison instability/refinement, https://arxiv.org/abs/2510.01696

### Stronger synthetic construction

The theory packet gives an exact algebraic family with intermediate residual
O(1/M) and corrected residual Theta(M), even with a well-conditioned full J and
a convergent Neumann series. A lossless three-bus AC realization can also have
an existing post-outage solution and the same amplification at a specified
trial state. Its extreme phase shifts and angles are not representative of an
operating network. In that construction the hot start is already a root, so no
claim is made that the published hot-start iteration visits the trial state.

## 3. Subtracting an outage can corrupt an independent residual check

A batch checker can cheaply use Y_k V_k = Y_0 V_k - DeltaY_k V_k. This avoids
building a sparse matrix for every row. In floating point, however, summing a
huge branch into Y_0 can discard smaller surviving contributions. Subtracting
the huge branch later cannot recover those bits.

The independent validation agent constructed a connected three-bus example with
a very large parallel branch. For V=(1,0.9,0.9), a zero-injection specification,
and removal of the huge branch:

- the unguarded subtractive checker reports zero residual and accepts;
- a canonical assembly from only the surviving original branch stamps reports
  residual 0.36 per unit and rejects.

A related example gives a false rejection: 0.2 from subtraction versus about
1.39e-16 from canonical rebuilding. These are deliberately extreme synthetic
numerical cases, not evidence of comparable errors in current grid operations.

### Implemented repair and qualification

The checker precomputes absolute original stamp sums. A disclosed heuristic
roundoff proxy uses their scale, actual voltage magnitudes, and the requested
tolerance. A large proxy or near-boundary verdict triggers source-stamp
reassembly that omits the outaged branch before summation. The topology builder
also has a conservative scale guard.

Both adversarial verdicts now agree with canonical PYPOWER rebuilding. Across
226 nominal outage rows spanning all nine pinned cases, the guard did not change
a verdict or trigger a rebuild; results agreed with the independently rebuilt
oracle. Twelve corruption/control fixtures and a tolerance-boundary test passed.

The proxy is an engineering guard, not a rigorously outward-rounded error bound.
Rebuilding and the residual evaluation remain floating-point computations.
Calling the result a formal mathematical certificate would be incorrect.

## 4. Validation and the pending runtime question

The independent model audit covered admittances, specified injections, branch
powers, reference conventions, transformer phase shifts, shunts, parallel
branches and nonconsecutive IDs. Matrix-free analytic Jacobian products and
terminal blocks were checked against official derivatives and finite differences.
The native batch comparator was separately checked for bus/branch ordering,
warm starts, islands and the distinction between per-unit and MVA tolerances.

Initial development timings do not establish an advantage over the native C++
batch implementation. A matrix-free implementation improves the experimental
Python path, but the compiled baseline remains much faster in the small-case
preflight. A frozen comparison on larger, previously unoptimized cases is the
next step. Failed candidates, fallbacks, preparation and checking costs will be
reported. If the native baseline wins, that negative result will be retained.

## 5. Reproduction and exact evidence files

The source packet contains:

- `grid_theory/CORRECTION_AWARE_RESIDUAL.md` and its rational/random checks;
- `grid_theory/probe_ac_residuals.py` and development records;
- `grid_validation/case57_forcing_verification.json` and its independent script;
- `grid_validation/cancellation_witness.py` and results;
- `grid_validation/roundoff_guard_audit_results.json`;
- `grid_validation/VALIDATION_REPORT.md`, `BENCHMARK_PROTOCOL.md`, and
  `CHECKER_SCOPE_AND_RATINGS.md`;
- `core/ac.py`, `core/batch_check.py`, matrix and matrix-free linear kernels;
- pinned test-case sources, original license headers and dependency manifests.

Test cases are benchmark data, not current operational networks. PEGASE cases
are explicitly fictitious and individually CC BY 4.0. Their current-limit and
converted-shunt caveats are preserved. A declared MVA check on a converted case
is not an assessment of an actual equipment rating.

**Next independent action:** complete the larger matched-model benchmark and
review the proposed checks against existing native checking APIs. A separate
subtask is developing analytic reactive-control fixtures against a maintainer's
published request. No external submission or contact has occurred.
