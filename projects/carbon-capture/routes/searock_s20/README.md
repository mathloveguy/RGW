# Fine rock spread in the sea off Norway: is it a candidate for 20 % of today's cost?

> **Later finding (2 January 2027):** the nickel limit allows 12 mg per kg above background, not 27, so one coast is about $977, not $640. The Norwegian storage price is after state aid; allowing for it moves fine rock from 41 to 40 % ([source audit](../evidence/verification_s20/README.md)).
>
> **Later finding (2 January 2027, source audit F):** the source says "30-60 % serpentinised" of exposed ophiolite mantle in general; for carbonate-veined Samail rock it reports often 100 %. The 40 % olivine share remains an assumption ([audit findings](../evidence/verification_s20/findings_f.md)).

AI desk work, 2 January 2027, checked by a second AI model; nothing measured, nobody contacted, no expert review. All **paper cases**, **research only**.

**No. The expected cost of an established operation is $330 a tonne (41 % of a machine's $799 there) even at the rate the study had assumed, and $671 (84 %) at the longest tank trial's rate. The limit is $160.** On one coast inside Norway's nickel limit (159,000 t of rock a year) it is $640 (80 %) (about $977 with the nickel limit read correctly; see the line above). Supply shown at or below 20 %: **0 t a year**.

2025 dollars per net tonne of CO2 from air. Tags: [S] read, [N] study note, [D] computed by [`searock_s20.py`](searock_s20.py), [A] judged, [U] search excerpt.

## Results

Fine Aheim dunite on the shelf off Stad; waiting for the uptake is charged at 7.5 % a year ([results.csv](results.csv)).

| Scale and rate | Grain, micrometres | (b) if it works | **(c) established, expected** | (d) counting the road | Net t a year if it works |
|---|---:|---:|---:|---:|---:|
| 1 Mt of rock a year, assumed rate (0.4 of the rate law) | 5 | 106 (13 %) | **330 (41 %)** | 372 (47 %) | 545,000 |
| same, long tank's rate (0.08) | 3 | 207 (26 %) | **671 (84 %)** | 735 (92 %) | 594,000 |
| One coast inside the nickel limit, assumed rate | 4 | 197 (25 %) | **640 (80 %)** | 884 (111 %) | 87,100 |
| same, long tank's rate | 3 | 356 (45 %) | **1,200 (150 %)** | 1,610 (201 %) | 94,200 |

At the tank's 34-micrometre grain the first row is $228 / $711 / $854. The floor, $9 [N], is not a cost.

**(b) is not a central estimate:** it takes no crediting margin, burial, weather loss or fading. With each at its central value, and no closures or dead sites, row one is **$173 (22 %)**.

**From $113 to $330** ([bridge.csv](bridge.csv)). The old figure built only the best quarter of sites; an average site gives $144. What (c) adds to (b) in row one ([gap.csv](gap.csv); shares depend on order):

| Risk left in (c) | $ | Basis |
|---|---:|---|
| Verifier's deduction (mean credit 78 %) | 53 | percentiles from a land rule [S]; error [A] |
| Rock work dearer | 43 | [N, A] |
| Closure by order, 2 % a year | 34 | [A] |
| Burial or drift | 27 | [A] |
| Rate fading | 22 | [A]; the tank's gain declined [S] |
| Alkalinity kept in sediment | 15 | [N, A] |
| Weather days | 12 | [A] |
| Monitoring cost | 9 | [N, A] |
| Four smaller ones | 10 | [S range, A] |

A refused permit is only in (d).

## 1. The rate

No field trial found has published a dissolution rate ([rate_evidence.csv](rate_evidence.csv)). CO2 is per tonne of olivine a year.

| Trial | Grain | Time | Olivine lost a year | Share of rate law | g CO2 per t |
|---|---:|---|---:|---:|---:|
| [Sea-bed tanks, Belgium](https://egusphere.copernicus.org/preprints/2026/egusphere-2026-5968/egusphere-2026-5968.pdf), 14-23 kg/m2 [S] | 34 | 22 months | 0.24-0.45 % | 0.05-0.10 | 2,000-3,700 |
| [Baltic cores, with oxygen](https://www.frontiersin.org/articles/10.3389/fclim.2023.1245580/full), about 0.7 kg/m2 [S, D] | 25 | 70 days | 4.7 %, not resolved | 1.0 | 39,000 |
| [Baltic cores, CO2-rich, little or no oxygen](https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2024.1338556/full) [S, D] | 25 | 25 days | 13 % | 2.0 (authors: 1.6) | 105,000 |
| [Beach reactors](https://egusphere.copernicus.org/preprints/2026/egusphere-2026-3096/egusphere-2026-3096.pdf), tumbled [S] | 500 | 21 days | 9-16 % | 28-51 | 76,000-136,000 |
| **Assumed in the design**, 9 C | 5 | decades | 9.5 % in year one | 0.4 | 79,000 |

- **The fast readings are weak here.** The one resolved thin layer near the law sat in acid water short of oxygen; the one with oxygen resolved nothing; the reactors tumble the grains. The long test ran at about a tenth of the law for fine rock, its gain small from about month nine. Its layers were 7-12 times thicker than the nickel limit allows, so thin rock may do better; nobody has shown that it lasts. A one-year Baltic test with 6-micrometre grains that the Belgian authors cite would not open.
- **In the field:** at [Southampton, New York](https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2026.1851765/full) water alkalinity never differed from controls, and olivine in the sampled sand fell from 40.5 % to 0 % in 11 months, which the authors put down to waves and tide moving it [S]. No rate from Duck, North Carolina, and no Dutch, German or Norwegian open-sea trial was found.
- **Where (c) would reach 20 %** ([crossing.csv](crossing.csv)): at 1 Mt a year, **3.7 times the full rate law**, some 46 times the long tank's rate; with nothing lost in the sediment, 1.7 times. On one coast inside the nickel limit: **never**, even at 20 times the law. At the full law, (c) is $228 (29 %).
- **A flaw:** 5-micrometre grains take about 28 days to sink 50 m, drifting some 250 km [D]; there would be no layer to watch. At 34 micrometres, which settles within a day, (c) doubles ([grain.csv](grain.csv)).

## 2. What the sea credits

A [North Sea model](https://bg.copernicus.org/articles/22/3699/2025/bg-22-3699-2025.html) gives 0.79 mol of CO2 per mol of alkalinity on shallow coasts and 0.66 offshore, after about five years [S]; we use 0.72, and the sediment keeps a further fifth [A]. The one ocean [protocol read](https://registry.isometric.com/protocol/ocean-alkalinity-enhancement) covers coastal outfalls, not rock on the sea bed, and requires lost natural alkalinity to be counted [S]. The 78 % credit (68-87 %) is our construction [D on N, A].

## 3. Nickel

Norway's [limit for sea-bed nickel without lasting harm](https://www.miljodirektoratet.no/globalassets/publikasjoner/M241/M241.pdf) is 42 mg/kg [S]. With 15 mg/kg already there [A], rock with 2,110 mg/kg and mixing to 10 cm, a square metre may take **about 2.0 kg, ever** (0.4-2.7). On 2,000 km2 [A] that is 4 Mt, or 159,000 t a year for 25 years (35,000-217,000), removing about 87,000 t of CO2 a year if it works. One Mt a year needs 12,600 km2. In the tanks, water just above the bed held 15-29 micrograms of nickel a litre against a limit of 8.6 [S] ([nickel.csv](nickel.csv)).

## 4. The stable state

**Permits.** By a [regulation of 2 July 2026, in force at once](https://lovdata.no/dokument/LTI/forskrift/2026-07-02-1508), Norway bans marine geoengineering without an Environment Agency permit [S]; the text does not limit permits to research. Treaty parties adopted [frameworks for research only](https://www.imo.org/en/mediacentre/pressbriefings/pages/imo-adopts-marine-geoengineering-frameworks-for-research-activities.aspx) in October 2026 [S]. The 2013 amendment, accepted by Norway but not in force, so far [lists only ocean fertilization](https://www.imo.org/en/mediacentre/hottopics/pages/marine-geoengineering.aspx) [S]. A power to permit exists; no operating route was found.

**Stable would mean:** an operating permit route, a registry rule, and rates and net alkalinity measured for ten years at five sites. The chance of never arriving, **0.88** [A: rate 0.35 times permits 0.35], is only in (d).

## 5. The trial that would settle it

Three 1-ha plots at 2 kg/m2, three at 5 (above the limit, for a readable signal) and three controls; about 210 t of 34-micrometre rock; one year of baseline, three of following. Measure sea-bed fluxes, caged-grain mass loss, cores and nickel in animals. **About $12M** [A, from Duck's [$7M of monitoring](../rock_sea_t3/README.md)].

At the assumed rate, some 72 chamber readings per treatment at 2 kg/m2 would show the signal; at the tank's rate, 1,800 ([trial.csv](trial.csv)). It **cannot** show the uptake from air, about 5 t of CO2 in three years; that share stays modeled. Stop if the lasting rate is below the full rate law.

## Limits

**Not a pass:** one softer reading reaches $158 (20 %) at 1 Mt, needing the full rate law, every tonne credited and no closures ([sensitivity.csv](sensitivity.csv)). Surf sand ($115 if it works) rests on a 21-day reactor rate and breaks the nickel limit. Most risk spreads, the background nickel and the 2,000 km2 are judged ([inputs.csv](inputs.csv), [sources.csv](sources.csv)).

**Changed after the first result** ([design_first.txt](design_first.txt)): the author removed rate fading as double counting (the checker restored it) and raised trial scatter.

Run: `python3 -I -B searock_s20.py` (200,000 draws, seed 20261231).

## Independent check

2 January 2027, second AI model.

**Confirmed:** the files reproduce; the account of the $113; the tank rates, nickel limit, ban, treaty pages, Southampton and the CO2-rich cores, opened again; the 87,100 t. Two searches found no published field rate.

**Changed:**
1. Rate fading restored. Nothing else in the script stood for it, and a rate "known" in a stable state need not be 0.4. (c): 1 Mt $272 to $330; one coast $528 to $640; tank rate $548 to $671 (there part of the decline may count twice); 20 % crossing 1.7 to 3.7 times the law; softer reading $131 to $158.
2. "Thin layers ran near or above the law" was too strong.
3. Southampton's olivine loss is transport, by its authors' account.
4. Added: central (b), risk table.

## Oman's warm sea (2 January 2027, one AI session)

Not checked by a second session; paper cases, research only. This re-does the two Oman rows of [standing_s20](../standing_s20/README.md) ($160 and $178 in (c), 28 % and 31 %) with the functions above ([searock_oman.py](searock_oman.py), [results](searock_oman_results.csv)). Changed: sea at 28 C; rock 40 % olivine, since Samail peridotite is typically [30-60 % serpentinised](https://www.ldeo.columbia.edu/sites/default/files/uploaded/image/2012%20Streit%20ea%20CMP%20serpentine%20quartz%20Oman.pdf) [S] and the altered part is given no uptake [A]; Oman haul, power price and grid CO2 as in [rock_sea_t3](../rock_sea_t3/README.md) [N, A]; machine $573, target $115. Both are 1 Mt of rock a year; sea uptake 0.72 is kept, unchecked for Oman.

| Case, rate | (a) floor | (b) if it works (central inputs) | (c) expected | (d) counting the road |
|---|---:|---:|---:|---:|
| 10 micrometres, assumed rate | 13 | 163 (28 %); central 285 | **607 (106 %)** | 699 (122 %) |
| same, long tank's rate | 13 | 273 (48 %); central 512 | **1,270 (221 %)** | 1,460 (254 %) |
| Open shelf, grain chosen (12), assumed rate | 13 | 161 (28 %); central 279 | **582 (102 %)** | 674 (118 %) |
| same, long tank's rate (8) | 14 | 266 (46 %); central 508 | **1,320 (231 %)** | 1,510 (264 %) |

**Neither comes within 35 % ($201) in (c).** At the full rate law (c) is still $473, and no rate up to 20 times the law reaches 35 %. With 65 % olivine it is $316 (55 %). Both old rows skipped unpromising sites and left out crediting, burial and closures; the first also charged no waiting and took more uptake per tonne of rock.

**What decides.** No measured dissolution rate in warm sea water, from tank or field, was found in a few searches, nor any rate for serpentinised peridotite. The factors 0.4 and 0.08 were set or measured on olivine (0.08 at 11 C) and are moved to 28 C by the rate law [A]. Without that speed-up the assumed-rate case is $1,600.

**Nickel.** No Omani sediment limit was found. Sea of Oman sediment is reported at 96-113 mg/kg nickel [U: search summary of [this paper](https://link.springer.com/article/10.1007/s11356-023-27526-9), which did not open], above Norway's 42, so under that yardstick no rock could be added. This is not priced in the table.

