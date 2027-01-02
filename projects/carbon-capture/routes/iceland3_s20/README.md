# A third geothermal design: one unit per steam field, part of the equipment bought as Chinese goods

> **Later finding (2 January 2027):** of the 59,000 t a year of air capture in the Hellisheidi draft permit, 44,000 are named for Climeworks' two plants; about 15,000 are open to others. No cost figure here changes ([source audit](../evidence/verification_s20/findings_c.md)).
>
> **Later finding (2 January 2027):** this note's script lacks corrections since made to the fourth design: the packed surface (about 1.33 times more is needed; $11 on its figure (c)), 30 plants before the stable state instead of 100 (about $13) and the cooling-tower air of an average station instead of the largest (about $8). It was not re-run: its figures are too low, and its verdict, a miss, is unaffected ([fourth design](../iceland4_s20/README.md)).

AI model results from desk work, 2 January 2027. Nothing was measured, nobody was contacted, no expert has reviewed this. Every design here is a paper case.

**It still misses.** Resting mostly on judged [A] inputs, the steady-state expected cost is $264 a net tonne in Iceland (28.7 % of today's $919; target $184) and $321 in the Kenyan Rift (35.8 % of $898; target $180), against $280 and $340 for the [first design](../iceland_s20/README.md).

2025 US dollars per net tonne from air; class A (basalt); capital at 7.5 %; no credits or revenue. Tags: [S] source opened, [N] sibling note, [D] computed by [`iceland3_s20.py`](iceland3_s20.py), [A] judged.

## The figures [D]

| | Iceland | Kenya |
|---|---:|---:|
| Today's cost C0; 20 % of it [N] | 919; 184 | 898; 180 |
| (a) Floor | 24 (2.6 %) | 32 (3.6 %) |
| (b) Steady, if it works | 156 (17.0 %) | 191 (21.3 %) |
| **(c) Steady-state expected** (80 % range) | **264 (28.7 %)** (207-345) | **321 (35.8 %)** (257-410) |
| (d) Counting the road there | 332 (36.1 %) | 421 (46.9 %) |
| First plant, expected (context) | 759 | 846 |
| Passes on (c) / (d) | no / no | no / no |

(b) is the favorable case (90 % output, no closures, the factory saving achieved, 4 kg of solvent lost) and does not decide. Only 2.4 % of Iceland's draws are at or below the target.

## The design, stated before computing ([design_first.txt](design_first.txt))

The first design (potassium sarcosinate on packing in the warm air of the station's cooling towers, release on geothermal heat, CO2 dissolved in injection water) with:

1. **One unit per steam field:** 0.17 Mt a year in Iceland, 0.22 Mt in Kenya, set by tower air [D on N]. Scale exponents as in the first design. Added against it: field ducts and pipes, $0 / 25 / 75 per yearly tonne [A], and 0-8 % of output lost by having one train [A].
2. **Goods from China:** packed cells, release unit, compressor and heat link at 0.648 / 0.825 / 1.02 times their installed price, with a 30 % chance of no saving ([texas_s20](../texas_s20/README.md), judged there) [A].
3. Heat taken as turbine steam where the separated water is already in use. This changed nothing: the first design's $6 per MWh already equals the power lost.

**Solvent loss is not reduced.** A search found no measured figure for amino-acid loss in air capture, so the first design's 1 / 4 / 20 kg range stays [A]. Heat stays at 2.8 MWh (2-6) [N].

## What each change does (Iceland, [tests.csv](tests.csv), 50,000 draws)

| Step | (c) |
|---|---:|
| First design | 280 |
| One larger unit | 262 |
| plus pipes and one-train outages | 274 |
| plus factory goods (the design) | 264 |

## Budget and gap (Iceland; Kenya in [budget.csv](budget.csv))

| Line | Allowed at 20 % [A] | First design | If it works | Expected | Over |
|---|---:|---:|---:|---:|---:|
| Equipment capital | 55 | 84 | 48 | 77 | 22 |
| Upkeep | 18 | 31 | 17 | 28 | 10 |
| Staff | 17 | 26 | 12 | 19 | 2 |
| Solvent and packing | 26 | 45 | 22 | 46 | 20 |
| Electricity | 15 | 16 | 13 | 16 | 2 |
| Heat | 22 | 33 | 18 | 33 | 11 |
| Storage and wells | 24 | 33 | 19 | 33 | 9 |
| Monitoring, host fee | 7 | 12 | 7 | 12 | 5 |
| **Total** | **184** | **280** | **156** | **264** | **80** |

## How low (c) can go, and what stops it

All of these are composed after the design and are not results.

| Iceland / Kenya | (c) |
|---|---:|
| Every demonstration gate of the first design met | 204 / 254 |
| plus solvent loss of 1 kg | 190 / 240 |
| plus heat of 1.5 MWh | 177 / 224 |
| plus cells at $100, no extra pipes, factory saving at its best end (every favorable end stacked) | 147 / 190 |

Iceland goes under $184 only with every gate, 1 kg of solvent and 1.5 MWh of heat together. Kenya does not get there at all. Solvent loss is the largest single item left: 2 kg would give $235 and $291. Then plant capital with upkeep, heat and wells.

## What is documented about bought equipment

- **A Chinese price.** Huaneng's 1.5 Mt a year amine plant at Longdong is reported at $120-160 million [S, [profile](https://www.globalccsinstitute.com/wp-content/uploads/2026/09/CCS-Facility-Profile-Huaneng-Longdong-Energy-Base-CCS-GCCSI.pdf), page 2]. That is 0.43-0.82 of the IEAGHG equipment used here, depending on whether owner costs are inside it [D]; the profile does not say. It is a flue-gas plant built in China. It makes the assumed factor plausible and does not confirm it: taking half the goods at 0.65 of the price with 12 % freight gives $263 and $320.
- **Contactor parts.** No page gave an installed contactor price with air flow and fill depth. A farm exhaust fan with shutter costs about $40 per yearly tonne [D on S, [listing](https://hvacdirect.com/triangle-fans-54-6-blade-pfg-series-belt-drive-agricultural-exhaust-fan-1-hp-230v-1-phase-totally-enclosed-motor.html), A for flow through fill]. Paper evaporative pads at $551 per m3 [D on S] are too dear and would not survive the solution [A]. So the cells keep the first design's price. At $150 per yearly tonne (A) instead of 265, (c) would be $251 and $306; at $400, $280 and $339.
- **Texas, context only.** The one nth-plant cooling-tower contactor estimate read is $207 per yearly tonne in 2016 dollars, about $277 in 2025 [D on S, [Keith 2018](https://www.jefftk.com/keith2018.pdf), Table 3; A for inflation]. Barn fans with plastic fill at $130 [A] would save about $13: West Texas would be $245 expected and $173 if it works, against $258 and $186, and a target of $123 [D on A]. Drift of caustic from open farm housings is not priced.

## Supply and what must be shown first

Nothing is available at 20 %. At the costs above, one unit gives 104,000 net t a year in Iceland and 132,000 in Kenya at mean output, most of it needing turbine steam; the Hellisheidi draft permit read by the first note allows 59,000 t. The stable state is after 100 plants, mostly elsewhere. To be shown first: solvent loss over two winters, heat, yearly output, one train of this size, wells, and a delivered price for Chinese-made process equipment. If today's plant also bought Chinese goods, today's cost and the target would fall to about $847 and $169, and (c) would be 31.2 % of it [D on A].

## Limits

- Kenyan power rests on no tariff schedule ([iceland_s20](../iceland_s20/README.md)); Kenyan import duty is not separately priced.
- The factory factor includes US duty; Iceland's may be lower. Not used.
- One unit per field leaves no spare: a long outage stops the whole field. Only the average loss is counted.
- Field ducts, pipes and outage share are judged.

Run `python3 -I iceland3_s20.py` (seed 20261231, 200,000 draws). Files: [ratios.csv](ratios.csv), [ledger.csv](ledger.csv), [budget.csv](budget.csv), [tests.csv](tests.csv), [spread.csv](spread.csv), [contactor.csv](contactor.csv), [inputs.csv](inputs.csv), [sources.csv](sources.csv).

**Changed after the first result:** no input and no design. A code error in the tests was fixed and the Longdong rows were added.

## Independent check (2 January 2027, second AI session)

**Verdict: the miss stands; (c) $264 and $321 are unchanged.** All shortfalls of the checked first design are carried (duct, output, loss, heat, closures, credit); none was eased. Two runs were identical before and after my edits.

**Is the gain from $280 to $264 real? Only partly.** The larger unit gives 18, its pipes and single train take back 12, and factory goods give 10. That last 10 rests on a judged factor: no delivered price for Iceland was found. It is also a way of buying, not a design: if today's plant bought the same way, (c) is 31.2 % of today's cost against 30.5 % for the first design. Learning, size and factory price are three discounts on the same equipment. I found no item counted twice. The Longdong capital (800-1,100 million yuan) and the fan prices match their pages.

**Changed.**
- Tonnes: 130,000 to 104,000 (Iceland) and 177,000 to 132,000 (Kenya). The old figures were the tower-air limit, more than the one unit per field delivers.
- Inherited inputs are now listed with tags in [inputs.csv](inputs.csv). None is measured at an air-capture plant; nearly all are [A].

**Why (c) is 1.69 times (b)** (Iceland, $108, risks removed in this order, [drivers.csv](drivers.csv)): solvent 22; output and single train 20; power, storage and site 15; heat 15; credit shortfall 11; closures and clogging 7; equipment price and learning 7; the rest 12. Equipment price is the largest line but a small part of the spread. Output, closures and credit are cut separately, to 0.61 net of nameplate, which is cautious.

**Design changes that shrink it** (composed after the result; not results; [tests.csv](tests.csv)):

| Iceland / Kenya | (c) |
|---|---:|
| A. Potassium glycinate instead of sarcosinate, about $2.1 a kg against $4 | 240 / 296 |
| B. Two half-size release trains with a solvent buffer | 256 / 314 |
| C. Build only where a field pilot passed (loss, heat, site) | 230 / 282 |
| A + B + C | 207 / 259 |

A rests on a [Chinese glycine quote](https://www.guidechem.com/price/en/56-40-6.html) of 12,500-15,100 yuan a tonne [S] and judged potash and freight; equal uptake, heat and loss are assumed. A search summary of [Kiani 2024](https://doi.org/10.1002/ghg.2302) says amino-acid salts break down faster than MEA at 120-150 C and resist oxygen better, and prefers proline and sarcosine; its rates were not read. B's output gain and C's limits are [A]; C also shrinks supply and omits the pilots' cost. Together they still miss by $23 in Iceland. Well-side dissolving offers no saving in wells: the draft permit gives 15,000 t a year for such a well, against about 20,000 for surface dissolving.
