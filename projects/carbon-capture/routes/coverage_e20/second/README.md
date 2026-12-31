# Which ways of removing CO2 did the study miss? A second, blind list

AI model results from desk work; nothing measured by us; nobody was contacted; no expert review. 1 January 2027. `python3 -B second.py` writes [methods.csv](methods.csv) and [unexamined.csv](unexamined.csv); what was opened or refused is in [sources.csv](sources.csv). Costs are US dollars per net tonne of CO2. Tags: [S] opened source, [N] study note, [D] derived, [A] assumed, [U] search summary or memory.

## Findings

1. **89 methods: 40 costed in the study, 28 screened with a reason or partial figure, 3 named without a per-tonne cost, 18 absent.** The last 21 are bounded here.
2. **No missed method is shown to meet an expected $20 at a documented site.**
3. **Four floors fall under $20, none for storage shown to last 1,000 years:** clay-sunk plankton blooms and iron-salt aerosol ($15), land biomass sunk in oxygen-free seabeds ($19), artificial downwelling ($20). A floor leaves lines out; it is not a cost.
4. **Most promising unexamined: land biomass sunk in oxygen-free basins.** Lowest defensible cost about **$19** [D on A]. A rough expected case on judged inputs gives **$129** (median draw $112, 10th percentile $77, no draw at $20) [D on A]. An [EPA research permit for 20 sacks in the Orca Basin](https://theconversation.com/a-deep-ocean-climate-plan-wins-rare-epa-approval-but-is-sinking-plants-in-the-sea-the-answer-282361) [S] is a documented test site, not a supply. The study's [$20 page](../../target20/README.md) has a quick estimate for it (best $18, central $100) but no note.
5. **Closest for durable storage: heat-treated serpentine left in air**, floor **$23** at 50% conversion, $12 if every bit reacted, before the furnace's capital [D on A, U]. A [project is announced at the Bell Mine, Quebec](https://www.financialcontent.com/article/gnwcq-2026-12-17-arca-announces-landmark-carbon-removal-project-to-build-canadas-next-clean-technology-industry), 24,000 t a year; its buyers pay about $492 a tonne (a price, derived) [S, D]. The announcement does not mention heating; a [buyer's list](https://frontierclimate.com/portfolio) says the company uses it [S]. The study costed tailings without heating. **This is the one I would have someone rebuild.**

## Unexamined methods under $45

Floors stack favorable inputs; [unexamined.csv](unexamined.csv) lists all 21 with their lines and claims.

| Method | Floor | Class | Published claim (who) | Documented site |
|---|---:|---|---|---|
| Clay or harvest sinking of blooms | 15 | B | 10 ([researcher's target](https://irving.dartmouth.edu/research/ceraweek-2025/ocean-carbon-sequestration-using-clay-minerals)) | none |
| Iron-salt aerosol | 15 | B | none opened | none |
| Biomass in anoxic basins | 19 | unproven | 10-80, 20 [U] | research permit |
| Downwelling | 20 | C | called unlikely to compete [U] | none |
| Air CO2 into deep ocean water | 20 | B | none | none |
| Capture on LNG cold | 22 | A | 70, capture only ([authors' model](https://www.chbe.gatech.edu/news/2025/07/study-demonstrates-low-cost-method-remove-co2-air-using-cold-temperatures-common)) | none |
| Light-swing sorbent | 22 | A | none | none |
| Hydrochar or torrefied burial | 22 | B | none | none |
| Heated serpentine | 23 | A | 80-120 at scale [U] | Bell Mine |
| Salt-dried biomass | 24 | B | 60 ([authors, patents filed](https://news.berkeley.edu/2023/04/11/to-more-effectively-sequester-biomass-and-carbon-just-add-salt/)) | none |
| Seawater halophytes | 26 | unproven | none | [yield trial](https://www.osti.gov/scitech/biblio/10124161) |
| Light-driven seawater capture | 31 | A | none | none |
| Oxalate or formate salt | 32 | unproven | none | none |
| Membrane capture | 35 | A | 91-95 (model) [U] | none |
| Engineered durable algae | 44 | B | none | laboratory |

The rest: dryland forest on desalinated water $50; CO2 from air-separation plants at least $59 (a 3,000 t oxygen-a-day unit yields only about 3,000 t of CO2 a year); power-fed microbes $108; synthetic oil $162; export to space $523. Large-herbivore rewilding has no computable floor.

## How the floors are built

- **Anything that delivers CO2 gas** pays at least the study's lowest [compress-and-inject chain](../../replication/ancillary/README.md), $17.3 at 1 Mt a year [N], plus about $3.4 of fan power (113 kWh at $30) [A]. That is already over $20 before any capture equipment, by less than $2, so it rests on that one chain and on 1 Mt scale.
- **Ocean sinking** borrows monitoring, ship, overhead and permit lines from the study's [best iron case](../../replication/ocean/README.md) [N]. It assumes what that case assumes: monitoring spread over a vast area and sinking as good as the best experiment.
- **Sunk biomass** takes the residue as free, loading at $12 a dry tonne, 200 km by barge, $3 to sink, 1.46 net tonnes of CO2 per dry tonne and $3.1 of checking [N, A]. Residue with a fuel use is not free. The expected case adds a price for it and a 20% chance that nothing durable is credited. Permit refusal at scale is not modelled and would raise it.

## The earlier sweeps

The [first](../../coverage/README.md) and [second](../../sweep_e20/README.md) sweeps had 60 of my 89 items (58 and 8, overlapping), including three of the 21: downwelling, bloom sinking and sunk biomass, none priced. Reading them added four items to my list (fire charcoal, sediment biology, pyrite burial, soil leaching), marked in methods.csv.

## Limits

- **Blindness was partial:** the index and $20 page, read as instructed, name several sweep results.
- "Absent" rests on keyword searches of the notes, not a full reading.
- Several sources refused access, among them the main paper on anoxic storage. About 40 searches gave summaries, not opened pages.
- Methods grouped differently would give a different count. An 89-item list is not proof of completeness.

## Erratum (1 January 2027)

The figures above and in [unexamined.csv](unexamined.csv) are as first written. Where they differ from later work, use the later figure. Sunk biomass: the floor is **$36**, not $19, and the expected cost $359-483, not $129; drying, truck haul, fixed monitoring and overhead were left out ([note](../../anoxic_e20/README.md)). Other floors that omit a main line are superseded by the fuller bounds in the [matrix](../README.md): clay on blooms (no clay; $250 with it, on an unverified laboratory yield), deep-ocean CO2 (no capture; $150), membranes (no vacuum power), LNG-cold capture ($36), oxalate ($90), desert forest ($100), durable algae ($200), oxygen-plant CO2 ($91), microbes ($320), synthetic oil ($470), space ($4,400). Light-driven seawater capture: 25% of all sunlight usable was too generous ($78). Downwelling stays unsettled between $20 and $170, both on assumed pumping costs. Of the four floors under $20, only iron-salt aerosol (class B) is left, with downwelling in doubt.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Erratum figures superseded.** The [basin note](../../anoxic_e20/README.md) after its check gives expected $256 and floor $34.
