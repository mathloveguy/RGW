# Organic waste slurry pumped underground: what it costs

31 December 2026. AI desk work: nothing was measured and no expert reviewed it. A second AI session [checked and corrected it](#independent-check-1-jan-2027-second-ai-session). 2025 US dollars per net tonne of CO2; no credit sales or tipping fees. Tags: [S] read in an opened source, [N] sibling note, [D] derived in [`slurry_e20.py`](slurry_e20.py), [A] assumed, [U] search summary only.

## Findings

1. **This route does not reach an expected $20 or $50.** With storage counted only if it is shown to last 1,000 years, it expects **$840** at the Kansas project, **$1,120** at Los Angeles today and **$699** at the enlarged Los Angeles size, which has not been reached. If any storage class is counted: **$420, $786 and $490** [D].
2. **Even with storage accepted, the central cost is $291 (Kansas), $664 (Los Angeles today) and $396 (Los Angeles enlarged).** The most favorable inputs give $97, $306 and $198.
3. **A hypothetical 1 Mt a year paper case expects $333** (central $125 and best $39 with storage accepted). No such site exists.
4. **Storage class ruling: unproven.** It is not shown to be class A.
5. **The earlier $21.5-37 paper case does not hold.** It used the cost of salt-water wells, which take liquid, not thick solids. Services that take solids charged about 5 to 40 times more per barrel. With their fees the same case is about $85-590.

## What is real

- **Great Plains, Hutchinson, Kansas (Vaulted Deep).** 60 old propane-storage salt caverns, 500-800 ft deep, Class V permit valid to February 2027, room for 2-3 Mt of waste [S, [design document](https://storage.googleapis.com/isometric--production--eu--public-documents/spl_1H43SYY631S0Z8YR/prj_1HHYZFVGW1S044ZY/pjd_1K5FAGRQ41S0P42Y/pdd.pdf)]. About 230,000 t of waste and 79,000 t of removals from August 2023 to August 2026 [N, AP report], so about 77,000 t of waste a year [D]. The [registry](https://registry.isometric.com/project/prj_1HHYZFVGW1S044ZY) shows 85,041 t issued [S]. The feedstock is feedlot manure, biosolids and wood waste, hauled 60-250 km. A price, not a cost: a contract average of $382 per tonne [N].
- **Terminal Island, Los Angeles.** Sewage sludge slurry goes about a mile down into sandstone, above fracture pressure [S, [EPA](https://archive.epa.gov/region09/water/archive/web/pdf/r9uic-ca5-fy11-3r-draft-city-of-la-class-v-exp-uic-permit-fact-sheet.pdf)]: about 100 tons of cake a day then, 85 tons a day hauled there now [S, [city](https://cityclerk.lacity.org/onlinedocs/2026/26-0784_rpt_cao_03-19-26.pdf)]. The city's [contract](https://cityclerk.lacity.org/onlinedocs/2010/10-0070_rpt_cao_12-10-09.pdf) paid **$165,000 a month** to inject 88 wet tons of cake plus 200,000 gallons of liquid sludge a day, and $215,000 for 250 tons (2009 dollars) [S]. **A second fee, a fixed $6,020,710** paid as $128,100 a month for 47 months, bought well upkeep, logging, required monitoring and modeling, plus a technology license and engineering for a third well [S]. The contract does not split it. I take 0-60% (25% most likely) as license and engineering, charged once as capital at 7.5% a year; the rest is work a running well keeps needing, charged every year [A]. In today's dollars, while both are paid, the two fees come to about $253 per wet tonne of cake at 88 tons a day and $104 at 250. Counting the liquid sludge at the contract's own rate (200,000 gallons as 53.6 tons of cake) gives $157 and $85, or about $24 and $22 per m³ of a thin slurry [D]. About $20.8M of a $26.9M ceiling had been spent by 2013 [S].
- **Oilfield analogues.** Texas salt caverns charged $2-15 a barrel and slurry-injection firms $5-10.50 for muds and sludges in 2005-06 [S by the first session; the check could not re-open it, [Argonne](https://publications.anl.gov/anlpubs/2006/09/57244.pdf)].
- **Outside the United States:** no carbon-storage project found [U].

## What counts as removal

Ten registry entries, read one by one ([batches.csv](batches.csv)), give per wet tonne: carbon injected 3.7-12.3% (pooled 9.9%), 0.14-0.45 t CO2 gross, 0.022-0.063 t project emissions, 0.11-0.43 t net [S, D]. They were found by search, not drawn at random; the project-wide figure is 0.34.

The registry subtracts nothing for carbon that would have stayed stored anyway. This study must. Manure spread on land kept [12 ± 4% of its carbon over 18 years](https://doi.org/10.1111/gcb.12438) [S]; I subtract 0-15%, 5% most likely [A]. Avoided methane is not counted. **Central net factor: 0.84-0.89 (0.48 in the worst case, 0.98 at best)**, or about 0.31 net t per wet tonne in Kansas [D].

## Storage class: unproven

For: salt is nearly impermeable and creeps shut around what is in it; the [registry](https://registry.isometric.com/module/salt-cavern-storage) rates reversal risk very low; the operator claims over 10,000 years. Los Angeles is deep under shale beds.

Against:
- The 1,000 years is argued, not measured. The design document cites "measurement, and modelling" and shows no result.
- A [2026 verification](https://storage.googleapis.com/isometric--production--eu--public-documents/spl_1H43SYY631S0Z8YR/prj_1HHYZFVGW1S044ZY/pjd_1M1BN9TN61S0P7T2/verification_report.pdf) records repeated gas alarms and CO2 spikes, and exempts the operator from investigating each alarm. The displaced gas was 31-91% leftover propane and under 0.1% methane [S].
- At Hutchinson, shallow brine wells have collapsed into sinkholes, and in 2001 stored gas from a leaking well [reached the surface through abandoned brine wells](https://www.kgs.ku.edu/PRS/publication/2003/ofr2003-66/Hutchevapkarst.pdf) [S]. These were other caverns.
- Organic solids may float to the cavern roof [U].
- Los Angeles has three badly plugged wells within a mile and intends to make methane there and recover it [S].

**Ruling: not class A on present evidence.** Much of the solid carbon may well stay, so class B is plausible, but that is not shown either. As odds that class A is accepted I use 0.50 (Kansas), 0.70 (Los Angeles) and 0.55 (paper) [A]. **Settling it** needs a carbon balance on one sealed, filled cavern: monthly headspace gas with carbon-14 (to separate new gas from old propane), pressure for several years after shut-in, where the solids settle, and a published 1,000-year roof and well model. I have no price for this.

## Costs

Central Kansas case, storage accepted, $ per wet tonne / per net tonne ([items.csv](items.csv)): collection and haul 23 / 75; staff and site 26 / 83; capital at 7.5% a year 12 / 39; upkeep 6 / 21; displaced brine 6 / 19; grinding and pumping 3 / 10; monitoring and registry 4 / 14; plugging 1 / 3; 10% overhead 8 / 27. **Total 91 / 291.** Capital and staff are assumed from the Los Angeles contract.

| $ per net tonne [D] | Kansas, 77,000 wet t/y | Los Angeles, 100 tons/day | Los Angeles, 250 tons/day (not reached) | **Paper case**, 1 Mt/y |
|---|---:|---:|---:|---:|
| Documented-worst, storage accepted | 1,980 | 2,280 | 1,420 | 590 |
| Central, accepted | 291 | 664 | 396 | 125 |
| Best-defensible, accepted | 97 | 306 | 198 | 39 |
| **Expected, class A as ruled** | **840** | **1,120** | **699** | **333** |
| Expected, any class | 420 | 786 | 490 | 183 |
| 10th / 90th percentile | 346 / none | 651 / none | 410 / none | 162 / none |
| Draws with no removal | 53% | 41% | 48% | 67% |
| Share at or below $20, $50, $100 | 0 | 0 | 0 | 0.02% at $100 |
| Expected net t a year | 9,700 | 5,100 | 8,400 | 104,000 |

200,000 draws ([inputs.csv](inputs.csv), [results.csv](results.csv)). Permission to operate is held or granted with odds 0.95, 0.85, 0.75 and 0.60 [A]. Los Angeles haul is free because it replaces a longer farm trip. Supply at $20 or $50: **zero**.

**Why expected is so far above central** ([gap.csv](gap.csv), Kansas): $291 central; $405 when each input is averaged over its range, because bad outcomes stretch further than good ones; $420 with a 5% chance of a leak; $840 when half the outcomes count no tonnes but the full cost is still spent. Refusal of the permit adds almost nothing, because only study money is lost.

**Learning the class first would remove most of the last step.** This is not the headline, because no such test has been run or priced:

| $ per net tonne [D on A] | Kansas | Los Angeles today | Los Angeles enlarged | Paper case |
|---|---:|---:|---:|---:|
| Expected, class A as ruled | 840 | 1,120 | 699 | 333 |
| Class settled before building; test free / test $5M | 422 / 461 | 788 / 862 | 491 / 536 | 183 / 187 |
| Plant exists, stops running if rejected; test free / $5M | 472 / 511 | 839 / 913 | 518 / 563 | 202 / 205 |

Kansas and Los Angeles are already built, so their third row applies.

**Weight on "class not accepted"** ([class_odds.csv](class_odds.csv)):

| | Half | As used | Double |
|---|---:|---:|---:|
| Kansas (0.25 / 0.50 / 1.00) | 560 | 841 | no removal |
| Los Angeles today (0.15 / 0.30 / 0.60) | 924 | 1,120 | 1,960 |
| Los Angeles enlarged (same) | 576 | 700 | 1,220 |
| Paper case (0.225 / 0.45 / 0.90) | 236 | 332 | 1,830 |

## The threshold

Most that haul plus injection may cost, $ per wet tonne, storage accepted ([threshold.csv](threshold.csv); carbon 35% of solids [A]):

| Solids | Net t per wet t | $20 at 1 Mt/y | $20 at 100,000 t/y | $50 at 1 Mt/y | $100 at 1 Mt/y |
|---|---:|---:|---:|---:|---:|
| 10% | 0.09 | 1.2 | 0.4 | 3.7 | 8.0 |
| 20% | 0.21 | 2.6 | 0.8 | 8.4 | 18 |
| 30% | 0.33 | 4.1 | 1.3 | 13 | 28 |
| 45% | 0.51 | 6.2 | 1.9 | 20 | 44 |

For an **expected** $20 at class odds 0.55 and 1 Mt a year, the limit at 30% solids is $1.3 [D].

Real prices: salt-water wells $3-16 per m³ but they take no solids [N]; caverns for sludges $20-150 and slurry injection $50-105 per m³ (2005-06 fees in today's dollars) [D from S]; the Los Angeles contract, both fees, $85-253 per wet tonne while the second fee runs, depending on size and on whether liquid sludge is counted; 100 km of haul alone about $21 [N]. **No solids content, distance and fee found gives an expected $20, and no documented waste stream or well meets it.**

## What would cut the cost most

1. **Proving the storage.** It halves the Kansas expected cost (840 to 420) and does more than any engineering change.
2. **Throughput.** 300,000 t a year through the same Kansas plant and crew would lower the central cost from $291 to $174 [A: that they could handle it].
3. **Thicker, carbon-rich waste** ($48 in Kansas), then a smaller crew ($46), a shorter haul ($35) and less capital ($34) ([levers.csv](levers.csv)).

No test or lever gets to $20: every documented best case is above $95. So the chance that a test leaves an expected $20 is zero.

**Most useful:** for the expected cost, the sealed-cavern carbon balance above; for the engineering cost, the operator's measured cost per wet tonne, with solids content and throughput. Neither is published.

## Limits

- The Los Angeles fee is a 2009 price for a demonstration, escalated by consumer prices; a routine operation might be cheaper, a commercial quote today might not.
- Kansas capital, staff, brine volume and class and permit odds are judgment. Solids content of the Kansas slurry is not published.
- Monitoring uses the study's field-route figures ($14.4 at 100,000 t, $6 at 1 Mt) [N].
- Unopened sources are in [sources.csv](sources.csv).

Run `python3 -B slurry_e20.py`; it writes every CSV here except `sources.csv`.

## Independent check (1 Jan 2027, second AI session)

**Confirmed.** Two runs of the original script gave identical CSVs, and the README figures matched them. Re-opened: the 2010 and 2014 Los Angeles reports, the Kansas design document and one registry entry (8.69 t net, labeled over 1,000 years). Carbon per wet tonne holds. The design document sets the stored-anyway share to 0 from about 3% of sludge carbon left after 23 years; the 0-15% used here is more cautious and fair. "Unproven" is right for both sites: the 1,000-year label rests on a claim ("measurement, and modelling") with no result shown, and Los Angeles hopes to make methane and recover it.

**Corrected (old to new).**
- Los Angeles left out the contract's second fee ($128,100 a month). Spending from 2010 to 2013, about $3.4M a year if the first $7.9M was spent before [D], fits both fees ($3.5M) better than the first alone ($2.0M). This replaces the assumed upkeep of 2% of capital, and assumed city costs fall from $0.4M to $0.2M a year.
  - *Correction, 1 January 2027 (first session, after [a source audit](../evidence/verification_e20/README.md)):* that fee is not permanent. It is a fixed $6,020,710 over 47 months that also buys a license and third-well engineering. Charging the unsplit license and engineering share once, and the rest yearly (see above), gives expected $1,120 and $699 (any class $786 and $490) and central $664 and $396, in place of $1,200, $739, $839, $518, $708 and $418 here and below. Dropping the fee altogether, the audit's lower bound, would assume monitoring and well upkeep stop.
- Los Angeles gave too little credit for liquid sludge: 0.10 to 0.17 t of CO2 per tonne of cake (enlarged 0.04 to 0.07), from the contract's equivalence table.
- Capital was charged at 11.3% a year (a 15-year loan). The study uses 7.5%.
- Together, expected: Kansas 893 to 840, Los Angeles 1,090 to 1,200, enlarged 674 to 739, paper case 354 to 333. Central: 313 to 291, 656 to 708, 372 to 418, 134 to 125.
- Added: the gap, the class-first cases and the class-odds table.

**Which well cost is right.** Not the salt-water one ($3.8 per m³) used in the [sweep](../sweep_e20/README.md). Even thin slurry at Los Angeles cost about $22-24 per m³. For 20-30% solids the only fees found are the 2005-06 oilfield ones ($20-151 per m³), so the sweep's $21.5-37 becomes about $85-590 before any haul. Those are fees, with profit; this note's own build-up gives $125 central.

**Weak points.** The Argonne fee survey, its 2003 review, the Kleinman page and the Advantek page refused access (403), so the check did not confirm them. No Kansas cost, fee or solids content was found. The odds that class A is accepted are judgment, and 0.70 for Los Angeles is generous given the methane plan and three badly plugged wells. At double the weight Kansas removes nothing that counts. The second fee includes trial-project monitoring that a routine plant might avoid (tiltmeters alone are about a fifth). Averages rest on assumed ranges.

**For the summary page:** Pumping organic waste slurry underground is real but expected to cost $739 to $1,200 a net tonne where documented, or $420 to $839 if any storage class counts, and its 1,000-year storage is not proven.

**Later finding (1 Jan 2027):** The figures to quote are $840 (Kansas), $1,120 (Los Angeles today) and $699 (enlarged, never reached), or $420, $786 and $490 if any storage class counts. The '$739 to $1,200' and '$420 to $839' in the summary-page sentence above are superseded.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Another biomass candidate.** *Corrected, 1 January 2027:* char kept from boilers that already burn surplus residue (class B, not durable removal from ordinary air) is expected to cost about $134 a net tonne with a pyrolyser added beside the boiler; retuning the boiler's own grate gives no net removal in expectation ([boiler char note](../boiler_char_e20/README.md)).
