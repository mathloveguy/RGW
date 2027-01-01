# Air capture on Korea's industrial coasts: can a design reach 3 % of today's cost?

> **Later finding (2 January 2027):** Dangjin slag if it works is $257 a net tonne (26 %), not $168 (17 %), which priced idle slag outside Korea without a capital charge; $604 expected stands ([Korea 20 % note](../korea_s20/README.md)).

AI model results from desk work, 1 January 2027; nothing measured; nobody contacted; no expert review; checked and corrected by a second AI session ([below](#independent-check-1-january-2027-second-ai-session)). Every design is a **paper case**.

**No examined design reaches 3 % ($29 a net tonne, $26 from the low end of current cost), expected or if it works.** The cheapest machine if it works, a mature 5 Mt hydroxide complex, costs about $473 (49 % of today's), $572 expected (59 %); even with every line at its best price it costs $195 (20 %).

2025 US dollars per net tonne of air CO2, stored 1,000 years or more (class A), capital at 7.5 % a year, no credits. Tags: [S] source opened, [N] sibling note, [D] computed by [`korea_t3.py`](korea_t3.py), [A] judged, [U] search summary. Places: Ulsan, Pohang, Gwangyang, Busan; Boryeong, Dangjin, Saemangeum.

## Today's cost

Nothing is operating, so C0 is the study's model: a 0.5 Mt hydroxide and gas-kiln plant run as designed, **$969 ($859-1,100)** [N [baseline_t3](../baseline_t3/README.md), rebuilt here exactly]. No cost "as delivered" exists. The largest air-capture unit found built in Korea is KIER's, 19 kg a day, with no cost [[U](https://www.eurekalert.org/news-releases/1115795)].

| Reading ([current_cost.csv](current_cost.csv)) [D on A] | Median | 3 % |
|---|---:|---:|
| Common C0 | 969 | 29.1 |
| With land (not in the common figure) | 995 | 29.9 |
| No winter derate | 870 | 26.1 |
| Storage at $40-100 / $150-300 a stored tonne | 855 / 1,030 | 25.7 / 30.9 |
| Built in Korea, capital 20 % lower | 848 | 25.4 |

**Storage carries much of it.** The East Sea plan (depleted Donghae gas field, 1.2 Mt a year, KRW 2.95 trillion) has not passed its feasibility review, and in October 2026 the press reported that the industry ministry had ordered the state oil company to remove the platform, its mining rights having expired in July [[S, press](https://www.hankyung.com/article/202610092479i)]. Its capital alone was about $130 a tonne [N [korea](../korea/README.md)]. No priced offshore saline site was found. Shipping abroad has memorandums, not final arrangements [U]; one study puts capture-to-storage from Northeast Asia to Australia at $167-287, storage leg not separated [[S](https://www.bcg.com/publications/2024/maritime-transportation-can-help-carbon-capture-sail-ahead)].

## Designs, stated before computing

- **K1:** 5 Mt a year hydroxide and LNG-kiln complex at Ulsan or Pohang, Korean-built, one offshore trunk and wells. **K1E:** electric calciner, so no kiln CO2 to store.
- **K2:** 1 Mt solid amine beside a steel works, regenerated on its waste heat.
- **S:** ground steel slag in a station or mill outfall. **M:** bought magnesia in an outfall. Both are carried from sibling notes, not recomputed.

| $ per net tonne (share of $969) | Floor | If it works | Expected |
|---|---:|---:|---:|
| K1 mature | 195 (20 %) | 473 (49 %) | 572 (59 %) |
| K1 first plant | 342 (35 %) | 1,160 (120 %) | 1,400 (144 %) |
| K1E mature | 209 (22 %) | 804 (83 %) | 1,110 (115 %) |
| K2 mature | 125 (13 %) | 503 (52 %) | 651 (67 %) |
| K2 first plant | 183 (19 %) | 894 (92 %) | 1,530 (158 %) |
| S, carried [N] | 39 (4 %, favorable case) | 168 (17 %) | 604 (62 %), coarse [N] |
| M, carried [N, Halifax prices] | 70 (7 %) | 340 (35 %) | 433 (45 %) |

- **"Mature"** assumes 12-14 doublings of capacity for K1, or 3,500-18,000 plants of 0.5 Mt, as in [gulf_t3](../gulf_t3/README.md) (not estimated for K2); one learning draw in four never gets there ([buydown_e20](../buydown_e20/README.md)). No simulated draw of K1, K1E or K2 reached $29.
- **S** is the lowest figure if it works but is small: one outfall removes 0.03-0.08 Mt a year [N [reconcile_slag](../replication/reconcile_slag/README.md)]. Korea recycles 98.7 % of its slags and landfilled 0.11 Mt in 2024 [N], so added removal is unshown, as is its legality at sea. Its $39 is a favorable case with no outfall measurement.
- **M** needs about 1.13 t of by-product magnesia per net tonne [N [ocean_t3](../ocean_t3/README.md)]; no Korean price or supply was checked.

## Cost tree and target tree

| $ per net tonne [D] | Today | May cost at 3 % [A split] | K1 floor | K1 works | K2 works | What it is |
|---|---:|---:|---:|---:|---:|---|
| Capital | 446 | 5.8 | 55 | 136 | 108 | today's engineering |
| Upkeep, labor, land | 206 (232 with land) | 2.3 | 22 | 80 | 65 | follows capital |
| Gas or waste heat | 76 | 4.9 | 53 | 70 | 45 | 4.05 GJ to calcine is physics; LNG is a price |
| Electricity | 28 | 3.5 | 9 | 27 | 50 | physics times price |
| Sorbent, water | 21 | 1.5 | 1 | 1 | 67 | today's sorbents |
| Transport and storage | 190 | 9.6 | 54 | 157 | 167 | engineering and service price; no store |
| Monitoring, registry | 4 | 1.5 | 1 | 2 | 3 | practice |
| **Total** | **970** | **29.1** | **195** | **473** | **503** | |

Totals are means over mean tonnes.

## What stops it

1. **Plant capital and its upkeep:** $216 of K1's $473 (with land), seven times the whole target. Equipment price and engineering, not physics.
2. **Transport and storage:** $157, five times the target. No physical limit; there is no usable store and the estimates are for one small offshore project.
3. **Heat.** With equipment and land free and other lines at their best, K1 still costs $118 (12 %) and K2 $77 (8 %). The kiln's gas alone exceeds $29 at imported-gas prices. Waste heat cannot fire a 900 C kiln; K2 can use it, but storage and sorbent remain.

## What the situation gives ([sensitivity.csv](sensitivity.csv), mature, if it works)

- **Night nuclear power does not help as hoped.** Since April 2026 industrial night rates are higher and daytime rates lower, though night remains mainly the cheapest band [[S](https://m.korea.kr/news/policyNewsView.do?newsId=148960823)]. Running 10 hours a night idles the plant: K1 $765 instead of $473. Power at nuclear generation cost, $46, all day (no such contract is assumed to exist) gives $456; K1E still $582.
- **Waste heat:** free heat moves K2 only $503 to $459; at $9.2/GJ, the price of Ulsan's incinerator steam [D on S], it is $561. A 1 Mt unit needs about 290 MW around 100 C all year [D]; how much Korean works have unused was not found.
- **Storage** moves most: at $40 a stored tonne K1 is $374 and K2 $381; at $220, $630 and $581.
- **Shipyards and factories:** a 0.8 building factor [A] saves $39 on K1 and $31 on K2. No source for the factor.
- **Winter wind, salt and desalination works, cooling water:** no new design. Moving air free saves only about $12 ([limits_t3](../limits_t3/README.md)); seawater electrolysis is $690 or more if it works elsewhere ([ocean_t3](../ocean_t3/README.md)); outfalls are S and M.
- **Building here for export (context only):** 20 % cheaper plant [A] takes about $100 off a $617 Texas plant and $30 off its $199 mature design [D].

## Compared with the other situations

Mature and working, Korea's best machine is at 49 % against 38 % in Texas (32 % of the common $617), 44-50 % in the humid tropics, 36-50 % in cold windy places, 56-60 % in hot desert and 26-32 % on geothermal basalt; in dollars it is $473 against Texas's $199. Its first plant is above today's cost, where Texas's is 96 %. Korea's percentages are flattered by a high C0.

## Shortest list of changes for 3 %, all needed

1. A store, with transport, near $10 a tonne (estimates now about $100-200).
2. A capture plant and compressor for a few tens of dollars per yearly tonne (STRATOS: $3,600).
3. Release of CO2 using about $5 of heat and $4 of power, with a sorbent near $1.

## Inputs that carry the result, and limits

Installed capital [N, A], the storage chain [A on S] and LNG at $10-16/GJ [A]. A quoted offshore storage tariff and an audited air-plant capital would settle most. Land price, climate normals, waste-heat supply and power tariff levels were not obtained; they are judged.

**Changed after the first result (before the check):** no input or design. The slag favorable case was entered in the floor column of `ratios.csv`, labeled.

Run `python3 -B korea_t3.py` (about 15 s). Files: `ratios.csv`, `results.csv`, `lines.csv`, `cost_tree.csv`, `current_cost.csv`, `sensitivity.csv`, `texas_gap.csv`, `site_checks.csv`, `inputs.csv`, `ledger.csv`, `sources.csv`.

## Independent check (1 January 2027, second AI session)

**Confirmed.** Two reruns byte-identical; $969 matches the common baseline. No design meets 3 %.

**Why $969 and not Texas's $617** ([texas_gap.csv](texas_gap.csv), baseline inputs swapped one at a time): storage $163, lost winter output and building cost $106, gas $63, power $23, water -$2. Labor is the same. Only part of this rests on opened pages:

- *Storage ($100-250 a tonne, judged).* KRW 2.95 trillion for 1.2 Mt a year gives $130 for capital [N, ministry release]; the press article's KRW 200,000 a tonne (about $141) is for the whole chain. So $150 is fair but not padded.
- *Winter loss* (15 %) is judged from one US model; *gas* rests on a search summary ($9.60 per MMBtu); the industrial power average (181-186 won) was not on the page cited for it.
- The baseline stores only air CO2; the designs also pay for kiln CO2. On equal terms C0 is $1,020, so the ratios here are slightly harsh.

**East Sea project.** One press report, reopened, supports the wording above: no feasibility pass, a restoration order, rights expired in July, and a September law that exempts reuse for storage but came too late. A June 2026 article says the review was stopped or withdrawn. No official page on the order was found. Its 1.2 Mt a year would not hold K1, which must store 4.9 Mt.

**Why 49 % here and 38 % in Texas.** K1 is $274 dearer than the Texas design: storage $143, gas $54, winter $32, land $17, power and water $28. C0 rises only $352 on $617, so the ratio worsens.

**Changed.**

| | Before | After |
|---|---|---|
| Winter loss of K1, K1E | 8 %, milder than C0's own 15 % | 15 % |
| Winter loss of K2 | 8 % | none, as the baseline's sorbent plant |
| Mature power price | $100 | $128, today's average, since the plant runs all hours |
| K1 mature, works / expected | 451 / 546 | 473 / 572 |
| K1 first | 1,100 / 1,320 | 1,160 / 1,400 |
| K2 mature; first | 507 / 661; 940 / 1,610 | 503 / 651; 894 / 1,530 |
| Plants before "mature" | about 12 doublings | 12-14, 3,500-18,000 plants |

**Waste heat is not shown to exist.** No source gives a Korean steel works' unused heat near 100 C. K2 needs 285 MW all year; each 100 MW serves about 0.3 Mt of CO2 a year ([site_checks.csv](site_checks.csv)). The one Korean steam sale found is 35 MW at $9.2 per GJ, against $4 assumed. K2 is a design without a confirmed heat source.

**Slag.** Only 0.11 Mt was landfilled in 2024, enough for about 0.04 Mt of CO2. The $39 takes every input at its good end, with no outfall measured; [pruned_e20](../pruned_e20/README.md) puts Dangjin at $604 expected. The magnesia row is Halifax's cost over a Korean machine's, not a Korean result.

**Kind of floor.** The table's floors are every line at its best price, equipment included, and use nuclear generation cost for power, a contract not assumed to exist. Physics and bought-in commodity prices only (free equipment and land) is $118 for K1 (12 %) and $77 for K2 (8 %).

**Carry.** Percent of $969: floor 20 %; first plant 120 % if it works, 144 % expected; mature 49 % and 59 %. Two lines stop 3 %: plant capital with upkeep ($216), then transport and storage ($157). Korea ranks behind geothermal basalt and Texas, level with the worst of the cold and tropical places, ahead of the desert in percent; in dollars its $473 is above the best mature machine of every other land situation.
