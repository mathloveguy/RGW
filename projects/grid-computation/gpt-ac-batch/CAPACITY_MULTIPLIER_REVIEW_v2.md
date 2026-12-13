# Independent review of the rational bus-multiplier capacity bound

## Decision and exact result

**The frozen certificate passes independent source, mathematical, arithmetic and input-binding review. No correctness blocker was found.** The certificate proves the necessary bound

\[
\sum_i C_i\ge
\frac{2211741308031108088037463271261080451169253881444459290176250127648343331427}
{4180985135583312365582974884991109302210333602517675831194000000000000000}
\ \mathrm{MW},
\]

approximately **529.0000409730076 MW**. A safely truncated short statement is **more than 529.00004 MW**. The exact improvement over the independently reviewed boundary-loss cut bound is approximately **9.2087980039795 MW**.

This is a necessary installed firm active-capacity bound for the pinned **PGLib118 API** source, with unchanged demands, existing-generator limits, branch parameters and ratings, requiring an AC-feasible response in the base case and every single originally online branch outage: 187 scenarios. Added resources can be placed at any original bus and separately dispatched within `[0,C_i]` in each scenario. It proves neither a feasible augmentation nor an AC optimum. The standard PGLib118 rectangle classification is a different source and experiment.

The reviewed packet manifest is `grid_theory/rational_potential/POTENTIAL_MANIFEST.json`, SHA256 `513f72439660fa25d8c5ce6b9541a7fdeafad025b8d41bd95aef136bd4efc0a2`. The checker SHA256 is `d36462deed9fe0b98787c09666db64469a89b90e9546c0ec004ceb90f7437437`; candidate SHA256 is `761bb222e94413419df3d0e7810e60d6f8ef3a1fb48d6daf722b74e02e950e16`. No author files or previous review files were changed, and no optimizer was run.

## Why the branch inequality holds, including reverse flow

Let `P_s` and `P_q` denote real powers in MW entering a passive branch at its two terminals. Label the terminal with smaller certificate multiplier as `s`, with multipliers `0 ≤ l ≤ h`. This is a mathematical labeling; it does not assume the direction of physical power flow. Write

\[
L=P_s+P_q=B r |I|^2\ge0,
\qquad a=\frac{r}{Bv_s^2},
\]

where `B` is baseMVA, `r` is per-unit series resistance and `v_s` is an upper bound on the series-side sending voltage magnitude. If `s` is the original from end, `v_s=VMAX_s/τ`; otherwise `v_s=VMAX_s`. A stored zero tap means `τ=1`. Ideal phase shifts preserve this real-power identity. Pure imaginary line charging adds no real-power term.

If `P_q ≥ 0`, then

\[
lP_s+hP_q=lL+(h-l)P_q\ge0.
\]

If `P_q < 0`, nonnegative loss implies `P_s>0`. The sending terminal apparent-power rating gives `P_s≤R`, and Cauchy–Schwarz gives `L≥aP_s²`. Thus

\[
lP_s+hP_q=(l-h)P_s+hL
\ge \min_{0\le p\le R}\bigl((l-h)p+ha p^2\bigr)=m.
\]

The minimum is nonpositive because `p=0` is allowed, so the same `m` also bounds the first sign case. This covers both import directions and the case where both terminals consume positive real power. It does not presume zero reactive power, negligible losses, or fixed voltage angles.

The independent arithmetic uses a completed square, not the author's clipped minimizer. For `d=h−l` and `ha>0`,

\[
m=ha\left[\max\left(0,\frac{d}{2ha}-R\right)\right]^2
-\frac{d^2}{4ha}.
\]

For `ha=0`, `m=−dR`. Equal multipliers give zero. All operations are rational for the pinned source and rational multipliers. The units are consistent: `a` has units inverse MW, while `m` is MW. Omitting baseMVA or the from-end tap would invalidate the calculation.

## Why several scenarios give one installed-capacity lower bound

For scenario `σ`, active balance at bus `i` implies

\[
u_i^\sigma=D_i-G_i^\sigma+
\sum_{e\ni i}P_{e,i}^\sigma+G_{S,i}|V_i^\sigma|^2.
\]

