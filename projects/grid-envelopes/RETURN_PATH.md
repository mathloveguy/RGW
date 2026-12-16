# Grid envelopes: general symmetric line and the return-path rule

Status: **proved** (corner reduction, reversal symmetry, one-phase formulas, ordering theorem with explicit thresholds) plus **derived expansions** (exact leading coefficients; the remainder is not bounded) and **floating-point exploration**. One interval-arithmetic certificate. Checker: [return_path.py](return_path.py) (standard library only, about 1 s, 22/22 checks).

This note extends [THEOREM.md](THEOREM.md) (R1) and [REACTANCE.md](REACTANCE.md) to a line whose return path has its own impedance. It is a model result about one source, one line segment and three single-phase prosumers. It says nothing about deployed feeders, adoption or emissions.

## Summary

1. **One model covers R1, REACTANCE and a transposed four-wire line.** With $V_i=su_i+aI_i+b\sum_jI_j$ for complex $a,b$: R1 is $a=r$, $b=\rho r$; REACTANCE is $b=\rho a$; a transposed four-wire line with the neutral eliminated has $a=Z_s-Z_m$, $b=Z_m+Z_n-2Z_{pn}$. For $|b|\le|a|$ the existence, uniqueness and corner reduction of R1 hold verbatim.
2. **Reversal symmetry (exact).** Changing the sign of every resistance and reversing every power gives the same imbalance. So a lossless line has identical import and export envelopes, and every difference between imports and exports comes from resistance.
3. **One active phase depends only on the loop impedance $a+b$.** The exact export limit is $L_+=\frac{3Bs}{|a|}\sqrt{1-\bigl(\frac{3B\,X_{\rm loop}}{s|a|}\bigr)^2}+\frac{9B^2R_{\rm loop}}{|a|^2}$ with $R_{\rm loop}+iX_{\rm loop}=a+b$.
4. **The import ordering is set by the return path, not by the phase conductors.** Theorem: if the return impedance $b$ has $X/R\le3.566$ ($\cos\arg b\ge0.27$), the two-phase vertex is the worst import vertex for **every** phase $X/R$. If $X/R(b)\le2.676$, the one-phase vertex is the worst export vertex.
5. **Exact leading terms.** $|w_{\rm one}|^2-|w_{\rm two}|^2=\frac{|a|^2P^3}{s^6}\Bigl[2\,\mathrm{Re}\,b+\bigl(3|b|^2-4\,\mathrm{Re}(ab)\bigr)\frac{P}{s^2}\Bigr]+O(P^5)$. At leading order the import ordering flips only when $2\cos\arg b<k\bigl(3\frac{|b|}{|a|}-4\cos(\arg a+\arg b)\bigr)$ with $k=3B/s$, which for $|b|\le|a|$ needs a return-path $X/R$ above about 21. In floating point the smallest critical return $X/R$ in the table is 21.855; the leading-order formula is within 5% of every tabulated case.
6. **Signed ranges.** $|w(+,-,-)|-|w(-,+,+)|=4\frac{\mathrm{Re}\,b}{|a|}\hat t^2+O(\hat t^3)$ in hat units: at leading order "one export and two imports" beats "two exports and one import" exactly when the return path has resistance. The difference vanishes identically when $b=0$ or the line is lossless.
7. **Consequence for REACTANCE.** Its import flip near $X/R=22$ comes from giving the return path the same $X/R$ as the phases. A certificate here shows that a purely resistive phase loop with a nearly lossless return also flips, while a resistive return never flips whatever the phase $X/R$ (item 4). Whether real return paths ever reach $X/R\approx20$ was not checked.

## 1. Model and units

Everything is as in [THEOREM.md §1](THEOREM.md) except the voltage equation:

$$
I_i=P_i/\overline{V_i},\qquad V_i=su_i+aI_i+b\sum_jI_j ,
$$

