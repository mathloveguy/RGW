# Blind replication: capture-only cost of machine air capture at about 1 Mt/yr

**This is AI desk work: a replication by a second model, not a measurement or expert review.**

**Phase 1 numbers frozen at 03:21 KST, 31 Dec 2026**, before any file of the study under `routes/` was opened.

## Method

`python3 replication.py` rebuilds `lines.csv` and `results.csv`. Unit: 2025 USD per net tonne. Capital charge 7.5 %/y. Excluded: compression, transport, storage, MRV, owner's costs, decommissioning. Gas $3.5/GJ (Keith). Electric heat: resistive for kilns (cheaper of gas or electricity); heat pump with COP 2.5 for amine. 2016$ escalated by 1.33 (1.25 in best) [A]. Tags: [S] source opened, [D] derived, [A] assumed. Sources: `sources.csv`.

- **A1** KOH contactor with calcium loop: Keith 2018 Table 3 capital and Table 2 energy/O&M [S]. Compression removed. Central/best use atmospheric-pressure product.
- **A2** same contactor, carbonate causticised by free or cheap waste alkali: Keith contactor [S], the rest [A]. No plant of this kind is documented.
- **B** solid amine TVSA: documented = NETL Case 0B (100 kt/yr, gas-fired) less compression [S]; central/best built bottom-up from NAS ranges quoted by NETL [S] plus assumptions.
- **C** moisture-swing resin into alkaline solution: documented = practical case of an arXiv preprint [S]; central/best bottom-up.
- **D** passive lime looping (added as a contender): almost entirely [A].

Fan energy [D]: pressure drop x air volume per tonne (at 75 % capture) / 0.7 = 69 kWh/t at 100 Pa.

## Results (USD per net tonne)

| Architecture | Documented 0.03 / 0.01 | Central | Best on paper |
|---|---|---|---|
| A1 KOH + Ca loop | 248 / 248 | 162 / 156 | 134 / 115 |
| A2 KOH + waste-mineral sink | 217 / 212 | 114 / 112 | 55 / 54 |
| B solid amine TVSA | 818 / 818 | 229 / 212 | 51 / 39 |
| C moisture swing to solution | 670 / 670 | 203 / 199 | 23 / 23 |
| D passive lime looping | 278 / 266 | 121 / 111 | 58 / 50 |

Prices are $/kWh. Documented B and C are published totals on their own fuel or power prices.

## Lines, central / best, at $0.03/kWh (USD per gross t, then correction)

| Line | A1 | A2 | B | C | D |
|---|---|---|---|---|---|
| Contactor capital | 23 / 22 | 23 / 22 | 38 / 11 | 23 / 8 | 38 / 11 |
| Air-side electricity | 2 / 2 | 2 / 1 | 8 / 5 | 0 / 0 | 0 / 0 |
| Sorbent make-up and inventory | in O&M | 5 / 2 | 105 / 7 | 101 / 4 | 6 / 2 |
| Regeneration energy | 18 / 18 | 15 / 0 (waste alkali) | 14 / 11 | 5 / 0.3 | 18 / 16 |
| Other capital | 57 / 53 | 30 / 14 | 8 / 4 | - | 11 / 7 |
| Other electricity, water | 6 / 3 | 2 / 1 | 2 / 0.5 | 13 / 3 | 5 / 4 |
| Labour, upkeep, overhead | 40 / 29 | 27 / 13 | 32 / 9 | 31 / 7 | 30 / 15 |
| Net-to-gross correction | 16 / 7 | 11 / 3 | 23 / 3 | 30 / 1 | 12 / 3 |

Net factors (central / best): A1, A2, D 0.90 / 0.95; B 0.90 / 0.95; C 0.85 / 0.94 [A].

Key inputs for B and C (central / best): swing capacity 0.8 / 1.2 and 0.7 / 1.0 mol/kg; cycle 1 h / 45 min and 2 h / 1 h; sorbent life 1.5 / 5 and 3 / 10 years; price $40 / 15 and 20 / 7 per kg; contactor $500 / 150 and 300 / 100 per t-yr. B heat 4.3 / 3.4 GJ/t; fans 250 / 155 kWh/t. NAS ranges: life 0.25-5 y, price $15-100/kg, heat 3.4-4.8 GJ/t.

## Answer: what is the lowest capture-only cost defensible on paper?

- **About $50-55 per net tonne** is the lowest I would defend for hardware resting on published equipment or parameter ranges: solid amine at the favorable end of every NAS range ($51; $39 at $0.01/kWh), or a KOH contactor feeding a free waste alkali ($55). Neither is a demonstrated plant; the amine case needs five-year sorbent life, $15/kg and $150/t-yr equipment together, and the alkali case needs about 1.7 t of free Ca(OH)2-equivalent per tonne CO2 (1.7 Mt/yr), for which I counted no supply study.
- **The arithmetic minimum is $23** (moisture swing). I do not defend it line by line: the $100/t-yr structure, 10-year life and $7/kg resin have not been shown together, and the product is a dilute solution that still needs an alkalinity sink, priced outside this boundary.
- Central estimates are **$110-230**. A calcium loop is at least $115 even at best because of kiln-side capital and O&M.
- Nothing here approaches $5. In the lowest case, contactor capital (8) plus labour and upkeep (7) already exceed $5 before sorbent, water or energy.

## Weak points

A2 and D rest mostly on assumptions; B's documented case is a 100 kt plant; the moisture-swing source is a preprint whose best-case ($66 to 15 MPa, less $109 extraction) cannot be split consistently. McQueen 2020 could not be opened. Documented values are not the worst published anywhere: first-of-a-kind studies report higher.

