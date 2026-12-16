# Independent power ranges with line reactance

**Extension of R1 · Mathematical draft · Synthetic model · 15 December 2026**

[R1](THEOREM.md) · [Signed cap](SIGNED.md) · [Checker](reactance.py)

## Summary

R1 assumes purely resistive conductors. This note gives the phase conductors and the shared return the impedance $Z=r(1+i\kappa)$ and $\rho Z$, with $\kappa=X/R\ge0$, and asks which parts of R1 survive.

1. **Corner reduction holds for every $X/R$.** Measured in units of $s^2/|Z|$ instead of $s^2/r$, the model differs from R1 only by a unit complex factor, and every estimate in R1 §§2–3 uses absolute values only. The constants carry over verbatim (§2).
2. **The exact export limit has a closed form** (§3), proved for $X/R\le3$ and matching every floating-point solve up to $X/R=300$. R1's formula with $r$ replaced by $|Z|$ overstates it for every $X/R>0$, so that shortcut errs on the unsafe side (1.8% too high at $X/R=3$, $\rho=1$).
3. **Two importing phases are worst for $0<X/R\le3$ (proved), and one exporting phase is worst for exports** (§§4–5). An exact identity shows that two active phases behave like one active phase with return factor $1+2\rho$ instead of $1+\rho$, up to a rigorously bounded third-order error.
4. **R1's import ordering reverses at large $X/R$** (§6). Near $X/R\approx21.9$ for $\rho=1$ (28 for $\rho=0.5$, 36 for $\rho=0.1$) a single importing phase becomes the binding corner. This is certified by interval arithmetic at $X/R=30$, $\rho=1$: checking only the two-phase import corner there overstates the import limit. R1 itself (resistive lines) is unaffected; the point is that "two imports are worst" is not a structural property of this model family.

Items 1–3 are proofs; their numerical inequalities are checked in exact rational arithmetic. Item 4's counterexample is an interval-arithmetic certificate; the location of the reversal comes from floating-point solves and a formal third-order expansion. Nothing here has had human review.

## 1. Model

Everything is as in [THEOREM.md §1](THEOREM.md) except the voltage equation:

$$
I_i=P_i/\overline{V_i},\qquad V_i=s u_i+Z I_i+\rho Z\sum_j I_j,\qquad Z=r(1+i\kappa),\quad \theta=\arctan\kappa\in[0,\pi/2).
$$

The return path is assumed to have the same $X/R$ as the phase conductors. There is still no mutual impedance between conductors, no reactive power, no other loads and no controls. The source is $s u$ with $220\le s\le240$ V, and the requirements are $200\le|V_i|\le260$ V and $N=|u^TV|/3\le B\le1$ V.

**Units.** Put $z=V/s$, $\hat h=|Z|I/s$, $\hat t=|Z|P/s^2$ and $A=\mathrm{Id}+\rho\mathbf 1\mathbf 1^T$. Then

$$
z=u+e^{i\theta}A\hat h,\qquad \hat h_i=\hat t_i/\overline{z_i},\qquad w:=u^Tz=e^{i\theta}u^T\hat h,\qquad N=s|w|/3 .
$$

The domain is $|\hat t_i|\le q=0.0141$, i.e. $|P_i|\le q s^2/|Z|$. At $\theta=0$ this is R1 exactly.

## 2. Existence, uniqueness and corners for every $X/R$

Every inequality in [THEOREM.md §§2–3](THEOREM.md) uses only the absolute values of the entries of $A$ (row and column sums at most 4, entries at most 2), $|u_i|=1$ and $|z_i|$. Replacing $A$ by $e^{i\theta}A$ changes none of these. In detail:

* $F(z)=u+e^{i\theta}A(\hat t/\overline z)$ maps the polydisc $\|z-u\|_\infty\le0.07$ into itself with Lipschitz constant $\alpha=4q/0.93^2<0.066$, and every root meeting the 200 V floor lies in it. So the voltage-acceptable root is unique and a failed test on this branch rules out every acceptable solution.
* With $D=\mathrm{diag}(\hat t_i/\overline{z_i}^2)$ the derivatives are $\hat h'=e_j/\overline{z_j}-D\overline{z'}$, $z'=e^{i\theta}A\hat h'$, $w'=e^{i\theta}u^T\hat h'$ (because $u^TA=u^T$), and the second-derivative formula of R1 §3 holds with $z''=e^{i\theta}A\hat h''$. All bounds are identical, so $|w|^2$ is strictly convex in each coordinate separately.

