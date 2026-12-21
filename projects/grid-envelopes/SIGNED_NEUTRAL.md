# The signed corner for reduced neutrals, and the sign inside the band

[Signed cap on a general line](SIGNED_RETURN.md) · [Reduced neutrals](REDUCED_NEUTRAL.md) · [Phase order](PHASE_ORDER.md) · [Return path](RETURN_PATH.md) · [Checker](signed_neutral.py)

16 December 2026 · AI-authored proof (Claude, Anthropic) with an exact-arithmetic checker for the series, every constant and every threshold, and floating-point checks of each bound. Not independently reviewed.

## Claim

Take the symmetric line $V_i=su_i+aI_i+b\sum_jI_j$ of [RETURN_PATH.md](RETURN_PATH.md) with complex $a,b$ and $0<|b|\le\rho|a|$ for $\rho\in\{1,\tfrac32,2\}$, and the symmetric signed box $[-L,L]^3$ of per-phase powers. As in [SIGNED_RETURN.md](SIGNED_RETURN.md), only **EII** (one phase exporting $L$, two importing $L$) and **EEI** (two exporting, one importing) can bind. Write $\tau=|a|L/s^2\in(0,q]$ with $q=0.0145$, $a=|a|e^{i\theta}$ and $b=|b|e^{i\varphi_b}$, $g=|b|/|a|$.

1. **Fourth-order law (Theorem 1).** With $G(\pm\tau)=|w|$ at the EII and EEI vertices,
$$G(\tau)^2-G(-\tau)^2=16\,g\,\tau^3\Bigl[\cos\varphi_b\,(1+\tau^2A)+\tau^2B+R_7\Bigr],$$
$$A=1+\cos2\theta+12g^2-6g\cos(\varphi_b-\theta)-32g^2\cos^2\varphi_b,\qquad B=-3g\cos\theta-5\sin\varphi_b\sin2\theta,$$
and $|R_7|\le\varepsilon_7(\tau)$ with $\varepsilon_7(q)=1.003\cdot10^{-4}$, $2.757\cdot10^{-4}$, $7.635\cdot10^{-4}$ for $\rho=1,\tfrac32,2$.
2. **Angle rule (Corollary 1).** EII is strictly worse when $\cos\varphi_b>c^*$ and EEI when $\cos\varphi_b<-c^*$, with $c^*=0.00163$, $0.00207$, $0.00285$ on the whole range $0<\tau\le q$ (return $X/R$ below 613, 483, 350). For $|b|\le|a|$ this replaces SIGNED_RETURN's $0.0315$ (at its range $q=0.0141$ the new value is $0.00154$), and for $|a|<|b|\le2|a|$ (reduced neutrals) it is new.
3. **At the cap (Corollary 2).** For $B=1$ V and $s\ge220$ V the cap has $\tau^*\le0.006941$, $0.007010$, $0.007088$ and the threshold is $c^*=0.000354$, $0.000429$, $0.000519$ (return $X/R$ below 2824, 2331, 1926; at 230 V: 0.000324, 0.000391, 0.000472). SIGNED_RETURN's cap threshold was 0.0077 for $|b|\le|a|$.
4. **Inside the band (Corollary 3).** Where $|\cos\varphi_b|\le c^*$, the binding class is given by the sign of $\cos\varphi_b(1+\tau^2A)+\tau^2B$ whenever that number exceeds $\varepsilon_7(\tau)$ in size. For a purely reactive inductive return ($\varphi_b=90°$) and a phase loop angle $0\le\theta<90°$, $B=-\cos\theta\,(3g+10\sin\theta)<0$, so **EEI binds**; at the cap this is proved whenever $\cos\theta(3g+10\sin\theta)$ exceeds 0.108 ($|b|\le|a|$) or 0.652 ($|b|\le2|a|$), for example for every resistive phase loop with $0.037\le|b|/|a|\le2$. This proves the row of SIGNED_RETURN §8 marked "EEI (not proved)".
5. **Sharpness.** At $\tau=q$ the largest $|\cos\varphi_b|$ at which floating-point sweeps find a sign change is 0.00152 ($|b|\le|a|$) and 0.00205 ($|b|\le2|a|$), against the proved 0.00163 and 0.00285. The proved band is $\tau^2B^*$ (the exact leading term, $B^*=\max|B|$) plus $\varepsilon_7$, divided by $1-\tau^2A^*$.

