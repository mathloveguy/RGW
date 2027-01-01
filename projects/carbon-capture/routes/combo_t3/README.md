# The best machine made from every checked idea: does combining get closer to 3 %?

> **Later findings (2 January 2027):** the Kenyan composite inherits geo_basalt_t3's power input, which the source gives as a policy ceiling, not a price paid; the audit computed no new composite figure ([source audit](../evidence/verification_t3/README.md)).
>
> **2 January 2027:** same basis; with that allowance, Texas is $161 / $225 (26 / 36 %) ([Texas 20 % note](../texas_s20/README.md)).

AI model results from desk work, 1 January 2027. **Nothing was measured, nobody was contacted, no expert has reviewed this.** These are paper designs made from paper designs, each stacking five or six untested things.

**No composite comes near 3 %. Mature and working, the best cost 23-24 % of today's: wet nets in Iceland ($215, no gain on the single note) and a wind-fed hydroxide hub in Texas ($146 against $199). The Texas gain is conditional, and with failures counted it is $203 (33 %); a first plant is expected at $1,070 (174 %).**

2025 US dollars per net tonne from ordinary air; class A (1,000 years or more); capital at 7.5 % a year; no credits. Tags: [S] source read, [N] sibling note, [D] computed by [`combo_t3.py`](combo_t3.py), [A] judged, [U] search summary. Untagged figures are [D] on [N].

## Designs and what can share one machine

Stated before computing ([design_first.txt](design_first.txt)); all in [elements.csv](elements.csv) and [compatibility.csv](compatibility.csv). Each element enters at its note's central value.

- **C1, wet nets on brine** (0.1 Mt a year): amino-acid nets in the wind ([spec_t3](../spec_t3/README.md)), brine heat and existing reinjection wells ([geo_basalt_t3](../geo_basalt_t3/README.md)), release plant from Chinese factories ([china_t3](../china_t3/README.md)).
- **C2, factory amine boxes on waste heat,** Ordos: china_t3's modules, heat from a coal-chemical works instead of a heat pump ([korea_t3](../korea_t3/README.md), [gulf_t3](../gulf_t3/README.md)).
- **C3, wind-fed hydroxide hub:** gulf_t3's 5 Mt gas-kiln complex, a contactor without fans ([cold_wind_t3](../cold_wind_t3/README.md)), Chinese factory plant.
- **C4, factory-made dry sheets at a 5 Mt hub,** Oman ([desert_t3](../desert_t3/README.md)).

What decides: brine and waste heat (100-150 C) cannot fire a 900 C kiln; moisture-swing sheets need no heat and want dry air; geothermal fields cannot supply a 5 Mt site (about 1.6 GW of heat and 4 t of water a second). Left out everywhere: curtailed power (idle equipment), a host's airstream (-4 to +9 %, small only), offshore storage (alone exceeds 3 %).

Factory goods abroad: half of installed cost at half the US price plus freight and duty, a factor of 0.78 (0.83 in Texas) [A].

## Results

Dollars (percent of current cost C0, from [common_c0.csv](../baseline_t3/common_c0.csv); Ordos uses china_t3's harder $661, the table's $788 being a sorbent plant). "All work" is how single notes count a mature plant; "chances counted" replaces a failed element with the best design not needing it.

| Composite, place, C0 | Floor | Works, mature | Expected, mature: all work / chances counted | Works, first | Expected, first |
|---|---:|---:|---:|---:|---:|
| C1 Iceland, 919 | 24 (2.6) | **215 (23)** | 342 (37) / 354 (39) | 374 (41) | 1,370 (149) |
| *single: nets, spec_t3* | 34 (3.7) | 212 (23) | 351 (38) | 288 (31) | 729 (79) |
| C1 Kenya, 898 | 30 (3.3) | 245 (27) | 394 (44) / 431 (48) | 419 (47) | 1,580 (176) |
| *single: tower, geo_basalt_t3* | 30 (3.3) | 283 (32) | 401 (45) | 473 (53) | 1,260 (140) |
| C2 Ordos, 661 | 31 (4.7) | 200 (30) | 289 (44) / 296 (45) | 471 (71) | 1,340 (203) |
| *single: modules, china_t3* | 31 (4.7) | 231 (35) | 287 (43) | 541 (82) | 1,390 (210) |
| C3 Texas, 617 | 27 (4.3) | **146 (24)** | 193 (31) / **203 (33)** | 438 (71) | 1,070 (174) |
| *single: hub, gulf_t3* | 17 (2.7) | 199 (32) | 236 (38) | 507 (82) | 809 (131) |
| C3 Oman, 573 | 32 (5.6) | 190 (33) | 259 (45) / 280 (49) | 492 (86) | 1,230 (215) |
| C4 Oman, 573 | 33 (5.7) | 261 (46) | 449 (78) / 349 (61) | 422 (74) | 1,350 (236) |
| *single: sheets, desert_t3* | 53 (9.3) | 337 (59) | 535 (93) | - | 1,300 (226) |

Only Iceland's floor is under 3 %, and a floor is not a design. Floors are physics and commodity prices, except spec_t3's and desert_t3's (best prices).

## What the Texas gain is made of

