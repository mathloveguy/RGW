# A carbon market that keeps every plant's surplus and shortfall small cannot pay much for deep cuts: one test, a bound, and four rules that fail it

25 December 2026. A derivation by an AI session, checked numerically by [`allocation_rules.py`](allocation_rules.py) (`python3 -I allocation_rules.py`) and by a [second AI session](ALLOCATION_RULES_VERIFY.md), without independent expert review. Nothing has been sent to anyone. It ties together four readings of rule texts made in this repository. **A formula that pays little for a cut is not evidence that plants cut less; no emissions were measured.**

## The test

A plant must surrender allowances equal to its verified emissions E. It receives A free. Its net position is N = A − E. If it cuts one tonne at unchanged output, it keeps

**ρ = 1 − dA/dE** allowances.

So the first question to ask of a free-allocation rule is **how its allowances move with the plant's own current emissions.** Auctioning, a fixed allocation and a benchmark times output all give ρ = 1: the plant feels the whole carbon price. A rule that takes back allowances as emissions fall gives less.

**The same number is the gain from leaving a tonne out of a report,** within one year's account: if allowances depend on reported emissions, under-reporting a tonne pays ρ. It is not the whole fraud risk. Reported data can also set later allocations, output can be overstated, and in Korea a real cut that is recognised keeps 1 while a tonne merely left out keeps the unrecognised rate. A regulator who doubts the data still has a reason to keep ρ low, and a proposal to raise it should come with one on verification.

## The bound

**Claim.** Suppose a rule keeps every plant's surplus and shortfall within a fraction c of its emissions, applied after the year to the emissions actually reached: |N(E)| ≤ cE. Then a plant that cuts a fraction f of its emissions gains, on average, at most **c(2 − f)/f** allowances per tonne cut.

**Proof.** Let emissions fall from E₀ to E₁ = (1 − f)E₀. The plant's gain is N(E₁) − N(E₀) ≤ cE₁ + cE₀. Divide by the cut, E₀ − E₁ = fE₀. ∎

The same step gives the general form: if a rule limits surplus to b(E) and shortfall to s(E), the average reward for a cut is at most (b(E₁) + s(E₀))/(E₀ − E₁). **Both sides must be limited.** A cap on the shortfall alone, such as the 20% limit for China's power firms, implies no such bound.

**What the proof does not need, and what it does.** Output may change too, and the two positions need not come from the same formula; only the limits must hold for both. Banking does not enter. But the bound counts one year's allowances. If this year's emissions also set a later year's allocation, a one-off cut can gain or lose up to a further 2cE in each such year. A permanent cut stays within the bound year by year.

**The bound is sharp, and it fixes the best uniform reward.** Suppose plants' emissions for a given output span a range from E_lo to E_hi, and write f = 1 − E_lo/E_hi for its width. If a rule pays at least λ on every tonne in that range, then λ(E_hi − E_lo) ≤ N(E_lo) − N(E_hi) ≤ c(E_lo + E_hi), so **λ ≤ c(2 − f)/f**. Within the range only the straight line N(E) = λ(E* − E), with E* = 2E_loE_hi/(E_lo + E_hi), reaches it. For c = 3% and plants within ±20% of the balance value (f = 1/3) the best uniform reward is **0.15**. China's present rule reaches this as an average across that band, because it touches the limit at both ends, but not tonne by tonne: it pays 0.09 at the clean end and 0.21 at the dirty end. **Over that range no coefficient can do better under a ±3% limit.** A larger one would pay more near the balance value, over a narrower band.

**Consequences.**

- With c = 3%, halving emissions earns at most 0.09 per tonne, and a 90% cut at most 0.037.
- **An average reward of λ per tonne is possible only for cuts up to f = 2c/(λ + c).** With c = 3%, a full allowance per tonne is possible only for cuts under 5.8% of a plant's emissions; half an allowance, under 11.3%.
- With a limit of K tonnes instead (b = s = K), a cut of size D earns at most 2K/D per tonne. For K = 100,000 t and a cut of 80 Mt, that is 0.0025.
- To pay λ per tonne on a cut of fraction f, a rule must let the plant's position swing, from shortfall to surplus, by λf of its starting emissions. **"A small surplus and shortfall for every plant, measured after the year" and "a real price on deep cuts" cannot both be had.** Costs then have to be contained some other way: a transfer fixed before the year, which leaves ρ = 1 (but leaves a plant that cuts deeply with a large surplus), the sector's total, or a price ceiling.

