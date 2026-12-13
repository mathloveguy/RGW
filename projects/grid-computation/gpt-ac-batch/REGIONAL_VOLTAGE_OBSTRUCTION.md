# Regional voltage obstruction — reader copy

This is a reader copy of the frozen regional theorem, with one clarification distinguishing generator Qmax from the separately modeled shunt. The mathematical certificate and original source remain unchanged. Independent review: `grid_validation/regional_obstruction_review/REVIEW.md`, manifest SHA256 `167ca81739f2c2d7398c76d8765bbebc226dd49332221643318f14952b0bd9b9`.

# A voltage obstruction confined to five nodal balances

## Result

The original 81-row no-thermal contradiction for standard PGLib118 outage 184 can be reduced to **22 exact inequalities** involving nodal P/Q upper bounds at only

\[
\{76,77,78,79,118\}.
\]

Outside those five buses, the proof uses only voltage upper bounds at the four boundary buses \(\{69,75,80,82\}\). Their phases and supplies may be arbitrary. It uses no outside nodal balance or generator capability constraint.

After one exact adjustment of a pair-PSD support direction, the regional proof also needs **no thermal rating, no branch-angle limit, and no lower-voltage limit except the original minimum at bus 118**. It is valid throughout the unchanged parameter rectangle: active injection \(u\in[0,20]\) MW at bus 78 with zero Q, and common original P/Q demand fraction \(\delta\in[-0.001,0.001]\).

Its readable consequence is

\[
|V_{118}|\le 0.937376\ \text{pu},
\]

whereas the unchanged source requires \(|V_{118}|\ge0.94\) pu. The upper number is an outward rational bound. The stronger exact-coefficient calculation gives the outward bound 0.93737378 pu.

This is an incompatibility of necessary regional inequalities. It is **not** a predicted voltage of a physical operating solution. The original full network has no solution satisfying the retained source constraints in this scenario, so no actual violating state is inferred by the calculation.

## Region and physical quantities

Outage 184 removes branch 75–118. Bus 118 is then attached to bus 76 through branch 185; bus 76 reaches the rest of the network through branch 117 to bus 77. The additional core buses 78 and 79 form a nearby load pocket connected to buses 77 and 80.

```mermaid
flowchart TD
  subgraph boundary["Boundary voltages at most 1.06 pu"]
    b69["69"]
    b75["75"]
    b80["80"]
    b82["82"]
  end
  b69 --- n77["77"]
  b75 --- n77
  b80 ---|"two parallel branches"| n77
  b82 --- n77
  n77 --- n76["76"]
  n76 --- n118["118: minimum 0.94 pu"]
  n77 --- n78["78: injection 0–20 MW"]
  n78 --- n79["79"]
  n79 --- b80
```

The diagram shows physical connections, not assumed power-flow directions. It contains the ten surviving physical branches incident to the core; the two parallel 77–80 branches are retained separately in the exact current equations. The removed 75–118 branch is absent.

| Core bus | Original Pd (MW) | Original Qd (MVAr) | Existing Pmax (MW) | Existing Qmax (MVAr) |
|---|---:|---:|---:|---:|
| 76 | 68 | 36 | 0 | 23 |
| 77 | 61 | 28 | 0 | 70 |
| 78 | 71 | 26 | 0 | 0 |
| 79 | 39 | 32 | 0 | 0 |
| 118 | 33 | 15 | 0 | 0 |

The original demands total 272 MW and 137 MVAr before the common factor \(1+\delta\). The additional active injection is only at bus 78. The existing generators in this core have a summed Qmax of 93 MVAr. Separately, bus 79 has a source shunt BS of 20 MVAr at 1 pu, whose voltage-dependent contribution is retained in the exact equations. These totals give context; the proof retains the spatial branch coupling and does not replace it by an aggregate power deficit.

Every appearing bus has source voltage maximum 1.06 pu. The certificate allows all original controls within their limits, and even relaxes every lower generation bound, every outside nodal/generator restriction, and every lower voltage bound except that of bus 118. Enlarging that feasible set makes an infeasibility proof stronger. It does not assert that these relaxed states are operationally permitted.

The source remains the standard PGLib118 file with SHA-256

