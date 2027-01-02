# Mined brucite fed into power-station outfalls: can it reach 20 % of today's cost?

AI desk work, 2 January 2027. Nothing was measured, nobody was contacted and no expert has reviewed it. All are **paper cases**.

**No. Resting partly on judged inputs [A], an established operation is expected to cost $839 a net tonne in Korea (87 % of today's $969), $938 in Nova Scotia or Quebec (93 %) and $837 in Norway (105 %), against limits of $194, $202 and $160.** Only Korea is under the limit if everything works ($181, 18.7 %), on an ore price at the bottom of one undated listing. Supply shown at or below 20 %: **0 t a year**.

2025 dollars per net tonne of CO2 from air, storage class A; capital at 7.5 % a year; no credits. Tags: [M] measured, [S] page opened, [U] search summary only, [N] sibling note, [D] computed by [`brucite_sea_s20.py`](brucite_sea_s20.py), [A] judged.

## The design ([design_first.txt](design_first.txt))

Brucite, natural Mg(OH)2, is mined, shipped, ground to about 3 micrometres and dosed into the cooling water of eight coastal power stations: 300,000 t of ore a year. The sea is contactor and store, with no fan, sorbent, kiln or well.

| | Limit | (a) Floor | (b) If it works | **(c) Established, expected** (80 % range) | (d) Counting the road | Net t a year in (c) |
|---|---:|---:|---:|---:|---:|---:|
| Korea, ore from Liaoning | 194 | 38 | 181 (18.7 %) | **839 (87 %)** (560-1,470) | 907 (94 %) | 104,000 |
| Nova Scotia / Quebec, imported ore | 202 | 56 | 227 (22 %) | **938 (93 %)** (638-1,600) | 983 (97 %) | 106,000 |
| Norway, Granåsen concentrate | 160 | 33 | 190 (24 %) | **837 (105 %)** (564-1,390) | 995 (125 %) | 111,000 |

Quebec's machine cost is used for Nova Scotia. **(b) is the favorable case:** 95 % dissolved, everything credited, ore at $50 a tonne in Korea. With every input at its most likely value Korea is $478.

Lightly firing the ore so that it dissolves like Halifax's magnesia does not help: Korea $264 / $845, because the fuel's CO2 cancels the gain ([results.csv](results.csv)).

## The test asked for: ore at $78 a tonne, ground and delivered

- **If everything works it is enough:** (b) meets Korea's limit up to **$95** a tonne.
- **In (c) it is not:** $529 at $78; $337 at $78 with 95 % dissolved.
- **Even free ore fails in (c): $301.** With 95 % dissolved, the ore would have to cost about $1 ([need.csv](need.csv), [grid.csv](grid.csv)).

The idea-stage sum ($270, break-even $78) omitted the wait for uptake and assumed 0.69 t net per tonne of ore against 0.41 here, before the wait.

## Why (c) is so far above (b): Korea

| Line | Allowed | If it works | Expected |
|---|---:|---:|---:|
| Ore, freight, grinding | 113 | 103 | 538 |
| Dosing plant with upkeep | 17 | 18 | 75 |
| Staff and overhead | 22 | 25 | 85 |
| Measuring, registry, host, permits | 27 | 36 | 141 |
| Reserve | 15 | - | - |
| **Total** | **194** | **181** | **839** |

Each loss divides every line, while mining, shipping and grinding emissions stay. Single changes to (c): 95 % dissolved $533; ore at $50 $587; uptake 0.85 per mole $710; all credited $713; wait not charged $706. The first two with full credit and uptake of 0.80 give $294; with monitoring cut to $2 million too, $244. **None passes** ([changes.csv](changes.csv)).

## Evidence for the inputs ([inputs.csv](inputs.csv))

**Share dissolved.** [Two industrial Mg(OH)2 powders](https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2025.1616362/full) gave 12 % and 61 % of their alkalinity in about four days of stirring [M]; unstirred, the first gave 3 % because most of it sank [M]. Its text gives no figure for its two mined products. We turn these into loss rates of 0.03 and 0.24 a day [D], set them against settling in 8-30 m of water, and let 5-80 % of what settles still count [A, no measurement found]. Mean: 65 %. At 12 % and no more, there is almost no net removal.

**What Halifax shows.** The operator reports over 95 % dissolved within a day [S, [report](https://storage.googleapis.com/isometric--production--eu--public-documents/spl_1H4RJ0NBR1S0JKNR/prj_1H502CZZH1S0VMYW/pjd_1JXD1TNRV1S0P404/operations_and_monitoring_report.pdf)], but for **magnesia, not brucite**, from laboratory rates.

**Uptake per mole.** Modeled only; no field measurement was found. Near coasts models level off at 0.6-0.8 after 3-4 years [U]; Halifax's registry implies 0.82-0.90 [D on N]. We use 0.60-0.87 and charge the wait.

**Ore price.** Undated asking prices only: [$50-300](https://www.bossgoo.com/product-detail/brucite-magnesium-hydroxide-mineral-62455917.html) for ore of 54-65 % MgO [S], [$240](https://www.foreign-trade.com/exporter/talc/showroom/) [S], $105 for lump [U]. A [Chinese price page](https://www.smm.cn/mpdb/1705463532253_price_china) contradicts itself tenfold and was not used. We draw $50-180 [A]. **No contract price and no freight quote for the Yellow Sea was found.**

**Effect of buying.** The world market was once put at [under 100,000 t a year](https://cmscontent.nrs.gov.bc.ca/geoscience/PublicationCatalogue/External/EXT001.pdf) [S, mid-2000s], although one Russian mine now digs about 500,000. Buying 300,000 t is drawn as raising the price by 0-80 % [A]. Millions of tonnes a year would need new mines.

**Grinding.** Wet tests on brucite: [50 kWh a tonne for 3.1 micrometres](https://patents.google.com/patent/US20070276073A1/en) [S].

**Metals.** No analysis of this ore was found. At our dose, nickel would reach the 8.3 microgram limit Halifax uses, before dilution, at about 480 mg per kg of ore [D]; Halifax's feed has 108 [S].

**Dose.** 17 mg a liter in an average sampled Korean station's water [D]. Halifax's limit is 40 mg of suspended matter [S]. If all dissolved in the pipe, alkalinity would rise by about 515 micromoles a liter; Halifax's highest was 317 [S]. Carbonate could form before dilution.

## Tonnes, and how long the ore lasts ([supply.csv](supply.csv))

| Deposit | Ore, Mt | Years at 0.3 Mt | Net Mt of CO2, in all |
|---|---:|---:|---:|
| Fengcheng, Liaoning [U] | 5.0 | 17 | 2.0 |
| Dandong Yungsing, Liaoning [U] | 3.0 | 10 | 1.2 |
| [Kuldur](http://brucite.plus/en/news/development-of-the-deposits-in-the-far-east-winter-2025/), Russia [S] | 7.6 | 25 | 3.1 |
| [Savinsky](https://brucite.plus/en/articles/brucite-a-unique-natural-mineral/), Russia, undeveloped [S] | 33 | 110 | 13 |

**All four together would remove about 20 Mt, once.** At Wakefield, Quebec, one old mine has about 0.95 Mt of marble left [U], perhaps 0.26 Mt of brucite: under a year. Granåsen has "several million tonnes" of dolomite and brucite [U], grade not found. Sanctions were not checked.

## Is more than research allowed today?

- **Korea: no permit route was found.** A [December 2026 report](https://mbiz.heraldcorp.com/article/10978591) says it is unclear how the marine environment, marine waste and public waters laws apply, and that a permit basis is only proposed, for research and pilots [S].
- **London Protocol:** its parties' [October 2026 frameworks](https://www.imo.org/en/mediacentre/pressbriefings/pages/imo-adopts-marine-geoengineering-frameworks-for-research-activities.aspx) cover legitimate research only [S]. Whether an outfall on land falls under it is not settled here; the draft framework's text does not mention outfalls.
- **Nova Scotia:** Halifax runs under a trial permit [S].
- **Norway** bans it without a permit ([searock_s20](../searock_s20/README.md)) [N].

The chance of never being established is judged at 0.70, 0.55 and 0.88; it enters only (d), with $20 million per attempt [A].

**Before the stable state:** about ten outfalls with five years of record [A]. **Show first:** the share of ground ore that dissolves, before and after settling; a written ore quote; a permit.

## Beside its two neighbours

Expected costs: this note $837-938; [limesea_s20](../limesea_s20/README.md) (lime, kiln CO2 stored) $635 in Quebec, $651 in Iceland and $1,070 in Korea; searock_s20 (fine olivine) $330 at 1 Mt a year on an unproven rate, far more on one coast. If all works in Korea, brucite ($181) beats lime ($558) because nothing is fired and no CO2 store is needed, but its ore is scarce. Lime's stone is plentiful, but it needs a kiln and a store. Olivine is plentiful, but slow and rich in nickel. All three rest on modeled uptake and lack an operating permit.

## Limits

- Credit, bed return, price effect, plant, staff and monitoring are judged. No tax, land, owner's cost or harm to sea life is priced.
- **Changed after the first result:** grinding energy 70 to 50 kWh in (b), lower in (c), after a source was found; the wait for uptake added, first at 1-4 years (Korea $864), then at 0.5-4 to match limesea_s20; tonnes shown before discounting. Korea (b)/(c): 166/725, then 162/707, then 181/839.

Run `python3 -I brucite_sea_s20.py` (about two minutes, 200,000 draws, seed 20261231; the break-even searches use 20,000). Also [budget.csv](budget.csv), [physics.csv](physics.csv), [ratios.csv](ratios.csv), [ledger.csv](ledger.csv), [sources.csv](sources.csv).
