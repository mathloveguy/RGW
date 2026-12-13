# Independent per-bus demand uncertainty: assessment before implementation

## Recommendation

Do not build a 100-axis certificate framework for the present fixed-control repair before checking the concrete adverse point identified here. At unchanged repaired outage-7 controls, official PYPOWER power flows at one prespecified sensitivity-selected corner exceed the original 9 MVAr Q92 limit. The most useful bounded next experiment is a source-exact equation-root and Q92-violation certificate at output 20 MW and that exact demand corner. Existing snapshot and physical-bound code can perform this experiment without a new optimizer or high-dimensional trusted code.

This is currently **numerical selected-root evidence**, not a certified violation and not a proof that every AC root or every possible control policy fails. The earlier common-demand rectangle remains certified. Nothing in this assessment changes its domain or physical source limits.

## Full proposed domain, without a hidden shrink

For each of the 99 source buses with a nonzero original demand, independently let

\[
(P_{d,i},Q_{d,i})=(P_{d,i}^0,Q_{d,i}^0)(1+\delta_i),\qquad
\delta_i\in[-1/1000,1/1000].
\]

P and Q at a bus share their multiplier, preserving that bus's original ratio. The 20 MW zero-Q source at bus78 is an independent injection and is not multiplied by demand uncertainty. Its output ranges over [0,20] MW. All 99 load coordinates, including those at generator buses, are retained. The source totals are 4242 MW and 1438 MVAr; the reduced fixed-type state has 181 coordinates. Including renewable output, this is a 100-parameter domain. The previously certified common-demand line is a subset.

The inspected source is `grid_baseline/capability_rating_v4/outage_007/conditional_outage_007.m`, SHA256 `e61b6321c408fc241a9143951dadf41d2014b770bf1d65ebddc17db18200805a`. Its unchanged policy hash is `c28683bc87cae3abe4036b5f4e3fd30b2305277b88b6bd596181d6dc8d8ef873`. The source has Q76max=33 MVAr and the frozen v4 shared rating changes. A later repair that changes only ratings has identical fixed-control equations; such a later source still requires its own binding audit before a physical-limit claim is transferred.

## Concrete numerical evidence

The protocol was written before these evaluations. At output 0, 10, and 20 MW, solve nominal demands, differentiate Q92 with respect to every relative demand multiplier, and solve exactly one sign vertex maximizing the linear Q92 prediction. Its opposite is also checked. No optimization or sign search was performed. All three outputs selected the same 71 positive and 28 negative demand multipliers.

| Output (MW) | Nominal Q92 (MVAr) | Adverse corner Q92 (MVAr) | Excess over 9 MVAr |
|---:|---:|---:|---:|
| 0 | 8.8973979502 | 9.0037977032 | 0.0037977032 |
| 10 | 8.9051582524 | 9.0115616181 | 0.0115616181 |
| 20 | 8.9129402561 | 9.0193472271 | 0.0193472271 |

All displayed power flows have full nodal residual below 8e-11 MVA in the independently stamped official PYPOWER equations. At the 20 MW adverse point, the reported voltage and thermal margins remain positive (about 0.000599955 pu and 0.942057 MVA); the least generator-Q margin is the Q92 excess. These are numerical diagnostics, not outward bounds. They do not prove the full cube or globally classify its roots.

At output 20 MW, the first-order Q92 variation under common demand is only 0.026545592 MVAr, whereas the independent cube's linear support is 0.106390760 MVAr, about four times larger. Common demand cancels physically different responses: increasing bus92 demand raises Q92, while increasing bus90 demand lowers it. Their Q92 derivatives are about +21.273979 and -18.180137 MVAr per unit relative multiplier. This is a substantive difference between uncertainty models, not just a weaker enclosure.

For reproducibility, `NUMERICAL_ASSESSMENT.json` records all 99 derivative values and every exact adverse multiplier. The complete original protocol is `PRESPECIFIED_PROTOCOL.json`; `diagnose.py` records input snapshots before and after its work. Three NPZ files retain numerical states and derivatives. Central finite differences in each selected sign direction agree with the analytic directional derivative to less than 2e-7 MVAr per unit multiplier.