`b1af0833849040c04babc3700631cff0d9afa66b79c5d3e13ae79bdf516cec78`,

at commit `dc6be4b2f85ca0e776952ec22cbd4c22396ea5a3`. No source limit, electrical parameter or parameter-domain endpoint was changed.

## A compact exact scalar contradiction

The following finite-decimal constants are **exact rational values chosen in conservative directions**, not rounded approximations used as if exact. The verified regional inequalities imply

\[
\begin{aligned}
0.06557\,|V_{118}|^2\le{}&
0.0698911\,(1.06)^2+0.000005247\\
&-0.02107183521458
+0.00000618224493\,u
-0.02789758796231\,\delta.
\end{aligned}
\]

The right side is largest at the easiest corner for this inequality, \(u=20,\delta=-0.001\). At that corner it is exactly

\[
0.05761459423198231.
\]

The source lower-voltage requirement gives

\[
0.06557\,|V_{118}|^2
\ge0.06557(0.94)^2
=0.057937652.
\]

The two requirements differ by the exact positive amount

\[
\boxed{0.00032305776801769>0.}
\]

These quantities are weighted per-unit separating values, not MW or MVAr. The only physical conversion in the displayed bound is the final voltage limit. Exact rational comparison verifies

\[
\frac{0.05761459423198231}{0.06557}\le(0.937376)^2<(0.94)^2.
\]

Consequently the contradiction applies to **every** point of the rectangle without sampling it.

## How the regional inequality is obtained

Let \(P_i(V),Q_i(V)\) denote source-exact network injections in per unit, including all surviving branches incident to the core. The following positive weights are exact finite decimals:

| Core bus | Weight on P upper balance | Weight on Q upper balance |
|---|---:|---:|
| 76 | 0.011069766118 | 0.023263384571 |
| 77 | 0.000690413324 | 0.002107391852 |
| 78 | 0.000618224493 | 0.001869322302 |
| 79 | 0.000481129455 | 0.001402973371 |
| 118 | 0.014472883423 | 0.030976666840 |

Multiply the ten P/Q upper nodal constraints by these weights. Their summed right-hand side is exactly

\[
b(u,\delta)=-0.02107183521458
+0.00000618224493u-0.02789758796231\delta.
\]

This expression includes bus-76 Qmax 23 and bus-77 Qmax 70, the five original active and reactive loads, the source base 100 MVA, and the zero-Q injection at bus 78. The lower generator endpoints do not enter because only upper nodal rows are used.

For a bus pair \((i,j)\) and rational direction \(d=(d_R,d_I,d_D)\) with \(\|d\|_2\le1\), define

\[
K_d(V)=(1-d_D)|V_i|^2+(1+d_D)|V_j|^2
-2d_R\operatorname{Re}(V_i\overline V_j)
-2d_I\operatorname{Im}(V_i\overline V_j).
\]

This is nonnegative for every pair of phasors, with arbitrary angles. One proof uses the identity

\[
\|(2\operatorname{Re}(V_i\overline V_j),
2\operatorname{Im}(V_i\overline V_j),|V_i|^2-|V_j|^2)\|_2
=|V_i|^2+|V_j|^2
\]

and Cauchy–Schwarz. Each selected pair-PSD row is \(-K_d\le0\). It is not an approximation to a physical equation.

Add twelve such nonpositive weighted rows to the ten weighted nodal rows. Exact coefficient collection gives

\[
T(V)=\alpha |V_{118}|^2
-\sum_{j\in\{69,75,80,82\}}\beta_j|V_j|^2
+R(V)\le b(u,\delta),
\]

where the exact rational coefficients are stored in `regional_voltage_inequality.json`. Their descriptive values are

\[
\begin{array}{ll}
\alpha\approx0.06557001214312086,&
\beta_{69}\approx0.010478868442595407,\\
\beta_{75}\approx0.0053428774530714035,&
\beta_{80}\approx0.04179995118547945,\\
\beta_{82}=0.012269209457.&
\end{array}
\]

All remaining cross terms obey \(|\operatorname{Re}(V_i\overline V_j)|,|\operatorname{Im}(V_i\overline V_j)|\le V_{i,\max}V_{j,\max}\). Negative diagonal remainder terms are bounded with voltage maxima; positive diagonal terms are nonnegative and can be dropped without any Vmin. These elementary bounds give

