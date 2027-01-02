# CO2 that oxygen plants already take out of the air: can catching it cost 20 % of today's?

AI model results from desk work, 2 January 2027; nothing measured; nobody contacted; no expert review.

**No, in all six places tried. The best, six oxygen plants at Ningxia in China, is expected at $377 a net tonne in the stable state, 57 % of today's $661 against a target of $132; Korea comes to 79 %, and single plants beside a pipeline in Rotterdam, Texas and Alberta cost more than a capture machine does today.** These figures rest on derived [D] and judged [A] inputs: nobody has published a test or price of this retrofit. The miss does not hang on any one of those judgments, and **with all equipment free, every place still misses.**

2025 US dollars per net tonne from ordinary air, stored 1,000 years or more, capital at 7.5 % a year, no credits or revenue. All rows are **paper cases**. Tags: [S] source opened, [N] sibling note, [D] derived, [A] judged.

## The attraction and the catch

A cryogenic oxygen plant must take all CO2 out of its air, or it freezes. It does so on beds of 13X zeolite, drives the CO2 off with warm waste nitrogen and vents it [S us10105637].

- **The stream is small.** A tonne of oxygen carries 2.9 kg of CO2 past the beds [D]. A 3,000 t/d plant passes 3,200 t a year, of which we would catch about 2,000.
- **The vent is dilute.** Regeneration nitrogen is 12-15 % of the air [S us5156657], so the CO2 averages **0.31 %** [D]. In a patent's worked case only 2.2 % of the air volume is heated nitrogen; if all the CO2 left in it, the gas would hold 2.0 %. Taking 1.5 times that volume [A], the peak holds **1.15 %**, 27 times richer than air but far from a gas worth compressing ([gas.csv](gas.csv)).

## The change to the regeneration step

| Option | Verdict |
|---|---|
| Hot CO2 in a closed loop, host's beds | Not enough alone: hot zeolite still holds much CO2 at 1 bar [A]; needs deep vacuum after it |
| Vacuum in the host's beds | Rejected: vessels may not be rated for it, and a fault stops the complex |
| Steam | Rejected: water spoils 13X |
| **Second bed on the peak gas** | **Chosen.** A valve and fan on the vent; a new 46 t zeolite set per 3,000 t/d plant; vacuum, hot CO2, vacuum [cycle: S us11654393]; then a liquefier |

The liquefier is needed because 13X pilots gave 80-96 % CO2 even from 15 % gas [S], and a Texas CO2 pipeline asks for 97 %, with under 0.5 % nitrogen and 10 ppm oxygen [S denbury].

**Energy** [D on A]: 560 kWh of power per tonne (fan 151, vacuum and loop 250, liquefier 135) and 2.5 GJ of heat. No pilot on 1 % gas was found.

**Retrofit price**: low, EPA's published method for fixed beds, $0.9M for a 3,000 t/d plant (no vacuum pumps, so too low); high, a whole amine unit of the same output by IEAGHG's scaling, $3.6M. Centre: their geometric mean [A]. Liquefier: EUR 4.45M at 20,000 t a year [S aalborg], scaled.

**Host.** Oxygen purity should be untouched, as only the vent is changed; the tie-in waits for a planned stop, and the host sees some back-pressure [A]. No host has published a charge, so $0-25 a tonne is assumed.

## Results

| | Ningxia | Korea (one POSCO site) | Rotterdam | Texas coast | Alberta | Qatar |
|---|---:|---:|---:|---:|---:|---:|
| Oxygen plants on site | 6 | 2 | 1 | 1 | 1 | 8 |
| Today's cost C0 | 661 | 969 | 659 | 623 | 873 | 549 |
| **Target, 20 %** | **132** | **194** | **132** | **125** | **175** | **110** |
| (a) floor | 69 | 159 | 211 | 181 | 180 | 81 |
| (b) steady, if it works | 230 (35 %) | 540 (56 %) | 605 (92 %) | 619 (99 %) | 715 (82 %) | 305 (56 %) |
| **(c) steady, expected** | **377 (57 %)** | **770 (79 %)** | **944 (143 %)** | **990 (159 %)** | **1,160 (133 %)** | **459 (84 %)** |
| (d) with the chance it never gets there | 446 (68 %) | 891 (92 %) | 1,110 (169 %) | 1,170 (188 %) | 1,400 (160 %) | 565 (103 %) |
| First plant, expected | 847 | 1,580 | 2,140 | 2,290 | 2,870 | 1,160 |
| Net tonnes a year | 6,500 | 2,200 | 1,100 | 720 | 620 | 8,600 |

No figure passes on (c) or (d). Stable state: after 32 oxygen plants retrofitted. For (d), the stable state is never reached with chance 55 % [A] and the plant then stays at first-plant capital. In every place a mature capture plant is cheaper than (c): nobody should choose this route over that one.

C0 is from [baseline_t3](../baseline_t3/README.md), except two places that have none. Rotterdam borrows the German site's $659; Ningxia borrows Ordos, $661. Both are stand-ins.

