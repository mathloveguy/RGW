# Air capture in the Permian Basin and on the Gulf Coast: can a design reach 3 % of today's cost?

> **2 January 2027:** upkeep includes make-up and water; with the baseline's separate allowance, Permian is $214 / $258 (35 / 42 %), coast $216 / $263 (35 / 42 %) ([Texas 20 % note](../texas_s20/README.md)).

AI model results from desk work, 1 January 2027; nothing measured; nobody contacted; no expert review. A second AI session checked and corrected it ([below](#independent-check-1-january-2027-second-ai-session)).

**No examined design reaches 3 %. The target is about $16 a net tonne; the best mature design, reached only after some 12-14 doublings of capacity, is expected at about $236 in the Permian (45 % of the low end of today's designed cost) and $243 on the coast (46 %), and its floor with every input at its best end is $108-116 (20-22 %). A first plant costs about $507 if it works (96 %) and $809 expected (153 %).** One floor goes lower: dry-air moisture swing in the Permian, $43 (8 %), with its central case at $252.

2025 US dollars per net tonne of CO2 from ordinary air, stored 1,000 years or more (class A), capital at 7.5 % a year, no tax credit, oil recovery or product revenue. Every design is a **paper case**. Tags: [S] source read, [D] computed by `gulf_t3.py`, [A] judged, [N] sibling note, [U] search summary only.

## Today's cost

- **Permian (Ector County).** STRATOS: 500,000 t/y design [S], estimated construction cost $1.8bn, scope not stated [S]. Running as designed it would cost **$528-729** a net tonne (D on [machines_e20](../machines_e20/README.md) assumptions; middle 628). As delivered: over 2,000 t captured into stock, none reported stored [N], so no delivered cost exists. Target = 3 % of the low end = **$15.8**.
- **Gulf Coast.** No large plant is built. The baseline is the STRATOS design moved to the coast, humidity saving only water [A], so the same $528-729 and the same $15.8.
- **Lime-based context.** Heirloom's announced Louisiana plant ($475m, 17,000 t/y) rebuilds to $3,400-4,500 at nameplate [N]; its California plant (about 1,000 t/y [U]) publishes no capital. Neither is used as the baseline, which would have made the target much easier.

## Designs, stated before computing

- **PH / GH:** a 5 Mt a year hydroxide and gas-kiln complex with one kiln and compressor island, shared trunk line and wells, contracted solar and wind; Waha gas (PH) or coastal gas (GH).
- **PL:** lime in open layers on desert ground, no fans. **GL:** the same in roofed racks in humid air.
- **PM:** passive moisture swing in dry air.
- **GA:** solid amine regenerated on refinery waste heat.
- **GT:** hydroxide in existing cooling towers.

| $ per net tonne [D] (share of $528) | Floor | If it works | Expected, mature | Expected, first 5 Mt site |
|---|---:|---:|---:|---:|
| **PH**, Permian hub | 108 (20 %) | 199 (38 %) | **236 (45 %)** | 673 |
| PL, Permian open lime | 104 (20 %) | 345 (65 %) | 434 (82 %) | 1,630 |
| PM, dry-air moisture swing | 43 (8 %) | 252 (48 %) | 330 (62 %) | 1,440 |
| **GH**, coastal hub | 116 (22 %) | 203 (38 %) | **243 (46 %)** | 682 |
| GL, coastal racked lime | 116 (22 %) | 351 (66 %) | 446 (84 %) | 1,690 |
| GA, waste-heat amine, 1 Mt | 91 (17 %) | 260 (49 %) | 335 (63 %) | 1,090 |
| GT, cooling towers | 146 (28 %) | 358 (68 %) | 456 (86 %) | 1,900 |

No design meets 3 % expected, if it works, or at its floor; no simulated mature draw reached $15.8. "Mature" assumes the core step works and that learning succeeds: PH's capital is 12-14 doublings below STRATOS at the likely 8 % each, or 3,500-18,000 plants ([maturity.csv](maturity.csv)); about 11 doublings already mean some $5.5 trillion of above-$100 spending, and one learning draw in four never gets there ([buydown_e20](../buydown_e20/README.md)). The last column credits a first plant with the 5 Mt site discount; without it PH is $809 and GH $818. First plants cost more than STRATOS-as-designed because overruns, shortfalls and failures are counted.

## Cost tree and target tree

| $ per net tonne [D] | Today, as designed (low-high) | May cost at 3 % [A split] | PH floor | PH if it works | Why not lower |
|---|---:|---:|---:|---:|---|
| Capital charge | 371 | 3.5 | 69 | 112 | equipment price |
| Upkeep, labor, tax | 111-244 | 1.4 | 23 | 49 | follows capital |
| Kiln gas | 23-30 | 2.9 | 5 | 15 | calcining needs 4.05 GJ/t; gas price |
| Electricity | 8-40 | 1.4 | 4 | 7 | fans and compression; power price |
| Transport and storage | 13-39 | 5.5 | 7 | 14 | service price |
| Monitoring and registry | 2-4 | 1.1 | 1 | 2 | rules and practice |
| **Total** | **528-729** | **15.8** | **108** | **199** | |

## What stops it

1. **Plant capital and the upkeep tied to it:** $161 of the $199, ten times the whole target. This is today's engineering and equipment price, not physics.
2. **The energy and CO2 chain:** with PH equipment completely free, gas, power, storage and monitoring at their best ends still cost $16.9 (coast $24.8), above $15.8 [D]. These are commodity and service prices; physics alone does not exclude the target. Against the middle baseline (target $18.8) the Permian figure would pass by $2, still only with free equipment.

Changes applied one after another to PH's central case ([changes.csv](changes.csv)): installed capital cut to a tenth $54; upkeep 2 % $52; gas $1/GJ and a 4.5 GJ kiln $41; power $20, transport and storage $5, monitoring $1: **$30.5**, still twice the target.

## Shortest list of changes that would reach 3 %

All are needed together:

1. **Near-free kiln fuel**, or a sorbent released by a few GJ of waste heat. Waha prices were negative in 2026 [U]; this is a pipeline bottleneck, not a design basis.
2. **Installed plant and compressor at about $31 per yearly tonne** even with gas free [D], against $1,120 assumed for a mature PH and $3,600 for STRATOS. No examined design or source shows how.
3. **Transport, storage and monitoring near $6 a tonne.**

## What the situation does and does not give

- **Existing wells, pipelines and hubs:** little help. STRATOS has three permitted wells [S], but free transport and storage would save only $14 (199 to 185).
- **Cheap gas and power:** free gas saves $16; free power $7.
- **Waste heat:** solves the wrong line. Free heat moves GA only from $260 to $239; its boxes and sorbent dominate. A 1 Mt plant would need about 285 MW of heat around 100 C, continuously [D on A]. It cannot drive a 900 C kiln.
- **One very large plant against smaller ones:** PH as a single 1 Mt plant costs $238 rather than $199 (the saving from scale is judged [A]).
- **Cooling towers:** they save fans and a shell but force small plants.
- **Dry air or humid air:** dry air gives moisture swing the only floor under 10 %, on inputs no one has demonstrated. Humid air saves water for lime and hydroxide; no rate gain was credited.
- **Workforce and fabrication yards:** not priced separately.

## The input that carries the result

Installed capital. With STRATOS's own capital per tonne, PH if it works is **$555**, above today's low-end figure, because upkeep is less favorable than in that rebuild. The whole fall from $528 to $199 rests on a mature plant at about 31 % of STRATOS's capital (from the study's reconciled and sibling cases [N]). Audited STRATOS capital and scope, and its first year of stored tonnes, would settle most of this.

Favorable choices by this note, for the checker [A]: 5 Mt scale multiplier on regeneration and compressor (central 0.75); compressor low end $90; storage chain $5-17 per stored tonne. Unfavorable: storage is charged on kiln CO2 too, which sibling designs did not do.

## Changed after the first result

No design or input changed. Added: capital allowed with free gas, the STRATOS-capital test ($612 with a wrong denominator, corrected to $555), a unit fix to the waste-heat megawatts, the "11 doublings" label and house ledger columns.

## Limits

Gas prices, Class VI and Tracy facts beyond the two opened pages come from search summaries. No pipeline, well capacity, land, water, refinery heat or cooling tower was checked at a site. Permit refusals are not priced separately. A storage-cost report did not open. Files: `ratios.csv`, `results.csv`, `lines.csv`, `cost_tree.csv`, `budget.csv`, `inputs.csv`, `sensitivity.csv`, `ledger.csv`, `sources.csv`. Run `python3 -B gulf_t3.py` (about a minute, seed 20261231).

## Independent check (1 January 2027, second AI session)

**Confirmed.** Two reruns byte-identical; table figures match the CSVs; the $16.9 and $24.8 with free equipment, and the corrected $555, recompute. The Energy Intelligence page again gives $1.8bn as an estimated construction cost, 40 % above the 2023 figure, with no scope. No design meets 3 %, whichever baseline is used.

**The baseline** ([baseline_check.csv](baseline_check.csv)). Size and capital are documented; the 90 % use, 0.9 net factor, upkeep, energy and storage are the study's assumptions.

- The $615 (520-710) in other notes is the same plant: this note adds a dismantling charge (about $10) and rounds differently. [baseline_t3](../baseline_t3/README.md), finished during this check, gives $617 (552-686) here and $623 on the coast. Carry $617; the target is $18.5, or $15.8 from this note's low end.
- Range: upkeep at 2.5-5.5 % of capital a year makes $133 of the $201 spread. Capital 20 % lower or higher would widen it to $431-852. Full nameplate output gives $479 at the low end.
- PH's own inputs with STRATOS's capital, one plant: $582, so the baseline is not padded.

**Maturity** ([maturity.csv](maturity.csv)). $1,120 per yearly tonne is 14 doublings from STRATOS at 8 % each (about 18,000 plants), or 12 (3,500 plants) if the 5 Mt site discount is separate from learning. At 15 % it is 6-7 doublings, at 5 % it is never. So "about 11" was slightly low. The mature "expected" is conditional on that learning; it is not an all-failures figure.

**Changed.**

- Coast middle baseline $753 (a first plant at 70 % use, not as designed) -> $628.
- First-plant rows added to `ratios.csv`, without the 5 Mt discount: PH floor $224, if it works $507, expected $809 (was $673 with the discount); GH $232 / $512 / $818.
- `budget.csv`: capital in the floor case left out its own 0.748 multiplier (PH 950 -> 711). No other figure moved.

**Carry.** Against $528 (against the $628 middle): floor 20 % (17 %); mature if it works 38 % (32 %), expected 45 % (38 %); first plant if it works 96 % (81 %), expected 153 % (129 %). The moisture-swing floor of $43 (8 %) leans on the site discount; the sibling note's checked floor is $61. Two lines stop 3 %: plant capital with its upkeep, then kiln gas plus transport and storage.

**Not checked:** Waha prices and Class VI facts remain search summaries; they move PH by at most $16.

**Kind of floor (1 January 2027, second AI session), for the summary:** the floors in the table are every line at its best price, equipment included, with no failure and a perfect build. The T3 rules' narrower floor, physics and bought-in commodity prices only, is the free-equipment case: $16.9 for PH (3.2 % of $528, 2.7 % of $617) and $24.8 for GH (4.7 %, 4.0 % of $623). Carry $108 and $116 beside other best-price floors, and $16.9 and $24.8 only beside other commodity-only floors.
