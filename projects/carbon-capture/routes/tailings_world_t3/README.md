# Turned mine tailings around the world: how much, and does any mine come near 3 %?

> **Later findings (2 January 2027):** the $83 if it works and $132 expected for tilled tailings at Mount Keith stand with a caution, since the gain per turn is unmeasured at any mine: a stricter reading of outdoor cell tests gives $101-120 (24-29 % of $415; 17-20 % of a machine at $607) if it works and $162-194 (39-47 %; 27-32 %) expected ([aeration note](../aerate_t3/README.md)). The 4-6 % given in this note for the published aeration model is superseded: that model assumes perfect CO2 supply, and with weekly churning as measured it is 16-26 %.
>
> **How to carry it from now on (2 January 2027; replaces the dollar ranges in the line above):** Tilled tailings at Mount Keith are carried as **$83-127 a net tonne if it works (20-31 % of the modeled present practice, $415; 14-21 % of a machine there, $607) and $132-229 expected (32-55 %; 22-38 %), for 16,000-25,000 t a year if it works and 6,000-11,000 on average**, a range and not one pair because the gain per turn is unmeasured at any mine, sources disagree on whether a quarter or about half of the brucite already reacts untouched, and the mine is idle, so it delivers none of this until it lays tailings again. ([table](mount_keith_range.csv))
>
> **Later finding (2 January 2027):** the tilled-tailings figures here, including Mount Keith's $83-127 if it works and $132-229 expected, use a thinner-lift gain that needs about twice the tailings area, so they are too low. On the same area, in the stable state, Mount Keith is $143-200 if it works and $248-362 expected ([mine note](../mineral_s20/README.md)).

AI model results from desk work, 1 January 2027; nothing measured; nobody contacted; no expert review; checked by a second AI session. Every design is a PAPER CASE: none is a measured operation, and no figure is a quotation.

**No site reaches 3 % of a machine's cost, expected or if it works, and none was found that is cheaper in dollars than Mount Keith ($83-127 if it works, $132-229 expected; 14-21 and 22-38 %), except Dumont at the top of that range.** Mount Keith is idle. The tables below use the low end, $83 / $132. Dumont, a planned Canadian nickel mine, reads 12 / 21 % at $121 / $209, but only because a machine is judged dearer there, and its brucite grade is an assumption. Its floor is 2.7 %; a floor is not a cost. Crawford, first ranked best, falls to 29 / 48 % once its reserve grade and its own use of the brucite are counted.

2025 US dollars per net tonne from air, stored as solid carbonate (class A), capital at 7.5 %, no credits. [S] read, [N] study note, [D] computed, [A] judged, [U] search summary only.

## The design at ten sites

