# R7 · When seven phase combinations miss an import violation

**Customers on the same phase can have opposite effects on a voltage limit.** In this two-section example, all seven nonempty combinations of fully active phases pass. Allow two customers on phase A to choose independently and the minimum voltage falls below 0.95 per unit. Keeping the other limits fixed, cutting the phase C allowance from 0.46 to 0.44472 restores feasibility for every dispatch.

## Which comparison does this challenge?

[De Carvalho et al., §III.B, equation (17)](https://arxiv.org/pdf/2607.08578v1#page=4) propose a nonlinear heuristic that considers full or zero discretionary use by phase. Their [Belgian feeder study, Tables III–IV](https://arxiv.org/pdf/2607.08578v1#page=6) illustrates the value of checking partial use. The conventional nonlinear allocation gave 54.0 kW total imports and no violations at full use. When phase C used none of its allocation, the minimum voltage fell from 0.900 to 0.858 per unit with 12 violations. Their robust nonlinear allocation gave 31.1 kW and passed all three reported scenarios.

We test whether those seven patterns alone suffice to **verify a proposed box**. The authors describe a heuristic and acknowledge possible exceptions. This example uses different impedances and voltage limits. We did not rerun their optimization or find a fault in their reported simulation. Their linear model uses a different sign-based test.

## A reproducible counterexample

Use a balanced unit source at angles 0, −120°, +120°. Two three-phase line sections in series lead to a near bus and a far bus. All data are per unit. Let $I$ be the identity and $J$ the all-ones matrix. The series impedances are

$$
Z_1=(0.010+0.005i)I+(0.010+0.015i)J,\qquad
Z_2=(0.010+0.005i)I+0.070J.
$$

These passive matrices can also represent three identical phase conductors and a shared return on each section. There are no shunts or other loads. Each customer draws constant real power between zero and its cap. Positive numbers here denote **import**. Require all six receiving voltage magnitudes in [0.95, 1.05]. A 1 per-unit apparent-power limit on each source phase is slack. The phase currents below are bounded by the sum of their demand caps divided by 0.919, at most 0.60/0.919.

| Use | Near A | Far A | Near B | Far C | Far C voltage |
|---|---:|---:|---:|---:|---:|
| Full allocation | 0.40 | 0.20 | 0.15 | 0.46 | 0.957688 |
| Lowest far C among grouped cases | 0 | 0 | 0 | 0.46 | 0.951587 |
| Lowest far C over independent use | 0.40 | 0 | 0 | 0.46 | **0.948301** |

Run [`python3 projects/grid-envelopes/phase_groups.py`](phase_groups.py) from the root. It checks every voltage in the eight grouped cases including no load, bounds the continuous worst case and brackets the maximum safe C cap between **0.44472000 and 0.44472001**. If the stated caps are also the physical upper bounds, the joint finite test accepts the entire available allocation. For this circuit one extra test, near A and far C only, detects the constraint. Other networks need their own justification.

## Why this covers continuous use

Order the loaded ports as in the table, followed by near C and far B. Let $Z_{ij}$ sum the relevant phase entries on sections common to port $i$ and load $j$. With source phasors $u_i$, define $x_i=v_i/u_i$, $H_{ij}=Z_{ij}u_j/u_i$. Summing current drops on each common path gives

$$
x_i=1-\sum_{j=1}^4 H_{ij}p_j/\overline{x_j}.
$$

Write $P$ for the cap vector, $D=0.081$, $m=1-D$, $q=0.088$, $b_i=\sum_j|H_{ij}|P_j$. The checker verifies $b_i/m<D$ and $b_i/m^2<q$ on every row. The map contracts in the closed maximum-norm ball of radius $D$ around 1. Any solution meeting the floor has distance at most $\max_i b_i/0.95<D$, hence must coincide with this branch.

For each row, $\Re x_i$ differs from $1-\sum_j(\Re H_{ij})p_j$ by at most $b_iD/m$. Take the extrema of this affine expression by coefficient sign. The lower bounds exceed 0.95 except at far C. The identity $|x_i|^2=2\Re x_i-1+|x_i-1|^2$ verifies all upper limits.

Let $k$ denote far C. Differentiate the fixed point in $p_j$. The state Jacobian has norm below $q$, hence the derivative exists, with $\|x'\|_\infty\le M_j=\max_i|H_{ij}|/[m(1-q)]$. The direct term is $-H_{kj}/\overline{x_j}$ and the other terms have magnitude at most $qM_j$. Multiplying by $\overline{x_k}$ gives

$$
\left|\tfrac12\partial_{p_j}|x_k|^2+\Re H_{kj}\right|
\le 2D|H_{kj}|/m+(1+D)qM_j.
$$

For near and far A the central values are −0.00799 and +0.02701. The common path to far A includes an additional resistive return that reverses the sign. The error bounds are below 0.0064 and 0.0261 respectively. All four signs are strict, in order −, +, +, −. Thus the last row minimizes far C voltage and its voltage decreases strictly with the C cap. Larger boxes retain every smaller violating point.

**Even every common fraction per phase misses the violation.** Let both A customers use the same fraction $f$. For $0\le f\le1/3$, the derivative signs bound far C voltage below by its value at $(0.4/3,0,0,0.46)$. For $1/3\le f\le1$ use $(0.4,0.2/3,0,0.46)$. Both lower bounds exceed 0.95043 even with independent choices on B and C. Only allowing the two A customers to differ exposes the violation here.

For individual points the script computes a trial in unrotated coordinates, bounds its residual with rational arithmetic and divides by $1-q$ to enclose the voltage error. The square-root bracket includes source-angle error.

**Separate replay.** Using the [compensated DSS engine](DSS.md), we checked all eight grouped states and the three independent worst points above. Use 1 kV phase-to-neutral, 1 MVA per phase and thus a 1 Ω base. Model each section with three series conductors at 0.010 + 0.005i Ω each and a fourth conductor at the corresponding coefficient of $J$. Only the source neutral is grounded. All six magnitudes were within $10^{-12}$ per unit of their rational intervals. This synthetic test and separate AI review establish no field use or change in delivered energy.
