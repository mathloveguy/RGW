# SECOND_ORDER_CERT: certifying the second- and third-order no-power-flow limits across all 28,320 untransposed lines

[Closed form](CLOSED_FORM.md) · [One direction](ONE_DIRECTION.md) · [Holomorphic ray helper](HOLO_RAY.md) · [Return split](RETURN_SPLIT.md) · [Checker](second_order_cert.py)

20 December 2026 · AI-authored proofs and exact-integer-interval certificates (Antigravity swarm, standard library only). Not human-reviewed. No field measurements were used.

Status: **all 56,640 line-directions certified** (`28,320` lines × `{exports, imports}`) by `second_order_cert.py --grid` (`1,601.9 s` on 4 cores after fixing the $2A \to 2A^{3/2}$ denominator in `uniform_zero_bound_set`, caught during Phase 1 audit) and **uniformly tightened** by `second_order_cert.py --tight-unif` (`344.0 s` on 6 cores, Wave 3 after adding `|a3|²L` to `T_max`, MVT guards, and `spawn`-safe task tuples). Uses `holo_ray.py` (exact 96-bit scaled-integer complex discs, zero floating-point rounding in any certificate) and re-certifies `return_split.py`'s exact-rational Theorem A′ on every line-direction.

This answers `CLOSED_FORM` handoff (1): certify the second-order no-power-flow formula (floating point within 1.7% and +0.05% in `CLOSED_FORM §5`) — and extends it to the third-order formula and uniformly over all $B \le 1$ V and $s \in [220, 240]$ V. It is a model result about one segment with one single-phase prosumer per phase; it says nothing about deployed feeders, adoption, or emissions.

## Claim

