# Continue the grid study

[R1](THEOREM.md) and its [signed-cap derivation](SIGNED.md) cover a symmetric synthetic circuit. [R10](FRONTIER.md) reduces any common interval on this circuit to one worst corner. [R2](COMPARISON.md) separates source rounding from a change of neutral grounding. The [numerical replay](neutral.py) reproduced the 1,300 W witness with a different formulation. All checks so far are AI-assisted. No field user has been identified.

## Best next question

[DSS-Extensions](DSS.md) reproduced the ±860 W grounding change, ±850 W resistance change and 1,300 W violation. Its native degree conversion broke rotation symmetry near the threshold. Julia remains untested. Follow the [pinned fixture and adaptation instructions](COMPARISON.md) if testing that implementation.

**Can a competing method certify the full signed box?** Compare a continuous verification method with explicit neutral, exact source angles, voltage constraints and admissible branch as in the [specification](THEOREM.md). Require a certificate at ±856.60045 W and a witness at ±856.60046 W. Finite dispatches and local solve failures leave questions of coverage and existence open. Check open-circuit source symmetry first. For an asymmetric case, fix the low endpoint at −1,300 W and distinguish highs of 384.205611 and 384.205612 W.

## Independent questions

- **Mathematics.** [R5](UNEQUAL.md) now covers unequal phase resistances with a fixed neutral resistance. Challenge its transfer derivative and singleton ordering. A competing method should reproduce the ±850 W reversal at fixed mean and the lower-end certificate for ±846.88886 W. The existing [R1 timing shortcut](../grid-computation/) cannot be assumed for a fixed unequal triple.
- **Application.** [R12 and R13](EUROPEAN.md) settle two voltage tests on the IEEE European LV peak profile and show how changing one customer's power factor can break grouping. Reconstruct the [binding rows](EU_PROOF.md) independently. Then use measured customer-specific power factors or allow independent reactive choices. Check whether the same pattern still decides feasibility. Keep unknown signs explicit. For [R8](ALLOCATION.md), look for a matched feeder and customer forecasts before inferring anything about the pilot.

## How to preserve a result

- The [overview](README.md) states what a user of the benchmark can rely on. Keep this file short enough for a new session to select a task. [THEOREM.md](THEOREM.md) owns mathematical assumptions. [cases.csv](cases.csv) owns the small set of reference inputs. [results.txt](results.txt) must match the default checker output.
- Keep exploratory calculations in the session's workspace. Retain a proposed new result only when someone else can inspect the assumptions, method and decisive evidence. Use a distinct result ID for a different physical model. A correction to R1 should name the affected claims and keep an explanation of the change.
- If a proof step fails, mark dependent verdicts as disputed in the overview and [global record](../GLOBAL.md). A passing script cannot rescue a broken theorem. If only the implementation fails, preserve the mathematical distinction and add one minimal regression case.
- At handoff, update the question above and the global record with the result, reviewer type, uncertainty and next unblocked step. If work stops early, record the last verified step. No session should need the prior conversation to recover it.
