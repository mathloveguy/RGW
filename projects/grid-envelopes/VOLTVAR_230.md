# VOLTVAR_230: EN 50160 (230.00 V tap) Volt-VAR root uniqueness, partial-use kink witness, and slab-octree obstruction

[Project overview](README.md) · [IEEE feeder](EUROPEAN.md) · [Nonlinear certificate](eu_nonlinear_cert.py) · [Script](voltvar_230.py)

20 December 2026 · AI-authored analysis, 40-digit witnesses, and interval-arithmetic diagnostics (Antigravity swarm, standard library + NumPy + mpmath). Not human-reviewed. No field measurements were used.

Status: **unpartitioned `[0, 1]^55` root contraction certified (`th_root = 0.9732 < 1.0`)** and **partial-use interior bracket `[3629.1, 3629.2] W/cust` verified to 40 digits for `fbest`**, **global `[0, 1]^55` upper bound still OPEN**. Extending `eu_nonlinear_cert.py`'s electrical-distance weighted-slab octree (which closed the `240.18 V` and `235.75 V` taps) hits a concrete **`+13.4 V`** kink-wrapping obstruction on interior slabs at `230.00 V`.

## 1. Model and parameters

Same IEEE European LV Test Feeder (`55` single-phase loads: `21` on A, `19` on B, `15` on C; `2,718` bus-phases across `906` buses) and autonomous EN 50549 / IEEE 1547 Cat B Volt-VAR curve as [EUROPEAN.md](EUROPEAN.md#european-en-50160-230-v--10-tap-settings-and-volt-var-controls) and `eu_nonlinear_cert.py`, shifted to the nominal **`230.00 V` tap** (EN 50160 limits `207–253 V`):

* Voltage breakpoints: `211.6 / 225.4 / 234.6 / 248.4 V` (`r0s = 211.6/230`, `r0l = 225.4/230`, `r1 = 234.6/230`, `r2 = 248.4/230`).
* At `E = 3,629.1 W/cust` (`0.9` rated PF): `Q_max = 0.44 * E / 0.9 = 1,774.23 VAR`, droop slope `kq_hi = kq_lo = 29,570.44 VAR/pu` (**`1.348×`** steeper than `235.75 V` at `2,626.0 W/cust`, where `kq = 21,931.96 VAR/pu`).
* Electrical-distance phase weights `w_ph[p]` are normalized in exact `Fraction` arithmetic to sum to `1.0` per phase (`raw = Re(M_all_c[2715, idx]) * E * (+1 if p == 0 else -1)`, all strictly positive).

This is a model result about synthetic identical PV inverters on one test feeder; it makes no claim about deployed feeders, adoption, or emissions.

## 2. Certified results (`voltvar_230.py`)

### Unpartitioned `[0, 1]^55` root contraction at `E = 3,629.1 W/cust`

Using a symmetric midpoint Jacobian pass (`J0 = (0.5*E, 0, -0.5*kq_hi, -0.5*E)`, `nu = 8, nw = 4`) followed by two re-centered passes (`nu = 10, nw = 5`) over the unpartitioned slab `[(0, 1), (0, 1), (0, 1)]`:

* **`th_root = 0.9732 < 1.0`** (Perron–Frobenius Collatz–Wielandt bound on `|I - Cm(I + M J)|`, enclosing `max_w = 64.600 V`, bus `|V|` in `[211.07, 265.63] V`).
* By Brouwer's fixed-point theorem and the contraction bound, every `f in [0, 1]^55` has a **unique** power-flow solution inside the contracted box `X` covering `[211.07, 265.63] V` (remote unphysical low-voltage roots outside `X` are not addressed, matching `eu_nonlinear_cert.py`).

### 40-digit `mpmath` witnesses (all residuals `< 1e-36`)

Unlike `235.75 V` (where `A-only` attains the global cap `[2,626.0, 2,626.2] W/cust`), the best candidate found at `230.00 V` is a **partial-use interior point**:
`fbest = A-all + {LOAD35, LOAD36, LOAD37} + 0.586706398442581 * LOAD23` (1-based load indices; all `21` A homes at `1`, all `15` C homes at `0`).

| Dispatch | `E` (W/cust) | `906A` (V) | Feeder `[min, max]` (V) | Residual | Status vs `207–253 V` |
|---|---:|---:|---:|---:|---|
| `fbest` (partial-use) | `3629.1` | `252.99960241` | `[224.067247, 252.99960241]` | `6.4e-38` | PASS |
| `fbest` (partial-use) | `3629.2` | `253.00013361` | `[224.06709, 253.00013361]` | `6.5e-38` | **FAIL** |
| `A + {10, 35, 36, 37}` (binary) | `3629.8` | `252.9997258` | `[224.190209, 252.9997258]` | `6.1e-38` | PASS |
| `A + {10, 35, 36, 37}` (binary) | `3629.9` | `253.00025755` | `[224.190055, 253.00025755]` | `6.1e-38` | **FAIL** |
| `A-only` (7-pattern) | `3646.0` | `252.6644436` | `[219.993732, 252.6644436]` | `8.9e-38` | PASS |
| `B-only` (7-pattern) | `3646.0` | `230.70594938` | `[220.173458, 252.69779079]` | `6.6e-38` | PASS |
| `B-only` (7-pattern) | `3646.1` | `230.70609104` | `[220.173204, 252.69827749]` | `6.3e-38` | PASS |

* **Knapsack-at-the-kink mechanism:** On `fbest` at `3,629.1 W/cust`, `LOAD44` sits at **`|V| = 225.400935 V`** (right on the `225.400 V` capacitive droop knee), while `LOAD23` sits at `227.011316 V`. The partial export `0.586706` on `LOAD23` pushes `LOAD44` up to the knee without triggering capacitive VAR loss that pulls `906A` back down.
* **Gaps:** `fbest` fails at `3,629.2 W/cust`, which is **`0.7 W/cust`** below the best tested binary corner (`3,629.9 W/cust`) and **`≥ 16.9 W/cust` (`−0.46%`)** below the 7-pattern ceiling (`B-only` still passes at `3,646.1 W/cust`, slightly exceeding `A-only`). At `3,629.1 W/cust`, floating-point `C-only` peaks at `248.442 V` (row `2339`).

*(Earlier exploratory float search `workspace/agy/eu-voltvar/` found nothing above `fbest`, but search cannot certify the global maximum over `[0, 1]^55`.)*

## 3. Structural obstruction in the 3-D phase-weighted slab octree

Converged slab evaluations at `E = 3,629.1 W/cust` (`symJ = False, nu = 4, nw = 2`, gradient via `verifylss_fused`):

| Probe | Phase-sum slab `(wA, wB, wC)` | Enclosure `[min, max]` (V) | `bad` (`vhi > 253`) | Uniform-sign homes on `bad` |
|---|---|---:|---:|---|
| `A-tight` | `[(0.999, 1.0), (0.0, 0.001), (0.0, 0.001)]` | `[220.030, 252.591]` | `0` | — |
| `A-mid` | `[(0.99, 1.0), (0.0, 0.0625), (0.0, 0.01)]` | `[219.957, 252.999]` | `0` | — |
| `A-corner` | `[(0.9375, 1.0), (0.0, 0.0625), (0.0, 0.0625)]` | `[219.288, 253.167]` | `17` | `A:+21/-0 B:+0/-0 C:+0/-15` |
| `A-near-fbest` | `[(0.9375, 1.0), (0.0625, 0.125), (0.0, 0.0625)]` | `[219.807, 253.599]` | `83` | `A:+21/-0 B:+0/-0 C:+0/-14` |
| `C-corner` | `[(0.0, 0.0625), (0.0, 0.0625), (0.9375, 1.0)]` | `[222.014, 248.934]` | `0` | — |
| `B-corner` | `[(0.0, 0.0625), (0.9375, 1.0), (0.0, 0.0625)]` | `[219.616, 253.175]` | `11` | `A:+0/-21 B:+19/-0 C:+0/-0` |
| `Interior-AB` | `[(0.375, 0.4375), (0.375, 0.4375), (0.0, 0.0625)]` | `[213.803, 254.365]` | `107` | `A:+0/-0 B:+0/-0 C:+0/-0` |

Why the 3-D octree stalls:

* **Non-closing interior wrapping (`+13.4 V` vs strictly in-slab draws).** On `Interior-AB`, fixing the weighted phase sums leaves individual customer fractions free across `[0, 1]`, yielding a converged bus-voltage box with width `47.260 V` (`th = 0.7974`). **All `55` homes** cross the `234.6 V` inductive knee and **`32` homes** cross the `225.4 V` capacitive knee. At `kq = 29,570.44 VAR/pu`, the slab enclosure reaches **`254.365 V`**, whereas `2,338` strictly in-slab rejection draws (from `20,000` draws in `A,B ∈ [0.2, 0.7], C ∈ [0.0, 0.1]`) peak at **`240.932 V`** (**`+13.433 V` wrapping**). For comparison, the `200` loose box draws (only `17/200` strictly in-slab) peak at `242.039 V` (`240.364 V` on the `17` in-slab draws).
* **Full octree run stopped.** An adaptive 3-D octree probe (`workspace/agy/swarm_grid_envelopes/run_230_solve.py`, stopped after `144.1 s` at `chk = 850`) produced `safe = 158`, `AC = 0`, `BA = 0`, `other = 263` (unresolved slabs already down to width `≤ 0.03125`), and `stk = 7` (`chk = 800`: `safe = 152, other = 245, stk = 5` at `136.3 s`).
* **Curved-ridge face near `fbest`.** Because `fbest` lies on the interior kink manifold (`LOAD44 = 225.4 V`) rather than a corner, even locking `A = 1, C = 0` leaves B homes straddling the `225.4 V` knee; a single global phase-sum cut cannot collapse `A = 1, C = 0` without coordinate-level kink handling.

## 4. Reproduce

```sh
python3 projects/grid-envelopes/voltvar_230.py workspace/codex/20261213-afternoon/feeder/European_LV_Test_Feeder_v2.zip
```

Runs in ~`16.8 s` and asserts `th_root < 1.0`, all seven 40-digit witnesses (`res < 1e-36`), the `LOAD44` knee check, the seven converged slab probes, and the `Interior-AB` comparison (`200` loose box draws + `20,000` rejection tries yielding `2,338` strictly in-slab draws).

## 5. Limitations and open handoff

* **Epistemic status:** Only root contraction inside `[211.07, 265.63] V` and the `fbest` / binary / 7-pattern point witnesses are certified. **`[3629.1, 3629.2] W/cust` is NOT yet proved to be the global `[0, 1]^55` cap.**
* **Not human-reviewed;** separately AI-verified (`@verifier-research`, 20 Dec 2026: live `voltvar_230.py` run matching all assertions, witnesses, slab probes, and `Interior-AB` loose/in-slab sampling; `run_230_solve.py` 144.1 s log was not re-run end-to-end by verifier).
* **Next approaches to close `230.00 V` globally:** (1) McCormick / LP / MILP relaxation of the piecewise-linear Volt-VAR curve coupled with Krawczyk validation to eliminate per-home `[0, 1]` slack on interior slabs; (2) coordinate-level branch-and-bound splitting directly on homes crossing `225.4 V` / `234.6 V` (especially `LOAD44` and B homes near `fbest`).