Hence, for every $X/R\ge0$ and $0\le\rho\le1$: **on any box of powers inside the domain, including boxes with different intervals per phase, the maximum imbalance is attained at a vertex.** The checker also re-derives a sharper location radius $0.04655$ (phase voltages in $[209.76,251.17]$ V) and a convexity margin $|w'|^2-|w||w''|\ge0.5294$.

For a common one-direction box the three-phase vertex has $w=0$, so the limit is set by the one-phase and two-phase vertices. With $k=3B/s\le3/220$, both limits below are inside the domain for every $X/R$: the normalized export limit is at most $k+2k^2<q$, and the import limit is at most the one-phase value, which is below $k$.

## 3. One active phase: exact formulas

Rotate the active phase's source phasor to 1. With $\beta=1+\rho$ the vertex equation is $\hat h+e^{-i\theta}\beta|\hat h|^2=\hat t$ and $|w|=|\hat h|=:m$. Taking moduli,

$$
\text{export } (\hat t>0):\ \hat t=\beta m^2\cos\theta+m\sqrt{1-\beta^2m^2\sin^2\theta},\qquad
\text{import } (\hat t=-\tau<0):\ \tau=m\sqrt{1-\beta^2m^2\sin^2\theta}-\beta m^2\cos\theta .
$$

For $\beta\le3$ both right-hand sides increase in $m$ on $[0,0.0152]$ and exceed $q$ at $m=0.0152$ (checker), so each equation has one root $m_\beta(\hat t)$ there. Setting $m=k$:

$$
L_+=\frac{3Bs}{|Z|}\sqrt{1-\Bigl(\frac{3(1+\rho)B\sin\theta}{s}\Bigr)^2}+\frac{9(1+\rho)B^2\,r}{|Z|^2},
\qquad
L_-^{(1)}=\frac{s^2}{|Z|}\Bigl(k\sqrt{1-(1+\rho)^2k^2\sin^2\theta}-(1+\rho)k^2\cos\theta\Bigr).
$$

$L_+$ is the exact export limit whenever one phase is the worst export vertex (§5: proved for $X/R\le3$; in floating point it held in every solve up to $X/R=300$). $L_-^{(1)}$ is the import value of the one-phase vertex; at $\rho=0$ it is the exact import limit for every $X/R$ (§4). At $\theta=0$ these are R1's formulas.

**The $|Z|$ shortcut is unsafe.** R1's formula with $r$ replaced by $|Z|$ gives $(3B/|Z|)(s+3B(1+\rho))$, which exceeds $L_+$ by
$\frac{3Bs}{|Z|}\bigl(1-\sqrt{\cdots}\bigr)+\frac{9(1+\rho)B^2}{|Z|}(1-\cos\theta)>0$ for every $\theta>0$. Using the resistance alone overstates it further.

## 4. Two active phases: an exact identity

Rotate and permute so the active phases have source phasors $\varepsilon=e^{i\pi/3}$ and $\bar\varepsilon$ and the idle phase $-1$. Write $\hat h_1=\varepsilon x_1$, $\hat h_2=\bar\varepsilon x_2$, $a=(x_1+x_2)/2$, $b=(x_1-x_2)/2$. With $\omega=\varepsilon^2$ the vertex equations are

$$
x_1+e^{-i\theta}\bigl[(1+\rho)|x_1|^2+\rho\,\omega x_1\overline{x_2}\bigr]=\hat t,\qquad
x_2+e^{-i\theta}\bigl[(1+\rho)|x_2|^2+\rho\,\bar\omega x_2\overline{x_1}\bigr]=\hat t ,
$$

and $|w|=|W|$ with $W:=a-i\sqrt3\,b$. Without reactance, conjugation symmetry forces $x_2=\overline{x_1}$ and gives R1's closed form; with reactance that symmetry is gone. Instead, adding and subtracting the equations (the sum's bracket is the real number $\|\hat h\|^2+\rho|\hat h_1+\hat h_2|^2$) and expanding gives the exact identity

