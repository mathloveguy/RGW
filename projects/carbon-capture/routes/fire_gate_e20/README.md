# Early savanna burning, bought with gates

**AI model results from desk work. Nothing was measured, nobody was contacted, and no expert has reviewed this.**

**Result.** Waiting four years to see who joins the government scheme anyway, and only then paying the land that stays out, is carried at **about $38 per net tonne** (range 30-50), against $46 without waiting. The authors' $30 holds only if unpaid land joins as fast as it did when the first method was new, which nothing read shows. It misses $20, is a **paper case**, stores carbon only for **decades** (class C), and most draws remove nothing.

*Corrected by the second AI model; see [the check](#independent-check-1-january-2027-second-ai-session). The text below is the authors' account, at their joining speed.*

1 January 2027. 2025 US dollars, 200,000 draws, for 1 million hectares (Mha) offered. Inputs not in [inputs.csv](inputs.csv) come from [fire_evidence_e20](../fire_evidence_e20/README.md) and [fire_e20](../fire_e20/README.md). Tags: [S] source read, [D] derived, [A] judged, [U] search summary only. Rebuild: `python3 -B fire_gate_e20.py` (about a minute).

## The design, stated before computing

1. **Desk screen**, about $0.3 million [A]: tenure, eligibility, registers, existing fire money, fire history.
2. **Wait and watch**, about $0.1 million a year [A], without announcing a programme. Land that joins the scheme drops out by itself. Count how many of about 12 independent holders joined.
3. **Gate 1.** Go on only if the forecast is $28 a tonne or less. In practice: at most 2 of 12 joined. Ask again when bids show the running cost.
4. **Lottery.** Burn on the winners; pay the other willing holders a small fee as controls.
5. **Pay** 70% for burning and 30% on the change in late-season burnt area against the controls.
6. **Gate 2, year 5 of burning.** Stop if the fire pattern did not change, or if many controls joined the scheme.

The operator's choices were searched on separate draws ([search.csv](search.csv)). The cheapest design keeps steps 1-3 (**lean**) and drops 4-6 (**full** has all six).

| $ per net tonne | Ungated | Lean | Full |
|---|---:|---:|---:|
| Floor | 2.02 | 2.15 | 2.20 |
| If it works and is allowed (central) | 13.7 | 14.7 | 16.0 |
| **Expected** | **46.5** | **29.6** | **31.7** |
| Expected, no tree gain (0.1% of draws at $20 or less) | 141 | 89.4 | 95.8 |
| Draws at $20 or less | 13% | 10% | 9% |
| Draws that burn for 30 years | 80% | 27% | 26% |
| Expected Mt a year per Mha offered | 0.037 | 0.017 | 0.018 |

Need is a share of the land here, not yes or no per project, so 13% of ungated draws reach $20, not the older note's 19%.

## What can be observed

- **Fire pattern: yes, each year.** In a helicopter check near Kakadu, manual satellite maps [missed 3.4% of late fires and wrongly added 3.5%](https://www.mla.com.au/contentassets/e246e7403e97433fb9bbf54de3917712/b.nbp.0538_final_report.pdf) [S; unpublished assessment; early fires missed 7.1%; worse in parts of Queensland]. Managed land cut late fire to [0.37 of the level on other land](https://connectsci.au/wf/article/doi/10.1071/WF26030/279453/A-decade-of-change-fire-regime-shifts-following) [S]. With eight blocks a side, a five-year comparison would give the wrong verdict about 4% of the time (0.05-11%) [D on A].
- **That tests delivery, not need.** It shows that paid land burns differently from unpaid land. Controls drawn by lot can also show the **average** need: how many join the scheme unpaid. They never show which paid block would have changed anyway.
- **Payment by results does not fix this.** If controls improve because many join the scheme, payment falls for every paid holder, including those who need it. In the model it adds about $1 and saves almost nothing, because delivery rarely fails.
- **Tree carbon: not within ten years.** The older note finds about 1,500 tagged plots a side would be needed. No gate here tests it.

## How good are such comparisons elsewhere?

- **After the fact, good.** On [27 untreated forest areas](https://ora.ox.ac.uk/objects/uuid:aeaac6ed-7068-4446-a45c-cdd4985f426b/files/rfb494b55z), matched controls explained 85% of the spread in forest loss. Forecasts made beforehand explained 13-51% [S].
- **Screening by paper record, poor.** In the [US land reserve auction](https://annarusso.github.io/papers/aspelund_russo_crp.pdf) three quarters of marginal winners would have conserved anyway. Adding predicted need to the bid score moved the additional share only from 20.1% to 20.9% [S, model]. So we give the desk screen no credit for finding need.
- **Watching who joins.** The 41 projects begun by 2015, about three years after the first method, cover 54% of the land now enrolled [D on S]. We take 50% (25-75%) of eventual joiners within four years [A on that].

Gate 1's accuracy is therefore computed, not assumed: it passes 80% of cases where most land needs the money and 10% of those where most does not. **But that rests on judged inputs**: the spread of need, the speed of joining and 12 independent holders.

## What carries it

| Change (lean design) | Expected |
|---|---:|
| Waiting only, no stop rule | 39.8 |
| Need 0.36 / 0.50 (used: 0.43) | 32.1 / 28.1 |
| Need spread around one middle value, not two camps | 33.4 |
| Need the same everywhere, so nothing to learn | 35.1 |
| Others join half as fast, operator knows / does not know | 35.1 / 38.0 |
| 6 / 30 independent holders | 31.6 / 28.1 |
| Gain real with chance 0.65 / 0.85 (used: 0.75) | 34.4 / 26.0 |
| Gain shown real | 23.2 |
| Screening and waiting shared by ten projects | 24.5 |
| Good end: need 0.5, gain 0.85 | 24.7 (ungated 35.3) |
| Bad end: need 0.36, little to learn, slow joining, gain 0.65 | 53.8 (ungated 64.4) |

**No case tried reaches $20.** Even if every hectare were known to need the money, the older note gives $20.0 before any test is paid for, because the gain itself stays unproven.

A pilot on a quarter of the land first costs more ($35.0 against $31.7). Without waiting, the full set of gates saves almost nothing ($46 on the search draws).

## Costs counted

Screening, watching, consent work on refused land, burning on land later dropped (with half a year of winding down), control fees ($0.02-0.30 a hectare a year), gate staff, the results premium (0-30% of running cost, middle 10%), registry, overhead, and 30 years of burning. The premium is judged; German farmers wanted about double when payout had a threshold [U].

**After year 30.** Storage lasts only while burning is paid for. If it stops, 58% of the gain is left at year 50 and 21% at year 100. Per tonne still standing then, the lean design costs $51 and $143.

## Is gating a real improvement?

**Partly.**

- **Real:** waiting. Land that would join anyway leaves before any burning is bought. About $7 of the $17 saving needs no stop rule, and about $11 survives if nothing can be learned about the region as a whole.
- **Moved, not removed:** the rest. The judgment shifts from "how much land needs money" to "how fast would the others have joined" and "how much does need vary". The older note's $27 assumed a test right 8 times in 10; ours comes out near that.
- **Untouched:** the tree gain. Without it the cost is $89.
- **The price is volume.** Expected tonnes halve. If all 15.7 Mha were open, supply falls from about 0.59 to 0.19 Mt a year (ceilings, since not all is eligible).

**Two ways to fool the gate.** If holders hear of the programme they may hold back; the "does not know" row ($38.0) is a rough guide. And nobody joining may mean the land is unsuitable, not in need; we only lower the consent chance, from 80% to about 68% [A].

**What would settle it:** the register's entries under the 2026 method, each year to 2030, read beside fire maps; and lidar on old project borders for the tree gain.

## Changed after a first result

- The first search found $30.0 (lean) and $31.9 (full) at four years. Gate 1 ceilings below $30 were then added: $29.5 and $31.6 on the search draws.
- A six-year wait was $0.5 cheaper in the search. We kept four, the dearer figure.
- No input was changed.

## Limits

- Land that would have joined later earns no credit for the years before; this leans against the route.
- No source read says why this land is not enrolled. Publicly paid burning outside the scheme must be found by the desk screen and fire maps.
- Payments wanted for results-based contracts (OECD) could not be opened ([sources.csv](sources.csv)).

## Independent check (1 January 2027, second AI session)

AI check, not expert review.

**Confirmed.** Two reruns reproduced every CSV. Expected cost is all spending over all tonnes, stopped and refused draws included; waiting costs are counted, and both later costs and later tonnes are discounted. A separate short calculation with mean inputs gives $29.8 against $29.6, so the arithmetic holds. The untuned gate "go on only if the forecast beats the ungated figure" gives $31.0, so tuning the ceiling adds little; six years gives about the same.

**Not supported: how fast others join.** The 50% in four years comes from the first wave after the first method. The land still out is what that wave left: its share was 31% in a text drafted in 2019 and 33% in 2025 (definitions may differ), so hardly any of it joined in six years. The 2026 method may change that; one new registration in eight months does not show it. The operator is taken to believe the authors' speed:

| Others join, against the authors' speed | Expected, $ per net tonne |
|---|---:|
| As assumed | 29.6 |
| Half as fast (**carried**; full design 41.3) | **38.0** |
| A quarter as fast | 44.7 |
| Not at all within the wait (ungated 46.5) | 49.8 |

Half is a midpoint we judge, not a measurement. The same applies if holders hear of the programme and hold back.

**What the gate can learn.** It learns only a common level shared by all holders (two camps here). With need equal everywhere it still screens out joiners ($35.1, authors' speed). Holders who stay out for reasons unrelated to money are read as need: if 30% or 50% of them do, about $32 or $34 at the $28 ceiling (scratch test, not in the CSVs; their refusal of payment not added). **The twelve holders are not documented:** no source read lists who holds the land still out. With 1 or 3 independent holders: $36.8 and $33.3.

**Changed.** Carried expected (lean): 29.6 -> **38.0** (30-50); full: 31.7 -> 41.3; both ledger rows. Floor 2.15 and central 14.7 unchanged.

**How much of the fall from $46 is real.** About $8 of $16 at half speed; none if the remaining land stays out as it did from 2019 to 2025.

**For the summary page:** Waiting four years before paying for early savanna burning might lower the expected cost from about $46 to about $38 per net tonne (30-50), a paper case storing carbon for decades only, and the saving disappears if other landholders do not join the government scheme by themselves.
