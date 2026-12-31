# The solid-amine machine: why two models agree, and what to quote

31 December 2026. **AI reconciliation of two AI models' desk estimates, then checked by a second AI session. Not an engineering estimate; no engineer or vendor has reviewed it.**

Costs are 2025 US dollars per net tonne of CO2 at a 7.5% yearly capital charge [A]. Tags: [S] read in an opened source, [N] from a sibling note, [D] computed by [`reconcile.py`](reconcile.py), [A] assumed.

## Findings

1. **This machine's best case is about $165, not $90** [D].
2. **It does not reach $100 on defended inputs.** Free sorbent still gives $104, a margin smaller than the uncertainty of the other lines [D].
3. **The two models agreed by offsetting errors, and shared one.** Both left out the balance of plant (electrical gear, controls, water, cooling, site, buildings), about 40% of the published plant's installed cost [D on S].
4. **Reconciled all-in: 1,020 / 370 / 165** (documented / central / best) [D], not 1,020 / 279 / 90 [N].
5. The $5 answer does not change [D].

## The bridge

$ per net tonne [D from N and S]; reasons in [bridge.csv](bridge.csv).

| Difference | Central: study | replication | gap | **ruled** | Best: study | replication | gap | **ruled** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Contactor, chamber, fan and vacuum equipment | 41.8 | 41.7 | -0.1 | **48.3** | 18.3 | 11.6 | -6.7 | **21.2** |
| Power for fans and vacuum | 15.1 | 10.0 | -5.1 | **13.3** | 9.5 | 5.3 | -4.2 | **9.5** |
| Heat, and heat pump | 13.7 | 24.6 | +11.0 | **24.6** | 10.5 | 15.3 | +4.8 | **10.5** |
| Sorbent, with interest on the stock | 97.8 | 117.1 | +19.3 | **119.9** | 14.9 | 7.6 | -7.3 | **60.1** |
| Balance of plant | 0 | 0 | 0 | **17.0** | 0 | 0 | 0 | **9.8** |
| Labor, upkeep, tax, insurance | 50.1 | 36.0 | -14.1 | **64.3** | 10.8 | 9.8 | -1.0 | **18.3** |
| Water and land | 1.9 | 0 | -1.9 | **1.9** | 0.2 | 0 | -0.2 | **0.2** |
| Construction interest | 6.5 | 0 | -6.5 | **6.3** | 2.9 | 0 | -2.9 | **2.6** |
| Net tonnes per gross tonne | 0 | 0 | 0 | **0** | 0 | 1.0 | +1.0 | **2.8** |
| **Capture only** | **226.9** | **229.4** | **+2.4** | **295.7** | **67.0** | **50.6** | **-16.5** | **134.9** |

"Capture only" leaves out contingency.

## Rulings

**Sorbent: neither.** This is the largest line.

| | Study | Replication | Ruled |
|---|---|---|---|
| Central | 4.7 kg/t at $15/kg | 2.4 kg/t at $40 (0.8 mol/kg, 1.5 years) | 3 kg/t at $27 |
| Best | 3 kg/t at $4.8 raw-material cost | 0.36 kg/t at $15 (1.2 mol/kg, 5 years) | 3 kg/t at $15 |

