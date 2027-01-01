# Systematic sweep of cheap management switches (E20)

**AI model results from desk work. Nothing was measured by us, nobody was contacted, and no expert has reviewed this.** Storage is for decades only (class C), **not durable removal**. All five priced switches are **paper cases**.

**Result.** We filled a matrix of 120 cells (12 systems by 10 levers) and priced the five unpriced switches with the lowest published floors. None has a lower expected cost than [early savanna burning](../fire_e20/README.md) (about $38 per net tonne): the lowest is $81, for keeping fire out of Brazilian savanna, which also destroys savanna species.

2025 US dollars. "Expected" is all discounted spending over all discounted tonnes in 200,000 draws, refusals and failures included. Only carbon still standing at year 30 counts, as in [switch_south_e20](../switch_south_e20/README.md). Tags: [S] opened source, [D] derived, [A] assumed, [U] search extract or unverified. Rebuild: `python3 -B switch_sweep.py` (about a minute).

## The matrix

[matrix.csv](matrix.csv) has every cell, filled before anything was priced.

| Cells | Count |
|---|---:|
| All | 120 |
| Filled with a switch | 78 |
| - already priced or screened by this study | 19 |
| - floor computed here from published cost and gain | 7 |
| - switch named, but no published cost or gain read | 52 |
| No switch found | 42 |

Of the 78, 38 are removal, 6 are mixed, 13 only avoid emissions (they earn nothing here) and 21 are unclear. One cell, savanna fire, holds a second switch (keeping fire out), which gives an eighth floor.

[Floors](floors.csv), USD per tonne: island browsers 0.37; pasture legume 4.1; budworm 5.1; phosphorus on pine 5.5; savanna without fire 7; cleared mangrove channels 15; eelgrass seed 230; taller hedges 420. These are bare cost over gain, with no failures or monitoring; the island 0.37 uses the island paper's 90 t gap (the price table's 1.0 uses 24 t). The first five were priced. Nitrogen on conifers keeps its older bound of 47.

## The five prices

| Switch | Floor | Central | Expected | 10th percentile | Draws at $20 or less |
|---|---:|---:|---:|---:|---:|
| Keep fire out of Cerrado savanna, Brazil | 6.68 | 55.7 | **81** | 46.9 | 0.25% |
| Phosphorus once, at planting, on poor pine land, US South | 6.53 | 152 | **142** | 65.5 | 0.03% |
| Take introduced browsers off a dry island | 1.0 | 79.1 | **163** | 74.9 | 0.27% |
| Sow the legume Desmanthus in pasture, Queensland | 4.31 | 121 | **269** | 92.9 | 0.01% |
| Spray early against spruce budworm, eastern Canada | 4.62 | 182 | **273** | 116 | under 0.01% |

Here the floor sets every input at its good end; central means it works and is allowed. Supply was not established for any of them.

