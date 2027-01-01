# Test B1: is there a soda lake that makes the brine-to-sea route cheap?

> **Later findings (1 January 2027):** Lake Magadi now has a full expected cost: about $560 a net tonne at 1 Mt a year ($420-590 across brine cases), floor $38, with pipe, lift, treatment, overrun, interest, halts and refusals counted; the $30 here is a floor on favorable inputs ([Magadi note](../../magadi_e20/README.md)).

31 December 2026. AI desk work: about 25 minutes of web reading and one screening script. A second AI session then checked and corrected it (last section); nothing was measured and no expert reviewed it. Tags: [S] read in an opened source, [D] derived in [`soda_lakes.py`](soda_lakes.py), [A] assumed, [U] recalled or seen only in a search summary.

## Findings

1. **No candidate for the $9.7-11.8 case, and nothing near $5.** That case needs about 2.1 eq/L or more, 30 km from the sea and no arsenic treatment. The brines that strong in the screen (Magadi, Natron, Murumuri, the 1905 Owens Lake) are 270-1,150 km in a straight line from the sea [D].
2. **Cheapest large source on paper is Lake Magadi at $30 per net tonne** ($31-34 with published monitoring fees, $49 if arsenic must be treated, $52 with 500 m of lift) [D]. This is a floor on favorable inputs: 572 km of pipe [D from a 440 km straight line, A for the detour], no lift, no arsenic treatment, no compensation or permits, and a bulk-flow pipe price. With a pipe at an assumed $1-2 million per km it is $54-102 at 1 Mt/y [D on A]. No arsenic figure for the brine was found.
3. **Sustainable supply is tiny.** Magadi receives about 0.5 Mt/y of new dissolved solids [S], enough for at most **0.065 Mt CO2 a year** [D]. Going faster means mining the deposit (see Supply limits).
4. **Kill mark met on documented data.** The lakes with documented low arsenic (Ethiopian rift lakes, average 0.077 mg/L, maximum 0.405 [S]) are 610-630 km from the sea [D] and cost $420-680 [D]. Four waters lie within about 90 km (Dziani Dzaha, Werowrap, Wadi Natrun, Lake Abhe); **their arsenic is unmeasured or was not found**. Sampling them would not revive the route: the two cheapest hold only about 0.001-0.002 Mt CO2 in all, and the other two cost at least $60.
5. **Recommendation: set the soda-brine route aside** as a climate-scale option.

## How uptake is counted

Uptake per m3 = (0.847 - r) x alkalinity x 44.01 x 0.80, with r the dissolved carbon per equivalent, 0.847 the extra seawater carbon per equivalent at 18 C and 0.80 the share completed before water sinks (both from [`waters/carbonate`](../../waters/carbonate/README.md)). A brine already in balance with air has r of 0.57-0.72; this screen uses 0.65 [A], giving **6.9 kg CO2 per m3 per eq/L** [D].

Magadi's analysed brine is nearly all carbonate (101,000 mg/kg CO3 against about 1,000-1,900 HCO3 [S]), so r = 0.50, 52 kg/m3 and $18/t [D]. That counts CO2 the brine would also take up, slowly, where it lies, so it is not clearly additional. The same applies to the hybrids note's $8.3, which implies r of about 0.48 [D].

## Screen

