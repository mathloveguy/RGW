# Keeping residue dry where it is already piled up

**AI model results from desk work. Nothing was measured, nobody was contacted, no expert reviewed it.** 1 January 2027. `python3 -B vault_e20.py` (seed 20261231, 200,000 draws) rebuilds the CSVs. Tags: [S] read in an opened source, [N] sibling note, [D] derived, [A] assumed or judged, [U] search summary only. Costs are 2025 US dollars per net tonne of CO2.

**Result (corrected by the check below).** The two cheapest designs come out level: sawdust in a landfill cell at Kumasi, Ghana, is expected at **$120 a net tonne** for about 5,500 t a year, and rice husk kept dry in Lambayeque, Peru, at **$128 (P10 $74) for about 13,000 t a year** ($59 if it works and is allowed; floor $9). Neither meets $20, $50 or in most draws $100, and neither is cheaper than [buried forest slash](../expected/README.md) ($85 expected). All three are paper cases.

## Design, stated before computing

- **Residue:** already gathered at a mill or wood yard: rice husk, sawdust. No collection from fields or forests.
- **Store:** keep it dry, so that it neither rots nor makes methane. Husk needs no drying machine: it leaves the mill at about 9-10% water [U], and Isometric's burial module asks for about 10% [S]. It asks for a synthetic liner, so the husk cells have a base sheet and a sealed cover. Sawdust is green and wet; drying it was left out, so it goes moist into a covered landfill cell and loses some carbon as gas.
- **Site:** desert ground or an old dry quarry above flood level (Peru); a lined cell on high ground (Nigeria); an own cell at a city landfill (Ghana). None of these has been identified.
- **Least monitoring:** weighed husk in buried, retrievable sample bags; humidity, temperature, methane and CO2 probes under the cover; a yearly settlement survey; 50 years of post-closure money and a registry fee.

## The three pairs

| | Husk, Lambayeque | Husk, Abakaliki | Sawdust, Kumasi |
|---|---:|---:|---:|
| Residue | 78,000 t a year, much of it burned, some sold [U] | a long-accumulated heap beside the mills [S] | 100-150 t a day in 2010, burned [U] |
| Tonnes a year taken | 30,000 | 20,000 | 30,000 |
| Floor | 9.3 | 13 | 9.5 |
| If allowed and dry, likelier baseline | 59 (burned) | 89 (would stay in the heap) | 46 (burned) |
| **Expected** | **128** | **203** | **120** |
| Median; P10 | 158; 74 | none; 93 | 324; 57 |
| Draws with no removal | 36% | 63% | 45% |
| Draws at or below $50; $100 | 0.9%; 26% | 0.1%; 12% | 6%; 33% |
| Expected net tonnes a year | 13,000 | 3,000 | 5,500 |

No draw is at or below $20. Refusal (30%, 50%, 30%, all [A]) loses part of the set-up money and stores nothing.

- **Abakaliki** is dearest because the heap may itself be a store. Residue that would have stayed there for a century is already out of the air [A].
- **Kumasi** needs almost no liner, but wet sawdust can make more methane-equivalent than it stores. Laboratory landfill wood turned 0-29% of its carbon to gas ([rebuild](../replication/biomass/README.md)) [N].

## Where Lambayeque's $59 goes, if it works

| Line | $ per net t |
|---|---:|
| Husk (a lost sale, $21 a tonne assumed) | 22.1 |
| Loading, haul, placing | 8.4 |
| Cover and base sheet | 12.2 |
| Overhead | 6.4 |
| Site monitoring and set-up | 4.7 |
| Registry fee and closure fund | 5.7 |

Husk is light. At 220 kg/m3 placed [A] and 8 m depth, liner area is a large line. Dropping the base sheet gives $118 expected, not $128, but the registry module would not accept it.

## Why slash is $11 at best and $85 expected

Shares of the step from the best case to the central case are averaged over all orders ([gap.csv](gap.csv)) [D on the slash model].

| Part | $ | In the husk design |
|---|---:|---|
| Best case | 11.4 | |
| Handling, $15 to $38 a dry tonne | +26.6 | **Largely removed:** already gathered, $8 a net tonne. Replaced by liner ($12) and husk price ($22) |
| Carbon kept, 95% to 50% | +22.6 | **Removed only by assumption:** 2% loss in a dry cell [A]. Not measured |
| Methane, 0.1% to 1% | +6.4 | Removed while dry; returns if water gets in ($180 in that case) |
| Fuel | +1.2 | Stays, small |
| Registry fee, monitoring, engineering | +8.6 | **Stays** (about $10 here) |
| Spread of the inputs | -4.5 | Works the other way here: price and failures have long bad tails |
| Pile might not have burned (15%) | +12.7 | **Stays and is larger:** husk may be sold, heaped or used |
| Expected slash | 85.0 | |

