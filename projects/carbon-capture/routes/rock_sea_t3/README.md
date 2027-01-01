# Olivine rock in the sea: how near 3 % of today's cost can it come?

AI model results from desk work, 1 January 2027; nothing measured; nobody contacted; no expert review; checked by a second AI session ([end](#independent-check-1-january-2027-second-ai-session)). Every design is a **paper case**.

**It does not meet 3 % at any of six places, if it works or expected. The best version that could claim to fit a published nickel guideline, fine rock spread thin off Norway, costs $101 a net tonne if a mature operation works (13 % of a capture machine there), $172 as a first operation (22 %), $113 expected mature (14 %) and $355 expected first (44 %).** It rests on a dissolution rate four to eight times what tanks showed. This is a **research case only**. Floors are 1-2 %.

Sand in the surf costs about the same or less if it works ($79-109 outside Oman), but as designed it loads the sea bed about 100 times over that guideline, so it does not count as "works and is allowed".

Nobody may do this commercially today. In October 2026 the sea-dumping treaty parties adopted assessment tools [for research only](https://www.imo.org/en/mediacentre/pressbriefings/pages/imo-adopts-marine-geoengineering-frameworks-for-research-activities.aspx) [S], after [saying in 2023](https://wwwcdn.imo.org/localresources/en/OurWork/Environment/Documents/LC_LP/2023%20STATEMENT%20ON%20MARINE%20GEOENGINEERING.pdf) that other activities should be deferred [S].

2025 US dollars per net tonne; class A (bicarbonate in the sea); capital at 7.5 %, upkeep included; no credits. Waiting for the uptake is charged at 7.5 % a year, except in the floor. Tags: [S] read, [N] study note, [D] computed by [`rock_sea_t3.py`](rock_sea_t3.py), [A] judged, [U] search excerpt.

## 1. What has been measured

| Evidence | Result | Reading |
|---|---|---|
| [Tanks of natural sea bed](https://egusphere.copernicus.org/preprints/2026/egusphere-2026-5968/egusphere-2026-5968.pdf), 22 months, about 11 C (preprint) | Alkalinity flux two to three times the control; 34 and 158 micrometre grains gave the same | 0.24-0.45 % of the fine olivine a year from alkalinity; nickel gives 0.19-0.38 % of the rock [D]. That is **5-10 % of the published rate law**, or 0.04-0.08 t CO2 per t of rock in 25 years |
| [Beach simulation](https://bg.copernicus.org/articles/23/9199/2026/bg-23-9199-2026.pdf), 21 days, 16 C, 0.5 mm grains | Still losing 16 % a year at the end, tumbled with sand; 9 % alone [D on S] | About 50 times the rate law. Nobody knows if it lasts |
| [Laboratory](https://www.frontiersin.org/articles/10.3389/fclim.2022.831587/full), 134 days, little water | Alkalinity ended below its start | New minerals ate the gain |
| Southampton, New York, 2022 (about 650 t) and Duck, North Carolina, 2024 (8,300 t) | Pore water changed; a gain in the water above is [not yet shown](https://bg.copernicus.org/articles/23/8421/2026/bg-23-8421-2026.html) [S] | **No trial has reported a tonne removed** |

The [earlier note](../spec_t3/README.md)'s 0.24 t per tonne for Oman is neither confirmed nor excluded: the tanks, sped up to 28 C by the rate law, give 0.18-0.34 in 25 years [D]. But by month nine their alkalinity flux was nearly the control's while nickel kept coming out: added alkalinity may displace natural alkalinity.

**Nickel.** About 2.1 kg per tonne of rock [S]. Tank water passed the European limit (8.6 micrograms a litre) and worms held up to ten times more nickel; the Southampton trial found [no build-up in animals](https://groups.google.com/g/CarbonDioxideRemoval/c/0Ov_RlDSgzQ) over a year [S, abstract]. A [published guideline](https://www.vliz.be/imisdocs/publications/378679.pdf) allows 0.059-1.4 kg of olivine per m2 of sea bed in total, assuming the nickel stays in the top sediment [S].

**Today's cost of this route.** The Duck operator gives [about $12M, $7M of it monitoring](https://www.nationalacademies.org/cdn/materials/9ff4e157-3f8d-4e45-9c91-b387a92a355f) [S], for a projected [5,000 t](https://www.eenews.net/articles/startup-dumps-sand-in-atlantic-to-catch-carbon/): **$2,400 a tonne as designed**; as delivered, undefined, since no removal is reported.

## 2. The design ([stated first](design_first.txt))

- **S, sand for the surf.** Crush to 0.5 mm (5 kWh/t), barge to an exposed coast, place in the breaking zone. Waves grind and flush. Deciding input: grains are in moving sand half the time [A] at the simulation's last rate (days 8-12, before rain spoiled the last sample), slowed or sped to the local sea temperature by the rate law [D].
- **M, fine rock spread thin on an open shelf.** The script picks the grain: 5 micrometres in cold Norway (112 kWh/t), 10 in Greece and Turkey, 12-15 in the tropics ([grain_size.csv](grain_size.csv)). Deciding input: 40 % of the rate law [A], four to seven times what the tanks showed.
- **Rejected:** outfalls and river mouths (stagnant piles, nickel); dust that dissolves while sinking (power).
- **Measuring:** marked plots, chambers, controls: $3M (S) or $5M (M) a year per site [A].
- **Net:** of 1.15 t CO2 per t of olivine, 0.84 is kept by sea chemistry [S] and 0.72 after new minerals and poor mixing [A].

## 3. Places

Dollars (percent of a machine there). Full table: [results.csv](results.csv).

| Place, rock | Design | Floor | Works, mature | Works, first | Expected, mature* | Expected, first |
|---|---|---:|---:|---:|---:|---:|
| **Norway**, Aheim dunite, 9 C; C0 799 | M | 9.2 (1.2) | **101 (13)** | 172 (22) | **113 (14)** | 355 (44) |
| same | S, over nickel limit | 7.9 (1.0) | 109 (14) | 201 (25) | 143 (18) | 579 (72) |
| Greece, Yerakini dunite; 659 [A] | S, over | 8.2 (1.2) | 82 (12) | 149 (23) | 110 (17) | 410 (62) |
| Philippines, peridotite; 608 [A] | S, over | 8.6 (1.4) | 79 (13) | 141 (23) | 106 (17) | 370 (61) |
| New Caledonia, peridotite; 607 [A] | S, over | 8.6 (1.4) | 79 (13) | 141 (23) | 106 (17) | 372 (61) |
| Turkey, dunite; 549 [A] | S, over | 8.9 (1.6) | 81 (15) | 142 (26) | 109 (20) | 375 (68) |
| Oman, peridotite; 573 | M | 12 (2.1) | 152 (27) | 274 (48) | 178 (31) | 586 (100) |

\* Assumes the lasting rate is already proven; counts 20 % refusals and builds only sites whose pilot reads well (about a quarter). First operation: 60 % refused, half of surf rates fading, 15 % no gain [A]. C0 for the four [A] places is borrowed from the nearest place in the common table.

- **Rock beats warmth.** Aheim has nearly pure olivine, a mine, and a [ship terminal beside the plant](https://www.sibelco.com/en/150-years/aheim) [S]. Oman's rock is already 30-60 % altered [U] and its power is gas-fired.
- **New Caledonia** should be left out: nickel in one lagoon already rose fivefold from mining [U].
- Rock costs are judged from a Canadian mine study ([$1.98 a tonne mining](https://fpxnickel.com/baptiste-nickel-project/) [S]); Philippine nickel ore costs about $19 mined and barged [U]. No Aheim cost was found.
- Against Duck's $2,400, also without a waiting charge, mature Norway surf sand is 1.8 % if it works and 2.3 % expected ([no_waiting.csv](no_waiting.csv)). It is **not a pass**: the rules compare with current cost in the same place, and Duck is a research pilot on another coast, many times smaller, with most of its money in monitoring.

## 4. How much, and the nickel conflict

- The guideline is a **total** that may ever be added per m2, not a standing stock. On 100 km of surf 200 m wide that is 1,200-28,000 t of rock, once: 700-16,000 t of CO2 ever. The surf design's 0.15 Mt a year on that coast is ruled out unless the guideline is shown not to apply to washed sand.
- M fits only by moving on: 1 Mt of rock a year (0.57 Mt of CO2) for 25 years needs 17,900 km2 at the lenient limit, 424,000 km2 at the strict one. At the tank's rate M costs $268 in Norway.
- Each net tonne releases 3.6 kg of nickel (8.3 in Oman).
- World olivine output, about 8 Mt a year [S], would give 4-5 Mt of CO2.

## 5. What stands between this and 3 %

Norway surf sand: 3 % is $24. At today's judged $25 per tonne of rock it needs 1.06 net t per tonne of rock; the design gives 0.23, and pure olivine about 0.97 before any waiting. Two lines stop it: measuring and the rock itself, quarried, crushed and placed. For M the mill and its power come first (about $37), then measuring and the rock.

Cumulative steps for surf sand ([steps.csv](steps.csv)): 109; measuring at $0.5M a year, 66; grains always moving, 45; 95 % of alkalinity kept, 34; quarry, crushing and placing at floor prices, 20 (2.5 %); waiting not charged, 12. Physics allows each. None is shown, and none cures the nickel loading.

**The floor is not a quote.** No Aheim cost was found: mining comes from a Canadian study of a mine about 150 times larger than one site here [D], placing is judged, measuring is $1 a tonne (no real programme) and waiting is not charged (with it, $19 for M).

## 6. The one measurement

Marked dunite sand in a real surf zone and a control beach, followed 18-24 months: grain loss on recovered grains, with alkalinity and nickel in chambers. Judged $3-5M [A].

Expected cost of a first operation, Norway surf sand, permit chances included but not the nickel limit: $579 before. If rate and alkalinity hold: **$421 (53 %)**, then the mature $143 (18 %). If the rate falls to the rate law: $2,990, so stop. Neither outcome reaches 3 %. The same programme must follow nickel in animals, and fine rock on a shelf site: M has no field measurement at all.

## How far from a built, measured operation

Far. The largest trial placed 8,300 t and no trial has a reported removal; the longest experiment read here dissolved under half a percent a year; no site, owner, permit or quote exists.

## Limits

Odds, placing cost, monitoring and alkalinity kept are judged. The surf rate comes from 21 days in small reactors. Abrasion could fade; sand may be buried or move to deep water. The author changed no input after the first result; tests were added ([design_first.txt](design_first.txt)).

Files: [tank_evidence.csv](tank_evidence.csv), [cost_tree.csv](cost_tree.csv), [checks.csv](checks.csv), [deciding.csv](deciding.csv), [sensitivity.csv](sensitivity.csv), [ratios.csv](ratios.csv), [ledger.csv](ledger.csv), [sources.csv](sources.csv). `python3 -B rock_sea_t3.py` runs in about a minute (seed 20261231).

## Independent check (1 January 2027, second AI session)

**Confirmed.** Two reruns byte-identical. The discounting is right: uptake is charged for its wait and nothing is counted early. The surf paper and the nickel guideline were opened. C0 (a machine in the same place: Norway 799, Oman 573) is the right baseline; the four places without their own figure should not be quoted.

**Changed.**
1. The surf rate, measured at 16 C, was used unchanged at every place. Moved by the rate law: Norway surf sand 76 / 139 / 101 / 390 -> 109 / 201 / 143 / 579 (works mature, works first, expected mature, first). Warmer places fell (Oman 181 -> 130).
2. Surf sand breaks the nickel guideline about 100 times (2,500 at the strict end), so the headline moved to fine rock: $101, 13 %.
3. The guideline is a total supply, not a standing stock: the area for M roughly doubles, and "1,400 t a year" from surf sand at the limit is withdrawn.

**Against [the earlier note](../spec_t3/README.md).** It had Oman at $88 if it works and $156 expected; here $152 and $178, with waiting charged. [Land spreading](../mineral_t3/README.md) of peridotite (28 % and 40 % of $573) stays the figure for a route that is not barred at sea.
