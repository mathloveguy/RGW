# Second check on falsified reports: the formulas hold, but the fixed fine leaves a gap below 0.5 million yuan

25 December 2026. Second AI check of the section on falsified reports, without independent review.

Section: [ALLOCATION_RULES.md](ALLOCATION_RULES.md). [Script](allocation_rules.py) rerun after edits.

## Derivations

- **Basic.** a=αρp, m=μρp. dW/dρ = p[αD − μL − (α+μ)ρp]. W is concave, so clamping is right. If hiding costs are transfers, ρ* = (D − kL)/p.
- **With fines.** m = μθρp when θ > 0, otherwise 0. dW/dρ = αp[D − kθL − (1+kθ²)ρp], concave. When θ ≤ 0, ρ* = D/p, so a full reward needs D ≥ p.
- **General costs.** C′(a) = ρp and h′(m) = θρp give (D−ρp)a′ = (L+θρp)m′, so ρ* = (D−κL)/((1+κθ)p), κ=m′/a′. Necessary, not sufficient. With a=ρ², m=0.3√ρ, D=L=p=θ=1, it holds at 0.25 and 0.81, yet the best reward is 0.

## Verdicts

| Claim | Verdict |
|---|---|
| Three formulas; 0.74, 0.6, 0.82, 0.85, 2.0 | **CONFIRMED** |
| One in six, one in eleven | **CONFIRMED** if a caught plant loses the gain once. If correction and confiscation both take it: one in seven, one in twelve; 2.0 becomes 2.7 |
| Full reward best past the threshold | **INCOMPLETE**: needs D ≥ p |
| Cheating and cuts shrink in proportion | **CONFIRMED** for quadratic costs only |
| L = D "kindest" to a weak reward | **WRONG**: L can exceed D |
| Fixed fine "covers only small cases" | **MISLEADING**: at a 0.15 reward it reaches 33,000–56,000 tonnes. Just under 0.5 million of gain the minimum fine equals the gain: threshold one in two |
| 1.5–2.9% | **CONFIRMED** if only the fine uses the full price |
| Article 22 | **CONFIRMED**. Allowance cuts apply only to plants that refuse to correct |
| Becker 1968 | Fair for expected fine against gain; not reread |

## Strongest remaining objection

**The thresholds rest on an undefined word.** If "illegal gains" excludes purchases avoided, or nothing was gained before discovery, a large case may face only 0.5–2 million yuan, and the threshold rises with its size.

If detection rises with the amount hidden, small amounts can pay; if hiding also costs no effort, the amount hidden does not depend on ρ. Unpaid fines, or a verifier who depends on the plant, lower the effective f or q.
