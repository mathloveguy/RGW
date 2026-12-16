# Which mixed corner sets the signed cap on a general line

[R1](THEOREM.md) · [Signed cap for R1](SIGNED.md) · [Reactance](REACTANCE.md) · [Return path](RETURN_PATH.md) · [European feeder](EU_RETURN.md) · [Checker](signed_return.py)

16 December 2026 · AI-authored proof (Claude, Anthropic) with an exact-arithmetic checker for every constant and floating-point checks of every lemma. Not independently reviewed.

## Claim

Take the general symmetric line of [RETURN_PATH.md](RETURN_PATH.md), $V_i=su_i+aI_i+b\sum_jI_j$ with complex $a,b$ and $0<|b|\le|a|$, and the symmetric signed box $[-L,L]^3$ of per-phase powers. Only two vertex classes can bind: **EII** (one phase exporting $L$, two importing $L$) and **EEI** (two exporting, one importing). With normalized power $\tau=|a|L/s^2\in(0,q]$, $q=0.0141$, and $\varphi_b=\arg b$:

1. **Theorem.** $|w_{\rm EII}|^2-|w_{\rm EEI}|^2=16\,(|b|/|a|)\,\tau^3\,(\cos\varphi_b+\Delta)$ with $|\Delta|\le\Delta^*(\tau/q)^2$ and $\Delta^*=0.031430<0.0315$. So **EII is strictly worse when $\cos\varphi_b>0.0315$ (return $X/R<31.7$, resistance positive), and EEI is strictly worse when $\cos\varphi_b<-0.0315$.** No condition on the angle of $a$ or the sign of $\mathrm{Im}\,b$.
2. **At the cap.** For $B=1$ V and $s\ge220$ V the cap lies at $\tau\le0.006942$, where the threshold shrinks to $0.00762$ (0.00697 at 230 V). So the cap is set by EII whenever the return $X/R$ is below 131 with positive resistance, and by EEI when the return resistance is negative beyond the same angle.
3. **Exact ties.** EII and EEI tie for every $\tau$ when $b=0$ (decoupled phases) and when the line is lossless; more generally $D(\zeta,\beta)=-D(-\bar\zeta,\bar\beta)$, so the gap is odd in resistance.
4. **Consequences.** This proves the corner used by SIGNED.md for R1 ($\cos\varphi_b=1$) on every complex line; proves the signed-cap corner that [REACTANCE.md](REACTANCE.md) left open (its floating caps 831.22582 / 766.81864 / 607.11359 W are reproduced and now known to be set by EII); answers question (1) of [RETURN_PATH.md](RETURN_PATH.md#handoff); and on the IEEE European feeder settles every bus: EII at all 905 load-side buses, EEI at the transformer terminals (bus 1, where $\mathrm{Re}\,b<0$).

What is proved is **which vertex decides**. The cap itself is then a one-vertex computation; here it is evaluated in floating point, not certified (except the R1 values, which reproduce SIGNED.md's certified brackets).

## 1. Model

As in [RETURN_PATH.md §1](RETURN_PATH.md): $\zeta=a/|a|$, $\beta=b/a$, $\gamma=\zeta\beta=b/|a|$ (so $|\gamma|=|\beta|\le1$ and $\arg\gamma=\varphi_b$), $u=(1,\omega^2,\omega)$, normalized powers $t_i=|a|P_i/s^2$ (export positive), $z=V/s$, and $z_i=u_i+\zeta(\hat h_i+\beta\sum_j\hat h_j)$ with $\hat h_i=t_i/\overline{z_i}$. The imbalance is $w=\sum_iu_iz_i$ and $N=s|w|/3$; the box is acceptable while $|w|\le k=3B/s$.

**Offset form.** Put $y_i=\overline{u_i}z_i$ (so $z_i=u_iy_i$) and $\varepsilon_i=y_i-1$. Then

$$y_i=1+c\,\overline{u_i}+\zeta\,t_i/\overline{y_i},\qquad c=\zeta\beta S,\qquad S=\sum_it_iu_i/\overline{y_i},\qquad w=\sum_iu_i^2y_i.$$

Throughout $t=\tau v$ with $v=(1,-1,-1)$; $\tau>0$ is EII and $\tau<0$ is EEI. The identities used are $\sum u_i=\sum u_i^2=0$, $\sum v_iu_i=\sum v_iu_i^2=2$, $\sum v_i=-1$, $u_i^3=1$, $t_i^2=\tau^2$.

## 2. Reduction to two numbers

By [RETURN_PATH.md §2](RETURN_PATH.md) (R1 §§2–3 verbatim for $|\zeta|=1$, $|\beta|\le1$, any angles): the voltage-acceptable root is unique and lies in $\|z-u\|_\infty\le0.07$, and on any box of powers inside the domain the maximum of $|w|$ is attained at a vertex.

* **Rotation.** If $z$ solves the model for $t$, then $z'_i=\omega^2z_{i-1}$ solves it for $t'_i=t_{i-1}$, with $w'=\omega w$. (Check: $u_i=\omega^2u_{i-1}$, $\hat h'_i=\omega^2\hat h_{i-1}$.) This uses only $|\omega|=1$, so it holds for complex $\zeta,\beta$.
* Hence the vertices $\pm(L,L,L)$ give $y_1=y_2=y_3$ by uniqueness and $w=0$, and the six mixed vertices form two classes of equal $|w|$: $G(\tau)=|w(\tau v)|$ (EII) and $G(-\tau)$ (EEI).
* The boxes are nested, so $M(L)=\max(G(\tau),G(-\tau))$ is nondecreasing in $L$, and the signed cap is the first $L$ with $M(L)=k$. Whichever class is larger there sets the cap.

## 3. Ties and the reversal symmetry

[RETURN_PATH.md §3](RETURN_PATH.md) maps $(a,b,P)\mapsto(-\bar a,-\bar b,-\sigma P)$ with $|w|$ unchanged, i.e. $(\zeta,\beta,t)\mapsto(-\bar\zeta,\bar\beta,-\sigma t)$. Since $\sigma v=v$,

$$D(\tau;\zeta,\beta):=G(\tau)-G(-\tau)=G(\tau;\zeta,\beta)-G(\tau;-\bar\zeta,\bar\beta).$$

* Lossless line ($\zeta=\pm i$, $\beta$ real): the parameters are fixed by the map, so $D\equiv0$.
* $b=0$: the phases decouple, $y_i=y^0(t_i)$ for the scalar root of $y=1+\zeta t/\bar y$, and $w^0=y^0(\tau)-y^0(-\tau)$ is odd in $\tau$, so $D\equiv0$.
* Under the map $\gamma\mapsto-\bar\gamma$, so $\cos\varphi_b$ changes sign; the theorem below is consistent with this antisymmetry.

## 4. Two exact identities

**Coupling correction.** Let $y_i^0=y^0(t_i)$ be the decoupled root ($\beta=0$, same $\zeta$, $t$), $W_0=w^0$ and $\delta=w-W_0$. With $\eta_i=y_i-y_i^0$ the two equations subtract to $\eta_i+g_i\overline{\eta_i}=c\,\overline{u_i}$, $g_i=\zeta t_i/(\overline{y_i}\,\overline{y_i^0})$. For $|g_i|<1$ this solves to $\eta_i=(c\overline{u_i}-g_i\bar cu_i)/(1-|g_i|^2)$, and $u_i^3=1$ gives

$$\delta=cQ-\bar c\,\Sigma,\qquad Q=\sum_i\frac{u_i}{1-|g_i|^2}=\sum_i\frac{u_i|g_i|^2}{1-|g_i|^2},\qquad \Sigma=\sum_i\frac{g_i}{1-|g_i|^2}.$$

**Parity.** For fixed $(\zeta,\beta)$ split $w(\pm\tau v)$ into $w_o=\tfrac12(w(\tau v)-w(-\tau v))$ and $w_e=\tfrac12(w(\tau v)+w(-\tau v))$. Then

$$G(\tau)^2-G(-\tau)^2=4\,\mathrm{Re}(\overline{w_o}\,w_e),\qquad w_o=W_0+\delta_o,\quad w_e=\delta_e,$$

because $W_0$ is odd. Both $\delta_o,\delta_e$ carry the factor $|\beta|$, which keeps the exact $b=0$ cancellation inside every remainder (the point flagged in RETURN_PATH's handoff).

## 5. Bounds

All bounds hold for $|\zeta|=1$, $|\beta|\le1$ and $0<|\tau|\le q$, at the voltage-acceptable root. Constants are exact rationals in the checker; decimals are rounded.

**Lemma 1 (a priori).** If $|\varepsilon_i|\le x$ for all $i$, then $S=2\tau+\sum t_iu_i(1/\overline{y_i}-1)$ gives $|S|\le|\tau|(2+3x/(1-x))$, and $|\varepsilon_i|\le|c|+|\tau|/(1-x)\le\Lambda(x)|\tau|$ with $\Lambda(x)=(3+x)/(1-x)$. Starting from $x_0=0.07$ and iterating $x_{n+1}=q\Lambda(x_n)$ four times gives $x_4=0.044955$, hence $|\varepsilon_i|\le\lambda|\tau|$ with $\lambda=\Lambda(x_4)=3.18829$. For $\beta=0$, $|\varepsilon_i^0|\le|\tau|/(1-x)$ iterates to $\lambda_0=1.01451$. Write $m=1-\lambda q$, $m_0=1-\lambda_0q$; then $|y_i|\ge m$, $|y_i^0|\ge m_0$, $|S|\le\sigma_1|\tau|$ with $\sigma_1=2+3\lambda q/m=2.14121$, and $|c|\le|\beta|\sigma_1|\tau|$.

**Lemma 2 (expansions of $y$).** $\varepsilon_i=\zeta t_i+c\overline{u_i}+E_{2,i}$ with $E_{2,i}=-\zeta t_i\overline{\varepsilon_i}/\overline{y_i}$, $|E_{2,i}|\le e_2\tau^2$, $e_2=\lambda/m=3.33836$. Substituting $\overline{\varepsilon_i}$ once more,

$$\varepsilon_i=\zeta t_i+c\overline{u_i}-\tau^2-\zeta\bar c\,t_iu_i+E_{3,i},\qquad E_{3,i}=-\zeta t_i\overline{E_{2,i}}+\zeta t_i\overline{\varepsilon_i}^2/\overline{y_i},\quad|E_{3,i}|\le e_3|\tau|^3,$$

$e_3=e_2+\lambda^2/m=13.982$. The same with $c=0$ gives $e_{20}=\lambda_0/m_0=1.02924$, $e_{30}=e_{20}+\lambda_0^2/m_0=2.07341$, and $W_0=y^0(\tau)-y^0(-\tau)=2\zeta\tau(1+\varepsilon_W)$ with $|\varepsilon_W|\le e_{30}\tau^2$.

**Lemma 3 ($S$).** The $y$-equation gives $t_i/\overline{y_i}=\bar\zeta(\varepsilon_i-c\overline{u_i})$, so exactly $S=\bar\zeta(\sum u_i\varepsilon_i-3c)$. Lemma 2 then gives $S=2\tau-2\bar c\tau+\bar\zeta\sum u_iE_{3,i}$, hence $|S-2\tau|\le s_1\tau^2$ with $s_1=2\sigma_1+3e_3q=4.87386$. Using $\bar c=\bar\gamma\bar S$:

$$S=2\tau-4\bar\gamma\tau^2+R_S,\qquad|R_S|\le K_S|\tau|^3,\quad K_S=2s_1+3e_3=51.6937.$$

**Lemma 4 ($\Sigma$).** $|g_i|\le G|\tau|$ with $G=1/(mm_0)=1.06227$. Exactly, $1/(\overline{y_i}\,\overline{y_i^0})=1-\overline{\varepsilon_i}-\overline{\varepsilon_i^0}+r_i$ with $r_i=\overline{\varepsilon_i}^2/\overline{y_i}+\overline{\varepsilon_i^0}^2/\overline{y_i^0}+\overline{\varepsilon_i}\,\overline{\varepsilon_i^0}/(\overline{y_i}\,\overline{y_i^0})$, $|r_i|\le r_g\tau^2$, $r_g=\lambda^2/m+\lambda_0^2/m_0+\lambda\lambda_0/(mm_0)=15.1238$. Summing $\zeta t_i(\cdot)$ with Lemma 2 gives $\sum g_i=-\zeta\tau-6\tau^2-2\zeta\bar c\tau+O(\tau^3)$, and $\zeta\bar c=\zeta\bar\gamma\bar S$ with Lemma 3, plus $|\Sigma-\sum g_i|\le3G^3|\tau|^3/(1-G^2q^2)$:

$$\Sigma=-\zeta\tau-(6+4\zeta\bar\gamma)\tau^2+P,\qquad|P|\le K_P|\tau|^3,\quad K_P=2s_1+3(e_2+e_{20}+r_g)+\frac{3G^3}{1-G^2q^2}=71.8187.$$

**Lemma 5 ($Q$).** $|g_i|^2=\tau^2\varphi_i$ with $\varphi_i=|1-\overline{\varepsilon_i}-\overline{\varepsilon_i^0}+r_i|^2$. Expanding the square and using $\sum u_i\,\mathrm{Re}(c\overline{u_i})=3c/2$,

$$\sum_iu_i\varphi_i=-8\,\mathrm{Re}\,\zeta\;\tau-3c+R_\varphi,\qquad|R_\varphi|\le k_\varphi\tau^2,\quad k_\varphi=6(e_2+e_{20}+r_g)+3(\lambda+\lambda_0+r_gq)^2=175.453.$$

Hence $|Q|\le\tau^2|\sum u_i\varphi_i|+3G^4\tau^4/(1-G^2q^2)\le K_q|\tau|^3$ with $K_q=8+3\sigma_1+(k_\varphi+3G^4/(1-G^2q^2))q=16.9514$.

**Lemma 6 (parts of $\delta$).** Write $S=2\tau+S_2$, $\Sigma=-\zeta\tau+\Sigma_2$ with $|S_2|\le K_5\tau^2$, $K_5=4+K_Sq=4.72888$, and $|\Sigma_2|\le K_6\tau^2$, $K_6=10+K_Pq=11.0126$. Then $\delta=\gamma SQ-\bar\gamma\bar S\Sigma$ expands as

$$\delta=2\zeta\bar\gamma\tau^2+\bar\gamma(12+8\zeta\bar\gamma-4\zeta\gamma)\tau^3-4|\gamma|^2(6+4\zeta\bar\gamma)\tau^4+\mathrm{Rem},$$
$$\mathrm{Rem}=-\bar\gamma\bigl[2\tau P-\zeta\tau\overline{R_S}+R_{44}\bigr]+\gamma SQ,\qquad R_{44}=-4\gamma\tau^2P-(6+4\zeta\bar\gamma)\tau^2\overline{R_S}+\overline{R_S}P.$$

The $\tau^3$ term is odd and the $\tau^4$ term even, so the even part loses the $\tau^3$ term exactly and the odd part loses the $\tau^4$ term:

$$|\delta_e-2\zeta\bar\gamma\tau^2|\le K_4|\beta|\tau^4,\quad K_4=\sigma_1K_q+2K_P+K_S+K_5K_6=283.705,$$
$$|\delta_o|\le K_3|\beta||\tau|^3,\quad K_3=2K_6+K_5+(4K_P+10K_S+K_SK_Pq)q^2+\sigma_1K_qq=27.4362.$$

(Here $K_5K_6$ bounds the whole product $\overline{S_2}\Sigma_2$; $2K_6+K_5$ bounds $|2\tau\Sigma_2|+|\zeta\tau\overline{S_2}|$ divided by $|\tau|^3$.)

## 6. Theorem and proof

**Theorem.** For $|\zeta|=1$, $0<|\beta|\le1$ and $0<\tau\le q$,

$$G(\tau)^2-G(-\tau)^2=16|\beta|\tau^3(\cos\varphi_b+\Delta),\qquad|\Delta|\le\Delta^*\tau^2/q^2,$$
$$\Delta^*=q^2\Bigl[e_{30}+\tfrac12K_4(1+e_{30}q^2)+\tfrac14K_3(2+K_4q^2)\Bigr]=0.031430.$$

*Proof.* By §4, $G(\tau)^2-G(-\tau)^2=4\,\mathrm{Re}\bigl(\overline{(W_0+\delta_o)}\,\delta_e\bigr)$. Insert $W_0=2\zeta\tau(1+\varepsilon_W)$ and $\delta_e=2\zeta\bar\gamma\tau^2+R_4$:

$$\overline{(W_0+\delta_o)}\,\delta_e=4\bar\gamma\tau^3+4\bar\gamma\tau^3\overline{\varepsilon_W}+2\bar\zeta\tau(1+\overline{\varepsilon_W})R_4+\overline{\delta_o}\,\delta_e.$$

The first term has real part $4|\beta|\tau^3\cos\varphi_b$. The others are at most $4|\beta|\tau^3e_{30}\tau^2$, $2\tau(1+e_{30}\tau^2)K_4|\beta|\tau^4$ and $K_3|\beta|\tau^3\cdot|\beta|\tau^2(2+K_4\tau^2)$, using $|\beta|\le1$ in the last. Multiply by 4, divide by $16|\beta|\tau^3$ and use $\tau\le q$. $\square$

Since $G(\tau)+G(-\tau)>0$, the sign of $D=G(\tau)-G(-\tau)$ is the sign of $\cos\varphi_b+\Delta$. Dividing by $G(\tau)+G(-\tau)\approx4\tau$ recovers RETURN_PATH's asymptotic $D=4\,\mathrm{Re}\,\gamma\,\tau^2+O(\tau^4)$, now with the remainder controlled. Only even powers of $\tau$ appear in $D$ to this order, which is why a $\tau^3$-level bound (true constant about 24, crude bound about 78) is too weak and the parity split is needed.

## 7. At the cap

From $\delta=cQ-\bar c\Sigma$ and Lemmas 1, 4, 5: $|\delta|\le\sigma_1\tau^2(1+K_6|\tau|+K_q\tau^2)$, while $|W_0|\ge2|\tau|(1-e_{30}\tau^2)$. So both classes satisfy $G(\pm\tau)\ge2g|\tau|$ with

$$g=1-e_{30}q^2-\tfrac12\sigma_1q(1+K_6q+K_qq^2)=0.98209.$$

Hence $M(L)>k$ for $\tau>k/(2g)$, so the cap has $\tau^*\le k/(2g)$ whenever $k/(2g)\le q$, and the theorem applies at $\tau^*$ with threshold $\Delta^*(k/(2gq))^2$:

| $s$ ($B=1$ V) | $\tau^*\le$ | threshold on $\lvert\cos\varphi_b\rvert$ | return $X/R$ decided below |
|---|---|---|---|
| 220 V | 0.006942 | 0.00762 | 131.2 |
| 230 V | 0.006641 | 0.00697 | 143.4 |

The threshold scales as $k^2=(3B/s)^2$. Floating-point sweeps put the true sign change of $D$ at $|\cos\varphi_b|\le0.00142$ at $\tau=q$ and $\le0.00030$ at $\tau=k/2$ (230 V), over 144 combinations of phase angle, $|\beta|\in\{0.1,0.5,1\}$ and sign of $\mathrm{Im}\,b$; the band left open by the proof is about 20 times wider than the true one.

## 8. Consequences and reference values

**R1 and SIGNED.md.** R1 is $\zeta=1$, $\beta=\rho$, so $\cos\varphi_b=1$ for $\rho>0$: EII strictly worst and a tie at $\rho=0$, as SIGNED.md proved with real arithmetic. The theorem gives the same corner for every complex line with a resistive enough return.

**Reference caps** ($s=230$ V, $B=1$ V, W per phase, floating point). "EII alone" and "EEI alone" are the limits each class would allow by itself; the cap is the smaller.

| line | $\cos\varphi_b$ | cap | binds | EII alone / EEI alone |
|---|---|---|---|---|
| R1, $r=0.4$ Ω, $\rho=1$ (SIGNED.md) | 1 | 856.60045 | EII | 856.60045 / 867.81120 |
| R1, $\rho=0$ (decoupled) | – | 862.42663 | tie | 862.42663 / 862.42663 |
| REACTANCE, $r=0.4$ Ω, $X/R=0.25$, $\rho=1$ | 0.9701 | 831.22582 | EII | 831.22582 / 841.78092 |
| REACTANCE, $X/R=0.5$ | 0.8944 | 766.81864 | EII | 766.81864 / 775.79824 |
| REACTANCE, $X/R=1$ | 0.7071 | 607.11359 | EII | 607.11359 / 612.73618 |
| $\lvert a\rvert=\lvert b\rvert=0.4$ Ω, phase $X/R=3$, return 3 | 0.3162 | 861.06860 | EII | 861.06860 / 864.63338 |
| phase 3, return 0 | 1 | 856.80767 | EII | 856.80767 / 868.03743 |
| phase 30, return 30 | 0.0333 | 862.73409 | EII | 862.73409 / 863.10987 |
| phase 0, return 100 (cap-level proof only) | 0.0100 | 862.57073 | EII | 862.57073 / 862.68196 |
| phase 0, return purely reactive | 0 | 862.62785 | EEI (not proved) | 862.62929 / 862.62785 |
| lossless | 0 | 862.92278 | tie | 862.92278 / 862.92278 |
| phase 0, return $b=-0.4(1+i)/\sqrt2$ | −0.7071 | 858.70031 | EEI | 866.66642 / 858.70031 |

The first two rows reproduce SIGNED.md's certified values (856.600450240132 W and 862.426627313883 W). The two classes differ by at most about 1.3% here, so the theorem's value is in knowing which single vertex certifies the cap, not in a large change of watts. The purely reactive return with a resistive phase loop (row 10) is inside the open band: there EEI is worse by $D\approx-12\tau^4$, a $0.0014$ W effect.

**IEEE European LV Test Feeder** (Part C of the checker, same data and modelling as [EU_RETURN.md](EU_RETURN.md), one three-phase prosumer at a time, $s=230$ V, $B=1$ V):

* *Lines only:* exact rationals show $0<|b|\le|a|$ and $\cos\varphi_b>\Delta^*$ at all 905 buses, so EII sets the signed cap everywhere.
* *With the 800 kVA Dyn transformer and 11 kV source:* EII at 905 buses, including buses 2–6 within 1.6 m of cable ($\cos\varphi_b$ from 0.145 to 0.301), which EU_RETURN's same-sign theorem could not cover; EEI at bus 1, the transformer terminals ($b\approx-Z_{\rm src}/3$, $\cos\varphi_b=-0.243$).
* Floating-point $D$ at $\tau=k/2$ agrees with this classification at every bus. Signed caps: bus 34 (nearest load) 15069.95 W lines only and 12251.18 W with the transformer; bus 406 (median) 4523.81 W; bus 899 (farthest) 2656.14 W and 2577.08 W; bus 1 with the transformer 29482.66 W set by EEI (EII alone would allow 29490.70 W).

## 9. How this was checked

`python3 -I signed_return.py [European_LV_Test_Feeder_v2.zip]` (standard library only; 22/22 checks with the archive, 17/17 without; about one second).

* **Part A, exact rationals:** the a priori chain, every constant of §§5–7, $\Delta^*<0.0315$, $g>0.98$, the cap-level thresholds, and the identities over $\mathbb Z[\omega]$ (sums of $u$, $u^2$, $vu$, $vu^2$, $u^3=1$, the rotation and reversal permutations).
* **Part B, floating point:** each lemma bound on 2,500 random lines with every angle of $a$ and $b$ and $\tau=\pm T$; all ratios actual/bound are at most 1 (largest: $\lambda_0$, $e_{20}$, $e_{30}$ are nearly attained; $\lambda$ 0.974; $K_3$ 0.876; $\Delta$ 0.173). The identities $\delta=cQ-\bar c\Sigma$ and $G^2-G^2=4\mathrm{Re}(\overline{w_o}w_e)$ hold to rounding. The sign rule holds on 1,500 random lines with $|\cos\varphi_b|>\Delta^*$ and 1,500 more inside the cap-level band; the ties and the antisymmetry hold to $2.3\cdot10^{-15}$; a Richardson fit confirms $D=4\,\mathrm{Re}\,\gamma\,\tau^2+O(\tau^4)$; the band sweeps of §7; the reference caps.
* **Part C:** the feeder classification above (exact for the lines-only hypotheses, floating point with the transformer).

The proof was written by hand and each step was re-derived while writing this note; the constant chain was recomputed exactly, and every inequality was tested numerically at its own level. No proof assistant was used (installing Lean here needs the owner's approval), and the same AI wrote the proof and the checks, so this is not independent review.

## 10. Limitations

* ([SIGNED_NEUTRAL.md](SIGNED_NEUTRAL.md) has since closed most of this band and extended the result to $|b|\le2|a|$.) The band $|\cos\varphi_b|\le0.0315$ (0.0077 at the cap for $s\ge220$ V, $B=1$ V) is not proved; there the sign depends on fourth-order terms, and for a purely reactive return with a resistive phase loop EEI is worse by a tiny margin.
* $|b|\le|a|$ is needed for RETURN_PATH §2. Lines with a weak return ($|b|>|a|$) are not covered.
* Symmetric (transposed) lines, balanced source, one three-phase prosumer at constant power, equal ranges on the three phases. Unequal ranges need all six mixed corners (R1 §3).
* Caps other than the R1 rows are floating point; certifying them needs the interval enclosure of R1 §5 at the EII vertex only.

## Handoff

* **What changed:** new files `SIGNED_RETURN.md` and `signed_return.py` in grid-envelopes. No existing file was edited.
* **GLOBAL.md (done 16 December 2026: recorded as R16; the suggestion below is kept for reference):** "SIGNED_RETURN.md (16 Dec 2026, AI proof with exact-constant checker, not independently reviewed): on any symmetric line $V=su+aI+b\sum I$ with $0<|b|\le|a|$, the symmetric signed box is set by one export and two imports when $\cos\arg b>0.0315$ (return X/R < 31.7) and by two exports and one import when $\cos\arg b<-0.0315$; at the cap ($s\ge220$ V, $B=1$ V) the threshold is 0.0077 (return X/R < 131); exact ties for $b=0$ and lossless lines. Answers RETURN_PATH next question (1) and REACTANCE's signed-cap question; IEEE European feeder: EII at all load-side buses, EEI at the transformer terminals."
* **Uncertain:** the open band above; all caps except the R1 rows (floating point). [SIGNED_NEUTRAL.md](SIGNED_NEUTRAL.md) has since narrowed the band to $0.00154$ ($0.000354$ at the cap), decided the sign inside it by an explicit fourth-order rule, and extended the theorem to $|b|\le2|a|$.
* **Next questions:** (1) the sign inside the band from the exact $\tau^4$ coefficient of $D$ (it must vanish for lossless lines and is negative for a reactive return with a resistive phase); (2) certified enclosures of the EII-vertex caps for the REACTANCE and European-feeder rows; (3) $|b|\le2|a|$ (needs a new location radius); (4) an independent check of §5 (another agent or a proof assistant).
