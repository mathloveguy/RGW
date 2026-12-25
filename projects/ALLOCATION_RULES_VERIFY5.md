# Third check of the limits on balanced rules: both claims and both proofs hold, but the sentences around them need four corrections

25 December 2026. An AI check of three passages in [one section](ALLOCATION_RULES.md#a-balance-value-computed-from-the-sectors-own-emissions-pays-a-large-plant-less): "Nothing else limits a plant acting alone", "The condition does not rest on fixed weights", and the two-plant remark. No independent expert review. Nothing has been sent. The checker had the note open, so this is not a blind derivation.

| Item | Verdict |
|---|---|
| 1. Any gains up to the cap can be paid by one rule | Holds, including two plants, equal outputs and a cut to zero |
| 2. The point-by-point rule is balanced, never negative, zero at equal intensity | Holds |
| 3. Continuous version | Holds. The condition is also necessary |
| 4. Caveat "arbitrary once a second plant has moved" | **False with two plants.** A stronger statement is true (below) |
| 5. Consistency with the cap and with the largest-plant example | Holds. The example pays the other plants more than the price, which the note does not say |
| 6. Inequality G_j ≤ ΣG_i and its two consequences | Hold. **The 2(1 − s) consequence uses a step the note omits** (rewards at most 1). The closing sentence overreaches |
| 7. Two plants with negative allocations | Holds |

## Derivations

- **1. Reading the state.** At cq − te_j with 0 < t ≤ cq_j, at least one other plant is at intensity c and only j is below. So c is the maximum, j the only plant below it and t = cq_j − E_j. This works for two plants (the cleaner one has cut). Equal outputs play no part.
- **2. Balance.** A_j = cq_j − t + g_j lies in [0, cQ − t] and the others hold c(Q − q_j) − g_j ≥ 0. Elsewhere A = E. The gain need not even be positive: g_j ≥ −(cq_j − t) is enough.
- **3. Topology.** S_j = {cq − te_j : c > 0, 0 ≤ t ≤ cq_j} is the convex cone spanned by q and q − q_je_j, without its tip, so it is closed in the orthant without the origin. (c, t) are linear coordinates on it, so continuity in (c, t) is continuity on S_j. S_j and S_k meet only where all intensities are equal: with three or more plants a third plant fixes c; with two, each would have to be the cleaner. There both give shares q_i/Q, so finitely many closed pieces paste together. The orthant without the origin is a metric space, so Tietze applies to each coordinate. The nearest-point projection onto the simplex is continuous and leaves simplex points fixed, so values on the S_j do not change. Nothing extra is needed where some E_i = 0. At the origin 0 ≤ A_i ≤ ΣE, so A tends to zero. Conversely, a continuous rule makes g_j = A_j − cq_j + t continuous and zero at t = 0, so the condition is exact.
- **4. Two plants.** Every unequal state of two plants is a lone cut from the higher intensity. The chosen gains therefore fix the whole rule, and nothing is left arbitrary. With three or more plants, states with two or more plants below the highest intensity are indeed free, subject to balance and non-negativity.
- **5. Example.** The largest plant's gain is min(t, c(Q − q_j)): the cap is met. But when another plant i cuts alone, it gains t[1 + (2s − 1)/(1 − s) · q_i/(Q − q_j)], where j is the largest plant. With outputs 6 and 4, plant 2 gains 1.5 times its cut.
- **6. Inequality.** G_j = c(Q − q_j) − ΣA_i, and each G_i = A_i(after) + cq_i − A_i ≥ cq_i − A_i. Summing gives the claim; no smoothness is needed. **Rewards above 1 or below 0 cannot occur if they are the same in every state.** Set all other emissions to zero and let plant i cut from x to zero. Its allocation starts between 0 and x and ends at 0, so its gain lies between 0 and x. Then q_jρ_j ≤ Σq_iρ_i ≤ (1 − s)Q, which gives 2(1 − s). Without ρ_i ≤ 1 that step fails. The second consequence (no equal positive reward) needs only the inequality.
- **6, varying rewards.** The inequality still binds rules whose rewards vary, so "limited only by the cap" is too strong. Also, on lone cuts to zero from equal intensity, the output-weighted average gain exceeds 2(1 − s) only if some plant is paid more than the full price. The 6-and-4 example does this: gains 4 of 6 and 6 of 4, average 1.0 against 2(1 − s) = 0.8.
- **7. Two plants.** A_1 = f(E_2), A_2 = g(E_1) and balance give f(E_2) − E_2 = E_1 − g(E_1), so both sides are a constant k. Zero positions need c(q_1 − q_2) = k for every c > 0, so k = 0 and q_1 = q_2. At one single intensity unequal outputs would be possible, but the note asks for all. With three or more plants, signed weights with a zero diagonal and the right sums always exist, so the first half is right too.

## Replacement sentences

1. Heading: "**Nothing else limits what a plant can gain by cutting alone from equal intensity.**" In the claim, write "at the same intensity c > 0" and "for each such c".
2. Caveat after the proof: "Such a rule is tailored to one plant cutting alone from equal intensity. With three or more plants the proof leaves the allocations open, apart from balance and non-negativity, wherever two or more plants are below the highest intensity. With two plants there is no such state, and the chosen gains fix the whole rule. So this shows what the cap allows, not a rule anyone should adopt."
3. After the second proof, before "So a rule that reads": "Such rewards always lie between 0 and 1: if all other emissions are zero, a plant that cuts from x to zero starts with an allocation between 0 and x and ends with none, so it gains between 0 and x."
4. Last sentence of that paragraph: "Rewards that vary with the state still obey the inequality between gains. But what a plant gains by cutting alone from equal intensity is then limited only by the cap, as shown above."
5. Optional, after the largest-plant example: "It pays the other plants more than the price: with outputs 6 and 4, the smaller plant gains 1.5 times its cut."

**Optional stronger statement.** If a set J of plants cuts from equal intensity c and at least one plant does not, their gains together are at most c(Q − q_J), where q_J is their joint output. Any non-negative gains within that cap can be paid, by one rule for all such states. The proof is the same: the highest intensity gives c, the plants below it are J, and the others share what is left.

## Limits of the result

The first claim is close to a restatement of the definition: at each state a balanced rule may split the total in any way. Its content is that states reached by different lone cuts never conflict. It says nothing about incentives once rivals respond or about whether such a rule could be administered.

## How it was checked

By derivation. As an illustration only, 20,000 random non-linear balanced rules with two to five plants never broke the inequality in item 6 beyond rounding, and the 6-and-4 example was computed. No sources were consulted. The rest of the note was not rechecked.