Multiply by nonnegative rational `π_i^σ`, use original `G_i^σ≤G_i^max`, and drop only nonnegative real-shunt consumption. The branch lemma yields a lower bound `b_σ` on `Σ_i π_i^σ u_i^σ`. Because `u_i^σ≤C_i`, `C_i≥0` and the checker requires `Σ_σ π_i^σ≤1` at every bus,

\[
\sum_\sigma b_\sigma
\le\sum_{\sigma,i}\pi_i^\sigma u_i^\sigma
\le\sum_i C_i.
\]

The current certificate selects seven outages and 18 positively weighted buses. Their supports are disjoint; the checker also supports overlapping supports when the exact summed coverage stays at most one. Both parallel branches between a source bus pair are counted independently. Outaged rows are omitted exactly once, and all other original online rows remain. The argument is valid for islanding as well as connected removals because it uses nodal balances and actual remaining branches, not a connected-network approximation.

Only seven selected scenarios are needed for a necessary bound on a problem that requires all 187 scenarios to be feasible. This does not certify any scenario's feasibility. Additional reactive, angle or operating constraints can only restrict the feasible planning set further; the proof does not claim they can be met.

## Independent implementation evidence

The audit uses the previously reviewed strict data-only PGLib parser, rather than the author's new regular-expression reader. It checks captured source bytes against SHA256 `8a2c3bc2f086181a67d786b93397477189563d3c5615fc47c7df063f5a64a7ef` and reproduces **4,493 numeric source values exactly** as rational numbers. The strict parser was previously cross-checked against official PowerModels. The new certificate decisions themselves remain standard-library rational arithmetic.

Using the completed-square formula, the independent audit reconstructs every selected scenario, live contributing branch, nodal total, edge value and aggregate coverage. **51 exact comparisons pass** for the selected certificate. The same computation makes another 51 exact comparisons for the all-one multiplier baseline, reproducing exactly `2920187203/5618000 MW`, the reviewed 519.791242969 MW boundary-loss bound. The complete checker replay equals the frozen proof object.

A separate Gaussian-rational complex arithmetic implementation constructs eight targeted circuit fixtures, giving **40 exact weighted inequality checks**. They cover forward and reverse transfer, both terminals consuming power, zero resistance, equal and zero weights, non-unity taps, a nonzero phase shift, reactive series impedance and line charging. They verify the exact terminal-loss identity and both terminal ratings before testing the inequality. One tap fixture delivers exactly 97.5 MW; omitting the tap would falsely cap it at 90 MW. These fixtures test implementation and sign conventions. The universal conclusion follows from the preceding theorem, not from sampled circuit states.

**Fourteen focused guard cases pass in normal Python and `python -O`.** They include cross-scenario coverage exceeding one despite individually legal weights, an arbitrarily small exact over-coverage, noncanonical bus/rational forms, Boolean inputs, unexpected capacity/source fields, duplicate outages, persistent candidate/source/checker mutations, and a transient A→B→A schedule covering all three backing paths during parsing and proof. The latter makes no subsequent live reads: source and candidate parsing consume captured A, and the matched result remains identical. No author file is physically modified by these tests.

All packet-owned and inherited file hashes are checked before and after the audit. `audit_results.json`, `audit_optimized.json` and the matched replay files contain the independent evidence. The earlier author arithmetic audit is preserved but is not substituted for this separate review.

## Scope and research status

The improvement comes from unequal mathematical multipliers on internal bus balances; these are not physical voltage magnitudes or control changes. Consequently the result does not conflict with the earlier small upper bound on further improvement achievable by tightening only the same independent boundary-edge caps. This certificate changes the weighted network argument and retains internal-transfer terms.

The search is a proposal method; its success status and objective tolerances are not evidence for the lower bound. The completed-square checker establishes the exact selected certificate without assuming that the multiplier search found the best certificate. Weighted balances, weak duality and lossy-flow inequalities are established ideas; this review supports a concrete source-specific certificate, not a priority claim.

The source is a historical benchmark with benchmark ratings. The bound is not a present-day network investment recommendation, a cost or storage-energy estimate, a dynamic-security certificate, a claim that only this much capacity is needed, or an emissions reduction. Changing ratings, adding lines, changing loads or using non-firm renewable credit requires a new problem statement. This is independent review by another AI process, not external engineering approval.
