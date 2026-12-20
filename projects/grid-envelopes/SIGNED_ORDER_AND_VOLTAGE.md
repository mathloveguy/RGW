# SIGNED_ORDER_AND_VOLTAGE: signed corner identity above 4.57|a|, purely reactive return, and failure of voltage-checking vertex tests

[Signed threshold](SIGNED_THRESHOLD.md) · [Signed heavy](SIGNED_HEAVY.md) · [Corner threshold](CORNER_THRESHOLD.md) · [Band threshold](BAND_THRESHOLD.md) · [Holomorphic ray helper](HOLO_RAY.md) · [Checker](signed_order_and_voltage.py)

20 December 2026 · AI-authored proofs and computer-assisted certificates (Antigravity swarm, standard library only). Not human-reviewed. No field measurements were used.

Status: **all 11/11 checks pass** (`188.8 s` on 8 cores for the full run; Parts A, C, and D re-run after minor cleanup edits in `D5_reactive_upper`, `dD5_ds_exact_lower`, docstring, and an unused local variable — Part B does not call any edited code path). Exact polydisc check (`A1`), exact conjugation symmetry (`A2`), interval Taylor certificate extending EII dominance to $g \in [4.5, 5.912]$ for return $X/R \le 800$ (`B1`–`B2`, `Theorem 1`), purely reactive return certificate (`C1`–`C2`, `Theorem 2`), and five exact 96-bit scaled-integer counterexamples (`D1`–`D5`, `Theorem 3`) all pass.

This answers three explicit open handoffs on R16's symmetric (transposed) single-segment model:
* `SIGNED_THRESHOLD` handoff (1): which mixed vertex class sets the signed limit above $4.57|a|$ up to $5.912|a|$ (`Theorem 1`);
* `SIGNED_HEAVY` handoff (2): proof that EEI binds for a purely reactive return ($\varphi = 90°$) away from lossless $\theta = 90°$ for $2 \le g \le 5.912$ (`Theorem 2`);
* `SIGNED_THRESHOLD` handoff (3) and `CORNER_THRESHOLD` handoff (3): whether above $5.295|a|$ (same-sign) and $5.9122|a|$ (signed) a vertex test that also checks the phase voltages stays exact — answered **in the negative** (`Theorem 3`, certified counterexamples at $6.84|a|$ same-sign and $7.05|a|$ / $10|a|$ signed).

## Claim