(c) carries the retrofit range, a 25 % chance that water or nitrogen needs another step, host load and closure, wear, prices, storage interruptions (in the load range), fixed monitoring and uncounted tonnes. 200,000 draws; not one meets the target.

## Why storage near by does not rescue it

- **Small streams carry fixed costs.** In Texas, staff plus monitoring and host fee come to $403 a tonne.
- **Pipelines do not want them.** The Texas tariff is only $12.72 a tonne, but the smallest shipment is 33,333 t *a month* [S denbury]; Port Neches would yield under 1,500 t *a year*. Trucking to somebody else's stream is assumed.
- Rotterdam's store asks about EUR 53 a tonne [S porthos_tariff] and starts at the end of 2027 or in 2028. Some of Alberta's piped CO2 goes to oil recovery [S actl]; only dedicated storage is meant here.

## What it would take at Ningxia

| Changes, added one after another [D] | (c), $ |
|---|---:|
| Design as above | 377 |
| Best recovery; no water or nitrogen trouble, no closures | 310 |
| Retrofit at the EPA price | 294 |
| No host fee, every tonne credited | 261 |
| Carbon-free power | 211 |
| Half the heat | 172 |
| Host's CO2 compressor takes the raw gas free | 146 |
| Twelve oxygen plants, not six | **133** (target 132) |

All eight together still miss by a dollar. Other places: [tests.csv](tests.csv).

## Scale

Ningxia's six running units would yield 14,000 t a year gross, Pearl 20,000. All oxygen made in the world (146 billion m3 in 2024, a market report, weak) passes about 0.6 Mt; 0.4 Mt could be caught.

## What must be shown first, if anyone goes on

1. The CO2 and water content of one host's vent through one regeneration (the peak is assumed, not seen).
2. A second-stage bed giving 90 % CO2 or better from 1 % gas under 400 kWh/t.
3. A host's written terms, and a CO2 stream next door willing to take the gas.

## Changes after the first result

- Power mode 510 to 560 kWh/t, to match its own itemised sum. Ningxia (c) was $373, Korea 759, Rotterdam 939, Texas 983, Alberta 1,150, Qatar 453.
- Cases without a liquefier and the stacked cases were added as tests; the pilots' recovery label was corrected. No figure moved.
- [design_first.txt](design_first.txt) expected a peak more than thirty times richer than air; the sum gives 27.

## Limits

Bed loading, peak share, back-pressure, vacuum energy and both failure chances are judged. Extra CO2 from nearby stacks is not counted. The cost index stops at 2023. The closest earlier note, [coverage_e20](../coverage_e20/README.md), listed the idea with a low floor and no design.

Run `python3 -I asu_s20.py` (about two minutes).

## Independent check

AI check by a second model, 2 January 2027; no expert review. Two reruns matched the author's CSV files byte for byte. The CO2 sums hold: 3,000 t/d of oxygen passes 3,200 t of CO2 a year; all of it in 13.5 % of the air is 0.31 %; 88 % of it in 1.5 times the patent case's heated nitrogen is 1.15 %.

**Corrected: (d).** It had blended (c) with a cheaper capture plant in the failure branch only, which put (d) below (c). It now keeps a failed plant at first-plant capital [A], as [texas_s20](../texas_s20/README.md) and [korea_s20](../korea_s20/README.md) do. (a) to (c) are unchanged.

**Sources opened again.** US10105637: feed, CO2, 13X charge and nitrogen flows are on the page. US5156657: "12%-15%" is on the page, said of product gas, in background text. The Ningxia article: six units of 100,000 Nm3/h, six more expected. The Texas tariff: $12.72, 97 % CO2 and 33,333 t a month are there. The Ningxia and Rotterdam costs of today are borrowed, and this is stated.

**Is (c) too high?** Sharing was partly there already (one liquefier, one staff). [bound.csv](bound.csv) adds one bed set for the whole site [D on A]:

| (c), $ a tonne | Ningxia, 6 | Ningxia, 12 | Qatar, 8 |
|---|---:|---:|---:|
| Shared bed set | 366 | 322 | 441 |
| Also EPA price, one tie, no fee, no extra step, no closure | 279 | 240 | 314 |
| Also every capture and energy input at its favorable end | 166 | 142 | 184 |
| Also no liquefier: the host compresses the raw gas free | 128 | 110 | 138 |
| Target | 132 | 132 | 110 |

So the honest central bound is about $322 (49 %) at twelve units, not confirmed running, and $366 at six. Only the last row, which stacks every favorable end and needs a free service nobody offers, passes at Ningxia; it is not a result. The sentence above that the miss does not hang on the judged inputs holds one group at a time, not for all of them at once. Taking the whole regeneration stream instead of the peak is worse ($470 at six Ningxia units in a side sum), because the gas is nearly four times thinner.

**Power input.** The change from 510 to 560 kWh raised every (c) ($373 to $377 at Ningxia): a correction, not an easing.
