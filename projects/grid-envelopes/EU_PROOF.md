# R12 and R13 · Why a finite dispatch test can decide an entire range

[Decision tables, inputs and replay](EUROPEAN.md) · [Main checker](eu_box.py) · [Mixed case](eu_mixed.py) · [Reactive ratios](eu_reactive_proof.py)

The question is whether **every** independent choice admits bus voltages in the specified band. The argument first isolates one solution for each choice and excludes any other acceptable solution. Next it bounds the effects of individual customers. Finally it identifies which effects actually need a definite sign near a voltage limit.

## 1. Circuit and normalization

Use the 50 Hz IEEE v2 CSV data. [The reader](eu_case.py) checks the archive hash, topology and profile identities. There are 905 three-phase edges below bus 1, each with zero shunt capacitance. The line impedance matrix in ohms is

$$
Z_e=\ell_e\left(z_{1,e}I+\frac{z_{0,e}-z_{1,e}}{3}J\right)
$$

where $J$ is the three-by-three all-ones matrix, $\ell_e$ is in km and the complex sequence impedances are in ohms per km. Use equal positive and negative sequences. The 11 kV source is balanced at 1.05 pu. The delta to grounded-wye transformer is 800 kVA, 11 kV to 416 V, with 0.4% series resistance and 4% leakage reactance. Use a fixed ratio, zero magnetizing current and no auxiliary shunts.

