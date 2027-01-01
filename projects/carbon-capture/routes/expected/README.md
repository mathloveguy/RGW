# Which route has an expected cost of $20 or less?

> **Later findings (1 January 2027):** no cheaper slash or wood burial design was found; $85 stands for its own design, and would be about $109 if each trench were checked ([slash design note](../slash_design_e20/README.md)).
>
> **Later findings (1 January 2027):** ocean iron designed with refusal and a trial counted is expected at about $168, not $140 with 6% of draws at or below $20 ([iron design note](../iron_design_e20/README.md)); dry-stored mill residue, $120-203 in paper cases with durability unproven, is no cheaper than buried slash ([vault note](../vault_e20/README.md)).
>
> **1 January 2027, later finding:** several figures here moved: Rosignano $605 not $497; ethanol about $75 at the best documented plant; forest $77 Acre and $29 modeled land; capture machines $916 (first plant) ([consent note](../consent_e20/README.md); [hub study](../hub_e20/README.md); [standing note](../standing_e20/README.md); [machine note](../machines_e20/README.md)). Details are in dated lines at the end of this note.
>
> **Later findings (1 January 2027):** Magadi soda brine, pruned here without a full estimate, is now estimated: expected about $560 a net tonne ($420-590), floor $38; the verdict does not change ([Magadi note](../magadi_e20/README.md)).
>
> **Later findings (1 January 2027):** pruning by best case left 27 routes with a real place without an expected cost; coarse figures for them, from about $600 upward and possibly several times too low, are in [pruned_e20](../pruned_e20/README.md).

31 December 2026. AI desk simulation on the sibling notes' own models, checked by a second AI session (end). Nothing was measured by us and no expert has reviewed it. Costs are 2025 US dollars per net tonne of CO2, before credits or product income. Tags: [S] read in the source, [N] from a sibling note, [D] derived, [A] judged here.

## The test

The target is **an average expected cost of $20 per net tonne, not a best-case cost**. Add up what a programme is expected to spend in a year, including on projects that are refused or fail. Divide by the tonnes of CO2 it is expected to remove from the air and keep stored, after its own emissions. A route passes only if that is **$20 or less at named or documented sites, for a stated number of tonnes a year**.

- This is total expected cost over total expected net tonnes, not an average of cost-per-tonne figures.
- What an operator chooses (passes, layout, size) is set to the cheapest option tried. What nobody controls (nature, prices, permits) is averaged over a stated spread.
- An unproven effect carries a chance of removing nothing.
- The headline needs storage for 1,000 years or more (class A). Shorter storage is listed apart.
- A hypothetical site can show what would be needed. It cannot pass.

The "central" figures in the earlier $5 study were **not** expected costs. Each was one calculation with middle inputs, many of them assumed, often with an unoptimized design and usually with permission granted and the effect taken as real. An expected cost should not be below a route's best case, so a route whose best-defensible figure is above $20 cannot pass without a new design.

