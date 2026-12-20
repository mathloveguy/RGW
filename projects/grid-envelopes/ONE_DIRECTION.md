# ONE_DIRECTION: why the first-order rule stays right in at least one direction at a fixed bound, and why each grid line switches at most once

[First-order window](FIRST_ORDER_WINDOW.md) · [First-order both](FIRST_ORDER_BOTH.md) · [Binding sets](BINDING_SETS.md) · [Return split](RETURN_SPLIT.md) · [Holomorphic ray helper](HOLO_RAY.md) · [Checker](one_direction.py)

20 December 2026 · AI-authored proofs and exact-integer-interval certificates (Antigravity swarm, standard library only). Not human-reviewed. No field measurements were used.

Status: Lemma 1 (holomorphic vertex-ray extension and Cauchy tail for any untransposed matrix), Theorem 1 (pure closed-form second-order fixed-bound condition guaranteeing $S^*$ binds alone in at least one direction, no bisection), and Theorem 2 (uniform-in-$k$ one-direction dominance and at-most-one crossing) are proved in §1–§2. Using `holo_ray.py` (exact 96-bit scaled-integer complex discs, `SCALE = 2**96`, zero floating-point rounding in any certificate) and `return_split.py`'s exact-rational Theorem A′, `one_direction.py --grid` (after fixing the $2A \to 2A^{3/2}$ denominator in `rem_C_for_N`, caught during Phase 1 audit) certifies **all 28,320 lines** of UNTRANSPOSED's grid (uniformly for every $B \le 1$ V and every $s \in [220, 240]$ V) in **324.4 s on 4 cores** (§3; ~116 s on 8 cores prior to the denominator fix).

This answers `FIRST_ORDER_WINDOW`'s handoff items (1) (in its original fixed-bound form from `FIRST_ORDER_BOTH`) and (2) (at-most-one crossing as $B$ grows on the grid). It is a model result about one segment with one single-phase prosumer per phase; it says nothing about deployed feeders, adoption or emissions.

## Claim