| Texas, mature, if it works ([texas_gain.csv](texas_gain.csv)) | $ | % of C0 used |
|---|---:|---:|
| Single hub | 199 | 32 |
| Wind contactor only; at 0.78 output for calm hours | 169; 189 | 27; 31 |
| Factory plant only | 171 | 28 |
| Both | 146 | 24 |
| Both, and today's plant buys at the same factory price (C0 $530) | 146 | 28 |

So $199 to $146 is a real paper gain only if (a) natural wind gives fan-plant output, with contactor liquor piped to one kiln at no extra cost, and (b) cheap factory goods reach Texas while the comparison plant keeps paying US prices. Factory price is a way of buying, not a design: applied to both, factory goods alone change nothing in percent.

Elsewhere: Ordos $231 to 200 (waste heat, unconfirmed); Kenya $283 to 259 (nets) to 245 (factory). In Oman C3 gains $147 on the sheets, but $84 of that is only gulf_t3's hub moved there. **Iceland gains nothing:** spec_t3 used 1.5 MWh of heat, potassium sarcosinate needs 1.44 before any water boils [D on U], so geo_basalt_t3's 2.8 was taken; that and staff cancel the factory price. C4 should not be built: its fallback, a hydroxide hub, is cheaper.

## Failing together, and reaching "mature"

Wear outdoors, sorbent loss and low uptake share causes; failures are tied with a correlation of 0.5 [A], and a first plant then fails in 53-67 % of cases. Fully tied to independent, its expected cost is $1,030-1,160 in Texas and $1,120-1,570 in Iceland ([failure.csv](failure.csv)). The chances are the notes' whole-machine ones, so stacking still partly counts the same risk twice (C1, C3); the fully tied figure removes that.

On the [buydown_e20](../buydown_e20/README.md) path every composite but C4 lies beyond 14 doublings (over 16,000-18,000 plants); by capital alone at 8 % a doubling, 11-17 ([maturity.csv](maturity.csv)). Without learning Texas costs $418 (68 %). Its plant takes three discounts on the same dollar: learning, site sharing, factory price.

## What remains

| $ per net tonne (3 % allows) | C1 Iceland (27.6) | C2 Ordos (19.8) | C3 Texas (18.5) | Kind |
|---|---:|---:|---:|---|
| Equipment capital | 73 | 51 | 77 | engineering |
| Upkeep, staff | 50 | 22 | 33 | follows capital |
| Sorbent, nets | 43 | 44 | 0 | life, then price |
| Heat or gas | 18 | 49 | 15 | 4-5 GJ at least, times a price |
| Electricity, water | 12 | 21 | 4 | physics times a price |
| Storage, monitoring | 19 | 13 | 16 | service price |
| **Plant, $ per yearly net tonne; allowed** | **874; 126** | **613; 55** | **919; 43** | **7, 11 and 22 times too dear** |

Allowed plant assumes $12.9/MWh power all year, which none of these places offers. Kenya is 976 against 120; Oman 881 (C3) and 1,230 (C4) against 31. With equipment and its upkeep free, Texas still costs $35 (5.7 %), Iceland $116, Ordos $127. Only Texas with free equipment **and** every other line halved reaches 3 % ($17.7) ([sensitivity.csv](sensitivity.csv)).

## What could be wrong

- **Plant price** carries everything: at twice the price Texas is $256, Iceland $314.
- **The wind contactor for 5 Mt** would be a wall 20 m high and 25-53 km long [D on N]. Piping its liquor is priced in no note. At 0.78 output the composite is $163. Wind was not checked in Texas; search summaries for Duqm, Oman, disagree (3-7 m/s).
- **Waste heat in Ordos:** no source shows 364 MW per Mt. At the one documented steam price ($9.2 per GJ) C2 costs $264, worse than the heat pump.
- **Factory goods abroad:** share, freight and US duty are judged; no quotation found.
- Judged here: 0.30 that the heat host fails, 0.30 that the factory price does not appear.
- Rain on nets, land and permits are not priced. Rock and tailings routes are not machines and were left out.

**Untested things stacked:** five each in Texas, Iceland and Ordos; six in Kenya and Oman (a new store).

## Changed after the first result

Author: only the allowed plant cost, which lacked the 0.967 net factor (Texas 48 to 43); tests and capital doublings added.

Run `python3 -B combo_t3.py` (about two minutes, seed 20261231). It uses the sibling scripts' own functions and reproduces seven of their figures ([import_check.csv](import_check.csv)). Sources: [sources.csv](sources.csv), mostly search summaries.

## Independent check (1 January 2027, second AI session)

**Confirmed.** The author's CSVs reproduced byte for byte. C0 values match the common table (Ordos harder). Texas allowed plant agrees with [limits_t3](../limits_t3/README.md) ($43).

**Changed through the script** (before -> after).
- Kenya: geo_basalt_t3's 1.3 factor on imported contactor capital had been set to 1. Mature 231 -> 245 (26 -> 27 %), first 388 -> 419, allowed-plant ratio 7.2 -> 8.1.
- Ordos: module and waste-heat machine are one solid-amine machine, but its failure was counted twice. First expected 1,690 -> 1,340 (256 -> 203 %).
- Added texas_gain.csv and stated the conditions of the Texas gain; "not materially closer" alone understated it there.

**Left as is.** Wind output equal to fans follows cold_wind_t3's liquid designs outside cold places; calm hours are tested, not adopted.
