# Lean checks for the three-phase reference circuit

The [proof sources](lean/) establish the independent-box test, the single worst corner on a common interval and all three cap formulas in [R1](THEOREM.md), [SIGNED](SIGNED.md) and [R10](FRONTIER.md). The statements start with complex currents and voltages. No grid of dispatches or external numerical solver is assumed in the proofs.

## What is checked

The model in [RGWPhysical](lean/RGWPhysical.lean) has balanced source magnitude $220\le s\le240$ V, equal positive phase resistance $r$ and return resistance $\rho r$, with $0\le\rho\le1$ for the cap results. The equations are $I_i\overline{V_i}=P_i$ and $V_i=su_i+rI_i+\rho r\sum_j I_j$. The product form is equivalent to the division form on the required 200–260 V band. The negative-sequence test is $|u^TV|/3\le B$, with **no conjugation** of the source weights. A safe dispatch requires the existence of a physical solution meeting both constraints.

| Theorem in namespace RGW | Conclusion |
|---|---|
| [Circuit.acceptable_exists](lean/RGWPhysical.lean) | For each $|rP_i/s^2|\le0.0141$ there is a solution in the band. Every solution above the 200 V floor has these currents and voltages. |
| [Circuit.corners_iff](lean/RGWPhysical.lean) | For any three ordered, independent intervals in the domain, including singletons, testing every corner is necessary and sufficient. |
| [Circuit.frontier_iff and frontier_gap](lean/RGWFrontier.lean) | One high and two low endpoints decide a common interval. For normalized $l<h$ and $\rho>0$, the gap from the opposite type in normalized sequence magnitude exceeds $\rho(h-l)^2/3$. |
| [Circuit.export_exact and Circuit.import_exact](lean/RGWCaps.lean) | For $0<B\le1$ V the [export](THEOREM.md#4-exact-common-one-direction-limits) and [import](lean/RGWImport.lean) formulas include equality. Every larger one-direction limit fails. |
| [Circuit.unique_root and Circuit.signed_exact](lean/RGWCaps.lean) | The [quartic](lean/RGWQuartic.lean) has exactly one root in $(0,3B/s)$. It gives the largest signed limit in watts. |
| [Circuit.signed_transfer](lean/RGWRobust.lean) | Increasing source voltage, reducing phase resistance and reducing the neutral ratio, together or separately, preserve a passing signed allowance. |

At **230 V, 0.4 Ω, $\rho=1$ and $B=1$ V** Lean checks the following numerical conclusions.

| Allowed range per home | Result in watts | Checked by |
|---|---:|---|
| Export only | 1,770 exactly | [export_1770](lean/RGWNumbers.lean) |
| Equal export and import | 856.600450240132 passes, 856.600450240133 fails | [signed_bracket](lean/RGWBenchmark.lean) |
| Import through 1,300 W | Maximum export strictly between 384.205611037688 and 384.205611037689 | [asymmetric_bracket](lean/RGWNumbers.lean) |

Allowing every $s\in[220,240]$, $r\in[0.38,0.42]$ and $\rho\in[0,1]$ together at $B=1$ V gives a signed limit strictly between **780.084606125543 and 780.084606125544 W**. [robust_max](lean/RGWRange.lean) proves both directions for every nonnegative allowance. It checks the worst circuit at 220 V, 0.42 Ω and ratio 1.

## How the proofs work

1. [Existence](lean/RGWFlow.lean) uses a contraction on normalized currents with $|h_i|\le0.016$. Any root satisfying the voltage floor enters the same set. The source phasors, cancellation identities and conversion between amperes, watts and volts are explicit.
2. [Stability](lean/RGWStability.lean) bounds the current error in the sum norm by 1.25 times the power residual. [The secant proof](lean/RGWSecant.lean) uses only finite differences. For currents $x,y$ at powers differing on one phase, let $D=\sum|x_i-y_i|$. Their sequence sums differ by at least $0.7D$. Interpolated currents at fraction $t$ miss the true injection by at most $2t(1-t)D^2$ in sum norm. Correcting that error costs at most $0.24t(1-t)D^2$ in squared sequence magnitude. The chord gain is at least $0.49t(1-t)D^2$, leaving a positive margin of $0.25t(1-t)D^2$ for distinct endpoints and $0<t<1$. [Push each coordinate to an endpoint](lean/RGWCorner.lean) in turn. This avoids any implicit-function or differentiability assumption.
3. [Rotation](lean/RGWRotate.lean) and [conjugation symmetry](lean/RGWRepresentation.lean) leave two nonuniform types. [Zero-shift bounds](lean/RGWZeroShift.lean) and [algebraic comparison](lean/RGWCompare.lean) order them. [Reconstruction](lean/RGWRealize.lean) verifies the currents produced by each formula in the original normalized equations. [Strict midpoint comparison](lean/RGWMaximal.lean) rules out enlarging a tight box even beyond the proof domain by considering small changes on both sides of a tight coordinate.
4. [Rational witnesses](lean/RGWPoints.lean) give an independent check of the reference signed bracket. Each coordinate has form $a+\mathrm i\sqrt3 b$ with rational $a,b$. Lean checks nine residuals componentwise against $10^{-24}$ and uses stability to transfer each strict inequality to the solution. The asymmetric and parameter-box numbers use root enclosures and exact rational endpoint inequalities.
5. [Neutral comparison](lean/RGWNeutral.lean) uses the real reduction directly. For a normalized power reduction by $q\in[0,1]$, [scaling the old current](lean/RGWScaling.lean) and bounding its residual gives the sequence factor $q(1+0.3(1-q))\le\sqrt q$. This absorbs a source-voltage increase since normalized power varies as $r/s^2$.

## Reproduce

Use [Lean 4.19.0](https://github.com/leanprover/lean4/releases/tag/v4.19.0) and [Mathlib v4.19.0](https://github.com/leanprover-community/mathlib4/tree/v4.19.0) with the supplied toolchain and Lake configuration. In a fresh copy, with elan and Git available, run from the repository root.

~~~sh
cd projects/grid-envelopes/lean
lake update
lake exe cache get
lake build
lake env lean RGW.lean
~~~

[RGW.lean](lean/RGW.lean) prints the axiom dependencies. Each listed result uses only the standard propext, Classical.choice and Quot.sound. There are no proof placeholders, additional axioms or native evaluator shortcuts. The local checks used the pinned source archives, release dependencies and Mathlib cache in a separate build directory. No build products are required from this project.

These are AI-authored, kernel-checked mathematical statements for a synthetic circuit. They do not validate a physical feeder, other power-flow implementations, unequal phase resistances, line reactance or the IEEE numerical enclosures. Human review of the model and the correspondence between the intended and formal statements remains useful.