Model and notation as in [SIGNED_THRESHOLD §1](SIGNED_THRESHOLD.md#1-model-and-notation) and [SIGNED_HEAVY §1](SIGNED_HEAVY.md#1-model-and-notation): transposed line $V = su + aI + b\,\mathbf 1\mathbf 1^T I$, $\theta = \arg a \in [0,\pi/2]$, $\varphi = \arg b \in [0,\pi/2]$, $g = |b|/|a|$, $220 \le s \le 240$ V, $0 < B \le 1$ V, $v = (1,-1,-1)$, $G(\tau) = |w(\tau v)|$ (EII for $\tau > 0$, EEI for $\tau < 0$), and $D(\tau) = G(\tau)^2 - G(-\tau)^2$.

1. **EII binds up to $5.912|a|$ for return $X/R \le 800$ (Theorem 1, certified).** Extending `SIGNED_HEAVY`'s Theorem 5 from $g \le 4.57$ to $4.5 \le g \le 5.912$ over $0 < \tau \le 0.0075$, $\theta \in [0,\pi/2]$, and return $X/R \le 800$ (`9,423` boxes, `18,654` checks, min margin `1.29e-06`, `120.5 s`; negative control at $X/R = 860$ on $[5.83, 5.912]$ gets stuck after `1,497` checks; floating-point crossing at $g=5.912$ is $X/R \approx 839.75$ at $\theta = 22°$). Combined with `SIGNED_THRESHOLD` Theorem 1 ($\tau^* < 0.0075$ and uniqueness on $[-\tau^*,\tau^*]^3$), EII alone sets the symmetric signed cap for all $g \le 5.912$ and $X/R \le 800$.
2. **Purely reactive return: EEI binds for all $\theta \in [0,\pi/2)$ and exact tie at lossless $\theta = \pi/2$ (Theorem 2, certified).** For $\varphi = \pi/2$ and every $2 \le g \le 5.912$:
   * At the lossless point $\theta = \varphi = \pi/2$, exact conjugation-and-swap symmetry gives $G(\tau) \equiv G(-\tau)$ identically (verified to `0.00e+00` in 60-digit `Decimal` at $g=5.912$, $\tau=0.0075$).
   * For every $\theta \in [0,\pi/2)$ and every $0 < \tau \le 0.0075$, $D(\tau) < 0$, so **EEI strictly beats EII** on the entire cap cube (no angle gap near $90°$).
3. **A voltage-checking vertex test fails above $6.84|a|$ (same-sign) and $7.05|a|$ (signed) (Theorem 3, certified).** Adding voltage-band checks $200 \le |V_i| \le 260$ V at all eight vertices does **not** keep the vertex test exact at high return coupling. On five exact Gaussian-rational lines (verified via exact-rational `SIGNED_HEAVY.location` (L)+(U) and exact 96-bit scaled-integer `IDisc` enclosures from `holo_ray.py`), every vertex of the cube satisfies $N \le B$ and $200 \le |V_i| \le 260$ V, yet an **interior edge point** strictly leaves $[200, 260]$ V:
   * **D1 (same-sign exports, $g=6.84$, $s=220$ V):** edge $(1, 0, 0.79)L$ drops to $|V_2| \in [199.9668526,\,199.9668527]$ V $< 200$ V.
   * **D2 (same-sign exports, $g=6.95$, $s=240$ V):** edge $(1, 0, 0.95)L$ rises to $|V_3| \in [260.0029681,\,260.0029682]$ V $> 260$ V.
   * **D3 (same-sign imports, $g=7.50$, $s=220$ V):** edge $(-1, -0.75, 0)L$ drops to $|V_1| \in [199.8367526,\,199.8367527]$ V $< 200$ V.
   * **D4 (signed cube, $g=7.05$, $s=240$ V, strictly interior angles $\theta \approx 85°$, $\varphi \approx 89°$):** edge $(1, -1, 0.6)L$ rises to $|V_3| \in [260.0501197,\,260.0501198]$ V $> 260$ V.
   * **D5 (signed cube, $g=10.00$, $s=240$ V, lossless $\theta = \varphi = 90°$):** edge midpoint $(1, -1, 0)L$ rises to $|V_3| \in [260.2515241,\,260.2515242]$ V $> 260$ V (and in floating point this overshoot persists as $g \to \infty$, e.g., $+0.2134$ V at $g=100$ and $+0.2098$ V at $g=1000$).

## 1. Theorem 1: EII binds on $4.5 \le g \le 5.912$, $X/R \le 800$

`signed_order_and_voltage.py` reuses `signed_heavy.py`'s outward-rounded interval Taylor certificate (`SH.certify`, `NS = 21`, `QA = 3/400 = 0.0075`) on six outward-rounded coupling slabs covering $[4.5, 5.912]$: `[4.5, 4.85]`, `[4.85, 5.15]`, `[5.15, 5.45]`, `[5.45, 5.70]`, `[5.70, 5.83]`, and `[5.83, 5.912]`, with `rmax` rounded strictly above $\tan(\arctan(800)/2) = (\sqrt{1+800^2}-1)/800$. At $g = 5.912$, Lemma 4's exact polydisc check (`A1`) gives $r = 0.1089 < 0.42$, $T = 0.01591$, $Q_A/T = 0.4713 < 1$, and $M = 0.00882$.

* **B1 (certified):** `9,423` boxes, `18,654` checks, smallest margin `1.29e-06` (`120.5 s` on 8 cores). Every box has $D(\tau)/\tau^3 > 0$ on $(0, 0.0075]$ across all $\theta \in [0, \pi/2]$ and return $X/R \le 800$.
* **B2 (negative control):** on $[5.83, 5.912]$ at return $X/R = 860$ (above the floating-point crossing $\approx 839.75$ at $\theta = 22°$, $g = 5.912$), the certificate gets stuck after `1,497` checks.

Combined with `SIGNED_HEAVY` Theorem 5 ($g \in [2, 4.57]$, $X/R \le 1000$) and `SIGNED_NEUTRAL` ($g \le 2$), EII binds for every $g \le 5.912$ and return $X/R \le 800$ (and up to $1000$ for $g \le 4.57$).

## 2. Exact symmetry at lossless ($\theta = \varphi = \pi/2$) and Theorem 2 proof

**Proposition (lossless symmetry).** Let $\zeta = i$, $\gamma = ig$ ($g \ge 0$), and let $\pi$ swap phases $2$ and $3$. On any cube $[-q, q]^3$ where the `(L)` root $z(t)$ is unique within $|z_i - u_i| \le r$, we have $G(\tau) = G(-\tau)$ identically.

*Proof.* Taking the complex conjugate of $z_i = u_i + i\bigl(t_i/\overline{z_i} + g\sum_l t_l/\overline{z_l}\bigr)$ gives $\overline{z_i} = \overline{u_i} - i\bigl(t_i/z_i + g\sum_l t_l/z_l\bigr)$. Since $\overline{u_{\pi(i)}} = u_i$ and $v_{\pi(i)} = v_i$ for $v=(1,-1,-1)$, defining $\tilde z_i := \overline{z_{\pi(i)}}$ at $t = \tau v$ yields $\tilde z_i = u_i + i\bigl((-\tau v_i)/\overline{\tilde z_i} + g\sum_l(-\tau v_l)/\overline{\tilde z_l}\bigr)$ with $|\tilde z_i - u_i| = |z_{\pi(i)} - u_{\pi(i)}| \le r$. By uniqueness, $\tilde z$ is the `(L)` root at $-\tau v$, and $|w(-\tau v)| = |\sum_i u_i\tilde z_i| = |\sum_i \overline{u_{\pi(i)}z_{\pi(i)}}| = |w(\tau v)|$. $\square$

**Theorem 2 (purely reactive return, $2 \le g \le 5.912$, $\theta \in [0,\pi/2)$).** At $\varphi = \pi/2$, $D_3 = 16g\cos(\pi/2) = 0$ and the exact fifth-order coefficient (verified symbolically in `SymPy` from `SIGNED_NEUTRAL`'s law) is
$$D_5(\theta, g, \pi/2) = -16g\bigl(3g + 10\sin\theta\bigr)\cos\theta = -16g\bigl(3g\cos\theta + 5\sin 2\theta\bigr) < 0\qquad (\theta \in [0,\pi/2)).$$
With $s = \tan(\theta/2)$ and $N_S = 27$:
* **Away from $90°$ (`s in [0, 0.996]`, i.e., $\theta \le 89.77°$, check `C1`):** interval Taylor arithmetic (`certify_reactive_slab`) bounds $D(\tau)/\tau^5 = D_5 + \tau^2 H_7(\tau) + \text{tail} < 0$ across all $g \in [2, 5.912]$ (eight slabs from `2.0` to `5.912`) and $\tau \in (0, 0.0075]$. Result: **PASS**, `1,039` boxes, `2,014` checks, max $D(\tau)/\tau^5 \le -0.0017$ (`23.3 s` on 8 cores).
* **Near $90°$ (`s in [0.995, 1.0]`, i.e., $\theta \in [89.713°, 90°)$, check `C2`):** by the lossless symmetry Proposition, $D(\tau, s=1) \equiv 0$, so by the mean value theorem $D(\tau, s) = -(1 - s)\,\partial_s D(\tau, \xi)$ for some $\xi \in (s, 1)$. Differentiating the complexified polydisc system of `SIGNED_HEAVY` Lemma 4 on $|\tau| \le T' = 0.9\,T$ (where contraction ratio $K_{\rm lip} \le 0.9$, $|\zeta'(s)| = 2/(1+s^2) \le 2$, and $|\sum_i u_i^2 v_i| = 2$ gives $v_p = 2 + 3R/(1-R) = (2+R)/(1-R)$) gives
  $$D_e := \max_i\max(|\partial_s e_i|,|\partial_s \tilde e_i|) \le \frac{2T'/(1-R)}{1 - K_{\rm lip}},\qquad M_{ds} = 4 T' v_p \cdot T'\!\Bigl(2 v_p + \frac{3 D_e}{(1-R)^2}\Bigr),$$
  so $|\partial_s D_n| \le M_{ds}/(T')^n$ by Cauchy's estimate (`tl_ds = 43.28`). Certifying $\partial_s D(\tau, s)/\tau^5 > 0$ on $s \in [0.995, 1.0]$, $g \in [2, 5.912]$ proves $D(\tau, s) < 0$ for every $\theta \in [89.713°, 90°)$ with zero gap at $90°$. Result: **PASS**, `124` boxes, smallest certified margin $\partial_s D(\tau, s)/\tau^5 \ge 22.76$.
  *(Exact analytic bound for $\partial_s D_5$, verified symbolically in `SymPy`: $c_1(s) = -\frac{d}{ds}\cos\theta = \frac{4s}{(1+s^2)^2}$ has $c_1'(s) = \frac{-4(3s^2-1)}{(1+s^2)^3} < 0$, and $c_2(s) = -\frac{d}{ds}\sin 2\theta = \frac{-4(1-6s^2+s^4)}{(1+s^2)^3}$ has $c_2'(s) = \frac{8s(s^4-14s^2+9)}{(1+s^2)^4} < 0$ on $[0.9, 1.0]$ where $s^4-14s^2+9 \le -1.6839$; hence both minima occur at $s_1 \le 1$, giving $c_1 \ge 1$ and $c_2 \ge 2$.)*

## 3. Theorem 3: mechanism and certified counterexamples

Why does a voltage-checking vertex test fail at high return coupling?
* **Same-sign exports ($s = 220$ V, $\varphi \approx 33°$):** along the edge $(L, 0, aL)$ as $a$ varies from $0$ to $1$, the neutral coupling shifts $z_2$ nearly orthogonally to $u_2$ (since $\arg(\gamma u_3 / u_2) = \varphi + 240° \approx -87°$). In the complex plane, a nearly straight segment passing tangentially past the origin achieves its **minimum modulus strictly in the interior** ($a \approx 0.79$), pulling $|V_2|$ below $200$ V while both endpoints $(L,0,0)$ and $(L,0,L)$ stay strictly above $200$ V.
* **Signed cube ($s = 240$ V, $\varphi \approx 90°$):** along the edge $(L, -L, aL)$ as $a$ varies from $-1$ to $+1$, $|V_3|$ is concave in $a$ and peaks near $a = 0$ (where $|V_1| = |V_2| = 230.5396$ V at $g = 10$, $\theta = \varphi = 90°$, giving $|V_3| = 260.2515$ V vs $260.0000$ V at both endpoints $a = \pm 1$). In floating point, the mechanism depends mainly on $g L \approx 0.04485$ and persists as $g \to \infty$ (`+0.2134` V at $g=100$, `+0.2098` V at $g=1000$).

Each line uses **exact Gaussian rationals** $\zeta = \frac{(1-x^2)+2ix}{1+x^2}$, $\gamma = g\frac{(1-y^2)+2iy}{1+y^2}$ (zero trig error), exact-rational `SIGNED_HEAVY.location(g, L)` and `(U)` check on $[-L, L]^3$, and exact 96-bit `IDisc` fixed-point contraction enclosures (`holo_ray.py`). Symmetry-distinct vertices listed cover all 8 vertices of each cube (`(0,0,0)` has $V_i = s \in [220, 240]$ V, $N=0$; on $\pm(L,L,L)$, uniqueness enforces 120° cyclic symmetry so $w = 0$ identically):

| Case | $x=\tan(\theta/2)$ | $y=\tan(\varphi/2)$ | $g$ | $s$ (V) | $L$ | All-vertex $|V|$ (V) | Max vertex $N$ (V) | Edge point $\cdot L$ | Certified edge $|V_i|$ (V) |
|---|---|---|---:|---:|---:|---|---:|---|---|
| D1 (same-sign exp) | 0.9657 | 0.2962 | 6.84 | 220 | 0.014681244084 | [200.04460, 241.45264] | 1.000000 | $(1, 0, 0.79)$ | $|V_2| \in [199.9668526, 199.9668527]$ |
| D2 (same-sign exp) | 0.7673 | 1 | 6.95 | 240 | 0.012448475527 | [223.43170, 260.00000] | 0.997530 | $(1, 0, 0.95)$ | $|V_3| \in [260.0029681, 260.0029682]$ |
| D3 (same-sign imp) | 0.4142 | 0.3640 | 7.50 | 220 | 0.011919391641 | [200.00000, 239.81603] | 0.995517 | $(-1, -0.75, 0)$ | $|V_1| \in [199.8367526, 199.8367527]$ |
| D4 (signed cube) | 0.9163 | 0.9825 | 7.05 | 240 | 0.00627398291 | [222.31079, 260.00000] | 0.991828 | $(1, -1, 0.6)$ | $|V_3| \in [260.0501197, 260.0501198]$ |
| D5 (signed, lossless) | 1 | 1 | 10.00 | 240 | 0.004484900184 | [222.43500, 260.00000] | 0.708519 | $(1, -1, 0)$ | $|V_3| \in [260.2515241, 260.2515242]$ |

*(Note: in floating-point scans, same-sign exports at $s=220$ V, $\theta=88°$, $\varphi=33°$ first drop below 200 V around $g \approx 6.83$, and signed cubes at $s=240$ V, $\theta=85°$, $\varphi=90°$ first exceed 260 V around $g \approx 6.992$. The open intervals $g \in (5.294, 6.84)$ for same-sign and $g \in (5.912, 7.05)$ for signed are not yet certified for voltage-checking vertex tests.)*

## 4. Reproduce and how this was checked

```sh
python3 projects/grid-envelopes/signed_order_and_voltage.py --procs 8
```

* Full run: **11/11 checks pass in 188.8 s** on 8 cores (`--skip-th1` runs Parts A, C, and D in ~22 s).
* Independent 60-digit `Decimal` spot checks (not inside the script): `dD/ds / tau^5` at `(s, g) = (0.995, 2.0), (0.998, 4.0), (1.0, 5.912)` matches `Dcoef_reactive` and `dD5_ds_exact_lower`; every D1–D5 vertex voltage, max $N$, and violating edge voltage agrees to all 7 printed decimals.
* Independent `SymPy` check: verified `D5(theta, g, pi/2)`, `dD5/ds`, `c1'(s) < 0`, `c2'(s) < 0`, and `max(s^4 - 14s^2 + 9) = -16839/10000` on `[0.9, 1.0]`.

## 5. Limitations

* Same model limits as R16 (transposed symmetric line, single segment, unity power factor, one customer per phase, $220 \le s \le 240$ V, $B \le 1$ V).
* Real standard configurations in `RETURN_XR` all satisfy $g \le 4.57$ and return $X/R \le 5.04$, so Theorems 1–3 settle theoretical boundaries of the transposed model rather than changing real-line conclusions.
* `Theorem 1` and `Theorem 2` reuse `signed_heavy.py` / `heavy_phase_order.py`'s outward-rounded float disc arithmetic. `Theorem 3` uses exact 96-bit scaled-integer `IDisc` arithmetic and exact rational `location(g, L)`.
* Whether a voltage-checking vertex test stays exact in the narrow gaps $g \in (5.294, 6.84)$ (same-sign) and $g \in (5.912, 7.05)$ (signed) remains unproved (floating-point checks suggest failure starts near $6.83$ and $6.992$).
* Not human-reviewed; separately AI-verified (`@verifier-research`, 20 Dec 2026: proofs, 60-digit D1–D5 checks, and re-run of Parts A, C, and D; Part B `SH.certify` not re-run by verifier).

## Handoff

* **Files:** `projects/grid-envelopes/signed_order_and_voltage.py`, `projects/grid-envelopes/SIGNED_ORDER_AND_VOLTAGE.md`.
* **Answered:** `SIGNED_THRESHOLD` handoff (1) (EII binds up to $5.912|a|$ for $X/R \le 800$), `SIGNED_HEAVY` handoff (2) (purely reactive return gives EEI for all $\theta \in [0, \pi/2)$ and exact tie at $\theta = \pi/2$), and `SIGNED_THRESHOLD` / `CORNER_THRESHOLD` handoff (3) (voltage-checking vertex tests fail above $6.84|a|$ same-sign and $7.05|a|$ signed).
* **Open:** (1) closing the narrow gaps $g \in (5.294, 6.84)$ same-sign and $(5.912, 7.05)$ signed for voltage-checking vertex tests; (2) return $X/R > 800$ on $4.57 < g \le 5.912$ (and $> 1000$ on $2 \le g \le 4.57$); (3) human expert review.