What is proved is which vertex decides. The caps themselves are evaluated in floating point.

## 1. Model and what is reused

Notation as in [SIGNED_RETURN.md §1](SIGNED_RETURN.md): $\zeta=a/|a|=e^{i\theta}$, $\beta=b/a$, $\gamma=\zeta\beta=b/|a|=ge^{i\varphi_b}$, $u=(1,\omega^2,\omega)$, $t_i=|a|P_i/s^2$ (export positive), offset form $y_i=\overline{u_i}z_i$,
$$y_i=1+c\,\overline{u_i}+\zeta t_i/\overline{y_i},\qquad c=\zeta\beta\sum_jt_ju_j/\overline{y_j},\qquad w=\sum_iu_i^2y_i,$$
and $t=\tau v$ with $v=(1,-1,-1)$, so $\tau>0$ is EII and $\tau<0$ is EEI.

From [REDUCED_NEUTRAL.md](REDUCED_NEUTRAL.md) (Propositions 1 and 2, valid for $|\beta|\le2$ and $|t_i|\le q=0.0145$): the voltage-acceptable root is unique and has $|y_i-1|\le0.0816$, and on any box inside the domain the largest $|w|$ is at a vertex. With uniqueness, SIGNED_RETURN §2 applies word for word: the rotation $z'_i=\omega^2z_{i-1}$ gives $w=0$ at $\pm(L,L,L)$ and makes the six mixed vertices two classes, $G(\tau)$ and $G(-\tau)$; the signed limit $M(L)=\max(G(\tau),G(-\tau))$ is nondecreasing; the cap is the first $L$ with $M(L)=k=3B/s$; and the larger class there sets it.

## 2. The series

**Complexified model.** Replace $\overline{y_i}$ by an independent unknown $\tilde y_i$ and $\bar\beta$ by an independent parameter $\tilde\beta$, keep $\zeta$ on the unit circle with $\tilde\zeta=\bar\zeta$, and allow complex $\tau$:
$$y_i=1+c\,\overline{u_i}+\zeta t_i/\tilde y_i,\quad \tilde y_i=1+\tilde c\,u_i+\tilde\zeta t_i/y_i,\quad c=\zeta\beta\sum_jt_ju_j/\tilde y_j,\quad \tilde c=\tilde\zeta\tilde\beta\sum_jt_j\overline{u_j}/y_j.$$
Put $w=\sum u_i^2y_i$, $\tilde w=\sum\overline{u_i}^2\tilde y_i$, $\Phi(\tau)=w\tilde w$ and $D_2(\tau)=\Phi(\tau)-\Phi(-\tau)$. At physical parameters ($\tau$ real, $\tilde\beta=\bar\beta$) the root has $\tilde y=\bar y$, so $\Phi(\tau)=G(\tau)^2$ and $D_2(\tau)=G(\tau)^2-G(-\tau)^2$.

**Exact coefficients.** The checker iterates the fixed-point map on truncated power series in $\tau$ with coefficients in $\mathbb Q(\omega)[\zeta,\bar\zeta,\beta,\tilde\beta]$ (the series class of [phase_order.py](phase_order.py), $\zeta\bar\zeta=1$), raising the order by one per step, and obtains $D_2=\sum_nc_n\tau^n$ exactly through $\tau^{15}$. Its findings:

* every $c_n$ has rational coefficients, $c_n=0$ for even $n$ (by construction), and every monomial of every $c_n$ has degree at least 1 in $(\beta,\tilde\beta)$;
* $c_3=8(\gamma+\bar\gamma)=16g\cos\varphi_b$;
* $c_5=8(\gamma+\bar\gamma)-24(\bar\zeta\gamma^2+\zeta\bar\gamma^2)-16(\bar\zeta^2\gamma+\zeta^2\bar\gamma)+24(\zeta^2\gamma+\bar\zeta^2\bar\gamma)-48g^2(\zeta+\bar\zeta)-96g^2(\gamma+\bar\gamma)-64(\gamma^3+\bar\gamma^3)$, that is
$$\frac{c_5}{16g}=\cos\varphi_b-3g\cos(2\varphi_b-\theta)-2\cos(\varphi_b-2\theta)+3\cos(\varphi_b+2\theta)-6g\cos\theta-12g^2\cos\varphi_b-8g^2\cos3\varphi_b=\cos\varphi_b\,A+B.$$
The last step uses $2\cos\varphi\cos(\varphi-\theta)=\cos(2\varphi-\theta)+\cos\theta$, $-2\cos(\varphi-2\theta)+3\cos(\varphi+2\theta)=\cos\varphi\cos2\theta-5\sin\varphi\sin2\theta$ and $\cos3\varphi=4\cos^3\varphi-3\cos\varphi$; the checker verifies $c_5=8(\gamma+\bar\gamma)A+16gB$ as an identity of polynomials, writing $g\cos\varphi_b=(\gamma+\bar\gamma)/2$, $g\sin\varphi_b=(\gamma-\bar\gamma)/2i$ and $g^2=\beta\tilde\beta$.

**Weighted sizes.** A monomial $\zeta^{j}\bar\zeta^{l}\beta^{m}\tilde\beta^{p}$ with $m+p\ge1$ has modulus at most $g\rho^{m+p-1}$ when $|\beta|=|\tilde\beta|=g\le\rho$, and a coefficient $x+y\omega$ has modulus at most $|x|+|y|$. Summing gives $|c_n|\le C_ng$ with

| $\rho$ | $C_7$ | $C_9$ | $C_{11}$ | $C_{13}$ | $C_{15}$ |
|---|---|---|---|---|---|
| 1 | 35744 | 2560016 | 193144640 | 15207519488 | 1237820834432 |
| 3/2 | 95312 | 11448480 | 1441232322 | 192673390340 | 26614397817469 |
| 2 | 205664 | 38402912 | 7209001376 | 1470480830816 | 307982551515680 |

($C_3=16$ and $C_5=560$, $1032$, $1664$; the values for $\rho=3/2$ are rounded up.)

## 3. The tail

**Polydisc.** Fix $R=0.46$ and $T=0.0620$, $0.0450$, $0.0353$ for $\rho=1,\tfrac32,2$. On $|\tau|\le T$, $|\beta|,|\tilde\beta|\le\rho$, $|y_i-1|,|\tilde y_i-1|\le R$ one has $|c|\le3\rho T/(1-R)$, so the map sends the polydisc into $|y_i-1|\le(1+3\rho)T/(1-R)<R$, and its Lipschitz constant in the sup norm is $(1+3\rho)T/(1-R)^2<0.86$. The root is therefore analytic in $(\tau,\beta,\tilde\beta)$ on a neighbourhood of the closed polydisc (the inequalities are strict, so they survive a slightly larger $\rho$ and $T$); at physical parameters it is the voltage-acceptable root, which lies within 0.0816 of 1. Every term of the map that depends on $(y,\tilde y)$ carries a factor $t$, so two inputs that agree through order $m$ in $\tau$ give outputs that agree through order $m+1$; the Taylor coefficients of the iterates therefore settle one order per step, and since the iterates converge uniformly, the settled values are the Taylor coefficients of the root. These are exactly what the truncated iteration computes, so the $c_n$ above are the Taylor coefficients of $D_2$.