Cost lines are the [hybrids note's](../../hybrids/README.md) best case: collection $0.03, water $0.02, outfall $0.02 per m3, pipe $0.1155 per m3 per 100 km, monitoring $2/t, overhead 10%, net factor 0.97 [A there]. The script reproduces its $8.3 and $34. "Treated" adds $0.50/m3. Pipe length is 1.3 x straight line [A]. No lift is charged. Where alkalinity was not found, "at most" is salinity / 53, as if every dissolved gram were soda [D]; the true cost is higher.

| Water | eq/L | Pipe km | $/t | Treated | As, mg/L | Status, use (mostly [U]) |
|---|---|---:|---:|---:|---|---|
| Werowrap, Australia | at most 1.06 [U] | 70 | 26 | 103 | not found | tiny crater lake; reserve |
| Magadi brine, Kenya | 4.3 [S->D] | 572 | 30 | 49 | not found | soda ash works on the lake [S]; flamingos |
| Owens 1905, USA | 2.1 | 348 | 39 | 78 | 97 | lake since drained |
| Dziani Dzaha, Mayotte | 0.27 [S->D] | 0.3 | 46 | 354 | not found | tiny crater lake; its authors ask for protection [S] |
| Natron brine, Tanzania | 2.45, or 2.15 in a second analysis [S] | 568 | 51 | 84 | not found | Ramsar site, only regular flamingo breeding site in East Africa [S, secondary] |
| Abhe, Djibouti/Ethiopia | at most 0.58 [S->D] | 118 | 61 | 201 | not found | pastoral and tourist use |
| Searles, USA | 0.9 | 282 | 74 | 165 | 290 [U] | brine mining |
| Texcoco groundwater, Mexico | 1.0 [U] | 325 | 75 | 157 | not found | former soda works; drained lake |
| Wadi Natrun, Egypt | 0.18 mean, 0.32 highest [S->D] | 99 | 96 at 0.32 | 352 | not found | salt works; 23 m below sea level [S] |
| Murumuri, Uganda | 3.0 [S->D] | 1,495 | 100 | 127 | not found | small crater lake |
| Bogoria, Kenya | 1.04 [S->D] | 732 | 146 | 225 | "high" [U] | Ramsar, World Heritage |
| Qiangtang lakes, Tibet | 1.0 [A] | 910 | 186 | 267 | 0.027 [U] | reserves; 4,400 m |
| Mono, USA | 0.33 [S->D] | 286 | 201 | 448 | 14.5 [S->D] | level protected by order |
| Abert, USA | 0.41 [S->D] | 434 | 230 | 430 | not found | important bird site; dries out |
| Chad natron depressions | 1.0 [A] | 1,300 | 259 | 341 | not found | local livelihood |
| Chitu / Abijata, Ethiopia | 0.40 / 0.36 [S->D] | 815 / 794 | 416 / 454 | 620 / 683 | 0.077 average | national park, soda ash ponds, salt for stock |
| Van, Turkey | 0.147 [S->D] | 425 | 626 | 1,182 | not found | fishery, protected area |
| Shala, Ethiopia | 0.24 [S->D] | 815 | 683 | 1,019 | 0.077 average | national park |
| Lonar, India | 0.075 [U] | 490 | 1,389 | 2,479 | not found | Ramsar, sanctuary |
| Turkana | 0.020 [S] | 1,065 | 10,627 | 14,715 | 0.76, doubtful [U] | fishery, drinking water, World Heritage |

pH, salinity, fluoride, volume, elevation and water balance are in [`lakes.csv`](lakes.csv). Straight-line distances were measured from map coordinates to a 1:50 million coastline [D], except Qiangtang, Chad, Murumuri [A] and Dziani Dzaha [U]. Most elevations are from memory [U]; Magadi (580 m), Van (1,648 m) and Wadi Natrun (-23 m) are sourced [S]. Lakes above sea level need no pumping in an ideal downhill line, but every metre of pipe still costs capital, and rift and mountain basins have ridges in the way.

**Strength needed** [D, at the screen's r of 0.65]: to reach $10, 1.7 eq/L at 10 km of pipe, 2.2 at 30 km, 3.9 at 100 km, 15.5 at 572 km. To reach $5, 4.2 eq/L on the shore itself and 4.9 at 10 km. For a brine that is still nearly all carbonate (r = 0.50) the $5 figures fall to 2.4 and 2.8. No such brine was found near a coast.

## Supply limits

A lake can give each year only what flows into it without shrinking its stock.

| Water | Sustainable Mt CO2/y | Stock, Mt CO2 |
|---|---:|---:|
| Magadi | 0.065 (new input); 0.05 after the soda company's share | about 390 (3 Gt Na2CO3 [S]) |
| Van | 0.05-0.19 | about 620 |
| Turkana | about 0.26 at most [A] | 28 |
| Abhe | about 0.02 [A] | not known |

**Mining the stock is possible for a time.** Taking 1 Mt CO2 a year from Magadi means removing 7.6 Mt of Na2CO3 a year, about 15 times the new input. The deposit would last about 390 years on paper [D]. Most of it is solid trona, so it must first be dissolved: about 1 m3/s of brine has to be made in a desert basin. It would strip the salt pan, displace the soda works and end the hot-spring lagoons' present chemistry. Pipe cost and permits, not the stock, then bind.

**This changes a sibling result.** The [Lake Van attempt](../../challenge/README.md) treated 133 m3/s as sustainable because that much *water* enters the lake. It is not, for two reasons. Evaporation (4.23 km3/y) already balances rain (1.73) and runoff (2.55) [S], so the draw is extra: the level would fall about 1.2 m in the first year, and half the volume would go in roughly 70 years if evaporation stayed the same [D]. And runoff brings alkalinity worth only 0.05-0.19 Mt CO2 a year, at 3 meq/L [A] to 10.7 meq/L (one stream's mean [S]). The draw removes 4.3 Mt a year by this note's accounting, or 6.7 by that note's. A draw that holds the alkalinity steady is about 2-6 m3/s [D].

## Arsenic and fluoride

The hybrids note set no numeric limit; it charged treatment because the Owens brine holds 97 mg/L. The US saltwater chronic criterion for arsenic is **36 µg/L** [S]. Dilution to keep calcium carbonate from precipitating is about 2,300-fold per eq/L [D from hybrids]. After it, Owens adds 20 µg/L and Mono 19 µg/L [D], under the criterion. So treatment is needed **only if a regulator limits the pipe's end or the total load**, not the diluted sea. That is not a free pass: Owens and Mono would discharge about 6.7 and 6.3 kg of arsenic per tonne of CO2 [D], thousands of tonnes a year at 1 Mt/y. We do not expect that to be permitted (judgment). No mixing-zone rule was read.

Fluoride is high in the East African brines: Magadi 1,640 and Natron 966 mg/kg, Ethiopian lakes 121 mg/L average [S]. Magadi diluted about 10,000-fold adds about 0.2 mg/L [D] to seawater's roughly 1.3 mg/L [U]. Boron is high at Magadi, Mono and Searles. No outfall limit for either was checked.

## Ecology and law

Natron, Bogoria, Nakuru, Turkana, Mono and the Ethiopian lakes carry protection or support flamingos, fisheries or livelihoods [U]. Draining a closed lake's alkalinity changes the chemistry its life depends on. Magadi has industry already, but a pipe would cross Kenya or Tanzania to the Indian Ocean. These can block a route whatever it costs.

## What was not covered

- Could not open: the main Lake Van chemistry and arsenic papers, the Turkana hydrology report, the Ethiopian arsenic paper (403), PubMed Central (bot check), a Tanzanian lakes paper (403).
- No usable data: Andean lakes, Coorong ephemeral lakes, Niuafo'ou and other coastal crater lakes, Kulunda. A [Eurasian review](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0202205) gives soda-type waters a mean salinity of 5 g/L [S], far too weak.
- Soda groundwaters that are mainly bicarbonate (r near 1) release CO2 at sea instead of taking it up [D].
- A literature survey cannot show that no unreported brine exists. The place to look, if anyone does, is a coast with a brine above 2 eq/L within 30 km; none was found.
- The 1979 study of Wadi Natrun (six lakes, over 300 g/L of salt, pH near 11 [U]) would not open. It is the most likely place for a stronger near-coast brine than this screen shows. At 99 km of pipe it would need 3.9 eq/L to reach $10 [D].

Reproduce with `python3 -B soda_lakes.py`. Sources: [`sources.csv`](sources.csv).

## Independent check (31 Dec 2026, second AI session)

**Method.** Reran the script (all four CSVs matched), recomputed the thresholds, reopened Eugster 1970, the Ethiopian arsenic paper and the Dekov paper, and opened new sources for Van, Wadi Natrun, Dziani Dzaha and 40 East African lakes ([dissertation table](https://phd.mater.uni-mate.hu/621/1/Azaria_Dissertation_doi.pdf), a secondary compilation). Distances replace the remembered ones.

**Held.** Uptake of 6.9 kg/m3 per eq/L, with the brine's own carbon subtracted; pipe cost as in the hybrids note; 4.9 eq/L at 10 km (at r = 0.65); Magadi and Natron strength; 0.5 Mt/y new input, 1.5 Mt/y gross; low Ethiopian arsenic; the kill.

**Corrected.**

| Item | Old | New |
|---|---|---|
| Magadi, straight line to sea | 350 km | 440 km |
| Magadi cost; treated; 500 m lift | $25; 44; 47 | $30; 49; 52 |
| Natron, distance; cost | 300 km; $37 | 437 km; $51 |
| Chitu / Abijata strength | at most 1.21 / 0.99 | 0.40 / 0.36 eq/L |
| Low-arsenic Ethiopian lakes | $130-720 | $420-680 |
| Shala strength | "at most" 0.22 | 0.24 (the bound was wrong) |
| Wadi Natrun | at most 0.53 eq/L, $70 | 0.32 at best, $96 |
| Abhe distance; cost | 110 km; $69 | 91 km; $61 |
| Van strength; inflow used for alkalinity | 0.153; 4.2 km3/y | 0.147; 2.55 km3/y (rain carries almost none) |
| Van sustainable | 0.09-0.18 | 0.05-0.19 Mt/y |

**Missed waters.** Coordinates of every place linked from Wikipedia's soda lake page were measured against the coast. Those within 100 km were Satonda, Pantelleria, two Hawaiian islands, an English freshwater lake and Wadi Natrun. The first is a sea-linked crater lake [U] and Pantelleria's lake is alkaline with no strength found. Dziani Dzaha was added: on the shore, but 0.27 eq/L and about 0.001 Mt of CO2. Uganda's crater lakes (up to 3.0 eq/L) are strong but about 1,150 km inland. Searches on the Red Sea and Gulf of Aden, Patagonia, Baja California, Oman, Namibia and Kamchatka returned no strong coastal brine; Mexican and Central American crater lakes were barely covered. These were short searches, not proof of absence.

**Arsenic.** Still no value for Magadi, Natron, Abhe or Van. Magadi's older lake sediments hold [up to 200 mg/kg](https://par.nsf.gov/servlets/purl/10539382) [S], a warning sign. Treat $49, not $30, as the prudent figure.

**Verdict: kill (set aside).** The mark, no low-arsenic lake near the sea, is met on documented data. Near-coast waters with unknown arsenic fail on strength or stock anyway.

**For the maintainers of the hybrids and challenge notes.** *Hybrids:* label the $9.7-11.8 case, and the $8.3 and $4.4 behind it, "no known site: the 2026 survey found no brine of 2 eq/L within 30 km of a sea". At r = 0.65 the same case costs $11.8-13.9. Magadi is 440 km from the sea in a straight line, not 420 km by pipe. *Challenge:* 133 m3/s from Lake Van is not a sustained flow. Evaporation already uses that water, and river alkalinity supports only 0.05-0.19 Mt CO2 a year, or 2-6 m3/s. The $6.7 case mines the lake, as the $3.9 case does.

**Could not open.** Reimer 2008 (Lake Van; 403), Imhoff 1979 (Wadi Natrun; 403), the Ramsar record (unavailable), BirdLife (429), the Dziani Dzaha paper on PubMed Central (bot check). Natron's status therefore rests on Wikipedia. The Magadi concession terms and current output were not verified; Eugster says the company took about 25% of the new input in 1970 [S].
