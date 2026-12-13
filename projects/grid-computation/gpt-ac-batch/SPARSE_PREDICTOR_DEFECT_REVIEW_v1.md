# Independent review: source-sparse predictor defect

## Verdict

**PASS for the frozen arithmetic and equation-certificate scope.** No incorrectly tight bound was found. The author packet is `results/sparse_predictor_defect_v1/MANIFEST.json`, SHA256 `68ba783555f57b07363b211a41c07bc101179cf77a0d7b90718dc5833fe8c967`. The new bound implementation has SHA256 `fc77bb7383d9036a981c84b5cee1a64ad568e10a0ae2dd216dd9b0dfe1258819`.

This review concerns one replacement for the linear predictor-defect support on the unchanged outage 7, 181-state, 100-parameter certificate. It does not approve a new generic input interface or silently replace the separately frozen panel checker. All author files remain unchanged. Evidence is in `AUDIT.json`, `SPARSE_REPLAY.json` and `audit.py`.

## The inequality and its quantifiers

For the exact source derivative J0, affine predictor X, forcing C and numerical preconditioner B, define D=J0 X+C. For every simultaneous t in[-1,1]^100,

\[
|(BDt)_i|
\le \sum_j |(BD)_{ij}|
\le \sum_k |B_{ik}|\sum_j |D_{kj}|.
\]

The last expression is the new bound. It is valid for arbitrary B and X; neither B J0=I nor J0 X+C=0 is assumed. Cancellation inside each source residual D is retained before absolute values are taken. Cancellation through B is discarded, which can increase the bound. No dependence between coordinates is lost in a way that could make this support too small: the inequality covers the full Cartesian box.

The implementation computes each residual coefficient with outward Arb arithmetic, bounds its absolute value upward, sums each row upward, then multiplies by upward absolute bounds for B. Its `.upper()` operations preserve upper enclosures rather than introducing a nearest-rounded float. Nonfinite intermediates are rejected. This is an ordinary triangle-inequality majorant, not a new feasibility theorem.

The constant residual, nonlinear remainder and derivative-action majorant are unchanged. The derivative bound still includes I−B J0. For positive componentwise radius r, the same strict self-map and contraction gates therefore prove a root in every unchanged tube, unique there. A zero preconditioner cannot pass merely because its center defect vanishes: its inverse defect gives contraction bound1.

## Source derivative and independent reconstruction

The new sparse derivative differentiates each directed source term V_i conjugate(Y_ij V_j). A log-magnitude coordinate contributes once per participating terminal; an angle contributes +i at the first terminal and−i at the second. When i=j, the magnitude terms add and the angle terms cancel. Repeated indices are combined before projection to reduced P/PQ-Q rows. Only coefficients proved exactly zero are skipped; a ball that merely contains zero remains present.

The audit independently reconstructed the physical pi-circuit currents from literal branch resistance, reactance, charging, real taps, status and bus shunts. It did not use the new `source_jacobian`, its directed coefficients or the exponential E representation for its oracle. At384-bit precision it differentiated

\[
dS=dV\,\overline I+V\,\overline{dI}
\]

for every retained voltage coordinate. The fixed source has zero phase shifts; the independent helper explicitly enforces that restriction. This audit is not a new general phase-shifter validation.

All 32,761 reduced Jacobian entries overlap their independently computed counterparts; the maximum difference enclosure is below 2.825e−73. The new representation has 1,047 retained entries. All 18,100 forcing entries were separately checked against exact source fractions, including the negative zero-Q injection column and each shared P/Q load coordinate.

Using that independent Jacobian and exact binary64 X and B, the audit recomputed D, its row supports, and every coefficient of B D at 384 bits. For **all 181 rows**, even the upper endpoint of the independently enclosed coefficientwise support lies below the author's 256-bit sparse bound. The same stronger check also passes for the independently computed triangle expression. The smallest gap over the independent coefficientwise support exceeds 3.4000e−21.

The maximum source-residual row support is about 1.492882054e−16 and is explicitly retained. The maximum displayed support inflation is about 40.8527 relative to coefficientwise B D. This is harmless for this particular candidate because the linear residual is small; it is no guarantee that other candidates will survive the more conservative bound.

## Replay and targeted failures

Both dense and sparse 256-bit proof objects replay identically to the frozen results. Every derivative-action and contraction enclosure is unchanged. The sparse result retains contraction below 0.961547 and minimum strict self-map margin above 5.11845313e−12, on exactly the same source, controls, parameter domain, x0, B, X and radius bytes.

Six focused checks pass:

- X=0 reduces the residual to C; all 181 supports cover independently calculated exact-rational bounds.
- Splitting each forcing entry into two same-axis halves preserves the intended sum and the independent support bound. Small changes in interval widths are allowed; bit-identical radii are not a mathematical requirement.
- B=0 fails with contraction bound exactly 1.
- Perturbing one predictor entry by 0.01 fails while retaining a linear-defect support above 0.2116.
- Nonfinite B and nonfinite X each raise a finite-arithmetic error.

The audit captures every input and implementation hash in the frozen author's summary, verifies the packet members and final byte equality, and parses data from the captured buffers. No policy search, source change, radius adjustment or physical-output recomputation was needed. The earlier output theorem remains applicable to the same tube, but a broader integration change requires its own binding checks.

The retained initial audit logs record harness-only corrections: a NumPy/list comparison, attempting to deep-copy Arb objects, and an overly strict bit-equality expectation for reordered interval operations. None required an author-code change. The final audit uses explicit exception-based guards.

## Timing interpretation

The author's five alternating timing pairs compare only equation-bound evaluation on an already constructed exact state. The recorded median ratio is about 4.43; setup, candidate construction, physical limits, serialization and independent review are excluded. We inspected that scope and did not repeat the timing experiment. No end-to-end, solver-speed, large-case scaling or climate-impact claim follows.

The reported multiplication counts are proxies for the main linear-defect work, not full operation counts: n²p versus nnz(J0)p+n², with derivative construction, sums and common remainder work outside those proxies. The supported finding is that the safer, potentially looser sparse residual arrangement passes this unchanged certificate and reduces the author's measured cost for that one routine.