## The same limit caps a sector's average reward

The bound above concerns one plant's deep cut. A second question is what plants across a sector are paid at the margin, on average, **each acting alone with the balance value held fixed.** Write r for a plant's emissions over its benchmark allocation, g(r) for how the sector's benchmark allocation (in effect, output) is spread over r, and n(r) for the position N as a share of benchmark allocation. **One curve n(r) applies to all plants,** with |n(r)| ≤ c·r.

**Claim.** The average reward for a tonne cut, W = ∫ρ(r)g(r)dr, is at most **c∫r|g′(r)|dr**, whatever the shape of that curve. For a single-peaked spread symmetric around r = 1 this is **2c·g(1)**. For a bell curve with standard deviation σ it is **about 0.8c/σ**.

**Proof.** At fixed output ρ = −n′, so W = −∫g dn = ∫n g′ dr ≤ c∫r|g′|dr, integrating by parts with g continuous and zero at both ends (n may have steps). For a single peak at m, ∫r|g′|dr = 2m·g(m) + 1 − 2G(m), where G is the share of g below m. ∎

If the spread rises strictly to its peak and falls strictly after it, only a pass-or-fail rule reaches the ceiling: every plant cleaner than the peak gets the full surplus, every other plant the full shortfall, and the whole reward sits on the line between them. For a flat spread other curves reach it too, and the ceiling is then the c(2 − f)/f of the bound above: 0.15 for plants spread evenly within ±20%.

**A target set plant by plant is not covered.** N = last year's emissions − E, within ±3%, pays 1 per tonne to every plant that ends within 3% of last year, though such targets have their own cost when they follow past emissions.

| Spread of plants around the balance value (standard deviation) | Ceiling under ±3%, any rule | China's coefficient, 0.15 | Coefficient 0.30 | Coefficient 0.60 |
|---|---:|---:|---:|---:|
| 5% | 0.48 | 0.15 | 0.29 | 0.41 |
| 10% | 0.24 | 0.14 | 0.20 | 0.23 |
| 15% | 0.16 | 0.12 | 0.15 | 0.16 |
| 20% | 0.12 | 0.10 | 0.11 | 0.12 |

**Which constraint binds therefore depends on a number that we have not seen published.** For a bell-shaped spread of 5%, doubling the coefficient under the present ±3% limit nearly doubles the average reward (0.15 to 0.29); the band where the coefficient applies narrows from ±20% to ±10%. At a spread of 20%, no single curve lifts the average above 0.12 until the limit widens. **That figure depends on the shape, not only the spread:** with the same 20% standard deviation the ceiling is 0.09 for a flat spread and 0.21 for a sharply peaked (Laplace) one. A larger coefficient pays unevenly, more near the balance value and ±0.03 further out, and near the balance value it raises the gain from under-reporting by as much. The table centres the bell on the balance value; recomputing that value so that allowances equal emissions moves the entries by less than 0.01.

## A balance value computed from the sector's own emissions pays a large plant less

The section above holds the balance value fixed. China's plan defines it after the year, as the intensity at which a sector's allowances equal its emissions. So a plant's own cut moves it. **Below, outputs, other plants' emissions and the allowance price are held fixed.** A group owning several plants counts as one, with their joint share.

**Claim.** If a rule makes the sector's positions sum to zero whatever the emissions, a plant's reward for a cut equals what the other plants lose: ρ_j = Σ_{i≠j} ∂N_i/∂E_j. A sector with one owner earns nothing.

**Proof.** ΣN_i = 0 for all emissions, so its derivative in E_j is zero, and ρ_j = −∂N_j/∂E_j. ∎