The design removes most of the handling cost. It does not remove the two doubts: what would have happened to the residue, and whether the store keeps it.

## What decides the result

| Lambayeque variant | Expected |
|---|---:|
| Headline | 128 |
| Husk free / at the quoted S/0.16 a kg (about $43 a tonne) | 60 / 141 |
| All husk truly burned otherwise / all only heaped | 114 / 181 |
| Husk free **and** all truly burned / also permit certain | 54 / 53 |
| Cell never gets wet | 117 |
| 10,000 / 78,000 t a year | 148 / 122 |
| No methane oxidised in the cover / 8.8% carbon loss (Puro's default) | 154 / 190 |

1. **Price of husk and who else wants it.** A mill-by-mill record of what is sold, burned or dumped, with prices, would settle it. At the quoted figure the design costs $141.
2. **Fate without the project.** The same record, plus carbon measured in old heaps.
3. **Decay in a dry cell.** No rate for husk was found. In wet, aerated soil it rots within months to years [U]. Reeds about 4,600 years old survive at dry Caral [U], which shows survivors, not a rate. Sample bags would take years.

Flood is a real risk: a Lambayeque station recorded near 700 mm in early 2017 [U]. The model gives a 10% chance that a cell gets wet in a century [A].

## Storage class

**Unproven.** Class B (100-1,000 years) is plausible for husk that stays dry; nothing here shows it. This is plant carbon, not direct air capture. Not class A.

## Changed after a first result

The author's first run labelled the heaped baseline as "central" for two sites: Lambayeque $58 (then $44), Kumasi $71 (then $44). Expected figures did not change. The "husk free", "market price" and "truly burned" variants were added after seeing the headline; they do not replace it.

## Limits

Most inputs are assumed. The husk and sawdust facts are search summaries; three thesis pages returned errors. Legal permission in Peru, Nigeria or Ghana was not researched. Liner prices are vendor claims or a US estimate. Land, fire protection and dust control are only in overhead. [sources.csv](sources.csv) records what was and was not opened.

## Independent check (1 January 2027, second AI session)

**Confirmed.** Two runs of the original script gave identical CSVs, matching the README. The slash step from $11 to $85 is right: I recomputed both ends ($11.4, $76.9). The split between causes depends on the order taken, for example handling adds $15 if changed first and $41 if changed last, so the shares are a fair average, not a measurement. The methane arithmetic is right. Half the lost carbon is counted as methane, which is cautious for a dry cell. The 36% oxidation in the cover is not: with none, Lambayeque is $154 and Kumasi $1440: wet sawdust stands or falls with its gas. At Puro's fixed 8.8% loss Kumasi would be $70.7 and Lambayeque $190. So Kumasi's $120 is the less reliable of the two.

**What is documented for Lambayeque.**

- *Tonnage: not measured.* 78,391 t is exactly 20% of the 2022 rice harvest, a ratio applied in a student thesis. The thesis pages refused again (HTTP 503), so it stays [U].
- *Present fate: [U], no shares.* Search extracts say husk is sold, some pressed for farms, and that much is burned. No source gives the split.
- *Price: [U], and higher than the note allowed.* Besides S/0.16 a kg, a second thesis extract quotes a mill at S/150-500 a tonne by season, about $40-135.
- *Store: none.* No quarry, owner or plot is named. The [Isometric module](https://registry.isometric.com/module/subsurface-biomass-storage) lists only a dedicated burial site, so a wrapped mound above ground appears not to qualify; burial or a quarry would be needed. Its cap also needs 24 inches of compacted low-permeability earth, which the $6-20 cover may not buy [S].
- *Climate: now [S].* Chiclayo gets about 25 mm of rain a year, but [455 mm fell in 1997-98](https://climatestotravel.com/climate/peru/chiclayo).
- *Abakaliki heap: [S]* as a large old pile; no tonnage given. Its burning is not mentioned.
- *Decay in a dry cell:* still no source. There is also a tension in the design: if dryness alone preserves husk, an open heap in the same desert keeps more carbon too, which shrinks the gain.

**Changed.**

| Lambayeque | Before | After |
|---|---:|---:|
| Husk price, $/t (low, mode, high) [A on U] | 0, 10, 43 | 0, 21, 88 |
| Closure fund, $/net t [D on A] | 0.5, 1, 3 | 1, 2.7, 5 |
| If it works | 44 | **59** |
| **Expected** (P10) | 92 (57) | **128** (74) |
| Draws at or below $100 | 47% | 26% |

The price mode is half the quoted sale price, because much husk is reportedly burned; the top is the middle of the mill's range. With the first price and the new fund the figure is $93. The fund now pays $30,000 a year for 50 years at 3% real. Kumasi moves from $119 to $120 and Abakaliki from $201 to $203.

**Carry:** floor $9, $59 if it works, $128 expected; storage class unproven; paper case. Not direct air capture. Permission, fire and wet-cell chances remain judgment.
