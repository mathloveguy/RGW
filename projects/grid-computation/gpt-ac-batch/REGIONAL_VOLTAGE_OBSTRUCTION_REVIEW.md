# Independent review of the five-bus regional voltage obstruction

## Decision and one wording clarification

**The frozen regional contradiction is mathematically and physically source-consistent.** Independently reconstructed local currents, exact polynomial coefficients, universal pair-PSD supports and conservative remainder bounds reproduce the claimed consequence

\[
|V_{118}|\le0.93737378<0.94\quad\text{pu}
\]

throughout the original full parameter rectangle. The shorter outward bound `0.937376` also passes. The statement is an incompatibility of necessary inequalities, not a predicted voltage of a physical solution.

One nonblocking wording clarification is needed in the source discussion: **93 MVAr is the sum of generator Qmax endpoints at buses 76 and 77. It is not all reactive support in the region.** Source bus 79 has `BS=20 MVAr` at 1 pu, supplying voltage-dependent reactive shunt power. The exact proof correctly retains that shunt; the independent reconstruction confirms its contribution. The phrase “existing reactive capability ... totals at most 93 MVAr” should therefore be read or restated as “the two generators' Qmax endpoints sum to 93 MVAr.” No mathematical correction is required.

The reviewed manifest is `grid_theory/regional_obstruction/REGIONAL_MANIFEST.json`, SHA256 `aa5e3e20a2790bb29ebd4231db2a33dee0df54c8fa2862f30fd74bf1a7f8b2b4`. The interpreter SHA256 is `be45f355d1112086b3a5b244def2f95512e9bca89ee3dcdc0881567aa6f15451`; final candidate SHA256 is `2fd7882b84201722810a8f5e2d8148ffd72b353d65d92c735191f02f09f20ba0`. All author files remain unchanged.

## Physical region and independent source reconstruction

The source is the original **standard PGLib118** benchmark, SHA256 `b1af0833849040c04babc3700631cff0d9afa66b79c5d3e13ae79bdf516cec78`. It removes zero-based branch 184, 75–118. This packet uses original Qmax76=23 MVAr, not the separately studied +10 MVAr modification.

The proof retains P/Q **upper** balance inequalities at core buses `{76,77,78,79,118}`. The exact surviving source branches incident to that core are rows `{117,118,119,120,121,122,123,124,127,185}`. Both parallel 77–80 rows remain. Their endpoint union is precisely the five core buses plus boundary `{69,75,80,82}`. No incident branch is silently discarded.

The audit independently parses the pinned literal source using the earlier strict parser, constructs complex pi-circuit terminal powers with separate Gaussian-rational arithmetic, and combines the ten weighted P/Q injections. It uses **81 exact polarization evaluations** to recover every coefficient of the real homogeneous quadratic on the nine buses: nine diagonal and two cross coordinates for each pair. Because the source currents are linear and powers quadratic in the phasors, this is exact coefficient reconstruction, not sampled feasibility evidence. No author model or row routine supplies these independent coefficients.

The reconstruction includes source line charging, both parallel lines, and core bus shunts. Generator upper endpoints and the five original P/Q demands give the independently reproduced right side

\[
b(u,\delta)=-0.02107183521458
+0.00000618224493u-0.02789758796231\delta.
\]

The additional source is active-only at bus 78 and is not multiplied by demand. The common multiplier is applied to original demands. Outside generator limits, loads and nodal balances do not enter this expression.

## Pair-PSD sign and tangent adjustment

For each selected direction `(d_R,d_I,d_D)`, the negative support row has diagonal coefficients `d_D−1` and `−d_D−1`, with cross coefficients `2d_R,2d_I`. Its negative is a Hermitian quadratic whose diagonal entries are `1−d_D,1+d_D` and determinant is

\[
1-d_R^2-d_I^2-d_D^2\ge0.
\]

These exact conditions make the quadratic nonnegative for **every** pair of complex phasors, without an angle assumption. All 12 selected supports and positive weights pass. Thus adding their nonpositive rows to the weighted nodal upper inequalities preserves a necessary inequality.

