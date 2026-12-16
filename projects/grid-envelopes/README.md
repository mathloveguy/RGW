# How much power can three homes exchange independently?

[Portfolio](../GLOBAL.md) · [Derivation](THEOREM.md) · [Signed cap](SIGNED.md) · [Asymmetric limits](FRONTIER.md) · [Tool comparison](COMPARISON.md) · [IEEE feeder](EUROPEAN.md) · [Next research task](NEXT.md)

**The practical question.** Suppose three households on different phases can each send electricity from rooftop solar or draw electricity to charge a battery. A study checks them all exporting. Another checks them all consuming. Is the whole range covered?

**No.** In this synthetic circuit both separate tests pass at 1,300 W per household. When two draw 1,300 W and the third exports 1,300 W, the imbalance reaches approximately 1.52347 V. The stipulated limit is 1 V. This gives developers a small example that can expose an overly broad claim about grid flexibility.

| Independent range per household | Largest imbalance | Verdict within this model |
|---|---:|---|
| From zero to 1,300 W exported | 0.73936 V | Meets the limit |
| From zero to 1,300 W imported | 0.77630 V | Meets the limit |
| Up to 1,300 W in either direction | 1.52347 V | Violates the limit |

Positive power means export. Each household chooses its value independently. A shared neutral couples their voltages. Here the source is balanced at 230 V, each phase and the common neutral have resistance 0.4 Ω, and phase voltage must remain within 200–260 V. There is one customer per phase, no reactive power and no other load.

## Result R1

We derived a condition under which the largest imbalance across every combination occurs at a corner of the power range. The proof covers a family of source voltages and neutral resistances. Under the parameters above, the maximum common cap for each of the three use cases is as follows.

| Allowed choices | Maximum independent cap per household | Limiting combination |
|---|---:|---|
| Export only | 1,770 W exactly | One exports, two idle |
| Import only | Between 1,660.80712 and 1,660.80713 W | Two import, one idle |
| Either direction | Between 856.600450240132 and 856.600450240133 W | Two import and one exports |

The first two have [closed-form answers](THEOREM.md). A [quartic equation](SIGNED.md) now gives the exact signed threshold. For equal resistances and a moving neutral, two imports and one export always give the largest imbalance on the symmetric cube in the proof domain. With a fixed neutral the opposite pattern ties. The extra digits let another implementation detect small discrepancies. **These are artificial test inputs. No operating limits or emissions savings are claimed for a real network.**

**R10 · Unequal import and export limits.** The [general rule](FRONTIER.md) covers any common interval in the proof domain. Test one household at the high endpoint and two at the low endpoint. For example, if every household can import 1,300 W, each can independently export up to about 384.21 W. The assumptions on equal resistances and source symmetry matter.

**R16 · Line reactance and the return path.** Real lines have reactance, and the shared return path can differ from the phases. On any symmetric line whose return coupling is no larger than the phase impedance, the corner argument still holds. [One export](PHASE_ORDER.md) sets the export limit for every return angle. Two imports set the import limit while the return path's X/R stays at or below 20.77 at 230 V, and one export with two imports sets the [signed cap](SIGNED_RETURN.md) when the return resistance is positive and its X/R is below 613 ([SIGNED_NEUTRAL](SIGNED_NEUTRAL.md)), with an explicit fourth-order rule deciding almost all of the narrow band above that. A highly reactive return path reverses the import pattern: with X/R = 30 on phases and return, [one import is worst](REACTANCE.md), and R1's export formula with $r$ replaced by $|Z|$ is too generous. The [general derivation](RETURN_PATH.md) has the details. The corner argument and the one-export result also hold when the return coupling is up to twice the phase impedance, as with a [reduced neutral](REDUCED_NEUTRAL.md); two imports then set the import limit while the return path's X/R is at most 14.05 at 230 V, and the signed-cap result holds while it is below 350. Up to four times the phase impedance, a box of powers is feasible exactly when its corners pass the neutral test, and the voltage band never binds there; at five times a single operating point can pass the neutral test and still exceed 260 V ([heavy return couplings](HEAVY_RETURN.md)). On standard low-voltage cables, aerial bundled cables and open-wire lines, Carson's equations with IEC conductor data give a return X/R of at most about 5 ([real return paths](RETURN_XR.md)), well inside the proved range, so the reactive return paths that reverse the import pattern need an essentially lossless return. All of this assumes a symmetric (transposed) line. Four-core cables, four-core aerial bundles and open-wire lines are not transposed, and their asymmetry acts at first order: the transposed model never understates the limit to first order, it overstates it by 2–52% on sampled real geometries, and the same phases usually bind for exports and imports instead of one export and two imports; on a certified Cu 4 × 300 mm² cable the transposed export limit is more than 1.5 times the true one ([untransposed lines](UNTRANSPOSED.md)). The corner argument itself does not need the symmetry: explicit conditions on the impedance matrix, which hold for real lines whose return coupling is below about 3.4 times the phase impedance, put the worst point of every box at a corner, and bounds on each corner's limit from both sides then show which phases bind; six certified lines are overstated by the transposed model by 10–60% ([corner reduction for untransposed lines](UNTRANSPOSED_CORNERS.md)). On the IEEE European LV feeder, whose sequence line data describe transposed lines, every return path is close to resistive (X/R ≤ 0.0146), so R1's patterns hold at [all 905 buses](EU_RETURN.md). These are AI proofs with exact-constant checkers and no separate review yet.