**Size of $w$.** Since $\sum u_i=\sum u_i^2=0$ and $u_i^2\overline{u_i}=u_i$, $w=\zeta\tau\sum_iu_i^2v_i/\tilde y_i$ with $\sum u_i^2v_i=2$, so $|w|\le M_w=T(2+3R/(1-R))$, and the same for $\tilde w$. Hence $|D_2|\le2M_w^2$ on the polydisc.

**Cauchy and Schwarz.** For fixed $(\zeta,\beta,\tilde\beta)$ the Cauchy estimate on $|\tau|=T$ gives $|c_n|\le2M_w^2/T^n$. At $\beta=\tilde\beta=0$ the phases decouple, $y_i=Y(t_i)$, so $w=Y(\tau)-Y(-\tau)$ is odd, $\Phi$ is even and $D_2\equiv0$; every $c_n$ therefore vanishes at $\beta=\tilde\beta=0$, and the Schwarz lemma on the bidisc of radius $\rho$ gives $|c_n|\le(2M_w^2/\rho)\,g/T^n$. Summing over odd $n\ge17$ with $x=\tau/T$:
$$\varepsilon_7(\tau)=\frac1{16\tau^3}\Bigl[\sum_{n=7,9,\dots,15}C_n\tau^n+\frac{2M_w^2}{\rho}\,\frac{x^{17}}{1-x^2}\Bigr].$$
The tail term contributes $6.5\cdot10^{-8}$, $5.6\cdot10^{-6}$ and $1.7\cdot10^{-4}$ to $\varepsilon_7(q)$ for $\rho=1,\tfrac32,2$; most of the rest comes from $C_7$.

## 4. Results and proofs

**Theorem 1.** For $0<g\le\rho$ and $0<\tau\le q$, $G(\tau)^2-G(-\tau)^2=16g\tau^3[\cos\varphi_b(1+\tau^2A)+\tau^2B+R_7]$ with $|R_7|\le\varepsilon_7(\tau)$.

*Proof.* $D_2=c_3\tau^3+c_5\tau^5+\sum_{n\ge7}c_n\tau^n$; insert §2 for $c_3,c_5$ and §§2–3 for $|\sum_{n\ge7}c_n\tau^n|\le16g\tau^3\varepsilon_7(\tau)$. $\square$

**Bounds on $A$ and $B$.** $|B|\le3g|\cos\theta|+5|\sin2\theta|=|\cos\theta|(3g+10|\sin\theta|)\le B^*$, where $B^*$ is the maximum of $\sqrt{1-s^2}(3\rho+10s)$ on $[0,1]$, attained at the root of $20s^2+3\rho s-10$: $B^*\le7.2232$, $8.4004$, $9.6135$. Also $-6g-20g^2\le A\le2+6g+12g^2$, so $|A|\le A^*=2+6\rho+20\rho^2$ (28, 56, 94).

**Corollary 1 (angle rule).** Let $c^*(\tau)=(\tau^2B^*+\varepsilon_7(\tau))/(1-\tau^2A^*)$, which increases with $\tau$. If $|\cos\varphi_b|>c^*(\tau)$ then $\cos\varphi_b(1+\tau^2A)$ outweighs $\tau^2B+R_7$, so $G(\tau)>G(-\tau)$ (EII) when $\cos\varphi_b>0$ and $G(\tau)<G(-\tau)$ (EEI) when $\cos\varphi_b<0$. The values $c^*(q)$ are in the claim. $\square$

**Corollary 2 (at the cap).** The same series for $\Phi$ gives $\Phi=4\tau^2+\sum_{n\ge3}a_n\tau^n$ with $|a_n|\le P_n$ (the same sums with weights $\rho^{m+p}$) and Cauchy tail $M_w^2x^{16}/(1-x)$, so $G(\pm\tau)\ge2g_0\tau$ on $0<\tau\le q$ with $g_0=0.98237$, $0.9726$, $0.96192$. Then $M(L)\ge k$ once $\tau\ge k/(2g_0)$, so the cap has $\tau^*\le k/(2g_0)<q$, and Corollary 1 applies there with $c^*(k/(2g_0))$:

