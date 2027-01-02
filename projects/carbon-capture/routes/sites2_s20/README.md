# Working mines and dear places the ten tailings sites missed: does any reach 20 %?

> **Later finding (2 January 2027):** the outdoor cells' extra uptake is 21 t of CO2 per hectare a year by the company's rate, not 24-26 ([source audit](../evidence/verification_s20/README.md)).
>
> **Later finding (2 January 2027):** the carried Dumont and Mount Keith rows are superseded, and brucite content is no longer a pass condition, so the "3-4 % brucite" thresholds below do not hold: uptake is limited by the supply of CO2. Dumont retrofit: $322-546 if it works, $570-909 expected (target $202), $1,030-1,669 with the road. Mount Keith: $143-200, $248-362 (target $121), $373-545. Neither passes ([mine note](../mineral_s20/README.md)).

AI model results from desk work, 2 January 2027; nothing measured; nobody contacted; no expert review; checked and corrected by a second AI session (last section). Evidence: two short web searches, much of it read only as search excerpts.

**None found among the places examined reaches 20 % on the stable-state expected cost (figure (c)). That is not a finding that none exists:** only one working or lately working site outside the nickel sites, Venetia, had a field measurement that could be costed, and for most working mines nobody was found to have published the brucite share of the tailings. Documented supply at or below 20 % is therefore zero, not shown to be zero.

2025 US dollars per net tonne of CO2 from air. Method: [mineral_s20](../mineral_s20/README.md)'s turned tailings, functions imported. The machine cost C0 is from the [common table](../baseline_t3/common_c0.csv).

## Ranked by (c) against the target

| Site | State | (a) floor | (b) if it works | (c) stable, expected | (d) with the road | Target; passes (c) | Net t/y in (c) |
|---|---|---:|---:|---:|---:|---|---:|
| Dumont, Quebec (carried) | not built | 28 | 103-153 | 167-273 (17-27 %) | 299-491 | 202; on one reading of four | 11,600-19,100 |
| Mount Keith, Australia (carried) | idle; review due February 2027 | 21 | 83-127 | 142-252 (23-42 %) | 212-379 | 121; no | 8,300-14,900 |
| Kostanay asbestos, Kazakhstan (carried) | operating when last read, 2018 | 68 | 217-530 | 342-859 (43-109 %) | 716-1,807 | 158; no | 1,300-3,300 |
| Venetia kimberlite, passive uptake doubled (judged) | pause proposed or begun | 640 | 1,279 (211 %) | 2,069 (341 %) | 5,883 (969 %) | 121; no | 393 |
| Venetia, increment measured in a 1 m3 trial | same | 6,603 | 13,231 | 27,202 | 77,430 | 121; no | 30 |

Every row is a paper case.

**Venetia.** No South African machine cost exists in the study; $607 is Australia's [A]. Against $898, Kenya's and the only African row, (c) is 230 % on the doubled reading: the same verdict ([venetia_machine.csv](venetia_machine.csv)). The trial raised dissolved-carbon trapping from 130 to 210 g/m2 a year by more wet-dry cycles, or 0.8 t a hectare, with little carbon in the solids [S]. Passing would take 49-73 t. Organics raised it to 795 g, but partly with soil CO2, so that is not used. The passive 470 g is modeled from water chemistry. Area 350 ha.

## What was examined, and how ([candidates.csv](candidates.csv))

| How | Places |
|---|---|
| A page or paper opened | Mount Keith, Dumont, Venetia; Gahcho Kue (1.3-1.4 t a hectare in three years on plots away from the mine); Diavik (closed); Bushveld platinum tailings (one sample: pyroxene and plagioclase, limited carbonation, no brucite share given); Bell Mine, Thetford (closed) |
| Dismissed or left open on search excerpts only | Raglan (34 % serpentine, 1.5 Mt a year: too small on the grid); Kevitsa; Jinchuan; Cana Brava (mining reported halted); other Western Australian nickel mines (mostly on care and maintenance) |
| Searched, nothing on uptake or brucite found | Santa Rita, Great Dyke, Kemi, Donskoy, Mangnai, Stillwater, Orapa and Jwaneng, olivine quarries, nickel laterites |
| Not looked at | nickel and platinum smelter slags |

**The one to ask about first is Kevitsa, Finland:** working, 10.2 Mt milled in 2025 (excerpt). It is large enough only if its tailings held about 3-4 % brucite; no figure was found, and its talc-carbonate alteration gives no reason to expect it [A]. No machine cost was judged for Finland, Nunavik or the Northwest Territories.

## What a working mine would need

A screening grid, **not a site and not a cost**: Mount Keith's area per tonne laid, its risks, and thinner lifts that work ([threshold.csv](threshold.csv), [specification.csv](specification.csv)). Smallest flow of fine tailings that passes, Mt a year:

| Brucite | Warm and dry, machine $607 | Warm and dry, machine $898 | Canadian cold, machine $1,010 |
|---|---:|---:|---:|
| 4 % | 8 / 8 / 19 | 4 / 4 / 7 | 7 / 7 / 13 |
| 3 % | 13 / 10 / 80 | 5 / 5 / 11 | 10 / 8 / 27 |
| 2 % | 29 / 22 / none | 8 / 7 / 47 | 17 / 12 / none |

Readings: a quarter of Mount Keith's brucite reacts anyway and turning gains 15 t a hectare; half and 3.7 t; a quarter and 3.7 t (the dearest here).

In words: **about 10 Mt a year or more with 3-4 % brucite, or 20-30 Mt with 2 %, and on the dearest reading about twice that or nothing.** None is documented at a working mine. At 1 % nothing up to 40 Mt passes.

**These passes lean on thinner lifts, a modeled gain never tested in the field.** With turning alone only 40 Mt a year on the quarter-and-15 reading passes, and only against $1,010 ([specification_checks.csv](specification_checks.csv)). Screening takes brucite assays, not a field trial.

## Permission at a working tailings dam

A working mine removes "not built" but not permission: dam safety, soft beaches, dust and, for asbestos, health rules. The imported (d) judges refusal at 30 % (50 % for asbestos or an unbuilt mine) and failed measurement at 35-50 %; Venetia here 50 and 60 %, with the mine running at 80 % [A].

## The one field test

**Mount Keith, if it restarts.** For (c) to reach $121, 830 ha of turned ground must gain, above untouched ground, with the thinner-lift gain also real ([mount_keith.csv](mount_keith.csv)):

| Passes a year | Gain needed, t of CO2 a hectare a year | (c) if the gain were 25 t |
|---|---:|---:|
| 20 enough | 16 | $98 |
| 10-50, mean 27 (as in (c)) | 20 (21-23 while still unmeasured) | $107 |
| Weekly, 52 | 33 | $143 |

The study's readings are 3.7-15 t (2.2-9 on the ground if half reacts). Outdoor cells gave 24-25 t, but churned about weekly, in 12 cm cells in frost-free months ([aerate_t3](../aerate_t3/README.md)). **At that frequency 25 t is not enough: the test must show about 20 t from some 27 passes or fewer.**

It must measure, in the solids, for a year or more: turned against untouched plots at two pass rates; thick against thin lifts; the share reacting anyway; the area a rover can really work.

The company that ran 18 months of churning there has published no per-hectare gain. Its claims do not fit together: 100 net tonnes is 4 t a hectare a year if spread over the 40 acres one article gives, or 67 t if on the one hectare a slide suggests ([evidence note](../evidence/tailings/README.md)); its spokesman's estimate is 148 t. None is used. That plot data would settle more, sooner, than a new test.

## A price, not a cost

In December 2026 a buyers' group agreed USD 84 million for 170,771 t in 2031-39 from old asbestos waste at Bell Mine, Thetford [[S](https://finance.yahoo.com/energy/articles/arca-announces-landmark-carbon-removal-220300548.html)]: about $492 a tonne, for a plant not yet built that grinds and heats the waste first. It says nothing about turned tailings.

## Limits and changes

- All (c) risks are mineral_s20's judged ones. The turning gain does not rise above 2 % brucite (the model caps it). Carried rows were not recomputed.
- Changed after a first result, by the author: no input; the cold and turning-only columns were added. Design: [design_first.txt](design_first.txt).

`python3 -I sites2_s20.py` (200,000 draws per reported case; fewer in searches; under two minutes) writes every CSV but [sources.csv](sources.csv), which lists what was opened and what would not open.

## Independent check (2 January 2027, second AI session)

The delivered files were reproduced byte for byte; the corrected ones twice.

**Confirmed.** Venetia's figures; the trial increment (abstract read in full) and the passive rates; $492 = 84 million / 170,771 (page reopened); the 21-23 t threshold as first defined.

**Changed (before -> after).**
- Verdict: "No. No working operation" -> none found among those examined, with each place marked by how it was examined. Nine further searches; no brucite share found for any working mine.
- Threshold: "at least 11 Mt a year, 2-4 %" came from a three-point grid on two readings -> the table above, with the dearest reading added.
- Field test: 21-23 t -> about 20 t once measured, and only if some 27 passes do it; weekly churning at the cells' rate misses ($143).
- Company total: "at most 4 t" -> 4 or 67 t, depending on the area.
- Venetia also against the only African machine row; break-even gain added.

**Not settled.** Brucite at any working mine; the thinner-lift gain; whether Venetia is running; a South African or Finnish machine cost.