## Reproduce the comparison

From the repository root, use Python 3.10 or newer. No external packages, data, solver or network connection are required.

~~~sh
python3 projects/grid-envelopes/verify.py
python3 projects/grid-envelopes/verify.py --box -1300 1300
python3 projects/grid-envelopes/signed.py
python3 projects/grid-envelopes/signed_cas.py
uv run --with z3-solver python3 projects/grid-envelopes/signed_z3.py
python3 projects/grid-envelopes/frontier.py
python3 projects/grid-envelopes/neutral.py
python3 projects/grid-envelopes/bnb_caps.py
python3 projects/grid-envelopes/reactance.py
python3 projects/grid-envelopes/return_path.py
python3 projects/grid-envelopes/signed_return.py
python3 projects/grid-envelopes/phase_order.py
python3 projects/grid-envelopes/reduced_neutral.py
python3 projects/grid-envelopes/signed_neutral.py
python3 projects/grid-envelopes/eu_return.py European_LV_Test_Feeder_v2.zip
~~~

[Inputs](cases.csv) · [Recorded output](results.txt). The default command checks the scalar inequalities and computes conservative bounds for all supplied cases. It exits with an error on a changed expected verdict. Choose a common range with `--box LOW HIGH`. Use `--help` for the source, resistance, neutral ratio and voltage imbalance limit. Values outside the proof domain are rejected.

- **CERTIFIED** means all points in the specified range meet the two model constraints, conditional on the proof.
- **VIOLATION** gives a particular combination that violates the limit. A uniqueness argument in the proof excludes a second acceptable solution at that point.
- **UNRESOLVED** means the enclosure straddles the limit. At exactly 1,770 W the analytical proof settles equality while finite precision in the checker leaves it undecided. This is an intentional test of how the tool reports uncertainty.