Take the source's 3,000 A three-phase short-circuit current at nominal voltage and [OpenDSS's default positive-sequence X/R of four](https://opendss.epri.com/Properties19.html). Its positive-sequence modulus referred to the low side is $(416/11000)^2\,11000/(3000\sqrt{3})$. The ideal delta blocks upstream zero-sequence current, so the 5 A single-phase source parameter does not enter. One way to see the projection is to multiply the cyclic phase-difference matrix by its transpose and divide by three, obtaining $I-J/3$. The equal positive and negative impedances commute with the sequence rotations. The combined head impedance is

$$
Z_h=\frac{416^2}{800000}(0.004+0.04\mathrm{i})I+
\frac{416^2(1+4\mathrm{i})}{11000\cdot3000\sqrt{51}}(I-J/3).
$$

For output bus-phase $i$ and customer $j$ let $Z_{ij}$ be the corresponding phase entry of $Z_h$ plus the line matrices on their common path from bus 1. A load current contributes to exactly those path drops. This gives 2,718 output rows and 55 current columns. Write $b(j)$ for the row where $j$ is connected.

Let $u_i$ be $1,\exp(-2\pi\mathrm{i}/3),\exp(2\pi\mathrm{i}/3)$ on phases A, B, C. Remove the common transformer displacement. Divide each physical voltage phasor by its own unloaded value $1.05(416/\sqrt{3})u_i$ to get $x_i$. Actual per-unit magnitude is then $v_i=1.05|x_i|$. For imports $p_j$ in kW and lagging $t_j=Q_j/P_j$, substituting the constant-power currents gives

$$
K_{ij}=\frac{3000}{(416\cdot1.05)^2}\, Z_{ij}
 \frac{u_{b(j)}}{u_i}(1-\mathrm{i}t_j),\qquad
x_i=1-\sum_j K_{ij}p_j C_j,\qquad
C_j=\frac{1}{\overline{x_{b(j)}}}.
$$

At the IEEE peak the customer powers are $P_j$. To include the observed decimal conversion, enclose each reference power by $P_j(1\pm10^{-7})$. Use $t_j\in[0.3286840,0.3286842]$ for 0.95 power factor, dividing both endpoints by 1,000 on B and C only in the packaged comparison. R13 uses the IEEE case with $t_{29}=3/4$ exactly. A customer's ratio stays fixed as its power varies. The input [audit](eu_case.py) checks the enclosures against the wheel as well as the exact IEEE ratio.

## 2. Existence, uniqueness and sensitivities

Take $M=2.20$ for R12 and $M=1.527$ for R13. For each fixed realization of the reference powers set $c_j=M P_j$, $A_{ij}=K_{ij}c_j$ and $p_j=c_j f_j$. At multiplier $\lambda$, $0\le f_j\le\lambda/M$. These ranges are nested. The following bounds hold over the entire unit cube of $f$.

| Input | Upper bound on maximum row sum of $\lvert\Re A\rvert+\lvert\Im A\rvert$ |
|---|---:|
| IEEE | 0.194783476 |
| Packaged | 0.195605479 |
| Mixed | 0.153180261 |

The checker also bounds every $|K_{ij}|$ by 0.006. In the maximum complex modulus norm, the map on the 55 loaded rows takes the closed radius-0.30 ball about one into itself since $0.20/0.70<0.30$. Its Lipschitz constant is at most $0.20/0.70^2<3/7$ by subtracting reciprocals. The same estimates hold on every output. Contraction yields a unique fixed point in the ball. Any solution satisfying even the 0.90 floor would have all loaded $|x|\ge0.90/1.05$, hence $|x_i-1|\le0.20(1.05/0.90)<0.30$ everywhere. A failing fixed point therefore cannot hide a different solution that passes.

The contraction derivative has norm below one, giving differentiability by the real implicit function theorem. For $G_{ij}=\partial x_i/\partial p_j$,

$$
G_{ij}=-K_{ij}C_j+
\sum_l A_{il} f_l C_l^2\,\overline{G_{b(l)j}},\qquad
h_{ij}=\Re(\overline{x_i}G_{ij})=\tfrac12\frac{\partial |x_i|^2}{\partial p_j}.
$$

Each derivative column is bounded by $0.006/(0.70(1-3/7))=0.015$ in the same norm. Start with rectangles enclosing the state ball and with each component of $G$ in $[-0.02,0.02]$. Substitute the equations with outward bounds nine times for the loaded states and then nine times for the loaded derivatives, followed by the output evaluations. Each substitution contains the exact values by inclusion. No interval convergence test is used.

## 3. Retaining ambiguous signs

For each output row $i$, the candidate low dispatch $d_i^-$ uses only customers on its phase at their allowed maximum. Its complement $d_i^+$ is the candidate high dispatch. The expected sign of $h_{ij}$ is negative on the same phase and positive otherwise. With enclosure $[l_{ij},r_{ij}]$ define $m_{ij}=-r_{ij}$ on the same phase and $m_{ij}=l_{ij}$ otherwise. Set

$$
E_i=2(1.05)^2\sum_j c_j\max(0,-m_{ij}).
$$

Follow a coordinate path from $d_i^-$ to any permitted $p$. Reducing same-phase power and increasing other power can only hurt the lower bound by the adverse part of each partial derivative, integrated over at most $c_j$ kW. Reverse the directions for the upper bound. Thus

$$
v_i(d_i^-)^2-E_i\ \le\ v_i(p)^2\ \le\ v_i(d_i^+)^2+E_i .
$$

This works even where the partial derivative changes sign. Across 149,490 output-customer pairs, 11,818 signs on 1,853 rows are initially unresolved for IEEE and 2,447 on 683 rows for the packaged data.

### R12 boundary argument

For each of the four brackets $[L,U]$ in [the table](EUROPEAN.md), the checker establishes the following.

1. At $L$ the bounds with $E_i$ pass for all rows. Every smaller box therefore passes.
2. At $U$ all constraints except the listed ones pass with the same error allowance. Each listed one has an explicit violating phase pattern. Every unlisted constraint remains satisfied between $L$ and $U$ by nesting.
3. For a listed lower constraint at 639B, the global signs permit moving 53 customers to their adverse endpoints, leaving only LOAD1 and LOAD3 on A unresolved. Enclose the resulting face with B fractions in $[L/M,U/M]$, the two unresolved fractions in $[0,U/M]$ and all others zero. The recomputed $h$ for both customers is above $0.000011$ per kW in each of the three brackets. They minimize the voltage when idle. For the listed upper constraints at 604C, 616C, 617C, 618C, 626C, 633C and 639C, the global signs already suffice. A and B at full allowance maximize those voltages with C idle.
4. The globally strict signs on every active column of the respective adverse dispatch show that the violating pattern stays violating as the multiplier increases from $U$ to $M$. This last step matters because a test of fully active phases changes its tested points as the multiplier changes.

Consequently in each bracket the only remaining inequalities are decided by grouped patterns. The all-off point is always at 1.05 pu. The converse is immediate since every grouped choice is permitted. This proves the stated equivalence for each band, without claiming equality of every voltage extremum.

### R13 boundary and common fractions

For the altered LOAD29, direct rectangle bounds give $v_i\le1.089370939$ everywhere. The real part alone proves the lower limit except on 24 phase B rows. On each such row the global signs first put B at its maximum, C at zero and all A customers except LOAD29 at zero for a minimum. For B fractions in $[1.5048/M,1]$ and any LOAD29 fraction, the upper bound on $h_{i,29}$ is $-0.000002909$ per kW. Fully activating LOAD29 minimizes every remaining row on this face.

At 1.5048 the minimum for this dispatch is in [0.950005101, 0.950005642]. At 1.5050 it is in [0.949990622, 0.949991166]. The reduction holds for every multiplier from 1.5048 through 1.527. Smaller boxes pass by nesting.

At 1.515 instead allow all A customers a common fraction $s$ of their current allowance. The signs still put B fully on and C off. Divide $[0,1]$ into eighths. At the left endpoint of each eighth evaluate the row voltages. As $s$ increases within that eighth, every A customer except LOAD29 can only help. Subtract at most

$$
2(1.05)^2\max(0,-l_{i,29})c_{29}/8
$$

from the squared left-end voltage. This gives a lower bound of **0.950180374** pu across the 24 rows. The independent dispatch fails. At 1.5265 the separate check directly encloses all eight grouped corners and the violating common fraction of one fifth on phase A.

## 4. What the arithmetic establishes

- **Inputs.** Use exact rational CSV decimals and integer square roots for bounds on $\sqrt{3}$ and $\sqrt{51}$. The real and imaginary parts of each coefficient are multi-affine in the bounded sine, source resistance and $t_j$. Endpoint evaluation suffices.
- **Intervals.** Use integer endpoints scaled by $10^9$, rounding down and up at each division. Matrix multiplication splits each midpoint into positive and negative parts, then adds the coefficient radius times the largest input magnitude as an error on each side. Row bounds protect the signed 64-bit dot products. The reciprocal uses $x/\lvert x\rvert^2$. In the starting rectangle the real part of the reciprocal decreases with the real part of $x$ at fixed imaginary part. Bound the imaginary numerator with the appropriate denominator endpoint for its sign.
- **Fixed dispatch.** Floating iteration proposes a center $y$ on the loaded rows. Round it to the integer grid and verify ball membership. Recompute the image at this center with rational reciprocals and outward products. If the loaded residual is bounded by $r$, the true state differs from $y$ by at most $r/(1-q)$ with $q=3/7$. Each output differs from its image at $y$ by at most $qr/(1-q)=3r/4$. Include the width of the image enclosure itself and finish with integer square roots.
- **Scope.** These inequalities and implementations were checked by the authoring AI. The [DSS comparisons](EUROPEAN.md#solver-comparisons) are numerical checks of chosen points. Independent review should prioritize the source model, phase rotation, interval operations, derivative signs and transfer of the boundary argument to the continuous ranges.

## 5. R15 · Independent reactive ratios

Now each customer also chooses its ratio $q_j=Q_j/P_j\in[q_-,q_+]$, independently of its power. Here $q_+=\sqrt{39}/19$ is 0.95 lagging, enclosed as in section 1, and $q_-$ is $0$ or $-q_+$. Let $K^0$ be the coefficients of section 1 at unity power factor. Then

$$
x_i=1-\sum_j K^0_{ij}(1-\mathrm{i}q_j)\,p_jC_j .
$$

Take $M=2.00$ for lagging ratios only and $M=1.60$ with leading allowed. With every ratio left as an interval the row-sum bounds are 0.197361989 and 0.193309327, and every $|K|$ is below 0.0052. Section 2 therefore holds unchanged, for any ratios.

**Sensitivities.** For a scalar $\rho$ let $G^{(\rho)}$ solve the recursion of section 2 with direct term $-K^0_{ij}(1-\mathrm{i}\rho)C_j$. In the sum, $A$ carries each customer's own ratio. Then $\partial x/\partial p_j=G^{(q_j)}$. At a fixed input $G^{(\rho)}$ is affine in $\rho$, so $h^{(q_j)}$ lies between $h^{(q_-)}$ and $h^{(q_+)}$. Enclose these two with thin direct terms and the ratio interval only in $A$. Similarly $\partial x/\partial q_j=p_jG^{Q}$, where $G^Q$ has direct term $\mathrm{i}K^0_{ij}C_j$. Folding the ratio interval into the direct term instead would blur the angle of $K_{ij}$ by up to 36°. Keeping it thin narrows the unresolved power signs over the whole box from 27% to 22% with lagging ratios and from 56% to 42% with leading allowed. The faces below resolve the rest.

**Paths.** Start from a phase-pattern vertex. Move each customer's ratio first and then its power. A ratio move changes nothing while the customer is off. While it is on, the move costs at most $2(1.05)^2c_j(q_+-q_-)$ times the adverse part of $h^Q$. Power moves cost what section 3 states, using the hull of the two endpoint enclosures when the ratio is free.

**Faces.** Suppose some coordinate's derivative on row $i$ has a definite favourable sign throughout the current face. Then every point of the face maps to one with that coordinate at its favourable endpoint, without hurting the row. The row's extremum therefore lies on the smaller face. Re-enclose the derivatives on that face and repeat. Fixed ratios now use their own endpoint, and fixed powers are thin intervals. After at most ten rounds, apply the allowance of section 3 to the coordinates still free. Only rows that fail the whole-box allowance need this.

**Brackets.** For each row that fails at $U$, reduce over the union of faces for all multipliers in $[L,U]$, with active fractions in $[L/M,U/M]$. Every coordinate must become fixed at a single phase pattern. The pattern's active power derivatives must also keep their sign for fractions in $[U/M,1]$, so the violation persists up to $M$.

| Ratios, cap | Band (pu) | $[L,U]$ | Rows needing a face | Decisive pattern | Rows decided |
|---|---|---|---:|---|---|
| 0.95 lagging to unity, 2.00 | 0.95–1.10 | [1.5266, 1.5269] | 1 | B at 0.95 lagging | 639B |
| | 0.90–1.10 | [1.9560, 1.9561] | 91 | A at 0.95 lagging, B at unity | 604C, 616C, 617C, 618C, 626C, 633C, 639C |
| 0.95 lagging to 0.95 leading, 1.60 | 0.95–1.10 | [1.5266, 1.5269] | 160 | B at 0.95 lagging | 639B |
| | 0.90–1.10 | [1.5475, 1.5476] | 110 | A at 0.95 lagging, B at 0.95 leading | the same seven |

At $L$ every row passes both limits. At $U$ every other row passes, and the listed rows fail at the pattern by enclosure. Nesting and the bracket step then give the result. For every multiplier up to $M$, all independent choices of powers and ratios satisfy the band exactly when the decisive pattern does. The checker stops on any unresolved row, free coordinate or sign change. Section 4's scope applies, and the endpoint hull and face reduction are new steps for review.

## 6. Independent AI review (15 December 2026)

A separate AI review inspected the IEEE source files, the head-impedance derivation, `eu_box.py` and `eu_reactive_proof.py` line by line, replayed `eu_reactive_proof.py` from the verified IEEE archive (exiting 0 in 81 s with identical brackets, face counts 1, 91, 160 and 110, and ray bounds), and ran adversarial numerical tests on the interval primitives and derivative enclosures.

- **Circuit and source model against IEEE GridLAB-D.** Comparing the section 1 model directly against IEEE's GridLAB-D peak snapshot (`Solutions/GridLAB-D/Snapshots/Snapshot_566min_On Peak.xlsx`, not previously compared) matches all 2,718 bus-phase voltage magnitudes to **0.000034 V** (maximum error at 899B; 0.5 μV at bus 1), whereas OpenDSS's snapshot differs from both GridLAB-D and section 1 by 0.00172–0.00175 V. Raw `Source.csv`, `Transformer.csv` and `Draft.docx` confirm that the transformer's 0.4% resistance is total series resistance (doubling it shifts peak voltages by 0.128 V) and that the ideal Dyn1 $(I-J/3)$ projection with `ISC3 = 3,000 A` and `X/R = 4` matches IEEE's GridLAB-D benchmark (an infinite HV bus shifts peak voltages by 0.239 V, and `X/R = 10` shifts them by 0.046 V).
- **Engineering caveats on the benchmark specification.** First, on the European 230 V nominal base (rather than the $416/\sqrt{3}\approx240.18$ V transformer base used in the per-unit bands), the unloaded 1.05 pu source is already 252.19 V ($1.0965\times230$ V), and the unscaled peak at 639C is 254.73 V ($1.1075\times230$ V), above EN 50160's +10% ceiling. Second, OpenDSS's default `Vminpu = 0.95` on 230 V (218.5 V = 0.9097 pu on $416/\sqrt{3}$ V) would revert constant-power loads to constant impedance above the 0.90 pu floor unless lowered as in [`eu_dss.py`](eu_dss.py) (`vminpu=0.75`).
- **Interval arithmetic and R15 proof steps.** Line-by-line inspection confirms `kq = -i K0`, affine endpoint-hull soundness of $h^{(q_j)}$ at fixed $(p,q)$, soundness of updating `qstate` before `fstate` in `reduce()` (the second pass operates on a valid sub-face), path-integral unit and outward-rounding soundness in `allowance()`, and ray monotonicity in `bracket()`. One minor hardening item: `bracket()` prints each failing row's decisive pattern without asserting that all failing rows share the same pattern (all seven failing rows print the identical pattern in the replay).
- **Adversarial numerical checks.** Zero enclosure violations across 2,000 boxes ($\approx 18{,}000$ points) of `eu_box.reciprocal` compared against 50-digit `mpmath`, across 200 interval matrices (10,000 dot products) of `eu_box.apply` within the domain bound, and across $\approx 9$ million independent $110\times110$ analytic real-Jacobian evaluations checked against both the whole-box and all four decisive-face derivative enclosures of `eu_reactive_proof.py`.

This is an independent AI review, not human domain sign-off. The constant-power/constant-impedance engineering assumptions at scaled loads remain benchmark choices.

## 7. Sensitivity-grouped certificates for heterogeneous power factors

[`eu_screen.py`](eu_screen.py) generalizes sections 2–5 to certify continuous independent ranges $[0,\lambda P_j]^{55}$ when each customer has its own constant power factor $q_j = Q_j/P_j$ (the eight heterogeneous constant-power cases from [`eu_measured.py`](eu_measured.py): Bokhari Summer A–F and NREL OCHRE mix seeds 101–103 on 0.95–1.10 and 0.90–1.10 pu).

- **Wider contraction ball.** With diverse customer PFs up to `cap` $\in [1.50, 2.22]$, the row-sum norm $R = \max_i \sum_j |A_{ij}|$ reaches $0.2146$ (`OCHRE mix seed 101` at 1.82), slightly above section 2's $0.20$. Enlarging the normalized state rectangle from radius $0.30$ to $r = 0.33$ ($m = 1 - r = 0.67$) preserves monotonicity of $\operatorname{Re}(1/\bar x)$ since $0.67 > 0.33$, and every case verifies in exact rationals $R/m < 0.33$, $q = R/m^2 < 1/2$, $R\cdot(1.05/0.90) < 0.33$ and $K/(m(1-q)) < 1/40$, giving a unique solution and contraction error bound $r_{\text{res}}/(1-1/2)$ with $q_{\text{num}}/q_{\text{den}} = 1/2$.
- **Row-wise face reduction, union-bracket verification, and 1-coordinate sub-face splitting.** Every row failing the whole-box linear-path allowance is iteratively reduced by fixing coordinates whose derivative enclosure on the remaining face has a definite favourable sign. For six of the eight cases, iterative face reduction over the union multiplier bracket $[L, U]$ fixes all 55 coordinates to a single sensitivity-grouped pattern, strictly certifying 1-pattern equivalence across $[L, U]$. In two cases (`OCHRE mix seed 101` at 0.95–1.10 pu and `OCHRE mix seed 103` at 0.90–1.10 pu), one customer (`LOAD48` or `LOAD31`) has a razor-thin sensitivity straddling zero across the reduced face; splitting that single coordinate into four equal sub-intervals certifies `PASS` continuously across all four pieces at $L$, while testing its two endpoints certifies `FAIL` at $U$ (and on `OCHRE 103` 0.90, a separate AI audit on 15 December 2026 verified a 40-digit strict interior partial-use failure at $\lambda = 2.1613415884$, `LOAD31 = 0.77`, beating all $2^{55}$ binary corners).
- **Weighted ray monotonicity.** Along the failing witness ray $\lambda \mapsto \lambda\cdot p^*$ on $[U, \text{cap}]$, `eu_screen.py` encloses the exact weighted directional derivative $\sum_{j:p^*_j=1} P_j\,\partial |V_i|^2/\partial P_j$ using outward signs on $[P_{j,\min}, P_{j,\max}]$ starting from the downward-rounded multiplier `m_U[0]` (hardened in the 15 December 2026 separate AI audit, which also verified non-vacuity of all 25 `signed_z3.py` lemmas, all 7 OCHRE ZIP records, and both 40-digit Volt-VAR witnesses), certifying strict monotonicity on $[U, \text{cap}]$ for all eight cases.

## 8. Continuous nonlinear ZIP certificates and Clarke-Krawczyk Volt-VAR analysis

[`eu_nonlinear_cert.py`](eu_nonlinear_cert.py) audits `eu_screen.py`'s primitives (`5,000` random radius-0.33 boxes = `25,000+` 50-digit checks of `reciprocal_r` including $w=0$ interior maxima, plus `2,989,800` analytic $110\times 110$ Jacobian entries against `derivatives_r`, **0 violations**) and replaces raw Picard contraction (which fails when voltage-dependent reactive slopes $dQ/d|V|$ push $\|M J\|_\infty > 1$) with a **preconditioned Picard + gap-free bus-wise 2-D subdivision + fused Perron-Frobenius weighted Krawczyk/Rump `verifylss_fused` engine** in the phase-rotated per-unit frame $x_i = V_i/v_{0,i}$ using outward-rounded IEEE-754 interval arithmetic (separately audited against exact-binary64 50-digit `mpmath` across `200` random $10\times 10$ `verifylss`/`verifylss_fused` systems = `18,000` entries and `50` random `OCHRE 102` ZIP boxes = `11,000` `eval_subdiv_all` checks, **0 violations**).

- **Preconditioned Picard with gap-free bus-wise subdivision and fused `C @ M`.** Adding and subtracting a fixed midpoint block-diagonal Jacobian $J_0$ rewrites $x + M I(x, f) = \mathbf{1}$ as the exact fixed-point operator $T(x, f) = C\mathbf{1} - (C M) h(x, f) + E x$, where $h_j(x_j, f_j) = f_j I_{1,j}(x_j) - J_{0,j} x_j$ is affine in $f_j$, $C \approx (I + M J_0)^{-1}$, and $E = I - C(I + M J_0)$ satisfies $\|E\|_\infty < 10^{-6}$ (certifying invertibility of $C$). A strictly self-mapping trapping box $X_{\text{trap}}$ proves existence by Brouwer's theorem, fixed-point invariance forces every fixed point of $X_{\text{trap}}$ into the intersected convex box $X \subseteq X_{\text{trap}}$, and fused contraction $\theta_T < 1$ on $X$ proves uniqueness. Covering each bus's 2-D box $X_j$ with a bit-exact shared-edge grid (zero floating-point gaps) bounds $h$, $I_1$ and $J_1$ tightly despite steep quadratic ZIP reactive slopes ($Z_q$ up to 17.4). Fusing $C M$ before multiplying by block-diagonal $J$ eliminates the $C(M J)$ wrapping effect in both the Banach contraction check $D_x T = (I - C) - (C M) J$ and the sensitivity solver `verifylss_fused`, and the matching preconditioned all-bus formula $x_{\text{all}} = \mathbf{1} - (M_{\text{all}} J_0)(C\mathbf{1}) - (M_{\text{all}} - M_{\text{all}} J_0 C M_{\text{bus}}) h - (M_{\text{all}} J_0) E x_{\text{bus}}$ tightens all 2,718 bus-phase voltage bounds simultaneously.
- **Measured residential ZIP certificates (10/10 across both 0.95–1.10 pu and 0.90–1.10 pu).** Every one of the ten measured ZIP cases (Bokhari Summer A–F, NREL OCHRE seeds 101–103, and Hajagos ASHP on both voltage bands) certifies continuously on the single unpartitioned $[0, 1]^{55}$ root hypercube ($\theta_0 \in [0.137, 0.321]$; 4–8 faces on 0.95–1.10 pu and 10–59 faces on 0.90–1.10 pu; 2.0–6.4 s each). Every case explicitly asserts no-load branch containment ($x = \mathbf{1} \in X_{\text{root}}$, every sub-face $X_{\text{sub}} \subseteq X_{\text{root}}$, and every outward-rounded anchor box inside $X_{\text{root}}$) and pairs $L$ with a 40-digit `mpmath` fail witness at $U$ (residual $\le 7.1\times 10^{-38}$).
- **Global $[0, 1]^{55}$ certification of EN 50160 (240.18 V) autonomous Volt-VAR (`[2.0022, 2.0023]` kW/cust).** For piecewise-linear $Q(|V|)$ across the 211.6/225.4/234.6/248.4 V kinks, Lebourg's Mean Value Theorem justifies both the bus-subdivision enclosure of $h_j$ and the Clarke implicit derivative enclosure $G \in [G_l, G_h]$ whenever `verifylss_fused` certifies $\theta < 1$. Writing $J = J_{\text{mid}} + \Delta J$ and substituting the exact identity $G = -(C_g M_{\text{bus}})(\partial_f I + \Delta J\, G) + E_g G$ into $G_o = -M_{\text{all}}(\partial_f I + J G)$ yields the **fused Clarke sensitivity identity** $G_o = -(M_{\text{all}} - M_{\text{all}} J_{\text{mid}} C_g M_{\text{bus}})(\partial_f I + \Delta J\, G) - (M_{\text{all}} J_{\text{mid}} E_g) G$ (separately audited across 30 upper- and lower-kink boxes = 6,600 50-digit $h_j$ checks + 3,300 float64 and 6 50-digit fused $G_o$ checks, **0 violations**). Because $\Delta J = 0$ on non-kink inverters, this cancels $J_{\text{mid}} G$ algebraically and enables **8 pure Lebourg face-reduction steps (55 → 0 free coordinates, 0 splits, 31 faces total)** at $E = 2.0022$ kW/cust ($\theta_0 = 0.4976$, no-load $x^*(0) \in X_{\text{root}}$, every $X_{\text{sub}} \subseteq X_{\text{root}}$), proving all 2,718 bus-phases stay in $[232.336293, 252.999528]$ V $\subset [207, 253]$ V (outward 6-decimal rounding) and uniquely proving `A(21/21) + 11 B homes` (`LOAD2, 6, 7, 10, 11, 13, 15, 23, 35, 36, 37`) is the exact global maximizer of `906A` over $[0, 1]^{55}$, paired with a 40-digit fail witness at $2.0023$ kW/cust (`253.000148` V, resid $2.3\times 10^{-38}$ V). At 2.0300 kW/cust, a 1-step closed-loop screen from A-only ($\theta = 5.47\times 10^{-13}$) directly recovers `f_star` (`253.171911` V). Note that Parts 2–3 certify the float64-instantiated feeder parameters (comparing against 50-digit exact-rational CSV impedances shifts `906A` by $-5.3\times 10^{-15}$ V vs $4.7\times 10^{-4}$ V headroom, and `OCHRE 101 0.90` `604C` by $3.0\times 10^{-18}$ pu vs $\sim 10^{-6}$ pu headroom), and the 40-digit fail witnesses certify a physical-branch failure at $U$ rather than ray monotonicity above $U$.
- **Global $[0, 1]^{55}$ certification of EN 50160 (235.75 V) autonomous Volt-VAR (`[2.6260, 2.6262]` kW/cust).** Because 235.75 V has a non-convex double-well landscape where root-level Clarke gradients straddle zero across multiple kinks, `eu_nonlinear_cert.py` (Part 3D) partitions $[0, 1]^{55}$ via a 3-D dyadic octree over electrical-distance phase totals $S_p(f) = \sum_{j \in p} w_j f_j \in [0, 1]$ ($p \in \{A, B, C\}$, with each float64 weight vector normalized so its exact `Fraction` sum satisfies $W^{\text{tot}}_p \le 1$, guaranteeing $[0, 1]^{55}$ is covered with zero rounding gap). On each slab $S_p(f) \in [W_{l,p}, W_{h,p}]$, centering the preconditioned Picard operator around $f_m$ separates $M h(x, f) = M[I_Q(x) + f_m I_P(x) - J_0 x] + \sum_j (M I_P(x))_j (f_j - f_{m,j})$, applies the exact affine secant envelope on $f_j \in [0, 1]$, and bounds the linear term via unconditionally sound Lagrangian weak duality $\sum m_j f_j \le \sum \max(0, m_j - \lambda w_j) + \max(\lambda W_l, \lambda W_h)$ (`dual_weighted_slab_centered`, audited in Part 1G with 1,920 50-digit checks + 2,000 `iv_mul_right_block2` checks, 0 violations). At $E = 2.6260$ kW/cust, the unsplit root proves global existence and uniqueness ($\theta_0 = 0.8100 < 1$, $x^*(0) \in X_{\text{root}}$), every leaf enforces $X_{\text{leaf}} \subseteq X_{\text{root}}$, and **488 leaves (1 Lebourg corner-dominance leaf at `A-only`)** certify all 2,718 bus-phases within $[225.218804, 252.999308]$ V $\subset [207, 253]$ V (paired with a 40-digit fail witness at `2.6262` kW/cust on `A-only`, `906A` = 253.000488 V, resid $3.7\times 10^{-38}$ V).
- **Independent AI audits of `eu_nonlinear_cert.py` (15 December 2026).** A separate AI session audited `eu_nonlinear_cert.py` line by line and against independent 50-digit tests — first across all 10 ZIP cases and the 240.18 V Volt-VAR proof (verifying all 225 ZIP faces and 31 Volt-VAR faces satisfy $X_{\text{sub}} \subseteq X_{\text{root}}$, checking `eval_subdiv_all`'s $J_1$ across 19,800 50-digit entries, fused $G_o$ across 30 50-digit `mpmath` solves, all 55 1-bit flip neighbors of `f_star`, and 1,000 random samples), catching six code-hardening / soundness bugs all fixed and verified with 0 violations: (1) strengthening `cert_row`'s loop guard from non-empty intersection to strict $X_{\text{sub}} \subseteq X_{\text{root}}$ containment; (2) outward `iv_add` rounding for `cert_pt`'s anchor box `(xr - rad, xr + rad)`; (3) outward interval arithmetic for `cert_row`'s final bound `bd`; (4) separate lower Volt-VAR ramp slope `kq_lo` with exact-real breakpoint padding (`16*EPS64`, `8*EPS64`); (5) exact rational outward floor/ceil 6-decimal printing (`252.999527` → `252.999528` V); and (6) NaN-safe `not (theta < 1.0)` contraction checks plus `pad_g` hardening and `a != 0.0` in `qiv`. A follow-up adversarial audit of the 235.75 V octree additions found **0 critical soundness bugs** across 282 adversarial 50-digit LP-extremizer tests of `dual_weighted_slab_centered`, 315 point/neighbor checks (max `252.999295` V $\le 252.999308$ V), and a bit-identical independent replay, plus two minor future-proofing hardenings (`(3*n + 20)*EPS64` scaling and exact `Fraction` outward formatting, both applied). These are separate AI audits, not human mathematical sign-off.

