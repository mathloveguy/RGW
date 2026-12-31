# Can thinner, longer-exposed tailings layers remove CO2 for $5 a tonne?

AI desk study, 31 December 2026, 2025 USD per net tonne of additional CO2. No measurement and no expert review.
Tags: [S] read in an opened source, [D] derived in `deposition.py`, [A] assumed, [U] unverified.
This costs the third candidate listed in the [minerals note](../README.md).

## Findings

1. **No scheme passes $5 in any case I modeled at a single mine.** The closest is thin lifts at a mine with 5% brucite, all inputs favorable, including free water: $4.0 before monitoring and $8.7 with it [D]. At Mount Keith's 2.5% [U] the same case is $5.7 and $11.6 [D]. My central case there is about $170 before monitoring.
2. **The money available is tiny per tonne of tailings.** If every gram of 2.5% brucite reacted, $5 per tonne of CO2 would be worth $0.094 per tonne of tailings, or $0.075 if the product is hydromagnesite [D]. My central case gains about 11,000 t CO2 a year at Mount Keith, so the whole budget is about $53,000 a year, or $0.005 per tonne of tailings [D].
3. **Thinner lifts help less than expected.** Uptake grows roughly with the square root of the number of lifts. Each new slurry layer also shuts out air until it drains. Doubling lifts from 3 to 6 a year raises uptake from 2.4 to about 3.1 kg/m2/y [D].
4. **Extra area fails on capital.** Crawford's planned facility works out at about $7.7/m2 [D from S]. The [minerals note](../README.md) allows $0.16/m2 at this uptake.
5. **The added uptake needed is about 4.6 kg/m2/y** on top of today's 2.4. That assumes the cheapest practice cost and optimistic monitoring pooled over 1 Mt/y with a $0.05 registry fee. With a published fee it is 6.3 (Puro) or 17.6 (Isometric, above the 10.1 that the brucite allows) [D]. The most favorable model case at 2.5% brucite gives 3.3 [D].

Demonstrated supply at $5 or less: 0.

## Results

Cost before monitoring / with monitoring for one site, $ per net tonne [D]. "Used" is the share of the year's brucite carbonated, including what already happens. The generic mine places 10 Mt/y at Mount Keith's loading per m2.

| Site and scheme | Low case | Central | High |
|---|---|---|---|
| **Mount Keith, 2.5%** (11 Mt/y, 16.6 km2) | | | |
| A. More frequent thin lifts, same area | 5.7 / 11.6 (+55 kt/y, 46% used) | 167 / 222 (+11 kt/y, 24%) | over 1,000 (+1 kt/y) |
| B. Double the area | 37 / 45 (+40 kt/y) | 289 / 307 (+39 kt/y) | 664 / 686 |
| C. A plus one harrow pass per lift | 23 / 27 (+83 kt/y, 59%) | 117 / 145 (+24 kt/y) | over 1,000 |
| **Generic mine, scheme A** | | | |
| 1% brucite | 9.0 / 18.7 | 264 / 358 | over 1,000 |
| 2.5% | 5.7 / 12.1 | 167 / 227 | over 1,000 |
| 5% | 4.0 / 8.7 | 118 / 162 | over 1,000 |

`schemes.csv` holds schemes B and C for the generic mine. None is below $16 before monitoring.

**Binding constraints.** A: gas diffusion and the thinnest layer that can be placed, set against a cost paid on every tonne of tailings. B: capital per m2. C: uptake gained per pass; the harrow pass alone costs $57 (low) to $79 (central) per tonne, in line with the $31-73 the minerals note finds for tilling at Mount Keith.