with $\mathrm{Re}\,a>0$, $\mathrm{Re}\,b\ge0$, $\mathrm{Im}\,a\ge0$, $\mathrm{Im}\,b\ge0$ (passive and inductive) and $|b|\le|a|$. The source is $su$ with $220\le s\le240$ V; the requirements are $200\le|V_i|\le260$ V and $N=|u^TV|/3\le B\le1$ V. Still no shunt elements, reactive power, other loads or controls.

**Where $a$ and $b$ come from.** For a transposed four-wire segment with self impedance $Z_s$, phase-phase mutual $Z_m$, neutral self $Z_n$ and phase-neutral mutual $Z_{pn}$, the neutral grounded only at the source and $I_i$ flowing from the prosumer into the line as in R1, the neutral carries $-\sum_jI_j$, and the prosumer's phase-to-neutral voltage is $V_i=su_i+(Z_s-Z_m)I_i+(Z_m+Z_n-2Z_{pn})\sum_jI_j$. So $a=Z_s-Z_m$ and $b=Z_m+Z_n-2Z_{pn}$. If the neutral is identical to and placed like a phase conductor, $b=a$, which is REACTANCE with $\rho=1$. A reduced neutral gives $|b|>|a|$, which is outside this note (§11).

**Units.** Put $z=V/s$, $\hat h=|a|I/s$, $\hat t=|a|P/s^2$, $\zeta=a/|a|$, $\beta=b/a$, $\gamma=\zeta\beta=b/|a|$ and $A=\mathrm{Id}+\beta\mathbf1\mathbf1^T$. Then

$$
z=u+\zeta A\hat h,\qquad \hat h_i=\hat t_i/\overline{z_i},\qquad w:=u^Tz=\zeta\,u^T\hat h,\qquad N=s|w|/3,
$$

because $u^T\mathbf1=0$. The domain is $|\hat t_i|\le q=0.0141$, i.e. $|P_i|\le qs^2/|a|$.

## 2. Existence, uniqueness and corners

The proofs of [THEOREM.md §§2–3](THEOREM.md) use only $|\zeta|=1$, $|u_i|=1$, $|z_i|$, row and column sums of $|A|$ at most $1+3|\beta|\le4$, and entries at most $|1+\beta|\le2$. These hold for complex $\beta$ with $|\beta|\le1$, so as in [REACTANCE.md §2](REACTANCE.md):

* the voltage-acceptable root is unique and lies in the polydisc $\|z-u\|_\infty\le0.07$ (contraction constant below 0.066), and more sharply within $0.04655$, so phase voltages stay in $[209.76,251.17]$ V;
* $|w|^2$ is strictly convex in each coordinate separately (margin $0.5294$);
* **on any box of powers inside the domain the maximum imbalance is attained at a vertex.**

For a common one-direction box the three-phase vertex has $w=0$ by rotational symmetry, so the limit is set by the one-phase and two-phase vertices, and both limits lie inside the domain ($k+2k^2<q$ with $k=3B/s\le3/220$).

## 3. Reversal symmetry

**Lemma.** Let $\sigma$ swap phases 2 and 3. If $z$ solves the model with line $(a,b)$ and powers $P$, then $z'=\sigma\overline z$ solves it with line $(-\bar a,-\bar b)$ and powers $-\sigma P$, and $w'=\overline w$. Hence $|w(P;a,b)|=|w(-\sigma P;-\bar a,-\bar b)|$ and $|z'_i|=|z_{\sigma i}|$.

*Proof.* $\sigma\bar u=u$ and $\sigma$ commutes with $\mathbf1\mathbf1^T$. Conjugating $V=su+aI+b\mathbf1\mathbf1^TI$ and applying $\sigma$ gives $\sigma\overline V=su+\bar a\,\sigma\bar I+\bar b\,\mathbf1\mathbf1^T\sigma\bar I$. With $I'=-\sigma\bar I$ this is $V'=su+(-\bar a)I'+(-\bar b)\mathbf1\mathbf1^TI'$, and $I'_i=-\overline{I_{\sigma i}}=-\overline{P_{\sigma i}}/V_{\sigma i}=(-P_{\sigma i})/\overline{V'_i}$ for real $P$. Finally $u^T\sigma=\bar u^T$, so $u^TV'=\overline{u^TV}$. $\square$