Only the direction of the 77–82 pair row changes from the predecessor. Its weight, all nodal weights and every other candidate field remain identical. Independently reconstructed coefficients confirm that the new imaginary direction cancels the old imaginary residual with the correct sign. The real direction lies on the denominator-10¹² grid and satisfies

\[
u^2\le1-v^2<(u+10^{-12})^2.
\]

The adjusted direction is therefore inside the unit ball by exact rational comparison. Its use does not depend on a floating square root or a branch-angle bound.

## Remainders, quantifiers and the readable contradiction

The independently collected residual has 26 nonzero coefficients and the form

\[
\alpha|V_{118}|^2-\sum_{j\in\{69,75,80,82\}}\beta_j|V_j|^2+R(V)\le b(u,\delta),
\]

with positive `α` and `β_j`. Every cross term in `R` is bounded using only `|Re(V_i conjugate(V_j))|, |Im(V_i conjugate(V_j))|≤VMAX_i VMAX_j`. Negative diagonal remainder terms use their source upper voltage bound. Positive diagonal terms can be discarded using `|V_i|²≥0`, without any source Vmin. All individual adverse terms and their exact sum match the stored report.

The independent proof does not call the author's angle-dependent hard-box minimizer. It separately uses only the nine source voltage maxima, all 1.06 pu. Four private dependency checks change thermal/angle restrictions, outside load/generation fields, generator lower limits and all lower-voltage limits except bus 118; the independently computed regional inequality and proof remain exactly identical.

The right side is affine on `u∈[0,20] MW`, `δ∈[−0.001,0.001]`, with positive injection slope and negative demand slope. Its largest value occurs at `(20,−0.001)`. All four exact corner results reproduce, so the result covers every point of the rectangle, not just its vertices.

The conservative finite-decimal inequality yields the exact comparison

\[
0.06557(0.94)^2=0.057937652
>0.05761459423198231,
\]

with positive difference **0.00032305776801769**. The audit verifies every rounding direction and both squared-voltage bounds exactly. These separating quantities are weighted per-unit values, not MW or MVAr.

## What is and is not assumed

The contradiction retains original branch impedances, taps and charging; the five core P/Q upper inequalities; voltage upper bounds on nine buses; and V118≥0.94 for the final contradiction. It uses no thermal restriction, branch-angle restriction, outside nodal or generator bound, generation lower bound, or other voltage minimum.

The boundary phasors and supplies may therefore be arbitrary subject to their voltage maxima. “Arbitrary phases” does not mean that the source transformer electrical parameters are changed. The result establishes a sufficient obstructing region in a relaxed problem. It does not establish a globally minimal inconsistent subsystem, a unique cause, or a minimal hardware repair.

## Independent two-edge witnesses and replay

At each of the three recorded demand fractions `−0.001,0,+0.001`, the saved rational phasors independently satisfy the local 76/118 balances on branches 117 and 185, with Pg76=0 and Qg76=23 MVAr. Their squared voltages, both terminal ratings and ±30-degree angle constraints all pass exactly. Reported terminal powers also reproduce from the separate current implementation.

These are three pointwise solutions of a **tail relaxation** with freely supplied boundary bus 77. They are not full-network solutions or a certificate for every intermediate demand. They nevertheless refute a universal tail-only contradiction at the demonstrated points, including the parameter extremes, and show why ignoring coupling through buses 77/78/79 is inadequate for this explanation.

The author interpreter and witness builder were replayed with only their output directory redirected into this review folder. The generated candidate bytes are identical; every regional mathematical/report field and dependency hash matches; the complete local-witness output is byte-identical. All frozen files were checked again afterwards. The floating pruning search was not rerun. Its 85 retained trials do not establish global minimality.

This is a source-specific mathematical diagnosis on historical benchmark data. It is not a present-day grid finding, an actual undervoltage operating state, a transient-stability result, or an emissions claim. Independent review here is by another AI process, not external engineering approval.
