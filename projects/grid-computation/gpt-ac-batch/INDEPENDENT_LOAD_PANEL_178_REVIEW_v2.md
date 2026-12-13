# Independent review of the complete independent-demand panel

## Finding

**PASS.** I found no blocking defect in the frozen generic 177-case wrapper or the new integrated 178-case wrapper. A complete fresh replay in this review's own directory accepts all 178 cases, and every case's mathematical fingerprint agrees with its frozen predecessor. Independent exact source, graph, control, domain, margin and binding checks agree with the reported result.

This is an integration review. The unchanged 100-parameter affine equation kernel was independently reviewed by `grid_validation/independent_demand_review/affine_review/`; the signed generator-output successor was independently reviewed in `grid_theory/independent_generator_v2_review/`. This review checks the new generic wrapper and the assembly of the complete scenario panel rather than treating the author's equation kernel as independently re-derived here.

Reviewed anchors:

| Artifact | SHA256 |
|---|---|
| Frozen 177-case manifest | `31b5fe8b310ed98285eefa24c04b09588e0ae7097c5488a5db12d76f04a22b9f` |
| Integrated execution manifest | `b910ae6daac1117310b076e46ba881225d9221e3b4cd93e6aec54ca1ba1d931d` |
| Integrated wrapper | `6533313dc49575f4c51ef602e62b7319785afc1b7a5a45cc36034b9474a422a6` |
| Author's final integrated packet manifest | `328851cc481ae2ca97e28ea664cda7f2e9cc82fea0961fbb8ff3148649a9d582` |
| This review's fresh 178-case result | `2693154d9b7ff949f1fa7506ed0d4986442a73b1b5c075fddb689920d9993c2b` |

All author files remain unchanged. The review manifest accompanying this note binds the review scripts, checks and fresh proof outputs.

## Exact claim that the integration supports

Let the scenario set contain the original base topology and each of its 177 single-branch removals that leave the original graph connected. For each scenario, use its separately declared fixed non-slack active-generation setpoints and PV/slack voltage setpoints. The slack generator's actual active output is recovered from network balance; its nominal control-file PG entry is not an extra enforced active-balance constraint.

For every scenario in that set, every added constant-active, zero-reactive injection

\[
0\leq u\leq20\ \mathrm{MW}
\]

at bus 78, and every independent vector of 99 relative load deviations

\[
\delta\in[-1/1000,1/1000]^{99},
\qquad
P_{d,i}(\delta_i)=(1+\delta_i)P_{d,i}^{0},\quad
Q_{d,i}(\delta_i)=(1+\delta_i)Q_{d,i}^{0},
\]

there is a static AC solution in that scenario's certified affine tube. The solution is unique within the tube at the fixed parameter vector. Its generator active/reactive outputs, voltage magnitudes and original branch angle/apparent-power constraints satisfy all declared source bounds. The load at each bus retains its own original P/Q ratio; different buses vary independently. The extra bus-78 injection is not multiplied by its local load deviation.

The repaired physical source is shared across scenarios before applying the declared outage:

| Source entry, zero-based row | Original | Repaired |
|---|---:|---:|
| Generator row 34, bus 76, Qmax | 23 MVAr | 33 MVAr |
| Branch row 20, bus 15–17, RATE_A | 151 MVA | 205.8 MVA |
| Branch row 21, bus 16–17, RATE_A | 158 MVA | 163.4 MVA |

The two rating increments sum exactly to `301/5 = 60.2 MVA`. All other original numeric source entries remain equal. All original RATE_A values are strictly positive, so no zero/unbounded-rating convention is converted into a new finite constraint.

The 177 newly certified cases preserve their prior scenario-specific numeric control records. Outage 7 uses the separately declared change at generator row 42/bus 92:

`VG: 1.04891388127078 → 1.04841388127078 pu`, exactly `−1/2000 pu`.

There is no claim of one common PG/VG policy across all scenarios. The proof does not cover a transition between policies or topologies, dynamic stability, equipment realizability, an optimal repair or a measured emissions reduction. The excluded islanding branch rows are exactly `[6, 8, 112, 132, 133, 175, 176, 182, 183]`; consequently this is not a complete operational N−1-security claim.

### Nonblocking wording clarification

Some inherited scope strings call the interval `[-.001,.001]` the interval of “load multipliers.” In the checked equations it is the interval of **relative deviations**. The actual load multipliers lie in `[.999,1.001]`. The domain parser, source columns, direct generator-load recovery and exact source audit agree on this meaning. The frozen predecessor strings have not been edited; reader-facing reporting should use the equations above.

## Independent checks

`contracts.py` contains a separate literal numeric parser using exact rational arithmetic and an independently written connectivity traversal. It does not call the author's source-table parser or connectivity routine. It reconstructs all 186 original online branch removals, finds 177 connected cases and the nine exclusions, and compares the full numeric source tables.

