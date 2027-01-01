# Air capture in cold, windy places: how far below today's cost?

> **Later findings (2 January 2027):** the EUR 22-27 per tonne for Northern Lights storage is a price after the state pays 80 % of capital, about double without; unsubsidised, Norway's mature figures go from $385 / $527 to $398 / $532 and from 48 / 66 % to 49 / 65 % of a current cost of $816, not $799 ([source audit](../evidence/verification_t3/README.md)).

AI model results from desk work, 1 January 2027. Nothing was measured, nobody was contacted, no expert has reviewed this. A second AI session checked and corrected it ([below](#independent-check-1-january-2027-second-ai-session)). Every design is a **paper case**.

**No examined design reaches 3 % of current cost in Norway, Quebec, Alberta, Patagonia or Wyoming: not expected, not if it works, not even at a floor of physics and materials (4-8 %).** The best mature design is 36-50 % of current cost if it works and 50-63 % expected. A first plant is 65-87 % if it works and 170-190 % expected.

2025 US dollars per net tonne, storage class A (1,000 years or more), capital at 7.5 % a year, no credits. Tags: [S] read, [D] computed by `cold_wind_t3.py`, [A] assumed, [N] sibling note, [U] search excerpt.

## Current cost and target

No plant with a documented cost that can serve as a like-for-like baseline was found. C0 is the study's [first hydroxide plant](../machines_e20/README.md) **as designed** (no failures or overruns), at local prices, with the output this climate allows.

| Situation | C0 | Target, 3 % | Strict C0: no output lost to cold (target) |
|---|---:|---:|---:|
| Norway west coast | 799 | 24 | 679 (20) |
| Quebec | 1,010 | 30 | 616 (18.5) |
| Alberta, Innisfail | 873 | 26 | 552 (17) |
| Patagonia | 689 | 21 | 568 (17) |
| Wyoming | 872 | 26 | 550 (16.5) |

- **Cold cuts a hydroxide plant's output.** One modeled 1 Mt plant gave 0.76 Mt a year at the average US site and 0.28 at the coldest, in Wyoming; its liquor freezes near -2 C and the contactors stop ([Brooks 2024](https://www.frontiersin.org/articles/10.3389/fclim.2024.1394728/full)) [S]. We take 0.8 of design on the two coasts, 0.55-0.6 inland [A].
- **Deep Sky Alpha (Alberta) is context, not the baseline.** It is a test site for several makers. Its [project value of CAD 34.4 million for about 1,500 t a year](https://www.eralberta.ca/?p=28413) [S] gives about $2,490; excerpts of CAD 39-50 million over 3,000 t give $1,480-1,850 [U]. Three percent of that ($44-75) would reward size, not design.
- Counting failures, the same first plant is expected at $1,040-1,450 ([c0.csv](c0.csv)).

## Design, as stated before computing

- **Air:** fixed contactors standing in steady wind, no fans.
- **WF:** amine fibres, electric heat and vacuum on hydro or wind power.
- **WH:** the same on free or cheap waste heat (smelter, refinery, oil sands).
- **WK:** hydroxide on the wind, oxygen-fired gas kiln.
- **EC:** wind contactor with membrane cells (electrochemical regeneration).
- **Storage:** Norway ship or short pipe to Northern Lights [S]; Alberta and Wyoming saline formations; Patagonia an assumed depleted gas field; Quebec no permitted store found, assumed $60.

**Is wind enough?** Yes, with more frontage than first stated. Air passes a packing at 0.8-1.6 m/s in a 7 m/s wind, not at wind speed, so a yearly tonne needs 0.10-0.21 m2 of frontage (factor of two for spacing), not 0.03-0.05, and 33-77 m2 of wetted surface ([wind_through.csv](wind_through.csv)) [D on U]. Frontage is modest; the surface is what costs.

## Results

$ per net tonne (percent of C0). "Mature" and "first" are defined below.

| Best design | Floor: physics, materials | Every input at its best end | Mature, if it works | Mature, expected | First, if it works | First, expected |
|---|---:|---:|---:|---:|---:|---:|
| Norway, WK | 61 (7.6) | 213 | 403 (50) | 502 (63) | 694 (87) | 1,450 (181) |
| Quebec, WH | 53 (5.2) | 118 | 362 (36) | 515 (51) | 656 (65) | 1,710 (170) |
| Alberta, WK | 37 (4.2) | 169 | 353 (40) | 441 (51) | 741 (85) | 1,600 (184) |
| Patagonia, WK | 40 (5.8) | 153 | 297 (43) | 384 (56) | 588 (85) | 1,310 (191) |
| Wyoming, WK | 36 (4.1) | 171 | 352 (40) | 438 (50) | 740 (85) | 1,600 (184) |

- **Floor:** reversible work (205 kWh with compression [N]) at the lowest assumed power price, the lowest assumed storage price, 1 kg of sorbent, and equipment at $100 per yearly tonne, about its material cost [A]. Against the strict C0 it is 6.5-9 %.
- WH and WK are within about 20 % of each other in Norway, Quebec and Alberta; the choice is not settled. All designs: [results.csv](results.csv), [ratios.csv](ratios.csv).
- **Shipping is ruinous:** at $150 per tonne stored WK is $458-562 if it works ([season_and_ship.csv](season_and_ship.csv)).

## What "mature" would take

On the learning path of [buydown_e20](../buydown_e20/README.md), the fall from first to mature cost takes 10-13.6 doublings of capacity: **about 1,100 to 13,800 plants of 0.5 Mt a year, $5-61 trillion spent in all, $0.6-5.6 trillion of it above the mature cost** ([maturity.csv](maturity.csv)) [D on N]. No learning rate has been observed for air capture. The plants to build now are the "first" columns.

## Cost tree

| $ per net tonne | C0 Norway / Alberta | At 3 % | WK mature, if it works, Norway / Alberta |
|---|---:|---:|---:|
| Capital and upkeep | 602 / 803 | 18 / 24 | 217 / 289 |
| Gas and electricity | 74 / 25 | 2.2 / 0.7 | 68 / 20 |
| Transport and storage | 111 / 33 | 3.3 / 1.0 | 107 / 32 |
| Sorbent, chemicals, monitoring | 12 / 12 | 0.4 / 0.4 | 11 / 11 |

"At 3 %" cuts every line alike ([c0_tree_by_place.csv](c0_tree_by_place.csv)).

## What stops it

1. **Capital of contactor and regeneration, with the upkeep tied to it: $217-289.** Today's engineering, not physics. With contactor, regenerator, energy and storage all free, $46-69 remains ([free_parts.csv](free_parts.csv)).
2. **Transport and storage: $27-107**, a price. In Norway it is over four times the whole target.

## Shortest list that would reach 3 %

- **List 1:** all capital at $40 per yearly tonne, 250 kWh, $8 storage, $2 sorbent gives $24-28. This meets the target in Quebec, Alberta and Wyoming, not in Norway or Patagonia, and nowhere against the strict C0.
- **List 2:** $20 of capital, 220 kWh (reversible minimum about 205), $4 storage, $1 sorbent gives $15-19 and meets every target except Quebec's strict one.

Both assume 92 % of nameplate through winter. Physics allows either, just; no source shows equipment near either capital figure. The study's first plant uses about $3,200 ([required.csv](required.csv)).

## What would settle it

- A built wind contactor with a known price (WK assumes $120-500 for it, $838 for the kiln [N]).
- One winter of measured output, icing and downtime. Liquor that does not freeze would bring WK to $236-360 if it works.
- A quoted storage tariff; none was found for Northern Lights.

## Limits

No site, permit or weather data; wind speed was not read for any site. Output loss in the cold is judged from one study. Gas and power prices other than Norway's [S] are assumed or from excerpts. Patagonian storage is a guess. Permit refusal is not priced. Sources: [sources.csv](sources.csv). Run: `python3 -B cold_wind_t3.py` (seed 20261231, 200,000 draws).

## Independent check (1 January 2027, second AI session)

**Confirmed.** Two identical runs before and after the changes; the rebuilt generic first plant gives $879 against $916 in its own note; the Alpha page and the cold-output study were opened. No design meets 3 %.

**Changed** ([changes.csv](changes.csv)).

| | Before | After |
|---|---|---|
| C0 (Norway, Quebec, Alberta, Patagonia, Wyoming) | 1,010; 943; 1,480; 889; 861, failures counted | 799; 1,010; 873; 689; 872, as designed |
| Alberta's baseline | test site, capital from excerpts | model; test site as context |
| Floor | best ends of today's input ranges, 100-125 | physics and materials, 36-61; best ends shown apart |
| Cold on liquid designs | contactor capital x 1.0-2.2 | yearly output x 0.55-0.8, baseline included |
| Kiln's own CO2 | compressed but not charged for storage | 1.26 t stored per tonne from air |
| Mature, if it works | 267-369 | 297-403 |
| Mature, expected | 350-467 (41-46 %; Alberta 24 %) | 384-515 (50-63 %) |
| Plants before "mature"; first plant if it works | not given | given |

**Which baseline is right.** The conventions ask for the plant as designed. The desert note's $549-648 follows that rule; this note's first version did not. With full output the same model gives $550-679 here, in line with the desert. The common [baseline note](../baseline_t3/README.md), read after these changes, uses $1,050 for Alberta and $1,010 for Wyoming (dearer plant, staff counted apart). On those, WK is 34-35 % if it works and 42-43 % expected, and the floor 3.5-3.6 %: still no pass.

**Weak points.** The 0.55-0.8 output factors, the $100 materials figure, the contactor price and the learning path are judgments.