Model and notation as in [CLOSED_FORM §1](CLOSED_FORM.md#1-the-identity) and [ONE_DIRECTION §1](ONE_DIRECTION.md#1-lemma-1-holomorphic-vertex-ray-extension-generalizes-signed_heavy-lemma-4): $k = 3B/s$, $a_{S,1} = c_S$, $a_{S,2} = w_{2,S}/2$, $a_{S,3} = w_{3,S}/6$, $A_S = |c_S|^2$, $p_S = 2\operatorname{Re}(\overline{c_S} a_{S,2}) = -g_S$, and $q_{2,S} = |a_{S,2}|^2 + 2\operatorname{Re}(\overline{c_S} a_{S,3})$. Define the no-power-flow approximations (taking the minimum over the positive sets among all seven $S$):
$$u_{\rm so}(S, \sigma, k) = \frac{1}{|c_S|} + \sigma k\,\frac{g_S}{2|c_S|^4}, \qquad u_{\rm to}(S, \sigma, k) = u_{\rm so}(S, \sigma, k) + k^2\,\frac{c_{2,S}}{|c_S|^3}, \qquad c_{2,S} = \frac{5g_S^2}{8|c_S|^4} - \frac{q_{2,S}}{2|c_S|^2},$$
with $E_{\rm so}(k) = k \min_{S:\,u_{\rm so}>0} u_{\rm so}(S, \sigma, k)$ (guarded form $u_{\rm so}^{\rm guard} = 1/|c_S|$ when $|k g_S/(2|c_S|^4)| \ge 1/(2|c_S|)$) and $E_{\rm to}(k) = k \min_{S:\,u_{\rm to}>0} u_{\rm to}(S, \sigma, k)$. Expanding $u^2(A_S + \sigma p_S k u + q_{2,S} k^2 u^2) = 1$ in powers of $k$ confirms $u_{\rm so}$ and $u_{\rm to}$ identically (checked symbolically in `SymPy`).

1. **Pointwise at $B = 1$ V ($s = 220, 230, 240$ V; certified 56,640 / 56,640).** Every line-direction matches `CLOSED_FORM §5`'s floating-point envelope:
   * **Second-order formula $E_{\rm so}/E^* - 1$:** lies in **`[-1.3286%, +0.0419%]`** (exports) and **`[-1.6989%, +0.0449%]`** (imports) at 220 V; shrinks to **`[-1.1072%, +0.0353%]`** (exports) and **`[-1.3375%, +0.0376%]`** (imports) at 240 V. Maximum certified overstatement across all three voltages and both directions is **`+0.04488%`** (Al 240/50 mm² four-core cable, earthed along the line, 10,000 Ω·m, 50 Hz, line 2864). On every line-direction at $B = 1$ V and $s \in \{220, 230, 240\}$ V, the guard never triggers (`0` lines differ between unguarded $E_{\rm so}$ and $E_{\rm so}^{\rm guard}$).
   * **Third-order formula $E_{\rm to}/E^* - 1$:** tightens the envelope roughly **7×**, to **`[-0.2199%, +0.0001%]`** (exports) and **`[-0.0001%, +0.2303%]`** (imports) at 220 V (max certified overstatement **`+0.23024%`**, Cu 120/25 mm² cable, source-earthed, 50 Hz, line 4970).
2. **Uniformly over all $B \le 1$ V and $s \in [220, 240]$ V (i.e., all $k \in (0, 3/220]$; certified 56,640 / 56,640).**
   * **Phase 1 baseline** ($O(k^2)$ tail on `(0, K_1/4]` + unlinearized subintervals; `--grid`): `[-1.8368% (L2780), +0.5462% (L1720)]` (exports), `[-2.1198% (L1755), +0.4459% (L1730)]` (imports), max overstatement **`+0.54619%`**.
   * **Wave 3 tightened** (exact $O(k^3)$ remainder cancellation on `(0, K_1/4]` + exact MVT slope-cancellation on `[K_1/4, K_1]`; `--tight-unif`):
     * **Exports:** $E_{\rm so}^{\rm guard}/E^* - 1 \in$ **`[-1.3741% (L2760), +0.0500% (L1716)]`**;
     * **Imports:** $E_{\rm so}^{\rm guard}/E^* - 1 \in$ **`[-1.7172% (L1755), +0.0500% (L8670)]`**.
     * **Worst bounds across all 56,640 line-directions, all $B \le 1$ V, and all $s \in [220, 240]$ V:** **`[-1.71720%, +0.04998%]`** (**`10.9×`** tighter upper bound than Phase 1's `+0.54619%`, within `0.0051%` of the pointwise `B = 1 V` maximum `+0.04488%` and `0.0183%` of `-1.6989%`). Every single line-direction (`56,640/56,640`) used `kb = K_1/4` with `16,275` total splits across `[K_1/4, K_1]`.

## 1. Whole-grid certification results (28,320 lines, 56,640 line-directions)

Run with `python3 projects/grid-envelopes/second_order_cert.py --grid workspace/agy/swarm_grid_envelopes/second_order_grid_fixed.pkl --procs 4` (`1,601.9 s` total). As in `RETURN_SPLIT`, `FIRST_ORDER_WINDOW`, `CLOSED_FORM`, and `ONE_DIRECTION`, the certified object is each line's hat-unit matrix rounded to six decimals (`return_split.rational_matrix`). Theorem A′ re-certification used `1` region on `56,478` line-directions, `2` on `126`, and `4` on `36` (matching `CLOSED_FORM §4` exactly).

### At $B = 1$ V (outward-rounded extremes over all 28,320 lines)

| Source voltage | Direction | 2nd-order $E_{\rm so}/E^* - 1$ | 3rd-order $E_{\rm to}/E^* - 1$ |
|---|---|---:|---:|
| 220 V | exports | `[-1.3286% (L2780), 0.0419% (L2864)]` | `[-0.2199% (L2780), 0.0001% (L5010)]` |
| 220 V | imports | `[-1.6989% (L1745), 0.0449% (L2864)]` | `[-0.0001% (L6610), 0.2303% (L4970)]` |
| 230 V | exports | `[-1.2104% (L2760), 0.0384% (L2864)]` | `[-0.1916% (L2760), 0.0001% (L1775)]` |
| 230 V | imports | `[-1.5098% (L1745), 0.0410% (L2864)]` | `[-0.0001% (L6610), 0.2023% (L4950)]` |
| 240 V | exports | `[-1.1072% (L2770), 0.0353% (L2864)]` | `[-0.1679% (L2780), 0.0001% (L1775)]` |
| 240 V | imports | `[-1.3375% (L1765), 0.0376% (L2864)]` | `[-0.0001% (L6490), 0.1787% (L4950)]` |

### By line type at 220 V, $B = 1$ V (2nd-order formula)

| Line type | Neutral earthed | Lines | Exports $E_{\rm so}/E^* - 1$ | Imports $E_{\rm so}/E^* - 1$ |
|---|---|---:|---:|---:|
| four-core cable | source only | 1,296 | `[-1.329%, 0.009%]` | `[-1.699%, 0.006%]` |
| four-core cable | along the line | 5,184 | `[-0.269%, 0.042%]` | `[-0.267%, 0.045%]` |
| aerial bundle | source only | 336 | `[0.000%, 0.006%]` | `[-0.331%, 0.005%]` |
| aerial bundle | along the line | 1,344 | `[0.001%, 0.016%]` | `[0.001%, 0.017%]` |
| vertical rack | source only | 2,688 | `[-0.588%, 0.032%]` | `[-0.596%, 0.033%]` |
| vertical rack | along the line | 10,752 | `[-0.069%, 0.025%]` | `[-0.066%, 0.025%]` |
| square open wire | source only | 1,344 | `[-0.415%, 0.012%]` | `[-0.719%, 0.005%]` |
| square open wire | along the line | 5,376 | `[-0.081%, 0.017%]` | `[-0.077%, 0.017%]` |

Extreme lines: `L1720/1730` = Al 120/25 mm² cable, source-earthed, 50 Hz ($g = 4.570$); `L1745/1755/1765/1775` = Al 120/25 mm² cable, source-earthed, 60 Hz ($g = 4.450$); `L2760/2770/2780` = Al 240/50 mm² cable, source-earthed, 50 Hz ($g = 4.508$); `L2864` = Al 240/50 mm² cable, earthed along the line (10,000 Ω·m), 50 Hz ($g = 3.074$); `L4950/4970/5010` = Cu 120/25 mm² cable, source-earthed, 50 Hz ($g = 4.323/4.242$); `L6490/6610` = Al 25/16 and 25/25 mm² aerial bundle, source-earthed, 50 Hz.

## 2. How it works and Phase 1 soundness fix

* **Exact series & bracketing (`set_coeffs`, `certify_first_root_bracket`, `clear_up_to`).** All coefficients $u_0, \alpha, \beta$ are computed in exact scaled integers (`SCALE = 2**96`). First-root brackets $[e_{\rm lo}, e_{\rm hi}]$ need no monotonicity hypothesis: `clear_below` proves $\max_{[0, e_{\rm lo}]} |w_S(\sigma\lambda)| < k$ by interval subdivision and a single point enclosure proves $|w_S(\sigma e_{\rm hi})| > k$.
* **Uniform-in-$k$ proof (`uniform_zero_bound_set` + subinterval cover).** On $(0, K_1/4]$ (or $(0, K_1/8]$), Lemma 1's exact $O(k^2)$ remainder bounds $|e_S(k)/k - u_{\rm so}(S, \sigma, k)| \le C_S k^2$ for every potentially competing set while clearing non-competing sets. On $[K_1/4, K_1]$, subinterval enclosures use $u_S(k) = 1/|g_S(e_S(k))|$ over $[e_S(k_a)_{\rm lo}, e_S(k_b)_{\rm hi}]$, matching the true winning sets via IVT without assuming monotonicity.
* **Phase 1 soundness fix (20 Dec 2026).** In `uniform_zero_bound_set` (and `one_direction.py`'s `rem_C_for_N`), `term1` and `term2` originally divided by `2 * A_lo` instead of `2 * A_lo^{3/2}` (`2 * A_lo * c_lo / SCALE`). Because `|c_S| < 1` occurs on sets such as line 27705 `(0, 1, 2)` (`|c_S| = 0.4302`), the original formula gave `C_hi = 39.54` vs exact `|β| = 58.96`; fixing the denominator yields `81.87` and verified containment on `630/630` random ray-directions. Re-running `--grid` confirmed all `56,640/56,640` line-directions still pass with identical extreme summary bounds to all printed decimals.

* **Wave 3 tightened uniform-in-$k$ proof (`uniform_zero_bound_order3` + `delta_mvt_rel_bound`).**
  * On $(0, K_1/4]$, decompose $f(\lambda) = |a_1 + a_2 \tau + a_3 \tau^2 + \tau^3 R_3(\tau)|^2 = A + \sigma p \lambda + q \lambda^2 + \lambda^3 T(\lambda)$ with $s = (\sigma p k u + q k^2 u^2 + T k^3 u^3)/A = s_1 k + s_2 k^2 + s_{\ge 3}$ ($s_1 = \sigma p u_0 / A$, $s_2 = (p\alpha + q u_0^2)/A$). Substituting $(1+s)^{-1/2} = 1 - s/2 + 3s^2/8 + r_3(s)$ cancels $k^0, k^1, k^2$ identically (verified in `SymPy`), giving $u - u_{\rm to} = u_0(-s_{\ge 3}/2 + \tfrac{3}{8}(s^2 - s_1^2 k^2) + r_3(s))$ with $|r_3(s)| \le \frac{5}{16(1 - s_{\max})^{7/2}}|s|^3$ and no dropped higher-order powers of $k$:
    $$|s_{\ge 3}| \le \frac{|p| C_2 + |q| U_1 (u_{\rm hi} + u_{0,\rm hi}) + T_{\max} u_{\rm hi}^3}{A_{\rm lo}}\, k^3, \qquad |s^2 - (s_1 k)^2| \le S_2 (S_1 + |s_1|)\, k^3,$$
    where $S_2 = (|p| U_1 + |q| u_{\rm hi}^2 + T_{\max} u_{\rm hi}^3 k_b)/A_{\rm lo}$ and $T_{\max} = 2|\operatorname{Re}(\overline{a_2} a_3)| + |a_3|^2 L + 2(|a_1| + L|a_2| + L^2|a_3|) G_3 + L^3 G_3^2$ (note the $|a_3|^2 L$ term added after `@verifier-research` caught its omission in Wave 3 review; verified against the `w(τ)/τ = 1 + 50j τ²` counterexample: exact `2.000e-8 ≤ C₃ k³ = 2.605e-8`, ratio `0.7676`). Hence $|u_S(k) - u_{\rm to}(k)| \le C_3 k^3$, giving signed bounds $d_{\rm lo} \le u_S(k) - u_{\rm so}(k) \le d_{\rm hi}$ (`1,188/1,188` ray-points verified against 60-digit `Decimal` power flow across `L27705` all 7 sets incl. $|c_S| = 0.4302$, extreme lines, and 50 random lines; `bad = 0`).
  * On $[K_1/4, K_1]$, naive interval ratios lose $O(|\alpha|(k_b - k_a))$ wrapping between numerator and denominator. Applying the exact derivative $u_S'(k) = -f'(e_S) / [f(e_S)(2f(e_S) + e_S f'(e_S))]$ (verified in `SymPy`; requires $2f + e f' > 0$) to $\delta_S(k) = u_S(k) - u_{\rm so}(k)$ cancels $\sigma \alpha$ identically via the mean-value theorem around midpoint $k_m$ (`540/540` points verified against 60-digit `Decimal` power flow, `bad = 0`).

## 3. Reproduce

```sh
python3 projects/grid-envelopes/second_order_cert.py
python3 projects/grid-envelopes/second_order_cert.py --grid workspace/agy/swarm_grid_envelopes/second_order_grid_fixed.pkl --procs 4
python3 projects/grid-envelopes/second_order_cert.py --tight-unif workspace/agy/swarm_grid_envelopes/second_order_unif_tight.pkl --procs 6 --target-hi-bps 5 --target-lo-bps 172 --max-dep 8
```

* Default mode (`Parts A–C`, `58.8 s`): `holo_ray` self-test (`A1`), 40 random lines vs direct floating-point solves (`A2`), 12 showcase line-directions (`B1`), and 200 random lines (`G1`, 400/400).
* Full grid (`--grid`, `1,601.9 s` on 4 cores): §1 pointwise & Phase 1 baseline uniform bounds.
* Tightened uniform grid (`--tight-unif`, `344.0 s` on 6 cores): Wave 3 uniform bounds `[-1.71720%, +0.04998%]` (`U1`, `56,640/56,640`).

## 4. Limitations

* Same model limitations as `UNTRANSPOSED` and `CLOSED_FORM`: modified Carson equations, round conductors, no sheaths/armour/capacitance, DC resistances at 20 °C, one segment, one customer per phase, unity power factor, $B \le 1$ V, $s \in [220, 240]$ V.
* Certificates apply to the 6-decimal rounded hat-unit matrix `Rm`, consistent with `RETURN_SPLIT`, `FIRST_ORDER_WINDOW`, `CLOSED_FORM`, and `ONE_DIRECTION`.
* Not human-reviewed; Phase 1 (`--grid`) was separately AI-verified (`@verifier-research`, 20 Dec 2026: primitives, `uniform_zero_bound_set`, pickle reconciliation, and live recomputation of extreme lines; full 27-min `--grid` not re-run by verifier). Wave 3 (`--tight-unif`, including the `|a3|²L` `T_max` fix, `u_hi_map` / `bm` MVT guards, and macOS `spawn`-safe task tuples) was separately AI-verified (`@verifier-research`, 20 Dec 2026: 4 adversarial exact-poly tests, MVT guard tests, pickle reconciliation of `56,640/56,640`, and live `tight_unif_worker` checks on `L2760/L1716/L1755/L8670`; full 344.0 s `--tight-unif` not re-run end-to-end by verifier).

## Handoff

* **Files:** `projects/grid-envelopes/second_order_cert.py`, `projects/grid-envelopes/SECOND_ORDER_CERT.md`, `projects/grid-envelopes/holo_ray.py`, `projects/grid-envelopes/HOLO_RAY.md`. Verified scratch caches: `workspace/agy/swarm_grid_envelopes/second_order_grid_fixed.pkl`, `workspace/agy/swarm_grid_envelopes/second_order_unif_tight.pkl`.
* **Answered:** `CLOSED_FORM` handoff (1) (full-grid exact certification of the second-order formula, extended to third-order and tightened uniform $B \le 1$ V, $220\text{–}240$ V within `[-1.71720%, +0.04998%]`).
* **Open:** (1) multi-segment feeders and non-unity power factor; (2) pushing `target_hi_bps` below `5 bps` if exact `+0.0449%` match is ever needed; (3) human expert review.
