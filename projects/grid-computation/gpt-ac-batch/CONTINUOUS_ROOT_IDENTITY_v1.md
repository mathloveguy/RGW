# Four outage-7 cells share the whole-rectangle parent root

**Proved:** all four certified cell roots equal the earlier whole-rectangle equation root at every applicable parameter. Only one correction-radius coordinate grows, by about 2.085 parts per million. Source, controls, physical bounds, parameter intervals, parent center, predictor and preconditioner remain unchanged. Earlier failed containment results are preserved.

The source is the frozen standard PGLib118 outage-7 conditional model: cell manifest SHA256 `37271b551becfc554ca787226895a1651fb363adcfd6743e4965d99381416638`. The rectangle is active injection u∈[0,20] MW at bus78, zero new Q, independently of common original P/Q demand fraction δ∈[−0.001,0.001]. All cells share one fixed PG/VG policy and fixed PV/slack equations.

## Exact inclusion

Write the parent tube as x_p+P_pξ+[−r_p,r_p]. In a cell, ξ=o+Aη for η∈[−1,1]² and diagonal A. Its tube is x_c+P_cη+[−r_c,r_c]. A sufficient enlarged parent radius is

\[
r_i^*\ge r_{p,i},\qquad
r_i^*\ge|x_{c,i}-x_{p,i}-(P_po)_i|
 +\sum_j|(P_c-P_pA)_{ij}|+r_{c,i}
\]

for every cell. Every input binary64 number is treated exactly as a rational. The proposer takes this componentwise maximum and rounds upward once; the verifier independently checks all 724 child-coordinate inequalities and181 parent inequalities.

Only state index121 changes. In the pinned181-state ordering this is log-voltage at bus9. Its new/old correction-radius ratio is exactly

\[
7737141375008641/7737125245533627
\approx1.0000020846857847<1.000003.
\]

This changes a proof enclosure, not actual voltage or a physical voltage limit. Direct evaluation of four parameter corners and both correction endpoints gives5,792 additional exact containment checks.

## Equality theorem

For each parameter, the old parent root and all applicable cell roots lie in the same convex enlarged tube E*. With unchanged B and D=diag(r*), the interval kernel verifies

\[
\sup_{x\in E^*}\|D^{-1}(I-BF_x(x;\xi))D\|_\infty
\le\kappa<1.
\]

The integral mean-value formula makes Tξ(x)=x−BF(x;ξ) contractive there. Any two AC roots x,y in E* are fixed points, hence their weighted distance is at most κ times itself. They are equal. This uses containment in a common uniqueness region, not merely overlap of enclosures.

`verify.py` freshly replays the parent, enlarged parent and four cells at256 bits. Parent and enlarged-parent equation proofs pass with contraction approximately0.5086489597834827. Their broad physical-inequality bounds remain inconclusive. Every smaller cell passes all modeled limits. Since the closed cells cover the full rectangle, root equality transfers those physical inequalities to the common parent root everywhere; it does not assert that all off-root points in the enlarged tube are feasible.

The enlarged self-map test also passes. Translating by the affine predictor gives a jointly continuous, uniformly contractive family on one fixed correction box. The unique fixed point therefore depends continuously on the parameter. This establishes one selected static branch within outage7, not dynamic stability, ramp feasibility or transitions between contingencies. Other AC roots outside this tube are not excluded.

## Reproduction and safeguards

Run `python rgw_execution/grid_theory/conditional_root_identity/verify.py`. Captured source/control/box/NPZ hashes must agree with every nested replay; kernel dependencies are captured before use, and completion bytes must match. All predecessor files remain unchanged.

`audit.py` rejects ten focused corruptions under normal Python and `python -O`: the old insufficient radius, changed parent center/predictor/preconditioner, NaN, infinity, zero/negative radius, complex input and float32 input. The historical failed sufficient test is reproduced; the separate outward enlargement resolves it.

The proof uses standard affine-box and contraction arguments and makes no novelty claim. Earlier union-only reports retain their historical scope; this separate packet supplies the stronger identity and continuity result.