| $\rho$ | $\tau^*\le$ (220 V) | $c^*$ at 220 V | $c^*$ at 230 V | return $X/R$ decided below (220 V) |
|---|---|---|---|---|
| 1 | 0.006941 | 0.000354 | 0.000324 | 2824 |
| 3/2 | 0.007010 | 0.000429 | 0.000391 | 2331 |
| 2 | 0.007088 | 0.000519 | 0.000472 | 1926 |

**Corollary 3 (inside the band).** By Theorem 1 the sign of $G(\tau)-G(-\tau)$ is the sign of $\cos\varphi_b(1+\tau^2A)+\tau^2B$ whenever $|\cos\varphi_b(1+\tau^2A)+\tau^2B|>\varepsilon_7(\tau)$. For $\cos\varphi_b=0$ this reads $|B|>\varepsilon_7(\tau)/\tau^2$, and $\varepsilon_7(\tau)/\tau^2$ increases with $\tau$, so at the cap it suffices to check it at $\tau=k/(2g_0)$, where it is 0.1080, 0.2945, 0.6520 at 220 V. With an inductive return ($\varphi_b=+90°$), $B=-\cos\theta(3g+10\sin\theta)$; with a capacitive one ($\varphi_b=-90°$), $B=-\cos\theta(3g-10\sin\theta)$. $\square$

The band left open is now the set where the explicit two-term expression is within $\varepsilon_7$ of zero: at the cap, $\varepsilon_7\le5.2\cdot10^{-6}$, $1.5\cdot10^{-5}$, $3.3\cdot10^{-5}$ against a band of half-width up to $c^*$.

## 5. Consequences

* **SIGNED_RETURN.** Its theorem follows from Theorem 1 with a 20 times narrower band (0.0315 → 0.00154 at its range $q=0.0141$; 0.0077 → 0.000354 at the cap). Its next questions (1), the sign inside the band, and (3), $|b|\le2|a|$, are answered; (4) is partly addressed, since the series argument here is a different proof of its §6 conclusion (by the same AI, so not independent review). Its row "phase 0, return purely reactive: EEI (not proved)" is now proved (Corollary 3 with $\theta=0$, $g=1$).
* **Reduced neutrals.** On a line whose return coupling is up to twice the phase impedance, one export with two imports sets the signed cap whenever the return resistance is positive and the return $X/R$ is below 350 over the whole range, or below 1926 at the cap ($s\ge220$ V, $B=1$ V); two exports with one import set it when the return resistance is negative beyond the same angle.
* **Reference caps** ($|a|=0.4$ Ω, $s=230$ V, $B=1$ V, W per phase, floating point; "proved" says which result decides the binding class at the computed cap):

| phase $X/R$ | $\lvert b\rvert/\lvert a\rvert$ | return $X/R$ | cap | binds | proved by |
|---|---|---|---|---|---|
| 0.25 | 2 | 0.25 | 851.254 | EII | Corollary 1 |
| 1 | 2 | 1 | 854.909 | EII | Corollary 1 |
| 3 | 2 | 3 | 859.993 | EII | Corollary 1 |
| 3 | 2 | 30 | 863.344 | EII | Corollary 1 |
| 0 | 2 | 100 | 863.123 | EII | Corollary 1 |
| 1 | 2 | 1000 | 863.581 | EII | Corollary 1 |
| 0 | 2 | purely reactive | 863.235 | EEI | Corollary 3 |
| 0 | 1 | purely reactive | 862.628 | EEI | Corollary 3 |