The [mineral note's](../mineral_t3/README.md) design and functions: turn drained tailings a few times a year, lay new tailings thinner where that pays, and count only uptake above what happens anyway. Old heaps get no new tailings, and surface turning would be a small one-off, so they are re-laid thin and turned. Handling at an operating or planned mine is the turning plus the change in deposition; at a heap it is moving every tonne of rock. Odds [A]: refusal 30 % at a mine, 50 % for asbestos or a mine not built; failed uptake 35 % with a brucite grade documented, 50 % without, 60 % kimberlite. Measuring: $0.5 million a year plus samples and a registry fee.

Percent is of a capture machine in that country ([common_c0](../baseline_t3/common_c0.csv), nearest row; all are study models). Full rows, inputs' basis and the low machine figures: [sites.csv](sites.csv).

| Site (state) | Machine there | Floor | If it works | Expected | % floor / works / expected | Net t/y if works / average |
|---|---:|---:|---:|---:|---|---|
| Dumont, Quebec (planned) | 1,010 | 28 | 121 | 209 | 2.7 / 12 / 21 | 27,800 / 6,200 |
| Mount Keith, Australia (idle, taken as working) | 607 | 21 | 83 | 132 | 3.4 / 14 / 22 | 25,400 / 10,700 |
| Baptiste, British Columbia (planned) | 873 | 39 | 214 | 323 | 4.5 / 24 / 37 | 14,600 / 4,500 |
| Turnagain, British Columbia (planned) | 873 | 56 | 238 | 414 | 6.4 / 27 / 47 | 12,500 / 2,800 |
| Crawford, Ontario (planned) | 1,010 | 66 | 296 | 490 | 6.5 / 29 / 48 | 12,200 / 3,500 |
| Kostanay, Kazakhstan (asbestos) | 788 | 68 | 342 | 513 | 8.6 / 43 / 65 | 3,600 / 800 |
| Woodsreef heap, Australia | 607 | 115 | 442 | 1,004 | 19 / 73 / 166 | 10,600 / 3,500 |
| Thetford heaps, Quebec | 1,010 | 194 | 747 | 1,803 | 19 / 74 / 178 | 9,100 / 2,300 |
| Baie Verte heap, Newfoundland | 1,010 | 290 | 1,118 | 2,702 | 29 / 111 / 268 | 6,000 / 1,500 |
| Venetia, South Africa (kimberlite, paused) | 607 | 255 | 1,218 | 2,035 | 42 / 201 / 335 | 1,100 / 300 |

Against the low end of each machine's range, Mount Keith is 25 % if it works and 40 % expected, Dumont 20 and 34 %, Crawford and Baptiste 39-48 % and 59-80 %. If a machine at Mount Keith had to pipe its CO2 to the coast basin, its reference would be about $662 and the mine 13 / 20 % ([red team](../redteam_t3/README.md)). Against its own route's present practice ($415), Mount Keith is 20 / 32 %.

**Idle mines get no new lifts.** Mount Keith is idle. Without thinner lifts it is $128 and 10,300 t a year ([sensitivity.csv](sensitivity.csv)), and that is a one-off: the top 10 cm holds roughly 19 t of unreacted capacity per hectare ([rebuild](../replication/tailings/README.md)), so it lasts a year or two. The $83 needs a restart. **No examined site that lays tailings today is at or below 30 %.**

## Supply, sites examined only ([supply.csv](supply.csv))

Net tonnes a year, as percent of a machine in that country. "Expected" tonnes are the average over all draws.

| At or below | If it works, all sites | If it works, mines that exist | Expected, all sites | Expected, mines that exist |
|---|---|---|---|---|
| 3 % | 0 | 0 | 0 | 0 |
| 10 % | 0 | 0 | 0 | 0 |
| 20 % | 53,000 (Dumont, Mount Keith) | 25,000 (Mount Keith) | 0 | 0 |
| 30 % | 93,000 (+ Baptiste, Turnagain, Crawford) | 25,000 | 17,000 (Dumont, Mount Keith) | 11,000 (Mount Keith) |

**If half of Mount Keith's brucite already reacts** ([check, 2 January](#source-audit-followed-up-2-january-2027)), the other sites, which are scaled from it, look better and it looks worse ([readings_supply.csv](readings_supply.csv), [readings_sites.csv](readings_sites.csv)):

| At or below | If it works: a quarter / half reacts | Expected: a quarter / half reacts | Sites added under "half" |
|---|---|---|---|
| 3 and 10 % | 0 / 0 | 0 / 0 | none |
| 20 % | 53,000 / 94,000 | 0 / 7,700 | if it works Baptiste, Crawford; expected Dumont |
| 30 % | 93,000 / 116,000 | 17,000 / 28,000 | if it works Kostanay; expected Baptiste, Crawford |

Under "half", if it works / expected: Mount Keith $99 / $171 (16 / 28 %), Dumont $103 / $169 (10 / 17 %), Crawford $167 / $279 (17 / 28 %), Baptiste $168 / $250 (19 / 29 %), Turnagain $187 / $309 (21 / 35 %), Kostanay $217 / $327 (28 / 42 %).

This is a floor on what was examined, not a world total. The world makes about [419 million tonnes of ultramafic residues a year](https://publications.ieaghg.org/technicalreports/2022-10%20Mineral%20Carbonation%20using%20Mine%20Tailings%20%E2%80%93%20A%20Strategic%20Overview%20of%20Potential%20and%20Opportunities.pdf) [S]; most have no brucite grade that this search found. [inventory.csv](inventory.csv) lists 25 entries; Russia's Asbest, possibly the largest operating source, has no usable figure.

### Why so few tonnes from 165 million tonnes of tailings a year

The five nickel sites together ([where_tonnes_go.csv](where_tonnes_go.csv)) [D]:

| Step | t CO2 a year |
|---|---:|
| All the brucite, if it reacted | 1,840,000 |
| Taken up anyway (not counted) | 98,000 |
| Extra from turning and thinner lifts, credited | 93,000, or 0.56 kg per t of tailings |

**The narrow step is exposure, not the amount of brucite.** Tailings at the planned mines would rise one to several metres a year, and only the top centimetres meet air before burial. [Power et al. 2020](https://www.remineralize.org/wp-content/uploads/2022/01/Power-et-al-2020.pdf) say the same of Baptiste: 3 m a year leaves about 12 days near the surface and uses about 0.07 % brucite [S]. That step is documented; the size of the extra gain is judged.

**Too harsh, or are the claims too generous?** Some of both.

- Untouched uptake agrees with published work: 12,600 t a year here for Baptiste against 17,000 published before frost [S]. For Dumont it is 24,000 here against 21,000 published for a smaller tonnage [S].
- The same paper **models** that airing each 10 cm flow would raise Baptiste's rate five times, from 17,000 to 95,000 t a year [S]. Outdoor cells there gave about two times [S, company]. This note uses the measured order. If the model held, with 100 passes a year, Dumont would cost $41 (4.1 %), Mount Keith $34 (5.6 %) and Baptiste $52 (5.9 %) for 43,000-106,000 t a year each: still above 3 %. At Mount Keith that exceeds what daily churning is thought able to do ([in-place note](../inplace/README.md)).
- Crawford's owner claims over 1 Mt a year [S] and 54 Mt over the mine's life [S, press]. That is **concentrated CO2 bubbled through slurry, not air**, and about 32 kg per t of ore, over three times what 1.61 % brucite can hold as hydromagnesite [D].

Spread over all 419 Mt of residues, 0.56-2.3 kg per t would be 0.2-1.0 Mt a year [D]. That is arithmetic, not supply: most of that rock has no known brucite.

## Why not elsewhere

- **Heaps:** 1-2 % brucite gives about 3-7 kg of CO2 per tonne of rock moved [D], so a dollar of handling is $150-300 a tonne before anything else.
- **Kimberlite (one site costed):** no brucite; clay equal to 0.13-0.51 % brucite ([Zeyen 2022](https://doi.org/10.3389/fclim.2022.913632)) [S].
- **Chromite: not really examined.** Kemi is listed without tonnage or grade, and one more search found neither for any chromite mine.
- **Asbestos:** three heaps and Kostanay are costed, mostly on assumed brucite (only Woodsreef's is documented). Russia's Asbest is unpriced for want of any figure. A [sibling note](../minerals/deposition/README.md) puts chrysotile tailings at perhaps 24-60 Mt a year [A]; at Kostanay's 0.9 kg per t that is 20,000-55,000 t a year, at about 43 % of a machine [D].
- **Platinum-group tailings:** mostly pyroxene, slow [U]. **Laterite residues and slags:** acid or furnace has already taken or locked the magnesium [A].
- **Cold:** Turnagain has 571 mm of precipitation against 291 mm of evaporation and a May-October thaw [S]: less drying, a shorter season.
- **Small rich sites:** King City (brucite 7-8 %, 14 ha) would give a few hundred tonnes, too few to pay for measuring.

## The numbers that decide the ranking

1. **The current cost assumed in that country** ($607-1,010, judged models). It alone puts Canada ahead of Mount Keith.
2. **The cold factor on extra uptake** (0.60 at Dumont, Crawford and Baptiste). Power et al. suggest losing about 40 % near Baptiste, where the mean is below freezing five months a year [S]; no cold-site measurement was found. Dumont is $160 at 0.45 and $80 with no cold loss.
3. **The gain from thinner lifts**, which carries most of the tonnes and rests on a model that was never field-tested. Without it Mount Keith is $128, Dumont $166 and Crawford $401. It is now capped at the site's untouched uptake, because thinner lifts only expose more area.
4. **Brucite grade and facility area.** Dumont at 1 % brucite is $239; Baptiste at half the area is $401.

Next come the pass price ($10-80: $72-125 at Mount Keith) and extra uptake per turned hectare (half: $104).

**The measurement that would settle most:** at Mount Keith, a year of paired plots on re-slurried tailings, thick against thin lifts and turned against untouched, with carbon measured in the solids; and the same cells at Timmins or Amos to measure the cold factor. The first tests the design, the second whether any Canadian mine is worth carrying.

## Limits

- Gains, odds, areas for Turnagain, Kostanay and Venetia are judged [A]; areas for Dumont and Baptiste are derived from planned tonnage and height [D]. Dumont, Turnagain, Kostanay, Thetford and Baie Verte brucite grades are assumed.
- Crawford plans to inject concentrated CO2 into its tailings; half its brucite is assumed left for air [A]. With all of it left the cost is $149.
- Thinner lifts are charged as rotation inside the planned area. Extra area at Crawford's own C$220 million for 2,300 ha would cost far more ([deposition note](../minerals/deposition/README.md)).
- Dust, asbestos safety, dam safety, land and consent are not priced beyond one judged handling line. Asbestos sites may well be refused outright.
- Floors are best-input cases, not costs. At the floor several sites drop the thinner lifts, so Mount Keith's floor is $21 here and $24.7 in the mineral note.
- Search was about 15 minutes; absence of a site is not absence in the world.

## Changed after a first result

By the author, nothing. The check then changed the inputs listed below.

## Files

[`tailings_world_t3.py`](tailings_world_t3.py) (standard library, seed 20261231, 200,000 draws) imports `../mineral_t3` and writes `sites.csv`, `supply.csv`, `sensitivity.csv`, `where_tonnes_go.csv`, `ledger.csv`, `readings_sites.csv`, `readings_supply.csv`, `mount_keith_range.csv`. [aerate_t3](../aerate_t3/README.md) imports this script; its inputs there are unchanged. It reproduces Mount Keith's $83 and $132. Also [design_first.txt](design_first.txt), `inventory.csv`, `sources.csv`.

## Independent check (1 January 2027, second AI session)

The script reproduced the delivered files twice before the changes, and two runs after them agree. Read as text: Crawford's impact statement, chapter 3; the IEAGHG review; Zeyen 2022; Power 2020; the federal report on Dumont.

**Confirmed:** machine costs match the common table ($1,010 Quebec row, $873 Alberta row, $607 Australia); Mount Keith $83 and $132; its floor of $20.9 against $24.7 in the mineral note is the same inputs with thinner lifts left out, which is cheaper at best prices; 419 Mt a year; Baptiste brucite 1.8 %; Crawford 2,300 ha and 120,000 t a day; every supply cell follows from sites.csv.

**Changed (before -> after):**

- **Crawford's brucite: 2.0 % assumed -> 1.61 % in reserves**, already read in the deposition note. The half used by its own CO2 had limited only an unused ceiling; it now lowers the gains. $132 / $221 -> $296 / $490; 13 / 22 -> 29 / 48 %.
- Cold factor 0.45 -> 0.60 at Crawford, Dumont and Baptiste (Power 2020).
- Thinner-lift gain capped at untouched uptake. It had been scaled by tonnes, which gave more than doubling the area could.
- Baptiste's area 2,160 -> 1,220 ha, from planned tonnage and the 60 m height of the 2013 plan, whose facility was only 500 ha. $149 / $236 -> $214 / $323.
- Dumont: 105,000 t a day is now documented; failure odds 35 -> 50 % because its grade is not. $136 / $214 -> $121 / $209. Thetford's odds likewise.
- Supply at 20 %: 100,000 -> 53,000 t a year if it works. At 30 %: 115,000 -> 93,000 if it works, 31,000 -> 17,000 expected.
- "Not at 3 % even at the floor" no longer holds: Dumont's floor is 2.7 %.

**Not settled:** Dumont's brucite grade; the 2023 facility area at Baptiste; any extra uptake at mine scale; Turnagain's inputs were not rechecked.

### Source audit followed up (2 January 2027)

A [source audit](../evidence/verification_t3/README.md) found that the 24 % of Mount Keith's brucite taken as reacting untouched conflicts with a cited paper, and put the cost at $155 / $248.

- **What the sources say.** Zeyen et al. 2022 give both an average of 2.5 % brucite and "only half of the brucite is carbonated before being buried" [S]. [Slides of 2025](https://www.mriwa.wa.gov.au/wp-content/uploads/2025/06/Oskierski-Tech-MRIWA.pdf) say about 40,000 t a year, about 55 % of the brucite [S]. Power et al. 2014 and 2020 give 2.5 %, 11 Mt and, in full, about 166,000 t a year [S], which makes the same uptake 24 % [D]. The IEAGHG review gives 1-2.5 % brucite [S]. The statements cannot all hold: half of 2.5 % would be 83,000 t a year, twice the published uptake. Half with the published uptake implies 1.2 % [D]. The original, Wilson et al. 2014, would not open (403), so **this is not settled.**
- **The audit is right about the conflict, not about $155.** It cut the thinner-lift gain for the lower grade. That gain, 18,100 t a year, was itself derived from 55 % rising to 80 % ([rebuild](../replication/tailings/README.md)), so it already assumes the lower grade. Cutting only the turning gain gives **$99 / $171** (16 / 28 %), 21,200 t a year if it works.
- **Done.** The 2.5 % base stays, since the papers state it directly; no earlier CSV changed. Both readings are now computed for every site, with the reference grade changed for all. With the cells' lower gains per turn added, Mount Keith spans $83-127 and $132-229. Turning alone at the idle mine is $128-214 if it works, for a year or two.
- Two runs of the script agree.