**Two cases,** with q for output, e = E/q for intensity and s_j for a plant's share of output:

- **Benchmark times output, counted in full, with the benchmark set to the sector's average** B = ΣE/Σq. Then N_j = Bq_j − E_j and **ρ_j = 1 − s_j.** Weighted by output, the average reward is **1 − H**, where H = Σs_j² is the Herfindahl index.
- **The present formula without its ±3% limits,** N_j = λE_j(1 − e_j/B). Balance requires B = Σ(E_i²/q_i)/ΣE_i, the emission-weighted mean intensity, and **ρ_j = λ(2r_j − 1)(1 − τ_j)**, where r_j = e_j/B and τ_j is the plant's share of Σ(E_i²/q_i). The first two factors are the reward at a fixed value. With the limits, this holds only while every plant is inside the band.

**A lag only delays it.** If the first case uses the year before's average, then at constant outputs a lasting cut keeps 1 in its first year and 1 − s_j in each later year. Positions then stop summing to zero in the year of a change.

**Where it matters.** Among many owners of similar size, shares are small. Adipic acid differs. By 2025 output the Chongqing plant made 52–53% of China's acid ([national note](industrial-n2o/NATIONAL.md)). Under a self-balancing benchmark counted in full it would keep 0.47–0.48 of the price for each tonne destroyed. The output-weighted average would lie between 0.60 and 0.70, whatever the split among smaller plants. At 89 yuan [S] destruction would still pay, at published costs of 1–11 yuan ([routes](industrial-n2o/ROUTES.md)). But the largest source would feel about half the price: each tonne it destroys would lower its own allocation by about half a tonne, and the others' by the rest. **No rule for adipic acid has been published.** If the gas shared a balance value with a wider set of plants, the share would be smaller.

**Can a rule balance exactly and still pay every plant the full price?** Yes, if each plant's emissions are shared out in full, as allowances, among the *other* plants: N_j = −E_j + Σ_{i≠j} w_ji E_i, with w_ji ≥ 0 and Σ_{j≠i} w_ji = 1. Positions then sum to zero and ρ_j = 1 for every plant. But equally clean plants cannot always be treated equally.

**Claim.** Take any rule, linear or not, whose allocations are never negative and sum to the sector's emissions whatever those are. If plant j's allocation A_j does not depend on its own emissions, then A_j ≤ Σ_{i≠j} E_i. So a rule that does this for every plant and also gives zero positions whenever all intensities are equal exists if and only if no plant makes more than half of the output.

**Proof.** Let E_j fall towards zero with the others unchanged. A_j stays put, and it is at most the total, which falls to Σ_{i≠j} E_i. At equal intensity a zero position needs A_j = E_j, so q_j ≤ Σ_{i≠j} q_i. Conversely, lay the outputs end to end around a circle of length Q = Σq, let F_ji be the length of arc i that lies opposite arc j, and set w_ji = F_ji/q_i. Turning the circle half-way preserves length, so Σ_j F_ji = q_i (shared in full) and Σ_i F_ji = q_j (zero positions). An arc no longer than Q/2 meets its opposite only at its ends, so F_jj = 0. ∎

**A plant above half is left short under every such rule:** at equal intensity by at least (2s − 1)/s of its emissions. For the Chongqing plant's 2025 share that is 6–12%. (If its emissions could not fall below a floor, the bound loosens by that floor.) Sharing by output (allowances q_j Σ_{i≠j} E_i/(Q − q_i)) would leave it short by 34–49%. **Non-negativity matters:** with three or more plants, a rule that may hand out negative allocations escapes the bound. With two plants it does not: balance forces A_1 = E_2 + k and A_2 = E_1 − k, and zero positions at equal intensity then need equal outputs.

**How much can an exactly balanced rule leave a plant above half?** Most of the price, though not by using the sector's own average.

**Claim.** Under any rule whose allocations are never negative and sum to the sector's emissions, a plant's gain from a cut of any size is at most the other plants' allocations before the cut.

**Proof.** Positions sum to zero before and after, so the plant's gain is the others' loss. Their emissions have not changed, so their loss is the fall in their allocations, which cannot exceed the allocations themselves. ∎