$$
W+e^{-i\theta}(1+2\rho)|W|^2=\hat t-e^{-i\theta}E,\qquad
E=-(2+6\rho)|b|^2+2\sqrt3(1+3\rho)\,\mathrm{Im}(a\bar b)-2\sqrt3\,i(1+\rho)\,\mathrm{Re}(a\bar b).
$$

The $|a|^2$ terms cancel exactly, which is the point of the identity. (Checked by hand and numerically to $10^{-17}$ on 30 solved cases.)

**Bounds** ($0\le\rho\le1$, every $\theta$, $\mu=0.95345$): the difference equation gives $|b|\bigl(2-(4+6\rho)|a|-\sqrt3\rho|b|\bigr)\le\sqrt3\rho|a|^2$, hence $|b|\le\rho K_b|a|^2$; and $|E|\le(1+3\rho)|b|(2|b|+2\sqrt3|a|)\le\rho K_E|\hat t|^3$ using $|a|\le|\hat t|/\mu$. The map $\Phi(\psi)=\psi+e^{-i\theta}(1+2\rho)|\psi|^2$ satisfies $|\Phi(x)-\Phi(y)|\ge(1-(1+2\rho)(|x|+|y|))|x-y|$, so it is injective on $|\psi|\le R_0=0.0158$, which contains both $W$ and the root of $\Phi(\psi)=\hat t$. Therefore

$$
\bigl|\,|w_{\text{two}}|-m_{1+2\rho}(\hat t)\,\bigr|\le\rho K_e|\hat t|^3,\qquad K_e=16.883 .
$$

So two active phases act like one active phase with return factor $1+2\rho$ in place of $1+\rho$, up to a third-order error (largest observed ratio 13.94). At $\rho=0$, $b=E=0$ and the two vertices tie exactly for every $X/R$.

## 5. Ordering for $0\le X/R\le3$

**Theorem.** Let $0<\rho\le1$, $0\le X/R\le3$ and $0<|\hat t|\le q$. For exports the one-phase vertex has strictly larger $|w|$ than the two-phase vertex; for imports the two-phase vertex does.

*Proof.* Put $\beta_1=1+\rho$, $\beta_2=1+2\rho$, $m_{\max}=0.0152$. By §4 it suffices that the gap between $m_{\beta_1}$ and $m_{\beta_2}$ exceeds $\rho K_e|\hat t|^3$.

*Imports,* $\hat t=-\tau$. Let $\nu_\beta(m)$ be the import right-hand side of §3 and $m_1=m_{\beta_1}(\tau)$. Then $\nu_{\beta_1}(m_1)-\nu_{\beta_2}(m_1)\ge\rho m_1^2\cos\theta\ge\rho\tau^2\cos\theta$, because $\partial_\beta\nu\le-m^2\cos\theta$ and $\nu(m)\le m$. Since $0<\nu_{\beta_2}'\le1$ on the branch, $m_{\beta_2}(\tau)-m_1\ge\rho\tau^2\cos\theta$. This exceeds $\rho K_e\tau^3$ because $K_eq=0.2381<1/\sqrt{10}\le\cos\theta$.

*Exports.* Let $\mu_\beta(m)$ be the export right-hand side and $m_2=m_{\beta_2}(\hat t)$. Integrating $\partial_\beta\mu=m^2\cos\theta-\beta m^3\sin^2\theta/\sqrt{1-\beta^2m^2\sin^2\theta}$ over $[\beta_1,\beta_2]$ gives $\mu_{\beta_2}(m_2)-\mu_{\beta_1}(m_2)\ge\rho m_2^2(\cos\theta-\sigma\sin^2\theta)$ with $\sigma=\frac{(\beta_1+\beta_2)m_{\max}}{2\sqrt{1-\beta_2^2m_{\max}^2}}$. Since $\mu_{\beta_1}'\le1+2\beta_1m_{\max}$ and $m_2\ge\hat t/(1+\beta_2m_{\max})$,

$$
m_{\beta_1}(\hat t)-m_2\ \ge\ \frac{\rho\hat t^2(\cos\theta-\sigma\sin^2\theta)}{(1+2\beta_1m_{\max})(1+\beta_2m_{\max})^2},
$$

which exceeds $\rho K_e\hat t^3$ because the checker gives $0.2761<0.2820\le\cos\theta-\sigma\sin^2\theta$ at $X/R=3$, the worst case. All constants increase with $\rho$, so $\rho=1$ covers $0<\rho\le1$. $\square$

