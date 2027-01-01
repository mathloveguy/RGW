# Air capture where equipment is cheapest to build: Ordos (China) and Gujarat (India)

> **Later findings (2 January 2027):** the low end 0.36 for Chinese equipment compared unlike electrolysers; like for like the source gives about 0.6, and at 0.5 / 0.6 / 0.7 the mature Ordos modules go from $231 / $287 to $246 / $304 (35 / 43 % to 37 / 46 %) ([source audit](../evidence/verification_t3/README.md)).

AI model results from desk work, 1 January 2027. **Nothing was measured, nobody was contacted, no expert has reviewed this.** A second AI session checked it ([below](#independent-check-1-january-2027-second-ai-session)). Every design is a paper case.

**No examined design reaches 3 % in either place. The best, factory-made modules in Ordos, costs 35 % of today's designed cost if it works and 43 % expected, both only as a mature industry; a first plant costs 82 % if it works and about 210 % expected. The floor of physics and materials is about 5 %. Cheap construction lowers the dollars of today's plant and of a new design together, so by itself it does not bring a design closer to 3 %.**

2025 US dollars per net tonne of CO2 from ordinary air, stored 1,000 years or more (class A), capital at 7.5 % a year, no credits or revenue. Tags: [S] source opened, [D] computed by [`china_t3.py`](china_t3.py), [N] sibling note, [A] judged, [U] search summary or recalled.

## Today's cost

No air-capture plant in China or India has a published cost. A 600 t/y Chinese module [U] and a 50,000 t/y unit under construction in Inner Mongolia [S] publish none. C0 is therefore the study's first plant (a copy of the Texas hydroxide plant, as designed) at local prices [D on A]:

**Ordos $661 (547-804), 3 % = $19.8. Gujarat $604 (525-695), 3 % = $18.1.** For comparison, Ector County, Texas: $617 (552-686), $18.5 [N].

Ordos uses a building-cost factor of 0.65 (range 0.5-0.85). IHS puts coastal China [below 0.6](https://cdn.ihs.com/www/pdf/0719/CapitalDeploymentBrochure719.pdf) of the US Gulf Coast [S, 2016 basis]; inland winter is judged. India's 0.8 is judged: no value was found.

**Cheap building does not make Ordos cheap today**, because two things cancel it. The Texas plant at a building factor of 0.65 alone would cost $449; the cold, which cuts a solvent plant's output to 0.65 [A, from a US modeling result], brings it back to $635; dearer gas ($9 a GJ against $2 [A]) and small differences do the rest. Without the cold loss Ordos's C0 would be $483; at US building cost $922 ([sensitivity.csv](sensitivity.csv)). A small solid-sorbent plant costs $788 there [N], so the hydroxide figure is used.

Chinese electrolysers cost [about 0.36](https://www.iea.org/reports/global-hydrogen-review-2026/production) of others [U]. A planned flue-gas capture unit gives 0.18-0.69 of Petra Nova's capital per tonne [U, scope unclear; [analogues.csv](analogues.csv)].

## Designs, stated before computing

- **CG:** the Texas-kind plant as a 5 Mt a year hydroxide and gas-kiln complex at local prices, shared wells.
- **CC:** the same with an oxygen-fired coal kiln on Ordos coal.
- **CE:** the same with an electric kiln and heat store on wind and solar.
- **CF:** factory-made solid-sorbent modules with heat pumps, wind and solar all year; factory price ratio 0.5 (0.36-0.7).
- **CFc:** CF run only on curtailed power.
- **IG:** CG in Gujarat, storing in basalt or Cambay rock.

Local manufacture is allowed to cheapen installed capital, the upkeep tied to it, and sorbent (by 30 %, judged). It does **not** cheapen fuel, kiln energy, compression, storage service, monitoring or electricity beyond local wind and solar prices ($56 a megawatt-hour, the [Ordos green price](https://cnsubsites.chinadaily.com.cn/investordos/2025-11/27/c_188035.htm) [S]). No cheaper storage than Texas was found.

## Results

Dollars, with percent of the place's own C0 [D]. "Mature" assumes the core step works and learning succeeds.

| Design | Floor: physics, materials | Every input at its best end | Mature, if it works | Mature, expected | First plant, if it works | First plant, expected |
|---|---:|---:|---:|---:|---:|---:|
| Texas hub, [gulf_t3](../gulf_t3/README.md) | not computed there | 108 (17.5 %) | 199 (32 %) | 236 (38 %) | 507 (82 %) | 809 (131 %) |
| CG gas, Ordos | 30 (4.5 %) | 105 (16 %) | 252 (38 %) | 299 (45 %) | 584 (88 %) | 884 (134 %) |
| CC coal, Ordos | 30 (4.5 %) | 93 (14 %) | 253 (38 %) | 310 (47 %) | 610 (92 %) | 1,060 (160 %) |
| CE electric, Ordos | 30 (4.5 %) | 114 (17 %) | 287 (44 %) | 349 (53 %) | 646 (98 %) | 1,140 (172 %) |
| **CF modules, Ordos** | **31 (4.7 %)** | 78 (12 %) | **231 (35 %)** | **287 (43 %)** | 541 (82 %) | 1,390 (210 %) |
| CFc, curtailed power only | 31 (4.7 %) | 63 (10 %) | 335 (51 %) | 469 (71 %) | 1,240 (188 %) | 3,930 (595 %) |
| IG gas, Gujarat | 32 (5.3 %) | 123 (20 %) | 244 (41 %) | 297 (49 %) | 521 (86 %) | 869 (144 %) |

The floor is not a design: reversible work (205 kWh) at the lowest power price, the lowest storage price, 1 kg of sorbent, and equipment at $100 per yearly tonne [A].

Nothing meets 3 % expected, if it works, or at its floor; no simulated mature draw did.

**Mature** means after about 14 doublings at 8 % each (about 18,000 plants of 0.5 Mt) for CG or IG, and about 17 for CF (140,000 plant-equivalents), counted from a first plant at local prices ([maturity.csv](maturity.csv)). At 15 % a doubling: about 7 and 9. Local manufacture lowers both ends and does not shorten the path. On the whole-cost path the other T3 notes use, CG needs about 10 doublings (1,400 plants), IG 1,300 plants, and CF more than 14 (over 18,000 plants), beyond the path's end ([maturity_path.csv](maturity_path.csv)). CF's mature figure is the more speculative: a factory discount on an assumed mature module.

## Cost tree and target tree (Ordos, CG)

| $ per net tonne | C0 | May cost at 3 % [A split] | Best ends | Mature, if it works |
|---|---:|---:|---:|---:|
| Capital charge | 379 | 4.4 | 40 | 111 |
| Upkeep, labor, overhead | 151 | 1.8 | 13 | 49 |
| Kiln gas | 57 | 3.6 | 36 | 51 |
| Electricity | 12 | 1.8 | 7 | 11 |
| Chemicals and water | 32 | 0 | 2 | 14 |
| Transport and storage | 27 | 6.9 | 7 | 14 |
| Monitoring and registry | 4 | 1.4 | 1 | 2 |
| **Total** | **661** | **19.8** | **105** | **252** |

## What stops it

- **CG:** plant capital with upkeep ($160), then kiln gas ($51, alone over twice the target).
- **CF:** electricity ($93) and plant capital with upkeep ($77).
- **With all equipment free** and every other input at its best end, costs are still $53 (CG), $59 (CF), $67 (IG) and $37 (coal), against targets of $18-20 ([budget.csv](budget.csv)). Gas, power and storage prices alone exceed 3 %. In Texas the same test gives $16.9, just under.

**Curtailed power does not help.** Free or $10 power used 30 % of the hours costs $335; the same modules at $10 used 90 % of the hours would cost $163. Idle equipment costs more than the power saves. Xinjiang solar curtailment was [13.7 % in 2025](https://www.bakerinstitute.org/research/balancing-renewable-energy-boom-and-grid-reliability-china) [U], so even 30 % of hours is generous.

## Is the cheapest place to build the closest to 3 %?

Not by being cheap to build. Same Ordos site, only the building-cost factor changed ([location.csv](location.csv)):

| Factor | C0 | 3 % | CG mature | share | share if fuel, power, storage, chemicals and wages scale too | CF mature | share |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1.0 (US) | 922 | 27.7 | 338 | 37 % | 39 % | 308 | 33 % |
| 0.65 | 651 | 19.5 | 252 | 39 % | 39 % | 254 | 39 % |
| 0.36 | 426 | 12.8 | 180 | 42 % | 39 % | 209 | 49 % |

The rise from 37 % to 42 % **comes from holding energy and storage prices fixed** in both plants. A mature design has already shed much of its capital, so fixed prices weigh more in it than in today's plant. If every price falls together the share does not move. The safe reading is that cheap building leaves the ratio about where it was, within a few points; it is not a law that cheap places do worse. (CF's 0.65 row differs from its 0.5 central case above.)

In dollars the Ordos hydroxide plant is dearer than Texas's (252 against 199): gas and cold.

## What carries the result, and changes

- **Building-cost factor** (0.65): from one 2016-basis statement about coastal petrochemical plants, applied here to the whole plant, engineering and compressor included. No split was found.
- **Gas price** ($9, range 7-12): no Ordos pipeline price was found. The regulated city-gate price is about $4.6 and a nearby city's non-household tariff about $11.5 [U]; CG is then 227 or 266 and C0 632 or 674, 36-39 %. At $2.7, CG is 216. Inner Mongolia LNG was about $15 in August 2026 [S, a high month].
- **Wind and solar against gas:** the electric kiln matches the gas kiln only at $36 a megawatt-hour or less, all year; the one local price read is $56.
- **Cold output loss** (0.65): without it CG is $196 and C0 $483, a ratio of 41 %.

Changed after the first result ([changes.csv](changes.csv)), all unfavorable: CF electricity 1.3 to 1.5 MWh a tonne; design power $45 to $56; first module plant priced as today's sorbent plant rather than at a factory price (CF first plant was 385 / 785). No C0 changed.

## Limits

Wages, Indian building cost, sorbent, dust and the coal kiln are judged. Coal-mine methane is a rough leakage allowance. No site, well, water supply or power line was checked; Ordos water is scarce. India's basalt storage is unproven at this scale. Policy and permit refusals are not priced. One IEA page refused access. Files: the CSVs beside this note, with [sources.csv](sources.csv) and [ledger.csv](ledger.csv). Run `python3 -B china_t3.py` (about half a minute, seed 20261231).

## Independent check (1 January 2027, second AI session)

**Confirmed.** The author's files reproduce, and the code gives the common baseline's 617 for Texas. The IHS brochure says "below 0.6" for coastal China, petrochemical plants, third quarter 2016. The Ordos power page says about 0.45 yuan, green about 0.4. The cold factor (0.5-0.85, mode 0.65) agrees with the corrected [cold-places note](../cold_wind_t3/README.md) (0.45-0.8, mode 0.6, for Alberta and Wyoming). All three changes made after the first result are unfavorable and reasonable; the module first plant, at today's sorbent-plant price, is right.

**Changed.**

- Floor: was every input at its best end (63-123); now physics and materials (30-32), with best ends shown apart. Texas's 108 is a best-ends figure and must not be set beside the new floors.
- C0 used $50 power and the designs $56 for the same place; both now use 56 (C0 660 -> 661).
- Location claim: "the ratio gets worse as building gets cheaper" -> "cheap building alone does not improve the ratio", after the scaled test above.
- Added: gas and power tests, the steps from Texas's C0 to Ordos's, and plant numbers on the path the sibling notes use.

**Evidence on building cost in China stays thin.** Chinese owners claim [55-70 % less capital per tonne](https://www.woodmac.com/press-releases/china-claims-70-90-cost-advantage-in-power-plant-carbon-capture-as-european-projects-face-costs-approaching-us$300-per-tonne/) than Europe for flue-gas capture [S, unverified claims, scope not stated]. The 0.36 is for electrolysers, so it is a test, not a case for a whole plant. The only Chinese air-capture cost seen points the other way: 180 million yuan, solar included, for 5,000 t a year at Ningdong, beside Ordos, is about $5,100 per yearly tonne against Orca's $3,700 [U: one press profile in a search summary; page refused].

**Storage.** No Ordos storage price was found. An [Ordos study](https://www.mdpi.com/2073-4441/17/15/2320) gives 150-195 yuan for a whole chain from a point source, labor excluded, without splitting out storage [S]. The design's $5-17 is the Texas hub's and may be low.

**Left as is.** C0 is not charged for storing the kiln's own CO2 while the designs are; charging it would add about $8 to C0.
