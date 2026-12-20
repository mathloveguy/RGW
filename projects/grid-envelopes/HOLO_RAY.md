# HOLO_RAY: exact 96-bit scaled-integer complex disc arithmetic and holomorphic vertex-ray Taylor–Cauchy enclosures

[One direction](ONE_DIRECTION.md) · [Second-order certificate](SECOND_ORDER_CERT.md) · [Signed order and voltage](SIGNED_ORDER_AND_VOLTAGE.md) · [Return split](RETURN_SPLIT.md) · [Checker](holo_ray.py)

20 December 2026 · AI-authored library and self-test (Antigravity swarm, `grid-envelopes`, standard library only). Not human-reviewed. No field measurements were used.

## Purpose

[`holo_ray.py`](holo_ray.py) is the shared exact-arithmetic kernel used by [`second_order_cert.py`](second_order_cert.py), [`one_direction.py`](one_direction.py), and Part D of [`signed_order_and_voltage.py`](signed_order_and_voltage.py). Every disc operation uses arbitrary-precision Python integers scaled by $S = 2^{96}$ (`SHIFT = 96`, `SCALE = 1 << 96`) with outward rounding (`floor`, `ceil`, `math.isqrt`). No floating-point rounding enters any certified enclosure.

This module replaces `FIRST_ORDER_WINDOW`'s raw third-derivative remainder (`d3_bound`) on untransposed vertex rays with holomorphic Taylor–Cauchy enclosures of $\omega_S(\tau)/\tau$ (Lemma 1 of [ONE_DIRECTION](ONE_DIRECTION.md#1-lemma-1-holomorphic-vertex-ray-extension-generalizes-signed_heavy-lemma-4)), keeping phase-to-phase cancellation inside the exact coefficients $a_{S,n}$ and reducing enclosure error dramatically on heavy-return lines.

## 1. Disc representation and outward rounding

A complex disc `d = (cr, ci, rad)` represents $\{z \in \mathbb C : |z - (c_r + i c_i)/S| \le \mathrm{rad}/S\}$ with integers $c_r, c_i$ and $\mathrm{rad} \ge 0$.

| Primitive | Operation | Outward-rounding guarantee |
|---|---|---|
| `isqrt_up(n)` | $\lceil\sqrt n\rceil$ for $n \ge 0$ | Exact via `math.isqrt` (+1 if $r^2 < n$) |
| `div_dn(a, b)`, `div_up(a, b)` | $\lfloor a/b\rfloor$, $\lceil a/b\rceil$ ($b > 0$) | Exact Python floor division (`-((-a) // b)` for ceil) |
| `q_dn(q)`, `q_up(q)` | $\lfloor qS\rfloor$, $\lceil qS\rceil$ | Exact from `Fraction` numerator/denominator |
| `dec_dn(s, d)`, `dec_up(s, d)` | Decimal string rounded down / up | Exact integer scaling by $10^d$ before floor/ceil division by $S$ |
| `cf_to_idisc(qr, qi)` | Exact complex `Fraction` $\to$ disc | Lower-left corner `(q_dn(qr), q_dn(qi))` with radius $\lceil\sqrt{\Delta r^2 + \Delta i^2}\rceil$ |
| `r_to_idisc(lo_s, hi_s)` | Scaled real interval $\to$ disc | Midpoint `(lo_s + hi_s) >> 1`, radius `max(c - lo_s, hi_s - c)` |
| `d_add`, `d_sub`, `d_neg`, `d_conj` | Linear disc ops | Exact centers, summed radii |
| `d_mul(a, b)` | Disc product | Center floored via `>> 96` (error in $[0, 1)$ per axis, Euclidean $< \sqrt 2 < 2$); radius $\lceil (|c_a|_{\uparrow} r_b + |c_b|_{\uparrow} r_a + r_a r_b)/S\rceil + 2$ |
| `d_scale_real(a, s_int)` | Disc times real $s_{\rm int}/S$ | Center floored via `>> 96`; radius $\lceil r_a |s_{\rm int}|/S\rceil + 2$ |
| `d_mag_lo(a)`, `d_mag_hi(a)` | Modulus bounds on $|z|$ | $\max(0, \lfloor |c|\rfloor - r)$ and $\lceil |c|\rceil + r$ |
| `d_abs2(a)` | Scaled bounds on $|z|^2$ | $(\lfloor m_{\rm lo}^2/S\rfloor, \lceil m_{\rm hi}^2/S\rceil)$ |
| `d_re_conj_dot(a, b)` | Scaled bounds on $\operatorname{Re}(\bar a b)$ | Direct center $a_r b_r + a_i b_i \pm (|c_a|_\uparrow r_b + |c_b|_\uparrow r_a + r_a r_b)$ divided outward by $S$ |
| `UD` | Cube roots of unity $(1, \omega^2, \omega)$ | $1$ exact; $(-1/2, \pm\sqrt 3/2)$ floored with radius `2` (actual error $\le 1 < 2$) |

