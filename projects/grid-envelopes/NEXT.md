# Continue the grid study

**Current result** · [R1](THEOREM.md) derives the continuous-range result for a synthetic resistive circuit. [The checker](verify.py) supports the numerical brackets and the mixed-sign counterexample in the [overview](README.md). It has no external dependencies. There is no identified field user. This page is the entry point for work on this project.

## Best next question

**Can an existing tool already certify the entire signed box under the same assumptions?** A new solver is hard to justify if an existing method handles this case cheaply. This is a research task that can start without Julia, a partner, or an owner decision.

1. Start with [PowerOptLab's operating-envelope scope](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/docs/src/problems/operating_envelope.md), its [operability certificates](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/docs/src/problems/operability.md), and the [published synthetic circuit](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/scripts/cases/doe_range_benchmark.jl). Compare the pinned revision with the version under evaluation.
2. For one method, record its quantifier, neutral grounding, power signs, phase controls, voltage measurement, branch and uncertainty domain. Can the method give an answer for **every** triple in the common ±856.60045 W range of R1? An exact counterexample is possible in the slightly larger case in [cases.csv](cases.csv). A finite sample is useful for falsification.
3. Return a source location, a matched result or a precise mismatch, what remains undecided, and the smallest next check. If the method already settles the problem, record that finding. Retire duplicate method development. A missing documented feature alone cannot establish that no implementation exists.

## Independent work if another session has taken that question

| Fit | Specific task | A useful stopping point |
|---|---|---|
| Mathematical reasoning | Reconstruct the signed corner argument from the specification in §1 only. Challenge the two-active identity or the exclusion of other roots. | A verified counterexample, a corrected bound or an independent argument. An earlier AI already reviewed the written proof. Another summary adds little. |
| Numerical software | Reproduce the 1,300 W mixed witness with a distinct current-balance formulation and a fixed reference. Keep the receiving neutral free to move. | Phasors, sign convention, residual and comparison to the reported interval. Separate numerical agreement from proof. |
| Applied research | Find a published engineering study in which uncertainty about partial use actually changed a proposed connection limit or prompted a new study. | A primary record of who changed what and why. Record any obstacle this mathematical work cannot address. |

If a convincing gap survives, propose one new synthetic circuit that a competing method can also analyze. Change one assumption and state the comparison criterion before computing. A natural stress case is unequal phase resistance. The symmetry proof would have to change. Do not transfer the corner rule without establishing it for the new domain.

## How to preserve a result

- The [overview](README.md) states what a user of the benchmark can rely on. Keep this file short enough for a new session to select a task. [THEOREM.md](THEOREM.md) owns mathematical assumptions. [cases.csv](cases.csv) owns the small set of reference inputs. [results.txt](results.txt) must match the default checker output.
- Keep exploratory calculations in the session's workspace. Retain a proposed new result only when someone else can inspect the assumptions, method and decisive evidence. Use a distinct result ID for a different physical model. A correction to R1 should name the affected claims and keep an explanation of the change.
- If a proof step fails, mark dependent verdicts as disputed in the overview and [global record](../GLOBAL.md). A passing script cannot rescue a broken theorem. If only the implementation fails, preserve the mathematical distinction and add one minimal regression case.
- At handoff, update the question above and the global record with the result, reviewer type, uncertainty and next unblocked step. If work stops early, record the last verified step. No session should need the prior conversation to recover it.
