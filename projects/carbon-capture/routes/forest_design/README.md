# Forest regrowth: the cheapest programme design

> **Later findings (1 January 2027):** the far-western Acre zone now has a published pasture area, and paid regrowth there is carried at $45 a net tonne (range $31-78), paper case with no parcel ([far-west note](../jurua_area_e20/README.md)).
>
> **1 January 2027, later finding:** with measured survival the best design is about $58 (42-82) on documented Acre land, not $48, and $45 (31-63) far west, not $37; renewal and programme figures also moved ([standing note](../standing_e20/README.md)). Details are in dated lines at the end of this note.

This is storage for decades, not durable removal (class C).
These are AI model results. Nothing was measured, and no independent expert has reviewed them. A second AI session [checked and corrected them](#independent-check-1-jan-2027-second-ai-session) on 1 January 2027.

## Findings

1. **Lowest expected cost on documented land: about $48 per net tonne of CO2**, on degraded pasture across Acre, Brazil (10th percentile $31, median $52). One draw in ten removes nothing. Without the four design choices it is the settled $63.
2. **Cheaper priced land exists, but its area is only derived.** Juruá, the far west of Acre, gives $37 ($49 without the design choices) and all western Acre $41. The Juruá price rests on five samples and its area (11,000 ha degraded) on a cattle count.
3. **$20 is not reached.** No examined design on documented land has an expected cost at or below $20, or at or below $30.
4. **No single change gets even Juruá to $20.** Free land gives $26, no steady loss of forest $24, no leakage $26, free establishment $22. Pairs do: with neither leakage nor any loss or failure it is $16.
5. **The least-known input that matters most is the yearly loss of regrowth on paid land.** The model uses a median of 1.5% a year. No source opened measures it. At 3.7% a year, Juruá costs $62.
6. **No real programme rebuilt here has an all-in expected cost at or below $20.** Humbo (Ethiopia) and Khasi Hills (India) come to $19 only if land and villagers' labor are free and nothing is lost later. With those counted they come to about $47 and $45.
7. **Keeping the carbon for 1,000 years costs $56-77** per tonne at 3% real interest, starting from the $37 Juruá design; from the $48 Acre design the lowest is about $71.

All dollars are 2025 US dollars. "Expected" is average cost divided by average tonnes, with failures included.

## Where the settled $63 comes from (Acre)

| Step, added in this order | Change, $/t | Kind |
|---|---:|---|
| Rent $73/ha/y over 10.4 t CO2/ha/y | 7.0 | real cost |
| Establishment, $500/ha | 3.8 | real cost, partly a choice |
| Upkeep and protection, $20/ha/y | 1.9 | real cost |
| Monitoring and registry fee | 0.8 | real cost |
| Owner premium, 20% of rent | 1.4 | how it is run (a transfer) |
| Overhead and preparation | 3.1 | real cost |
| Own emissions, darker land | 0.9 | smaller benefit |
| Land that would regrow anyway, 12% | 2.6 | how it is run (whom it enrolls) |
| Leakage, 25% | 7.1 | real: forest cleared elsewhere |
| Loss of area, 1.5% a year | 12.2 | real, but the rate is a guess |
| **Central case** | **40.9** | |
| Spread of the inputs | 18.1 | penalty for not knowing |
| Refusal by owners, then programme collapse | 0.0, 3.9 | how it is run |
| **Expected** | **63.0** | |

The three largest steps are the spread of inputs, loss of area and leakage. `waterfall.csv` also removes each item alone. Without discounting the total is $48. The script reproduces the settled note's $40.9 and $63.0.

## The additionality floor

Let r be rent, k other yearly programme cost, g regrowth, s the share that would have regrown anyway and l leakage.

- Programme spending per net tonne is at least **(r + k) / (g (1-s)(1-l))**.
- Cost to society is at least **(r + k/(1-s)) / (g (1-l))**. Rent paid on land that would have regrown anyway is a transfer, but guarding and measuring it is a real cost.

At Acre's rent and growth, rent alone gives $7 with s and l at zero. It gives $12 at the model's averages (s 0.17, l 0.28), and $40 at s = 0.75, l = 0.30.

**Cheap land does not escape this.** Land nobody wants is land that would regrow without payment. As r falls to zero, s rises to one and cost per additional tonne rises without limit. In an illustrative version (assumed response of s to rent) the cheapest rent is $9-46/ha/y, not zero.

**Evidence on s.**
- In a US land-retirement auction, three quarters of marginal winners were not additional, and cheaper bids were less additional (Aspelund and Russo).
- In Costa Rica, payments cut clearing by 87% but had no significant effect on forest cover (Ordóñez et al.).
- In Brazil's Atlantic Forest, five years of payments added forest on 2.8-5.6% of farm area (Ruggiero et al., abstract). This is the closest result to removal.

**Evidence on l.** The Uganda trial found no leakage. A Mexican study put on-farm substitution near 4% (search extract only). Neither covers cattle moving through a national beef market.

**What carries over.** Most of these studies measure avoided clearing, which is not removal. They show that owners enroll land they would not have used, but give no s or l for regrowing pasture.

One point favors regrowth. Unpaid regrowth in the Amazon is mostly cleared again, about 80% within 20 years (sibling note). So even if 75% of enrolled land would have started regrowing, only about 15% would still stand. That supports the model's 5-35%, but only where the land is in demand.

## What each design choice does (Acre, expected $/t)

The sizes of the tender and monitoring effects are assumed, and part of the others. Without those two: Acre $52, western Acre $44, Juruá $39. Without all four: $63, $54, $49.

| Choice | Change | Basis |
|---|---:|---|
| Only land with no burn record | -6.8 | regrowth curves read by eye from Heinrich et al. |
| Natural regeneration, little fencing | -4.3 | published costs; range is mine |
| Tender that also scores additionality | -3.4 | Malawi tree auction; size assumed |
| Satellite maps plus field samples | -1.3 | range assumed |
| **All four together** | **-14.7** | gives $48 |
| Moving to cheaper far-western land | a further -11.5 | official land prices |
| Tender on price alone | +35 | s of 0.2-0.8 assumed |
| Full planting | +57 | cost range assumed |
| Improving remaining pasture | +11 | about $600 per enrolled ha; leakage effect assumed |
| Halving loss, if it were free | -10 | breaks even at about $40/ha/y of extra protection |

- **Payment on results** moves risk to the landholder. I found no evidence that it lowers real cost, so it gets no credit.
- **Scale** gets no overhead saving. Khasi Hills reports 26%, close to the model's average.
- **Contract length.** Contracts of 10 or 20 years look $5-8 cheaper per tonne only because they count carbon for less time. In Uganda, clearing resumed when payments stopped.

## Places

| Place | What was read | Expected | 10th-90th | Draws ≤$20 / 30 / 50 |
|---|---|---:|---:|---:|
| Juruá, Acre | price; **area derived**; regional growth | 36.7 | 22 to no removal | 5% / 29% / 62% |
| Western Acre | price; **area derived** | 40.6 | 25 to no removal | 3% / 21% / 57% |
| All Acre | price, area; regional growth | 48.2 | 31 to no removal | 0.2% / 9% / 47% |
| Western Amazonas | price; **no area found** | 34.7 | 20 to no removal | 9% / 33% / 63% |
| Tigray, Ethiopia | land value, growth; no new area | 59.3 | 32 to no removal | 2% / 8% / 30% |
| Queensland brigalow, mulga | price, growth; no area | 95, 132 | 55, 75 to no removal | 0% / 0.3% / 7% at best |
| **Paper:** cheapest modeled land | nothing | 21.6 | 13 to no removal | 39% / 63% / 77% |

At the 90th percentile the model leaves almost no carbon standing (over $10,000 per tonne), shown as "no removal". Only the all-Acre row has both a price and an area read in a source. No site has been contracted, and regrowth is a regional average.

**Supply on documented land:** none at $20 or $30. At $50 it is about 0.3 Mt a year, if 100,000 ha of Acre enrolled (assumed). **Paper land:** 10-14, 21-30 and 43-60 Mt a year at $20, $30 and $50. These come from an earlier note's inputs and were **not recomputed** with this design, whose paper case averages $21.6.

## Real programmes, rebuilt

- **Humbo, Ethiopia** (181,650 t issued for 2006-2017, seen in a search extract): $19 with land and labor free, $33 with both counted, $47 counting only carbon still standing at 30 years.
- **Khasi Hills, regeneration part** (5,047 t credited in 2024): $19, $31 and $45 on the same three readings.
- **COOPEAGRI, Costa Rica** (23,084 t verified): $55 with payments and farmers' losses counted, $83 at 30 years.

All figures include assumed leakage and additionality. Khasi's budget is not split by activity, so I shared it by area; its land value is assumed. About 93% of its credits are avoided emissions and are excluded. No budget was found for Albania.

## 1,000 years

The renewal note's arithmetic, at 3% real interest with land bought and lost forest regrowing in place, gives $56-77 from the $37 design and $38-46 on paper land. At zero interest the best variant costs $104-120. This assumes a fund and a steward that never fail, so it is not class A.

## Limits

- Loss, leakage, premium, upkeep and the higher s on cheap land are assumptions. Juruá was also picked for being cheapest, so its price may be flattering.
- Two inputs changed after a first run, and both raised cost: wider rent ranges in the west ($35.6 to $36.7 for Juruá), and a corrected currency conversion for pasture advice.
- Some price indices and exchange rates are recalled, not checked.
- `sources.csv` lists sources that would not open.

**Most useful next fact:** the share of paid natural regrowth in the western Amazon still standing after 10 and 20 years, from satellite maps.

Reproduce: `python3 design.py` (standard library, about 40 seconds). It writes every CSV except `sources.csv`.

## Independent check (1 Jan 2027, second AI session)

Another AI model, not an expert review.

**Confirmed.** Two runs gave byte-identical CSVs. The settled $40.9 and $63.0, the waterfall, the floor algebra and the renewal arithmetic (it returns the renewal note's $580, $44 and $35) hold. Re-opened: the INCRA Acre tables (Juruá low-capacity pasture, 5 samples), the US auction paper, the Uganda working paper and the World Bank BioCarbon report.

- **Additionality is counted once.** The expected cost pays rent on all enrolled land and removes the share that would regrow from the tonnes. That is the payer's cost. The "cost to society" formula is shown beside it and not added.
- **What carries over.** The auction result (three quarters of marginal winners not additional) is about US cropland retired to grass and other cover: it shows the direction of selection, not its size for pasture. The Uganda trial is about avoided clearing; it found no local leakage and did not test a national market.

**Corrected.**

| Item | Old | New | Why |
|---|---|---|---|
| Lowest expected cost on documented land | $37 (Juruá) | $48 (all Acre) | Juruá's area is derived, not read |
| Juruá and western Acre status | documented land | priced land, area derived | same |
| Design without assumed sizes | not shown | $52; without any design choice $63 | rows added to `needs.csv` |
| Paper supply | unlabeled | earlier note's inputs, not recomputed | code reuses them |
| Humbo all-in in the settled note | $27 | $33 to date, $47 standing at year 30 | that note omitted later loss and used an unsourced land value |

**Programmes, one figure each** (carbon standing at year 30, the basis of the site figures): Humbo $47, Khasi Hills $45, COOPEAGRI $83. To the reporting date: $33, $31, $55. The $19 readings need free land and labor and no later loss. The year-30 readings count no growth or cost after reporting; Humbo's 30-year forecast, which does, also gives $47. COOPEAGRI's payments partly buy later tonnes, so its figure is high.

**Weak points.**
- Loss of 1.5% a year is at the favorable end of what the trials imply: cutting an 8% unpaid rate by half would give 4% a year and about $110 in Acre (`floor.csv`).
- Land without a burn record is assumed to be available among degraded pasture.
- The Khasi budget, the Embrapa herd counts and the eye-read growth curves were not rechecked.

**Sentence for the summary.** The best forest-regrowth design (class C, decades only) has an expected cost of about $48 a net tonne on documented degraded pasture in Acre, Brazil ($37 on a far-western zone whose area is only derived); real programmes rebuilt all-in cost about $45-83 with carbon still standing at 30 years; $20 is not reached.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Source audit.** Humbo's 181,650 t issued rests on a search extract only; the registry page was not read ([source audit](../evidence/verification_e20/README.md)).
- (1 Jan 2027 session) **Survival of regrowth measured; forest design figures moved.** The best design on documented Acre land is now about $58 per net tonne (range $42-82), not $48, and the far-western zone about $45 ($31-63), not $37, with documented supply about 0.09 Mt a year ([standing note](../standing_e20/README.md)).
- (1 Jan 2027 session) **Forest family re-priced with measured survival, checked.** Carry: ordinary programme on documented Acre land $77 a net tonne (51-114), Pará $117, modeled land $29, not $63, $96 and $24; real programmes about $77-92 if payment stops, not $45-83; renewal for 1,000 years at least $81 (documented Acre), $67-105 (far west) and $44-62 (modeled), not $71, $56-77 and $38-46. Class C; the loss on paid land is inferred ([standing note, family part](../standing_e20/README.md)).
