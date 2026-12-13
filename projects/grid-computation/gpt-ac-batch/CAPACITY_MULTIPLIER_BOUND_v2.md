# Exact loss-aware capacity bounds from bus multipliers

## Result

A bounded search over rational bus multipliers strengthens the necessary total added firm active capacity for the pinned PGLib118 API benchmark to

\[
\boxed{\sum_i C_i\ \ge
\frac{2211741308031108088037463271261080451169253881444459290176250127648343331427}
{4180985135583312365582974884991109302210333602517675831194000000000000000}
\ \mathrm{MW}}
\]

or approximately **529.0000409730076 MW**. A conservative short display is **more than 529.00004 MW**.

The previously reviewed rating-only bound on the same seven disjoint regions was 482.29 MW. Accounting only for unavoidable boundary loss gave the exact bound 2920187203/5618000 ≈519.7912429690281 MW. The new multiplier certificate adds **9.2087980039795 MW** to that loss-aware bound. It does not prove that an augmentation of this size exists or is optimal.

The physical question is unchanged: choose nonnegative installed active capacities \(C_i\) at any original bus, then require an AC-feasible operating state in the base case and every one of the 186 originally online single-branch outages. Each scenario may dispatch its added sources independently with \(0\le u_i^\sigma\le C_i\); unchanged original demands, generator limits, topology outside the single removal, and branch ratings apply. Thus there are 187 scenarios in the full requirement. This certificate needs only seven of them to prove a necessary lower bound.

This uses **PGLib118 API**, source SHA-256

`8a2c3bc2f086181a67d786b93397477189563d3c5615fc47c7df063f5a64a7ef`,

at commit `dc6be4b2f85ca0e776952ec22cbd4c22396ea5a3`. It is separate from the standard-case infeasibility certificates. The source has 118 buses, 186 originally online branches and base 100 MVA. It is a historical benchmark, not an operational grid plan.

## Why nonbinary multipliers help

A cut indicator assigns weight one to buses inside a region and zero outside. Internal branch terminal powers then combine only into a nonnegative loss, which a simple cut proof discards. Allowing unequal positive weights within a region gives additional inequalities coupling its internal transfers and losses.

These weights are certificate multipliers, often called dual bus potentials. They are **not** electrical voltage magnitudes, angles or physical potentials. Changing them changes the mathematical certificate, not the operating policy or source data.

The pilot retained the same seven scenarios and disjoint support regions. Only 18 multiplier values were available to change; each stayed in [0,1]. This is a deliberately restricted proposal search, not a global optimization of all possible certificates.

| Outage row | Support buses | Boundary-loss cut bound (MW) | New weighted bound (MW) |
|---|---|---:|---:|
| 50 | 33,34,35,36,37,39,40,41,42,43 | 127.6057760768957 | 135.50921729937818 |
| 112 | 73 | 6 | 6 |
| 117 | 76,118 | 21.0024572801709 | 22.259911697039655 |
| 124 | 78,79 | 33.88300961196155 | 33.93091197658978 |
| 176 | 112 | 113.82 | 113.82 |
| 182 | 116 | 184 | 184 |
| 183 | 117 | 33.48 | 33.48 |
| **Total** | **18 distinct buses** | **519.7912429690281** | **529.0000409730076** |

The exact per-scenario values and every edge contribution are in `proof.json`. Their sum is used for the claim; rounded table entries are descriptive.

Earlier independent feasible branch witnesses limited any improvement from tightening just the seven original boundary-edge scalar caps to less than 0.0456 MW. The new 9.21 MW improvement does not conflict with that ceiling: unequal internal bus weights change the network certificate and include internal branch terms.

## Branch lemma with units and direction

Let a branch have source base \(B\) MVA, series resistance \(r\ge0\) per unit, finite positive apparent-power rating \(R\) MVA at both ends, and ideal transformer tap magnitude \(\tau>0\) at the source from end. The usual pi charging is purely reactive. Real power into the branch at its terminals is denoted \(P_f,P_t\) in MW. Series loss is

\[
L=P_f+P_t=B r|I_s|^2\ge0.
\]