$(-\bar a,-\bar b)$ is the same line with every resistance negated and every reactance kept. Since the box conditions are symmetric under permuting phases, the import envelope of $(a,b)$ equals the export envelope of $(-\bar a,-\bar b)$. Consequences:

* **Lossless line** ($a,b$ purely imaginary): import and export envelopes are identical.
* **Every export–import gap is odd in resistance.** Example: the one-phase formulas of §4 differ exactly by $\pm9B^2R_{\rm loop}/|a|^2$.
* **Signed ranges:** $D:=|w(t,-t,-t)|-|w(-t,t,t)|$ changes sign with the resistances and vanishes for lossless lines. It also vanishes for $b=0$ and any $a$: then the phases decouple, $w\propto f(t)-f(-t)$ for both patterns.

The checker confirms the lemma to $1.4\cdot10^{-15}$ on 300 random lines, including negative resistances.

## 4. One active phase

Rotate the active phase's source phasor to 1. With the loop factor $\Gamma_1=\zeta(1+\beta)=(a+b)/|a|$ the vertex equation is $x+\overline{\Gamma_1}|x|^2=\hat t$ with $|w|=|x|=:m$. Taking moduli,

$$
\text{export: }\hat t=\mathrm{Re}\,\Gamma_1\,m^2+m\sqrt{1-(\mathrm{Im}\,\Gamma_1)^2m^2},\qquad
\text{import }(\hat t=-\tau):\ \tau=m\sqrt{1-(\mathrm{Im}\,\Gamma_1)^2m^2}-\mathrm{Re}\,\Gamma_1\,m^2 .
$$

For $|\Gamma|\le3$ both right-hand sides increase on $[0,0.0152]$ and exceed $q$ there, so each has one root $m_\Gamma(\hat t)$. Setting $m=k=3B/s$ gives the export value in item 3 of the summary and the import value $L_-^{(1)}=\frac{3Bs}{|a|}\sqrt{1-(\cdots)^2}-\frac{9B^2R_{\rm loop}}{|a|^2}$. These depend on $a$ and $b$ only through $a+b$: a phase $X/R$ of 100 with a resistive return and a resistive phase with a return $X/R$ of 100 give the same one-phase limits (§9), but different two-phase limits.

## 5. Two active phases

With the notation of [REACTANCE.md §4](REACTANCE.md) ($\hat h_1=\varepsilon x_1$, $\hat h_2=\bar\varepsilon x_2$, $a_*=(x_1+x_2)/2$, $b_*=(x_1-x_2)/2$, $W=a_*-i\sqrt3\,b_*$, $|w|=|W|$), the vertex equations are those of REACTANCE with $e^{-i\theta}$ replaced by $\bar\zeta$ and $\rho$ by $\bar\beta$:

$$
x_1+\bar\zeta\bigl[(1+\bar\beta)|x_1|^2+\bar\beta\,\omega x_1\overline{x_2}\bigr]=\hat t,\qquad
x_2+\bar\zeta\bigl[(1+\bar\beta)|x_2|^2+\bar\beta\,\bar\omega x_2\overline{x_1}\bigr]=\hat t .
$$

The same algebra gives the exact identity

$$
W+\overline{\Gamma_2}\,|W|^2=\hat t-\bar\zeta E,\qquad \Gamma_2=\zeta(1+2\beta),\qquad
E=-(2+6\bar\beta)|b_*|^2+2\sqrt3(1+3\bar\beta)\,\mathrm{Im}(a_*\overline{b_*})-2\sqrt3\,i(1+\bar\beta)\,\mathrm{Re}(a_*\overline{b_*}).
$$

