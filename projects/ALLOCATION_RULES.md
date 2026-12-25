# A carbon market that keeps every plant's surplus small cannot pay for deep cuts: one test, a bound, and four rules that fail it

25 December 2026. A derivation by an AI session, checked numerically by [`allocation_rules.py`](allocation_rules.py) (`python3 -I allocation_rules.py`), without independent expert review. Nothing has been sent to anyone. It ties together four readings of rule texts made in this repository. **A formula that pays little for a cut is not evidence that plants cut less; no emissions were measured.**

## The test

A plant must surrender allowances equal to its verified emissions E. It receives A free. Its net position is N = A − E. If it cuts one tonne at unchanged output, it keeps

**ρ = 1 − dA/dE** allowances.

So the only question to ask of a free-allocation rule is **how its allowances move with the plant's own current emissions.** Auctioning, a fixed allocation and a benchmark times output all give ρ = 1: the plant feels the whole carbon price. A rule that hands back allowances as emissions fall gives less.

**The same number is the gain from leaving a tonne out of a report.** Under any rule, under-reporting a tonne pays exactly ρ. A regulator who doubts the data has a real reason to keep ρ low, and a proposal to raise it should come with one on verification.

## The bound

**Claim.** Suppose a rule keeps every plant's surplus or shortfall within a fraction c of its emissions: |N(E)| ≤ cE. Then a plant that cuts a fraction f of its emissions keeps, on average, at most **c(2 − f)/f** allowances per tonne cut.

**Proof.** Let emissions fall from E₀ to E₁ = (1 − f)E₀. The plant's gain is N(E₁) − N(E₀) ≤ cE₁ + cE₀. Divide by the cut, E₀ − E₁ = fE₀. ∎

The same step gives the general form: if a rule limits surplus to b(E) and shortfall to s(E), the average reward for a cut is at most (b(E₁) + s(E₀))/(E₀ − E₁).

**Consequences.**

- With c = 3%, halving emissions earns at most 0.09 per tonne, and a 90% cut at most 0.037.
- **A reward of λ per tonne can hold only for cuts up to f = 2c/(λ + c).** With c = 3%, a full allowance per tonne is possible only for cuts under 5.8% of a plant's emissions; half an allowance, under 11.3%.
- With a limit of K tonnes instead (b = s = K), a cut of size D earns at most 2K/D per tonne. For K = 100,000 t and a cut of 80 Mt, that is 0.0025.
- To pay λ on every tonne of a cut of fraction f, a rule must let the plant's surplus reach λf of its starting emissions. **"A small surplus or shortfall for every plant" and "a real price on deep cuts" cannot both be had.** Costs then have to be contained some other way: through the sector's total, a price ceiling, or a weight on the benchmark that rises over time.

## Four rules, read in the texts

| Rule | Allowances | ρ | Steps | Note |
|---|---|---|---|---|
| Chongqing, non-CO₂ gases, 2023–2025 | A = E | **0** | None | [CHONGQING](industrial-n2o/CHONGQING.md) |
| Chongqing, all gases | Surplus or shortfall counted up to 100,000 t, then 20% of emissions | 0 beyond the limit | None | [ROUTES](industrial-n2o/ROUTES.md) |
| China's national market: steel, cement, aluminium, 2025–2026 | A = E(1 + α), α = 0.15(1 − r) within ±3%, where r is intensity over the sector's balance value | **0.15(2r − 1)** inside the band; +0.03 above r = 1.2; **−0.03** below r = 0.8 | Kinks at r = 0.8 and 1.2. A step at 20% co-firing in power | [INCENTIVES](china-ets/INCENTIVES.md) |
| Korea, sites allocated on past emissions, since 2025 | Fixed A₀. If E ≤ 85% of A₀, 50% of the whole gap is cancelled; 75% below 75%; all of it below 50%. Recognised reductions are added back | 1 above 85%, then **0.5, 0.25, 0** for unrecognised cuts | Surplus drops by 7.5%, 6.25% and 12.5% of A₀ at the three lines | [CANCELLATION](korea-ets/CANCELLATION.md) |

Read only in search results, in a [screen of 28 systems](china-ets/OTHER_MARKETS.md): Mexico's pilot (A = E, ρ = 0), Japan's top-up of half a shortfall for exposed firms (ρ = 0.5 there), and percentage limits of 15–20% in several Chinese local markets (ρ = +c in a capped shortfall and −c in a capped surplus).

**Two things the table shows.**

- **The national rule meets the bound exactly.** A plant that starts at α = −3% and halves its emissions ends at +3% and keeps 0.09 per tonne. From the balance value it keeps 0.03. If every plant is inside the band, the emission-weighted average of ρ is exactly 0.15, because the balance value forces the weighted mean of r to 1.
- **A step is worse than a low slope.** In Korea a site just above 85% holds a 15% surplus. Anywhere below, it holds at most 12.5%. An unrecognised cut across the line loses allowances, and extra output or emissions just below a line gains them.

## Fixes that keep the regulator's aim

| Aim of the rule | Fix | Effect |
|---|---|---|
| Recover windfalls from closures and slumps (Korea) | Apply each rate only to the part of the gap beyond its line, as income tax bands do | No step. A cut from 100 to 84 keeps 0.97 per tonne, not 0.50. Closures still lose most of the gap |
| Keep bills small in a launch phase (China) | A = (1 − λ)E + λ × benchmark × output, with λ raised in announced steps | ρ = λ at every intensity. The limits must widen as λ rises, by the bound above |
| Put no pressure yet on an uncontrolled gas (Chongqing) | A benchmark with shortfalls counted in full, or a permit limit | See the [routes note](industrial-n2o/ROUTES.md) for the size of the bill |

## What this does not show

- **Behaviour.** Plants also respond to fuel costs, rank, expected future rules and other policy. We have no evidence of a cut forgone.
- **How many plants sit where.** No regulator has published the spread of plants across the bands or lines. That data would decide how much any of this matters, and asking for it is the request most likely to be granted.
- **Intent.** Each rule has a stated reason. The claim here is only that the reason can be met at a lower cost to the signal.

## How it was checked

- **Derived:** the test, the bound and each ρ, by the session lead; rechecked by finite differences and a random search for a counter-example to the bound (200,000 draws, none found).
- **Read in the original:** Chongqing's plans (as copied by a carbon news site), China's 2025–2026 allocation plan, and Korea's Act, Decree (article 29) and Notice 2026-108 on law.go.kr. Second AI checks of the China and Chongqing notes are recorded in them. The Korea note's second check was still running when this was written.
- **Read only in search results:** Mexico, Japan and the local percentage limits.
- **Not new in principle:** that allocation tied to own emissions weakens the incentive is textbook economics (Böhringer and Lange 2005; Rosendahl 2008). We have not found the bound stated in this form, but did not search the theory literature for it.