\[
R(V)\ge-\varepsilon,\qquad
\varepsilon\approx0.000005246692167924532.
\]

Thus

\[
\alpha |V_{118}|^2\le\sum_j\beta_j|V_j|^2+\varepsilon+b(u,\delta).
\]

The short displayed contradiction rounds \(\alpha\) down to 0.06557, the positive boundary-coefficient sum up to 0.0698911, and \(\varepsilon\) up to 0.000005247. It then substitutes each boundary voltage maximum 1.06. All rounding directions and final squared-voltage comparisons are checked with integer/rational arithmetic.

### The one adjusted support direction

Initial greedy pruning retained a (1,0,0) support direction on pair 77–82. It left an imaginary-product residual that depended on the angle box. In the successor, its imaginary direction is set exactly to cancel that residual. Its real direction is the rational floor, at denominator 10^12, of the required square root. The direction is checked exactly inside the unit ball, so its PSD row remains universally valid. The row weight and the ten nodal weights are unchanged.

This single bounded adjustment removes the remaining branch-angle dependency. It is a refinement of standard PSD support inequalities, not a new physical law or a new relaxation method.

## Why the two-edge tail alone does not prove the obstruction

`local_feasible_witness.py` constructs exact Gaussian-rational solutions of the relaxed two-edge network 77–76–118. It imposes the original local balances at 76 and 118 with Pg76=0 and Qg76=23 MVAr, while treating bus 77 as an arbitrary supply boundary. At demand fractions −0.001, 0 and +0.001, every original local voltage, thermal and angle bound passes exactly.

For the highest-demand point, the voltage magnitudes are approximately

\[
|V_{118}|=0.94,\quad |V_{76}|\approx0.9542504628190107,
\quad |V_{77}|\approx1.0517217435445967.
\]

These are **local relaxation witnesses**, not full-network solutions. No original nodal or generator constraint at bus 77 is asserted by that construction. Its purpose is to show that the tail with a freely supplied boundary voltage can satisfy the local bounds. Adding the P/Q coupling at buses 77, 78 and 79 is what allows the smaller regional contradiction found here.

The result identifies a sufficient obstructing region. It does not prove that these five buses form a globally minimal inconsistent set. The deletion trials only address the finite available support family, and a failed deletion search is not a feasibility certificate.

## Search and verification record

The 81-row original remains unchanged. `propose_pruning.py` performs two bounded greedy deletion orders: one by increasing original row weight, one prioritizing buses away from the tail. It then attempts row deletion. All **85** LP/deletion trials, including unsuccessful removals and nonpositive exact rounded gaps, remain in `search_log.json`.

Both orders reach the same 22-row, five-nodal-bus certificate. A proposed floating dual is never accepted by LP status alone: its rounded rational weights are checked through exact box minimization and the authored source-bound point/rectangle checkers. The one later tangent adjustment is separately recorded.

`rotate_and_interpret.py` captures predecessor, source and code bytes before proof; verifies that nested point/extension reports consumed the generated candidate's exact hash; and compares the files again at completion. It reconstructs the regional coefficient identity, bounds every remainder term, checks all four corners, and proves the short scalar contradiction without floating arithmetic in any decision.

The local witnesses use exact complex rational arithmetic and independently evaluate the pi-circuit terminal currents. They are retained to document the limitation of a tempting but insufficient two-edge explanation.

The underlying voltage-product SDP/SOC supports and source-current model are established prior art, cited in `convex_cut_review/REVIEW.md`. This packet's contribution is a small, source-bound, interpretable certificate for this particular historical scenario. It gives no hardware recommendation, global optimal repair, current-grid diagnosis, transient stability result or climate-impact estimate.

## Reproduction

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 7 python rgw_execution/grid_theory/regional_obstruction/rotate_and_interpret.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 7 python rgw_execution/grid_theory/regional_obstruction/local_feasible_witness.py
```

The final proof does not require rerunning the floating pruning search. Every original search result and exact successor is included in the packet manifest. No source, original 81-row certificate or earlier frozen review was modified.
