# Is any way of taking CO2 out of air still missing? A third check, by matrix

> **Later findings (1 January 2027):** unpriced cells with low floors now have expected costs, none at $20 ([cells note](../cells_e20/README.md)); one-off ploughing is expected at about $91 at best, not $82 ([ploughing note](../plough_e20/README.md)); savanna early burning is expected at about $46, decades only, paper case ([fire evidence note](../fire_evidence_e20/README.md)).

**These are AI model results from desk work. Nothing was measured by us, nobody was contacted, and no expert has reviewed this.**

1 January 2027. Costs are 2025 US dollars per net tonne of CO2, before credits or product income. Storage class A means 1,000 years or more, B 100 to 1,000, C decades. "Expected" is all spending divided by all tonnes, refusals and failures included. Tags: [S] read in an opened source, [N] sibling note, [D] derived, [A] assumed, [U] search summary only.

## Findings

1. **After three sweeps and two priced leads, no mechanism has been shown to meet an expected $20 at a documented site.** The two leads now have checked notes. [Heat-treated serpentine left in air](../serpentine_e20/README.md) is expected at about $1,650 to $2,030 (judged; anchored by no measurement; floor $96, contract price $492, class A); no published uptake in ordinary air was found. [Crop residue sunk in an airless sea basin](../anoxic_e20/README.md) is expected at $256 if read as class B and $344 as class A (floor $34). Its storage class is unproven, and only a research permit exists.
2. **43 cells had no cost in any note.** We bounded them all and priced five, which come out at an expected $82 to $331.
3. **Two independent lists shared only 5 uncosted ideas.** Their union is probably not complete either, so we do not claim completeness.
4. **Six unexamined cells have a lowest cost under $20. These are floors, not expected costs.** Only two are in class A or B, and each has a known obstacle: no idle waste lime was found in [three searches](../idle_lime_e20/README.md) (and with a lined lagoon the same film costs [$32 at best](../replication/reconcile_lowest/README.md), about $31 with stale air), and iron-salt aerosol shares the weak links of [ocean iron](../expected/README.md), expected at $140.
5. **The best new priced idea stores carbon only for decades: ploughing old pasture once, very deeply.** Expected cost is $82, or $58 if it is allowed and works. [Forest regrowth](../standing_e20/README.md) already reaches $58 with failures counted.

## The matrix

We crossed 15 families of mechanism with five places the carbon can end up and five kinds of input. Every family has a row or a written reason ([excluded.csv](excluded.csv)) for each end point and each input, checked separately, not in combination.

| Status in [matrix.csv](matrix.csv) | Cells |
|---|---:|
| Examined in a note (some only screened) | 83 |
| Same as another cell, with the reason | 12 |
| No net removal, with the reason | 10 |
| Not examined before | 43 |
| **Total** | **148** |

Our own list had 136 cells. The other 12 came from the second list and are marked so.

## Two independent lists compared

A second model listed 89 methods [without seeing ours](second/README.md) and found 21 with no cost per tonne in the study. We compared those 21 with the 32 uncosted cells we had found ourselves ([overlap.csv](overlap.csv)).

- **Found by both as uncosted: 5.** Sea-water crops, hydrogen-fed bacteria, clay on blooms, cooled or sinking sea water, and CO2 put in the deep sea.
- **Only the second list: 12.** We added all of them. Its other 4 were already cells here with another status.
- **Only ours: 27.** Seven of these fit inside a broader method among its 89; 20 do not appear there at all. The sorting is our judgement.

So little overlap means that no such list can show that nothing was missed, only that two separate searches found nothing shown to reach $20. Where our bound differs from its floor by more than 1.5 times, overlap.csv says why; usually it left out the capture plant or the material.

## Unexamined cells

Each figure is the lowest cost we could defend, with most inputs assumed at their good end ([candidates.csv](candidates.csv)).

| Cell | Lowest cost, $ | Class | Why it does not change the answer |
|---|---:|---|---|
| Full inversion ploughing, 30-90 cm | 5.6 | C | priced: $82 |
| Deep soil flipping, 1-3 m | 7.8 | C | priced: $122 |
| Earlier, cooler savanna fires | 12 | C | mostly avoided methane; every input assumed |
| Iron-salt aerosol over the ocean * | 18 | B | ocean iron's unproven sinking, with less control |
| Wood waste in disused deep mines | 18 | unproven | priced: $160 |
| Stale barn or sewer air over waste lime | 18 | A | no idle lime found; richer air adds speed, not lime |
| Wood sunk in airless pit lakes | 22 | B, unproven | saves only the pit of [buried slash](../expected/README.md), $85 expected |
| Crop residue in saturated brine | 23 | unproven | saves about $2 on dry burial; no decay test found |
| Hydrochar, buried * | 23 | B | adds a reactor to plain burial, $85 expected |
| Straw kept dry in rainless desert | 24 | B | priced: $126 |
| Large grazing herds on cold grassland * | 27 | C | mostly avoided thaw; every input assumed |
| Sorbent cooled at gas import terminals * | 36 | A | injection and fans alone cost about $20 |
| Residues that hold soil carbon | 38 | C | no field gain found; every input assumed |
| Desert trees on treated sewage, kept dry | 45 | B | about 5,000 t a year at Serapium, Egypt; no cost found |
| Nitrogen fed to conifer forest | 47 | C | priced: $331 |
| Free limestone fines on farm land | 48 | A at sea | acid soils are already limed; others dissolve little |

