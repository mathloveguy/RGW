# Spare room in permitted CO2 wells: how much cheap biogenic CO2 could go in?

AI model results from desk work; nothing measured; nobody contacted; no expert review. 1 January 2027. 2025 USD per net tonne, storage class A assumed (B for the California well), no credits or revenue.

**Result (corrected by the check below): with everything counted, the cheapest added tonne found costs $67. Leaving out capital already spent, one well (ADM Decatur) comes in at about $29, for 0.10 Mt a year if the CO2 exists (0.04 weighted by the chance the owner does it). None is expected at $25 or less, and none meets the $20 target.**

This is **not air capture** in the study's terms (plants took the carbon from air; fermentation or biogas upgrading gives it off nearly pure). Whether it counts toward the $20 target is the owner's rule to set. "Sunk excluded" figures cannot be set against $20, which includes every cost.

`python3 -B spare_e20.py` rebuilds every CSV; it imports [../biogenic_cut_e20](../biogenic_cut_e20/README.md) and [../hub_e20](../hub_e20/README.md). Tags: [S] read, [D] derived, [A] assumed or judged, [U] seen only in a search summary.

The starting ADM case was $23 (about $62 with everything); the independent check of biogenic_cut_e20 moved it to **$29** and $67.

## 1. The supply curve

Expected cost of an added net tonne. "Chance" is judgment [A] that the well owner does it or takes the CO2. Mt a year is what results if the owner agrees; for third-party rows it still counts the chance that the CO2 is free and the permit stands.

| Step (well; CO2) | Sunk excluded: floor / if it works / **expected** | Everything counted | Mt/y | Chance |
|---|---|---:|---:|---:|
| ADM Decatur; own, new collection | 9 / 23 / **29** | 67 | 0.10 | 0.40 |
| Gevo (Red Trail), North Dakota; own | 18 / 37 / **37** | 79 | 0.010 | 0.50 |
| Front Range, Colorado; own (fills the well sooner, adds nothing) | 18 / 38 / **38** | 93 | 0 | 0.40 |
| Cardinal, Indiana; Greenville ethanol, 19 km pipe | 26 / 60 / **62** | 77 | 0.041 | 0.20 |
| Marquis (not built), Illinois; Pekin ethanol, 79 km pipe | 23 / 62 / **63** | 79 | 0.18 | 0.07 |
| CTV Elk Hills, California; Kern dairy biogas, trucked | 62 / 145 / **148** | 163 | 0.018 | 0.35 |
| CTV; Tulare and Kings dairy biogas, trucked | 70 / 160 / **161** | 178 | 0.039 | 0.35 |
| Carbfix, Iceland; SORPA biogas, trucked | 80 / 196 / **212** | 235 | 0.003 | 0.50 |

Cumulative ([supply.csv](supply.csv)), Mt a year if all owners agree (chance-weighted):

| Expected at or below | Sunk excluded | Everything counted |
|---|---:|---:|
| $25 | 0 | 0 |
| $30 | 0.10 (0.04), ADM only | 0 |
| $40 | 0.11 (0.05) | 0 |
| $75 | 0.34 (0.07) | 0.10 (0.04) |
| $100 or $150 | 0.34-0.35 (0.07) | 0.34 (0.07) |

No operator publishes a charge for taking third-party CO2, so the sunk-excluded figures contain none. A $10 charge adds about $11 ([charge.csv](charge.csv)). "Everything counted" for third parties adds an assumed $6-30 a tonne ($15-50 in Iceland) for the well [A]; for the top-ups it is the plant's whole average (Front Range's is rebuilt entirely from assumptions).

## 2. Where the spare room is

Main items below; all 23 rows, with status, tags and the settling document, are in [sites.csv](sites.csv). **It is not a complete census:** the EPA permit tracker could not be read as a list, so some US permits are missing; China and the Middle East were not searched.

| Site | Permitted or design, Mt/y | Latest actual | Biogenic CO2 nearby | Document that would settle it |
|---|---|---|---|---|
| CTV Elk Hills | 1.46 [U]; 1 of 4 wells authorized [S] | source capped at 0.2 [S] | about 0.09 Mt of dairy biogas CO2 [D on U] | court outcome; a third-party tariff |
| Dakota Gasification | about 2.25 capture [U] | about 1 [D, weak] | none unstored found | permit maximum; volume report |
| Moomba, Australia | 1.7 [U] | about 1.0 [U] | none (remote) | a tariff |
| Marquis | about 1.5 (9 Mt in six years) [N] | not built | Pekin ethanol | appeal decision |
| Wabash, Indiana | 1.67 [U] | wells not built | none found | construction report |
| Cardinal | 0.45 [N] | not confirmed | Greenville ethanol | Andersons' CO2 sale contract |
| Aquistore, Canada | 0.365 [U] | about 0.06 [D on U] | none within 100 km found | 2025 volumes |
| Front Range | 0.14 a year, 1.54 in all [S] | no record; plan 0.128 [S] | own plant only | read already |
| Red Trail | 0.18 planned [S] | 0.173 in 2025 [S, company call] | own plant only | state volume report |

## 3. What stops the cheap step being larger