Note that Python's right shift `x >> 96` is exact $\lfloor x / 2^{96}\rfloor$ for negative integers as well as non-negative ones, so `d_mul` and `d_scale_real` round consistently downward in both coordinates before adding the $+2$ ulp Euclidean margin.

## 2. Holomorphic vertex-ray Taylor–Cauchy API

Along a vertex ray $t = \sigma\lambda\mathbf 1_S$ ($\sigma \in \{+1, -1\}$, $\lambda \ge 0$), `ray_taylor_data(Zd, S, N=14, Rp_num=21, Rp_den=50)` computes:
* `ws = [a_1, ..., a_N]`: enclosing discs for the holomorphic series $\omega_S(\tau) = \sum_{n\ge 1} a_{S,n}\tau^n$ ($a_{S,1} = c_S$, $a_{S,2} = w_{2,S}/2$, $a_{S,3} = w_{3,S}/6$) via the exact recurrence
  $$p_{l,0} = z_{l,0} = u_l,\quad z_{i,n} = \sum_{l\in S}\hat Z_{il}p_{l,n-1},\quad p_{l,n} = -u_l\sum_{m=1}^n \overline{z_{l,m}}\,p_{l,n-m},\quad a_{S,n} = \sum_{l\in S} v_l p_{l,n-1};$$
* `T_lo`: exact scaled lower bound on the polydisc radius $T_S = \min\bigl(R/m_S(R),\,\tfrac{999}{1000}(1-R)^2/\|\hat Z_S\|_\infty\bigr)$ at $R = 21/50$;
* `Bw_hi`: exact scaled upper bound on $B_{w,S} = |c_S| + \frac{R}{1-R}\sum_{l\in S}|v_l| \ge \sup_{|\tau|\le T_S}|\omega_S(\tau)/\tau|$.

From this data, four evaluation functions return outward-rounded bounds for $0 \le \lambda_a \le \lambda_b < T_S$:
* `poly_eval_point` / `poly_eval_interval`: Horner evaluation of $g_S(\lambda) = \omega_S(\sigma\lambda)/(\sigma\lambda)$ plus mean-value error (using `sum_{j=1}^{N-1} j |a_{j+1}| \lambda_b^{j-1}` times half-width) and Cauchy tail `tail_div_lam_hi` $= B_{w,S}(\lambda/T)^N / (1 - \lambda/T)$;
* `rem_tail_hi(data, M, lam_hi)`: upper bound on $|R_M(\tau)|$ where $\omega_S(\tau)/\tau = \sum_{j=0}^{M-1} a_{j+1}\tau^j + \tau^M R_M(\tau)$, combining `m_hi[M:N]` with `tail_rem_from_hi` $= B_{w,S}\lambda^{N-M} / (T^{N-1}(T - \lambda))$;
* `deriv_abs2_div_lam2_interval(data, sgn, la_s, lb_s)`: enclosure of $\frac{d}{d\lambda}|g_S(\lambda)|^2 = 2\operatorname{Re}(\overline{g_S(\lambda)}\,g_S'(\lambda))$, with $g_S'$ bounded by Horner evaluation of $P_N'$, $P_N''$ mean-value term, and the exact differentiated Cauchy tail $(B_{w,S}/T) x^{N-1}(N - (N-1)x)/(1-x)^2$ ($x = \lambda/T$).

Note that `deriv_abs2_div_lam2_interval` assumes $N \ge 2$ (callers use $N = 14$).

## 3. Reproduction and self-test

```sh
python3 projects/grid-envelopes/holo_ray.py
```

Four checks pass in under 1 s (standard library only):
* `T1`: `UD` encloses $\pm\sqrt 3/2$ against 60-digit `Decimal` (`err = 2.98e-30 <= rad = 2.52e-29`);
* `T2`: `d_mul` exact `Fraction` containment with mixed negative coordinates;
* `T3`: `d_re_conj_dot` exact `Fraction` containment with mixed negative coordinates;
* `T4`: 60-digit `Decimal` direct Picard solve containment of point, interval, $R_2$ remainder, and derivative enclosures (against central difference at $\varepsilon = 10^{-10}$) on 36 hard rays (lines 2800, 4920, 1730, 9540, 8224, 9551; sets `(0,)`, `(0,1)`, `(0,2)`; both signs at $\lambda = 0.012$; largest `err/rad = 3.63e-03`).

## Limitations

* The self-test `T4` compares against a 60-digit `Decimal` solve on 36 selected rays; it does not cover degenerate zero-matrix inputs (`ray_taylor_data` raises `ValueError` there).
* `holo_ray.py` is AI-authored and separately AI-verified (`@verifier-research`, 20 Dec 2026); not human-reviewed.
