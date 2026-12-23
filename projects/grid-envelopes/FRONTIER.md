# R10 · One corner decides every common interval

**In R1, put one household at its highest allowed power and the other two at their lowest.** This maximizes absolute negative sequence for any common interval, even if both endpoints are negative or the import and export limits differ. With a moving neutral the reverse pattern is strictly better for voltage balance. A fixed neutral gives a tie.

At the reference 230 V, 0.4 Ω, $\rho=1$, $B=1$ V, a guaranteed right to import 1,300 W leaves room to export **384.205611–384.205612 W** per household. The interval covers independent choices by all three households.

| Lowest allowed power (W) | Largest upper endpoint (W), within R1 |
|---:|---:|
| −1,800 | −148.173732 to −148.173731 |
| −1,600 | 64.738405 to 64.738406 |
| −1,300 | 384.205611 to 384.205612 |
| −1,000 | 703.794038 to 703.794039 |
| −500 | 1,236.718306 to 1,236.718307 |
| 0 | 1,770 exactly |
| +500 | 1,864.725, the proof domain edge |

Run [`python3 projects/grid-envelopes/frontier.py`](frontier.py). It checks constants, compares 30 combinations of endpoints and circuit parameters and tests the table against [all-corner enclosures](verify.py). Export equality uses the [exact formula](THEOREM.md#4-exact-common-one-direction-limits). The last row makes no claim beyond the domain. The first forces some import even at the upper endpoint.

[Lean verifies](LEAN.md) the one-corner equivalence and quantitative gap. For a 1,300 W import allowance it places the maximum export strictly between **384.205611037688 and 384.205611037689 W**. The extra digits are for reproducibility on exact synthetic inputs.

## Why the high singleton wins

Use [R1 §§1–3](THEOREM.md) with **identical** normalized ranges $[l,h]\subset[-0.0141,0.0141]$. Uniform corners give zero. Apart from cyclic permutations the two remaining corners have form $(t,p,p)$, ordered $(h,l)$ or $(l,h)$. Write their dimensionless negative sequences as $w_+$ and $w_-$. For $l<h$, $0<\rho\le1$ we show

$$
|w_+|-|w_-|>\rho(h-l)^2/3.
$$

Multiply by $s/3$ for the physical gap in volts. If $l=h$ the entire box gives zero. If $\rho=0$ both nonuniform values have the same magnitude.

**Reduction.** As in the [signed case](SIGNED.md), conjugation and exchange of phases 2 and 3 preserve the unique high-voltage solution. Let $x$ be the real common voltage shift and $a$ the first current in normalized units. The other two currents are $b(u_j+x)$ with a common real $b$ since their products with $\overline{u_j+x}$ are real. Hence

$$
a(1+x+a)=t,\quad b(1+b)(1-x+x^2)=p,\quad
w=a-(1+x)b,\quad x=\rho(w+3xb).
$$

Let $c=f(t)$ and $e=f(p)$, where $f(y)=(\sqrt{1+4y}-1)/2$. From R1 the currents have magnitude at most $0.0141/0.93$, so $|x|<0.05$ and $|a|,|b|,|c|,|e|<0.02$. For $b$ divide by $|u_j+x|\ge0.95$. For $c,e$ use the quadratic directly.

**Separate the shift.** Put $F_c(z)=z/(1+z+c)$ and $G_e(z)=z(1+z)/(1+z+e)$. Subtracting the zero-shift equations gives $a-c=-xF_c(a)$ and $b-e=x(1-x)G_e(b)$. Thus

$$
D=-F_c(a)-b-(1-x)G_e(b),\quad
w=c-e+xD,\quad
x=\frac{\rho(c-e)}{1-\rho(3b+D)}.
$$

On the stated range $|F|<0.021$, $|G|<0.022$, and both derivatives in $z$ have magnitude below 1.2 since $G_e(z)=z-eF_e(z)$. Consequently $|D|<0.065$, $|3b+D|<0.125$ and $|x|<1.15\delta$ for $\delta=|c-e|>0$.

Define $D_0(c,e)=-F_c(c)-e-G_e(e)$. Using $|a-c|\le0.021|x|$ and $|b-e|\le0.024|x|$,

$$
|D-D_0|\le(1.2\cdot0.021+2.2\cdot0.024+0.022)|x|=0.1|x|.
$$

For $c>e$, $D_0(c,e)-D_0(e,c)=H(c)-H(e)$ with $H(z)=z+z^2/(1+2z)$ and $H'>0.95$. Therefore $D_+-D_->0.72\delta$ and $|b_+-b_-|<1.06\delta$.

**Compare.** Write $|w|=\delta(1-3\rho b)/(1-\rho(3b+D))$. Subtract the two fractions. After taking out $\rho\delta$, their common numerator is

$$
(D_+-D_-)(1-3\rho b_-)+3\rho D_-(b_+-b_-)
>(0.94\cdot0.72-3\cdot0.065\cdot1.06)\delta.
$$

The positive denominator is at most $1.125^2$. Since $h-l=\delta(1+c+e)\le1.04\delta$, the resulting factor exceeds 0.343, proving the claim.

## Solve for the upper endpoint

For fixed $l$ the winning magnitude increases strictly from zero as $h$ grows. The old corner lies strictly between the uniform low corner and the new high corner along one coordinate. Apply separate strict convexity of $|w|^2$.

At the threshold $w_+=k=3B/s$ set

$$
x=\frac{\rho k}{1-3\rho b},\quad
l=(1-x+x^2)b(1+b),\quad
a=k+(1+x)b,\quad h_*=a(1+x+a).
$$

The equation for $b$ is at most quartic after clearing the denominator. On $[-0.02,0.02]$, $0\le x<0.015$ and $0\le x'<0.047$. The right side for $l$ spans the domain and has derivative above $0.985(0.96)-0.047(0.02)(1.02)>0$. Also $|a|<0.034$, $a'>0.999$ and $h_*'=a'(1+x+2a)+ax'>0$. Bisection therefore gives an outward enclosure for $h_*$.

The difference $h_*-l=k^2+k(1+x)(1+2b)+3xb(1+b)$ is positive because $x\le k/0.94$. If $h_*\le q$, the reconstructed voltages are within $0.015+0.034<0.07$ of the source, on the certified branch. Otherwise a crossing inside the domain would contradict the unique root. In watts the answer is $s^2\min(q,h_*)/r$.

AI derivation and separate AI review of the ordering. This does not cover unequal phase resistances, unequal intervals, unbalanced sources or field operating limits.