1. **Wells sized to their own plant.** Red Trail, Front Range and PureField have 0 to 0.01 Mt a year of headroom. Front Range's final permit also accepts **only Front Range Energy's CO2**, at most 140,000 t in any 12 months [S]. PureField says it plans to expand [U]; a larger permit would be a new step.
2. **Third-party CO2 needs new compression or liquefaction,** so most of its cost is not sunk. Even sunk-excluded, a neighbouring ethanol plant costs about $60.
3. **The big spare wells have no pure biogenic source next to them** in what was searched (North Dakota, Wyoming, Louisiana, Texas, Alberta, Saskatchewan, Australia).
4. **Dairy biogas comes in small pieces** (about 15,000 t a year a hub [A]): small liquefiers, their upkeep and a receiving tank dominate.
5. **Nearby CO2 is often already sold.** Air Liquide liquefies Calgren's Pixley ethanol CO2 [U]; The Andersons says it sells ethanol CO2 (plant not named) [U]; Alto at Pekin signed with another storage developer [U].
6. **Merchant stores sell at their own price.** Northern Lights, Greensand, Moomba and the Wyoming hub take others' CO2, but no tariff was found. A press forecast for North Sea transport and storage is EUR 100-150 a tonne [U].

## What carries the result

- **ADM:** that 0.10 Mt more can actually be collected. Half the draws add nothing [A, from biogenic_cut_e20]. Settled by ADM's 2026 captured and vented tonnes.
- **Top-ups:** headroom is the permit or nameplate less one reported or planned year [S for Red Trail's 2025 tonnes; planned intake for Front Range], and installed machines are assumed able to run that much more [A].
- **Third party:** upkeep scaled from ADM's size, and owners' consent, both [A].

Floors (every input at its best at once; no site has shown this) are under $25 sunk excluded only for ADM, Red Trail, Front Range and Marquis-Pekin.

## Changed after a first result

The first run gave Marquis-Pekin $52 and $67: it had no permit risk and no six-year limit, and did not cap the stream at Marquis's spare rate. Adding these gave $63 and $79. Pipe diameter for mid-size streams was set to 6 inch, as biogenic_cut_e20 has it (Cardinal $66 to $62). The supply weighting by owner chance was also corrected.

## Limits

- Dairy tonnage comes from a developer's web page whose labels are unclear; identical figures look like placeholders.
- North Dakota volume pages timed out; SoCalGas refused access. Distances are straight lines between towns, chosen by hand.
- Storage class A is assumed for every well. The California determination cited here checks 100 years [S], so that well is listed as class B.

## Independent check (1 January 2027, second AI session)

**Confirmed.** Two runs of the original script gave identical CSVs, matching the README. ADM's row equals the corrected [biogenic_cut_e20](../biogenic_cut_e20/README.md). The third-party rows were not rebuilt; their inputs are mostly search summaries.

**The two other plants.**

- *Front Range: no spare room.* The permit allows 140,000 t in any 12 months but [1,540,000 t in all](https://www.epa.gov/system/files/documents/2026-08/western_co62455-12770-front-range-storage-complex_final_permit_attachments.pdf) [S]. That total is the plant's own plan, [127,800 t a year for 12 years](https://www.epa.gov/system/files/documents/2026-03/co62455-12770-front-range-storage-complex_fact-sheet.pdf) [S]. Injecting faster only ends sooner. EPA [raised the yearly cap](https://www.epa.gov/system/files/documents/2026-08/co62455_12770_css-response-to-comments.pdf) for uncertain supply and possible growth [S]. The plant was [approved to start](https://www.kunc.org/regional-news/2026-10-29/colorado-now-has-the-authority-to-greenlight-injecting-carbon-dioxide-underground) in October 2026; no injected or vented tonnage was found.
- *Red Trail: small, and partly documented.* It made [about 180,000 t a year](https://epa.gov/system/files/documents/2022-04/rtedecision.pdf) at 64 million gallons and planned to store all of it [S]. It [stored 173,000 t in 2025](https://finance.yahoo.com/news/gevo-gevo-q4-2025-earnings-231432707.html) [S]. So about 7,000 t is left [D]; no vented figure is published. The permit maximum was not read (182,500 t in a database). Gevo already plans at least 200,000 t a year by making more ethanol, so these tonnes may come without any new decision.

**"Sunk excluded" did not mean the same thing.** ADM's step carries the rise in every running line. The other two carried a quarter of ADM's upkeep per tonne and no added injection or monitoring cost. They now use ADM's method.

**Changed.**

| | Before | After |
|---|---:|---:|
| Red Trail: floor / works / expected | 14 / 28 / 28 | **18 / 37 / 37** |
| Front Range: same | 14 / 28 / 28 | **18 / 38 / 38**, no supply |
| Supply at $30 or less, sunk excluded (weighted) | 0.12 (0.05) Mt | **0.10 (0.04) Mt** |

**Storage class.** Elk Hills changes from A to B: its certificate covers 100 years after injection, though longer storage is plausible. Iceland stays A (carbonate minerals). The saline wells stay A by assumption, as in the sibling notes.

**Carry:** $67 with everything counted. The $29 is the cost of a next tonne at one plant already paid for, for which spare CO2 is not shown. Nothing here meets the target, and none of it is air capture.

**1 January 2027, Greenville CO2 into Cardinal's well: $51 or $62?** Both leave out Cardinal's own spending, so neither is an all-cost figure. The $51 in [biogenic_cut_e20](../biogenic_cut_e20/README.md) assumes both owners agree. The $62 in [spare_e20](../spare_e20/README.md) is the expected cost and the one to carry. It adds study money lost when an owner refuses (about $3), extra monitoring (about $3), a smaller stream, 0.10 instead of 0.13 Mt a year, over which to spread the equipment (about $5), and small pipe differences (about $1) [D, side calculation in this check]. The stream size is judged in both notes.
