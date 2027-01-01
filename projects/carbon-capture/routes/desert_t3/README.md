# Air capture in a hot dry desert: can a design cost 3 % of today's?

AI model results from desk work, 1 January 2027; nothing measured; nobody contacted; no expert review. Every design here is a paper case.

**Result: no examined design reaches 3 % of today's cost, expected or even if it works, at any of the four places.** The best design if it works costs $330-365 a net tonne (56-60 %); expected costs of every design are above today's design cost; the floors of the capture machines are $42-63 (7-10 %); only spreading ground rock once has a floor near the line ($23, 4.0 %), and it rests on an uptake nobody has shown. Checked and corrected by a second AI session ([below](#independent-check-1-january-2027-second-ai-session)).

2025 US dollars per net tonne, storage of 1,000 years or more (class A), capital at 7.5 % a year, no credits or revenue. Tags: [S] opened source, [N] study note, [D] computed by [`desert_t3.py`](desert_t3.py), [A] judged, [U] search summary only.

## Today's cost (C0)

No documented built cost was found at any of the four places (Aramco's 12 t/y unit and the Hajar pilot publish none; the Australian solar project announced a price, not a cost) [U]. So C0 is the study's [first hydroxide plant](../machines_e20/README.md) **at its design performance**, with local gas, power, water and storage [D on A].

| Place | C0 | C0, all inputs low | Target (3 %) |
|---|---:|---:|---:|
| Oman, Hajar | 573 | 304 | 17 (9) |
| Gulf coast | 549 | 291 | 16.5 (9) |
| Atacama | 648 | 350 | 19.5 (10.5) |
| Inland Australia | 607 | 329 | 18 (10) |

With failures and shortfalls, as first plants deliver, the study's figure is $916 [N]; the design baseline is lower and makes the target harder.

**Cost tree, Oman (C0 / 3 % line):** capital 326 / 9.8; upkeep, labour, tax, chemicals 156 / 4.7; storage chain 35 / 1.1; gas 20 / 0.6; water 20 / 0.6; power 13 / 0.4; monitoring 3.5 / 0.1. Capital and what is tied to it are 84 % ([c0_tree.csv](c0_tree.csv)).

## Designs, stated before computing

- **D1, sun-fired stone loop.** Magnesia in thin stirred beds on free ground takes CO2 from the wind, wetted when needed; a solar calciner working only by day releases it; day-only compressor; saline rock, Moomba reservoir or peridotite. No fans, solvent or firm power. The idea follows [McQueen 2020](https://doi.org/10.1038/s41467-020-16510-3) ($46-159 for capture alone with a gas kiln) [S].
- **D2, wet-release sheets.** Moisture-swing resin in very dry wind, CO2 released by wetting in a closed trough, suction and compression into recirculated water or saline rock. No heat.
- **D3, one-way rock.** Ground peridotite spread and left (Oman), or existing nickel tailings tilled or laid thinner (Mount Keith, Western Australia). No kiln, no well.

| Design, place | Floor | If it works | Expected (first plant) | % of C0: floor / works / expected |
|---|---:|---:|---:|---|
| D1 Oman | 42 | 430 | 1,120 | 7 / 75 / 196 |
| D1 Gulf | 42 | 330 | 1,010 | 8 / 60 / 185 |
| D1 Atacama | 49 | 438 | 1,110 | 8 / 68 / 171 |
| D1 Australia | 49 | 426 | 1,100 | 8 / 70 / 182 |
| D2 Oman | 53 | 337 | 1,300 | 9 / 59 / 226 |
| D2 Gulf | 55 | 444 | 1,780 | 10 / 81 / 325 |
| D2 Atacama | 63 | 365 | 1,340 | 10 / 56 / 207 |
| D2 Australia | 62 | 343 | 1,310 | 10 / 56 / 215 |
| D3 Oman, ground peridotite | 23 | 433 | 839 | 4 / 75 / 146 |
| D3 Mount Keith tailings [N] | 33 | 420 | 706 | 5 / 69 / 116 |

"Floor": every input at its best end. "If it works": middle inputs, no failure or overrun (a later, n-th plant; n was not estimated). "Expected" is a first plant: core step fails 50 % (D1), 65 % (D2), 60 % (D3 Oman), with capital overrun on D1 and D2 [A]. No working draw of any design was at target ([results.csv](results.csv)).

## What stops it

**D1 (Oman, if it works, $430): the magnesia lying in the beds and the beds themselves.**

| Line | Floor | If it works | What kind of limit |
|---|---:|---:|---|
| First charge of magnesia | 4.5 | 136 | **slow uptake: 7.6 t of magnesia lies out per yearly tonne** |
| Carbonation beds | 1.3 | 101 | **today's engineering / kinetics** |
| Labour, upkeep | 4.9 | 71 | engineering; follows bed area |
| Storage chain | 12.5 | 33 | price and permit |
| Calciner | 6.2 | 25 | not built as a solar unit |
| Mirror field | 4.2 | 24 | equipment price; heat itself is physics |
| Stone, handling, water, power, monitoring | 8.1 | 41 | commodity prices and practice |

- **Beds are the obstacle.** Laboratory magnesia beds, 10 cm and tilled daily, took up [2.2 dry, 3.9 wet and 12.5 at best moisture kg CO2/m2/y](../serpentine_e20/README.md) [N, abstract]; the middle case uses 10 (Gulf 15, for its humidity). The floor uses McQueen's assumed 160 [S]. Dry desert air is a handicap: magnesia must be wetted before it reacts.
- **D2:** sheets ($103) and the labour and upkeep on them ($79) of $337, then resin ($44) and release equipment ($39). Resin life outdoors is the untested core step.
- **D3 Oman:** reaching 3 % at best costs needs 0.48-0.59 t of CO2 taken up per tonne of rock, which is essentially full carbonation (capacity about 0.5-0.6 [U]). The floor assumes 0.40 within 15 years; the middle case 0.08. No field rate for either was read. 
- **D3 Australia:** Mount Keith's best case is $33 against a target of $18; the gain from tilling or thinner lifts is unmeasured and the mine is idle [N].

## How far a list of changes gets

D1 with changes added one after another ([steps.csv](steps.csv)), Oman: central $430 → beds at 160 kg/m2/y on $2 ground $172 → cheap calciner and mirrors $120 → little stone loss and water $89 → lean handling and crew $73 → $10 power, 10 % owner's costs $63 → **storage $7 and monitoring $1: $36 (6.3 %)**. Gulf, Atacama and Australia end at $35-36 (5.4-6.5 %). **This list does not reach 3 %.** No item breaks a physical law, but none that carries weight has been shown: the 160 is an assumption 13 times the best laboratory rate, no solar calciner of this kind is sold, 70 % of yearly sunlight into the stone is above mirror-field practice [A], and 2.8 GJ/t needs magnesite, while the laboratory product was a hydrated carbonate (about 4.1 GJ/t [D]).

Worth testing first:

1. **Measure bed uptake in desert air** with wetting, by layer depth and cycle (magnesia, and lime). It decides whether D1 is a $430 or a $170 design.
2. **A day-only solar calciner** near $60-200 per yearly tonne.
3. **Uptake of ground Hajar peridotite** in a field plot (the floor needs 0.4 t/t).

## Limits

- All design inputs are judged ([inputs.csv](inputs.csv)); the calciner, the failure chances and bed uptake carry D1. Evidence that would settle them is listed above.
- D1's floor is far below the study's [lime-looping design](../passive_e20/README.md) ($42 against $150); its central is now near that design's $395. Lime was not modeled here; it needs 4.0 GJ/t of heat against 2.7 but may carbonate faster.
- Atacama has no developed store; its $20-90 storage is judged. Land consent, water rights, dust, a gas-kiln variant and injection permits were not priced.
- Most web sources are search summaries only; one paper would not open ([sources.csv](sources.csv)).

## Changed after the first result

(Figures in this section are from before the independent check.) The first run used a middle bed uptake of 30 kg/m2/y (Gulf 40) and a worst of 5. Checking against the laboratory figures lowered these to 10 (Gulf 15) and 2. D1 if it works rose: Oman $197 → $297, Gulf $177 → $240, Atacama $207 → $307, Australia $194 → $294; expected $425-446 → $478-506. Floors did not move. The unused D3 overrun range was removed (no figure moved).

`python3 -B desert_t3.py` (about 40 s, seed 20261231) writes the CSVs, including [ratios.csv](ratios.csv) and [ledger.csv](ledger.csv).

## Independent check (1 January 2027, second AI session)

**Confirmed.** Reruns byte-identical. C0 is sound: it is the study's first plant at 90 % of nameplate with no failures; $916 is the same plant with them ($753 at middle inputs). Its capital ($3,200 per yearly tonne) is below the one built plant (STRATOS, about $3,600), so it does not flatter the ratios. The all-low $291-350 is a bound, not a case. The common baseline folder (`baseline_t3`) did not exist when this check ended, so no comparison was made.

**Reopened.** McQueen 2020: the 90 % a year on 10 cm layers (160 kg/m2/y) is an assumption; raw mineral is 81-86 % of its capital; solar calcination "is not an industrially available technology". The laboratory abstract: 76 kg/m2, 2.2 / 3.9 / 12.5 kg/m2/y, only 3-18 % of the magnesia reacting in a year.

**Changed.**
1. **A missing line: the first charge of magnesia.** At 10 kg/m2/y on the laboratory's 76 kg/m2 bed, 7.6 t of magnesia must be bought and burned per yearly tonne: $136 in Oman. In a 3 cm layer with the same uptake, never measured, D1 would be $335.
2. Interest during construction and closure added to D1 and D2, as in C0; "if it works" now runs at 90 % of design output, as C0 does (was 70-80 %).
3. Heat, middle: 4.0 → 5.0 GJ/t (hydrated product).
4. D2 sheets, middle: $500 → $800 per yearly tonne, the sibling note's figure; no reason for the lower one was given.
5. Simulated uptake was drawn so that its mean (57 kg/m2/y) was 4.5 times the best laboratory rate; now on a log scale, with the lowest values left to the failure chance.

| | If it works, before → after | Expected, before → after |
|---|---|---|
| D1 Oman / Gulf | 297 → 430 / 240 → 330 | 506 → 1,120 / 478 → 1,010 |
| D2 Oman / Gulf | 310 → 337 / 386 → 444 | 1,110 → 1,300 / 1,490 → 1,780 |
| D3 Oman | 433 | 648 → 839 |

D1 floor, Oman: $36 → $42. In dry places D2 is now cheaper than D1 if it works. Its resin life outdoors is unproven.

**Floors.** They include some equipment, so they are stricter than the rule asks. On bought-in lines alone (stone, water, power, storage) D1's floor is $20 in Oman (3.5 %) and $20-29 elsewhere (3.6-4.7 %): still above 3 %, with storage ($12-20 [A]) most of it. D3's $23 pays almost nothing for waiting; if its uptake arrived evenly over 15 years it would be $33, and at the middle uptake (0.08) $101.

**Evidence class.** Equipment prices are judged [A], not quoted; "if it works" is a paper figure.

**Reconciled, 1 January 2027 (second AI session), for the summary:**

- *Mount Keith tailings.* The $420 / $706 here price tilling as the study modeled it earlier (50 passes a year at $80). That is the route's present cost, which [mineral_t3](../mineral_t3/README.md) uses as its baseline ($415). Its own design (a light rover, 20 passes at $25, plus thinner lifts) is $83 if it works and $132 expected. The summary should carry mineral_t3's figures as the design and not this row, which is superseded as a design.
- *Maturity.* "If it works" for D1-D3 is a later (n-th) plant whose n was not estimated; "expected" is a first plant. `ratios.csv` and `ledger.csv` said "first plant" for both or nothing; now they say this.
- *Kind of floor.* The floors in the table are every line at its best price, equipment included, with no failure and a perfect build. They are not the "physics and bought-in commodity prices only" floor of the T3 rules, which for D1 is the $20-29 above.