**Pooled monitoring gives no pass at published registry prices.** At the [monitoring note's](../../mrv/README.md) 1 Mt/y floor, which assumes a $0.05 fee, the favorable 5% case would be $4.9. With the Puro fee it is $5.9 and with Isometric's $7.9 [D from S]. Even the $4.9 needs every item below at once, and about 14 such mines:

- 5% brucite, against a reserve average of 1.6% at Crawford [S];
- layers 2.5 cm thick placed about 18 times a year;
- only two lifts a year today;
- added cost no more than Crawford's "TMF Operation" line (excludes earthworks and water treatment);
- no extra water use.

Of 135 input combinations at 5% brucite, 2 are at or below $5 before monitoring and 1 after pooled monitoring. At 1% and 2.5%, none is [D]. These counts use the $0.05 fee. These are counts of assumed ranges, not probabilities.

## Physics of one lift

The time to absorb `m` kg/m2 is `t = m/J0 + m^2/k2`. The first term is surface resistance on fresh material. The second is a diffusion front moving into the layer.

| Input | Value | Basis |
|---|---|---|
| Effective diffusivity | 2.6, 1.0 and 0.26 x 10^-6 m2/s at 20, 40 and 60% saturation; 0.026 at 80% | Millington-Quirk formula, porosity 0.45 [D/A] |
| Fresh-surface uptake J0 | 3.5 / 8 / 19 kg/m2/y | Baptiste initial and aeration-model values [S, [Gazzetti](https://papers.acg.uwa.edu.au/d/2315_094_Gazzetti/094_Gazzetti.pdf)]; 8 is [A] |
| Lab check on J0 | 2.9 kg/m2/y for 10% brucite in sand at 14% saturation | [S, [Stubbs 2021](https://goldschmidtabstracts.info/2021/4858.pdf)] |
| Days each new lift stays too wet | 3 / 5 / 7 | [A] |
| Lifts per year today | 2 / 3 / 4.4 | [A]; no Mount Keith record was opened |

**Calibration.** The model is fitted to the measured 2.4 kg/m2/y, so matching it proves nothing. The test is whether the fitted diffusivity is plausible. The low and central cases need 2.5 and 2.2 x 10^-6 m2/s, which means tailings at only 20-25% saturation. The high case needs 4.2 x 10^-6, drier than the formula supports, so I trust it least.

Two independent facts fit the picture:

- 2.4 kg/m2/y equals about 8.5 cm of fully reacted tailings a year, out of 44 cm deposited [D].
- A UBC abstract says that in some facilities [only the top 1-2 cm reacts before burial](https://goldschmidtabstracts.info/2020/2661.pdf) [S].

King City (1.0-1.3 kg/m2/y) is an old surface with no fresh layers, so I did not fit to it.

**Wetness.** At 80% saturation a lift takes up only about 0.1 kg/m2 in 120 days [D]. Column work with 10% CO2 suggests a [target of about 20-60% saturation, and shows crusts stopping the reaction early](https://agu.confex.com/agu/fm14/webprogram/Paper27486.html) [S]. The model leaves out that crusting, so it is optimistic.

**Area for deeper use of the brucite** (central physics) [D]:

| Brucite reacted | Total area | Extra | Cost of the extra area |
|---|---|---|---|
| 19% (today) | 16.6 km2 | | |
| 50% | 52 km2 | 36 km2 | $380/t; $49/t even at $1/m2 |
| 90% | 148 km2 | 132 km2 | $612/t; $80/t at $1/m2 |

## What tailings practice allows

- **Cycling is normal.** [Rotating discharge and drying between zones is common](https://tailings.info/disposal/deposition.htm) [S]. Some mines may already do much of scheme A.
- **I found no layer design thinner than about 13 cm.** A sheet-flow model for hypothetical mines gives [4-5 sectors, about 2 days on and 5 off](https://papers.acg.uwa.edu.au/d/2052_30_Gonzalez/30_Gonzalez.pdf), with a flowing sheet 7-8 cm deep [S]. That is slurry depth, not deposit: its maximum rate of rise implies 13-18 cm per cycle [D]. Other work uses [20 and 50 cm](https://papers.acg.uwa.edu.au/d/1063_25_Simms/25_Simms.pdf) [S] and calls 30-35 cm "quite thin", adding that ["controlling lift thickness is not trivial"](https://papers.acg.uwa.edu.au/d/1504_04_Mizani/04_Mizani.pdf) [S]. Neither the 7.5 cm central nor the 2.5 cm low case is supported by a source I opened. Thin-layer deposition also steepens the beach, which changes dam and storage geometry; not costed.
- **Few discharge points.** Mount Keith was designed with nine risers inside a ring about 4.6 km across [U, search excerpt; the regulator's page would not open]. An even thin sheet over 16.6 km2 would need many more.
- **Dam safety.** Crawford's waste impoundments are designed for a rise of [2.5-5 m a year](https://minedocs.com/25/Crawford-FS-10012023.pdf) at most [S]. Mount Keith rises about 0.44 m a year [D], so rate of rise is unlikely to be the limit.

## Cost inputs

| Item | 2025 $ | Source |
|---|---|---|
| Added deposition effort, low | 0.024 per t tailings | Equal to Crawford's "TMF Operation" line, C$19M over 624 Mt; earthworks opex of C$23M is a separate line [S, Table 21-22; D] |
| High | 0.33 per t | Copper mine: [cell deposition against central thickened discharge](https://papers.acg.uwa.edu.au/d/702_28_Scola/28_Scola.pdf) [S, Table 11: a merged cell of US$19.3M/y for TMF plus earthmoving, confirmed on the page image; may include water-return work; D] |
| Central | 0.09 per t | Geometric mean of the two [A] |
| Extra make-up water | 0 / 0.05 / 0.18 m3 per t at $0.93/m3 | Volumes [A]; price [S, same paper, $0.60 in 2007] |
| Added area | 1 / 7.7 / 15 per m2 | Central: C$220M over 2,300 ha at Crawford [S; D]; others [A] |
| Harrowing | 46.5 per ha, times 1 / 2 / 3 | [Minerals note](../README.md); multiplier [A] |
| Overhead; net factor | 15%; 0.98 / 0.97 / 0.93 | [A] |

**Switching disposal method for CO2 alone fails.** From the same copper-mine study, thickened tailings cost $0.16 more per tonne than conventional, paste $0.40, and filtered $1.27-1.46 [D from S]. The $5 budget at 2.5% brucite is $0.094 at most. Where a mine switches to save water, the switch pays for itself, but the CO2 is then not clearly additional.

**Water is not obviously free.** More deposition events wet more surface. At 10 mm of evaporation per extra event [A], the favorable case would lose 0.24 m3/t, not zero. With 0.05 or 0.18 m3/t its cost before monitoring rises from $4.0 to $12 or $31 at 5% brucite, and from $5.7 to $16 or $44 at 2.5% [D]. A 2.5 cm lift may also dry out and stop reacting within days; the model does not include that.

**Monitoring columns are low.** "One site" and "pooled" use fees of $0.05 or $0.23; the [monitoring note](../../mrv/README.md) finds published durable-registry fees of about $1-3 per tonne at 1 Mt/y and more at smaller size.

**Buried layers.** The model gives them no uptake. That is a reasonable limit: CO2 entering from above is used by the first unreacted brucite it meets, and today one central-case lift reacts about 3 cm of its 15 cm [D].

**How much rests on assumption?** Most of it. Only the 2.4 rate, the ends of the practice-cost range, the central area cost and the water price are measured or published. Changing one at a time moves scheme A's central $167 to:

| Change | $/t before monitoring |
|---|---|
| Cheapest practice and no extra water | 30 |
| 2.5 cm lifts | 76 |
| 2 or 4.4 lifts a year today | 98 or 413 |
| J0 of 19 or 3.5 | 135 or 463 |

## World supply

I could not document a single operating mine with both a measured brucite grade and a tailings tonnage.

| Mine | Tailings, Mt/y | Brucite | Status |
|---|---|---|---|
| Mount Keith | 11 | 2.5% [U] | Nickel West suspension announced July 2024, review by February 2027 [S, [WA government](https://www.wa.gov.au/government/media-statements/Cook-Labor-Government/Statement-on-BHP-Nickel-West-20240711)]; that Mount Keith is included, and still idle, is [U] |
| Crawford | about 36 in the surface phase [D from S] | 1.61% in reserves [S] | Not built as of the 2023 study; 2026 status not checked. Plans to react brucite with concentrated CO2 first [S] |
| Baptiste | [39-59](https://minedocs.com/25/Baptiste-PFS-10182023.pdf) [S] | 0.6-12.6% [U] | Not built |
| Dumont | 15 [U] | not found | Not built |
| Chrysotile mines | perhaps 24-60 from [1.2 Mt/y of fiber](https://pubs.usgs.gov/periodicals/mcs2025/mcs2025-asbestos.pdf) [S; yield A] | not found | Operating, mainly Russia and Kazakhstan |

The four nickel projects total about 121 Mt/y. Scheme A would add about 0.12 Mt CO2 a year there in the central case and 0.6 Mt in the favorable one. Reacting every gram at 2.5% brucite would give 2.3 Mt, or 1.8 Mt as hydromagnesite [D]. These totals apply the 2.5% result to every project, above Crawford's 1.61%, and use Baptiste's upper tonnage.

## The one measurement that would settle it

- **Where:** an operating facility with at least 2.5% brucite.
- **Plots:** nine of 50 m x 50 m, fed from the normal tailings line. Three follow present practice, three get lifts of about 7-8 cm, and three get the thinnest lift the crew can place evenly.
- **How long:** 12 months, with the same total tonnage on every plot.
- **Measure:** total inorganic carbon and brucite through the full depth deposited, with carbon isotopes to confirm an air source; weekly flux-chamber readings; saturation at 1, 3, 5 and 10 cm; lift thickness; crew hours, pipe moves and water returned.
- **Pass mark:** at least 4.6 kg CO2/m2/y more than present practice (about 7 kg/t more carbonate), for no more than $0.024 per tonne of tailings in added cost. The pass mark rises to 6.3 or more at published registry fees.
- **Stop mark:** below 2 kg/m2/y extra, drop the idea.

A cheaper first step is to core an existing facility and count lifts per year and carbonate per lift.

## Limits

- One measured rate anchors everything, and its original paper (Wilson 2014) could not be opened. Neither could the full Harrison 2013 and 2015 papers (only the 2013 [abstract](https://doi.org/10.1021/es3012854) was read), Stubbs 2022 or the Australian tailings handbook. I did not open the global tailings standard.
- Capacity assumes one CO2 per magnesium. Hydromagnesite, the mineral reported at Mount Keith [U], holds a fifth less.
- Practice cost is charged per tonne of tailings, whatever the number of lifts. That flatters the low case, which needs nearly nine times as many.
- Closure, dust and asbestos control are excluded. All would raise the cost.

Reproduce with `python3 deposition.py`, which rewrites `schemes.csv`, `ledger.csv` and `sources.csv`.

## Independent check (31 Dec 2026, second AI session)

AI review by a different model, not expert review.

**Held**

- The script regenerated all three CSVs unchanged.
- Recomputed by hand: $0.094 per tonne (one CO2 per Mg), $0.024 practice line, uptake 2.4 to 3.06 at 6 lifts, 4.6 kg/m2/y pass mark, the $380 area cost and 121 Mt/y.
- Scola Table 11: the cell reads 19.3, merged across "TMF" and "Earthmoving equipment"; with 5.9 for the other four rows it sums to 25.2. The author's reading is right.
- Crawford: C$19M over 624 Mt is not a unit error. It is one narrow line.
- Gazzetti rates, Stubbs 2021 and the 1-2 cm abstract match. Only uptake above today's is counted.
- No mine or scheme passes $5.

**Corrected**

- Pooled favorable 5% case "$4.9, the only route to a pass" -> $5.9 (Puro) or $7.9 (Isometric): the $0.05 fee is offered by neither registry. **This removes the one conditional pass.**
- "Layers rarely thinner than 7-8 cm" -> 7-8 cm is flowing-slurry depth; the same table implies 13-18 cm per cycle.
- "Crawford's whole facility operating line" -> "TMF Operation" line only.
- Added the water sensitivity ($4.0 -> $12-31), the hydromagnesite budget ($0.075) and notes on drying, beach slope and buried layers.
- Mount Keith status: search excerpt -> Nickel West announcement opened; Mount Keith itself still [U].

**Could not check**

- Wilson 2014 (403), full Harrison 2013 and 2015 (bot check), BHP's release (403), so the 2.5% grade and Mount Keith's deposition record stay [U].
- Not retried after the author's failures: Stubbs 2022, the EPA report, the Australian handbook.
- Baptiste, Simms, Mizani, USGS and tailings.info figures were not reopened.
- No tailings evidence folder existed under `routes/evidence/` at the time of this check.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Rebuilt at higher figures.** Thinner lifts cost over $1,000 documented, about $350 central (220-865) and $33 at best (26-66) ([tailings rebuild](../../replication/tailings/README.md)). The $11.6 at Mount Keith and the $8.7-9.0 generic cases are withdrawn. The mine is idle, the gain is modeled, and the registry fee alone exceeds $5 at one mine.
- **Wilson's model.** The rebuild read it second-hand, in slides. They put today's reacted share at about 55 %, not 24 %, so halving the deposition rate raises uptake about 1.45 times, by 18,000 t a year (at most 33,000). Doubling the area then costs $240-750, which brackets the $307 here. The two reacted shares still conflict, because they imply different brucite grades.
- **Harrow pass.** $46.5 per hectare is a farm rate; a low-ground-pressure dozer is about $185-230, with width and speed assumed ([tailings](../../evidence/tailings/README.md)). With that in place of the farm rate and its multiplier, scheme C at Mount Keith goes from $23 to $80-99 (low) and from $117 to $161-183 (central) before monitoring (scratch copy of `deposition.py`) [D]. Scheme A, the closest approach, does not use it.
- **Conflict on area, narrowed (see the rebuild bullet above).** [Tailings](../../evidence/tailings/README.md) quotes, second-hand, a Wilson 2014 model in which over 80 % of Mount Keith's brucite carbonates if deposition falls from 50 to 25 cm a year. Scheme B here doubles the area and reaches 38 %. If Wilson is right, scheme B's uptake is too low. Its cost would fall but, at $289 central, not to $5.
- **Site facts.** Mount Keith is on care and maintenance since 2024, now read in an opened source. Its brucite is 1.0-2.5 % ([sink](../../enrich/sink/README.md)), so the 2.5 % rows are the top of the range.
- (1 Jan 2027 session) **Disputed line above.** 'If Wilson is right, scheme B's uptake is too low' does not hold in tonnes: Wilson's model, from a 55 % reacted share, adds about 18,000 t a year (at most 33,000), or 1.45 times, while scheme B adds 39,279 t, or 2.0 times. So B's gain would be too high and its cost too low: about $429-747 if 80 % reacts and $242-419 if all does, against $289. The 38 % and 'over 80 %' differ because the assumed brucite grades differ (2.5 % against about 1.1 %) ([tailings rebuild](../../replication/tailings/README.md), check.csv).