- Prices are 2019 dollars, except the $4.8 (2026). Published prices run [$15-100/kg](https://www.netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSorbentSystem_070822.pdf) [S]. Best takes the bottom; central takes the middle of the $15-50 used by [Rosen et al.](https://mediatum.ub.tum.de/doc/1753174/1753174.pdf) [D on S].
- 3 kg/t is the low end of an estimate from developer data, 3-7.5; a [wider published range](https://arxiv.org/pdf/2411.09520) is 2.3-14 [S].
- **Best is not a central value in disguise.** 3 kg/t needs about 6,300 cycles at 1.2 mol/kg [D]. The longest test with published fade is 500; a field unit ran about 12,000 with fade unpublished [N]. A developer states [replacement every three years, "several thousand cycles"](https://edx.netl.doe.gov/dataset/1949b26f-ab23-48b1-ab38-1ece22fa3621/resource/90736856-c9f6-4557-88d8-61e6c462a58f/download) [S], without data.
- **Published sorbent lines, $ per tonne captured:** the National Academies' realistic cases give [$70-186](https://www.netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSorbentSystem_070822.pdf) (Exhibit 2-4) [S], above the $45 ruled best (both 2019 dollars). Stacking every favorable end of Rosen's ranges gives about $2 [D on S]; no source shows that combination in one material. The laboratory's own $4 uses a generic $0.20/kg sorbent [S].

**Balance of plant: include.** The US laboratory's 0.1 Mt/y plant itemizes it [S, Exhibit 6-8]. Scaled to 1 Mt/y and a smaller power load, size exponent 0.6 central, 0.4 best [A].

**Contactor: study, plus fans** from the Academies [S, Exhibit 2-4], whose source the laboratory calls "not clear". The chamber is a lidded pit, not a vacuum vessel.

**Fan power: study.** The replication's 155 kWh/t is too low: even 300 Pa needs about 260 at 60% capture [D on S].

**Heat: replication for central.** The study pays $3/GJ and names no source. A heat pump makes it at about $5/GJ [D on A]; COP 2 instead of 2.5 adds $4 [D]. Best keeps cheap nearby heat, which must be nearly carbon-free: from a gas boiler, best is $213, not $165 [D].

**Upkeep: study's approach on the fuller plant.** Central uses the laboratory's rates, 4.1% of plant cost a year including 2% tax and insurance, as for the hydroxide machine [D on S], and twice its crew for ten times the output [A].

**Net factor: 0.90 and 0.95.** The best published plant result is [93.1%](https://www.research-collection.ethz.ch/items/4fb34150-5abb-41d0-9adc-d3cd2d22ce79) [S, abstract], so 0.97 is too favorable.

**No plant has shown the capital cost.** Best uses about $400 per yearly tonne installed, central $890 [D]. The laboratory's 0.1 Mt/y model gives about $1,490 [D on S]. Climeworks' 900 t/y Hinwil plant reportedly cost [$3-4 million](https://www.carbonbrief.org/swiss-company-hoping-capture-1-global-co2-emissions-2025/), or $3,300-4,400 [D on S, press report].

## Reconciled figures

| $ per net tonne [D] | Documented | Central | Best on paper |
|---|---:|---:|---:|
| Capture only | 936 | 296 | 135 |
| **All-in, class A storage** | **1,020** | **371** | **165** |
| All-in at 5% / 12.5% capital charge | not run | 324 / 465 | 146 / 204 |

All-in adds the storage chain, contingency, owner's costs and decommissioning, once each. Central needs power at no more than about 60 kg CO2/MWh [D on A]; at 300 it is $486.

**What moves the best case, all-in** [D]:

| Change | $ |
|---|---:|
| Academies' own low sorbent line, $70/t | 195 |
| Same, with their low contactor and fan power | 163 |
| 5,000 cycles to replacement at $15/kg | 181 |
| 2.3 kg/t at $15/kg | 151 |
| Balance of plant left out | 144 |
| 3 years at $16/kg and a 1 h cycle, about 24,000 cycles | 131 |
| Sorbent at raw-material cost, as in the study | 119 |
| Sorbent lasting 5 years at $15/kg | 114 |
| Sorbent free | 104 |
| Raw-material sorbent, no balance of plant | 98 |
| Sorbent free, no balance of plant | 83 |
| 5-year sorbent, Academies' low contactor and fan power | 81 |

Below $100 takes a near-free or 5-year sorbent **and** another favorable step.

**Outside checks.** In 2025 dollars [D on S, A]:

- Climeworks projects [$170-230 per net tonne](https://edx.netl.doe.gov/dataset/1949b26f-ab23-48b1-ab38-1ece22fa3621/resource/90736856-c9f6-4557-88d8-61e6c462a58f/download) in 2035 at 1 Mt/y and $110 long term: about $185-250 and $120 restated (developer).
- [Young et al.](https://www.osti.gov/pages/servlets/purl/2424630) forecast $211-905 for solid sorbent with storage at 1 Gt/y. The new best is below that.
- **Some published models are below $165.** The Academies' lowest realistic case is about $110 capture only, roughly $140 with this note's storage chain; financing is not stated [S, Exhibit 2-5]. Rosen et al. find capture below $100 mainly past 1 Mt/y of cumulative capacity with very cheap power [S]. Neither is a plant engineering estimate.
- The [average disclosed air-capture price](https://cdr.fyi/) is $516 [S]. It is a price, not a cost.

## What to quote

- **Routes table, solid amine:** **1,020 / 370 / 165** in place of 1,020 / 279 / 90.
- **Low end of "what paper models allow":** **$165** in place of $90. The [hydroxide machine](../reconcile_machine/README.md) is $184 [N], too close to rank, and has the lower central, $250.
- **Roadmap, $100 row:** change "solid amine reaches it, 81 best" to "no machine reaches it on defended inputs". Cheaper sorbent alone cannot close the gap. The roadmap's $33 per gross tonne sorbent allowance becomes less than zero [D].
- Cheaper stacks (39 and 67 [N]) need waste not shown to be available.

**Suggested sentence:** "On paper, the cheapest machines that do not depend on scarce waste cost about $165-185 per net tonne at best (central $250-370); none reaches $100 on inputs we can defend."

## What neither model can settle

- **Sorbent use to replacement outdoors, with a price.** Central runs from $316 to $470 for $15-50/kg [D].
- **A vacuum-tight contactor's installed cost** (vendor quote); all figures may be low without it.
- **Balance of plant at 1 Mt/y;** the laboratory's estimate is ±50% [S].
- **Measured fan power, uptime, staffing,** and a source of cheap low-carbon heat.

Run `python3 -B reconcile.py`. It writes [bridge.csv](bridge.csv), [quote.csv](quote.csv) and [ledger.csv](ledger.csv) (rows for the study's merged ledger). Sources are in [sources.csv](sources.csv).

## Independent check (31 Dec 2026, second AI session)

**Confirmed** [S, D]: CSVs reproduced byte for byte before editing; bridge rows sum to the gap; balance-of-plant accounts match Exhibit 6-8; contingency, vacuum pump and condenser are counted once; the $60 sorbent ruling holds; interest, tax and insurance match the hydroxide reconciliation.

**Corrected:** "every Academies low value, $81" had swapped their own $70-186/t sorbent line for a 5-year one (with theirs, $163). The free-sorbent test is not decisive ($83 without balance of plant). $165 is below, not inside, the forecast ranges. Climeworks figures are now per net tonne. 3 kg/t is not the lowest published use. Added heat-carbon and power-carbon conditions; the headline "about $165" became "$165-185".

**Not checked:** sibling storage-chain figures; price indices. The Academies' chapter could not be opened (read through the laboratory report). The lidded pit and site works may overlap slightly.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Capture machines now have an expected cost.** With failures counted, a first large plant today is about $916 per net tonne (checker's variants $750-1,070), a mature plant on paper about $289, and by 2035 about $820 ($600-910). Earlier machine figures here are modeled costs without failures, or coarse ([machine note](../../machines_e20/README.md)).
