# Red team: one last attempt to reach $5 per net tonne

**AI desk work** (31 December 2026): a second model tried to break the study's "no"; a further AI session then checked and corrected the note. No measurement, expert review or outside contact. US dollars per net tonne of CO2, before subsidies, credits or revenue; dollar years are mixed. Tags: [S] read in an opened source, [N] sibling note, [D] derived in [`redteam.py`](redteam.py), [A] assumed, [U] search summary only.

## Verdict: nothing passes

| Attempt | Documented | Central | Favorable | Deciding point | Verdict |
|---|---:|---:|---:|---|---|
| 1. Mine clearing debris put at the bottom of the spoil instead of burned | $94 | $27 | $8.5 | the cleared trees are not replaced; no crediting method accepts it | **Not removal** (costs shown as if it were) |
| 2. Forest slash piles buried beside the pile instead of burned | $375 | $77 | $11 | machine time per bone-dry tonne (BDt) | Fail |
| 3. Floating Sargassum sunk in place | $1,518 | $210 | $25 | cost per wet tonne | Fail |

"Documented" is an unfavorable stack: published high costs where found, the rest assumed. "Favorable" sets every line at its best and is not a forecast.

## 1. Let the mine's own earthmoving bury the clearing debris

**Mechanism.** Surface mines clear vegetation next to places they are backfilling. At the western Cape York bauxite mines, cleared forest is [typically windrowed and burnt](https://doi.org/10.1016/j.jenvman.2021.113014) (PubMed abstract) [S]. Instead, place the debris low in the spoil. The study's wood burial pays for a [vault](../ancillary/README.md), cover and haul [N]; here the mine digs and covers anyway.

**Is it removal?** It depends on the reading:

| Reading | Share counted as removal |
|---|---|
| Carbon on the land: a standing forest is lost and not regrown because of the project | 0%; an avoided emission |
| [Puro's sourcing criteria v1.3](https://7518557.fs1.hubspotusercontent-na1.net/hubfs/7518557/Clarification/Puro%20Biomass%20Sourcing%20Criteria%20v1.3.pdf), category P: land-clearing biomass is "non-renewable" and "shall not result in the issuance of CORCs" [S] | 0% |
| Burn baseline only, which [Isometric's feedstock rules](https://registry.isometric.com/module/biomass-feedstock-accounting) could allow for government-sanctioned clearing of land that is neither protected nor high-value [S] | 40% of the buried carbon at Puro's default decay; 90% at best [D] |

Crop and thinning residue, which the study counts, comes from land that keeps growing biomass. This does not. Later mine rehabilitation is in the baseline.

**Storage: class B is assumed, not shown; none of it is class A.** One log under 2 m of waterlogged clay lost at most about 5% of its carbon in [3,775 years](https://par.nsf.gov/servlets/purl/10545037) [S]. Broken spoil is not clay. Above the water table it admits oxygen; below it, decay makes methane. [Puro's burial method](https://docs.google.com/document/d/1FQvNgp9jH2LHYsqPpj8otCU25FIfSXYtrfl0r2FPYdk/export?format=pdf) assumes 8.8% carbon loss, half as methane, none oxidized [S]: 0.82 t CO2e per BDt against 1.83 t buried [D].

**Cost lines**, $/net t under the burn-baseline reading [D]:

| Line | Documented | Central | Favorable |
|---|---:|---:|---:|
| Handling, with machine capital, labor, maintenance | 73.7 | 19.1 | 4.0 |
| Overhead and insurance, 10% | 7.4 | 1.9 | 0.4 |
| Engineering, permits, closure [A] | 1.0 | 0.5 | 0.1 |
| Monitoring [A] | 6.0 | 3.0 | 1.0 |
| Registry fee, Isometric ([schedules](../evidence/verification/README.md)) [N] | 6.0 | 3.0 | 3.0 |
| **Total** | **94.1** | **27.5** | **8.5** |

- **Handling per BDt.** Documented: $54, the [interview mean for piling plus burning](https://www.frontiersin.org/journals/forests-and-global-change/articles/10.3389/ffgc.2024.1496190/full) slash [S], a stand-in. Central: $14, from the $1.31/t mine load-and-haul [N], times 6 for bulk [A], at 45% moisture [A]. Favorable: $6.5, from [published loader and dump-truck rates for slash](https://www.mdpi.com/1999-4907/9/3/121/html) [S], a 1 km round trip [A] and no placing cost.
- **Net CO2 per BDt:** 0.74, 0.75 and 1.65 t. The first two use Puro's defaults; the last assumes 95% retention and almost no methane [A]. All deduct fuel [A] and the 3% char a burn would leave [A].

**Avoided burning (separate column).** Crediting the saved burn, about $7 per BDt [S, D], gives $83, $17 and $3.6. That is a co-benefit on an avoided emission, not a pass.

**Law and method.**

- The US [federal rule](https://www.law.cornell.edu/cfr/text/30/816.107) and [Virginia's](https://law.lis.virginia.gov/admincode/title4/agency25/chapter130/section816.107/) bar burying woody material in steep-slope coal backfill unless the regulator finds the fill stays stable [S]. Other countries' law was not read.
- Isometric's [mine module](https://registry.isometric.com/module/biomass-storage-subsurface-mines/1.0) excludes "open pit surface mining operations of any type". Its [burial module](https://registry.isometric.com/module/subsurface-biomass-storage) requires a synthetic liner, a base 10 ft above groundwater and 50 years of monitoring after closure [S].

**Scale.** Industrial mines directly removed [3,264 km2 of tropical forest in 2000-2019](https://doi.org/10.1073/pnas.2118273119) [S]. At 75 BDt/ha [A] that is at most 0.9 Mt/y with every mine taking part [D]. Clearing outside the tropics was not counted.

## 2. Bury slash piles where they are

US national forests pile thinning residue and burn it; dig beside the pile and cover it. The forest regrows, so this can count as removal. Machine piling alone costs about $23 per BDt ([$311 per acre](https://www.frontiersin.org/journals/forests-and-global-change/articles/10.3389/ffgc.2024.1496190/full), standard deviation $320, over a modeled 13.5 BDt) [S, D], and burial is at least a second such pass. Central adds 5 m3 of digging at $3/m3 [A], giving $38. Favorable takes $15 [A], less than the piling pass, with near-perfect storage; with $1 monitoring and a $3 fee it is $14. The 11 forests studied hold about 1.15 million BDt a year [S].

## 3. Sink Sargassum in place

A wet tonne holds [54.3 kg carbon](https://pmc.ncbi.nlm.nih.gov/articles/PMC8105394) [S], or 0.20 t CO2. The share staying out of the air is assumed at 10%, 30% and 70%. Cost per wet tonne is $30 [A]; $12, from a harvest figure under $100 per dry tonne [U]; and $3.3, from an MIT abstract claiming [cleanup under $1/m3](https://dspace.mit.edu/entities/publication/95d7ea95-fcee-4fe2-bfb6-498a8fc5f119) for collection and pumping to 150-200 m [S], at 0.3 wet tonnes per m3 [A]. The favorable figure is a developer claim on assumed uptake. No registry offers this route, and ocean-dumping law was not checked.

## Limits

- Retention in spoil, debris per hectare, monitoring cost and haul distance are assumed. No mine-site handling cost was found.
- Acid drainage, settlement, fire and long-term liability are not priced.
- Not opened: a West Virginia clearing study, two Forest Service pages (403), North Dakota earthmoving rates (timed out). [`sources.csv`](sources.csv) lists what was read and how.

Run `python3 -B redteam.py`; it writes [`attempts.csv`](attempts.csv), [`ledger.csv`](ledger.csv) and `sources.csv`.

## Independent check (31 Dec 2026, second AI session)

**Reproduced.** All three CSVs matched byte for byte before edits; dry-tonne, carbon and CO2 arithmetic was right.

**Ruling on attempt 1: not removal.** Even under the reading that admits it, the first favorable $4.0 needed three inputs I do not accept:

- *The fee.* It used Puro's $1.02, but Puro issues no credits for this feedstock. Isometric's $3 alone gives $6.0.
- *Handling at $4 per BDt.* Published rates give $5.4 to load and unload slash with no travel at all, exactly the most that first stack allowed.
- *Monitoring at $0.25*, or $250,000 a year for scattered sites worldwide. My $1 is also an assumption.

**Corrected (old to new).**

- Attempt 1: 125 / 17.9 / 4.0 to 94 / 27.5 / 8.5; "paper case" to "not removal"; scale 1.4 to 0.9 Mt/y. The documented case fell because 50% retention gave way to Puro's default.
- The note said Isometric excludes native forest. SC1.3 excludes *primary* forest, meaning native species with no visible human activity, and governs forestry residue; clearing residue falls under SC7.1, which can admit it. The barrier there is the storage rules. Placing wood below the water table, as first proposed, breaks one of them.
- The woody-backfill bar is federal, not one state's.
- Attempt 3 favorable: $8.5 to $25. The note treated 1 m3 of loose weed as 1 wet tonne, and said the MIT figure excluded sinking; it includes it.
- Attempt 2 documented: 377 to 375 (methane factor 28 to 27.9).

The original $4.0 stays in `ledger.csv`, marked not removal, paper case and superseded; no other row is at or below $5.

**For the study's summary.** A last adversarial attempt with three new routes did not break the "no". The nearest, burying a surface mine's clearing debris in its own spoil, first appeared to cost $4.0. It should be described as an avoided emission, not a removal: the cleared forest is not replaced, one major registry issues no credits for such biomass, and the other's storage rules exclude the site. Counted as removal anyway, it costs about $27 centrally and $8.5 with every line favorable, for under 1 Mt a year. The other two cost $11 and $25 at best. The attempt adds one lesson: when digging is free, handling, monitoring and the registry fee together still exceed $5.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Slash piles (attempt 2).** A separate rebuild of buried wood gives $72-91 central, or about $180 if branches decay as in landfill tests, and $25-32 with free slash at 1 Mt a year ($48-62 at 10,000 t) ([biomass rebuild](../replication/biomass/README.md)). The $77 central is inside that range. The $11 favorable is too low, since it assumes near-perfect storage. The verdict, fail, stands.