A permit refusal is learned *before* building, so only study money is lost ($0.5 million; for wastewater, the site note's desk and application stages). A failure in nature is learned *after* building, so the full cost counts.

## Answer

1. **No examined route that takes CO2 from ordinary air has an expected cost of $20 or less at a documented site.** Documented supply at an expected $20, $50 or $100 is zero.
2. **No case in the table is under $20, paper ones included.** The best documented wastewater site, Rosignano, is **$497** for about 760 expected tonnes a year. That figure is taken from the site-level note [effluent_sites](../effluent_sites/README.md), the place for real sites. A hypothetical works with 100,000 t a year of spare alkali is **$86**, and one with 200,000 t is **$48** (about 11,600 expected t a year).
3. **Only a much larger paper works passes the price.** On the same model it takes about 700,000 t a year of alkali ($17.8; [what_if.csv](what_if.csv)). The site note found no documented stream above about 50,000 t [N].
4. **Doubling every judged chance does not change answer 1.** The 200,000 t paper works falls to $44, and to $19 only with consent certain and no acid leakage. Rosignano is $309 under generous consent weights and $176 with consent certain ([doubled.csv](doubled.csv)).
5. **Permission and whether an effect is real matter more than engineering detail** for most routes.

## Results

"None" is the share of draws with no removal, refusals included. P10 and P90 are the 10th and 90th percentiles; a dash means no removal. "If built" leaves out refused projects. All rows: [results.csv](results.csv).

| Route, deployment | Expected | Median | P10-P90 | None | ≤$20 / $50 / $100 | If built | Earlier central; best | Main unknown |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **Class A, from air** | | | | | | | | |
| Wastewater, Rosignano ([site note](../effluent_sites/README.md))¹ | **497** | - | 592 to - | 83% | 0 / 0 / 0.3% | 433 | 87; 27 | consent |
| Wastewater, 200,000 t/y, hypothetical¹ | **48** | - | 54 to - | 81% | 2 / 9 / 16% | 44 | 12; 6.3 | consent |
| Wastewater, 100,000 t/y, hypothetical¹ | **86** | - | 94 to - | 81% | 0.1 / 3 / 11% | 77 | 19; 10 | consent |
| Wastewater, 20,000 t/y, hypothetical¹ | **360** | - | 373 to - | 81% | 0 / 0 / 1% | 316 | 68; 31 | consent |
| Thin lime, humid, 25,000 ha, hypothetical | **109** | - | 91 to - | 79% | 0 / 2 / 11% | 92 | 79-82; 12.7 | unlined allowed |
| Thin lime, dry, 2,000 ha | **162** | - | 139 to - | 79% | 0 / 0.4 / 5% | 135 | 116; 17.5 | unlined allowed |
| Lime pools, humid / dry | **154 / 332** | - | 145 / 312 to - | 83% | 0 / 0.2 / 4% (humid) | 130 / 279 | 124-542; 13-49 | no liner needed |
| Film machine, every lever tried | **244** | 221 | 133 to - | 15% | 0 / 0 / 3% | 208 | 219; 19.6 | cost of unbuilt machine |
| Recirculated leachate | **280** | 270 | 89 to - | 15% | 0 / 2 / 13% | 238 | 232; 13 | is uptake additional |
| Old lime heaps | **331** | 879 | 135 to - | 48% | 0 / 0.1 / 4% | 246 | 236; 21.5 | permission; is lime fresh |
| Farm microbes, 200,000 ha ([field data](../microbial/fieldcheck/README.md)) | **1,030** | - | 310 to - | 84% | 0 / 0.4 / 4% | - | 224 if real; 17 | is the effect real |
| **Class B, 100 years or more** | | | | | | | | |
| Forest slash piles, 1 Mt/y dry (11 US forests hold about 1.15, modeled [N]) | **85** | 82 | 45 to - | 16% | 0 / 16 / 61% | 73 | 77; 11 | would pile have burned |
| Ocean iron | **140** | - | 29 to - | 70% | 6 / 16 / 24% | 140 | 161; 16 | does carbon sink |
| Field biochar | **150** | 151 | 91-252 | 0% | 0 / 0.1 / 15% | 150 | 112; 20-26 | small cost lines |
| Buried wood | **157** | 146 | 81-6,390 | 9% | 0 / 0.2 / 24% | 157 | 72-91; 25 | decay in 100 years |

¹ Wastewater rows use the site note's weights (consent granted 3%, with costly conditions 17%, refused 80%), its staged spending, method work, acid leakage (15%), carbonate share and calcium carbonate losses. "If built" there means consent with or without conditions. The hypothetical sizes are alkali measured at the works, before those losses. Rosignano's P10 exceeds its expected cost because the few large successes carry most of the tonnes. **Sensitivity only:** the first version of this note used a 15% all-or-nothing consent without those lines and got $175 (Rosignano), $34 (100,000 t) and $19.6 (200,000 t) ([what_if.csv](what_if.csv)).

Coarse three-case averages, weights 0.3 / 0.5 / 0.2 [A]: shore slag about $101 (best $33), red mud farming about $86 (best $20.3). Both fail on their best case.

**Pruned.** 29 of the 31 rows in [prune.csv](prune.csv) have a best case above $20, so they cannot pass without a new design. They include every air machine (best $56-222), mine tailings ($33-44), river limestone ($25), Magadi soda brine ($30) and Sargassum ($25, class B). Closest are red mud ($0.3 over) and lime heaps ($1.5). The other two, slash piles and iron, are simulated above.

**Forest regrowth** (class C, decades) is in [renewal](../renewal/README.md): expected $12.5 on the cheapest modeled land under its own assumptions and about $28 under a second model's, with no documented site.

## What the back end alone costs

Before any capture, compressing and injecting is expected to cost **$31 at 1 Mt a year and $99 at 0.1 Mt**. So a route that injects its CO2 at these scales fails before capture is paid for. Monitoring and registering an in-place route costs **$9.8 at 1 Mt and $18.5 at 0.1 Mt**. That leaves a small in-place route $1.5 for everything else.

## Ethanol fermentation CO2: kept apart

**Biogenic point source, not direct air capture.** It counts only if the owner accepts plant-captured carbon. Class A.

**For plant-level figures use [biogenic_e20](../biogenic_e20/README.md), which supersedes the rows here** [N]. It gives $74 expected for Red Trail, $81 for three plants with reported capital and $66 for seven built or permitted sites. Its supply is zero at $20 and $30; at $50 it is zero with reported capital (0.69 Mt a year only by adding one modelled plant), and 0.79 Mt at $75. It also finds that 58% of Red Trail's net tonnes are already claimed in fuel markets. A further blind rebuild was still running when this was written.

The two differ mainly because that note adds monitoring, post-injection care, assurance, land, decommissioning and remediation (about $16 per net tonne at Red Trail) and counts 139,000 net tonnes achieved rather than a draw around design capacity.

This note's coarse cross-check of six named works ($56 to $102, $80 together for 1.26 Mt a year; [ethanol.csv](ethanol.csv)) should not be quoted plant by plant. An earlier figure of about 1.2 Mt a year at $50 rested on unnamed works and guessed storage sites; it was not documented supply and has been removed.

## Would a cheap test change this?

| Test | Good result | Chance | Expected cost after |
|---|---|---:|---:|
| Regulator's answer | consent, with or without conditions | 20% [N] | 200 kt 44; 100 kt 77; Rosignano 433 |
| L3 outdoor boxes, $35k | uptake in best 45% | 45% | lime 80-115; pools 124-266 |
| L2 core a lime heap, $24k | heap fresh and unsold | 75% here; 20% in [tests](../tests/README.md), for a stricter mark | 248 |
| H1 leachate column, $15k | water stays strong in the field | 15% here; 40% in tests, for the column only | 175 |
| C2 sheets and lagoon, $35k | both work | 6% here; 10% in tests | 208 |
| 20-field blinded microbe trial, about $0.8M [N] | gain measured | - | about 0% chance of $20 or less ([fieldcheck](../microbial/fieldcheck/README.md)) |

The free field-data re-analysis (M1) has been done; it left the microbe's prior almost unchanged. None of these, on a good result, brings a class A air route under $20 at the sizes shown.

## What would have to be true

Most to least plausible [A]:

1. **A works has about 700,000 t a year of spare alkali and applies to stop neutralizing**, at the site note's consent odds. No such works is documented.
2. **Ethanol (not air capture):** [biogenic_e20](../biogenic_e20/README.md) judges about $30 the lowest plausible by 2035; $20 needs nearly every favorable change at once and cheaper money [N].
3. **Iron blooms reliably sink:** $19.7 if export is also in its best fifth (about 6%), class B.
4. **Microbes proven real and large:** at expected prices, a silicate-sourced gain of about 4.8 t CO2/ha a year on 200,000 ha, or 3.5 on 2 million ha [N]. The priors give such gains little weight.
5. **Thin lime with every input in its best tenth:** $16 humid, $22 dry. Far less than one in a million.

More cases: [what_if.csv](what_if.csv).

## How far to trust it

- **Model check.** At each note's central and best inputs the script returns the note's figure within 1%. The typical ethanol works reuses a checked model and was not checked separately. The hypothetical wastewater rows run the site note's own functions.
- **Numerics.** 200,000 draws per route, fixed seed; the estimated Monte Carlo error is under 1% ([results.csv](results.csv)). Test, spread and what-if runs use 40,000, except the two checker sensitivities (200,000).
- **Judgment dominates.** Chances of consent (20% for wastewater, 3% of it unconditional), unlined lime (25%), idle lime (85%), the untested film levers (25-40%) and similar have no data behind them. So does the microbe prior. Every input and its tag is in [inputs.csv](inputs.csv).
- **Spread.** Halving or doubling the odds or spread of an unknown ([spread.csv](spread.csv)) moves 200 kt wastewater between $44 and $54 and thin lime between $100 and $186. Generous and skeptical microbe priors give $278 and $6,400.
- **Liners.** Building with the cheapest liner instead of walking away costs $433-700 for lime pools and dry thin lime.

Run `python3 -B expected.py` (about 30 seconds). It reads sibling scripts and the microbe result, and writes only here.

## Independent check (31 Dec 2026, second AI session)

An AI check, not expert review.

**Confirmed.** Two runs of the delivered script exit 0 in 29 seconds, all CSVs identical to each other and to the files. The sibling scripts, rerun in a copy, give the thin-lime (79/82 and 117/116; 14.5/12.7 and 19.9/17.5), pool, wastewater and leachate figures the script uses. Ratio of expectations, percentiles with "no removal" last, seed and 200,000 draws follow the rules. Class B, fermentation CO2 and capture-free floors are not in the air-capture supply.

**Corrected.**
- **Film machine $161 -> $244.** The unbuilt machine's cost was drawn only between its best and central values. It now spreads equally on both sides of central.
- **Microbes $1,540 -> $1,030:** the prior block is replaced by the [field-data result](../microbial/fieldcheck/README.md), so the two notes agree.
- **Biochar $147 -> $150:** kiln soot, included in the biomass note's reconciled figures, was missing.
- **Lined pools:** the simulated lined design counted $1/m2 of earthworks twice ($423 against the note's $398). The chosen unlined designs are unaffected.
- **Supply:** 100 and 200 kt wastewater are alternative sizes of one paper works and were added together. The fermentation supply from unnamed works was removed.
- **Wastewater, after the site note was settled:** Rosignano $175 -> $497 (taken from it); 100 kt $33.7 -> $86; 200 kt $19.6 -> $48; 20 kt $133 -> $360. The 12% share of 200 kt draws at or below $20 is now 2%. Paper supply at $20 is now zero, and about 11,600 t at $50 and $100.
- Fermentation rows are labeled and marked superseded; the forest line in "Pruned" now gives both figures.

**The two inputs that matter most** (see results.csv and spread.csv) are mostly judgment [A]: consent (wastewater, with runaway minerals or load size); permission and idle lime (lime and pools); permission and freshness (heaps); additionality and price level (leachate); unbuilt-machine cost and idle lime (film); whether the effect is real and its size (microbes). In class B: whether slash would have burned [A] and how long it stays buried [N]; decay of buried wood [N, widened A]; price level and methane (biochar); whether carbon sinks [A] and price level (iron). The notes supply the magnitudes; the chances are not measured.

**Weak points.**
- Rosignano's load is inferred. The consent weights are judgment, and the hypothetical rows assume the chemistry of a calcium-rich soda works.
- Ocean iron has no chance of being forbidden. Refusal costs little, so the expected cost would barely move, but the chance of removal is overstated.
- The slash model allows handling at $15 a dry tonne, below one machine pass ($23); with $23 as the low end it is $91, not $85.
- The six-works fermentation rows draw plant cost up to 2.5 times Red Trail's; capped at 1.5 they would give $73, not $80.
- "Lime would otherwise stay unused" (85%) is charged as a failure after building; a buyer might know beforehand.
- The pool uptake spread averages somewhat above the note's central flux.

**For the study's summary page:** No examined way of taking CO2 from ordinary air has an average expected cost of $20 a net tonne or less at a documented site, even with every judged chance doubled; the best documented wastewater site is about $500, and only a paper works far larger than any found would come under $20.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Ethanol rows.** Red Trail is $77 in the corrected [plant note](../biogenic_e20/README.md), not $74, and $75 in the finished [blind rebuild](../replication/fermentation/README.md) (fleet $74 for 2.4 Mt a year); supply is zero at $50 (the 0.69 Mt modelled plant is not supply) and about 0.66-0.8 Mt a year at $75.
- (1 Jan 2027 session) **Forest line under 'Pruned'.** The '$12.5 ... about $28' is replaced: $24 on unsited modeled land, $63 in Acre and $96 in Pará, class C ([forest reconciliation](../replication/reconcile_forest/README.md)).
- (1 Jan 2027 session) **Alkali basis.** The '700,000 t a year of alkali' that passes ($17.8) is on the net-equivalent basis; the crossing at $20 is about 602,000 t on that basis, or 905,000 t counted at one CO2 per equivalent, which no sector examined reaches even on its chemical ceiling ([alkali bound](../alkali_bound/README.md)). *Corrected, 1 January 2027:* 905,000 t is at the earlier consent odds; at the settled odds an expected $20 needs about 1.06 million t CO2-eq a year (0.90-1.8 million; [consent note](../consent_e20/README.md)).
- (1 Jan 2027 session) **Size of a passing wastewater works, one conversion.** The sizes quoted for $20 are on three bases: 905,000 t CO2-eq a year of alkali destroyed, about 602,000 net-equivalent, and about 356,000 net at full grant (374,000 in the site note). The search for such a works has been done: the largest documented is 48,400 t CO2-eq and no sector reaches it, which makes it very unlikely, not proven absent ([size of the alkali resource](../alkali_bound/README.md)). *Corrected, 1 January 2027:* 905,000 t is at the earlier consent odds; at the settled odds an expected $20 needs about 1.06 million t CO2-eq a year (0.90-1.8 million; [consent note](../consent_e20/README.md)).
- (1 Jan 2027 session) **Plant-captured CO2, newer figures.** The plant note now gives $79 for Red Trail, $74 for three injecting plants and $63 for all seven sites, not $74, $81 and $66 ([plant note](../biogenic_e20/README.md)).
- (1 Jan 2027 session) **Injection cost, later comparison.** The $31 at 1 Mt a year is central compression plus injection per tonne stored. The [hub study](../hub_e20/README.md) gets a floor of $17.9 with every input at its best and $38 at expected inputs, per net tonne; $20 is below the expected figure.

**Later finding (1 Jan 2027):** [Consent precedents](../consent_e20/README.md) put full consent at 2%, lasting partial at 10% and none at 88% (here 3, 17 and 80%). Rosignano is then about $600 (not $497) and the 200,000 t paper works $56 (not $48); the other hypothetical rows were not recomputed.
- (1 Jan 2027 session) **Consent odds settled; wastewater figures moved.** Rosignano is now about $605 per expected net tonne (500-1,130), about 400-410 t a year, not $497 and 760. An expected $20 needs about 1.06 million t CO2-eq a year of alkali at one works (0.90-1.8 million), not 905,000; paper works of 100,000 and 200,000 t a year come to $101 and $56 ([consent note](../consent_e20/README.md)).
- (1 Jan 2027 session) **Capture machines now have an expected cost.** With failures counted, a first large plant today is about $916 per net tonne (checker's variants $750-1,070), a mature plant on paper about $289, and by 2035 about $820 ($600-910). Earlier machine figures here are modeled costs without failures, or coarse ([machine note](../machines_e20/README.md)).
- (1 Jan 2027 session) **Forest family re-priced with measured survival, checked.** Carry: ordinary programme on documented Acre land $77 a net tonne (51-114), Pará $117, modeled land $29, not $63, $96 and $24; real programmes about $77-92 if payment stops, not $45-83; renewal for 1,000 years at least $81 (documented Acre), $67-105 (far west) and $44-62 (modeled), not $71, $56-77 and $38-46. Class C; the loss on paid land is inferred ([standing note, family part](../standing_e20/README.md)).