(Residual below $10^{-15}$ on 300 random complex lines.) The bounds of REACTANCE §4 carry over with $|\beta|$ for $\rho$, except the cross term: for complex $\beta$ the two parts of $E$ are no longer orthogonal, so Cauchy–Schwarz gives $|2\sqrt3[(1+3\bar\beta)\mathrm{Im}-i(1+\bar\beta)\mathrm{Re}]|\le2\sqrt3\sqrt{(1+3|\beta|)^2+(1+|\beta|)^2}\,|a_*||b_*|$. Therefore

$$
\bigl|\,|w_{\rm two}|-m_{\Gamma_2}(\hat t)\,\bigr|\le|\beta|K_e|\hat t|^3,\qquad K_e=18.860
$$

(REACTANCE: 16.883; largest observed ratio here 13.13).

## 6. Ordering theorem

**Theorem.** Assume §1 ($\mathrm{Re}\,a>0$, $\mathrm{Re}\,b,\mathrm{Im}\,a,\mathrm{Im}\,b\ge0$, $0<|b|\le|a|$) and $0<|\hat t|\le q$. Let $\varphi_b=\arg b$. For every phase angle $\arg a\in[0,\pi/2)$:

* if $\cos\varphi_b\ge0.27$ (return $X/R\le3.566$), the two-phase import vertex has strictly larger $|w|$ than the one-phase import vertex;
* if $\cos\varphi_b\ge0.35$ (return $X/R\le2.676$), the one-phase export vertex has strictly larger $|w|$ than the two-phase export vertex.

*Proof.* By §5 it suffices that the gap between $m_{\Gamma_1}$ and $m_{\Gamma_2}$ exceeds $|\beta|K_e|\hat t|^3$. Note $\mathrm{Re}\,\Gamma_2-\mathrm{Re}\,\Gamma_1=\mathrm{Re}\,\gamma=|\beta|\cos\varphi_b$ and $(\mathrm{Im}\,\Gamma_2)^2-(\mathrm{Im}\,\Gamma_1)^2=\mathrm{Im}\,\gamma\,(2\,\mathrm{Im}\,\zeta+3\,\mathrm{Im}\,\gamma)\in[0,5|\beta|\sin\varphi_b]$. Let $m_{\max}=0.0152$ and $c_0=\sqrt{1-9m_{\max}^2}$.

*Imports* ($\hat t=-\tau$). With $\nu_\Gamma(m)=m\sqrt{1-(\mathrm{Im}\,\Gamma)^2m^2}-\mathrm{Re}\,\Gamma\,m^2$ and $m_1=m_{\Gamma_1}(\tau)$,
$\nu_{\Gamma_1}(m_1)-\nu_{\Gamma_2}(m_1)=|\beta|\cos\varphi_b\,m_1^2+m_1\bigl[\sqrt{1-(\mathrm{Im}\Gamma_1)^2m_1^2}-\sqrt{1-(\mathrm{Im}\Gamma_2)^2m_1^2}\bigr]\ge|\beta|\cos\varphi_b\,m_1^2$,
the bracket being non-negative. Since $0<\nu_{\Gamma_2}'\le1$ on the branch and $m_1\ge\tau$ (because $\nu_{\Gamma_1}(m)\le m$),
$m_{\Gamma_2}(\tau)-m_1\ge|\beta|\cos\varphi_b\,\tau^2>|\beta|K_e\tau^3$, as $K_eq=0.2659<0.27$.

*Exports.* With $\mu_\Gamma(m)=\mathrm{Re}\,\Gamma\,m^2+m\sqrt{1-(\mathrm{Im}\,\Gamma)^2m^2}$ and $m_2=m_{\Gamma_2}(\hat t)$, the identity $\sqrt x-\sqrt y=(x-y)/(\sqrt x+\sqrt y)$ gives
$\mu_{\Gamma_2}(m_2)-\mu_{\Gamma_1}(m_2)\ge|\beta|m_2^2(\cos\varphi_b-\sigma\sin\varphi_b)$ with $\sigma=5m_{\max}/(2c_0)$.
Since $\mu_{\Gamma_1}'\le1+4m_{\max}$ and $m_2\ge\hat t/(1+3m_{\max})$,
$m_{\Gamma_1}(\hat t)-m_2\ge|\beta|\hat t^2(\cos\varphi_b-\sigma\sin\varphi_b)/\bigl((1+4m_{\max})(1+3m_{\max})^2\bigr)$,
and the checker gives $K_eq(1+4m_{\max})(1+3m_{\max})^2=0.3084<0.3144\le\cos\varphi_b-\sigma\sin\varphi_b$ for $\cos\varphi_b\ge0.35$. All constants increase with $|\beta|$, so $|\beta|=1$ covers $|\beta|\le1$. $\square$

