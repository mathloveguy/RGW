# HEAVY_RETURN: corners and voltages when the return coupling is up to four times the phase impedance

[Reduced neutrals](REDUCED_NEUTRAL.md) · [Return path](RETURN_PATH.md) · [Checker](heavy_return.py)

16 December 2026 · AI-authored proof (Claude, Anthropic) with an exact-arithmetic checker for every constant, floating-point checks of each bound, and a rational interval certificate for the counterexample. A [separate AI check](SCHWARZ_CAUCHY.md#heavy_return-propositions-2-and-3) on 21 December 2026 reproduced Propositions 2–3 from the formulas and sampled the derivative bounds; no expert review.

Status: **proved** (Lemma 1, Propositions 1–3, Theorem) for the symmetric line model of [RETURN_PATH.md](RETURN_PATH.md) with $|b|\le4|a|$, on the hat-unit domain $|t_i|\le q=0.0146$. Every constant is an exact rational inequality, rounded outward. Checker: [heavy_return.py](heavy_return.py) (standard library only, about 1 s, 12/12 checks).

This is a model result about one source, one transposed line segment and three single-phase prosumers. It says nothing about deployed feeders, adoption or emissions.

## Claim

[REDUCED_NEUTRAL.md](REDUCED_NEUTRAL.md) proved R16's corner reduction for return couplings $|b|\le2|a|$ and noted that its convexity chain fails at $2.5|a|$, so "$|b|>2|a|$ needs a new idea". The new idea is to use the hypothesis that matters in practice: that the vertices of the box already satisfy the neutral bound. That bounds the operating point at every point of the box, and the bounds are strong enough to restore convexity.

For every complex $a\ne0$ and $b$ with $|b|\le4|a|$, every source voltage $220\le s\le240$ V and every $0<B\le1$ V:

1. **Vertex test.** A box of per-phase powers inside the domain (different intervals per phase allowed) satisfies $N\le B$ and the voltage band $200\le|V_i|\le260$ V at every point if and only if its eight vertices satisfy $N\le B$. On such a box $|w|^2$ is strictly convex in each power separately, with second derivative at least $0.265$, and the phase voltages stay in $[201.41,258.86]$ V. So the voltage band never binds, and R16's corner reduction holds for return couplings up to four times the phase impedance.
2. **The voltage part fails at five times.** With resistive phases, $b=(3+4i)|a|$ (so $|b|=5|a|$, return $X/R=4/3$), $s=240$ V, $B=1$ V and $t=(0.0148,0.0009,0.0148)$, the operating point has $N\le0.99309$ V but $|V_3|\ge260.293$ V, and no other root is voltage-acceptable (rational interval arithmetic). So at $|b|=5|a|$ a box whose vertices pass the neutral test can still violate the voltage band, and the theorem cannot be extended to $5|a|$ unchanged.

Exploratory floating-point searches (not part of the checker) put the first binding of the voltage band between $4|a|$ and $5|a|$: the highest phase voltage found among operating points with $N\le B$ at $s=240$ V is 256.50 V at $|b|=4|a|$ (proved bound 258.67 V) and 260.38 V at $|b|=5|a|$.

As a rough guide only: REDUCED_NEUTRAL's unchecked rule of thumb, that $|b|/|a|$ is about the ratio of neutral to phase resistance in a resistance-dominated cable, would put $|b|=4|a|$ at a neutral with a quarter of the phase cross-section. No cable data were used.

## 1. Model

As in [RETURN_PATH.md §1](RETURN_PATH.md) and [REDUCED_NEUTRAL.md §1](REDUCED_NEUTRAL.md): $V=su+aI+b\,\mathbf 1\mathbf 1^TI$, requirements $200\le|V_i|\le260$ V and $N=|u^TV|/3\le B$. Hat units: $z=V/s$, $\hat h_i=t_i/\overline{z_i}$ with $t_i=|a|P_i/s^2$ (export positive), $\zeta=a/|a|$, $\beta=b/a$, $\rho=4\ge|\beta|$, $k=3B/s\le3/220$. Write
$$p_i=1/\overline{z_i},\quad S_h=\sum_it_ip_i,\quad c=\zeta\beta S_h,\quad e_i=z_i-u_i=\zeta t_ip_i+c,$$
$$w=u^Tz=\zeta\sum_iu_it_ip_i,\quad \ell=\sum_iu_i^2t_i,\quad s_t=\sum_it_i,\quad Q=\sum_iu_i^2t_ip_i .$$
$N\le B$ is $|w|\le k$. The domain is $q=0.0146$ instead of REDUCED_NEUTRAL's $0.0145$: the one-phase export limit is at most $k+|1+\beta|k^2\le0.014566$, and $|1+\beta|$ can now reach 5.

## 2. Two lemmas and three identities

**Lemma 1.** For real $t\in[-q,q]^3$, $|s_t|+|\ell|\le3q$.

*Proof.* $\overline{u_i}^2u_l^2$ is 1 for $l=i$ and has real part $-\frac12$ otherwise, so $\mathrm{Re}(\overline{u_i}^2\ell)=t_i-\frac12(s_t-t_i)$, that is $3t_i=s_t+2\mathrm{Re}(\overline{u_i}^2\ell)$. The three numbers $\overline{u_i}^2$ are the cube roots of unity, so some $i$ has $\mathrm{Re}(\overline{u_i}^2\ell)\ge|\ell|/2$ and some has $\le-|\ell|/2$. If $s_t\ge0$ the first gives $3q\ge3t_i\ge s_t+|\ell|$; if $s_t<0$ the second gives $-3q\le3t_i\le s_t-|\ell|$. $\square$ Equality holds at $(q,q,q-x)$.

**Lemma 2.** For weights $0\le x_i\le M$, $|\sum_ix_iu_i|\le M$ and $|\sum_ix_iu_i^2|\le M$. (The square is the convex form $\sum x_i^2-\sum_{i<l}x_ix_l$, whose vertex values are $0$ and $M^2$.)

**Identities.** Since $1/\overline{u_i}=u_i$, $p_i=u_i(1-\overline{e_i}p_i)$. For real $t$, $\sum_it_iu_i=\overline\ell$, and $\overline{e_i}=\bar\zeta t_i\overline{p_i}+\bar c$. Substituting:
$$\text{(I1)}\quad S_h=\overline\ell-\bar\zeta\sum_it_i^2u_i|p_i|^2-\bar c\,w/\zeta,$$
$$\text{(I2)}\quad w/\zeta=\ell-\bar\zeta\sum_it_i^2u_i^2|p_i|^2-\bar c\,Q,$$
$$\text{(I3)}\quad Q=s_t-\bar\zeta\sum_it_i^2|p_i|^2-\bar c\,S_h .$$
Let $r$ bound $|e_i|$, $d=1/(1-r)$ (so $|p_i|\le d$) and $\alpha=q^2d^2$. By Lemma 2 the weighted sums in (I1) and (I2) are at most $\alpha$, the one in (I3) at most $3\alpha$, and $|c|\le\rho H$ whenever $|S_h|\le H$. Also $\ell=w/\zeta+\sum_iu_i^2t_i\overline{e_i}p_i$, so $|\ell|\le|w|+3qrd$, and $|S_h|\le|\ell|+3qrd$.

## 3. The operating point

**Proposition 1 (a-priori ball).** For $|\beta|\le4$ and $t\in[-q,q]^3$, REDUCED_NEUTRAL's map $\Phi$ sends the ball $\|z-u\|_\infty\le R_0=1.2q(1+3\rho)=0.22776$ into the ball of radius $\phi(R_0)=q/(1-R_0)+\rho(2q+3qR_0/(1-R_0))=0.18738$ with Lipschitz constant $(1+3\rho)q/(1-R_0)^2=0.3183$. So it has exactly one root there, which depends smoothly on the real powers. Every voltage-acceptable root has $|z_i|\ge200/240$, hence $|p_i|\le1.2$ and $|e_i|\le1.2q+\rho\cdot3q\cdot1.2=R_0$, so it is that root. Below, "the operating point" is this root; $N\le B$ at a vertex refers to it.

*Proof.* As REDUCED_NEUTRAL Proposition 1, with $|\beta|\le4$. $\square$

**Proposition 2 (location on a box with good vertices).** Let a box $\mathcal B\subset[-q,q]^3$ have $|w|\le k\le3/220$ at its eight vertices. Then at every point of $\mathcal B$: $|\ell|\le\lambda=0.015933$, $|S_h|\le0.017464$, $|w|\le0.018273$ and $|z_i-u_i|\le r=0.085828$.

*Proof.* Start from $r=R_0$ and repeat three steps, each of which turns valid bounds into valid bounds.

* *Vertices.* At a vertex, (I1) with $|w|\le k$ gives $|S_h|\le h(L):=(L+\alpha)/(1-\rho k)$ where $L=|\ell|$. Then (I2), (I3) and Lemma 1 give $P(L)\ge0$ for
$$P(L)=k+\alpha+\rho h(L)\bigl(3q-L+3\alpha+\rho h(L)^2\bigr)-L .$$
On $[0,L_{\max}]$, $L_{\max}=k+3qrd$, $P'(L)\le\frac{\rho}{1-\rho k}(3q+3\alpha+\rho h_{\max}^2)+\frac{2\rho^2h_{\max}^2}{1-\rho k}-1<0$, so $L\le\lambda$ for any rational $\lambda$ with $P(\lambda)\le0$.
* *The box.* $|\ell|$ is convex in $t$, so $|\ell|\le\lambda$ on $\mathcal B$. At a box point with $|\ell|=L'\le\lambda$, (I2), (I3) and Lemma 1 give $|w|\le L'+\alpha+\rho H(3q-L'+3\alpha+\rho H^2)$, which increases in $L'$ while $\rho H<1$; so $|w|\le W:=$ its value at $\lambda$. Then (I1) gives $|S_h|\le(\lambda+\alpha)/(1-\rho W)$. Alternate the two, starting from $H=\lambda+3qrd$.
* *Location.* $|e_i|\le q|p_i|+|c|\le qd+\rho H$ gives the next $r$.

The iteration settles at the stated values (checked exactly with outward rounding). $\square$

The same three steps restricted to the box points with $|\ell|\le L_b$ give the sharper bounds used in Proposition 3.

## 4. Convexity, the corner reduction and the voltage band

**Proposition 3.** Under the hypothesis of Proposition 2, for each $j$, at every point of $\mathcal B$,
$$\tfrac12\tfrac{d^2}{dt_j^2}|w|^2\ \ge\ |w'|^2-|w|\,|w''|\ \ge\ 0.1325 .$$

*Proof.* Let $g_i=\partial\hat h_i/\partial t_j$ and $S=\sum_ig_i=\partial S_h/\partial t_j$. Since $\partial z_i=\zeta(g_i+\beta S)$ and $\partial p_i=-p_i^2\,\overline{\partial z_i}$,
$$g_i=\delta_{ij}p_i-\kappa_i(\overline{g_i}+\bar\beta\bar S),\qquad\kappa_i=\bar\zeta t_ip_i^2,\qquad w'=\zeta\sum_iu_ig_i .$$
With $\sigma=\sum_i\kappa_i$, $\sigma_u=\sum_iu_i\kappa_i$ and $\epsilon=qd^2\ge|\kappa_i|$:

* $p_i^2=u_i^2(1-\overline{e_i}p_i)^2$ gives $|\sigma|\le|\ell|+2(\alpha+\rho H|Q|)+3qr^2d^2$ and $|\sigma_u|\le\min\bigl(3\epsilon,\ |s_t|+6\alpha+2\rho H^2+3qr^2d^2\bigr)$, with $|Q|\le3q-|\ell|+3\alpha+\rho H^2$ and $|s_t|\le3q-|\ell|$ (Lemma 1). These two sums carry the cancellation: they are small when $|\ell|$ is small, while $\sum|\kappa_i|$ is not.
* Solving $g_i+\kappa_i\overline{g_i}=\delta_{ij}p_i-\kappa_i\bar\beta\bar S$ gives $|g_j|\le(d+\epsilon\rho|S|)/(1-\epsilon)$ and $|g_l|\le\epsilon\rho|S|/(1-\epsilon)$ for $l\ne j$. Summing the equation, $S=p_j-\sum_i\kappa_i\overline{g_i}-\sigma\bar\beta\bar S$, so
$$|S|\le\frac{d}{(1-\epsilon)\,D},\qquad D=1-\rho|\sigma|-\frac{3\rho\epsilon^2}{1-\epsilon}>0 .$$
* $w'=\zeta\bigl(u_jp_j-\sum_iu_i\kappa_i\overline{g_i}-\sigma_u\bar\beta\bar S\bigr)$ and $|z_j|\le1+q+\rho H$ give $|w'|\ge\frac1{1+q+\rho H}-\epsilon(|g_j|+2|g_l|)-\rho|S||\sigma_u|$.
* With $m_i=|g_i|+\rho|S|\ge|g_i+\beta S|$, differentiating again gives $g_i'=F_i-\kappa_i(\overline{g_i'}+\bar\beta\bar S')$ with $|F_j|\le2d^2m_j+2qd^3m_j^2$ and $|F_l|\le2qd^3m_l^2$. Write $\Sigma_F=2d^2m_j+2qd^3(m_j^2+2m_l^2)$. The same two steps give $|S'|\le\Sigma_F/((1-\epsilon)D)$ and
$$|w''|\le\Sigma_F+\frac{\epsilon(\Sigma_F+3\epsilon\rho|S'|)}{1-\epsilon}+\rho|S'||\sigma_u| .$$

Split $[0,\lambda]$ into four equal pieces of $|\ell|$ and use, on each piece, the upper end $L_b$ for $|\ell|$, $|w|$, $H$ and $r$, and the lower end $L_a$ in $3q-|\ell|$:

| piece of $\lvert\ell\rvert$ | $r$ | $\lvert w\rvert\le$ | $\lvert w'\rvert\ge$ | $\lvert w''\rvert\le$ | margin |
|---|---|---|---|---|---|
| [0, 0.003983] | 0.032267 | 0.004908 | 0.7539 | 16.668 | 0.4865 |
| [0.003983, 0.007966] | 0.049459 | 0.009458 | 0.7442 | 17.964 | 0.3839 |
| [0.007966, 0.011950] | 0.067306 | 0.013912 | 0.7333 | 19.456 | 0.2671 |
| [0.011950, 0.015933] | 0.085828 | 0.018273 | 0.7209 | 21.191 | 0.1325 |

Every point of $\mathcal B$ lies in one piece. $\square$

**Theorem.** Let $|b|\le4|a|$, $220\le s\le240$ V, $0<B\le1$ V and let $\mathcal B\subset[-q,q]^3$ be a box whose vertices satisfy $N\le B$. Then every point of $\mathcal B$ satisfies $N\le B$, and its phase voltages lie in $[201.41,258.86]$ V.

*Proof.* Fix the second and third powers; by Proposition 3, $|w|^2$ is convex along the first coordinate, so its maximum on the segment is at an end, which lies on a face of $\mathcal B$. Repeating on the face and then on an edge, $|w|$ at any point is at most its largest vertex value, which is at most $k$. For the voltages, $|w|\le k$ now holds on all of $\mathcal B$, so (I1) gives $|S_h|\le H_V=(\lambda+\alpha)/(1-\rho k)$ there. Then $|z_i|\le1+|t_i||p_i|+|c|\le1+q+\rho H_V$ (if $|z_i|\ge1$ then $|p_i|\le1$; otherwise the bound is trivial) and $|z_i|\ge1-qd-\rho H_V$. Running Proposition 2 with $k=3/220$ for $s\in[220,239]$ and with $k=3/239$ for $s\in[239,240]$ gives $239(1+q+\rho H_V)\le258.858$ V, $240(1+q+\rho H_V)\le258.668$ V and $220(1-qd-\rho H_V)\ge201.419$ V. $\square$

The converse is trivial, so a box is feasible exactly when its vertices pass the neutral test. The domain is large enough for the one-phase limits: a point with one power equal to $\pm q$ and the others zero has $|z_1|^2\le|z_1|+|1+\beta|q$, so $|w|=q/|z_1|\ge2q/(1+\sqrt{1+20q})=0.013666>3/220$, and it violates $N\le B$.

**Why REDUCED_NEUTRAL's chain stopped at $2|a|$.** It bounded $|w|$ by $2q+3qrd$ on the whole cube and $|\sigma|$ by $\sum|\kappa_i|$. Here the vertex hypothesis caps $|\ell|$ at $\lambda\approx1.17k$, and Lemma 1 turns a large $|\ell|$ into a small $|s_t|$, so $|w|$, $|S_h|$, $\sigma$ and $\sigma_u$ all stay small together. At $|b|=2|a|$ the same chain closes in one piece with margin 0.554.

## 5. The counterexample at five times

Take $\zeta=1$ (resistive phases), $\gamma=b/|a|=3+4i$, $s=240$ V, $B=1$ V ($k=1/80$) and $t=(0.0148,\,0.0009,\,0.0148)$. Rational complex interval arithmetic ($\sqrt3$ enclosed to $10^{-30}$, every operation rounded outward) shows that $\Phi$ maps a box of radius $10^{-11}$ around the floating-point root into itself, so a root lies in it. That box lies inside the ball of radius $1.2\cdot0.0148\cdot16=0.28416$ on which $\Phi$ is a contraction for $|\beta|\le5$, $q=0.0148$ (image radius and Lipschitz constant checked exactly), so it is the only root that could be voltage-acceptable. On the enclosure $N\le0.99309$ V and $|V_3|\ge260.293$ V. So this operating point passes the neutral test and fails the voltage band. The other two phases are at about 238.0 and 229.7 V.

## 6. What changes in R16's conclusions

* R16's corner reduction now holds for return couplings up to $4|a|$, in the form that the hosting-capacity use needs: a box of per-phase powers is feasible exactly when its eight vertices satisfy the neutral bound, and the voltage band never binds there.
* Up to $2|a|$ REDUCED_NEUTRAL's stronger statement (convexity on the whole cube) still stands. Between $2|a|$ and $4|a|$ convexity is proved only on boxes whose vertices pass the neutral test; floating-point checks find it on the whole cube too (smallest second difference 1.30 at $4|a|$), but this is not proved.
* At $5|a|$ the voltage band can bind before the neutral bound, so a vertex test there has to check voltages as well.
* Which vertex binds (one export, two imports) is not proved beyond $2|a|$.

## 7. How this was checked

`python3 heavy_return.py` (12/12, about 1 s):

* **Part A, exact (7 checks):** Lemma 1 on 4,000 rational points and its equality case; Proposition 1; the one-phase domain bound; Proposition 2 by the iteration above with every bound rounded up; the four convexity margins; the voltage bounds on $[220,239]$ and $[239,240]$ V; and, for comparison, the same chain at $|b|\le2|a|$.
* **Part B, floating point (4 checks):** (I1)–(I3) and $e_i=\zeta t_ip_i+c$ at 300 random roots (residual $10^{-15}$); 400 random boxes with feasible vertices and $2|a|\le|b|\le4|a|$, where no interior point exceeds the vertices, the smallest second difference of $|w|^2$ is 1.346 against the proved 0.265, phase voltages stay in $[209.45,252.89]$ V and the largest vertex $|\ell|$ is 0.01498 against the proved 0.015933; measured $|w'|\ge0.821$ and $|w''|\le13.98$ against the proved 0.7209 and 21.191; and positive second differences on the whole cube at $|b|=4|a|$ (observation only).
* **Part C, rational interval arithmetic (1 check):** the counterexample of §5.

## 8. Limitations

* Same model limits as R16: a fully transposed symmetric line, one segment, no shunt elements, no reactive power, no other loads, one customer per phase. No cable or field data on return paths were used.
* The derivative bounds of Proposition 3 extend REDUCED_NEUTRAL Proposition 2 and have not been reviewed independently. The floating-point check confirms them with room, but that is not a proof.
* The exact threshold between $4|a|$ and $5|a|$ where the voltage band first binds is not determined. (On the boxes R16's limits are taken over, [BAND_THRESHOLD](BAND_THRESHOLD.md) has since shown that it never binds up to $5.294|a|$ and binds at $5.295|a|$; this note's point at $5|a|$ lies outside those boxes. For single operating points of this domain the threshold is still open.)
* Convexity on the whole cube for $2|a|<|b|\le4|a|$ is observed, not proved.

## Handoff

* **What changed:** new files HEAVY_RETURN.md (this note) and heavy_return.py in projects/grid-envelopes/; R16's row and evidence entry in GLOBAL.md, the R16 paragraph of README.md, the R16 question in NEXT.md and REDUCED_NEUTRAL's limitations now point here (16 December 2026).
* **How it was checked:** §7. Nothing in the proofs depends on floating point.
* **What remains uncertain:** an independent review of Proposition 3's derivative bounds.
* **Next questions:** (1) the export and import orderings for $2|a|<|b|\le4|a|$ (since proved up to $4.57|a|$ in [HEAVY_PHASE_ORDER](HEAVY_PHASE_ORDER.md), together with the corner reduction on same-sign boxes without the vertex hypothesis); (2) the threshold between $4|a|$ and $5|a|$ (on R16's boxes, since located between $5.294|a|$ and $5.295|a|$ by [BAND_THRESHOLD](BAND_THRESHOLD.md); for single points of the domain still open); (3) a cited typical $X/R$ and $|b|/|a|$ for low-voltage return paths (since answered in model form by [RETURN_XR](RETURN_XR.md): standard source-earthed cables with quarter-section neutrals reach $|b|=4.57|a|$ at return angles of 3.7° to 13.5°, where floating point finds the voltage band does not bind first).