\* From the second list. The other 27 have a lowest cost of $58 or more:

- **$58-100:** paper and textiles to landfill, salt-tolerant crops, Arctic logs, desert bush, floating water plants, volcanic ash on the sea bed, CO2-rich soil gas, incinerator ash, minor slags, light-driven sea water capture *, oxalate salt *, oxygen-plant CO2 *, desalinated-water forest *.
- **$110-4,400:** gypsum with organic waste, furnace brick, bog moss, sugar down wells, natural burnt-lime rock, deep-sea CO2, cooled sea water, plant-based plastic, clay on blooms, hydrogen-fed bacteria, whole air through rock, engineered algae *, synthetic oil *, export to space *.

## Five priced cases

200,000 draws each ([inputs.csv](inputs.csv), [results.csv](results.csv)). Class C cases discount tonnes at 7.5% a year and count only carbon still held at year 30.

| | Desert straw, Nile Delta | Wood in a mine, Tkibuli | Inversion ploughing | Deep flipping, New Zealand | Forest feeding, Norway |
|---|---:|---:|---:|---:|---:|
| Class | B | unproven | C | C | C |
| Site | straw yes, burial no | yes | trials only: **paper case** | yes, no programme | yes, running |
| Central / best | 78 / 28 | 103 / 26 | 32 / 5.6 | 84 / 8.4 | 309 / 51 |
| **Expected** | **126** | **160** | **82** | **122** | **331** |
| Draws at or below $20 / $50 / $100 | 0 / 0 / 16% | 0 / 0 / 5% | 0.1 / 23 / 57% | 0 / 5 / 21% | 0 / 0 / 0.3% |
| Expected net tonnes a year | 273,000 | 18,700 | 61,700 | 22,200 | 12,400 |