If $\mathrm{Im}\,b<0$ were allowed, the import bracket could be negative; the export-style argument then still gives the import ordering for $\cos\varphi_b\ge0.31$ (by hand: $0.31-0.038\cdot0.951=0.2739>0.2659$; not in the checker).

**Consequences.** Inside the theorem's range, $L_+$ of §4 is the exact export limit and the import limit is where the two-phase vertex reaches $k$, whatever the phase conductors' $X/R$. For REACTANCE's lines ($b=\rho a$) the theorem gives the import ordering for $X/R\le3.566$ and the export ordering for $X/R\le2.676$; REACTANCE's own constants, which use that $\rho$ is real, give both for $X/R\le3$.

## 7. Expansions

**Second order, any powers.** Expanding $\hat h_i=\hat t_iu_i/(1+u_i\overline{\delta_i})$ with $\delta=z-u$ gives, with $S=\sum_i\hat t_iu_i$,

$$
|w|^2=|S|^2-2\,\mathrm{Re}\Bigl(\bar\zeta S\sum_i\hat t_i^2\overline{u_i}\Bigr)-2\,\mathrm{Re}\,\gamma\;|S|^2\sum_i\hat t_i+O(|\hat t|^4).
$$

The last term says that a net export ($\sum\hat t_i>0$) lowers the imbalance and a net import raises it, in proportion to the return path's resistance $\mathrm{Re}\,b$. Two corollaries:

* one versus two active phases: $|w_{\rm one}|^2-|w_{\rm two}|^2=2\,\mathrm{Re}\,\gamma\;\hat t^3+O(\hat t^4)$;
* signed patterns: $S=\pm2t$, $\sum_i\hat t_i^2\overline{u_i}=0$, so $|w(t,-t,-t)|-|w(-t,t,t)|=4\,\mathrm{Re}\,\gamma\;t^2+O(t^3)$.

**Fourth order for one versus two phases.** From §4, $m_\Gamma^2=\hat t^2-2\,\mathrm{Re}\,\Gamma\,\hat t^3+(4(\mathrm{Re}\,\Gamma)^2+|\Gamma|^2)\hat t^4+O(\hat t^5)$. In §5, $b_*=-i\frac{\sqrt3}2\bar\gamma\hat t^2+O(\hat t^3)$, so $E=3\hat t^3\bigl[(1+3\bar\beta)\mathrm{Re}\,\gamma+i(1+\bar\beta)\mathrm{Im}\,\gamma\bigr]+O(\hat t^4)$ and $|W|^2=m_{\Gamma_2}^2-6\hat t^4\bigl[\mathrm{Re}\,\beta+3(\mathrm{Re}\,\gamma)^2+(\mathrm{Im}\,\gamma)^2\bigr]+O(\hat t^5)$. Collecting terms,

$$
|w_{\rm one}|^2-|w_{\rm two}|^2=2\,\mathrm{Re}\,\gamma\;\hat t^3+\bigl(3|\gamma|^2-4\,\mathrm{Re}(\zeta\gamma)\bigr)\hat t^4+O(\hat t^5),
$$

which is item 5 of the summary in physical units ($\zeta\gamma=ab/|a|^2$). The checker fits both coefficients on 10 random lines (errors $4\cdot10^{-8}$ and $5\cdot10^{-7}$). For REACTANCE's lines this is the third-order criterion used there. These are asymptotic statements: the $O(\cdot)$ terms are not bounded here, so they predict but do not prove.