**Savanna without fire.** Fire protection is cheap per hectare but stops little fire. In the Cerrado, [public units spend $5.32 a hectare a year](https://www.aliancadaterra.org/_files/ugd/18a265_69d4f963acd24c3ab3f32f3a4b711f7e.pdf) and burn 12-18% less; a private programme spends about $16 and burns 50% less [S]. Where fire stays out, a Cerrado study reports [1.2 t carbon a hectare a year](https://news.ncsu.edu/2017/08/tropical-grasslands-need-fire) [S], but plots in Kruger measured [0.35 over six decades](https://par.nsf.gov/servlets/purl/10343731), and those authors call 1.2-1.8 a clear overestimate [S]. We use 0.5. At 1.19 the expected cost is $37.9; at 0.35, $128. The Cerrado authors found 27% fewer plant species where forest took over [S], so we give a 40% chance of refusal [A].

**Island browsers.** After sheep left Santa Cruz Island, California, [woody cover rose 23 points on transects and 51.5 points on maps](https://escholarship.org/uc/item/2td8d19f) with nothing planted [S]. Goat removal cost [$9 a hectare on northern Isabela and $110 on Santiago](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0018835), Galapagos [S, opened by the checker]. Three things raise the cost:
- *Carbon.* The island paper multiplies cover by a gap of 90 t carbon a hectare between grass and scrub, taken from elsewhere; its island total (1.73 to 3.41 million t) does not match its own "about 70%" [S]. Measured southern California sage scrub holds [24 t more than grassland](https://www.watershedhealth.org/_files/ugd/ceb944_ecc35c9652ff4cc8a3b2bb457a5eb0fa.pdf) [S]. We use 24.
- *Additionality.* Conservation bodies already pay. The obvious next island, Catalina, already has its permit, so it would not count.
- *Consent.* That permit was taken to court [U].

**Phosphorus on pine.** The response is large (about 3.5 m3 of wood a hectare a year on the poorest soils [U]) and survey cost is [$118.60 an acre](https://www.aces.edu/blog/topics/forestry/costs-trends-of-southern-forestry-practices-2024/) [S], but it is common practice and the stand is felled at about 25 years.

**Pasture legume.** Twelve paired paddocks show [0.47 t carbon a hectare a year, or 0.28 on equal soil mass](https://connectsci.au/sr/article/64/5/SR25128/273082/Soil-carbon-sequestration-under-the-tropical) [S]. More than half of earlier sites kept no stand [S], and better pasture invites more cattle.

**Budworm.** Spraying costs [C$40 a hectare](https://mdpi.com/1999-4907/10/5/448) [S]. Most of its benefit is trees that do not die, which is avoided emission. Only kept growth counts.

## Could any of them beat $38?

Only if favorable inputs are taken as certain ([sensitivity.csv](sensitivity.csv)):

- **Islands:** $27.5 if Santa Cruz's cover change and the 90 t gap both held; $18.1 with that cover change, the measured 24 t, Isabela's cost and no other payer. That joins one island's best result to another's cheapest cost, so it is not a design. With nobody else paying, and nothing else changed, $75.5.
- **Phosphorus:** $42.8 if nobody else would fertilize; $22.7 if, in addition, the trees were never felled.
- **Savanna without fire:** $33.6 with the Cerrado rate, a certain gain and certain consent.
- **Budworm:** $65.6 with all sprayed stands at risk and none sprayed anyway. **Legume:** $141 with the reported 0.47 certain.

Across the five, the switch itself is the cheap part. Doubt about additionality, monitoring and failures turn floors of $1-7 into 12 to 160 times as much.

## What carries the figures

| Input | Switch | What would settle it |
|---|---|---|
| Who else would pay | islands, phosphorus, budworm | a list of islands with browsers, owners and funding status; landowner surveys |
| Carbon per hectare of change | islands, savanna | soil and plant sampling on Santa Cruz and a grazed twin; Kruger-type plots in the Cerrado |
| Share of plantings that take | legume | a census of sown paddocks |

## If the switch is turned back

Browsers and fire must be kept out for good, and felled pine replaced. One reserve that had excluded fire lost 85% of its area in one fire [U]. Losses after year 30 are not priced in any of the five.

## Cells that could not be filled

- **No switch found (42):** mostly tundra (seven levers), urban land, lakes, open ocean and cropland margins.
- **No cost or gain read (52):** the most promising are **beavers** (98 t carbon a year at [one Swiss wetland](https://www.birmingham.ac.uk/news/2026/beavers-can-turn-riverbeds-into-powerful-carbon-sinks-new-research-shows) [S], but mostly dissolved carbon held underground, not shown to come from air, and no cost per site read); **nitrogen-fixing trees sown into young tropical regrowth** ([nitrogen made new fallow grow 95% faster](https://news.mongabay.com/2026/01/blew-us-away-researchers-find-nitrogen-boost-spurs-faster-tropical-forest-growth/) [S], but no trial of sown legumes was read); **refilled shallow lakes**; and **falcata alfalfa in prairie** (source refused access).

These are gaps in our reading, not proof that nothing is there.

**What a second person would most likely add:** water-spreading banks in drylands, drain blocking in northern forest, stock kept off marshes and stream banks, and seed dispersers.

## Changed after a first result

The island carbon gap was first 18 t a hectare, pieced together from partial figures; the measured 24 t was then found and read. Floor 1.17 to 1.0, central 105 to 79.1, expected 212 to 163. No other input or design changed; two sensitivity rows for islands were added.

## Limits

- Chances of refusal, failure and additionality are judgment ([inputs.csv](inputs.csv)).
- Several costs and gains are search extracts ([sources.csv](sources.csv) says which); the phosphorus gain and the budworm growth loss carry weight and were not read in full.
- One switch per cell, chosen by one reader in about an hour.

## Overlap with a blind list

Another AI worker listed 51 switches without seeing this matrix ([switch_list_e20](../switch_list_e20/README.md)). The checker matched them by judgment ([overlap.csv](overlap.csv), [counts](overlap_counts.csv)):

- Of the 51 listed, 32 are in the matrix as the same action, 8 only as a related one, and 11 not at all (9 of them removal).
- Of the matrix's 79 switches, 30 are in the list; 49 are not.
- Of 15 listed removal switches with a floor under $5: 2 priced here, 6 earlier, 1 has a floor only (mangrove channels), 1 is priced only as a related action (balance quota), 2 are named but unpriced (wolves $0.26, beavers $1.10), and 3 were missed: wild grazers kept numerous ($0.89), stopping the clearing of regrowth ($1.20), deep-rooted tropical grasses ($3.40). "Priced here" for legumes means tropical Desmanthus only.

**Completeness cannot be claimed.** Each search found things the other did not. The list's floors are search extracts and assumptions, not costs; most of these are marked part assumed.

## Independent check (1 January 2027, second AI session)

**Confirmed.** Two reruns were byte-identical to the shipped files. Opened and matching: the Galapagos costs (journal page), Alabama fertilizer cost, sage scrub 4.3 and grassland 1.9 kg C/m2, Santa Cruz cover change, Cerrado fire spending and burnt-area cuts, Kruger 0.35, Queensland legume gain. Still search extracts: the phosphorus gain (3.5 m3; not opened) and the budworm growth loss.

**Changed.** Galapagos costs [U] -> [S]; liana note 48-52 -> 48-59; two sensitivity rows and the overlap files added. No headline figure changed.

**Two cautions on the lowest expected figures.**
- *Phosphorus, $142:* it credits a mean stock (keep 0.5 over 28 years) although the stand is felled at about 25 years. If only what still stands at year 30 counts (roughly 5 of the 28 years), it is **$437**. The $142 is therefore a favorable reading of this note's own rule.
- *Savanna without fire, $81:* it assumes carbon gain rises in proportion to the cut in burnt area, although the rate compares no fire with fire every three years. If prevention does half as much, **$161**. The 0.5 rate also sits above the one long measurement (0.35), in a drier place.

The island figure leaves out roots and deeper soil, which may make it too high; not tested.
