# Air capture on geothermal basalt: can it be done for 3 % of today's cost?

> **Later findings (2 January 2027):** the cited 7 US cents per kWh for Kenyan geothermal power is a ceiling the government wants, not a price paid; at the $180-230 per MWh found elsewhere for Kenyan industry, Kenya's mature figures go from $283 / $401 to $348 / $466 (32 / 45 % to 39 / 52 %) and the floor from 3.3 to 5.4 %. The Olkaria brine is 150 C in the source, not 156 C, which changes no figure ([source audit](../evidence/verification_t3/README.md)).

AI model results from desk work, 1 January 2027; nothing measured by us; nobody contacted; no expert review. A second AI session checked and corrected it ([below](#independent-check-1-january-2027-second-ai-session)). **All designs are paper cases.**

**No examined design reaches 3 % of today's cost at Hellisheidi (Iceland) or Olkaria-Naivasha (Kenya).** The best one, a liquid amino-acid tower heated by rejected geothermal brine, is 26 % (Iceland) and 32 % (Kenya) as a mature plant that works, 36 % and 45 % expected. A first plant is 46 % and 53 % if it works, and 130 % and 140 % expected.

2025 US dollars per net tonne; class A (mineral storage in basalt); capture from ordinary air; capital at 7.5 % a year; no credits or revenue. Tags: [S] source read, [N] sibling note, [D] computed by [`geo_basalt_t3.py`](geo_basalt_t3.py), [A] judged, [U] search excerpt or unverified.

## What is documented, and what is a claim

| Plant | Documented | Company statement, not audited |
|---|---|---|
| Orca, Hellisheidi | Puro audit, Dec 2023 to Feb 2024: 241.64 t captured, 241.47 stored, 82.9 project emissions, **158.55 removed** [S] | $10-15m including site and storage; 4,000 t/y nameplate, up to 3,000 net [S] |
| Mammoth, Hellisheidi | none read for 2026 | "low triple-digit millions"; 36,000 t/y, about 22,000 effective at full ramp; 675 t net in first half 2026; up to 5,000-6,000 kWh/t [S] |
| Kenya | pilots only; no tonnes, energy or cost reported (MIT Technology Review, Dec 2025); Olkaria reinjects all separated brine [S] | Hummingbird 250 rising to 1,000 t/y [S]; a 460 kg injection test in May 2026 [U]; Climeworks' large plant by 2028 is an announcement |

Neither operator publishes Orca's design energy. We use 0.575 MWh of power and 2.25 MWh of heat per tonne [A, U].

## Current cost and target

| | Today, as designed (mid; low) | 3 % of it | Basis |
|---|---:|---:|---|
| Iceland | **919; 627** | 27.6; 18.8 | Orca: capital and capacity are company statements; energy, sorbent and upkeep are ours [D on S, A] |
| Kenya | **898; 428** | 26.9; 12.9 | study's first-plant model [N, A]; the low end takes a laboratory capital figure |

Full-build Mammoth gives 1,580 (768-2,540). **As delivered**, Orca was about 3,900-4,900 in the audited winter quarter, the figure to carry (our own 3,220 left staff inside a 4 % upkeep rate; see the last section); Mammoth's first half of 2026 is 9,780-29,400 on capital and upkeep alone ([delivered.csv](delivered.csv)).

## Design, stated before computing

What the place gives: heat that is now rejected, steady power, water already being pumped back into hot basalt through wells that exist, wind and cold in Iceland, mild highland air in Kenya. Olkaria's separated brine is about 156 C [U].

- **G, brine-heated wind racks:** amine fibre cartridges in the wind, no fans; shared vacuum vessels heated by brine.
- **L, brine-heated amino-acid tower:** cooling-tower packing wetted with an amino-acid salt; brine-heated stripper. Glycine-type salts are a commodity.
- Both: CO2 compressed only to about 25 bar, dissolved in the reinjection water (100,000 t/y needs about 79 kg/s [D on U]), existing wells; frames and vessels built locally; 100,000 t/y.

## Result ($ per net tonne; share of today's mid cost)

| Best design, L | Iceland | Kenya |
|---|---:|---:|
| Floor: physics and bought materials only | 24.2 (2.6 %; 3.9 % of the low figure) | 29.6 (3.3 %; 6.9 %) |
| Every engineering input at its best end | 80.1 (8.7 %) | 101 (11 %) |
| If it works, mature (n-th) plant | **236 (26 %)** | **283 (32 %)** |
| If it works, first plant | 420 (46 %) | 473 (53 %) |
| Expected, mature plant | 333 (36 %) | 401 (45 %) |
| **Expected, first plant** (never runs 40 %) | **1,160 (130 %)** | **1,260 (140 %)** |

G is dearer: mature if it works 271 and 333; first expected 1,520 and 1,860 ([results.csv](results.csv)). No mature draw is at 3 % ([spread.csv](spread.csv)). The first plant's expected cost counts failures; today's "as designed" figure does not. Against Orca as delivered (3,900-4,900), 1,160 is about a quarter.

**The floor is not a design.** It passes only in Iceland and only against the middle baseline, with every line at its limit at once: equipment at $100 per yearly tonne (20 kg of material), 1 kg of sorbent, 150 kWh of power, free brine heat and free use of existing wells [A]. Each line is inside physics, with little room: separation and compression need at least 172 kWh, so the brine must supply part of the work, and plastic packing alone would take about 9 kg of the 20, for a fresh solution at 5 C ([facts.csv](facts.csv)) [D on S, A].

**What "mature" would take.** On the learning path of [buydown_e20](../buydown_e20/README.md), falling from first to mature cost takes 12.8 doublings in Iceland and 11.2 in Kenya: **about 7,100 and 2,300 plants of 100,000 t a year, $4.7 and $1.8 trillion spent in all, $460 and $190 billion of it above the mature cost** ([maturity.csv](maturity.csv)) [D on N]. That is far more than either site could hold, and no learning rate has been observed for air capture.

## The cost tree (Iceland; [tree.csv](tree.csv) has both places)

| Line | Today | Allowed at 3 % | L if it works | What stops it |
|---|---:|---:|---:|---|
| Capital | 414 | 8.8 | 101 | today's engineering |
| Upkeep and labor | 198 | 3.3 | 44 | follows capital |
| Sorbent | 223 | 4.4 | 32 | sorbent life and price |
| Electricity | 35 | 5.5 | 19 | commodity price; 25-bar compression alone takes at least 51 kWh |
| Heat | 30 | 1.1 | 18 | pipes and exchangers only |
| Storage | 13 | 2.2 | 16 | today's practice |
| Monitoring and water | 6 | 2.2 | 4 | fees; water matters in Kenya (17) |

**The two lines that stop it:** equipment capital with the upkeep that follows it (145 in Iceland, 150 in Kenya: alone over five times the target) and sorbent consumption (32-33).

## Shortest list to reach 3 % (Iceland, applied in order; [changes.csv](changes.csv))

1. Equipment at $100 installed per yearly tonne (L is $890; Orca about $3,700): 236 to 104.
2. Sorbent and bed at $4 a tonne: 76.
3. 150 kWh a tonne: 63.
4. Heat at no cost: 45.
5. Storage $2 and monitoring $1.9: 30.
6. Equipment further to $60: **24 (2.6 %)**.

All six are needed. None breaks physics; none is shown. The same list leaves Kenya at 45 (5.1 %), held by dearer power and water.

## The inputs that carry it

- **Equipment cost** for L is our judgment, with no built example. Twice the central figure gives 381 and 432. A priced, tested contactor and stripper at 1,000 t/y would settle it.
- **Sorbent consumption.** L and G assume a fifth to a seventh of the sorbent cost of the current-cost plant. At that plant's rate the figures are 426 and 450. No opened source gives kilograms lost per tonne. A year of outdoor solvent or fibre loss would settle it.
- **Rejected heat** at $2-12 per MWh. Bought at $30, L gives 304 and 351. Needs the field operator's terms and a brine temperature and scaling test.

## Not counted as a pass

Putting the geothermal plant's own CO2 into the same rock is reported at about $25 a tonne of gas mixture [U], near 3 % of the figure above. It is not capture from air.

## Changed after the first result

- Added a water line for the liquid design (omitted at first): Iceland mature 217 to 218 (236 after the check), Kenya 266 to 283; Kenya first expected 1,230 to 1,260.
- Added the first-plant "if it works" row, the three tests and the sixth step. No other input changed.

## Limits

No permits, land, grid connection or demonstration cost. Brine flows at the sites, silica scaling with extra cooling, amino-acid losses in wind and uptake rates were not studied; no brine temperature was read for Hellisheidi. The Carbfix paper returned 403 and later Puro audits 404 ([sources.csv](sources.csv)). Inputs: [inputs.csv](inputs.csv); facts: [facts.csv](facts.csv). Run `python3 -B geo_basalt_t3.py` (about 30 seconds, seed 20261231).

## Independent check (1 January 2027, second AI session)

**Confirmed.** Two identical runs before and after the changes. Orca's audit, opened: 241.64 t captured, 241.47 stored, 82.90 project emissions, 158.55 removed. Mammoth's page: up to 36,000 t captured, about 22,000 effective once complete.

**Baseline.** Orca's capital ($10-15 million) and capacity are company statements, not audited documents. Leaving out Mammoth is right and strict: its cost is stated only as "low triple-digit millions", 12 of 72 units stand, and it would give 1,580 and an easier target.

**Changed.**

- Cold slows the amino-acid solution: uptake is [about six times lower at -5 C than at 45 C](https://www.osti.gov/pages/biblio/2474761-sub-ambient-performance-potassium-sarcosinate-direct-air-capture-applications-co2-flux-viscosity-measurements) [S, abstract]. Iceland had no penalty; its contactor now costs 1.3 times more [A], as Kenya's does for thin air. Iceland, mature if it works 218 -> 236, mature expected 307 -> 333, first if it works 381 -> 420, first expected 1,030 -> 1,160.
- Number of plants before "mature" and their cost: not given -> given. [ratios.csv](ratios.csv) mixed a mature "if it works" with a first-plant "expected"; it now has a row for each.

**Against the common [baseline note](../baseline_t3/README.md)**, read after these changes, which counts staff separately (Iceland 1,160, low-end target 29; Kenya 1,350, 34): design L is 20 % and 21 % if it works as a mature plant, 29 % and 30 % expected, and the floors are 2.1 % and 2.2 %. Only the floors pass. The verdict does not change.

**Weak points.** Equipment cost of L, sorbent loss and free heat are judgments with no built example.

**Reconciled, 1 January 2027 (second AI session), for the summary:**

- *Orca as delivered: carry $3,900-4,900*, from [baseline_t3](../baseline_t3/README.md), labeled "one audited winter quarter, made yearly; staff judged". Both notes use the same 158.55 t and nearly the same capital charge. Ours gave $3,220 because labor sat inside a 4 % upkeep rate; seven people counted separately add about $1,350 a tonne and give $4,570 ([delivered.csv](delivered.csv)). Our $1,840 is another period (September-October 2025, twice the tonnes, from a search excerpt [U]); with staff it is $2,530. It is not to be quoted as the delivered cost.
- *Kind of floor.* The $24.2 and $29.6 are physics and bought-in commodity prices only (no failure, perfect build), with equipment at the price of its materials. Compare $80 and $101, every engineering input at its best end, with the best-price floors of desert_t3, gulf_t3 and mineral_t3.