**Leading-order flip criterion.** At the import limit $|\hat t|\approx k$, two imports stay worst while $2\cos\varphi_b>k\bigl(3|\beta|-4\cos(\arg a+\varphi_b)\bigr)$. The right-hand side is at most $7k$ for $|\beta|\le1$, so a flip needs $\cos\varphi_b<3.5k$, i.e. a return $X/R$ above about $1/(3.5k)=2s/(21B)\ge21$. Near $\varphi_b=\pi/2$ the criterion reads $\cot\varphi_b<\frac k2(3|\beta|+4\sin\arg a)$, so a reactive phase loop flips first; a resistive phase loop needs a larger return $X/R$ (50.5 against 21.9 at $|b|=|a|$ in §8).

## 8. Where the import ordering flips

Critical return $X/R$ above which the one-phase vertex sets the import limit, at $k=3/230$ (floating point, full model; "leading order" solves the criterion of §7):

| phase $X/R$ | $\lvert b\rvert/\lvert a\rvert$ | numeric | leading order |
|---|---|---|---|
| 0 | 0.25 / 0.5 / 1 | 201.889 / 100.945 / 50.473 | 209.775 / 104.884 / 52.435 |
| 1 | 0.25 / 0.5 / 1 | 41.816 / 34.650 / 25.799 | 43.637 / 36.073 / 26.784 |
| 3 | 0.25 / 0.5 / 1 | 33.353 / 28.646 / 22.333 | 34.015 / 29.194 / 22.743 |
| 10 | 0.25 / 0.5 / 1 | 32.289 / 27.867 / 21.869 | 32.498 / 28.048 / 22.014 |
| 30 | 0.25 / 0.5 / 1 | 32.244 / 27.837 / 21.855 | 32.321 / 27.909 / 21.921 |
| ∞ | 0.25 / 0.5 / 1 | 32.266 / 27.855 / 21.868 | 32.278 / 27.874 / 21.895 |

The REACTANCE critical values (35.626 / 27.836 / 21.853 for $\rho=0.1/0.5/1$, same angle for phase and return) fit this picture. Exports: in 400 random lines with every return angle, including lossless returns, the one-phase vertex was always worse (the $\hat t^4$ coefficient is positive when $\mathrm{Re}\,b=0$); this is proved only for return $X/R\le2.676$.

**Certificate: a resistive phase loop can flip.** $s=230$ V, $B=1$ V, $a=0.4\ \Omega$, $b=0.4\,(800+79998i)/80002\ \Omega$ ($|b|=|a|$ exactly, return $X/R=99.9975$). Rigorous enclosures (rational interval arithmetic with an a-posteriori contraction bound, as in REACTANCE): at 1702.128273 W the one-phase import vertex has $N\le0.999999999$ V while the two-phase vertex has $N\le0.999873947$ V; at 1702.128276 W the one-phase vertex has $N\ge1.000000001$ V. So the import limit is in $[1702.128273,1702.128276]$ W and is set by one phase; the two-phase vertex alone would allow 1702.3400 W.

## 9. Reference values

$s=230$ V, $B=1$ V, $|a|=0.4\ \Omega$, $|b|=|a|$; watts per phase at which each vertex reaches $B$ (floating point), and the box limit.

| phase $X/R$ | return $X/R$ | export 1-ph | export 2-ph | import 1-ph | import 2-ph | limit (exp / imp) |
|---|---|---|---|---|---|---|
| 0 | 0 | 1770.0000 | 1796.2689 | 1680.0000 | 1660.8071 | 1770.0000 / 1660.8071 |
| 3 | 3 | 1738.7019 | 1747.1285 | 1710.2414 | 1704.3708 | 1738.7019 / 1704.3708 |
| 3 | 0 | 1754.4831 | 1780.1084 | 1695.2528 | 1675.4951 | 1754.4831 / 1675.4951 |
| 10 | 0 | 1749.5935 | 1775.0147 | 1700.1159 | 1680.1790 | 1749.5935 / 1680.1790 |
| 100 | 0 | 1747.5783 | 1772.9151 | 1702.1283 | 1682.1174 | 1747.5783 / 1682.1174 |
| 30 | 30 | 1725.9128 | 1727.6957 | 1722.9144 | 1723.1921 | 1725.9128 / 1722.9144 |
| 0 | 100 | 1747.5783 | 1748.2638 | 1702.1283 | 1702.3400 | 1747.5783 / 1702.1283 |

