# Mined brucite fed into power-station outfalls: can it reach 20 % of today's cost?

AI desk work, 2 January 2027, checked by a second AI model. Nothing was measured, nobody was contacted and no expert has reviewed it. All are **paper cases**.

**No. Resting partly on judged inputs [A], an established operation is expected to cost $839 a net tonne in Korea (87 % of today's $969), $938 in Nova Scotia or Quebec (93 %) and $837 in Norway (105 %), against limits of $194, $202 and $160.** Even if it works as central values say, it misses: $412, $484 and $438. Supply shown at or below 20 %: **0 t a year**.

2025 dollars per net tonne of CO2 from air, storage class A; capital at 7.5 % a year; no credits. Tags: [M] measured, [S] page opened, [U] search summary only, [N] sibling note, [D] computed by [`brucite_sea_s20.py`](brucite_sea_s20.py), [A] judged.

## The design ([design_first.txt](design_first.txt))

Natural Mg(OH)2 ore (300,000 t a year) is ground to about 3 micrometres and dosed into the cooling water of eight coastal power stations: no fan, sorbent, kiln or well.

| | Limit | (a) Floor | (b) If it works | **(c) Established, expected** (80 % range) | (d) Counting the road | Net t a year in (c) |
|---|---:|---:|---:|---:|---:|---:|
| Korea, ore from Liaoning | 194 | 38 | 412 (43 %) | **839 (87 %)** (560-1,470) | 907 (94 %) | 104,000 |
| Nova Scotia / Quebec, imported ore | 202 | 56 | 484 (48 %) | **938 (93 %)** (638-1,600) | 983 (97 %) | 106,000 |
| Norway, Granåsen concentrate | 160 | 33 | 438 (55 %) | **837 (105 %)** (564-1,390) | 995 (125 %) | 111,000 |

Quebec's machine cost is used for Nova Scotia. **(b)** takes every input at its most likely value (71 % dissolved, ore at $80 with a 15 % price effect in Korea), with everything credited and design output. **A favorable case**, not a central one (95 % dissolved, ore at $50, grinding and overheads below their likely values), gives $181, $227 and $190: only Korea would be under its limit.

Lightly firing the ore so that it dissolves like Halifax's magnesia does not help: Korea $457 / $845, the fuel's CO2 offsetting the gain ([results.csv](results.csv)).

## The test asked for: ore at $78 a tonne, ground and delivered

- **In the favorable case it is enough:** that case meets Korea's limit up to **$95** a tonne. With central values (b) needs $21.
- **In (c) it is not:** $529 at $78; $337 at $78 with 95 % dissolved.
- **Even free ore fails in (c): $301.** With 95 % dissolved, the ore would have to cost about $1 ([need.csv](need.csv), [grid.csv](grid.csv)).

## From (b) to (c): Korea

| Added in turn ([gap.csv](gap.csv); shares depend on order) | $ | Basis |
|---|---:|---|
| (b) | 412 | |
| Spread of share dissolved (mean 65 %) | +54 | [D, A] |
| Ore price and price effect skewed upward | +94 | [U, A] |
| Uptake, wait, carbonate | +58 | [S, U, A] |
| Credit withheld (mean 13 %) | +106 | [A] |
| Ore grade | +13 | [S, A] |
| Plant, staff, monitoring, host, grinding | +58 | [A on N] |
| Ore not dosed, emissions | +43 | [A] |
| **(c)** | **839** | |

(c) is 2.0 times (b), against 1.7 in [limesea_s20](../limesea_s20/README.md) and 1.9 in [searock_s20](../searock_s20/README.md) on central inputs. The earlier 4.6 came from setting the favorable case beside (c). No loss is counted twice: credit applies only to alkalinity that dissolved, and undissolved grains are lost once. Two things differ from the neighbors: closure by order (2 % a year there) is left out here, which favors brucite; the price effect of buying is charged only here, because this market is small. Permits enter only (d).

**If ten outfalls had measured the share dissolved** (labelled cases, not carried): at today's mean, (c) stays $839; at the central 71 %, $751; with the ore price also settled at central, $635; at 95 %, $533. Measuring removes risk, not cost, unless the result is high.

Twice the ore through the same outfalls (34 mg a liter, under Halifax's 40) spreads the fixed costs: $690; with 95 % dissolved and ore at $50, $279. The supply would last half as long. **No single change passes** ([changes.csv](changes.csv)). Korea would pass with 95 % measured, twice the dose **and** delivered, ground ore under about $52 ([need.csv](need.csv)), against $133 in (b).

## Evidence for the inputs ([inputs.csv](inputs.csv))

**Share dissolved.** [Two industrial Mg(OH)2 powders](https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2025.1616362/full) gave 12 % and 61 % of their alkalinity in about four days of stirring [M]; unstirred, the first gave 3 % because most of it sank [M]. Its text gives no percentage for its two mined products, only that they dissolved about ten times faster than the slower powder. We turn these into loss rates of 0.03 and 0.24 a day [D], set them against settling in 8-30 m of water, and let 5-80 % of what settles still count [A, no measurement found]. Mean: 65 %. At 12 % and no more, there is almost no net removal.

**What Halifax shows.** The operator reports over 95 % dissolved within a day [S, [report](https://storage.googleapis.com/isometric--production--eu--public-documents/spl_1H4RJ0NBR1S0JKNR/prj_1H502CZZH1S0VMYW/pjd_1JXD1TNRV1S0P404/operations_and_monitoring_report.pdf)], but for **magnesia, not brucite**, from laboratory rates.

**Uptake per mole.** Modeled only. Near coasts a [global model](https://bg.copernicus.org/articles/20/27/2023/bg-20-27-2023.html) levels off at 0.6-0.8 after 3-4 years [S]; Halifax's registry implies 0.82-0.90 [D on N]. We use 0.60-0.87 and charge the wait.

**Ore price.** Undated asking prices only: [$50-300](https://www.bossgoo.com/product-detail/brucite-magnesium-hydroxide-mineral-62455917.html) for ore of 54-65 % MgO [S], [$240](https://www.foreign-trade.com/exporter/talc/showroom/) [S, checked], $105 for lump [U]. A [Chinese price page](https://www.smm.cn/mpdb/1705463532253_price_china) contradicts itself tenfold and was not used. We draw $50-180 [A]. **No contract price and no freight quote for the Yellow Sea was found.**

**Effect of buying.** The world market was once put at [under 100,000 t a year](https://cmscontent.nrs.gov.bc.ca/geoscience/PublicationCatalogue/External/EXT001.pdf) [S, mid-2000s], although one Russian mine now digs about 500,000. Buying 300,000 t is drawn as raising the price by 0-80 % [A]. Millions of tonnes a year would need new mines.

**Grinding.** Wet tests on brucite: [50 kWh a tonne for 3.1 micrometres](https://patents.google.com/patent/US20070276073A1/en) [S].

**Metals and dose.** No analysis of this ore was found; nickel would reach Halifax's 8.3 microgram limit at about 480 mg per kg of ore [D] (its magnesia has 108 [S]). The dose is 17 mg a liter [D] against Halifax's 40 mg limit [S], but full dissolution in the pipe would raise alkalinity by 515 micromoles a liter, above Halifax's highest 317 [S]: carbonate could form.

## Tonnes, and how long the ore lasts ([supply.csv](supply.csv))

| Deposit | Ore, Mt | Years at 0.3 Mt | Net Mt of CO2, in all |
|---|---:|---:|---:|
| Fengcheng, Liaoning [U] | 5.0 | 17 | 2.0 |
| Dandong Yungsing, Liaoning [U] | 3.0 | 10 | 1.2 |
| [Kuldur](http://brucite.plus/en/news/development-of-the-deposits-in-the-far-east-winter-2025/), Russia [S] | 7.6 | 25 | 3.1 |
| [Savinsky](https://brucite.plus/en/articles/brucite-a-unique-natural-mineral/), Russia, undeveloped [S] | 33 | 110 | 13 |

**All four together would remove about 20 Mt, once.** Wakefield, Quebec (under a year [U]) and Granåsen, Norway (grade not found [U]) add little that is known. Sanctions were not checked.

## Is more than research allowed today?

- **Korea: no permit route was found.** A [December 2026 report](https://mbiz.heraldcorp.com/article/10978591) says it is unclear how the marine environment, marine waste and public waters laws apply, and that a permit basis is only proposed, for research and pilots [S].
- **London Protocol:** its parties' [October 2026 frameworks](https://www.imo.org/en/mediacentre/pressbriefings/pages/imo-adopts-marine-geoengineering-frameworks-for-research-activities.aspx) cover legitimate research only [S]. Whether they reach an outfall on land is not settled.
- **Nova Scotia:** Halifax runs under a trial permit [S].
- **Norway** bans it without a permit ([searock_s20](../searock_s20/README.md)) [N].

The chance of never being established is judged at 0.70, 0.55 and 0.88; it enters only (d), with $20 million per attempt [A].

**Before the stable state:** about ten outfalls with five years of record [A]. **Show first:** the share of ground ore that dissolves, before and after settling; a written ore quote; a permit.

## Beside its neighbors

(c) here is $837-938; [limesea_s20](../limesea_s20/README.md) (lime) $635-1,070; [searock_s20](../searock_s20/README.md) (fine olivine) $330-640 on an unproven rate. All rest on modeled uptake and lack an operating permit.

## Limits

- Credit, bed return, price effect, plant, staff and monitoring are judged. No tax, land, owner's cost or harm to sea life is priced.
- **Changed after the first result:** by the author, grinding energy 70 to 50 kWh after a source was found, and the wait for uptake added (first 1-4 years, Korea $864; then 0.5-4, as limesea_s20): corrections, none decides the answer. By the checker, (b) moved from the favorable case to central values.

Run `python3 -I brucite_sea_s20.py` (about two minutes, 200,000 draws, seed 20261231; the break-even searches use 20,000). Also [budget.csv](budget.csv), [physics.csv](physics.csv), [ratios.csv](ratios.csv), [ledger.csv](ledger.csv), [sources.csv](sources.csv).

## Independent check

2 January 2027, second AI model. **Confirmed:** the files reproduce. Opened again: the powder tests (12 % and 61 % in about four days), the two ore listings ($50-300 and $240, undated), Kuldur's 7.55 Mt, the grinding patent, Halifax's report (magnesia; over 95 % in a day) and the coastal uptake model. Deposits at Fengcheng, Wakefield and Granåsen remain search summaries. **Changed:** (b) as published ($181 / $227 / $190) was a favorable case, now labelled; (b) is $412 / $484 / $438. (c) and (d) stand. Added the split from (b) to (c), the measured-share and double-dose cases.
