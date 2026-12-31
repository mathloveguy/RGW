# Waste lime left as a slurry in shallow open pools

31 December 2026. **AI desk work, checked by a second AI session (end of file). No measurement of ours, no expert review.** Tags: [S] source opened here, [N] sibling note, [D] derived in [`pools.py`](pools.py), [A] assumed, [U] search excerpt or recalled. Dollars per net tonne of CO2; storage class A (calcite).

## Findings

1. **No defensible case is at or below $10. The earlier $2.7-6 should be withdrawn.** All [D on A], 5,000 ha ([`cases.csv`](cases.csv)); humid / dry:

| $/net t | Unlined | Lined |
|---|---:|---:|
| Documented (uptake of a flat wetland) | 1,749 / 3,328 (published earthworks) | 14,200 / 15,800 (published lined price) |
| Central (53 t/ha/y) | 124 / 268 ($1/m2) | **398 / 542** (cheapest lined, $12.1) |
| Favorable (117 t/ha/y) | **13 / 22** ($0.5/m2); 41 / 49 (published $3.6) | 113 / 122 (cheapest lined); 166 / 175 (published sheet); 52 humid ($5, unsupported) |

2. **Free pumping is real but worth about $0.05.** The cost is in the wide shallow surface.
3. **The water surface limits uptake.** Flat clean lime water: 110-172 t/ha/y by theory over 10-30 C and light to strong wind; 117 is the 15 C light-wind value, not an upper bound. $10 needs 163 (at $0.5 earthworks) and $5 needs 511.
4. **China's waste-storage standard requires a composite liner for this class.** A published formula gives $18/m2 for a pond with the plastic sheet but no clay: $166 favorable.
5. **Figures under $10 are paper only.** $9.5 if a warm-weather, saline, calcite-free pond rate (174) is taken as the yearly mean, unlined, at $0.5 earthworks. $4.96 at 25,000 ha with others paying for ponds, pipes and upkeep: **PAPER CASE**, leaving out earthworks, liner, pipes, upkeep, permits, overflow, freezing, wildlife protection, a site and about 7 Mt of lime a year.

## 1. How the waste arises