Choose nonnegative dimensionless endpoint multipliers. Let \(l\le h\) be their values, with the lower-weight terminal labeled \(s\), the higher-weight terminal labeled \(q\). This labels endpoints for the inequality; it does not assume the actual direction of power flow.

The series-side sending voltage obeys \(|U_s|\le v_s\), where

\[
v_s=\begin{cases}
V_{s,\max}/\tau,&s\text{ is the original from end},\\
V_{s,\max},&s\text{ is the original to end}.
\end{cases}
\]

Define \(a=r/(Bv_s^2)\), with units inverse MW. If \(P_s\ge0\), then

\[
P_s=B\operatorname{Re}(U_s\overline{I_s})
\le B|U_s||I_s|,
\quad L\ge aP_s^2.
\]

The imaginary charging term does not affect this real-power identity. An ideal phase shift preserves real power and only changes the phase of the series-side voltage; its magnitude remains divided by \(\tau\).

For every actual branch state satisfying the voltage upper bounds and both apparent-power ratings,

\[
lP_s+hP_q\ge m_e(l,h):=
\min_{0\le p\le R}\{(l-h)p+ha p^2\}.
\]

**Proof, including reverse flow.** If \(P_q\ge0\), then

\[
lP_s+hP_q=lL+(h-l)P_q\ge0\ge m_e.
\]

If \(P_q<0\), then \(P_s=L-P_q>0\). The source-end apparent-power limit implies \(P_s\le R\). Therefore

\[
lP_s+hP_q=(l-h)P_s+hL
\ge(l-h)P_s+haP_s^2\ge m_e.
\]

This covers all real-flow signs. No presumed import direction, negligible-Q assumption or lossless approximation is used.

The minimum is rational whenever the inputs and multipliers are rational. If \(l=h\), it is zero. If \(h>l\) and \(a=0\), it is \(-(h-l)R\). Otherwise set

\[
p_* = \min\left(R,\frac{h-l}{2ha}\right),\qquad
m_e=(l-h)p_*+ha p_*^2.
\]

Equivalently, if \(2haR\le h-l\), use \(-(h-l)R+haR^2\); otherwise use \(-(h-l)^2/(4ha)\). The separate audit uses this latter piecewise form rather than the checker's clipped stationary point.

For \((l,h)=(0,1)\), the lemma is exactly the negative of the earlier receiving-power upper cap. For equal weights on both terminals it contributes zero, reproducing the discarded nonnegative internal loss of a simple cut. The weighted construction therefore contains the reviewed cut certificate as a special case.

## Network and multiple-scenario theorem

For each chosen scenario \(\sigma\), choose rational multipliers \(\pi_i^\sigma\ge0\) and require

\[
\sum_\sigma\pi_i^\sigma\le1\qquad\text{at every bus }i.
\]

Let \(D_i\) be unchanged source active demand, \(G_i^{\max}\) the sum of original online generator Pmax at the bus, and \(u_i^\sigma\) the added active output. Source bus conductances are nonnegative. Active balance gives

\[
u_i^\sigma=D_i-G_i^\sigma+
\sum_{e\ni i}P_{e,i}^\sigma+G_{S,i}|V_i^\sigma|^2.
\]

Multiply by \(\pi_i^\sigma\), sum buses, use \(G_i^\sigma\le G_i^{\max}\), discard only the nonnegative real-shunt term, and apply the branch lemma. It follows that

\[
\sum_i\pi_i^\sigma u_i^\sigma\ge
\sum_i\pi_i^\sigma(D_i-G_i^{\max})+
\sum_{e\text{ live in }\sigma}m_e(\pi_f^\sigma,\pi_t^\sigma).
\]

Because \(u_i^\sigma\le C_i\), \(C_i\ge0\) and total coverage is at most one,

\[
\boxed{\sum_iC_i\ge
\sum_{\sigma,i}\pi_i^\sigma(D_i-G_i^{\max})+
\sum_{\sigma,e\text{ live}}m_e(\pi_f^\sigma,\pi_t^\sigma).}
\]

The right-hand side is the certificate. It is valid whether an outage islands the system or leaves it connected. It remains necessary if further AC, reactive, operating or device constraints are imposed. It does not say those additional constraints can be satisfied.

