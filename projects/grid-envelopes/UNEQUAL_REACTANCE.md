# R5 follow-up · Is the mean phase reactance enough?

**No. A check using the mean reactance allows too much power.** With phases at 0.08, 0.10 and 0.12 Ω it allows 831.2 W per phase. The true limit is 799.1 W, so it is 4.0% too generous.

With a fixed mean, one export and two imports stay worst up to a reactance/resistance ratio (X/R) of 1.5. The export now sits on the **middle** reactance. In [R5](UNEQUAL.md) it sat on the largest resistance.

**Model.** As in R5: 230 V, 0.40 Ω phases and neutral, ±850 or ±1864.7 W, 1 V imbalance limit. Reactances are X(1−e), X and X(1+e) in any order. The neutral has the mean X/R; a purely resistive neutral was also tried.

| Mean X/R | Limit too high at e = 5% | 20% | 50% |
|---|---:|---:|---:|
| 0.10 | 0.4% | 1.7% | 4.2% |
| 0.25 | 1.0% | 4.0% | 10.1% |
| 0.50 | 1.7% | 6.9% | 17.4% |
| 1.00 | 2.2% | 8.9% | 23.3% |

## Numerical evidence

- **Pattern.** The highest reactance is on the phase 120° behind the export. This held in all 12,000 cases (X/R 0.05–1.5, spreads 1–100%).
- **Break, fixed mean.** One import first wins near X/R 2.25 (resistive neutral: 1.75). At X/R 3 it wins at spreads of 15% and 50%, though not at 100%.
- **Break, independent reactances.** At X/R 1, one import wins from a 45% spread (resistive neutral: 55%). Up to X/R 0.57, no spread tested broke the pattern.
- **Using the highest reactance everywhere is also unsafe.** At X/R 0.25 and 20%, it allows 820.7 W against a true 794.8 W.
- **Resistance versus reactance.** A ±0.02 Ω spread raises the worst imbalance by 1.15% in resistance and 4.05% in reactance (mean 0.10 Ω). Together they give 5.63%, with the export on the highest resistance and middle reactance.
- **Phase order matters.** Reversing 0.08/0.10/0.12 Ω changes 1.064 V to 1.046 V. The mean predicts 1.023 V.

## Derivation (small-power limit only)

Let k be mean X/R and d = ek. Squared imbalance is proportional to (2 + √3d)² + 4k² with the export on the middle reactance, and (2 + √3d/2)² + (2k + d/2)² on the highest. The middle wins while the **lowest reactance is below √3 × resistance**. For small spreads the limit is too high by about 0.87ek/(1 + k²). Export and import tie here; the next order favours export for k ≤ 1.

## Checks and limits

The script reproduces R5's 1.00369573 V and 846.8889 W. A second solver agrees on three cases. None of 1.38 million random interior points beat the corners. This is not a proof. It is an AI check without independent review, on a synthetic circuit without coupling between conductors. Real cables have coupling, and [published matrices](CABLE_MATRICES.md) already show larger errors from averaging.

**Follow-up:** [the same mixed test on those matrices](CABLE_MIXED.md) finds averaging 2–20% too generous for four-core cables. **Next step:** expert review, or a proof for the pattern below X/R 1.5.

Run `python3 projects/grid-envelopes/unequal_reactance.py` (needs numpy, about 10 seconds).

**Second check, 25 December 2026.** Another AI session wrote a separate solver, which finds each phase voltage from a quadratic and iterates only on the neutral current. It gave 799.06 W, 831.23 W and 820.75 W at X/R 0.25 and 20%, 23.3% at X/R 1 and 50%, and R5's 1.003696 V. It did not repeat the 12,000-case scan or the independent-reactance break. This is not expert review.