**Consequences for $X/R\le3$.** $L_+$ of §3 is the exact export limit. The import limit is where the two-phase vertex reaches $k$. A closed-form approximation is $L_-^{(1)}$ with $1+\rho$ replaced by $1+2\rho$; §4's bound turns into a rigorous bracket, and at the reference point the approximation is 0.6–3.3 W below the certified value (below in every tabulated case, not proved in general).

The restriction $X/R\le3$ comes from the constants, not from the truth: in floating point the ordering holds up to the critical ratios of §6.

## 6. Large $X/R$: the import ordering reverses

A formal expansion (validated, not proved) gives

$$
|w_{\text{one}}|^2-|w_{\text{two}}|^2\approx\rho\hat t^3\Bigl\{2\cos\theta+\hat t\bigl[(4+3\rho)\sin^2\theta+(3\rho-4)\cos^2\theta\bigr]\Bigr\}.
$$

For exports both terms keep one phase worst, since $2\cos\theta-4\hat t\cos^2\theta>0$. For imports ($\hat t<0$) the bracket changes sign once $|\hat t|(4+3\rho)\sin^2\theta\gtrsim2\cos\theta$; at the import limit $|\hat t|\approx k$ this means $\cos\theta\lesssim k(4+3\rho)/2$. The sign rule agreed with full solves in 81/81 cases with $X/R$ from 5 to 300.

Floating-point critical ratios at the reference point, where one- and two-phase import limits coincide: $X/R=35.626$ ($\rho=0.1$), $27.836$ ($\rho=0.5$), $21.853$ ($\rho=1$).

**Certified counterexample** ($s=230$ V, $r=0.4$ Ω, $X=12$ Ω, $\rho=B=1$). At 57.398600 W of import per phase the interval enclosures give $N\le0.999999971$ V at the one-phase vertex and $N\le0.999838723$ V at the two-phase vertex, so by §2 the whole box $[-57.398600,0]^3$ W is acceptable. At 57.398603 W the one-phase vertex has $N\ge1.000000023$ V. So the import limit lies in $[57.398600,57.398603]$ W and is set by **one** importing phase, while the two-phase corner alone would allow 57.4079 W. The normalized power is $|\hat t|\approx0.01303<q$, inside the proof domain.

Whether any low-voltage feeder segment reaches $X/R$ near 20 is not assessed here. The practical reading is narrower: a screen that checks only R1's two-phase import corner is safe for $X/R\le3$ (proved) but not for every impedance.

## 7. Reference values

$s=230$ V, $r=0.4$ Ω, $B=1$ V; W per phase. "Certified" brackets come from interval enclosures of both import vertices at the lower end and of the two-phase vertex at the upper end.

| $X/R$ | $\rho$ | $L_+$ exact | $\lvert Z\rvert$ shortcut | $L_-$ exact [certified bracket] | $L_-$ approx. ($1+2\rho$) | one-phase import vertex |
|---|---|---|---|---|---|---|
| 0 | 0 | 1747.5000 | 1747.5000 | 1702.5000 (tie) | 1702.5000 | 1702.5000 |
| 0 | 1 | 1770.0000 | 1770.0000 | 1660.8071 [1660.807119, 1660.807122] | 1657.5000 | 1680.0000 |
| 0.25 | 0 | 1694.6639 | 1695.3240 | 1652.3110 (tie) | 1652.3110 | 1652.3110 |
| 0.25 | 1 | 1715.8153 | 1717.1522 | 1613.0121 [1613.012060, 1613.012063] | 1609.8910 | 1631.1094 |
| 0.5 | 0 | 1560.8607 | 1563.0115 | 1524.8607 (tie) | 1524.8607 | 1524.8607 |
| 0.5 | 1 | 1578.7819 | 1583.1361 | 1491.3339 [1491.333926, 1491.333929] | 1488.6506 | 1506.7819 |
| 1 | 0 | 1230.9573 | 1235.6691 | 1208.4573 (tie) | 1208.4573 | 1208.4573 |
| 1 | 1 | 1242.0517 | 1251.5790 | 1187.3340 [1187.333985, 1187.333988] | 1185.5422 | 1197.0517 |
| 3 | 0 | 547.7011 | 552.6080 | 543.2011 (tie) | 543.2011 | 543.2011 |
| 3 | 1 | 549.8258 | 559.7231 | 538.9694 [538.969364, 538.969367] | 538.3669 | 540.8258 |