## Comparison with the study (Phase 2, written after freezing; numbers above unchanged)

Read after freezing: `roadmap/README.md`, `levers/README.md`, `levers/waterfall.csv`, then, to trace causes, parts of `enrich/plant/README.md`, `levers/sorbent/README.md`, `roadmap/roadmap.py` and its CSVs. Theirs include interest during construction (about $2-6); mine do not. My A2 is compared with their (d), hydroxide film on waste lime.

| Capture only, $/net t | Mine central / best | Study central / best | Differs by more than a third? |
|---|---:|---:|---|
| Hydroxide, calcium loop (A1, a) | 162 / 134 | 109 / 88 | yes, both |
| Solid amine (B, b) | 229 / 51 | 186 / 60 | no |
| Humidity swing (C, c) | 203 / 23 | 138 / 33 | central yes; best just under |
| Waste alkali (A2, d) | 114 / 55 | 86 / 42 | no (central borderline, 33 %) |
| Passive lime looping (D) | 121 / 58 | not stacked (magnesia 54-70, other boundary) | - |

Lines differing by more than a third ($/net t, mine vs theirs):

| Line | Figures | Cause | Better supported |
|---|---|---|---|
| A1 contactor, central / best | 28 / 24 vs 13 / 10 | mine is Keith's fan contactor; theirs a wind-driven cassette design | **mine** (vendor-based estimate against an unbuilt design) |
| A1 loop capital and energy | 84 vs 55 | I escalated 2016 dollars by 1.33; they did not | **mine**, since the unit is 2025 USD |
| A1 O&M | 44 vs 27 | escalation, and I used $30/t where Keith's grid-power row gives $26 | **mixed**: theirs on the row, mine on dollar year |
| B sorbent, central | 117 vs 79 | $40/kg and 1.5 y against about $15/kg and a use rate | **neither**; their use rate has a (second-hand) developer source |
| B sorbent, best | 8 vs 15 | my 5-year life implies 0.36 kg/t | **theirs**: published early use is 3-7.5 kg/t; at 3 kg/t and $15 my best B would be near $90, and their $60 is also optimistic |
| C contactor, central / best | 26 / 8 vs 9 / 3 | my frame cost is a bare assumption | **theirs** (itemized) |
| C resin, central | 119 vs 59 | $20/kg against $7/kg; inventory similar | **mine** on price (the source range is $7-100 and their central takes the bottom) |
| C resin, best | 5 vs 17 | 10 y and 1.0 mol/kg against 5 y and 0.47 | **theirs** (capacity taken from a measured isotherm; 10 years never shown) |
| C water, central | 15 vs 49 | their delivered desalinated water, $4.78/m3 | **theirs** |
| C labour, upkeep, central | 37 vs 14 | my $15 crew plus 3 % of capital | **neither** |
| A2 contactor, central / best | 28 / 24 vs 15 / 11 | fan contactor against wind film | **mine** on existence; theirs if wet wind packing works |
| A2 labour, upkeep, best | 13 vs 8 | assumptions | **neither** |

Matching totals hide offsets: B best agrees although my sorbent line is half theirs, and C's central gap would be larger with their water price (about $235).

## Verdict

**My independent work supports the statement that no defended machine stack reaches $5 with ancillaries free, and supports "tens of dollars" but not "$33" as a specific figure.** My lowest is $23 for the same architecture (humidity swing), about a third lower, and that rests on a combination I trust less than theirs; corrected toward their measured capacity and 5-year life it would move back to about $33. My lowest for hardware with better-published inputs is $50-55. So $33 should be read as the bottom of a stack of untested favorable assumptions, with perhaps $25-60 around it, not as a demonstrated or physical floor. "Cannot" is stronger than either piece of work shows: neither derives a lower bound above $5 (ideal separation work costs only a few dollars); both show that every itemized design lands several times higher. One substantive correction for the study: its calcium-loop figures ($109 / 88) look low: mine are about half as high again ($162 / 134), mainly because Keith's 2016 dollars were not escalated (about $33 of the central gap) and because my fan contactor costs about twice their wind design.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Passive looping.** The magnesia $54-70 in the table above is superseded. Rebuilt all-in, documented / central / best, magnesia is $8,840 / 681 / 222 and calcium with a gas kiln $1,018 / 421 / 186 ([looping rebuild](../looping/README.md)).
- **Reconciled.** The gaps with the study were ruled on line by line ([calcium loop](../reconcile_machine/README.md); [amine](../reconcile_amine/README.md); [resin and waste-lime film](../reconcile_lowest/README.md)). Capture only, central / best: calcium loop 191 / 142, solid amine 296 / 135, resin 265 / 37, waste-lime film 179 / 64. All-in: 249 / 184, 371 / 165, 365 / 56, 219 / 77. Both models were too low: each had left out about a fifth of the calcium-loop plant's direct cost or its tax, insurance and interest, and both left out the amine plant's balance of plant. This note's figures are not to be quoted as estimates; the frozen results are kept as the record.
- **Dollar year.** The comparison above uses the study's unescalated figures. The [dollar-year audit](../../basis/README.md) restates them in 2025 dollars, capture only, central / best: calcium loop 143 / 115, solid amine 227 / 67, resin 148 / 35, waste lime 107 / 56. The calcium-loop gap falls from 53 / 46 to 19 / 19, inside the one-third mark; the reconciliation above settles the rest. The study's figures include 9 / 7 of interest during construction that this replication omits, so like for like the gap is about a fifth or more. The rest is mainly the contactor design. The frozen results are unchanged.
- **The 1.33 and 1.25 factors.** The audit finds 1.49 for plant capital from 2016 to 2025. At that factor this replication's calcium loop would be about 173 / 149.
