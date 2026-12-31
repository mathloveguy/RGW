# Ocean fertilization: blind rebuild

**Blind AI rebuild, then checked and corrected by another AI session. Desk work: no measurement, no expert review.** `frozen.csv` was written before the study's ocean notes were opened and is unchanged. `python3 -B replication.py` writes `results.csv`, `comparison.csv` and `ledger.csv`. Links: `sources.csv`.
Tags: [S] read in an opened source, [D] derived, [A] assumed, [U] search excerpt. All costs are AI calculations [D] on [S] and [A] inputs.

## Verdict

- **The study's conclusion holds: no defensible case for ocean iron, phosphate or urea reaches $5 per net tonne.** The iron figures from $1.13 to $4.80 are paper cases: each stacks the best value of every input.
- **The lowest iron figure I would defend is about $16** (10-26 with the area one ship monitors), and it still assumes that every bloom sinks like the single best experiment.
- **Nothing is class A.** Iron is class B only for the share still out of the air after 100 years; most sunk carbon is class C.

## Results (2025 USD per net t CO2)

| Case | Study | Frozen | Checked | Class |
|---|---:|---:|---:|---|
| Iron, 100 years, worst | no net removal | 1,470 | **no net removal** | none |
| Iron, 100 years, central | 51 | 40 | **161** | B for the counted share |
| Iron, 100 years, best defensible | none given | none given | **16** | B for the counted share |
| Iron, 100 years, stacked paper case | 4.80 | 1.13 | 3.34 | not a result |
| Iron, all carbon below 1,000 m, central / paper | 314 / 2.35 | not modeled | 314 / 2.35 (study's) | B |
| Iron, 1,000-year count, worst / central / best | not computed | none / none / 1.95 | **none / none / 25** | not shown to be A |
| Phosphate, worst / central / best | none shown / 100 / 25 | 1,350 / 113 / 34 | **none shown / 107 / 34** | B in one model |
| Urea, worst / central / best | 2,200 / 226 / 37 | none / 282 / 94 | **none / 270 / 110** | B only if re-used |

1,000-year counts, on assumed retention [A]: phosphate $172 central, $42 best; urea $1,260 and $151.

## Iron: the chain

- **Bloom.** Seven experiments removed a median 0.81 mol C/m2 (9.7 t C/km2); the largest 1.3 [D from S].
- **Carbon per iron.** 5,600 mol of carbon drawn down per mol of iron on average [S]; exported carbon per iron was 3,257 in one experiment [S]. The 17,200 behind the paper case is from natural fertilization at Crozet (range 5,400-60,400) [S].
- **Sinking.** Of 13 experiments only EIFEX saw iron-induced deep export [S]. Its abstract says at least half the bloom biomass sank far below 1,000 m, on evidence with "important uncertainties".
- **Refill from the air.** One 100-year Southern Ocean model gives 59 Gt taken up for 154 Gt sunk, or 0.38, after 20% leakage outside the region [S]. Short one-off fertilization gives 2-12% [S].
- **N2O** offsets 5-9% of net uptake in that model [S], 13% elsewhere [S]. Methane is small in the same model (under 1%) [S].
- **Per km2.** Median bloom x half sunk is 17.6 t CO2/km2, inside the 10-20 t a published design expects at 200 m [S]. Net: 6.3 t/km2 best, 2.5 central.

**Costs in the $16 case:** monitoring $7.9, ship $3.7, overhead $1.9, iron $1.1, registry $1, permit $0.8.

## Which inputs of the paper case are real?

| Input | Paper case | Status |
|---|---|---|
| Carbon sunk per km2 | 3.7 (frozen), 0.65 (3.34 case) mol/m2 | natural bloom; or the largest bloom x the one deep export |
| Still out at 100 years | 55% | assumed, above the 38% in the model |
| Carbon per iron | 17,200 | natural bloom, favorable |
| N2O | 2% of sunk carbon | favorable end |
| Doses, ship price, transit | 1, $25,000/day, 1.2 | assumed, favorable |
| Monitoring | $10M a year over 500,000 km2 | assumed; never shown to verify a tonne |

## What moves the $16 most

| Change | $/t |
|---|---:|
| Research-grade monitoring: $32M a year on 10,000 km2 | 606 |
| One bloom in four sinks like EIFEX, the rest store nothing | 66 |
| Ship monitors 100,000 / 500,000 km2 instead of 200,000 | 26 / 10.5 |
| Air refills 51% / largest bloom every time | 12 / 11 |

**The largest single change is the area over which monitoring is spread.** Even free monitoring leaves $7.4. A 10,000 km2 patch stores about 63,000 t net at best, so $1 per tonne buys about one ship-day. The published design needs tracers, sediment traps, gliders, floats and a control over months, and asks $160M for five years [S]. Air uptake, downstream nutrient robbing and return over a century can only be modeled.

## Storage class

- **Released near 100-200 m: class C.** Global median return time is 21 years at 208 m; 15% is left after 50 years [S]. On a normal sinking profile 25% is left after 100 years [S].
- **About 1,000 m: B in the Pacific, C to B elsewhere.** Medians run from about 30 years near Bermuda to 400 in the North Pacific [S].
- **2,100 m and the sea floor: B.** The global median is 508 years at 2,100 m. Medians above 1,000 years occur only in the North Pacific below 2,500 m [S]. Only carbon buried in sediment could be A, and no fertilization experiment measured that share.

## Phosphate and urea

- **Phosphate.** 27 used one model's best-year uptake; the same model's cumulative 61% gives **34**, and 51% raises the central 95 to **107**. It also assumes nitrogen fixers use 90% of the phosphate, which no trial has shown, so read 34 as conditional.
- **Urea.** 270 and 110 stand only if added nitrogen keeps working for a century. If it works once (25% kept), the best case is about $1,770 and the central case removes nothing. The study's $37 is too generous.

## Published low figures

- **$3.58** (electrochemical iron): $60,000 of hardware divided by an assumed 16,760 t CO2 [S]. It leaves out logistics, monitoring, deep export, N2O and air uptake.
- **About $2** (Emerson 2024): $7 per tonne of **carbon**, before verification, which raises cost 3-4 times [U]: $6-8 per tonne of CO2.
- **Best published full engineering estimate:** $25 at best and $205 as the base case; no research vessel at $25 [S]. At a 7.5% capital charge its base case is $162 [D], close to my central.

The study's "with logistics and monitoring it is at least $11-15" **holds as arithmetic**, but accepts a removal nobody measured and omits a registry fee and mooring. On the study's central physics it is $261.

## Law

The 2008 and 2010 London Convention/Protocol decisions, not binding in themselves, allow only legitimate research. The 2013 amendment had nine acceptances in October 2025 [S] and was not in force in November 2026 [U]. It bars financial gain from an experiment [read in the study's note]. A commercial project would need the Parties to allow non-research placement, then a national permit.

## Are the study's ocean tests worth buying?

**No, for the $5 question.** O1 ($160M, repeated deep export) would leave only paper cases below $5. O2 ($1.5M, carbon-to-phosphorus ratio): a pass at 333 still gives $18-23.

## Independent check (31 Dec 2026, second AI session)

- **Confirmed:** the original CSVs reproduced byte for byte; frozen values match; the ledger header is right; 0.38, 20% leakage, 5,600, 3,257, 17,200 and the return times were found in the sources.
- **Corrected:** iron central 51-161 -> 161; best defensible added (16); 2.35 relabeled: it counts carbon below 1,000 m and is not a 1,000-year figure; phosphate 95 / 27 -> 107 / 34; acceptances six -> nine; "lowest credible" iron in the ledger 1.13 -> 16; iron net factors now include N2O (best 1.0 -> 0.96, central 0.98 -> 0.81).
- **Removed, not found on rereading:** "200,000 in older assumptions" and air refill "over 80%".
- **Not checked:** the EIFEX and Emerson full texts, the Kerguelen export figure, the C:P 355 case, upwelling.
- **For the summary, main test (class A):** "No ocean fertilization case stores carbon for 1,000 years; counting only what might remain that long, iron removes nothing in the central case and costs about $25 per tonne at the most favorable."
- **For an owner who accepts class B:** "Iron would cost about $160 per tonne centrally and $16 at the lowest defensible, if every bloom sank like the single best experiment; figures below $5 are paper cases, and only research is currently allowed."

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Sinking biomass in oxygen-free basins, later note.** [anoxic_e20](../../anoxic_e20/README.md) prices bagasse sunk in the Orca Basin: expected $256 a net tonne on a 100-year reading, floor $34; storage class unproven and only a research trial is permitted.
