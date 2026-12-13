# R12 and R13 · Why a finite dispatch test can decide an entire range

[Decision tables, inputs and replay](EUROPEAN.md) · [Main checker](eu_box.py) · [Mixed case](eu_mixed.py)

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