The checker's assumptions are explicit: unchanged demands, original generator Pmax, unchanged ratings and branch parameters outside the declared removal, nonnegative series resistance and real bus shunts, ideal pi branches, positive source voltage maxima, and nonnegative added-capacity variables. An added line, changed rating, demand response, non-firm renewable credit or changed device model requires a separately declared problem.

## Proposal/checker separation and tests

`propose.py` is untrusted floating search. It uses L-BFGS-B and SLSQP with three starts each on each of seven fixed disjoint supports: 42 runs total, with a limit of 400 iterations per run. All 42 reported success; every status, iterate rounded to a rational vector, objective and message is retained in `search_log.json`. Future failed proposals must be retained in the same manner. Each coordinate is rounded to a denominator of 100,000,000 and clipped into [0,1]. The best **exactly checked** value per disjoint support is assembled.

`verify.py` depends only on Python's standard library. It captures source and candidate bytes, checks the exact source hash, parses decimal literals to rationals, checks every multiplier and coverage condition, and computes every edge and bus contribution exactly. Before reporting success it compares candidate, source and checker bytes with their initial snapshots. Floating conversion occurs only in display fields. No optimizer status, derivatives or tolerance enter the claim.

The all-one baseline candidate exactly reproduces 2920187203/5618000 MW. This is a useful algebra and scope regression, not an approximate numerical comparison.

`audit.py` independently recomputes the selected result with the prior frozen literal reader and the alternative piecewise branch formula. It also evaluates exact Gaussian-rational current states from the pi circuit: all 186 branches contribute six rated states, giving 1,116 states and 5,580 weighted inequality checks, including 54 states with non-unity taps. These are supplementary implementation checks; the universal guarantee follows from the lemma.

The audit includes an exact tap counterexample. With \(B=100,r=0.1,\tau=0.5,V_f=1,V_t=1.95,R=100\), the receiving real power is 97.5 MW. The correct weighted lower bound for multipliers (0,1) is −97.5 MW. Omitting the from-end tap would claim −90 MW and is false.

Fourteen invalid-input/snapshot cases reject under both normal Python and `python -O`: negative or over-covered weights, floating/NaN/noncanonical entries, Boolean or unknown outages, duplicate scenarios, unknown buses, empty declarations, wrong source hash, and candidate/source/checker changes at completion. Essential guards are explicit exceptions, not assertions.

## Prior art and research status

This is a concrete exact certificate built from established ideas: weighted balance, separable edge bounds and weak duality. Concave generalized flows have a long literature; see [Végh, Concave Generalized Flows with Applications to Market Equilibria](https://arxiv.org/abs/1109.3893). Modern edge-decomposed convex-flow formulations explicitly cover lossy power networks: [Diamandis, Angeris and Edelman, Convex Network Flows](https://arxiv.org/abs/2404.00765), and [Diamandis and Angeris, Solving the Convex Flow Problem](https://arxiv.org/abs/2408.11040). These primary sources were opened. No priority claim is made for bus multipliers, nonlinear network flows, dual decomposition, or this basic weighted-loss reasoning.

The contribution of this bounded experiment is a reproducible, source-exact strengthening of one necessary planning bound with an inexpensive independent checker. It does not measure actual renewable integration, climate impact, construction cost, required storage energy or dynamic reliability. It gives no AC-feasible capacity allocation and no global optimum. Enlarging multiplier supports, adding scenarios, or using stronger joint AC inequalities are possible later proposals; the current certificate remains valid without establishing any such search's optimality.

## Reproduction

The final check requires only standard Python and the pinned source file:

```bash
python rgw_execution/grid_theory/rational_potential/verify.py --candidate rgw_execution/grid_theory/rational_potential/candidate.json --output rgw_execution/grid_theory/rational_potential/replay.json
```

The historical baseline and search are retained as separate files. `propose.py` additionally needs NumPy and SciPy; rerunning it is not necessary to verify the selected bound. `audit.py` and its normal/optimized reports preserve the separate arithmetic, physical-circuit and rejection evidence. The packet manifest binds all delivered files and inherited source/helper dependencies.
