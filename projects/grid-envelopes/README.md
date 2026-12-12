# How much power can three homes exchange independently?

[Portfolio](../GLOBAL.md) · [Derivation](THEOREM.md) · [Reproduction](verify.py) · [Next research task](NEXT.md)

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
| Either direction | Between 856.60045 and 856.60046 W | Two import and one exports at the upper test point |

The first two have [closed-form answers](THEOREM.md). The third is bracketed by certified enclosures. The extra digits let another implementation detect small discrepancies. **These are artificial test inputs. No operating limits or emissions savings are claimed for a real network.**

## Reproduce the comparison

From the repository root, use Python 3.10 or newer. No external packages, data, solver or network connection are required.

~~~sh
python3 projects/grid-envelopes/verify.py
python3 projects/grid-envelopes/verify.py --box -1300 1300
~~~

[Inputs](cases.csv) · [Recorded output](results.txt). The default command checks the scalar inequalities and computes conservative bounds for all supplied cases. It exits with an error on a changed expected verdict. Choose a common range with `--box LOW HIGH`. Use `--help` for the source, resistance, neutral ratio and voltage imbalance limit. Values outside the proof domain are rejected.

- **CERTIFIED** means all points in the specified range meet the two model constraints, conditional on the proof.
- **VIOLATION** gives a particular combination that violates the limit. A uniqueness argument in the proof excludes a second acceptable solution at that point.
- **UNRESOLVED** means the enclosure straddles the limit. At exactly 1,770 W the analytical proof settles equality while finite precision in the checker leaves it undecided. This is an intentional test of how the tool reports uncertainty.

## Where this fits

[SA Power Networks](https://control.sapowernetworks.com.au/industry/flexible-exports/) describes an actual use of flexible solar exports. [Research on robust envelopes](https://arxiv.org/abs/2404.03355) addresses the wider problem. [PowerOptLab.jl](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/docs/src/problems/doe_quantification_review.md#L125-L132) explicitly identifies the gap between sampling and a guarantee covering every combination.

The starting point was its [fixed-neutral analytical example](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/docs/src/tutorials/doe_analytic_reference.md). We used exact 120° source angles and added a variable shared return path. We examined public documentation and wrote our own model and checker. We did not run the upstream Julia solver or obtain a request from its authors.

A useful outcome would be a developer discovering an incorrect guarantee before a planning tool is used, or an engineer identifying a less restrictive option worth studying. Either would still require engineering review. To establish an emissions effect we would have to trace a changed decision to actual energy delivered, the generation it displaced and any offsetting effects.

**Review status.** AI-assisted derivation and implementation, separate AI review of the mathematics, and reproducible arithmetic checks. Expert review, novelty, applicability to realistic networks and external use remain open.
