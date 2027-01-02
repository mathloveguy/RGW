# Do the 20 % campaign's cited figures match their sources? (batches A and B)

> **Later finding (2 January 2027, revision check):** the $153-201 and the pass conditions given further down are superseded by the revised [new-mine](../../newmine_s20/README.md) and [mine](../../mineral_s20/README.md) notes. Dumont designed in is $153-241 against $202 at an assumed 2 % brucite (winter now a range, cold factor 0.60-0.50; lowest gain 3.2 t of CO2 a hectare, not 3.7). It passes on every sourced share (40-55 %) at a gain of 15 t; at 3.2 t it passes by $1-10 in the shorter winter and misses by $28-39 in the longer. The derived quarter is a separate case. Brucite of 3-10 % is derivable from one pilot sample, not a deposit average. The retrofit is $166-262. No existing mine passes. The checker's wording: it passes in part, hanging on an unmeasured gain.

2 January 2027. AI audit by two fresh sessions, one per batch, followed by AI adjudication. Desk work: nothing measured, nobody contacted, no expert review. It asks whether a cited figure is on the cited page with the same meaning, and does not test whether the source, model or assumption is right.

**Result.** Of 70 figures, 52 match. Two differ, one carries another meaning, five are not on the cited page and nine would not open. One finding of another meaning was withdrawn on adjudication. No machine result changes. The one place where the reading changes is Dumont with carbonation designed into a mine that is not built, and it rests on a brucite grade that nobody has published.

## What was audited

- **Batch A, machines, 35 figures:** [iceland_s20](../../iceland_s20/README.md), [iceland2_s20](../../iceland2_s20/README.md), [texas_s20](../../texas_s20/README.md), [korea_s20](../../korea_s20/README.md). Record: [audit_a.csv](audit_a.csv), [findings_a.md](findings_a.md).
- **Batch B, mines and sea, 35 figures:** [newmine_s20](../../newmine_s20/README.md), [mineral_s20](../../mineral_s20/README.md), [sites2_s20](../../sites2_s20/README.md), [searock_s20](../../searock_s20/README.md). Record: [audit_b.csv](audit_b.csv), [findings_b.md](findings_b.md).

This is not a random sample. [standing_s20](../../standing_s20/README.md) was not audited as a note. The findings files are kept as their authors wrote them; where they differ from the adjudications below, the adjudications hold.

| Verdict | A | B | Both |
|---|---:|---:|---:|
| Matches | 28 | 24 | 52 |
| Differs | 0 | 2 | 2 |
| Used with another meaning | 0 | 1 | 1 |
| Not found in the cited source | 3 | 2 | 5 |
| Would not open, not verified | 3 | 6 | 9 |
| Withdrawn on adjudication | 1 | 0 | 1 |
| **Total** | **35** | **35** | **70** |

## Batch A: findings and adjudication

**Withdrawn 2 January 2027:** "$1,412 is Keith's Nth-plant capital (plant C) escalated to 2025 with owner's costs and a dearer compressor, not his early plant; Texas and Korea stand." The finding (filed as "other meaning", with lower Texas and Korea costs) is void. Cutting 31 % would count the same improvement twice.

**Not on the cited page** (inputs that are judgments or search excerpts): the 4 kg per tonne solvent loss in the Iceland note, which is an earlier note's judgment; the US duty on Chinese equipment; the Korean industrial power price.

## Batch B: findings and adjudication

1. **"A quarter of the brucite reacts anyway" is relabeled, not dropped: a derived pessimistic case.** It is 39,800 t of sampled uptake (172 samples) divided by 166,000 t (11 Mt of tailings at 2.5 % brucite). "Half" is an unsupported sentence in one source, 55 % is a second-hand estimate, and a 2023 paper models 40 %.
2. **Dumont's 2 % brucite is unsupported.** No document gives it. The 34 kg of CO2 per tonne on the same university slide is an aggressive small-cell test (columns gave 8 kg). Only "up to 10 %" is published.
3. **Mount Keith's sampled 39,800 t stays.**
4. **The outdoor cells' extra uptake is 21 t of CO2 per hectare a year by the company's rate, not 24-26.** No reading changes side in the audit's rerun.
5. **The nickel limit allows 12 mg per kg above background, not 27.** The sea route on one coast is about $977 a tonne, not $640: worse.

Smaller: the beach reactors in the linked preprint lose 9-10 % of their olivine a year, not 9-16 % (no effect on fine rock). The Norwegian storage price is after state aid; allowing for it moves fine rock off Norway from 41 to 40 % of a machine.

## What changes

In words only: no script or CSV of any note was changed. [dumont_grid.csv](dumont_grid.csv) holds scratch reruns on copies of two scripts; it is not part of the harness. Its Dumont rows cover reacted shares of 25, 50 and 55 %; the 40 % case is not a row in it.

**Dumont with carbonation designed in, target $202** (stable-state expected cost, dollars a net tonne):

- It passes on every reacted share that a source states (40-55 %: $153-201; the margin is as small as $1), **if its tailings hold at least 2 % brucite, which is not published.**
- On the derived quarter it passes at 2 % only where turning gains 15 t of CO2 a hectare a year or more, and from 3 % brucite on every gain.
- Against the cheapest Canadian machine ($873) the stated shares pass except at the lowest gain.
- The mine is not built, and the gain from turning has not been measured.

## What does not change

- **Mines that exist: nothing passes as carried** (Mount Keith $142-252 against $121). A grid cell at the outdoor cells' rate comes to the line, but those cells were churned weekly, which costs more; it is flagged, not carried.
- **Machines:** no result changes.
- Nothing points to a miss becoming a pass elsewhere, or to the sea route becoming a candidate.

## What would not open

- Batch A: a 21.4 GJ per tonne heat summary (AIChE); the Hellisheidi brine tonnage (supply only); the Korean LNG price.
- Batch B: Crawford's 1.61 % brucite; Turnagain's testing page; the Kevitsa milled tonnage; the farm disking rates; the one-year fine-olivine tank, the closest test to the 5 micrometre design and the most useful unread source; Quebec's power rate.

Next: a measured brucite grade for Dumont's tailings would settle more than any other figure here.
