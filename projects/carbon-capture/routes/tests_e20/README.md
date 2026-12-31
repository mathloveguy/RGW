# Which checks could still move an answer toward $20?

31 December 2026, corrected 1 January 2027 after an [independent check](#independent-check-1-jan-2027-second-ai-session). AI desk work: **a ranking of checks, not a result or a recommendation to spend.** Nothing was measured or expert-reviewed, and nobody was contacted. US$ (2025) per net tonne of CO2. Chances are AI judgments, from a sibling note [N] or made here [A]. [C] marks a conditional cost the checker computed with a sibling note's own model. No ledger (this prices tests, not routes) and no `sources.csv` (no outside source opened).

## Findings

1. **No test listed has more than a small chance, about 1% at most [A], of producing an expected cost of $20 or less for durable (class A) removal at a documented site.** The checker puts it at 0.3% at most. Two have any chance: an expert review that finds a large missed error or route, and a register screen that finds a works destroying about 600,000 t a year of alkali with bought acid. The largest documented stream is worth 32,200 on the same basis.
2. **The leading routes are mostly expensive, not merely unknown.** Fermentation CO2 loses only about $6-8 if its main unknown turns out well. Rosignano's wastewater still costs $433 with consent, and $176 even with unconditional consent (judged 3% likely).
3. **For a re-based target, the best-value checks are cheap:** an expert review, published costs of forest programmes, two sets of company filings, and one regulator question. Three of these five need no contact and no spending.

## What is price and what is ignorance

Two measures, because the notes do not offer one for every route. **P10** is the 10th percentile of simulated outcomes, defined the same way in every row. **Settled** is the expected cost once the named unknown goes well; the chance of that differs by row, so compare rows on P10 and read "settled" with its chance. Penalty is expected minus settled. All 21 rows: [split.csv](split.csv).

| Route (class) | Expected | P10 | Settled (what) | Chance | Penalty | Settled at or below $20 / 50 / 100 |
|---|---:|---:|---:|---:|---:|---|
| Fermentation CO2, Red Trail (A, plant CO2) | 74.7 | 67.7 | 68.4 (running costs in best tenth) [C] | 10% | 6 | no / no / yes |
| Fermentation CO2, pipeline (A, plant CO2) | 64.4 | 56.7 | 56.4 (fee in best tenth) [C] | 10% | 8 | no / no / yes |
| Wastewater, Rosignano (A) | 497 | 592 | 433 (any consent) | 20% | 64 | no / no / no |
| The same | 497 | 592 | 176 (clean consent) | 3% | 321 | no / no / no |
| Wastewater, 200,000 t/y, no such works (A) | 48.4 | 54 | 43.9 (any consent) | 20% | 5 | no / yes / yes |
| The same | 48.4 | 54 | 18.6 (clean consent, no acid leakage) | 3% | 30 | yes / yes / yes |
| Thin lime, humid, no site (A) | 109 | 90.9 | 91.8 (permitted, lime idle) | 21% | 17 | no / no / yes |
| Farm microbes (not shown) | 1,030 | 310 | 67 (1.43 t/ha/y certain) | 4% | 963 | no / no / yes |
| Slash piles buried (B) | 85.2 | 44.8 | 35.6 (three inputs favorable) | 3% | 50 | no / yes / yes |
| Ocean iron (B; research only) | 140 | 28.8 | 19.7 (blooms sink and export well) | 6% | 120 | yes / yes / yes |
| Forest, documented Acre pasture (C) | 52.5 | 31.8 | 35.6 (no failure, losses in best tenth) [C] | 8% | 17 | no / yes / yes |
| Forest, cheapest modeled land, no site (C) | 24.1 | 14.6 | 16.4 (the same) [C] | 8% | 8 | yes / yes / yes |

Wastewater's P10 exceeds its expected cost because the few large successes carry most of the tonnes.

The three "yes" rows at $20 are not passes. Fermentation CO2 is not air capture and counts only if the owner accepts it. A western Amazonas forest case is $36.5, with no land area found.

## The checks

Cost is cash plus **paid** person time ($75 an hour, floor $1,000) [A]. For the checks marked "AI", a further AI session could do the work with no cash cost. "Chance" is of the check's own pass mark, not of $20: first the plan author's, then the checker's. **[N]** means the cited note gives the author's figure; **[A]** means the author judged it. Reasons and owner actions: [tests.csv](tests.csv).

| Check, cost, time | Pass / stop mark | Chance: author; checker | Expected after pass / fail | Who can do it | Rank, re-based: author; checker |
|---|---|---|---|---|---:|
| **Desk** | | | | | |
| D1 Gevo filings, Red Trail running costs; $1k, 1 day | $65 or less / $75 or more | 0.2 [A]; 0.03 | about 65 / 75 to 90 | AI | 1; 3 |
| D2 Green Plains filings, pipeline fee; $1k, 1 day | fee $15 or less / $30 or more | 0.15 [A]; 0.01 | 53-56 / 73-89 | AI | 2; 5 |
| D4 Filed costs of forest programmes; $2k, 1 week | two at $30 or less, all-in / none | 0.15 [A]; 0.07 | class C 20-30 / 53-96 | AI | 4; 2 |
| D5 Person opens refused effluent files; $1k, days | load over 100,000 t/y / no larger | 0.02 [A]; 0.01 | about 86 or less / unchanged | owner opens files | 6; 6 |
| D3 Register screen for larger alkaline streams; $5k, 2 months | a 200,000 t/y works / none over 32,200 | 0.03 [A]; 0.01 | 48 (20.0 at 600,000) / 497 | AI for web pages; download approval for registers | 8; 9 |
| D6 Idle-lime paper trail; $9k, 1.5 months | 0.8 Mt/y and 2,000 ha / under 0.4 and 500 | 0.05 [N]; 0.05 | 92 humid / no site | AI for bulletins; download approval or $2k for images | 9; 8 |
| **Needs contact: the owner's decision** | | | | | |
| R1 Expert review of the whole study; $2k, weeks | headline error found / none | 0.5 [A]; 0.5 | direction unknown / firmer | contact, fee | 3; 1 |
| C1 Ask a regulator about alkaline discharge; $1k | not a plain no / no | 0.4 [N]; 0.4 | Rosignano about 480 [C] / closed | contact | 5; 4 |
| W1 Blind re-assay of archived trial soil, if any; $3k | gain reproduced / vanishes | 0.3 [A]; 0.08 | little change / toward 6,400 | contact, money | 7; 7 |
| **Paid work** | | | | | |
| P3 Outdoor lime boxes; $35k, 8 months | best 45% / under 40 t/ha/y | 0.45 [N]; 0.45 | lime 80-115 / no lower | money | 10; 10 |
| P7 Engineering quote for a cheaper ethanol design; $50k | about $35 / near present | 0.05 [A]; 0.05 | 30-37 / 75 | contact, money | 11; 11 |
| P5 Leachate column; $15k | 20 mmol/L / under 10 | 0.15 [N]; 0.15 | 175 / no lower | money | 12; 12 |
| P8 Kiln or burial measurement, only if class B counts; $30k | $50 or less / no gain | 0.05 [A]; 0.03 | 36-90 / 85-157 | money | 13; 13 |
| P4 Core a lime heap; $24k | fresh / carbonated | 0.75 [N]; 0.5 | 248 / no lower | money | 14; 14 |
| P1 Titration year at Rosignano; $150k, 14 months | 100,000 t/y / 32,200 or less | 0.02 [A]; 0.002 | 86 / 497 | money | 15; 16 |
| P6 Film-machine sheets and lagoon; $35k | both work / either fails | 0.06 [N]; 0.06 | 208 / no lower | money | 16; 15 |
| P2 Split-field microbe trial; $770k, 2 seasons | gain 1.2 t/ha/y from silicate / none | 0.04 [N]; 0.04 | 67 at best-shown gain / closed | money | 17; 17 |

Effluent loads here are "net-equivalent": net tonnes before carbonate, acid and consent losses. One-to-one alkali is 1.5 times larger, so the site note's "about 50,000 t" is 32,200 here, and its 374,000 net t after losses is about 600,000 here.

**What each group could still learn**

- **A further AI session, no contact, spending or download approval:** D1 (US regulator copies of Gevo's filings, not recorded as tried), D2, D4, and the web-page parts of D3 and D6. None can reach $20 for durable storage, except D3 in principle.
- **The owner's approval or a few minutes of the owner's time:** bulk discharge registers for D3 and images for D6 (downloads); D5 (opening files that refuse machines).
- **Contact or money:** R1, C1, W1 and all of P1-P8.

## How they are ranked

- **For $20:** chance of a class A, documented-site expected cost of $20 or less, per $1,000. Only R1 (0.0025) and D3 (0.002) score above zero on the author's chances [A]; the checker has R1 at 0.0015 and D3 at 0.0002.
- **For a re-based target** (durable near $50-80, or short-lived near $20-30): chance of changing what the owner does, per $1,000. All judged here, so near scores mean little.

**Do not buy these for the $20 target; whatever they find, they cannot pass:**

- **D1, D2:** Red Trail's capital alone is $23; a free pipeline would still leave $40.
- **D4:** forests store for decades, not 1,000 years.
- **D5, C1, P1:** Rosignano's best case is $27 with consent granted, and $20.5 even if every tonne of acid in its soda-unit table went to the outfall.
- **D6, P3, P4, P5, P6:** their passes leave about $80-270. Some have paper best cases under $20 ($12.7-19.6), but only with every input favorable and no documented site.
- **P7:** every design change together gives $24-31 on paper, and the lowest judged plausible is $30.
- **P2, W1:** even a perfect test has about zero chance of $20 at expected prices [N].
- **P8:** slash, biochar and buried wood are class B, and no short test shows 100 years.

## When to stop searching

**Proposed rule [A]: stop broad searching for a durable $20 route now.** The grounds:

- Four searches and tonight's re-pricing found no documented site at an expected $20.
- Floors are high. Compressing and injecting 1 Mt a year is expected to cost $30.7 before capture, so injecting routes need a different cost structure, not another candidate. In-place monitoring is $9.8 at 1 Mt and $18.5 at 0.1 Mt; after net factor and overhead that leaves $6.6 and nothing.
- The cheapest durable or century-scale tonne found offered for sale is about $87 (biochar, class B).

Model a new idea only if it passes three desk gates: carbon or reactive material already collected or moved; after-capture floor under $20; a named site with a best case of $20 or less. D3 can run as a bounded last check.

**What should reopen the search** ([reopen.csv](reopen.csv)). The plan named only the first, at 700,000 t.

| Finding | Class | Expected cost |
|---|---|---|
| A named works destroying about 600,000 t/y of spare alkali with bought acid | A | 20.0 at today's consent odds; 17.8 at 700,000 |
| A works of about 200,000 t/y that **already holds** unconditional consent | A | 19.9, just passing [C] |
| An audited all-in cost, or an unsubsidized delivered price, at $20 or less for 1,000-year storage | A | as reported |
| A trial showing 4.8 t CO2/ha/y from silicate on farmland (3.5 at 2 million ha) | not shown | 20 |
| An idle reactive solid already moved on site, 1 Mt/y, taking up 126 kg CO2 per tonne (about 200 at expected monitoring costs); or organic slurry of 335 kg CO2/m3 at a disposal field | A | about 20 at central costs: reason to model, not a pass |
| A fermentation plant with a disclosed all-in cost of $20 or less | A, plant CO2 | counts only if the owner accepts it; near $30 would move a re-based target only |
| Iron blooms shown to sink reliably, with a legal route | B | 19.7 |
| A named forest programme with an observed all-in cost of $20 or less and measured standing tonnes | C | as reported |

**The first is close to impossible in the two sectors sized.** At the site note's alkali rates, 600,000 t needs a soda works making 7-28 Mt a year (Rosignano makes 0.68; the world makes 52 by this process) or at least 50 Mt of alumina (world 150) [D on N]. The second needs at least 2.4 Mt of soda ash. Other sectors were not sized.

## Limits

- "After pass" figures come from sibling models, some for a different mark; D1 and D2 are simple arithmetic on them. "No lower": the note does not price the failure.
- "Settled" rows rest on different chances (3% to 75% in the full file), so they do not rank the routes.
- Red Trail is $74.7 in the rebuild and $77.0 in the corrected plant note. Supply at $75 is 0.66-0.8 Mt a year, zero at $50.
- D4 is partly done: [the forest reconciliation](../replication/reconcile_forest/README.md) lists real programmes at $11-32, mostly omitting land or losses.
- Chances marked [A] are one AI's judgment; changing them changes the order.

Reproduce: `python3 -B tests_e20.py` writes `split.csv`, `tests.csv`, `reopen.csv` and `figures.csv`, which hold every number above with its source note.

## Independent check (1 Jan 2027, second AI session)

An AI check, not expert review.

**Confirmed.** Two runs of the delivered script exit 0, with CSVs byte-identical to each other and to the files. Expected costs match their notes. The central statement holds test by test: no check here, except R1 and D3, can by itself leave an expected $20 for class A at a documented site ([tests.csv](tests.csv), last reason column). It holds for three different reasons: a best case above $20, a pass that still leaves $30 or more, or storage shorter than 1,000 years (D4, P8).

**Corrected.**

| Item | Old | New | Why |
|---|---|---|---|
| Wastewater "if consent were certain" | $176 and $18.6, chance 20% | same costs, chance 3%; $433 and $43.9 at 20% | the low figures assume unconditional consent, and $18.6 also no acid leakage |
| C1, after "not a plain no" | $176-433 | about $480 | half of those answers still end in refusal [C] |
| Split table | P10, a zero fee and conditional figures in one column | P10 for every row, plus a labeled "settled" column | rows were not comparable |
| Pipeline, resolved well | $40.3 (zero fee) | $56.4 | zero lies outside the note's own $12-35 range |
| Works that would pass | 700,000 t against "about 50,000" | 600,000 against 32,200 | crossing point computed; the two were on different bases |
| D2 pass / fail | $40-57 / $73-78 | $53-56 / $73-89 | fee ranges of the two notes |
| Red Trail in the plant note | $74, P10 $64 | $77.0, P10 $67.8 | that note was corrected |
| Ethanol, all design changes | $23-31 | $24-31 | same |
| Microbes, chance | at most 9% | 4% | silicate origin (40%) was left out |

**Chances.** Of the author's top ten, the cited notes support three (C1, D6, P3); the other seven are the author's judgment. Mine are lower for D1 and D2: only 3-4% of simulated Red Trail outcomes are at $65 or less, 5% of the assumed fee range is at $15 or less, and annual reports already opened gave neither number. **The top five are the same checks in a different order:** R1, D4, D1, C1, D2 (author: D1, D2, R1, D4, C1).

**Weak points.** Both sets of chances are judgment by models from one developer. "Per $1,000" means little for work an AI can do free. "Would change what the owner does" is a guess about the owner. The [C] figures use 60,000 draws. The size arithmetic covers soda ash and alumina only.

**For the summary page:** For the $20 durable target nothing on this list is worth buying; if anything is done next, expert review is the only check with a real chance of changing the conclusions, and it is more likely to correct figures than to find $20. Without spending or contact, a further AI session could still read company filings on ethanol-plant costs and published forest-programme costs, which would sharpen a re-based target ($50-80 durable, $20-30 for decades) but cannot produce a $20 durable route.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Forest figures moved.** The Acre row ($52.5 expected, settled $35.6) and '$11-32' predate the corrected [forest reconciliation](../replication/reconcile_forest/README.md): Acre $63 expected, real programmes $11-31 partial and roughly $19-52 all-in. The row was not recomputed.
- (1 Jan 2027 session) 'Red Trail's capital alone is $23' includes assumed site studies; the [rebuild](../replication/fermentation/README.md) now gives $21.5.