- **Desert straw.** Egypt [collected 2.6 million tonnes](https://enterpriseam.com/egypt/goinggreens/what-would-it-take-to-get-black-cloud-fires-to-zero/) of rice straw in 2025, and industry can use at most 350,000 [S]. The rest goes to feed, bedding, compost and fuel. Dried plants from about [1350 BC](https://www.amarnaproject.com/our-work/biological-remains/archaeobotany/) survive there [S], but no large cell has been tested.
- **Wood in a mine.** A company says it has [stored 400 tonnes](https://carbonherald.com/rewind-launches-worlds-first-deep-mine-carbon-storage-project-in-georgia/) at Tkibuli, Georgia, and plans 50,000 a year [S]. It gives no cost.
- **Inversion ploughing.** German cropland held [105 against 92 tonnes of carbon a hectare](https://pmc.ncbi.nlm.nih.gov/articles/PMC5511150/) about 46 years after deep ploughing; forest soils showed no significant gain [S]. We give a 30% chance of no gain [A].
- **Deep flipping.** The study reports [179 tonnes of carbon a hectare more after 20 years](https://pmc.ncbi.nlm.nih.gov/articles/PMC6850463/) [S], but new topsoil explains only about 72 [D]. We use 80. A 2021 correction was not read.
- **Forest feeding.** Norway's scheme reports [2.6 net tonnes per decare for NOK 416](https://www.landbruksdirektoratet.no/nb/filarkiv/rapporter/Vurdering%20av%20tilskuddsordning%20for%20gj%C3%B8dsling%20av%20skog%20Rapport%2036_2021.pdf) [S], roughly $20 a tonne at face value [D on A]. But the trees are felled about ten years later.

## Rule

This covers the union of both lists.

- **Is any mechanism shown to meet an expected $20 at a documented site?** No, in any storage class, after three sweeps and two priced leads. A floor under $20 does not settle the expected cost either way. The lists overlap too little to claim completeness.
- **Which unexamined cell has the lowest bound with a class A or B sink?** Iron-salt aerosol over the ocean, $17.5, class B. It gets no note because it depends on the same unproven sinking and refill as ocean iron, already expected at $140, with less control over where the iron lands and no documented site. Stale air over waste lime is next ($18.4, class A), and no idle lime was found for it.
- **Does any class A or B cell with a bound at or below $20 still lack both a note and a reason?** No. Those two are the only ones. The second list's $15 for clay on blooms leaves out the clay; ours is $250 with it, on a laboratory yield we have not verified. Wood in deep mines ($18, storage unproven) is priced at $160.
- **Which one cell deserves its own note next?** Full inversion ploughing: the lowest floor, a measured gain on some fields and cheap machinery. At best it adds a class C route.

## Limits

- Most costs, and every chance of failure or refusal, are assumed. Lowest costs are rough to about a factor of two.
- Of 43 sources, 23 opened, 18 did not and 2 were seen only in search summaries ([sources.csv](sources.csv)).
- The second list's author had read the study's index, so it was not fully blind.

Run `python3 -B coverage_e20.py` to rebuild every CSV except `sources.csv`.

## Independent check (1 Jan 2027, second AI session)

The author of the second list, a second model, checked this note. It is not an outside review, and that author's own list is one of the two compared.

**Held**
- Two runs gave identical CSVs, matching the delivered files.
- All 21 items of the second list are matched to a suitable cell.
- The eight lowest bounds reproduce from their stated inputs, except as corrected below.
- The five priced cases divide all spending by all tonnes over all draws, with refusals and failures. Their classes follow the stated inputs.
- One source per case re-opened and matching: [Egyptian straw](https://enterpriseam.com/egypt/goinggreens/what-would-it-take-to-get-black-cloud-fires-to-zero/), [Tkibuli](https://carbonherald.com/rewind-launches-worlds-first-deep-mine-carbon-storage-project-in-georgia/), [German deep ploughing](https://pmc.ncbi.nlm.nih.gov/articles/PMC5511150/), [New Zealand flipping](https://pmc.ncbi.nlm.nih.gov/articles/PMC6850463/) (its 2021 correction still not read), [Norway's forest report](https://www.landbruksdirektoratet.no/nb/filarkiv/rapporter/Vurdering%20av%20tilskuddsordning%20for%20gj%C3%B8dsling%20av%20skog%20Rapport%2036_2021.pdf).
- Five "examined" cells checked against the notes (whales, deep-rooted crops, deep water shafts, airborne dust, soil crusts): each was screened with a reason, not costed in full. "Examined" includes such screening.

**Corrected (old to new)**
- Stale air over waste lime: $14 to $18. The $19.6 film already assumes the cheapest contactor, so taking off $5.5 more counted the saving twice.
- Class C floors now include the $1.08 registry fee: ploughing 4.5 to 5.6, flipping 6.8 to 7.8, savanna fires 11 to 12, herds 26 to 27, soil residues 37 to 38.
- Deep flipping, expected: $113 to $122. A failed draw now keeps the emissions of the extra cattle.
- Residue in airless basins: "being examined" to "examined". Peat: "no net removal" to "examined" (screened; class C), since no source read shows that it removes nothing.
- "Straw in a salted, lined cell" to "dry": the note priced no salt.
- Reasons for membranes and light-driven sorbents now carry a figure.

**Still weak**
- A $6.9 contactor used in two floors is a central figure, not a floor. Neither floor comes near $20 without it.
- The flipping floor uses the whole measured difference of 179 t of carbon a hectare. With 72, the new topsoil gain alone, it would be about $16.
- "Same as" and "no net removal" cells have no bound. Of ten read, none looked able to change the verdict; that is judgment.

**Rule.** No mechanism in the two lists has been shown to meet an expected $20 at a documented site; heated serpentine is still being examined. The lists shared only 5 uncosted ideas, so completeness is not claimed, and the low bounds are floors, not expected costs.

**Index line.** | [coverage_e20](coverage_e20/README.md) | Is any way of removing CO2 still missing? | None shown to reach $20 at a documented site; serpentine pending; six floors under $20; five priced at $82-331 (four class C or unproven, one B); completeness not claimed | two models, one checking |

**Changed after this check (1 Jan 2027, first author):** both leads are now "examined", with figures from their checked notes (serpentine $1,650 to $2,030, floor $96; basin $256 or $344, floor $34, replacing $359-483 and $36). The $31 for lined waste lime was credited to the wrong note: it derives from $32.2 in [reconcile_lowest](../replication/reconcile_lowest/README.md), less the contactor saving. Counts are 83 examined, 12 same, 10 no net removal and 43 not examined; the rule no longer has a pending cell.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Basin figures updated by their check.** The [basin note](../anoxic_e20/README.md) now gives expected $256 (class B reading) and floor $34, not $359-483 and $36.
- (1 Jan 2027 session) **Heated serpentine.** [serpentine_e20](../serpentine_e20/README.md) now reports expected about $1,650 to $2,030 (judged; anchored by no measurement), floor $96 and contract price $492.