Model and notation as in [UNTRANSPOSED_CORNERS §1](UNTRANSPOSED_CORNERS.md#1-model) and [FIRST_ORDER_WINDOW §1](FIRST_ORDER_WINDOW.md#1-what-the-source-voltage-and-the-neutral-bound-change): $z = u + \hat Z\hat h$, $\hat h_i = t_i/\overline{z_i}$, $w = v^T\hat h$, $v = \hat Z^Tu$, $c_j = u_jv_j$, $c_S = \sum_{j\in S}c_j$, $k = 3B/s$, $x_S = k/|c_S|$, $\rho_S = \operatorname{Re}(\overline{c_S} w_{2,S})/(2|c_S|^4)$, and $e_\sigma(S)$ the first-root vertex-ray limit along $\sigma\lambda\mathbf 1_S$ ($\sigma = +1$ exports, $-1$ imports). Let $S^*$ be the unique maximizer of $|c_S|$.

1. **Holomorphic vertex-ray extension (Lemma 1, proved).** On every vertex ray $S$ of any matrix $\hat Z$, complexifying $\lambda \mapsto \tau \in \mathbb C$ and $\bar z \mapsto \tilde z$ gives a unique holomorphic extension $\omega_S(\tau) = \sum_{n\ge1} a_{S,n}\tau^n$ ($a_{S,1}=c_S$, $a_{S,2}=w_{2,S}/2$) on $|\tau| \le T_S$, with an explicit Cauchy bound $|\omega_S(\tau)/\tau| \le B_{w,S}$ and tail bound. Unlike `FIRST_ORDER_WINDOW`'s `d3_bound`, cancellation across phases in $S$ stays inside the exact coefficients $a_{S,n}$, eliminating heavy-return blow-up (e.g., error drops from ~31% to $<10^{-6}$ at $N=14$ on line 2800).
2. **Closed-form fixed-bound one-direction condition (Theorem 1, proved; no bisection).** Given explicit remainders $\eta_{S,\sigma} = C_S k^3$ bounding $|e_\sigma(S) - (x_S - \sigma k^2\rho_S)|$ from Lemma 1's Taylor coefficients $a_{S,1..N}$ and Cauchy tail, $S^*$ binds alone in at least one direction at $k = 3B/s$ whenever:
   * **(C1) no single set fails both ways:** for every $T \ne S^*$, either $2(x_T - x_{S^*}) > \eta_{T,+}+\eta_{T,-}+\eta_{S^*,+}+\eta_{S^*,-}$ (first-order gap beats third order) or $\max_\sigma\bigl((x_T - x_{S^*}) - \sigma k^2(\rho_T - \rho_{S^*}) - \eta_{T,\sigma} - \eta_{S^*,\sigma}\bigr) > 0$ (second-order split separates $T$ in the opposite direction); and
   * **(C2) no two distinct sets fail opposite ways:** there is no pair $T_1 \ne T_2$ in $\mathcal S\setminus\{S^*\}$ with $(x_{T_1}-x_{S^*})-k^2(\rho_{T_1}-\rho_{S^*}) \le \eta_{T_1,+}+\eta_{S^*,+}$ and $(x_{T_2}-x_{S^*})-k^2(\rho_{S^*}-\rho_{T_2}) \le \eta_{T_2,-}+\eta_{S^*,-}$.
   In particular (**Corollary 1, Three-Way Separation**), if at most one set $T \ne S^*$ enters the second-plus-third-order window of $S^*$ in either direction and $T$ satisfies (C1), then $S^*$ binds alone in at least one direction.
3. **Whole grid, pure closed-form Theorem 1 (§3).** At $B = 1$ V, **zero** grid lines fail **(C2)** at $N = 14$ at any of 220, 230, or 240 V (all misses are conservative **(C1)** bounds on two-way near-ties). Pure closed-form Theorem 1 certifies **27,258 / 28,320** lines at 220 V (`N=4`: 26,397; `N=3`: 18,771), **27,540 / 28,320** at 230 V (`N=4`: 27,153; `N=3`: 25,302; `N=2`: 9,360), and **27,537 / 28,320** at 240 V (`N=4`: 27,234; `N=3`: 25,377; `N=2`: 9,996). Among the 1,320 lines that fail in one direction at 220 V, it certifies 693 at 220 V, 747 at 230 V, and 801 at 240 V (`N=14`).
4. **Whole grid, uniform-in-$k$ dominance (Theorem 2, certified 28,320 / 28,320).** Checking $|\omega_{S^*}(\sigma\lambda)/\lambda| > |\omega_T(\sigma\lambda)/\lambda|$ directly via Lemma 1's 14-term exact integer discs certifies that on **all 28,320 lines**, for **every $B \le 1$ V and every $s \in [220, 240]$ V simultaneously**, $S^*$ binds alone in at least one direction:
   * **27,000 lines:** $S^*$ binds alone in **both** directions for all $B \le 1$ V and $s \in [220, 240]$ V;
   * **621 lines:** $S^*$ binds alone for **exports** for all $B \le 1$ V and $s \in [220, 240]$ V (imports switch);
   * **699 lines:** $S^*$ binds alone for **imports** for all $B \le 1$ V and $s \in [220, 240]$ V (exports switch).
   This matches `FIRST_ORDER_WINDOW`'s 220 V split (`1,320 = 699 + 621`) with zero slack.
5. **At-most-one crossing on the whole grid (certified 1,320 / 1,320).** On every single one of those 1,320 non-uniform line-directions, Lemma 1 certifies that: (i) $|w_{S^*}|^2$ and the lone competitor's $|w_T|^2$ are strictly increasing on $(0, u_1]$, (ii) all five other sets remain strictly below $|w_{S^*}|$ on $(0, u_1]$, and (iii) $\frac{d}{d\lambda}\bigl(|w_{S^*}(\sigma\lambda)/\lambda|^2 - |w_T(\sigma\lambda)/\lambda|^2\bigr) < 0$ strictly across the entire crossing interval (0 multi-candidate switches). Therefore **every line-direction on the grid changes binding set at most once as $B$ grows from 0 to 1 V** (at any $s \in [220, 240]$ V).
6. **Sharpness against `FIRST_ORDER_BOTH` (§4).** Both certified double-failure racks B1 and B2 of `FIRST_ORDER_BOTH §3` are properly rejected by Theorem 1 (`C1`) and Theorem 2 (`exp = False, imp = False`).

## 1. Lemma 1: holomorphic vertex-ray extension (generalizes `SIGNED_HEAVY` Lemma 4)

Fix a phase set $S \ne \emptyset$, a matrix $\hat Z \in \mathbb C^{3\times 3}$, and $R \in (0, 1)$ (we use $R = 21/50$). Define
$$m_S(R) = \max_{i\in\{1,2,3\}}\!\Bigl(\Bigl|\sum_{l\in S}\hat Z_{il}u_l\Bigr| + \frac{R}{1-R}\sum_{l\in S}|\hat Z_{il}|\Bigr),\qquad \|\hat Z_S\|_\infty = \max_{i\in\{1,2,3\}}\sum_{l\in S}|\hat Z_{il}|,$$
$$T_S = \min\!\Bigl(\frac{R}{m_S(R)},\ \frac{999}{1000}\frac{(1-R)^2}{\|\hat Z_S\|_\infty}\Bigr),\qquad B_{w,S} = |c_S| + \frac{R}{1-R}\sum_{l\in S}|v_l|.$$

**Lemma 1.** For complex $\tau$ with $|\tau| \le T_S$, the system $e_i = \tau\sum_{l\in S}\hat Z_{il}/\tilde z_l$, $\tilde e_i = \tau\sum_{l\in S}\overline{\hat Z_{il}}/z_l$ (with $z_l = u_l + e_l$, $\tilde z_l = \overline{u_l} + \tilde e_l$) has a unique solution in the polydisc $|e_i|, |\tilde e_i| \le R$. It is holomorphic on $|\tau| < T_S$ and continuous on $|\tau| \le T_S$, and $\omega_S(\tau) := \tau\sum_{l\in S} v_l/\tilde z_l = \sum_{n\ge1} a_{S,n}\tau^n$ satisfies $|\omega_S(\tau)| \le T_S B_{w,S}$. If Theorem A′ holds at real $\tau = \sigma\lambda$ ($0 \le \lambda \le T_S$) with location radius $r \le R$, then $\tilde e = \bar e$ and $\omega_S(\sigma\lambda) = w_S(\lambda)$. Moreover, for any $N \ge 1$ and $0 \le \lambda < T_S$,
$$\Bigl|\frac{\omega_S(\sigma\lambda)}{\sigma\lambda} - \sum_{n=1}^{N} a_{S,n}(\sigma\lambda)^{n-1}\Bigr| \le B_{w,S}\,\frac{(\lambda/T_S)^N}{1 - \lambda/T_S},$$
and similarly the remainder $R_M(\tau)$ defined by $\omega_S(\tau)/\tau = \sum_{n=1}^M a_{S,n}\tau^{n-1} + \tau^M R_M(\tau)$ satisfies $|R_M(\tau)| \le \sum_{n=M+1}^N |a_{S,n}|\lambda^{n-1-M} + B_{w,S}\,\lambda^{N-M}/(T_S^{N-1}(T_S-\lambda))$. The derivative of $|\omega_S(\sigma\lambda)/(\sigma\lambda)|^2$ is $2\operatorname{Re}(\overline{g_S(\lambda)}\,g_S'(\lambda))$ with $|g_S'(\lambda) - P'_{N}(\sigma\lambda)| \le (B_{w,S}/T_S)\,x^{N-1}(N-(N-1)x)/(1-x)^2$, $x = \lambda/T_S$.

*Proof.* Since $|u_l|=1$ and $|\tilde e_l| \le R$, write $\tilde z_l = \overline{u_l}(1 + u_l\tilde e_l)$, giving $|1/\tilde z_l - u_l| = |\tilde e_l|/|1+u_l\tilde e_l| \le R/(1-R)$ and $|\tilde z_l| \ge 1-R$. Thus $|\sum_{l\in S}\hat Z_{il}/\tilde z_l| \le m_S(R)$ and $|\tau|\cdot m_S(R) \le R$; by conjugation, the same holds for $\tilde e_i$ (self-map). For two points in the polydisc, $|1/\tilde z_l - 1/\tilde z_l'| = |\tilde e_l' - \tilde e_l|/(|\tilde z_l||\tilde z_l'|) \le |\tilde e_l' - \tilde e_l|/(1-R)^2$, so the map on $\mathbb C^6$ ($\infty$-norm) is a contraction with constant $\le |\tau|\|\hat Z_S\|_\infty/(1-R)^2 \le 0.999 < 1$. Banach's fixed-point theorem gives uniqueness and holomorphy as the uniform limit of Picard iterates from $(0,0)$. The same $|1/\tilde z_l - u_l|$ bound yields $|\omega_S(\tau)/\tau| \le B_{w,S}$, so $|\omega_S(\tau)| \le T_S B_{w,S}$ on $|\tau|\le T_S$, and Cauchy's estimate gives $|a_{S,n}| \le B_{w,S}/T_S^{n-1}$. Summing the geometric series yields the tail bounds (and differentiating $\sum_{k\ge N} x^k$ yields the derivative tail). At real $\tau = \sigma\lambda$, conjugating swaps $(e,\tilde e)$ with $(\overline{\tilde e},\bar e)$, so uniqueness enforces $\tilde e = \bar e$; when $r \le R$, the physical root lies in the polydisc and thus coincides with $u+e$. The coefficients follow from $z_0 = p_0 = u$, $z_{i,n} = \sum_{l\in S}\hat Z_{il}p_{l,n-1}$, $p_{l,n} = -u_l\sum_{m=1}^n\overline{z_{l,m}}p_{l,n-m}$, and $a_{S,n} = \sum_{l\in S} v_l p_{l,n-1}$. $\square$

## 2. Theorems 1 and 2

**Explicit remainder bound (used in Theorem 1).** Fix $S$, $\sigma$, and $k > 0$. Suppose Theorem A′ holds on $T_\sigma(\Lambda)$ with $r \le R$, and choose $L \le \min(\Lambda, T_S)$ (we take $L = \min(\Lambda, 1.3\,k/|c_S|)$). Let $G_S \ge |R_2(\tau)|$ on $|\tau|\le L$ from Lemma 1 (truncated at $N_{\rm use}$), and write $f_S(\lambda) = |\omega_S(\sigma\lambda)/(\sigma\lambda)|^2 = A + \sigma p\lambda + \lambda^2 Q(\lambda)$ with $A = |a_{S,1}|^2$, $p = 2\operatorname{Re}(\overline{a_{S,1}}a_{S,2})$, and
$$Q_{\rm lo} = |a_{S,2}|^2 - 2(|a_{S,1}|+L|a_{S,2}|)G_S \le Q(\lambda) \le |a_{S,2}|^2 + 2(|a_{S,1}|+L|a_{S,2}|)G_S + L^2G_S^2 = Q_{\rm hi}.$$
If $f_{\rm lo} := \min_{[0,L]} f_S > 0$ and $L|g_S(L)| > k$ (so by IVT the first root $e = e_\sigma(S)$ satisfies $0 < e < L$), then $u := e/k = 1/\sqrt{f_S(e)} \in [u_{\rm lo}, u_{\rm hi}] = [1/\sqrt{f_{\rm hi}}, 1/\sqrt{f_{\rm lo}}]$. Setting $s = (\sigma p k u + k^2 u^2 Q)/A$, we have $|s| \le S_1 k \le s_{\max}$, where $S_1 = (|p|u_{\rm hi} + k u_{\rm hi}^2 Q_{\max})/A$. Provided $s_{\max} < 1/2$, the exact identity
$$\frac{1}{\sqrt{1+s}} - \Bigl(1 - \frac{s}{2}\Bigr) = \frac{s^2(3-s)}{4\sqrt{1+s}\bigl(1+(1-s/2)\sqrt{1+s}\bigr)} \in \Bigl[0,\ \frac{3+s_{\max}}{4\sqrt{1-s_{\max}}} s^2\Bigr]$$
and the mean-value bound $|u - u_0| \le k S_1 / (2\sqrt{A}(1-s_{\max})^{3/2}) =: k U_1$ (where $u_0 = 1/\sqrt{A}$, $\rho_S = p/(2A^2)$) yield
$$\bigl|e_\sigma(S) - (x_S - \sigma k^2\rho_S)\bigr| \le C_S k^3 =: \eta_{S,\sigma}, \qquad C_S = \frac{|p| U_1}{2A^{3/2}} + \frac{Q_{\max} u_{\rm hi}^2}{2A^{3/2}} + \frac{3+s_{\max}}{4\sqrt{A(1-s_{\max})}}\,S_1^2.$$

**Theorem 1 (explicit second-order one-direction condition).** Under Theorem A′ on $T_+(\Lambda_+)$ and $T_-(\Lambda_-)$ with $r_\pm \le R$, if $S^*$ has the strictly largest $|c_S|$ and **(C1)** and **(C2)** of the Claim hold (where any set $T$ with too small $|c_T|$ for the $s_{\max} < 1/2$ remainder may instead be certified non-binding via $|w_T(\sigma\lambda)| < k$ on $[0, \min(\Lambda_\sigma, x_{S^*}-\sigma k^2\rho_{S^*}+\eta_{S^*,\sigma})]$), then $S^*$ binds alone in at least one direction at $k = 3B/s$.

*Proof.* If $S^*$ failed to bind alone in both directions, Theorem A′'s corollary gives $T_1, T_2 \in \mathcal S\setminus\{S^*\}$ with $e_+(T_1) \le e_+(S^*)$ and $e_-(T_2) \le e_-(S^*)$. For any $T$ with remainder $\eta_{T,\sigma}$, $e_\sigma(T) \le e_\sigma(S^*)$ implies $(x_T - x_{S^*}) - \sigma k^2(\rho_T - \rho_{S^*}) \le \eta_{T,\sigma} + \eta_{S^*,\sigma}$ (and any set certified $|w_T|<k$ on $[0, e_\sigma(S^*)]$ cannot satisfy $e_\sigma(T) \le e_\sigma(S^*)$). If $T_1 \ne T_2$, this contradicts **(C2)**. If $T_1 = T_2 = T$, adding the $\sigma=+1$ and $\sigma=-1$ inequalities cancels $k^2(\rho_T - \rho_{S^*})$ and gives $2(x_T - x_{S^*}) \le \eta_{T,+}+\eta_{T,-}+\eta_{S^*,+}+\eta_{S^*,-}$, contradicting **(C1)**'s first branch, while the second branch directly contradicts $e_\sigma(T) \le e_\sigma(S^*)$ in the opposite direction. $\square$

**Theorem 2 (uniform-in-$k$ dominance and at-most-one crossing).** Suppose Theorem A′ holds on $T_\sigma(\Lambda)$ at $s = 240$ V with `rmax` $\le 1 - 200/220 \le 21/50$ (covering every $s \in [220, 240]$ V and $B \le 1$ V), and let $u_1 \le \Lambda$ satisfy $|w_{S^*}(\sigma u_1)| > K_1 = 3/220$.
* **(a)** If $|w_{S^*}(\sigma\lambda)/\lambda| > |w_T(\sigma\lambda)/\lambda|$ for every $T \ne S^*$ and every $\lambda \in (0, u_1]$, then $S^*$ binds alone in direction $\sigma$ for **every** $k \in (0, K_1]$ (every $B \le 1$ V, $s \in [220, 240]$ V).
* **(b)** If instead a unique candidate set $T \ne S^*$ fails (a) (all other 5 sets strictly satisfy it on $(0, u_1]$), both $|w_{S^*}|^2$ and $|w_T|^2$ are strictly increasing on $(0, u_1]$, and $\frac{d}{d\lambda}(f_{S^*}(\lambda) - f_T(\lambda)) < 0$ on the entire hull of $\{\lambda \in [0, u_1] : f_{S^*}(\lambda) = f_T(\lambda)\}$, then as $k$ grows on $(0, K_1]$ the binding set changes **at most once** (from $S^*$ to $T$).

*Proof.* (a) Identical to `FIRST_ORDER_WINDOW` Theorem 3: for $k \le K_1$, $e = e_\sigma(S^*) < u_1$, and on $(0, e]$ every $T \ne S^*$ satisfies $|w_T(\sigma\lambda)| < |w_{S^*}(\sigma\lambda)| \le k$, so $e_\sigma(T) > e$. (b) Strict monotonicity of $|w_S|^2$ means each $e_\sigma(S)$ is the unique root of $|w_S(\sigma\lambda)|^2 = k^2$; thus $e_\sigma(T) \le e_\sigma(S^*)$ iff $f_{S^*}(e_\sigma(S^*)) \le f_T(e_\sigma(S^*))$. Because $f_{S^*}(0) > f_T(0)$ and $f_{S^*} - f_T$ has strictly negative derivative on its entire zero-set hull, it has at most one zero $\lambda_c \in (0, u_1]$, crossing strictly from positive to negative. Since $e_\sigma(S^*)$ increases strictly with $k$, the minimizer is $S^*$ for $e_\sigma(S^*) < \lambda_c$ and $T$ for $e_\sigma(S^*) > \lambda_c$ (with a tie only at $e_\sigma(S^*) = \lambda_c$). $\square$

## 3. Whole-grid certification (28,320 lines, exact 96-bit integer discs)

Run with `python3 projects/grid-envelopes/one_direction.py --grid --procs 4 --out workspace/agy/swarm_grid_envelopes/one_dir_grid_fixed.pkl` (`324.4 s` total on 4 cores; `~116 s` on 8 cores prior to the `2A → 2A^{3/2}` fix). As in `RETURN_SPLIT`, `FIRST_ORDER_WINDOW`, and `CLOSED_FORM`, the certified object is each line's hat-unit matrix rounded to six decimals (`return_split.rational_matrix`).

### Theorem 2 — uniform-in-$k$ dominance and at-most-one crossing

| Line type | Neutral earthed | Lines | Both directions dominant ($B \le 1$ V) | Exports only (imports switch) | Imports only (exports switch) |
|---|---|---:|---:|---:|---:|
| four-core cable | source only | 1,296 | 1,176 | 54 | 66 |
| four-core cable | along the line | 5,184 | 5,118 | 18 | 48 |
| aerial bundle | source only | 336 | 330 | 6 | 0 |
| aerial bundle | along the line | 1,344 | 1,344 | 0 | 0 |
| vertical rack | source only | 2,688 | 2,634 | 0 | 54 |
| vertical rack | along the line | 10,752 | 10,326 | 165 | 261 |
| square open wire | source only | 1,344 | 924 | 270 | 150 |
| square open wire | along the line | 5,376 | 5,148 | 108 | 120 |
| **Total** | | **28,320** | **27,000** | **621** | **699** |

* **Uniform one-direction rule:** **28,320 / 28,320** pass Theorem 2(a) in at least one direction for every $B \le 1$ V and $s \in [220, 240]$ V.
* **At-most-one crossing:** **1,320 / 1,320** non-uniform line-directions pass Theorem 2(b), with **0** multi-candidate switches (`699` export switches + `621` import switches).
* **Smallest certified third-largest $|c_S|$ gap ($g_3$):** `1.1791%` rounded down (`dec_dn`; `1.1792%` float on lines 9561, 9571; on float $\hat Z$ at line 9541, `1.1792%`). Quantiles of $g_3$ (linear interpolation): 1% = `1.674%`, 5% = `2.746%`, median = `9.111%`, max = `30.209%`.
* **Smallest certified two-way gap ($g_2$):** `0.000221%` rounded down (`0.000222%` float on 6-decimal `Rm`, line 8264; `0.000279%` on float $\hat Z$, matching `FIRST_ORDER_WINDOW`'s `0.00028%`). Quantiles of $g_2$: 1% = `0.085%`, 5% = `0.405%`, median = `3.767%`, max = `22.212%`.
* **Certified opposite-direction relative gap among the 1,320 one-only lines:** min = `7.95e-6%` (line 8254), 1% = `0.000115%`, 5% = `0.000637%`, median = `0.0153%`, max = `0.761%` (line 10590); 9/1,320 exceed `0.5%`.

### Theorem 1 — pure closed-form condition (no bisection)

| Source voltage ($B = 1$ V) | $N = 2$ (pure 2nd-order + Cauchy) | $N = 3$ | $N = 4$ | $N = 14$ | Three-way Corollary (`N=14`) | Certified among the 1,320 220 V one-only lines (`N=14`) |
|---|---:|---:|---:|---:|---:|---:|
| 220 V | 0 / 28,320 | 18,771 / 28,320 | 26,397 / 28,320 | 27,258 / 28,320 | 26,901 / 28,320 | 693 / 1,320 |
| 230 V | 9,360 / 28,320 | 25,302 / 28,320 | 27,153 / 28,320 | 27,540 / 28,320 | 27,168 / 28,320 | 747 / 1,320 |
| 240 V | 9,996 / 28,320 | 25,377 / 28,320 | 27,234 / 28,320 | 27,537 / 28,320 | 27,207 / 28,320 | 801 / 1,320 |

At $N = 14$, **every miss** is `(C1)` (1,062 at 220 V, 780 at 230 V, 783 at 240 V — conservative $\eta = C_S k^3$ remainder on a two-way near-tie); **0 / 28,320 fail `(C2)`** (three-way separation holds on the entire grid at all three voltages). At 230 V vs 240 V, 72 lines pass at 230 V only (second-order split grows as $k^2$, beating third-order remainder before `240 V` does, e.g., line 960 with `g2 = 4.623%`) while 69 pass at 240 V only (smaller `k` shrinks $\eta$). At $N = 2$ and 220 V, 0 lines pass because the bare $N=2$ Cauchy bound over $L = 1.3 k/|c|$ is too loose for $s_{\max} < 1/2$ at $k = 3/220$.

## 4. How this was checked

* **`holo_ray.py` (stdlib only, 4/4 checks):** exact `UD` containment vs 60-digit `Decimal` (`err = 2.98e-30 <= rad = 2.52e-29`); exact `Fraction` containment for signed `d_mul` and `d_re_conj_dot`; 60-digit `Decimal` containment of point, interval, $R_2$ remainder, and derivative enclosures on 36 hard rays (lines 2800, 4920, 1730, 9540, 8224, 9551; largest `err/rad = 3.63e-03`).
* **`one_direction.py` Parts A–C (stdlib only, 4/4 checks, 9.2 s):** `A1` `holo_ray` self-test; `A2` **sharpness / negative control** — both certified double-failure racks B1 and B2 of `FIRST_ORDER_BOTH §3` are rejected by Theorem 1 (`why=C1`, because Theorem 1's conservative `C_S k^3` triggers before `C2`) and Theorem 2 (`exp=False, imp=False`); `B1` 10 hardest showcase lines (incl. 1730, 2800, 4920, 8224, 8254, 9380, 9540, 9551, 27426, 27466); `C1` 200 random grid lines (200/200; Theorem 1 `N=14`: `191` at 220 V, `196` at 230 V, `196` at 240 V).
* **`one_direction.py --grid` (stdlib only, 324.4 s on 4 cores):** §3 above. Note that all 1,320 switching lines match `FIRST_ORDER_WINDOW`'s certified 220 V failures (`699 + 621 = 1,320`).
* **Phase 1 soundness fix (20 Dec 2026):** `rem_C_for_N` (and `second_order_cert.py`'s `uniform_zero_bound_set`) originally divided `term1` and `term2` by `2 * A_lo` instead of `2 * A_lo^{3/2}` (`2 * A_lo * c_lo / SCALE`). For sets with `|c_S| < 1` (e.g., line 27705 `(0, 1, 2)` where `|c_S| = 0.4302`), the old formula underestimated `C_hi` (`39.54` vs exact `|β| = 58.96`; fixed `81.87`). Fixing the denominator and re-running `--grid` restored full soundness and tightened Theorem 1 counts on every row (since `|c_S| > 1` on competing sets). Verified against 60-digit `Decimal` solves on lines 27705 (`(1,)`, `(0,2)`, `(0,1,2)`) and 630 random ray-directions (`|β| <= C_hi`).

## 5. Limitations

* Same model limitations as `UNTRANSPOSED` and `FIRST_ORDER_WINDOW`: modified Carson equations, round conductors, no sheaths/armour/capacitance, DC resistances at 20 °C, one segment, one customer per phase, unity power factor, $B \le 1$ V, $s \in [220, 240]$ V.
* Theorem 1's closed-form remainder uses `s_max < 1/2` and a uniform `C_S k^3`, which misses 780 lines at 230 V (and 1,062 at 220 V, 783 at 240 V) via `(C1)`, even though Theorem 2 certifies all 28,320 lines uniformly.
* `one_direction.py` certifies each line's 6-decimal rounded hat-unit matrix `Rm`, consistent with `RETURN_SPLIT`, `FIRST_ORDER_WINDOW`, and `CLOSED_FORM` (for line 8224/8254, `g2` shifts from `0.000279%` to `0.000222%`).
* This is AI-authored analysis and computer-assisted exact-integer certification; separately AI-verified (`@verifier-research`, 20 Dec 2026) and not human-reviewed.

## Handoff

* **Files:** `projects/grid-envelopes/holo_ray.py`, `projects/grid-envelopes/HOLO_RAY.md`, `projects/grid-envelopes/one_direction.py`, `projects/grid-envelopes/ONE_DIRECTION.md`. Verified scratch cache: `workspace/agy/swarm_grid_envelopes/one_dir_grid_fixed.pkl`.
* **Answered:** `FIRST_ORDER_WINDOW` Handoff (1) (explicit fixed-bound one-direction theorem + full-grid certification) and (2) (exact proof of at-most-one crossing on all 56,640 line-directions for $B \le 1$ V, $220\text{–}240$ V).
* **Open:** (1) field verification of whether real measured 4x4 matrices exhibit three-way near-ties (`LV_IMPEDANCE_LITERATURE.md`); (2) multi-segment feeders and non-unity power factor; (3) independent audit of `holo_ray.py` and `one_direction.py`.
