# Can PowerOptLab certify the signed box?

**The reviewed PowerOptLab methods alone do not certify every triple in R1's ±856.60045 W box.** The continuous analytic example fixes both neutrals. Releasing the receiving neutral changes the verdict at ±860 W. Near the R1 boundary even rounding the source angles can change the answer.

This is an AI source review and a local arithmetic check on 13 December 2026 KST. GitHub's [main branch API](https://api.github.com/repos/frederikgeth/PowerOptLab.jl/commits/main) returned the same [7 December revision](https://github.com/frederikgeth/PowerOptLab.jl/commit/4dc76ca9eb72edafc4afdbf51f582837c34097bd) as the [R1](THEOREM.md) reference. We inspected its [pinned BMOPFTools dependency](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/Project.toml#L26-L27) as well. The subsequent [pinned Julia replay](POWEROPTLAB.md) ran the unmodified fixture and the adapted signed circuit. Other methods and novelty remain open.

## What the methods establish

- [The synthetic fixture](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/scripts/cases/doe_range_benchmark.jl#L12-L81) uses 230 V sources, four 0.4 Ω conductors and grounded neutrals at both ends. The [analytic certificate](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/docs/src/tutorials/doe_analytic_reference.md#L12-L90) uses the aligned high-voltage root for each independent phase. The 200 V floor excludes the other root. A shared return couples phases and can rotate their voltages, breaking the independent magnitude argument.
- [Envelope verification](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/docs/src/problems/operating_envelope.md#L75-L115) gives local nonlinear evidence at selected scenarios and dispatches. The implementation uses [one common sign](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/src/problems/operating_envelope.jl#L3785-L3798) and [fractions in 0–1](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/src/problems/operating_envelope.jl#L3264-L3279). Separate runs miss mixed signs. A failed local solve [does not prove infeasibility](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/docs/src/problems/operating_envelope.md#L202-L216).
- The [post-solve contraction test](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/docs/src/problems/operability.md#L117-L144) can establish uniqueness within a state region for fixed load data. [Snapshot and path checks](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/docs/src/problems/operability.md#L215-L225) leave two questions open here. Do all independent triples satisfy the 1 V limit? Can another acceptable equilibrium exist outside the certified region at a failing triple? R1 §§2–3 address both.

## A grounding test at ±860 W

Use exact 120° spacing and keep every network parameter fixed except the receiving ground. With that ground present, extend the upstream analytic argument to signed powers. The phase magnitude is $m(P)=(s+\sqrt{s^2+4rP})/2$. For $[-L,L]^3$ the magnitude cube has width $m(L)-m(-L)$. The common lower endpoint cancels. At a vertex, negative sequence has magnitude zero if all three magnitudes coincide and one third of the width otherwise. Convexity of the norm gives the same maximum over the entire cube. Equating the width to 3 V gives $L=3\sqrt{s^2-9}/(2r)\approx862.42663$ W at $s=230$, $r=0.4$ in SI units. The phase bounds are slack.

| Receiving neutral | Maximum negative sequence over ±860 W per phase | R1 verdict |
|---|---:|---|
| Grounded, $\rho=0$ | 0.9971858028–0.9971858029 V | Pass |
| Free, $\rho=1$ | 1.0039974996–1.0039974997 V | Fail at (−860, −860, +860) W |

To reproduce from the repository root, run

~~~sh
python3 projects/grid-envelopes/verify.py --box -860 860 --rho 0
python3 projects/grid-envelopes/verify.py --box -860 860 --rho 1
python3 projects/grid-envelopes/angle_check.py
~~~

**Signed test, now [reproduced](POWEROPTLAB.md#signed-circuit).** For one deterministic snapshot, put a fixed constant-power demand $L$ and a [unity-power-factor export port](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/src/problems/operating_envelope.jl#L2826-L2847) of capacity $2L$ across the same phase and neutral on each phase. No adjustable controls are needed. Net power $P_i=2L f_i-L$ spans the full signed interval as each fraction varies from 0 to 1. Try $L=860$ W and fractions $(0,0,1)$ first. Keep the source grounded. Use [`vpn_min` and `vpn_max`](https://github.com/frederikgeth/BMOPFTools.jl/blob/d621aad06337355e0d216eb4fc52cef593d7503c/ext/BMOPFOpfExt/bus.jl#L131-L154) for 200–260 V phase-to-neutral limits. The original [`v_min` and `v_max`](https://github.com/frederikgeth/BMOPFTools.jl/blob/d621aad06337355e0d216eb4fc52cef593d7503c/docs/src/spec/bus.md#L40-L47) reference ground. For both groundings omit the imbalance constraint during replay, then evaluate [absolute negative sequence](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/src/problems/operating_envelope.jl#L2990-L3007) against 1 V from the returned phasors. This tests the physical values even when enforcing the limit would leave no feasible witness.

## R2 · A rounded source changes the verdict

The [DSS-Extensions replay](DSS.md) confirmed the grounding result and exposed a second source-angle discrepancy.

Keep R1's moving neutral and exact sequence weights. Change only the two nonzero source angles to the [fixture's decimal inputs](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/scripts/cases/doe_range_benchmark.jl#L26-L32), interpreted as exact radians. At $(+L,-L,-L)$ with $L=856.60045$ W, the [rational check](angle_check.py) encloses the difference from the 1 V limit.

| Source angles | $N-1$ V, expressed in picovolts |
|---|---:|
| $0,\pm 2\pi/3$ | [−283, −282] |
| $0,\pm 2.0943951024$ | [+615, +616] |

One violating triple rules out the rounded-source box. The [original lower-box certificate](results.txt) still applies to its exact source. This is a test of input precision. The enclosure alone predicts neither the [floating-point implementation's](https://github.com/frederikgeth/BMOPFTools.jl/blob/d621aad06337355e0d216eb4fc52cef593d7503c/ext/BMOPFOpfExt/source.jl#L69-L88) status nor a measurable field effect.

**Why the enclosure works.** Use the R1 §2 map in volts, centered on the actual source phasors. All three have magnitude $s$. For $d=0.07s$, the image radius is at most $4rL/(s-d)<d$ and the contraction factor is at most $\alpha=4rL/(s-d)^2<1$. Any root meeting the 200 V floor is within $4rL/200<d$ of the source. No corner theorem is needed.

For a trial vector $(a,x-iy,x+iy)$ from fixed-point iteration, the trial imbalance is $|a-x-\sqrt3y|/3$. The checker bounds each complex residual by the sum of absolute real and imaginary errors. Divide the largest by $1-\alpha$ to bound voltage error and hence imbalance error. The code checks the square-root bracket by squaring and bounds each degree-32 trigonometric Taylor remainder by $3^{33}/33!$. It includes these errors before rounding outwards.