The last row is SIGNED_RETURN's 862.62785 W. As there, the two classes differ by about one percent or less, so the value of the result is in knowing which single vertex certifies the cap.

## 6. How this was checked

`python3 -I signed_neutral.py` (standard library only; 25/25 checks; about 50 seconds, mostly the series).

* **Part A1, exact (7 checks):** rational coefficients, the vanishing at $b=0$, $\Phi=4\tau^2+O(\tau^3)$, the closed forms of $c_3$ and $c_5$ (both forms of $c_5$ as polynomial identities), and the table of $C_n$.
* **Part A2, exact (8 checks):** the polydisc for each $\rho$, $B^*$ (bracketing the critical point by bisection), $A^*$, $\varepsilon_7$, $c^*$ on the whole range and at the cap, $g_0$ and $\tau^*\le k/(2g_0)<q$, the comparison with SIGNED_RETURN's range, and the purely reactive case at the cap.
* **Part B, floating point (10 checks):** the trigonometric forms against the series at 300 random lines; the series against direct solves (error $10^{-11}$, far below the proved tail); the remainder $R_7$ against $\varepsilon_7$ on 2,500 random lines per $\rho$ (largest ratio 0.90, 0.83, 0.70, so the bound is nearly attained); the angle rule on about 1,500 random lines outside the band and the two-term rule on about 1,400 inside it; the lossless tie and the reversal antisymmetry at $|b|=2|a|$; and the true band at $\tau=q$ on a grid of phase angles and $|b|/|a|$, which lies inside the proved one.

The proof was written by hand and checked line by line against the exact computation. No proof assistant was used, and the same AI wrote the proof and the checks, so this is not independent review. On 21 December 2026 a separate AI session recomputed §2 from the equations with its own series code ([`phase_order_series_check.py`](phase_order_series_check.py), Part 3). It reproduced $c_3$, $c_5$ (as a polynomial identity), every $C_n$, and §3's polydisc and $\varepsilon_7(q)$. The printed $\varepsilon_7(q)$ values lie below the exact bounds in the fifth significant digit (1.00330, 2.75739, 7.63527 $\cdot10^{-4}$); `signed_neutral.py` uses the exact values. The Schwarz step was checked in [SCHWARZ_CAUCHY.md](SCHWARZ_CAUCHY.md). This is still AI checking, not expert review.

## 7. Limitations

* A thin set inside the band (where the two-term expression is within $\varepsilon_7$ of zero) is still open, and so are lines with $|b|>2|a|$, which need a corner reduction beyond REDUCED_NEUTRAL's ([SIGNED_HEAVY](SIGNED_HEAVY.md) now gives one up to $4.57|a|$ and the angle rule there for return X/R up to 1000).
* Symmetric (transposed) lines, balanced source, one three-phase prosumer at constant power, equal ranges on the three phases.
* The caps are floating point; certifying one needs an interval enclosure at its binding vertex only.
* The constants $C_n$ bound each coefficient by the sum of its terms' sizes; they are uniform in the angles, which keeps $\varepsilon_7$ simple but is not optimal for any one line.

## Handoff

* **What changed:** new files `SIGNED_NEUTRAL.md` and `signed_neutral.py`; pointer sentences in SIGNED_RETURN.md; the R16 rows of GLOBAL.md, the grid-envelopes README and NEXT.md updated.
* **Uncertain:** the thin set above and all caps (floating point).
* **Next questions:** (1) $|b|>2|a|$: a convexity proof for the corner reduction beyond twice the phase impedance (done up to $4.57|a|$ in [SIGNED_HEAVY](SIGNED_HEAVY.md), which also carries the angle rule there for return X/R up to 1000); (2) certified enclosures of the binding vertex for the reference caps; (3) an independent check of the series and tail argument (another agent or a proof assistant; a separate AI session reproduced the series and tail constants on 21 December 2026, see §6, so expert or proof-assistant review remains); (4) unequal ranges, where all six mixed corners compete.