### Local generator accounting matters

Let the reduced mismatch be calculated network injection minus specified injection. With a demand-direction matrix C, the state derivative is

\[
X=-J^{-1}C.
\]

Recovering Q92 requires

\[
\frac{dQ_{g,92}}{d\delta_j}
=B\,\operatorname{Im}(D_xS_{92})X_j
+Q^0_{d,92}\,1_{j=92}.
\]

Bus92 is PV, so its reactive demand is absent from the reduced reactive mismatch; the final direct local term is still required. Here it contributes exactly 10 MVAr per unit relative multiplier. Omitting it would understate the adverse corner by 0.01 MVAr and change the interpretation of the smallest violation. The diagnostic keeps this term explicitly and cross-checks recovered Q92 against official PYPOWER generator output.

## Exact existing code reuse

| Component | Reuse | Limitation |
|---|---|---|
| `grid_external/snapshot.py` | Immutable source/control/candidate capture, strict literal parser, exact source and fixed-policy binding | New demand source must be shown to differ only by the 99 declared multipliers |
| `grid_external/propose.py` | Floating point proposal at a declared exact point; uses ordinary power-flow Newton, not optimization | Its current public domain adapter is output plus common demand |
| `grid_external/verify_snapshot.py` | Source-exact zero-width rectangle equation proof and all original limit enclosures | A point certificate is not a full uncertainty-cube certificate |
| `grid_multivariate/constraints.py` | Generator-output recovery, including actual local demand; explicit certified-violation list | Two-axis predictor representation |
| `grid_exact/sparse_coefficients.py` | Exact source exponential coefficients and sparse state exponents | Needs a separate non-enumerative enclosure if all 100 predictor axes are introduced |
| `grid_exact/affine_bounds_v2.py` | Algebra for an arbitrary exact P/Q direction; explicit certified violations | An external-source/snapshot adapter would be needed for a new continuous direction rather than the existing pinned-case wrapper |

The present multivariate implementation explicitly requires two axes. `equations.py` has three quadratic monomials, six coefficient matrices, and a two-dimensional complex-box norm based on two non-equivalent vertices. `constraints.py` also uses the six coefficient slots and four affine vertices. Replacing the dimension by 100 without changing the enclosure method would create 5050 quadratic monomials and 5151 dense 181-by-181 derivative matrices: 168,751,911 Arb entries before other state. Vertex enumeration is exponential. This is not a small interface change.

One alternative, if later needed, is to retain only an output predictor and enclose the 99 load coordinates as an additive forcing box. Constant-power demand changes F but not its state derivative. The center residual support gains a computable row sum of absolute preconditioned demand coefficients. That avoids the large derivative tensor and retains all 99 independent ranges. However, generator-Q and branch bounds would then lose demand/state correlations, and the already small Q92 margin makes that method especially prone to inconclusive physical bounds. The numerical adverse points above are a more immediate obstacle for the present fixed policy.

## One bounded next experiment

Use the already recorded sign vertex at **output 20 MW**, with the full 99-entry vector of exact multipliers ±1/1000. Construct a separately named literal source in which only original Pd/Qd are multiplied by these exact factors, and bind the unchanged PG/VG policy to that new source. Set the output rectangle to [20,20] and common-demand rectangle to [0,0]. Reuse the existing proposer and snapshot verifier at 256 bits.

Success requires (1) a componentwise contraction/existence proof, (2) a lower outward bound Q92>9 MVAr, and (3) an exact source-difference audit showing that the point lies inside the declared independent cube. Report a selected fixed-control root with a violated Q limit. Do not label this full-cube AC infeasibility. If desired afterward, a separately declared one-dimensional affine path from nominal demands to the same vertex can link the root branch continuously; that extra claim is not needed for the first source-exact witness and would require its own proof.

This experiment is meaningful because a single certified adverse point can reject the proposed robustness claim for the retained operating branch. It keeps all prescribed uncertainty magnitudes and needs no additional nonlinear optimizer. Broad implementation should wait for its result and an explicit decision about whether Q92 control or capability is allowed to change.