At equal intensity with zero positions, the others hold (1 − s)/s allowances for each tonne the plant emits. A plant with share s above half therefore keeps, on a cut to zero, at most **(1 − s)/s** of the price on average: 0.88–0.94 for the Chongqing plant's 2025 share, or 0.93–0.99 on a cut of 95%. If the rule also leaves it short at equal intensity by a fraction y of its emissions, the others hold that much more and the limit for a cut to zero rises by y. **Averaged over a cut to zero from equal intensity, reward lost and shortfall together are at least (2s − 1)/s.** The claim before this one is the case with no reward lost. **This does not limit the reward at the margin.** Giving the largest plant the smaller of s/(1 − s) times the others' emissions and the sector's total, and the others the rest by output, pays it the whole price until it has cut (1 − s)/s of its emissions, and nothing beyond. It pays the other plants more than the price: with outputs 6 and 4, the smaller plant gains 1.5 times its cut.

**Nothing else limits what a plant can gain by cutting alone from equal intensity.**

**Claim.** Let every plant start at the same intensity c > 0 with a zero position. For each such c, each plant j and each cut t of its own emissions, 0 < t ≤ cq_j, choose a gain g_j(c, t) that is not negative and not above the cap c(Q − q_j). Then a single rule that is never negative, sums to the sector's emissions and leaves zero positions at equal intensity pays every plant exactly these gains when it cuts alone. If each g_j, set to zero at t = 0, is continuous in c and t together, the rule can be made continuous.

**Proof.** The emissions after such a cut, cq − te_j, show who cut, from where and by how much: the highest intensity among the plants is c, the one plant below it is j, and its gap gives t. So the rule may be set point by point. At cq − te_j give plant j the allocation cq_j − t + g_j, which lies between zero and the sector's total cQ − t, and share the rest among the others by output. At equal intensity and everywhere else, give each plant its own emissions. For a continuous rule, work with shares of the total. The points that plant j can reach form a closed flat cone, and two such cones meet only along the line of equal intensity, where their shares agree. A continuous map from a closed set into the simplex of shares extends continuously to all emissions other than zero (Tietze's theorem, then projection onto the simplex), and at zero emissions every allocation is zero. ∎

Such a rule is tailored to one plant cutting alone from equal intensity. With three or more plants the proof leaves the allocations open, apart from balance and non-negativity, wherever two or more plants are below the highest intensity. With two plants there is no such state, and the chosen gains fix the whole rule. So this shows what the cap allows, not a rule anyone should adopt. The claim is close to a restatement of the definitions: a balanced rule may split the total freely at each state, and its content is that states reached by different lone cuts never coincide.

**For fixed weights the whole trade-off is known.** Let allocations be A = ME, with weights M ≥ 0 that sum to one down each column (never negative, summing to emissions) and Mq = q (zero positions at equal intensity). Plant j's reward is ρ_j = 1 − M_jj.

**Claim.** Rewards ρ_1, …, ρ_n between 0 and 1 can be reached by such a rule if and only if q_jρ_j ≤ Σ_{i≠j} q_iρ_i for every plant.

**Proof.** Put F_ji = M_ji q_i for j ≠ i. Column i of F sums to (1 − M_ii)q_i = ρ_iq_i. So does row i, because Mq = q. Column j lies wholly in the other plants' rows, so ρ_jq_j ≤ Σ_{i≠j} ρ_iq_i. Conversely, lay arcs of length ρ_iq_i around a circle and share each out opposite itself, as in the proof above. ∎

- **The best output-weighted average reward is 2(1 − s) when one plant has a share s above half,** and 1 otherwise. For adipic acid that is 0.94–0.97, against 0.60–0.70 under the sector's average. It is reached by giving every other plant its output times the largest plant's intensity, and the largest plant the rest. The others keep the full price and the largest keeps (1 − s)/s.
- **With a plant above half, no such rule pays every plant the same reward,** unless that reward is zero.
- **The sector's average is one member of the family,** with M_ji = s_j.
- **With shortfalls** y_j at equal intensity (Σy_jq_j = 0) the condition becomes (2ρ_j − y_j)q_j ≤ Σ_i ρ_iq_i, with y_j ≤ ρ_j. Full rewards then need y_j ≥ (2s_j − 1)/s_j, as above.

