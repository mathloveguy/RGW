# CO2 that somebody already separates from seawater or air and vents: can gathering it cost 20 % of today's?

AI model results from desk work, 2 January 2027; nothing measured; nobody contacted; no expert review. All cases are **paper cases**.

**No. In a stable state the vents of the flash-desalination plants at Ras Laffan are expected at $802 a net tonne (146 % of today's $549; target $110), at $470 (86 %) when one liquefier and crew also serve the oxygen plants of Pearl, and a purifier swept by product nitrogen in Louisiana at $898 (144 % of $623; target $125; $519 only if the host's nitrogen leaves near 1 bar, which no source shows).** These figures rest on judged [A] and derived [D] inputs: no vent-gas composition, retrofit price or host charge has been published. The miss does not hang on the equipment price: **with all equipment free, every case still misses.**

2025 US dollars per net tonne, stored 1,000 years or more, capital at 7.5 % a year, no credits or revenue. Tags: [S] source opened, [X] search summary only, [N] sibling note, [D] derived, [A] judged.

## First question: does the vented CO2 come back from the air?

Seawater heated to 80-110 C gives off CO2 from its bicarbonate: 21.9-32.3 g per tonne of feed in recycle-type flash plants [S halle]. The brine goes back to the sea short of CO2.

- **Scale inhibitor: yes, in part.** Releasing CO2 leaves the alkalinity unchanged [S halle], so the sea can take the CO2 back. Only the share taken back lowers the air's CO2 [S dor].
- **Acid: no.** Acid destroys the alkalinity, so nothing comes back. Such a plant is **outside the subject** and gets zero credit here.
- **Which is it?** How Ras Laffan doses its distillers is **undocumented** in anything we found. A table of Gulf plants shows inhibitor at Ras Abu Fontas (Qatar), most of Kuwait and Al Jubail, and acid at Jeddah [S scale_table]. **Ras Laffan, Jebel Ali and Ras Al Khair are not in it.** Inhibitor is assumed, with a 5 % chance of acid [A].
- **How much, by when?** A mixed Gulf 38 m deep [S xue] would fill the gap in about 0.9 years [D on A]. Its water stays 1.2-5 years [X], so 58-85 % (centre 77 %) comes back before it leaves. We credit **82 % (65-93 %) within ten years**: our own assumption on our own box model [A on D], 5 points above the model's centre for uptake after the water leaves the Gulf; no published Gulf figure ([return.csv](return.csv)). The rest is not removal and is not credited.
- **A caution on words.** The sea off Qatar gives off CO2 on average (458 against 412 millionths of an atmosphere [X]). There, "taking back" mostly means giving off less. The effect on the air is the same, but a strict reader may object.

## Designs, stated before computing

[design_first.txt](design_first.txt) has the text.

- **A, Ras Laffan.** Tap the spare gas behind the vacuum systems of eight flash distillers (455,000 m3 a day; plants A and B), liquefy it, reject the air, pump it into the neighbour's injection line (2.2 Mt a year [S qatar_ccs]). The multiple-effect plant C is left out.
- **A with Pearl.** The same, sharing liquefier, crew, line and monitoring with the peak gas of eight oxygen plants. The purifier model is imported from [asu_s20](../asu_s20/README.md), so the two notes agree by construction.
- **B, Louisiana.** Nitrogen that an ammonia plant compresses anyway first sweeps the oxygen plant's sieve; only the CO2-rich peak goes ahead of the ammonia plant's own CO2 wash and well. Returning such gas to a nitrogen compressor is patented [S us5968234]; the link to storage is ours and untested. No second bed, vacuum or liquefier.

## Results

| | Ras Laffan | with Pearl | Jebel Ali | Ras Al Khair | Louisiana |
|---|---:|---:|---:|---:|---:|
| Today's cost C0 | 549 | 549 | 549 | 549 | 623 |
| **Target, 20 %** | **110** | **110** | **110** | **110** | **125** |
| (a) floor | 66 | 73 | 72 | 61 | 111 |
| (b) steady, if it works | 422 (77 %) | 304 (55 %) | 362 (66 %) | 311 (57 %) | 412 (66 %) |
| **(c) steady, expected** | **802 (146 %)** | **470 (86 %)** | **716 (130 %)** | **580 (106 %)** | **898 (144 %)** |
| (d) with the chance it never gets there | 988 (180 %) | 566 (103 %) | 916 (167 %) | 700 (127 %) | 1,050 (168 %) |
| First plant, expected | 1,450 | 822 | 1,390 | 995 | 1,420 |
| Expected net tonnes a year | 1,600 | 10,000 | 6,600 | 2,300 | 930 |

No case passes on (c) or (d); not one of 200,000 draws meets its target. C0 is the Gulf and Louisiana coast rows of [baseline_t3](../baseline_t3/README.md). Jebel Ali has no store that we found, so a dear one is assumed [A]; Ras Al Khair trucks to the store planned at Jubail [X]. Stable state: after 16 gathering systems (and 32 oxygen plants). (d) adds a 55 % chance [A] that the stable state never comes and the plant stays at first-plant capital. A capture machine is cheaper than these figures.

