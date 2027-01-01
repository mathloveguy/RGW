# Can learning bring a capture machine to $100, or $20?

> **Later findings (1 January 2027):** the owner's target changed to 3 % of today's cost by situation; no examined design meets it, expected or if it works ([3 % summary](../target3/README.md)).
>
> **Later findings (1 January 2027):** none of the passive or alternative paper machine designs examined is clearly cheaper than the study's hydroxide plant, and none has a defensible path below $50 ([passive design note](../passive_e20/README.md)).

AI model results from desk work, 1 January 2027. **Nothing was measured by us, nobody was contacted, no expert has reviewed this. A second AI session checked and corrected it ([below](#independent-check-1-jan-2027-second-ai-session)). Developers' targets are not results.**

Costs are 2025 US dollars per net tonne of CO2 taken from ordinary air and stored for 1,000 years or more (class A), capital at 7.5% a year, no credits or revenue. "Expected" counts failed plants: expected cost over expected tonnes. Tags: [S] read in an opened source, [D] computed here by [`buydown_e20.py`](buydown_e20.py) or in a sibling note, [A] assumed, [U] unverified. Untagged results are [D].

## Findings

1. **Learning alone does not reach $100, $50 or $20 here.** At 14 doublings (9,000 Mt a year of capacity, 18,000 large plants), where we stop, the expected cost is $245, and no learning draw of 20,000 is at $100.
2. **It reaches $500 after 4.5 doublings and $289 after about 11.** $289 is the paper cost of a mature plant. It takes about 2,900 large plants and $5.5 trillion spent above a $100 reference. One draw in four never gets there.
3. **The floor, a paper case, is about $110** (80% range $85-141). $20 lies below it, and almost always $50.
4. **Cheaper building shortens the path most.** Capital and the upkeep tied to it are 88% of today's cost.
5. **STRATOS may show the branch within two years,** by its output in months 7-12 after full start-up.

## The parts, and how each learns

$ per net tonne, from the first hydroxide plant in [machines_e20](../machines_e20/README.md). The parts sum to $917; that note's $916 draws 14.9% failures where this uses 15% ([parts.csv](parts.csv)).

| Part | Today | After 5 / 10 doublings | Learning per doubling, low / likely / high |
|---|---:|---:|---|
| Capital | 503 | 259 / 162 | 2 / 8 / 15% [A] |
| Capital of failed plants | 74 | 13 / 5 | chance falls from 15% to 2%; 5 / 20 / 50% of the gap closes [A] |
| Upkeep, labor, tax | 226 | 122 / 77 | fixed share of capital [A] |
| Energy | 57 | 38 / 31 | design use 0 / 2.5 / 5% [A]; price does not learn |
| Chemicals | 16 | 13 / 11.5 | 0 / 2.5 / 5% [A] |
| Transport, storage, monitoring | 41 | 34 / 32 | 0 / 0 / 2.5% [A] |
| **Total** | **917** | **478 / 318** | |

**No learning rate has been observed for air capture.** The choices rest on studies [S]: capital 5 / 10 / 15% for this design ([Young 2023](https://www.osti.gov/pages/servlets/purl/2424630)) and lower for most parts ([Sievert 2024](https://www.research-collection.ethz.ch/bitstreams/30b806a3-a7d2-4265-b2ed-d7edeab9911f/download)); variable cost 0-5%.

**Reliability.** Plants that run start at 0.65 of nameplate (0.55 counting failures) and move toward 0.60-0.92 [A]. The pace is assumed; the levels have evidence. In months 7-12, new plants handling solids [averaged 49% of design and gas and liquid plants 84%](https://www.osti.gov/servlets/purl/6207657) [S, RAND 1981], with major later improvement judged very unlikely without rebuilding. Flue-gas plants did better ([Boundary Dam](https://saskpower.com/about-us/our-company/blog/2025/bd3-status-update-q4-2024) 0.85 of design in its tenth year [S]; [Petra Nova](https://publications.ieaghg.org/insightpapers/2020-IP11%20DOE%20report%20on%20Petra%20Nova.pdf) 0.69 [D]). Mammoth, an air plant, runs at about 4% of nameplate, 40% of the installed units' net design [D]. The hydroxide process handles solids, so 49% may fit; today's figure would then be about [$1,190](../machines_e20/README.md).

## The buy-down

**Start:** 0.55 Mt a year of nameplate [A]. STRATOS is 0.5 of it and has stored nothing. Counting only running plants (0.05 Mt [A]) leaves the doublings unchanged and makes tonnes and dollars eleven times smaller. Years do not change if growth stays 26%; if 4.5 Mt is still reached in 2035, $289 comes about 2044, not 2062.

**Build rates.** *Pipeline:* [4.5 Mt a year by 2035](https://www.energyconnects.com/news/renewables/2026/september/carbon-removal-pioneer-climeworks-increases-co2-capture-sixfold/) [S], 26% growth a year, continued for decades [A]; BloombergNEF, its source, expects much of it not to be built. *Tenfold:* ten times those additions. Years are when a plant is ordered; first tonnes come about three years later.

| Cost of a new plant | Doublings (80% range) | Capacity, Mt/y | 0.5 Mt plants | Year, pipeline / tenfold | Spent above $100, $bn (80% range) | Above $20, $bn (80% range) | Average on the way |
|---|---|---:|---:|---|---|---|---:|
| $500 | 4.5 (3.2-7.1) | 13 | 25 | 2041 / 2033 | 87 (33-516) | 102 (39-608) | $575 |
| $289 | 11.4 (7.7-never) | 1,450 | 2,900 | 2062 / 2052 | 5,470 (468-never) | 7,430 (622-never) | $322 |
| $200 | not reached (11.5-never) | | | | | | |
| $100, $50, $20 | not reached in any draw | | | | 26,400 by 14 doublings | 38,900 | $269 |

- Spending covers all tonnes the plants built on the way deliver over 25 years, undiscounted.
- If yearly building never exceeds the pipeline's rate, $500 comes in 2056 and $289 after 2200.
- With endless doublings the path settles at $132 (80% range $101-168); 9% of draws get to $100 or less.
- The [learning note](../levers/learning/README.md) reached $100 for billions from a $516 price and 10,000 t, with every cost line falling.

## The floor (paper case)

No such plant exists or has been designed. $ per net tonne after unlimited learning ([floor.csv](floor.csv)):

| Line | Best | Middle | Worst |
|---|---:|---:|---:|
| Energy: 200 kWh reversible work [D], 40 / 20 / 13% efficient, clean power $20 / 35 / 60 per MWh [A] | 11 | 37 | 97 |
| Pipeline, storage, monitoring, registry [D] | 7 | 13 | 18 |
| Residual plant, $200 / 400 / 850 per yearly tonne [A] | 20 | 39 | 83 |
| Upkeep, 2 / 2.5 / 4.5% of that a year [A] | 5 | 12 | 45 |
| **Floor** | **42** | **101** | **243** |

- The simulated mean is $112: at or below $100 in 32% of draws, at or below $50 in almost none.
- With a plant that costs nothing the floor is $18-115, mean $48. Only there, with every other input at its best, is $20 met.
- The [best-defensible $165-184](../roadmap/README.md) lies above it. The residual plant cost is the weakest number here.

## What speeds it up

Each change alone, for reaching $289 on the pipeline (base: 2062, $5,470 billion above $100; [levers.csv](levers.csv)):

1. **Modular units, if capital then learns at 15%** (top of the range read; that modules deliver it is assumed): 2047, $190 billion. This ignores that today's small sorbent plant starts at $2,420.
2. **Next plants 25% cheaper to build** [A]: 2053, $670 billion.
3. **Energy at half price** [A]: 2060, $3,300 billion.
4. **Reliability gap halved per doubling** [A]: 2061, $4,300 billion. It matters more early, nearly halving the bill to $500. If reliability never improves, $289 is not reached.
5. **Half the chemicals** [A]: 2061, $4,500 billion. For a sorbent plant, half the sorbent use takes $2,420 to $2,210.

Fast learning, half-price energy and half the chemicals together reach $200 in 2051, not $100.

**The two-year test.** Full start-up of STRATOS was to begin about the end of 2026. Watch monthly CO2 in months 7-12 after it, against the capacity actually started. The cut-offs, 75% and 50% of design, are our choice [A]; for 500,000 t a year they are 31,000 and 21,000 t a month.

| Branch | A next plant ordered then | From output alone | $289 |
|---|---:|---:|---|
| Fast: 31,000 t or more | about $660 | about $760 | 2056-2061 |
| Slow: 21,000 t or less | about $1,500 | about $1,300 | 2067, or not reached |

The second column assumes, as the draws do, that a troubled plant was also a costly one. Months 7-12 are taken as the lasting level [A]. RAND makes the slow branch likelier.

## Rule

**To $20: no** in this model; it is below the floor for any plant in the assumed cost range. **To $100: not by learning alone** at any spending we tried; it needs a much simpler machine, and then learning on it.

**Our judged chances, not calculations,** that one real operation of 100,000 net tonnes a year meets the mark: $20, under 0.05% by 2040 and 0.1% by 2050; $100, 2% by 2040 and 5% by 2050. They sit close to the [outlook's](../outlook_e20/README.md), which we had read first, so agreement is weak evidence.

## Limits

One design is followed; a new one could start a new curve. The path burns gas while the floor uses clean power. Slow early output is left out ([$100-150 today](../machines_e20/README.md)). Some sources refused access ([sources.csv](sources.csv)).

`python3 -B buydown_e20.py` takes about 20 seconds. More: [path.csv](path.csv), [results.csv](results.csv), [ledger.csv](ledger.csv).

## Independent check (1 Jan 2027, second AI session)

**Held.** Two runs, byte-identical. The parts match machines_e20's draws (sum 916; its 14.9% failures against 15% here). Path rows recompute by hand. Young, Sievert, RAND and idcon match on re-reading.

**Corrected.** "[N]" tags replaced. Floor storage low now includes the pipeline (best 41.9 to 42.2); floor ledger rows marked paper. Mammoth's installed-unit share was net over gross (23% to 40%). Added the output-only milestone figures and the running-plants-only years.

**Weak points.** Reliability pace and residual plant cost are unsupported. The likely capital rate, 8%, is below Young's 10% for this design. The milestone cut-offs are chosen, not derived.

**Ruling for the summary page:** With no observed learning rate, a first large machine at about $900 reaches the mature paper cost of $289 only after some 2,900 large plants and $5.5 trillion spent above $100 a tonne, in the 2050s or 2060s on fast building, and one draw in four never does. Learning alone did not reach $100, $50 or $20.

**Not re-opened:** Boundary Dam, Petra Nova.

*Added 1 January 2027, after this check, by the first session:* lever, branch and parts runs used only the first 4,000 of the 20,000 learning draws, so the base read $5,370 billion there and $5,470 billion in the Findings. All runs now use all 20,000; small figures moved, no conclusion did.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Outlook since re-judged.** For machines with underground storage by 2040 the two models now give $20 at 0.005 / 0.01 % and $100 at 0.5 / 1 %, below the 'under 0.05 %' and '2 %' judged here, which were set after reading the earlier outlook ([re-judged outlook](../outlook_e20/README.md#re-judged-after-the-later-evidence-1-jan-2027-first-model); [second model](../outlook_e20/reasons_second.md)).