**The condition does not rest on fixed weights.** It holds for every rule that pays each plant the same reward per tonne in every state, however the rule reads the other plants' emissions.

**Claim.** Take any rule whose allocations are never negative and sum to the sector's emissions, with zero positions at equal intensity. What plant j gains by cutting to zero from equal intensity is at most the sum of what each other plant, taken alone, could then gain by cutting to zero. So if plant i's gain is always ρ_i times its cut, for every plant and every state, then q_jρ_j ≤ Σ_{i≠j} q_iρ_i.

**Proof.** After plant j's cut, plant i emits cq_i and holds an allocation A_i. Were it now to cut to zero, its allocation would still not be negative, so its gain G_i would be at least cq_i − A_i. Plant j's own gain G_j is the allocation it holds after its cut, because its position was zero and it now emits nothing. That allocation is the sector's total, c(Q − q_j), less the others' allocations. So G_j ≤ Σ_{i≠j} G_i. With the same reward in every state, G_j = ρ_jcq_j and G_i = ρ_icq_i. ∎

Such rewards always lie between 0 and 1: if all other emissions are zero, a plant that cuts from x to zero starts with an allocation between 0 and x and ends with none, so it gains between 0 and x. So a rule that reads the others' emissions through curves and not weights does no better, as long as its rewards do not vary with the state: the best output-weighted average stays 2(1 − s), and with a plant above half no positive reward can be the same for all. Rewards that vary with the state still obey the inequality between gains. But what a plant gains by cutting alone from equal intensity is then limited only by the cap, as shown above.

**A benchmark that leaves each plant out of its own average pays every plant the full price.** Give plant j its output times the average intensity of the *other* plants. Its allowances then ignore its own emissions, equally clean plants have zero positions, and no allocation is negative. What is given up is exact balance: the sector's allowances exceed its emissions by QΣ_j s_j²(B − e_j)/(1 − s_j), where B is the average intensity. That is zero when intensities are equal. With a 52% plant 20% above the average and the rest alike, the sector would be short by 2–11% of its emissions, depending on how many plants make up the rest. After a deep cut the gap is wider: if all plants start alike and the 52% plant then cuts 95%, the sector holds a surplus of 8–51% of its remaining emissions. That surplus is the reward itself, and buyers outside the sector would have to take it. For a plant above half, the others' average rests on less than half of the output, and plants under one owner must be left out together.

**So the loss of half the price would come from using the sector's own average, not from balancing.** A number fixed in advance avoids it most simply. A benchmark on the other plants' average avoids it and still follows the sector, at the cost of exact balance. If exact balance is kept, a plant above half must lose at least (2s − 1)/s in reward and shortfall together, averaged over a cut to zero: 6–12% for adipic acid. With fixed weights that loss falls on every tonne, and the rules that come close to it set each plant's allowances mostly by its competitors' emissions: under the rule with the best average, a 95% cut by the largest plant would take 95% of every other plant's allowances. Under exact balance the sector as a whole earns nothing however much it cuts, because one plant's gain is the others' loss. All of this assumes that each plant acts alone and takes the price as given.