- **Wet process:** about 25 t of slurry per tonne of PVC ([2010 ministry plan](http://www.mercury.org.cn/jlyx/zlxz/202202/P020220218588679778902.pdf)), about 6% solids [S, D]; 7-17% in a [DuPont thesis](https://vtechworks.lib.vt.edu/items/f511261a-acaa-4fc6-a46d-418b6e2546c6/full). It is commonly pumped to lagoons and reaches 35-55% water there ([patent](https://patents.google.com/patent/US6310129B1/en)) [S].
- **Dry process:** a powder, no slurry. It was 20% of the industry in the 2010 plan [S]; today's share was not found.
- **Existing ponds:** one [California plant](https://www.waterboards.ca.gov/rwqcb7/board_decisions/adopted_orders/orders/1979/79_25.pdf) used earthen basins, about 130 t CO2 a year [S 1979, D on A].
- **Tonnes verified: none.** The largest located unused flow, 0.56 Mt a year landfilled in Wuhai, includes ash and is not shown to be slurry [N]: at most 0.22 Mt CO2 a year [D].

## 2. Uptake

| Evidence | t CO2/ha/y |
|---|---:|
| Film theory, flat lime water, 10 / 15 / 25 / 30 C, light wind | 110 / 118 / 132 / 139 [D, constants recalled] |
| Same, no resistance in the air | 128 / 141 / 162 / 172 [D] |
| One-acre pond, pH 12.3-12.6, 15-27 C, salty, no lime ([DOE project](https://www.osti.gov/biblio/2440137)) | 120-281, middle 174 [S, read off a scattered chart] |
| Cascading steel-slag stream, median ([Mayes 2018](https://eprints.whiterose.ac.uk/132184/1/Mayesetal%202018%20EST%20-%20Atmospheric%20CO2%20sequestration%20in%20iron%20and%20steel%20slag%20%281%29.pdf), Table 1) | 236; range about 13-416 [S, D] |
| Flat wetland below the same slag, weaker water | 6-8 [N, S] |
| Stirred lime-slurry pool | **none found** |

The favorable case takes 117. The central case multiplies by 0.75 for cold and 0.6 for the calcite skin [A]; no measurement of the skin's effect was found. 

**Wind and stirring cannot lift it much.** The reaction with hydroxide is slower than the water-side mixing, so flux does not depend on stirring; the DOE ponds showed this [S]. Wind removes at most the air-side resistance, about 19% [D]. More surface is needed. Cascades cost $42-96 per tonne in capital [N]. Sprays of 0.2-1 mm drops would need roughly 4,000-14,000 kWh per tonne, $200-680 in power [D on A]; dissolved lime is too dilute for this.

**The bed.** In still water about 2 mm of settled calcite can throttle uptake within a month (about 48 t/ha in year one if untouched), so raking or thin feeding is needed [D]. 10 cm of settled lime takes 1.7 years to convert favorably, 3.8 centrally [D].

## 3. Water and cost lines

Wuhai has 3,025 mm of evaporation and 161 mm of rain [N]: a net loss near 2 m a year, **167 m3 per tonne favorable, 371 central** [D, pan factor 0.7 A]. Make-up costs $8 at $0.05/m3 and $133 at $0.30 [prices A]; supply was not established. A humid site has pH-12 storm overflow instead, not priced.

| $ per net tonne, 5,000 ha, humid [D] | Favorable | Central |
|---|---:|---:|
| Earthworks and liner ($0.5 / $12.1 per m2) | 3.5 | 205 |
| Slurry pipes; upkeep | 2.1; 0.7 | 16; 59 |
| Land; pumping | 0.4; 0.05 | 9; 0.2 |
| Crust breaking; closure cover | 1.4; 0.7 | 25; 17 |
| Staff and sampling; registry fee | 2.0; 1.5 | 13; 2.7 |
| Overhead | 1.1 | 52 |
| **Total** (net factor 0.92 / 0.84) | **13.4** | **398** |

- **Pond price:** $100,000-200,000 an acre with liner and monitoring ([WaterWorld 2004](https://www.waterworld.com/municipal/drinking-water/article/16192584/research-program-to-examine-inland-desalination-technologies)), $52/m2 or more today [S, D]. The favorable $0.5 rests on an undated fish-pond price [U].
- **Rule:** China's [GB 18599-2020](https://www.mee.gov.cn/ywgz/fgbz/bz/bzwb/gthw/gtfwwrkzbz/202012/W020250717557824114044.pdf) puts waste with leachate outside pH 6-9 in Class II: 1.5 mm plastic sheet over 0.75 m of compacted clay, leak monitoring, layered cover [S]. One unlined store was ordered removed [N].
- **Baseline:** 5, 12 and 25% deducted for carbonation in an ordinary deep pond. Lime diverted from cement or desulfurization loses an equal avoided emission [N]; none is charged.
- **Free-handling ruling:** pumping to the plant's edge is admitted; pipes, added area, raking, cover and monitoring are not. Sparing a *future* 3 m pond would lower favorable to $10.9, or $31 with a $5 liner [D on A].

The earlier $2.7 omitted the published fee, air-side resistance, real earthworks, pipes, crust breaking, land, cover and staff: charging them in turn gives $13.4 (bridge rows in `cases.csv`), still without liner or water.

## Against thin lime on open ground

[Thin lime](../replication/reconcile_lime/README.md) is $14.5 humid and $19.9 dry favorable at 5,000 ha ($12.7 / $17.5 at 25,000). Pools at $0.5 earthworks look like a tie or slightly lower (13.4 humid). At the published $3.6 they are $41, and at the located 0.22 Mt ceiling $16.6 even at $0.5. **Thin lime stays the lower paper case:** it does not rest on an unsupported pond price or need a wet store that the Chinese standard would require to be lined.

## Deciding measurement

One year of CO2 uptake per square metre of fresh slurry beside a wet plant: lined 100 m2 pools (still, raked, thin daily feed) and a deep control, carbonate by core, water balance, temperature. About $100,000-200,000 [A]. Below a yearly 163 t/ha (45 g/m2/day), $10 is out of reach even unlined; $5 is already out of reach on flat water. **Not worth buying for the $5 question.**

## Sentence for the summary

> "Keeping waste lime as a slurry in shallow pools does not rescue the $5 target: the free pumping is worth cents and the flat water surface limits uptake. An AI desk model gives about $13-41 per net tonne humid with every input favorable and no liner, $110-170 with one (more in a dry climate), and $400 (humid) to $540 (dry) centrally with one. Figures below $10 are paper only, and the earlier $2.7-6 is withdrawn."

## Limits

Pond, pipe and water prices are not quotes. The favorable case stacks good assumptions. The one paper on acetylene-waste pools (Morales-Flórez 2011) could not be opened. Other failures are in [`sources.csv`](sources.csv).

## Independent check (31 Dec 2026, second AI session)

- **Reproduced:** both CSVs byte for byte before edits; ledger header matches.
- **Confirmed:** the standard's text [S] (covering a treatment pool is a reading, not a ruling); 117 at 15 C; $5 out of reach on flat water; the handling ruling and baseline as applied; the 1.5 fee at 0.54 Mt a year.
- **Corrected:** "117 is the limit" to 110-172 by theory, up to 280 in noisy pond points; "approaching 10 g C" to points of 9-21; favorable "13" to 13-35 by earthworks price; liner $5 ($52) to a published $15 sheet ($138); PAPER CASE wording in ledger rows at or below $5.
- **Is $13 the floor?** No. It omits overflow, freezing, permits, a site and lost cement use; its 0.54 Mt exceeds the 0.22 Mt ceiling (there $16.6); and its $0.5 earthworks is below a [published formula](https://www.twdb.texas.gov/publications/reports/contracted_reports/doc/2005483027_evapponds.pdf) ($3 unlined, $15 with sheet; 10-100 acres; price factor assumed).
- **Baseline** may be generous: a stockpile exposed for centuries carbonates more.
- **Not checked:** the ministry plan, patent, thesis, California order, WaterWorld price; recalled reaction constants.
- **Script update, 31 Dec 2026:** both CSVs reproduce byte for byte; inputs equal the old ones x1.53, x2.02, x2.12; one case added; low ends, paper cases and thresholds unchanged; ledger header and PAPER CASE rows hold. The older figures above in this section are pre-update. Corrected the summary sentence (lined was $50-170, resting on the unsupported $5 liner at its low end; central mixed humid and dry).


## Later finding: dollar basis (31 Dec 2026)

**Update, same day:** the script and CSVs were then changed to these inputs, so the body above and the ledger now carry the 2025-dollar figures; the "Independent check" section still quotes the old ones.

An AI check, not expert review. The figures first published here mixed dollar years. They were restated with the plant-cost and general price indices of the [basis note](../basis/README.md).

| Input | Dollar year | In the first script | Now |
|---|---|---|---|
| Cheapest lined pond, $7.91/m2; full liner, $28.17 | 2014 (the slides' cost tables say 2014$; the pond line itself is undated) [S, A] | **not restated** | x1.53 [D]: $12.1, $43.0 |
| Published earthworks and sheet formula, $2.98 and $14.89 | 2005, from a 2006 source with no stated price year [A] | consumer index, x1.65 | plant index, x2.02 [D]: $3.64, $18.19 |
| Published lined price, $42 | 2004 [S] | consumer index, x1.70 | plant index, x2.12 [D]: $52 |
| Favorable earthworks, $0.5 | **undated** [U] | taken as current | unchanged; sensitivity below |
| Slurry pipes, central $0.92 | 2014 Australian prices [N] | already restated, x1.37 | unchanged |
| Field passes; registry fee | 2025 farm surveys; current fee list [N] | current | unchanged |
| Other: $1 and $5 pond prices, low pipe price, land, water, power, cover, staff | study assumptions [A] | read as 2025 | unchanged |

| $/net t, humid / dry [D on A] | First figures | 2025 dollars |
|---|---:|---:|
| Favorable, unlined ($0.5 to published earthworks) | 13-35 / 22-44 | **13-41 / 22-49** |
| Favorable, lined, humid (cheapest pond to published sheet) | 77-138 | **113-166** |
| Favorable, lined, dry (same range) | 86-147 | **122-175** |
| Central ($1 unlined to cheapest lined) | 124-295 / 268-439 | **124-398 / 268-542** |
| Documented, unlined | 1,580 / 3,159 | **1,749 / 3,328** |
| Paper cases (high uptake; ponds and pipes free) | 9.5; 4.96 | 9.5; 4.96 |
| Uptake needed for $10 / $5, t/ha/y | 163 / 511 | 163 / 511 |

**If the undated $0.5 is also a 2005 price** (about $1.0 today) [A], favorable unlined starts at $18 humid and $27 dry, the $9.5 paper case becomes $12.5, and $10 / $5 need 229 / 749 t/ha/y. At the published earthworks price, $10 needs 600 (506 before).

**Meaning:** $5 stays out of reach on flat water (110-172 t/ha/y); $10 stays just conceivable only if $0.5 is a current price, and is out of reach on flat water if it is an old one. With the general index for ponds as well, the figures are 13-34 and 22-43 unlined, 101-132 lined and 361 / 505 central lined [D].

Checked by a second AI session (31 Dec 2026): confirmed. All restated figures recomputed in a scratch copy with the same factors; nothing changed. Addition: dry lined favorable is 122-175 (cheapest pond to published sheet).

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Idle waste lime searched.** Three desk searches (68 candidates, 21 countries; corrected 1 January 2027 from two searches, 50 candidates, 17 countries) found no documented stock that is both idle and reactive, and no site at or below an expected $100; waste-lime heaps remain a paper case. This does not prove none exists ([idle-lime search](../idle_lime_e20/README.md)).