## Why it fails

- **The stream shrinks at every step** ([tonnes.csv](tonnes.csv)). Ras Laffan releases about 10,900 t a year. Half is assumed already used to harden the plant's own water, a practice reported there [X]; then come losses in the vacuum condensers, CO2 leaving with rejected air, and the part the sea does not take back. About 3,000 t remain before power emissions, closures and crediting losses.
- **Fixed costs do not shrink.** At Ras Laffan equipment and upkeep are $570 of the $802, staff $88, monitoring and host fee $82.
- **Air in the vents.** No measurement was found; 35-90 % CO2 is assumed, 65 % as centre [A]. At 50 % the cost is $993; at 90 %, $627.
- **Hosts are leaving.** Thermal plants are giving way to membranes: a 30 % chance of closing at half life is assumed [A]. Ras Laffan was also struck in March 2026, and a Pearl train was put out for a year or more [S obg].
- **Case B is tiny and hangs on an unpublished pressure.** The plant chosen, announced as the world's largest [X], passes about 2,900 t a year [D]. With nitrogen leaving near 1 bar, (c) is $519; with the judged range up to 6 bar it is $898; if all of it would arrive at 6 bar, the sweep gas costs 3.7 MWh a tonne and the case collapses ([case_b.csv](case_b.csv)).

## What would have to be true

| Changes, added one after another [D] | Ras Laffan | Jebel Ali | Ras Al Khair |
|---|---:|---:|---:|
| Design as above, first 40,000 draws | 803 | 716 | 580 |
| All vent gas is spare | 445 | 434 | 353 |
| 90 % CO2 in the vents, 95 % gathered | 292 | 304 | 237 |
| No closure, host fee, acid or crediting loss | 230 | 242 | 187 |
| Store next door at Ras Laffan's price | 230 | 196 | 166 |
| Gathering at its low price | 172 | **124** | 128 |

All together still miss $110. Counting every stored tonne as removal, instead of 82 %, lowers Ras Laffan only to $589 ([tests.csv](tests.csv)).

## Scale

A pass would have been worth little. All thermal plants on the Gulf release perhaps 0.4 Mt a year [D on X]; after the same losses about 0.12 Mt might count. Oxygen plants worldwide add about 0.4 Mt [N asu_s20]. Supply at or below 20 %: **0 t a year**.

## What must be shown first, if anyone goes on

**Without outside contact:** an opened source for scale control at each plant; a published ocean model's return share for the Gulf; whether the 2004 measurements list vent composition in their original papers.
**With outside contact:** one vent analysis (CO2, air, flow) and the share already used; an operator's terms; a quote for gathering pipework; the pressure at which an ammonia plant's nitrogen leaves the cold box.

## Changes after the first result

- Louisiana power was 265-3,750 kWh/t with 700 as centre, and (c) was $898. The author changed it to 265-900 with centre 400, giving $519. The check restored the original: neither the upper end nor the centre has a source. $519 is now a labeled test in [tests.csv](tests.csv).
- Three tests were added for the case with Pearl.
- The idea stage had guessed $137, $104 and $155. Those left out gas already used, air in the vents, and the fixed costs of small streams.

## Limits

Spare share, gathering loss, vent composition, retrofit prices, closure and both failure chances are judged. Several plant facts are [X]. The box model ignores currents and the chalk that Gulf water may drop.

Run `python3 -I vented_s20.py` (under a minute; needs the folder `asu_s20` beside it).

## Independent check

AI check by a second model, 2 January 2027; limited to 20 minutes; no expert review. Two reruns of the author's script matched the CSV files byte for byte.

**Corrected.** (1) Louisiana: the power input changed after the first result is restored: (c) $519 to **$898**, (b) $352 to $412. Lowering only the upper end could be argued from the design; lowering the centre from 700 to 400 was an easing, and the text did not mention it. (2) (d) had let a failed route fall back to a cheaper capture machine, which put it below (c). A failed plant now stays at first-plant capital, as in [asu_s20](../asu_s20/README.md); the first-plant closure share is not added. No verdict changes.

**Subject test.** The chemistry holds: releasing CO2 leaves alkalinity unchanged, provided little carbonate scale forms; acid removes it. The 82 % is an assumption, not a result. At the box model's own range (58-85 %, centre 77 %) Ras Laffan alone rises from $803 to $889 and the case with Pearl from $470 to $476 (first 40,000 draws). Dosing at Ras Laffan stays undocumented; with acid the credit is zero.

**Sources opened.** The Halle thesis has 21.9-32.3 g/t (recycle) and 12.8-22.6 (once-through), and constant alkalinity absent precipitation; these are per tonne of feed, and the step to 82 g per m3 of distillate is judged. The 2.2 Mt injection capacity and the March 2026 damage to a Pearl train are on their pages. The Power Technology page gives Ras Laffan B four flash units of 15 MIGD, but A as 151 million litres a day, about 33 MIGD, not the 40 behind the total of 100. With 93 MIGD the Ras Laffan (c) is $848, not $803.