**Known in another setting.** An emission charge refunded in proportion to output, as with Sweden's NOx charge, is diluted by output share through the same algebra. We believe [Fischer 2011](https://doi.org/10.1016/j.reseneeco.2010.04.011) treats this (record checked, text not re-read). We have not seen it applied to China's balance value. Judging a firm by the other firms' results is yardstick competition ([Shleifer 1985](https://doi.org/10.2307/2555560)). The conflict between a balanced budget and full incentives is the subject of [Holmström 1982](https://doi.org/10.2307/3003457), and a balanced scheme that rewards deviations from the others' average is in [Falkinger 1996](https://doi.org/10.1016/0047-2727(95)01549-3). For these three, titles were confirmed and texts not read. The condition for fixed weights is a standard transportation argument. We have not searched further and do not claim that the limits above are new.

## If reports can be falsified, how weak should the reward be?

**The best defence of a weak reward is data fraud, so it deserves a number.** A textbook toy model gives one. A plant can lower its reported emissions by a real cut a, at cost a²/2α, or by hiding m tonnes, at an expected cost m²/2μ in effort and penalties. With a reward of ρ allowances per reported tonne and price p it chooses a = αρp and m = μρp. Let a real tonne be worth D to society and a hidden tonne cost it L. Welfare D·a − a²/2α − L·m − m²/2μ is greatest at

ρ* = (αD − μL) / ((α + μ)p), kept between 0 and 1.

With D = L = p this is ρ* = (1 − k)/(1 + k), where k = μ/α says how easily tonnes are hidden compared with cut. **A reward of 0.15 is best only if k is about 0.74:** hiding must respond three-quarters as strongly as cutting. If hiding is four times harder (k = 0.25), the best reward is 0.6; ten times harder, 0.82. If the cost of hiding is a transfer, such as a fine, ρ* = 1 − k and 0.15 needs k = 0.85.

**L = D is already generous to a weak reward,** unless false data do wider harm. Where a sector's allowances equal its reported emissions, a hidden tonne is first a transfer from honest plants, not an added tonne; then L is smaller and ρ* larger. The model has one plant, one year and quadratic costs; the principle is standard for contracts under costly falsification. Its use is to say what evidence would justify 0.15: audits showing that reports bend almost as easily as emissions. We have not seen such evidence, or its opposite.

**The law's fines change the answer.** China's [carbon trading regulation](https://www.mee.gov.cn/zcwj/gwywj/202610/t20261010_1175967.shtml) (as revised in August 2026, article 22) punishes a falsified report by confiscating the gain and fining 5 to 10 times the gain, or 0.5–2 million yuan where the gain is under 0.5 million. Take the gain as the allowances kept, ρp per hidden tonne; the text does not define it, and if avoided purchases did not count, large cases could face only the fixed fine. If a share q of falsified reports is caught, losing the gain once and paying f times it, a hidden tonne is worth θρp, with θ = 1 − q(1 + f), or 0 if that is negative. With m²/2μ now effort alone,

ρ* = (D − kθL) / ((1 + kθ²)p), kept between 0 and 1.

For other smooth convex costs, a best reward between 0 and 1 meets the same condition with kθ replaced by the ratio of the two responses, dm/da.

- **Once q reaches 1/(1 + f), cheating fined at f times the gain does not pay at any reward, and the best reward is the full one** (for D ≥ p). That is one falsified report in six caught at 5 times, or one in eleven at 10 times.
- **Below that, with quadratic costs, a weak reward shrinks cheating and real cuts in the same proportion.** With one in ten caught at 5 times, 0.15 is best only if hidden tonnes respond twice as strongly per yuan as real cuts (k = 2.0); with none caught, k = 0.74.
- **The fixed fine covers gains under 0.5 million yuan:** at 60–100 yuan a tonne, 5,000–8,300 hidden tonnes at a full reward, 33,000–56,000 at 0.15. Just under that line the threshold can rise to one in two.
- **If the fine were counted on the full price of each hidden tonne,** a weak reward would deter at a lower q (ρ/(ρ + f), which is 1.5–2.9% for 0.15). The threshold for a full reward would not change.

So in this model, for gains over 0.5 million, fraud can justify a weak reward only where detection is rarer than about one case in six to eleven, and then raising detection or the multiple is the direct remedy. This is the standard arithmetic of deterrence (Becker 1968). It assumes a plant that weighs expected money only, and a chance of detection that does not rise with the amount hidden; personal fines, and allowance cuts for plants that refuse to correct, are left out and add deterrence; unpaid fines would weaken it. We know of no published estimate of q, and a brief search on 25 December 2026 found no penalty decision under article 22 that shows how the gain is counted.

## Four rules, read in the texts

| Rule | Allowances | ρ | Steps | Note |
|---|---|---|---|---|
| Chongqing, non-CO₂ gases, 2023–2025 | A = E | **0** | None | [CHONGQING](industrial-n2o/CHONGQING.md) |
| Chongqing, all gases | Surplus or shortfall counted only up to 100,000 t or 20% of emissions, whichever is smaller (2023: 200,000 t) | Beyond the limit: **0** (tonne limit); **+0.2** short or **−0.2** surplus (20% limit) | None | [CHONGQING](industrial-n2o/CHONGQING.md), [ROUTES](industrial-n2o/ROUTES.md) |
| China's national market: cement, aluminium and (see below) steel, 2025–2026 | A = E(1 + α), α = 0.15(1 − r) within ±3%, where r is intensity over the sector's balance value | **0.15(2r − 1)** inside the band; +0.03 above r = 1.2; **−0.03** below r = 0.8 | ρ jumps at r = 0.8 and 1.2 | [INCENTIVES](china-ets/INCENTIVES.md) |
| Korea, sites allocated on past emissions, since 2025 | Fixed A₀. If E ≤ 85% of A₀, 50% of the whole gap is cancelled; 75% at 75% or less; all of it at 50% or less. Recognised reductions are added back | 1 above 85%, then **0.5, 0.25, 0** for unrecognised cuts | Surplus drops by 7.5%, 6.25% and 12.5% of A₀ at the three lines | [CANCELLATION](korea-ets/CANCELLATION.md) |

**Conditions the rows leave out.** Steel's intensity covers only ironmaking and sintering, so its ρ is 0.15(m·r/k − (1 − r)), where m is the part of a cut made there and k (about 0.44, an estimate) their share of emissions: from about 0 to 0.34 at r = 1. In China's power sector, crossing 20% co-firing wipes out a surplus, and a firm at the 20% shortfall limit keeps 0.2. The Korean figures assume fully free allocation and coefficients of 1; sites on benchmarks keep 1 for an intensity cut, and whether a pure efficiency gain can trigger cancellation is not settled.

Read only in search results, in a [screen of 28 systems](china-ets/OTHER_MARKETS.md): Mexico's pilot (A = E, ρ = 0), Japan's top-up of half a shortfall above a cost threshold for exposed firms (ρ = 0.5 there), and percentage limits, mostly 10–20% but as low as 3%, in several Chinese local markets (ρ = +c in a capped shortfall and −c in a capped surplus).

**Two things the table shows.**

- **The national rule can meet the bound exactly.** A cement or aluminium plant with r between 1.2 and 1.6 that halves its emissions goes from α = −3% to +3% and keeps 0.09 per tonne. From the balance value it keeps 0.03. If every plant is inside the band, the emission-weighted average of ρ is exactly 0.15, because the plan defines the balance value so that the sector's allowances equal its emissions, which puts the emission-weighted mean of r at 1. This holds the balance value fixed. A large group also moves the balance value: if all plants are inside the band, its reward is multiplied by about one minus its share of the sector's emissions ([derivation](china-ets/INCENTIVES.md)). The sector as a whole gains no net allowances from a cut, since its allowances are set equal to its emissions.
- **A step is worse than a low slope.** In Korea a site just above 85% holds a 15% surplus. Anywhere below, it holds at most 12.5%. An unrecognised cut across the line loses allowances, and extra output or emissions just below a line gains them.

## Fixes, and what each asks of the regulator

| Aim of the rule | Fix | Effect |
|---|---|---|
| Recover windfalls from closures and slumps (Korea) | Apply each rate only to the slice of the gap between its line and the next, as marginal tax bands do | No step. A cut from 100 to 84 keeps 0.97 per tonne, not 0.50. It recovers less: a closed site keeps 26% of its allocation, not nothing, unless rates rise |
| Keep bills small in a launch phase (China) | A = (1 − λ)E + λ × benchmark × output, with λ raised in announced steps | ρ = λ at every intensity. The ±3% limit must go or widen as λ rises, so plants far from the benchmark get larger bills and surpluses |
| Put no pressure yet on an uncontrolled gas (Chongqing) | None keeps that aim. Once it changes: a benchmark with shortfalls counted in full, or a permit limit | See the [routes note](industrial-n2o/ROUTES.md) for the size of the bill |

## What this does not show

- **The price.** ρ is in allowances. If every plant's ρ is low and the sector faces a binding total, the allowance price can rise and restore part of the signal (Rosendahl 2008; Böhringer and Lange 2005 on closed systems).
- **Behaviour.** Plants also respond to fuel costs, rank, expected future rules and other policy. We have no evidence of a cut forgone.
- **How many plants sit where.** We found no published spread of plants across the bands or lines. That data would decide how much any of this matters.
- **Intent.** Each rule has a stated reason. The claim here is only that a reason can often be met at a lower cost to the signal.

## How it was checked

- **Derived:** the test, the bound and each ρ, by the session lead; derived again by a second AI session. The script checks the slopes by finite differences. Its random search only tests the algebra of the bound.
- **Added after that check:** the section on a sector's average reward, derived by the session lead and checked by the script (numerical integration and a search over rule shapes). A [third AI pass](ALLOCATION_RULES_VERIFY.md) re-derived it and corrected one table entry and several conditions.
- **Added last, then given a second AI check:** the section on falsified reports. A [further AI session](ALLOCATION_RULES_VERIFY2.md) re-derived every formula by hand, recomputed each number and compared article 22 with the text on the ministry's site. The formulas and numbers held; it corrected the reading of the fixed fine and added conditions to several sentences. The script checks the optima by brute force; the model's assumptions are the section's own, and nothing in it is measured.
- **Added on the evening of 25 December, then given a [second AI check](ALLOCATION_RULES_VERIFY3.md):** the section on a self-balancing value. That check corrected who bears the lost half and extended the claim about plants above half from weights to any rule without negative allocations. The script checks both closed forms, and the identity with the other plants' loss, by finite differences in 200 random sectors, and computes the adipic acid figures. It also builds the half-circle weights for 200 random sectors with no plant above half and confirms balance, the full reward and zero positions at equal intensity. The output figures are capacity times reported utilisation.
- **Added later that night, then given a [second AI check](ALLOCATION_RULES_VERIFY4.md):** the limits on what an exactly balanced rule can leave a plant above half, the condition for fixed weights and the benchmark on the other plants' average. Derived by the session lead. The check found that the limit is an average over a deep cut, not a limit at the margin, and added that condition and an example. The lead then added that the cap is the only limit on plants acting alone, with a script test of 300 random schedules, and the checker's remaining caveats, and later wrote out the proof of that claim, the two-plant remark, and the claim that the condition for fixed weights holds for every rule with rewards that are the same in every state; these last additions were then given a [third check](ALLOCATION_RULES_VERIFY5.md) by derivation. It found both claims and proofs sound, corrected the caveat for two plants, supplied a missing step (such rewards lie between 0 and 1), narrowed the closing sentence, and noted that the largest-plant example pays the other plants more than the price. The script tests the first claim on 2,000 random non-linear rules, builds 500 rules from allowed rewards and confirms every property, confirms the inequality on 500 random rules, compares the condition with shortfalls against linear programming in 300 cases, and checks the rule that reaches the limit and the formula for the sector's position.
- **Read in the original,** by the sessions that wrote the four notes: Chongqing's plans (as copied by a carbon news site), China's 2025–2026 allocation plan, and Korea's Act, Decree (article 29) and Notice 2026-108 on law.go.kr. Each note records a second AI check. This note's second check compared it with those notes, not with the legal texts.
- **Read only in search results:** Mexico, Japan and the local percentage limits.
- **Not new in principle:** that allocation tied to own emissions changes the incentive to cut is textbook economics ([Böhringer and Lange 2005](https://doi.org/10.1016/j.euroecorev.2004.06.006); [Rosendahl 2008](https://doi.org/10.1016/j.jeem.2007.12.003); bibliographic records checked, texts not read). The bound is two lines of algebra. A short search (25 December, summaries only) did not find it stated, which is weak evidence that it is new.
