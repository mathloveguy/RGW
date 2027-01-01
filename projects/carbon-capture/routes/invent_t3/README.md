# Three inventions for air capture at 3 % of today's cost: what each must do, and whether they fit in one machine

AI desk work, 1 January 2027; nothing measured; nobody contacted; no expert review; [checked](#independent-check-1-january-2027-second-ai-session) by a second AI session. **None of the three inventions exists. Every design here is a paper case.**

**With all three inventions existing and working, the machine designed here would cost 39 % of today's cost when mature and 113 % as a first plant. It does not meet 3 %.** The 39 % rests on old mine tailings letting gas through, which nobody has measured: ten times tighter gives 141 %. The floor (2.3 %) needs seven unmade things at their best at once. Physics forbids none of the three functions; with today's energy and land prices it rules out many known ways to do them.

2025 US dollars per net tonne from ordinary air, stored 1,000 years or more (class A, solid carbonate), capital at 7.5 %, no credits. Tags: [S] read, [N] study note, [D] computed by [`invent_t3.py`](invent_t3.py), [A] judged, [U] search excerpt or recalled. Untagged figures are [D], mostly on judged inputs.

## 1. What each invention may cost

From 3 % of [today's cost](../baseline_t3/README.md) we take $4.5 for staff, water, overhead and monitoring [N, A]. The rest is split 35 / 45 / 20 % between the functions; the split is our judgment. Korea and Mount Keith are in [spec.csv](spec.csv).

| A laboratory would be held to | Iceland (27.6) | Texas (18.5) | Oman (17.2) |
|---|---:|---:|---:|
| **(a) Meeting the air**, $ per t captured | 7.7 | 4.7 | 4.2 |
| All structure and surface, $ per yearly t | 73 | 44 | 40 |
| Same per m2 erected, hydroxide-type film (45 m2) | 1.6 | 0.98 | 0.89 |
| Pressure drop, if fans, Pa | 19 | 12 | 8 |
| Life of a $1/m2 surface, years | 18 | 29 | 32 |
| **(b) Letting go and renewing**, $ per t | 9.9 | 6.0 | 5.4 |
| Bought power, kWh, *or* heat, GJ per t | 113 / 2.1 | 68 / 0.68 | 48 / 0.72 |
| Equipment, $ per yearly t | 42 | 25 | 23 |
| Sorbent lost per cycle, parts per million ($5/kg, 1 mol/kg) | 17 | 11 | 10 |
| **(c) Putting away**, $ per t | 4.4 | 2.7 | 2.4 |
| Wells, pipes, rock work, $ per yearly t | 31 | 19 | 17 |
| All rock work, $ per t of rock taking 250 kg | 1.1 | 0.67 | 0.60 |

The [roadmap's](../roadmap_t3/README.md) factors 49, 35 and 13 depend on a judged split and $12.9 power. Other splits give 32-97, 19-58 and 6-18; ours gives 25, 8.5 and 6 ([factors.csv](factors.csv)). Together the three must be 26-35 times cheaper, or 13 by our budget.

## 2. Which mechanisms could do it

"Short by" compares the best shown or computed with the need. All 22 entries, and what still fails if one function gets all the money: [mechanisms.csv](mechanisms.csv).

| Mechanism | Best shown or computed | Limit | Needed | Short by | What excludes or allows it |
|---|---|---|---|---:|---|
| (a) Open wind, 8 m/s | 38 Pa | 38 | 12 | none | allowed |
| (a) Chimney draught | 31 GJ/t | 31 | 0.68 | 45 | physics plus heat price, unless the heat is waste |
| (a) Resin sheets (resin only) | $128 per yearly t, **not demonstrated** | 6 | 40 | 3 | allowed by physics |
| (a) Biological film [U] | $531 per yearly t | 149 | 40 | 13 | light plus pond price over $1.5/m2; not class A |
| (b) Moisture swing, resin life | about 1,700 cycles | unknown | 105,000; 13,900 for the best, cheapest resin | 61; 8 | open |
| (b) Moisture swing, water | 100 t/t (5.7 hoped) | 1.6 | 2.7 | 37 | allowed |
| (b) Electrochemical pH swing | 656 kWh/t | 122 | 68 | 10 | price: our split, power above $20/MWh |
| (b) Light-driven release | no sunlight figure | 160 kg/m2 a year | collector under $3.7/m2 | ? | allowed on paper |
| (b) Lime kiln | 5.3 GJ/t | 4.0 | 0.68 | 8 | physics plus heat above $0.6/GJ |
| (c) Damp 1-5 % gas into brucite tailings | 1.4 kg/t, **other rock** | 15 | 8 | 6 | open |
| (c) Water holding 1.5 % CO2, new wells | none | 0.02 kg/m3 | 37 | 1,700 | physics plus well cost |
| (c) Pure CO2 in water at 25 bar | 40 kg/m3 | 40 | 21 | none | wells fit; compression (51 kWh [N], 41 allowed) does not |
| (c) Air-made water into rock | 0.6 g/m3 | 0.6 | - | 3,700 | physics (pumping) |

Read: resin beads kept [10 % of capacity after 302 outdoor days, 35 % washed](https://arxiv.org/pdf/2508.04547) [S], beside algae; cycle count ours [A]. A [pond study](https://arxiv.org/pdf/2508.02650) [S] measured about 100 t of water per t; its 1 mol/kg in an hour is another sorbent, and the commercial sheet holds about 0.6 at most, 3-4 times slower. The [1.4 kg](https://goldschmidtabstracts.info/2022/10411.pdf) [S] is diamond-mine rock fed flue gas; brucite-rich tailings took about 1-10 kg at centimetre scale [U]; [gas uptake into water limits brucite](https://www.imwa.info/docs/imwa_2013/IMWA2013_Harrison_464.pdf) even at 10 % CO2 [S]. Also [104 kJ/mol](https://ideas.repec.org/a/nat/natene/v10y2025i9d10.1038_s41560-025-01836-3.html) for the cell and [55-78 % carbon released under lamps](https://www.osti.gov/pages/biblio/1989557-photochemically-driven-co2-release-using-metastable-state-photoacid-energy-efficient-direct-air-capture) [S, abstracts].

## 3. Do the three fit in one machine?

"No kiln, no building, no compressor means rock in the open air" holds for sorbents used once, not in general. A re-used sorbent could let go of CO2 at 1-5 % beside rock that takes it. Letting go at 1.5 % needs 56 kWh per tonne of ideal work, against 122 for pure gas; of the mechanisms listed, only moisture swing gets that work free, from dry air. Gas, not water, must carry the CO2: water holds similar grams per m3 but takes about 70 times the energy to push through the same rock.

**But both paths pay for rock, and plain rock does it cheaper.** Floors are near each other: this machine $14 (2.3 %) at Mount Keith against $25 for [tilled tailings](../mineral_t3/README.md); $19 (3.3 %) in Oman against $23 (4.0 %) for ground rock in the open [N]. If things work, plain tilling at Mount Keith costs **$83** [N] and this machine **$234**. Tilling reaches only surface rock and small tonnage.

## 4. The design

Stated before computing ([design_first.txt](design_first.txt)). **Sheets over tailings** at Mount Keith, Western Australia, an idle nickel mine (today's cost $607, a machine's; 3 % is $18.2). Resin sheets hang on wires in the dry wind. Several times a day a film cover is drawn over them and they are sprayed. A small blower pushes the damp 1-3 % gas through pipes in the tailings and back. Oman, with rock broken and stacked, was named beforehand as the scale-up case.

| $ per net t (% of today's) | Mount Keith, 607 | Oman, 573 (weaker, see below) |
|---|---:|---:|
| Physics and bought goods only | 9.6 (1.6) | - |
| Floor, every line at its best price | 14 (2.3) | 19 (3.3) |
| All three work, mature | **234 (39)** | 164 (29) |
| All three work, first plant | 684 (113) | 585 (102) |
| Expected (i), inventions exist: mature / first | 304 (50) / 701 (115) | 203 (35) / 659 (115) |
| Expected (ii), chance of inventing counted: mature / first | 401 (66) / 1,140 (187) | 210 (37) / 1,100 (191) |

- **Oman is not a second design:** no pipes, cover or timing, and broken peridotite assumed to take 0.14 t per t, shown nowhere. At [mineral_t3](../mineral_t3/README.md)'s 0.08: $197 mature, $612 first. Its (ii) borrows the tailings chance.
- **Expected (ii):** chances judged at 25 % (sheet), 50 % (release), 35 % (store), **4.4 % together**, and a pilot working half the time [A]. It is expected spending over expected tonnes: $1.9 million of tests and pilot, over 2.2 % of the site's 0.9 Mt, adds $97 to $304 (Oman's 12.5 Mt: $7). Usually there is no machine; with today's machine instead, the place pays $594 on average (98 %).
- Mature expected counts no refused or dead plants, so it is favorable.
- **Seven unmade things:** a lasting sheet; a fast, full resin; release without vacuum; covering and spraying machinery; water kept in the loop; tailings taking gas at depth; no leaks.
- **What stops it** ([worth.csv](worth.csv), [tree.csv](tree.csv)): pipes ($118), then sheets. With a free store it still costs $118, with free sheets $169. Five of six groups of best-case inputs, applied in order, are needed to pass 3 %.
- **Supply:** about 0.9 Mt, once [A]. "Mature" needs ten doublings, some 23 Mt a year, mostly elsewhere. Iceland is too damp; Ector County has no such rock.

Judged inputs, one at a time, mature ([sensitivity.csv](sensitivity.csv)):

| If instead | $ (% of 607) |
|---|---:|
| tailings five / ten times tighter to gas | 539 (89) / 855 (141) |
| water at the measured 100 t per t | 487 (80) |
| sheet holds 0.6 mol/kg | 287 (47) |
| capital recovered over the site's 12 years | 256 (42) |

**First bench tests** ([tests.csv](tests.csv); costs judged):
1. *Store*, $0.4-1.0 million, 12-15 months: cores of old brucite tailings, then two pipes in the ground. Must take 5 kg/t of new CO2 within a year, flow staying above half.
2. *Release*, $0.3-0.8 million, 9-12 months: one covered, sprayed 10 m2 frame in desert air. Must hold 1.5 % CO2 without vacuum, lose under 6 t of water per tonne, four cycles a day.
3. *Sheet*, $1-2.5 million, 18-24 months: six resins, 5,000 wet-dry cycles with sun and dust. Must lose under 1 part in 10,000 per cycle; 3 % needs ten times better.

## Limits

Split, prices of sheets, covers and pipes, gas flow and chances are judged. No gas permeability for these tailings was found; nickel tailings are [mostly very fine](https://members.cgs.ca/documents/conference2010/GEO2010/pdfs/GEO2010_228.pdf) [S]. Brucite left at depth was not found. Resin price, wet-resin pressure and algae growth are [U]. Dust, asbestos, leaks, consent and closure are not priced ([sources.csv](sources.csv)).

**Changed after the first result:** the scale was halved to fit the tailings, with more staff; pipes were charged properly (mature $222 to $234); two mechanism entries were corrected; Oman's expected cost was added.

`python3 -B invent_t3.py` (seed 20261231) writes every CSV, including [results.csv](results.csv), [paths.csv](paths.csv), [expected.csv](expected.csv), [chances.csv](chances.csv), [ratios.csv](ratios.csv) and [ledger.csv](ledger.csv).

## Independent check (1 January 2027, second AI session)

**Confirmed.** Reruns byte-identical. The budgets add to 3 % with the $4.5; the split is judged, not derived from the checked trees. Opened: the resin trial, the pond preprint (passages), two new sources on brucite and nickel tailings. mineral_t3's $25, $83 and $132 match; its peridotite floor is $27. Before-and-after figures were not re-derived.

**Changed** (central figures unchanged). Headline "29-39 %, 100-113 %" -> 39 % and 113 %, Oman unsupported. Added [sensitivity.csv](sensitivity.csv). Resin-sheet figure marked not demonstrated; brucite "near the limit" -> open; exclusions split into physics and price. "Paths meet" -> floors close, plain tilling far cheaper; the 29 % against 28 % agreement dropped. (ii) explained.

**Weak.** Permeability decides the result and has no measurement; 5e-13 m2 is probably on the favorable side for fine tailings (recalled) [U]. The carbonate formed is likely hydrated, not magnesite. Water loss and sheet capacity assume large advances beyond what the three stated inventions name.