The first row is R1's reference point. Rows 5 and 7 have the same loop impedance, hence the same one-phase values, but a resistive return keeps the import limit about 20 W lower and set by two phases.

## 10. How this was checked

`python3 return_path.py` (22/22):

* **Part A, exact rationals (12 checks):** every constant of §2 and §6 for $|\beta|=1$, including $K_e=18.860$, $K_eq=0.2659<0.27$ and $0.3084<0.3144$.
* **Part B, floating point (8 checks plus tables):** reversal symmetry; one-phase closed form; the complex two-phase identity and $|W|=|w|$; the observed ratio 13.13 against $K_e$; no ordering violation in 800 random cases inside the theorem's range; the $\hat t^3$, $\hat t^4$ and signed coefficients; the flip table and reference table.
* **Part C, interval arithmetic (2 checks):** the certificate of §8, including that the bracket lies in the hat-unit domain.

The algebra of §§3, 5 and 7 was done by hand and then confirmed numerically as listed.

## 11. Limitations

* $|b|\le|a|$ is assumed. A neutral thinner than the phase conductors gives $|b|>|a|$; the R1 constants then need to be redone (row sums $1+3|\beta|$ exceed 4). [REDUCED_NEUTRAL.md](REDUCED_NEUTRAL.md) has since done this for $|b|\le2|a|$.
* Full transposition is assumed, so the line is symmetric. Untransposed geometry (for example four cores in a square) breaks the symmetry used in §§2–3 and in the reduction to one- and two-phase vertices.
* The expansions of §7 have unbounded remainders; only §6 is a theorem.
* No real feeder or cable data were used, so nothing here says whether real return paths reach $X/R\approx20$.
* Same model limits as R1: one segment, no shunt elements, no reactive power, no other loads.

## Handoff

* **What changed:** new note `RETURN_PATH.md` and checker `return_path.py` in `projects/grid-envelopes/`. No existing file was edited.
* **How it was checked:** §10; all exact constants are rational inequalities, and one interval certificate.
* **What remains uncertain:** export ordering for return $X/R>2.676$ and import ordering for $3.566<X/R<21$ are floating point only here (PHASE_ORDER.md has since proved the export ordering for every return angle and the import ordering up to a return $X/R$ of 20.77); the expansions are asymptotic; $|b|>|a|$ is open; no field data.
* **GLOBAL.md (done 16 December 2026: recorded as R16; the suggestion below is kept for reference):** an agent with edit rights should add an evidence entry under the grid-envelopes row, for example: "RETURN_PATH: for a symmetric line $V=su+aI+b\sum I$ with $|b|\le|a|$, R1's corner reduction holds; one-phase limits depend only on $a+b$; two imports are the worst import corner whenever the return path's $X/R\le3.566$, for every phase $X/R$ (proved); the REACTANCE import flip needs the return path itself above $X/R\approx21$ (leading order and floating point; certified example with a resistive phase loop)." The REACTANCE entry, if added, should say that its flip assumes the return path has the phases' $X/R$.
* **Next questions:** (1) a proved bound for the signed ordering $D>0$ when $\mathrm{Re}\,b>0$ (the $b=0$ cancellation must be kept in the remainder); (2) constants for $|b|\le2|a|$; (3) typical return-path $X/R$ of low-voltage cables and overhead lines from a cited source, to say whether the flip region is reachable; (4) a proof that the export ordering holds for every return angle (needs a fourth-order remainder that scales with $|\beta|^2$).
