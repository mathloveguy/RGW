# Second check of the limits on balanced rules: the formulas hold, but the main limit is an average over a deep cut, not a limit at the margin

25 December 2026. An AI check of the part of [one section](ALLOCATION_RULES.md#a-balance-value-computed-from-the-sectors-own-emissions-pays-a-large-plant-less) that starts at "How much can an exactly balanced rule leave a plant above half?", without independent expert review. Nothing has been sent. The checker had the note open and re-derived each step, so this is not a blind derivation.

| Claim | Verdict |
|---|---|
| A plant's gain from a cut is at most the others' allocations before it | Holds. Needs balance and non-negative allocations at both points, and the others' emissions unchanged. No smoothness needed |
| At most (1 − s)/s on a cut to zero, (1 − s)/(s f) on a cut of fraction f | Holds from equal intensity with zero positions. It binds only for f above (1 − s)/s |
| Reward lost and shortfall together at least (2s − 1)/s | **Holds only as an average over a cut to zero.** Corrected |
| If-and-only-if for fixed weights | Holds, including zero rewards, two plants (equal qρ) and a plant exactly at half |
| Best output-weighted average, min(1, 2(1 − s)) | Holds, and the stated rule reaches it |
| No equal positive reward with a plant above half | Holds for fixed weights |
| Condition with shortfalls | Holds, for rewards between 0 and 1 |
| Benchmark on the other plants' average | Holds. The 2–11% example is a mild one (below) |

## Derivations

- **Fixed weights.** The off-diagonal flows F_ji = M_ji q_i have row and column sums ρ_jq_j. Column j must fit in the other rows, which gives the inequality. The half-circle construction gives the converse. If all rewards are zero, M is the identity.
- **Best average.** Σρ_iq_i is at most twice the others' ρ_iq_i, so at most 2(1 − s)Q. In the rule that reaches it, the largest plant's weight on itself is (2s − 1)/s and its weight on each other plant is 1, so no allocation is negative at any emissions.
- **Shortfalls.** Row sums become (ρ_j − y_j)q_j and column sums stay ρ_jq_j. By max-flow min-cut, two or more columns together reach every row, so only single columns can fail. Column j fails exactly when (2ρ_j − y_j)q_j > Σρ_iq_i. The lead's argument is right.
- **Others' average.** That average differs from B by s_j(B − e_j)/(1 − s_j). Multiplying by q_j and adding gives the formula. Its sign is right: a large plant dirtier than average leaves the sector short.

## Corrected in the note

1. **The limit does not hold tonne by tonne.** Counterexample: outputs 6 and 4, A₁ = min(1.5E₂, E₁ + E₂), A₂ = the rest. It is balanced, never negative and gives zero positions at equal intensity. Plant 1 has 60% of output and keeps the whole price until it has cut two-thirds, then nothing. For the Chongqing plant's share the full price would last to a cut of 88–94%. The note now says "averaged over a cut to zero" in both places and gives this rule.
2. **"The limit rises by y"** is true for a cut to zero. On a cut of fraction f it rises by y/f. The note now says which.
3. **"The loss of half the price comes from"** became "would come from", since no rule for adipic acid has been published.
4. The entry under "How it was checked" now records this check.

One check was added to the [script](allocation_rules.py): the rule in item 1, for three sets of outputs. The unqualified sentence fails on it; the corrected one passes.

## Numbers recomputed

Share 51.5–53.1% (1,355 kt × 100.76% over 2,650 and 2,570 kt). (1 − s)/s = 0.882–0.941; on a 95% cut 0.929–0.990; 2(1 − s) = 0.938–0.970; (2s − 1)/s = 5.9–11.8%. Under the sector's average, 0.60–0.70, using the second plant's output from the script. The others'-average example gives 1.7% with one other plant and 11.3% with very many. All match the note.

## What the script tests

The sufficiency construction, the linear programming comparison and the adipic acid rule are real tests. The linear programming is skipped without a message if scipy is missing. The 500 "random rules" for necessity are built with equal row and column sums, so they obey the inequality by construction; necessity rests on the proof. The 2,000 non-linear rules never come near the limit (closest gap 0.05), so they did not show that it can be reached. The added rule does.

## Does the conclusion follow?

Yes, as corrected: the diluted half is a property of the sector's own average, and other rules avoid most or all of it. Four things the note does not say:

- **The others'-average benchmark can miss balance by far more than 2–11%, in the case that matters most.** If all plants start equal and a 52% plant then cuts 95%, the sector is left with a surplus of 8% of its remaining emissions (one other plant) to 51% (very many).
- **Under an exactly balanced rule, the others pay for a plant's cut.** Under the rule with the best average, a 95% cut by the largest plant takes 95% of every other plant's allowances. That invites objections, and gives a plant a reason to cut in order to raise its rivals' costs. The note assumes plants act alone and take the price as given.
- **If all plants are equally clean and cut by the same fraction, none gains anything** under a balanced rule with zero positions at equal intensity.
- **For a plant above half, the others' average rests on less than half of output,** possibly a few plants. A group must be left out as a whole, or it still dilutes its own reward.

## Earlier work

No search was made. These are from memory; Crossref confirmed the first three titles, and no text was read. Falkinger 1996 ([rewarding deviations from the average](https://doi.org/10.1016/0047-2727(95)01549-3)) looks closest: a budget-balanced scheme for public goods. Holmström 1982 ([Moral hazard in teams](https://doi.org/10.2307/3003457)) is the classic conflict between a balanced budget and full incentives. Sterner and Höglund Isaksson 2006 ([refunded emission payments](https://doi.org/10.1016/j.ecolecon.2005.03.008)) treats Sweden's NOx charge. Gersbach and Requate 2004 on refunding schemes is unconfirmed. The fixed-weights condition is a standard kind of transportation result, so it should not be called new.

## Not checked

Plant outputs (capacity times reported utilisation), the literature, and responses of output, price or rivals.