The signed-cap script bisects the polynomial with rational numbers and checks the printed endpoints using the original verifier. [`signed_cas.py`](signed_cas.py) re-derives that polynomial with SymPy's Gröbner bases and isolates the same root exactly, and [`signed_z3.py`](signed_z3.py) checks 25 real-algebraic lemmas from R1, R5, R10 and the signed cap (including §3's separate strict convexity) in Z3's exact `QF_NRA` solver in under half a second. For an independent numerical check, [neutral.py](neutral.py) fixes the source ground and solves for the receiving neutral voltage $n$. For each phase with source $E$, set $D=E-n$. The high-voltage phase-to-neutral solution is $V=D(1+\sqrt{1+4rP/|D|^2})/2$. A two-real-variable Newton solve balances the neutral current, then conductor drops give a separate power and current check. [bnb_caps.py](bnb_caps.py) takes a third route, without the corner arguments: interval branch and bound over continuous powers, and resistances for R5. It certifies the R1, R5 and R10 caps, and R1's cap across source voltage, resistance and neutral ratio, and finds a violation just above each in about 50 seconds ([method](SIGNED.md#continuous-check-by-branch-and-bound)).

At (−1,300, −1,300, +1,300) W the neutral is $2.21786-3.84144i$ V. The script prints all phasors. Maximum complex power error was below $10^{-8}$ VA and neutral current mismatch below $10^{-10}$ A. The resulting 1.5234702146654 V falls inside the rational interval. This floating-point calculation tests the witness only.

## Where this fits

[SA Power Networks](https://control.sapowernetworks.com.au/industry/flexible-exports/) describes an actual use of flexible solar exports. [Research on robust envelopes](https://arxiv.org/abs/2404.03355) addresses the wider problem. [PowerOptLab.jl](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/docs/src/problems/doe_quantification_review.md#L125-L132) explicitly identifies the gap between sampling and a guarantee covering every combination.

The starting point was its [fixed-neutral analytical example](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/docs/src/tutorials/doe_analytic_reference.md). We used exact 120° source angles and added a variable shared return path. We examined public documentation and wrote our own model and checker. We did not run the upstream Julia solver or obtain a request from its authors.

**R2 · Comparing implementations.** The [source review and angle check](COMPARISON.md) found that the upstream decimal angles can reverse a verdict within a billionth of a volt. For a more stable test use ±860 W. Holding all other assumptions fixed, grounding the receiving neutral passes and letting it move fails. A [DSS-Extensions replay](DSS.md) confirmed the grounding change. Its degree conversion also broke rotation symmetry in a near-limit test. The reviewed scenario checks alone leave the continuous signed range undecided.

**R5 · Unequal phases.** At ±850 W, replacing three 0.40 Ω phase resistances with 0.38, 0.40 and 0.42 Ω keeps their mean but changes a pass into a failure. The [continuous resistance analysis](UNEQUAL.md) gives a cap of about 846.89 W when that mean is fixed and 816.07 W when each phase can vary independently across the same range. The neutral stays at 0.40 Ω in both tests.

**R7 · Two customers on one phase.** A [two-section feeder](GROUPS.md) passes even if each phase uses any common fraction of its import allowance. Two customers on the same phase can still violate the voltage floor by choosing different fractions. Their locations give them opposite effects on the critical voltage.

**R12 · A 55-customer benchmark.** On the [IEEE European LV feeder](EUROPEAN.md), seven on/off phase patterns decide both tested voltage bands for independent imports up to 2.20 times the peak profile. A reactive-power difference in the packaged loads raises the feasible multiplier about 6.6% for one band and lowers it about 10.3% for the other. All-on tests miss both reversals.

**R13 · One changed power factor.** Set LOAD29 alone to 0.80 lagging. At 1.515 times the peak profile, every common fraction per phase passes. Full use by B and LOAD29 alone fails. A [derivative bound](EU_PROOF.md) shows that this dispatch decides the 0.95–1.10 pu test through a multiplier of 1.527.

**R15 · Independent reactive choices, measured loads, sensitivity screens, nonlinear ZIP certificates and Volt-VAR.** If each customer may also pick its power factor from 0.95 lagging to unity, [phase A lagging with B at unity](EUROPEAN.md#r15--what-if-customers-also-choose-reactive-power) pushes 604C above 1.10 pu from 1.956 times the peak profile. R12's seven fixed-ratio patterns pass up to 2.180 in the 0.90–1.10 pu band. Allowing 0.95 leading lowers the failure to 1.548. An [interval proof](EU_PROOF.md#5-r15--independent-reactive-ratios) (independently AI-audited on 15 December 2026 alongside the circuit model against IEEE's GridLAB-D snapshot) shows that up to 2.00 times the peak, or 1.60 with leading allowed, one phase pattern with endpoint ratios decides each band. The 0.95–1.10 pu band is unchanged. With uniform [constant-current or constant-impedance loads](EUROPEAN.md#voltage-dependent-loads), separate exponents and four synthetic non-convex mixes, one pattern per band still decides, though A lagging with B leading takes over the 0.95–1.10 pu band when leading is allowed. With [published measured residential ZIP models and customer power factors](EUROPEAN.md#measured-residential-zip-and-customer-power-factors), however, phase patterns fail: Hajagos & Danai's ASHP Heater breaks all 26 R15 patterns and common phase fractions even at uniform 0.95 rated PF (`B + LOAD1 + LOAD3`), uniform measured PFs of 0.80–0.868 break the seven R12 patterns by 0.24–1.64%, and heterogeneous residential equipment mixes break both seven patterns (16/16) and common phase fractions (15/16) by up to 1.84% on 0.95–1.10 pu and 4.99% on 0.90–1.10 pu (high at 604C). Grouping customers by [operating-point voltage sensitivity](EUROPEAN.md#sensitivity-grouped-screens-and-continuous-certificates) (`eu_screen.py`) recovers a compact exact screen: 6–8 unique patterns match adversarial search on 17/17 measured cases, and generalized scaled-integer interval proofs continuously certify all eight heterogeneous constant-power brackets (1 pattern in 6/8 cases, 1-coordinate split in 2/8). [`eu_nonlinear_cert.py`](eu_nonlinear_cert.py) audits `eu_screen.py`'s primitives to 50 digits (0 violations across 25,000 reciprocal checks and 2.99M analytic Jacobian entries, plus 29,000 50-digit checks on its own fused solver and bus-subdivision primitives) and uses preconditioned Picard + fused Perron-Frobenius Krawczyk/Rump `verifylss_fused` to continuously certify **all 10/10 measured residential ZIP cases over $[0, 1]^{55}$ across both 0.95–1.10 pu and 0.90–1.10 pu** (all five models — Bokhari Summer A–F, OCHRE 101–103, and Hajagos ASHP — on the unpartitioned $[0, 1]^{55}$ root cube, each within 0.0005 of a 40-digit fail witness). Re-testing on an explicit European [EN 50160 (207–253 V) base](EUROPEAN.md#european-en-50160-230-v--10-tap-settings-and-volt-var-controls) shows the IEEE default 252.19 V tap already exceeds 253 V at unscaled peak (`lam = 0.173`), dropping the tap from 240.18 V to 230.00 V trades 31% of import headroom for 79% more unity-PF export capacity, and continuous autonomous EN 50549 / IEEE 1547 Cat B Volt-VAR breaks both phase patterns and common phase fractions even on 55 identical symmetric PV inverters at 240.18 V (`A + 11 B homes` reaches 253.172 V at 2.0300 kW/cust, −1.37% cap, verified to 40 digits; **globally certified over all $[0, 1]^{55}$ and all 2,718 bus-phases to 0.1 W at `[2.0022, 2.0023]` kW/cust** in 31 faces and 0 splits, collapsing 55 → 0 free coordinates in 8 pure Lebourg Clarke face steps to prove `A + 11 B homes` is the exact unique global maximizer), while at **235.75 V (+2.5% tap)** a Lagrangian-dual electrical-distance weighted-slab octree globally certifies **`[2.6260, 2.6262]` kW/cust** across all $[0, 1]^{55}$ and all 2,718 bus-phases (488 leaves, 1 Lebourg leaf, outward ceiling `252.999308 V`), proving `A-only` attains the true global continuous limit despite a non-convex local-search trap.

**R8 · Allocating 10 kW.** With three published forecasts and a [synthetic local constraint](ALLOCATION.md), shifting 80 W of allowance between customers keeps the total while covering every independent export. The worked example comes from Project Symphony. Its actual feeder was not modeled here.

A useful outcome would be a developer discovering an incorrect guarantee before a planning tool is used, or an engineer identifying a less restrictive option worth studying. Either would still require engineering review. To establish an emissions effect we would have to trace a changed decision to actual energy delivered, the generation it displaced and any offsetting effects.

**Review status.** The individual notes distinguish author checks from separate AI review. R1, R5, R10, R12, R13 and R15 have separate AI reviews, Z3 `QF_NRA` checks of the R1/R5/R10 real-algebraic steps, and solver comparisons (including IEEE's GridLAB-D peak snapshot to 0.000034 V). Human expert validation, novelty, applicability to operating networks and external use remain open.