The $X/R=0$ rows reproduce R1 (1,747.5, 1,770, 1,702.5 and 1,660.80712 W).

**Mixed signs, floating point only.** The symmetric signed cap of [SIGNED.md](SIGNED.md) at $\rho=1$ becomes 856.60045 W ($X/R=0$, matching SIGNED.md), 831.22582 W (0.25), 766.81864 W (0.5) and 607.11359 W (1), with one export and two imports the worst corner throughout. These values are neither certified nor backed by a proof of the corner ordering with reactance.

## 8. How this was checked

`python3 reactance.py` (standard library only, a few seconds) prints 19/19 passing checks.

* **Part A, exact rational arithmetic.** Every numerical inequality used in §§2–5: the polydisc and contraction constants, the location radius, the convexity margin, the one-phase root bounds and monotonicity, $K_b$, $K_E$, $R_0$, injectivity, and both ordering inequalities at $X/R=3$, $\rho=1$ (13 checks).
* **Part B, floating point (illustration, not proof).** Full three-phase fixed-point solves: one-phase closed forms (max error $10^{-15}$); zero ordering violations for $X/R\le3$ on 1,920 vertex pairs; the §4 error ratio (13.94 against the proved 16.88); about 3,000 random lines up to $X/R=48$, all with positive second differences; the third-order sign rule (81/81); exports up to $X/R=300$ (480 cases, one phase always worst); the two-phase identity residual; and the signed caps above.
* **Part C, interval arithmetic.** Rational endpoints rounded outward to $2^{-110}$. Each enclosure takes a floating-point candidate, bounds its residual and applies an a-posteriori contraction radius $R/(1-\alpha)$ with $\alpha$ computed for the reactive map, as in R1 §5. This certifies the five import brackets and the counterexample (6 checks).

The derivations in §§2–4 were checked by hand. Nothing is formally verified. A Lean formalization of R1 §§2–3 (the first item in [NEXT.md](NEXT.md)) would cover §2 here too, since only absolute values enter; it was not attempted because the toolchain could not be installed in this session.

## 9. Limitations

* Same $X/R$ for phase and return conductors. A return with a different angle breaks the single unit factor of §1; §2's argument still goes through (it needs only absolute values), but §§3–6 would change.
* No mutual impedance between conductors, so this is not yet a Carson-type line model.
* The ordering proof covers $X/R\le3$; between 3 and the critical ratios the ordering rests on floating-point solves.
* The third-order expansion in §6 is formal; only the counterexample at $X/R=30$ is certified.
* Constant real powers, balanced source, equal phases, synthetic model; no engineering validation, no claim of novelty and no permission to use any value in a network.

## Handoff

* **Changed:** new files `REACTANCE.md` and `reactance.py` in `projects/grid-envelopes/`. No existing file was edited.
* **Checked:** see §8; the reference column at $X/R=0$ reproduces R1 and SIGNED.md.
* **Uncertain:** the location of the reversal (floating point), the signed caps with reactance (floating point), and everything listed in §9.
* **GLOBAL.md (done 16 December 2026: recorded as R16; the suggestion below is kept for reference):** add `REACTANCE.md` to the Grid envelopes row, and an evidence entry such as: "*R1 with line reactance* ([REACTANCE.md](grid-envelopes/REACTANCE.md)): corner reduction holds for every X/R in units s²/|Z|; exact closed-form export limit (R1's formula with r→|Z| overstates it); two imports are worst for X/R ≤ 3 (proved), but one import becomes worst above X/R ≈ 22 at ρ = 1 (interval-certified at X/R = 30). Evidence: AI proof, exact rational constants, interval certificates, floating-point solves ([reactance.py](grid-envelopes/reactance.py)). Would change it: a proof flaw, a Carson-type model with mutual coupling, or a return path with a different X/R."
* **Next questions:** prove the signed-cap corner ordering with reactance (§7 suggests it survives at least to $X/R=1$); allow a different return-path $X/R$; add mutual impedance; push the ordering proof past $X/R=3$ toward the true critical ratio.