`audit_panel.py` checks the frozen 177-case packet, its original policy provenance, all case/result records and each serialized outward inequality. It hashes all 2,136 frozen members before and after the audit. Its source comparison count is 862,167, including one baseMVA comparison per case; the author's 861,990 count omits those 177 scalar base comparisons. The difference is counting convention, not a source discrepancy.

`audit_integration.py` checks the complete fresh 178-case result independently of the wrapper's aggregate flags. It reconstructs source and domain contracts, verifies each inner consumed input hash against the outer snapshot, recomputes each canonical mathematical fingerprint, and checks the original and newly replayed proof records. Its exact audit totals are:

| Check | Count |
|---|---:|
| Exact source values, including baseMVA | 867,038 |
| Generator policy records | 9,612 |
| Consumed source/control/candidate/domain hashes | 712 |
| Equation rows with positive self-map margin and contraction below one | 32,218 |
| Voltage-bound records | 21,004 |
| Generator-bound records | 9,612 |
| Online branch-bound records | 32,931 |
| Accepted scenarios | 178 |

The code reads outward lower/upper interval strings when checking margins, rather than treating approximate displayed midpoints as proofs. Every new signed generator bound passes independently in this full fixture. Nine old complete generator enclosures are inconclusive; none is required for acceptance because the corresponding complete new enclosure passes. The logical OR is between two complete bounds for a generator, so it does not combine incompatible fragments of different bounds.

The review's own full replay completed in about 208 seconds on one assigned CPU with numerical thread counts constrained to one. This is a reproducibility observation, not a comparative performance benchmark. The fresh result and every per-case proof are retained in `full178_replay/`.

The final author's integrated freeze contains 185 members; their sizes and hashes also match its stated manifest. The separately frozen generic177 mathematical dependencies and the reviewed outage7 dependencies are all retained. Omitting the numerical proposer from the runtime dependency set is appropriate: no proposer or optimizer is imported or executed by this replay, and every stored candidate is rechecked as an untrusted proposal.

## Snapshot and rejection tests

The new integration captures the execution manifest, original source, predecessor manifest, all per-case input bytes, the original outage7 control file and all declared implementation files before performing inner proofs. It parses its contracts from those captured bytes. Each leaf parses its own captured data; the outer wrapper then explicitly requires the leaf's reported consumed hashes to equal the outer capture. Final byte comparisons detect persistent changes. This closes the nested input-window gap relevant to a long panel replay.

`guard_audit.py` runs 21 focused checks both normally and under `python -O`. All reject as intended. The tests cover missing, duplicated and reordered cases; altered exclusions, labels, engines and inherited pins; missing kernel dependencies; absolute/traversing paths; undeclared source changes; a smaller uncertainty box; the wrong injection bus; a missing load axis; forged counters; and a false expected mathematical fingerprint.

Two tests in each execution mode exercise an actual successful inner A→B→A consumption window, not a fabricated result. Each test redirects only the first case's candidate or domain to a private byte-identical copy. After the outer captures A, the test changes that private copy to B, runs the real inner verifier, and restores A before the outer continues. In the candidate test B increases one radius by one binary64 step; in the domain test B is a semantically identical JSON serialization. In both cases the inner proof actually accepts B. The outer rejects with `Inner verifier consumed a different snapshot`. No author input is modified by these tests.

The fresh mathematical-fingerprint rejection is also exercised after a real successful first-case proof. The normal and optimized-mode evidence is in `GUARDS_normal.json` and `GUARDS_optimized.json`.

## Reproduction and review limits

From the shared project parent directory, the independent contract audits can be run as:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 7 python -m rgw_execution.grid_theory.independent_panel_review.audit_panel
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 7 python -m rgw_execution.grid_theory.independent_panel_review.audit_integration
```

The fresh replay uses the frozen integrated wrapper with the execution manifest SHA shown above and a new output directory. The guard script requires a fresh private fixture directory and refuses to overwrite previous evidence. Its normal and optimized executions are already preserved.

One review-harness compatibility adjustment was needed: the independently audited outage7 wrapper labels its complete-generator acceptance fields `old_complete_generator_bound_pass` and `new_complete_generator_bound_pass`, while the generic177 wrapper uses shorter names. The first integration audit stopped at that `KeyError`; the checker was then given the explicit per-engine field names, and the complete audit passed. No author code, candidate, domain, bound or acceptance result changed.

The trusted mathematical scope remains the previously reviewed exact-source arithmetic and fixed-point arguments, plus the integration logic reviewed here. Numerical samples or optimizer return codes play no part in this acceptance. The proof is for the pinned benchmark and declared ideal repair/control model; it is evidence for a reproducible certification method, not a statement that this design is deployable on a real grid without the additional engineering and operational work.
